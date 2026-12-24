"""Replay all archived results and sensitivity analyses without model-provider APIs."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
for script in ("verify_archive.py", "robustness_audit.py", "matched_tie_audit.py"):
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT, check=True)
print("PASS: complete offline archive replay and robustness analyses.")
