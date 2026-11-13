"""Où l'étude lit et écrit.

Les données brutes sont celles du projet (`data/raw/` du dossier parent), en lecture seule :
leur provenance et leurs licences sont notées dans `data/SOURCES.md` du projet. Un autre
emplacement se donne par la variable d'environnement CORAN_RAW.
"""

from __future__ import annotations

import os
from pathlib import Path

ETUDE_DIR = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("CORAN_RAW", ETUDE_DIR.parent / "data" / "raw"))
CACHE = ETUDE_DIR / "cache"
SORTIES = ETUDE_DIR / "sorties"
