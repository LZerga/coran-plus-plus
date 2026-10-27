"""Rewrite the report from v2/sorties/resultats.pkl without recomputing."""
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coranpp2 import report  # noqa: E402

out = Path(__file__).resolve().parent / "sorties"
report.build(pickle.loads((out / "resultats.pkl").read_bytes()), out / "rapport.html")
