"""Vertrauenswürdiger PR-Workflow: prüft PR-Daten, führt aber keinen PR-Code aus."""
import base64
import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import Request, urlopen

from datenfelder import pruefschema_datei
from neue_regeln import Formatfehler, fds_direktlinks_pruefen, pruefen, typen_aus_tabelle
from regel_ids_migration_pr import namenswechsel_pruefen

REPO = "betriebsregeln/Database"
CHECK = "Neue Regeln prüfen"
SHA = re.compile(r"[0-9a-f]{40}")
STELLE_PATH = re.compile(r"Stellen/(?:[0-9]{5,}-[0-9]{5,}/)?bs[1-9][0-9]*\.md")
RULE_PATH = re.compile(r"(Vereinbarungen|Weisungen)/(?:br|r)[1-9][0-9]*/dokument\.(md|json)")
MUTATION = """
mutation($input: CreateCommitOnBranchInput!) {
  createCommitOnBranch(input: $input) { commit { oid } }
}
"""


def api(path, payload=None):
    url = f"https://api.github.com/{path}"
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {os.environ['GH_TOKEN']}",
               "Content-Type": "application/json",
               "Accept": "application/vnd.github+json"}
    with urlopen(Request(url, data=body, headers=headers), timeout=45) as response:
        return json.load(response)


def status(commit, state, description):
    api(f"repos/{REPO}/statuses/{commit}", {
        "context": CHECK,
        "state": state,
        "description": description,
        "target_url": f"https://github.com/{REPO}/actions/runs/{int(os.environ['GITHUB_RUN_ID'])}",
    })


def pr_state(number):
    pr = api(f"repos/{REPO}/pulls/{number}")
    if pr["state"] != "open" or pr["base"]["ref"] != "main":
        return None
    if not SHA.fullmatch(pr["head"]["sha"]) or not SHA.fullmatch(pr["base"]["sha"]):
        raise Formatfehler("Ungültige Git-Referenz.")
    return pr


def main_tip():
    oid = api(f"repos/{REPO}/git/ref/heads/main")["object"]["sha"]
    if not SHA.fullmatch(oid):
        raise Formatfehler("Keine gültige Referenz für main.")
    return oid


def git(*args):
    out = subprocess.check_output(["git", "-c", "core.hooksPath=/dev/null", "-c", "filter.lfs.process=",
                                   "-c", "filter.lfs.smudge=", "-c", "filter.lfs.required=false", *args], text=True)
    return out.strip()


def already_normalized(head):
    # Nur der eigene Commit-Status des GitHub-Actions-Bots gilt als Herkunftsnachweis.
    statuses = api(f"repos/{REPO}/statuses/{head}")
    stamp = next((s for s in statuses if s.get("context") == CHECK), {})
    return (stamp.get("state") == "success"
            and (stamp.get("creator") or {}).get("login") == "github-actions[bot]"
            and stamp.get("description") == "Regeldateien automatisch erzeugt und geprüft."
            and (stamp.get("target_url") or "").startswith(f"https://github.com/{REPO}/actions/runs/"))


def letzter_bot_commit(base, head):
    # Der Git-Autor allein ist nicht vertrauenswürdig; der GitHub-Status muss
    # vom Actions-Bot stammen. Nur direkte Vorfahren des aktuellen PRs zählen.
    lines = git("log", "--first-parent", "-n", "30", "--format=%H %ae", f"{base}..{head}").splitlines()
    for line in lines[1:]:
        oid, _, email = line.partition(" ")
        if (SHA.fullmatch(oid) and email == "41898282+github-actions[bot]@users.noreply.github.com"
                and already_normalized(oid)):
            return oid
    return None


def commit_rule_files(branch, head, changes):
    additions = []
    for path, data in changes.items():
        name = path.as_posix()
        if not (RULE_PATH.fullmatch(name) or STELLE_PATH.fullmatch(name)):
            raise Formatfehler("Unerwarteter Ausgabepfad.")
        additions.append({"path": name, "contents": base64.b64encode(data.encode("utf-8")).decode("ascii")})
    response = api("graphql", {"query": MUTATION, "variables": {"input": {
        "branch": {"repositoryNameWithOwner": REPO, "branchName": branch},
        "expectedHeadOid": head,
        "message": {"headline": "Ablagekategorie neuer Betriebsregeln ergänzen"},
        "fileChanges": {"additions": additions},
    }}})
    if response.get("errors"):
        raise Formatfehler("GitHub hat den generierten Commit nicht angenommen. PR-Branch und Schreibrechte prüfen.")
    oid = response["data"]["createCommitOnBranch"]["commit"]["oid"]
    if not SHA.fullmatch(oid):
        raise Formatfehler("GitHub hat keinen gültigen Commit zurückgegeben.")
    return oid


