"""Verifiziert ausschließlich die reproduzierbare Vollmigration aus dem Zielbranch."""
import re
from pathlib import Path
import subprocess
import sys
import tempfile

OLD_MD = re.compile(r"(?:Vereinbarungen|Weisungen)/br[1-9]\d*/dokument\.md\Z")
NEW_MD = re.compile(r"(?:Vereinbarungen|Weisungen)/r[1-9]\d*/dokument\.md\Z")


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), "-c", "core.hooksPath=/dev/null", *args],
        text=True,
    )


def namenswechsel_pruefen(root, base, merged):
    """False für normale PRs; reine Vollmigration muss exakt dem vertrauenswürdigen Generator entsprechen."""
    changed = {}
    raw = git(root, "diff", "--no-renames", "--name-status", "-z", base, merged, "--",
              "Vereinbarungen", "Weisungen").strip("\0").split("\0")
    for status, path in zip(raw[0::2], raw[1::2]):
        changed[path] = status
    if not any(status == "D" and OLD_MD.fullmatch(path) and
               changed.get(re.sub(r"/br(?=[1-9]\d*/)", "/r", path, count=1)) == "A"
               for path, status in changed.items()):
        return False

    # Modelle nur aus dem vertrauenswürdigen Codeverzeichnis ausführen, nie aus dem PR.
    trusted = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as td:
        expected = Path(td) / "basis"
        git(root, "worktree", "add", "--detach", str(expected), base)
        try:
            for filename in ("regel_ids_migrieren.py", "regel_links_migrieren.py"):
                subprocess.run([sys.executable, "-B", str(trusted / filename),
                                "--root", str(expected), "--schreiben"], check=True)
            git(expected, "add", "-A")
            tree = git(expected, "write-tree").strip()
            actual = git(root, "rev-parse", merged + "^{tree}").strip()
            if tree != actual:
                raise ValueError("ID-Migration muss dem vollständigen, unveränderten Migrationslauf entsprechen. Andere Änderungen bitte in einen eigenen PR legen.")
        finally:
            git(root, "worktree", "remove", "--force", str(expected))
    return True
