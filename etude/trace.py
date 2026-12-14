"""La traçabilité de chaque page (M-93, M-95) : le texte, l'annotation, la forme, la version du code, la date.

Lu une fois par calcul (la version du texte dans le fichier Tanzil lui-même, les empreintes SHA-256 des deux fichiers
bruts, la version git du code, « modifié » si le code n'est pas enregistré)."""

from __future__ import annotations

import datetime
import functools
import hashlib
import re
import subprocess

from .chemins import ETUDE_DIR

FORME = ("forme telle qu'écrite, الشكل intérieur gardé, signes de récitation et de pause ôtés, voyelle finale à part "
         "(D-02, D-03, D-04) ; la واو collée en tête de mot est un mot à part (D-02)")
ANNOTATION = "Quranic Arabic Corpus 0.4 (copie mustafa0x/quran-morphology, 8f38b39)"


@functools.lru_cache(maxsize=1)
def code() -> str:
    """La version git du code de l'étude ; « (modifié) » si `etude/` ou `parametres.yaml` ne sont pas enregistrés."""
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ETUDE_DIR, capture_output=True,
                           text=True).stdout.strip()
        sale = subprocess.run(["git", "status", "--porcelain", "etude", "parametres.yaml"], cwd=ETUDE_DIR,
                              capture_output=True, text=True).stdout.strip()
        return (h or "inconnue") + (" (modifié)" if sale else "")
    except OSError:
        return "inconnue"


@functools.lru_cache(maxsize=1)
def sources() -> dict:
    """Le texte et l'annotation : nom, version lue dans le fichier, empreinte."""
    from . import corpus as C
    out = {}
    for cle, chemin in (("texte", C.TANZIL), ("annotation", C.MORPH)):
        if not chemin.exists():
            out[cle] = {"empreinte": "fichier absent"}
            continue
        b = chemin.read_bytes()
        out[cle] = {"empreinte": hashlib.sha256(b).hexdigest()}
        if cle == "texte":
            m = re.search(rb"Tanzil Quran Text \(([^,]+), Version ([^)]+)\)", b)
            out[cle]["nom"] = (f"Tanzil, texte {m.group(1).decode().lower()}, version {m.group(2).decode()} (lecture de "
                               "حفص)") if m else "Tanzil (version non lue)"
        else:
            out[cle]["nom"] = ANNOTATION
    return out


def pied() -> str:
    """Le pied commun des pages écrites par le calcul."""
    from html import escape as E
    s = sources()
    t, a = s.get("texte", {}), s.get("annotation", {})
    return (f"<footer class='trace'>Texte : {E(t.get('nom', ''))}, empreinte {E(t.get('empreinte', '')[:12])}… · "
            f"annotation : {E(a.get('nom', ''))}, empreinte {E(a.get('empreinte', '')[:12])}… · {E(FORME)} · "
            f"code {E(code())} · page écrite le {datetime.date.today().isoformat()}.</footer>")
