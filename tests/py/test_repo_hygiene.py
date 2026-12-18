import base64
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[2]
# Owner's rule: no employer name anywhere in this public repo. Stored encoded so this file doesn't name it.
FORBIDDEN = base64.b64decode("bGFrZXNob3Jl").decode()


def test_no_employer_name_in_tracked_files():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    hits = []
    for name in filter(None, files):
        try:
            text = (ROOT / name).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if FORBIDDEN in text.lower():
            hits.append(name)
    assert hits == []
