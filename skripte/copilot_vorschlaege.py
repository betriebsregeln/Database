"""Verarbeitet belegte Inline-Ablehnungen auf dem geprüften PR-Stand."""
import base64
import json
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from regeln_im_pr import MUTATION, REPO, api, git, pr_state, process

BOT = "copilot-pull-request-reviewer[bot]"
QUEUE = "vorschlaege.json"
RULE = re.compile(r"(?:Vereinbarungen|Weisungen)/(r[1-9]\d{0,7})/.+")
PLACE = re.compile(r"Stellen/(?:\d{5,}-\d{5,}/)?(bs[1-9]\d{0,7})\.md")


def record(path):
    match = RULE.fullmatch(path) or PLACE.fullmatch(path)
    return match[1] if match else None


def pages(path):
    page = 1
    while True:
        rows = api(f"{path}?per_page=100&page={page}")
        yield from rows
        if len(rows) < 100:
            return
        page += 1


def from_copilot(obj):
    return obj["user"]["login"] == BOT and obj["user"]["type"] == "Bot"


def findings(number, head):
    root = f"repos/{REPO}/pulls/{number}"
    reviews = {r["id"] for r in pages(root + "/reviews") if from_copilot(r)
               and r["commit_id"] == head and r["state"] in {"COMMENTED", "CHANGES_REQUESTED"}}
    result = defaultdict(list)
    if reviews:
        for c in pages(root + "/comments"):
            if not (from_copilot(c) and c["pull_request_review_id"] in reviews
                    and c["original_commit_id"] == head and not c.get("in_reply_to_id")):
                continue
            key = record(c["path"])
            marker, _, reason = c["body"].strip().partition("\n")
            if key and marker.strip() == f"COPILOT-ABLEHNUNG {key}" and reason.strip():
                result[key].append((c["path"], reason.strip(), c["html_url"]))
    return result


def blob(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"])


def prepare(number, base, head, rejected):
    diff = subprocess.check_output(["git", "diff", "--name-status", "-z", "--no-renames", base, head]).decode().split("\0")
    changes = dict(zip(diff[1::2], diff[::2]))
    queue = json.loads(blob(head, QUEUE))
    if queue["schema_version"] != 1 or not isinstance(queue["vorschlaege"], list):
        raise ValueError("Unbekanntes Vorschlagsformat")
    additions, deletions = [], []
    def add(path, data):
        additions.append({"path": path, "contents": base64.b64encode(data).decode()})
    for key, notes in sorted(rejected.items()):
        paths = sorted(p for p in changes if record(p) == key)
        if not paths or any(p not in paths for p, _, _ in notes):
            continue
        proposal_id = f"copilot-pr-{number}-{key}-{head[:12]}"
        if any(v["id"] == proposal_id for v in queue["vorschlaege"]):
            raise ValueError("Vorschlags-ID bereits vorhanden")
        files = []
        for p in paths:
            op = changes[p]
            if op not in {"A", "M", "D"}:
                raise ValueError("Unbekannter Änderungstyp")
            for ref in ([base] if op == "D" else [head] if op == "A" else [base, head]):
                if not git("ls-tree", ref, "--", p).startswith("100644 blob "):
                    raise ValueError("Datei ist kein reguläres Dokument")
            if op == "A":
                deletions.append({"path": p})
            else:
                add(p, blob(base, p))
            files.append({"pfad": p, "aenderung": op, "stand": head if op != "D" else base})
        is_place = key.startswith("bs")
        reason = "\n".join(n[1] for n in notes)
        queue["vorschlaege"].append({
            "id": proposal_id, "art": "stelle" if is_place else "regel",
            "stellen_id" if is_place else "dokument_id": key,
            "titel": f"{'Stelle' if is_place else 'Regel'} {key} aus PR #{number}",
            "status": "von_copilot_abgelehnt", "bemerkung": reason[:1450],
            "fundstellen": [notes[0][2], f"https://github.com/{REPO}/pull/{number}/files/{head}"],
            "pr": number, "commit": head, "basis": base, "dateien": files,
            "reviewkommentare": [url for _, _, url in notes],
        })
    if additions or deletions:
        data = (json.dumps(queue, indent=2, ensure_ascii=False) + "\n").encode()
        if len(data) > 1500000 or len(queue["vorschlaege"]) > 5000:
            raise ValueError("Vorschlagsdatei überschreitet das Limit der Redaktion")
        add(QUEUE, data)
    return {"additions": additions, "deletions": deletions}


def run(number):
    pr = pr_state(number)
    if not pr or pr["head"]["repo"]["full_name"] != REPO or pr["head"]["ref"] == "main":
        return
    head = pr["head"]["sha"]
    notes = findings(number, head)
    if not notes:
        return
    git("fetch", "--no-tags", "origin", f"refs/pull/{number}/head")
    base = git("merge-base", pr["base"]["sha"], head)
    changes = prepare(number, base, head, notes)
    if not changes["additions"]:
        return
    result = api("graphql", {"query": MUTATION, "variables": {"input": {
        "branch": {"repositoryNameWithOwner": REPO, "branchName": pr["head"]["ref"]},
        "expectedHeadOid": head, "fileChanges": changes,
        "message": {"headline": "Von Copilot abgelehnte Datensätze der Redaktion vorlegen"},
    }}})
    if result.get("errors"):
        raise RuntimeError("PR-Commit abgelehnt. Aktuellen Stand erneut prüfen.")
    oid = result["data"]["createCommitOnBranch"]["commit"]["oid"]
    process({"number": number, "pull_request": {"head": {"sha": oid}}})


if __name__ == "__main__":
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    if "workflow_run" in event:
        run_info = event["workflow_run"]
        candidates = run_info["pull_requests"] or pages(f"repos/{REPO}/pulls")
        for pr in candidates:
            if pr["head"]["ref"] == run_info["head_branch"]:
                run(int(pr["number"]))
    else:
        run(int(event["inputs"]["pr"]))
