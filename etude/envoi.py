"""M-150 : tout le travail est-il sur GitHub ? `python -m etude.envoi`, à la fin de chaque lot.

1. Recopie les réponses de l'auteur (`sorties/tables/validation*_reponses.*`, que git ne suit pas) dans `reponses/`, que git suit.
2. Dit ce qui n'est pas enregistré, ce qui n'est pas envoyé, et compare le dernier enregistrement d'ici avec celui de GitHub.
N'enregistre rien et n'envoie rien : il contrôle."""

from __future__ import annotations

import subprocess
import sys

from .chemins import ETUDE_DIR, SORTIES

REPONSES = ETUDE_DIR / "reponses"


def copier(source=SORTIES, cible=REPONSES) -> list[str]:
    """Les fichiers de réponses nouveaux ou changés, recopiés tels quels. Rien n'est jamais retiré de la cible."""
    cible.mkdir(exist_ok=True)
    out = []
    for f in sorted([*source.glob("validation*reponses.*"), *(source / "tables").glob("validation*reponses.*")]):
        g, b = cible / f.name, f.read_bytes()
        if not g.exists() or g.read_bytes() != b:
            g.write_bytes(b)
            out.append(f.name)
    return out


def _git(*a: str) -> str:
    r = subprocess.run(["git", *a], cwd=ETUDE_DIR, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(f"git {' '.join(a)} : {r.stderr.strip()}")
    return r.stdout.strip()


def bilan(modifies: str, ici: str, github: str) -> list[str]:
    """Ce qui manque sur GitHub ; une liste vide si tout y est."""
    m = [x for x in modifies.splitlines() if x.strip()]
    out = [f"{len(m)} fichiers non enregistrés : " + ", ".join(x[3:] for x in m[:8])] if m else []
    if ici != github:
        out.append(f"GitHub n'a pas le dernier enregistrement (ici {ici[:7]}, là-bas {github[:7] or 'rien'})")
    return out


def main() -> None:
    n = copier()
    print("réponses recopiées :", ", ".join(n) or "aucune nouvelle")
    b = _git("rev-parse", "--abbrev-ref", "HEAD")
    manque = bilan(_git("status", "--porcelain"), _git("rev-parse", "HEAD"), _git("ls-remote", "origin", f"refs/heads/{b}").split("\t")[0])
    print(*(manque or [f"tout est sur GitHub, branche {b}"]), sep="\n")
    sys.exit(bool(manque))


if __name__ == "__main__":
    main()
