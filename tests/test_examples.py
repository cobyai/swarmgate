"""The bundled examples are part of the pitch; keep them runnable."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_evidence_rejection_demo():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "examples/evidence-rejection/demo.py")],
        capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, proc.stderr
    assert '"verdict": "escalated"' in proc.stdout
    assert "number not found in inputs: 30" in proc.stdout