def process(event):
    number = int(event["number"])
    event_head = event["pull_request"]["head"]["sha"]
    pr = pr_state(number)
    if pr is None or pr["head"]["sha"] != event_head:
        print("Veralteter PR-Lauf; keine Änderungen.")
        return
    head, base = pr["head"]["sha"], main_tip()
    # Vertrautes Schema verwenden, auch wenn der PR DATENFELDER.md ändert.
    mapping = typen_aus_tabelle(pruefschema_datei(Path.cwd()).read_text(encoding="utf-8"))
    generated = already_normalized(head)
    if not generated:
        status(head, "pending", "Regeldateien werden geprüft.")
    try:
        # Der Merge-Baum enthält auch neue IDs, die inzwischen auf main liegen.
        # Es werden keine Programme, Workflows oder Hooks aus diesem Baum ausgeführt.
        for attempt in range(5):
            try:
                git("fetch", "--no-tags", "origin", f"refs/pull/{number}/merge")
                merged = git("rev-parse", "FETCH_HEAD")
                if git("show", "-s", "--format=%P", merged).split() == [base, head]:
                    break
            except subprocess.CalledProcessError:
                pass
            if attempt < 4:
                time.sleep(2)
        else:
            raise Formatfehler("Kein aktueller Merge-Baum. Konflikte beheben oder Branch aktualisieren.")
        with tempfile.TemporaryDirectory() as work:
            checkout = Path(work) / "daten"
            git("worktree", "add", "--detach", str(checkout), merged)
            try:
                anchor = None if generated else letzter_bot_commit(base, head)
                if namenswechsel_pruefen(checkout, base, merged):
                    fds_direktlinks_pruefen(checkout, base)
                    changes = {}
                else:
                    changes = pruefen(checkout, base, generated_ok=generated, mapping=mapping,
                                       generated_from=anchor, trusted_generated_head=head if generated else None)
            finally:
                git("worktree", "remove", "--force", str(checkout))
        if generated and changes:
            raise Formatfehler("Bereits erzeugte Dateien sind nicht mehr vollständig.")
        if changes:
            if (pr["head"].get("repo") or {}).get("full_name") != REPO or pr["head"]["ref"] == "main":
                raise Formatfehler("Automatisch ergänzte Stellen und Regeln bitte auf einem eigenen Branch in diesem Repository bearbeiten, nicht im Fork oder auf main.")
            commit = commit_rule_files(pr["head"]["ref"], head, changes)
        else:
            commit = head
        # Der REST-Pull-Request kann nach dem GraphQL-Commit kurz den alten
        # Branch-Stand liefern. Nur auf den eindeutigen eigenen Commit warten.
        for attempt in range(8):
            latest = pr_state(number)
            if latest is None or main_tip() != base:
                raise Formatfehler("PR oder main hat sich geändert. Prüfung erneut starten.")
            tip = latest["head"]["sha"]
            if tip == commit:
                break
            if tip != head or attempt == 7:
                raise Formatfehler("Aktuelle PR-Spitze konnte nicht bestätigt werden. Prüfung erneut starten.")
            time.sleep(2)
        status(commit, "success", "Regeldateien automatisch erzeugt und geprüft."
               if changes or generated else "Regeldateien geprüft.")
    except Exception as exc:
        status(head, "failure", "Regelprüfung fehlgeschlagen. Details stehen im Actions-Log.")
        # Validierungsfehler können Eingabetext enthalten, nie als Workflow-Befehl ausgeben.
        raise SystemExit(f"Regelprüfung fehlgeschlagen: {str(exc)!r}") from None


if __name__ == "__main__":
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        run = json.load(file)["workflow_run"]
    tip = run["head_sha"]
    if not SHA.fullmatch(tip):
        raise SystemExit("Keine gültige PR-Commit-ID.")
    candidates = run.get("pull_requests") or api(f"repos/{REPO}/commits/{tip}/pulls")
    ids = {int(p["number"]) for p in candidates if p["base"]["ref"] == "main"}
    for number in sorted(ids):
        process({"number": number, "pull_request": {"head": {"sha": tip}}})
    if not ids:
        print("Kein offener Pull Request gegen main gefunden.")
