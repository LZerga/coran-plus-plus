"""Moteur 1 des racines (M-49, M-52, M-102, M-121) : chaque racine, ses bases et ses صيغ, sur le Coran entier, sans aucune
paire. Lu sur l'inventaire (`inventaire.construire`).

M-102 (l'auteur) : la صيغة est la forme écrite ; la racine est l'ensemble de ses صيغ ; la base (la forme sans ses lettres
ni pronoms collés, M-46) est une catégorie d'analyse qui regroupe des صيغ. Une racine → ses bases (`Racine.sigha`, nom
gardé dans le code : la liste des bases) → leurs صيغ (`Sigha.formes`). Une base s'affiche par sa صيغة la plus
fréquente. Les صيغ face à face dans les paires : moteur 2, `racines_paires`. Notions : forme, racine, base."""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass, field

TRANCHES_SIGHA = ("1", "2", "3-4", "5-9", "10-19", "20 +")
PLACES = ("début", "milieu", "fin", "seul")          # place dans le segment


@dataclass
class Sigha:
    base: str
    affichage: str
    occurrences: int
    sourates: set[int]
    formes: collections.Counter


@dataclass
class Racine:
    racine: str
    occurrences: int
    sourates: set[int]
    formes: collections.Counter                 # forme écrite -> occurrences
    sigha: list[Sigha]                          # par occurrences décroissantes
    places: dict[str, list[str]] = field(default_factory=dict)          # صيغة -> toutes ses références
    par_sourate: collections.Counter = field(default_factory=collections.Counter)
    avant: collections.Counter = field(default_factory=collections.Counter)            # mot avant, dans le segment
    apres: collections.Counter = field(default_factory=collections.Counter)
    racine_avant: collections.Counter = field(default_factory=collections.Counter)     # en sautant les mots sans racine
    racine_apres: collections.Counter = field(default_factory=collections.Counter)
    place: collections.Counter = field(default_factory=collections.Counter)

    @property
    def part_sigha_dominante(self) -> float:
        """M-102 : la part de la صيغة (forme écrite) la plus fréquente."""
        return self.formes.most_common(1)[0][1] / self.occurrences

    @property
    def part_dominante(self) -> float:
        return self.sigha[0].occurrences / self.occurrences

    @property
    def liberte(self) -> float:
        n = self.occurrences
        return -sum(s.occurrences / n * math.log2(s.occurrences / n) for s in self.sigha) if n else 0.0

    @property
    def pour_80(self) -> int:
        k, c = 0, 0
        for s in self.sigha:
            k, c = k + 1, c + s.occurrences
            if c >= 0.8 * self.occurrences:
                break
        return k


def tranche_sigha(n: int) -> str:
    return "1" if n == 1 else "2" if n == 2 else "3-4" if n <= 4 else "5-9" if n <= 9 else "10-19" if n <= 19 else "20 +"


def ensembles(inv) -> tuple[dict[str, Racine], dict[tuple[str, str], str]]:
    """Les ensembles de toutes les racines du Coran, lus sur l'inventaire. Rend aussi (forme, racine) -> base."""
    u = inv[inv["racine"] != ""]
    fb = collections.defaultdict(collections.Counter)       # (forme, racine) -> bases
    for f, r, b in zip(u["forme"], u["racine"], u["base"]):
        fb[(f, r)][b] += 1
    base_de = {k: c.most_common(1)[0][0] for k, c in fb.items()}
    out: dict[str, Racine] = {}
    bases = collections.defaultdict(lambda: collections.defaultdict(lambda: [collections.Counter(), set()]))
    for x in u.itertuples(index=False):
        R = out.get(x.racine)
        if R is None:
            R = out[x.racine] = Racine(x.racine, 0, set(), collections.Counter(), [])
        s = int(x.sourate)
        R.occurrences += 1
        R.sourates.add(s)
        R.formes[x.forme] += 1
        R.places.setdefault(x.forme, []).append(x.ref)
        R.par_sourate[s] += 1
        R.place["seul" if x.longueur == 1 else "début" if x.place == 0 else "fin" if x.place == x.longueur - 1 else "milieu"] += 1
        for c, v in ((R.avant, x.avant), (R.apres, x.apres), (R.racine_avant, x.racine_avant), (R.racine_apres, x.racine_apres)):
            if v:
                c[v] += 1
        b = bases[x.racine][base_de[(x.forme, x.racine)]]
        b[0][x.forme] += 1
        b[1].add(s)
    for r, d in bases.items():
        out[r].sigha = sorted((Sigha(b, c.most_common(1)[0][0], sum(c.values()), s, c) for b, (c, s) in d.items()),
                              key=lambda x: (-x.occurrences, x.affichage))
    return out, base_de


def resume(ens: dict[str, Racine]) -> dict:
    rs = list(ens.values())
    return {"racines": len(rs), "occurrences": sum(R.occurrences for R in rs),
            "sigha": sum(len(R.formes) for R in rs), "bases": sum(len(R.sigha) for R in rs),
            "formes": sum(len(R.formes) for R in rs),
            "par_sigha": {t: sum(tranche_sigha(len(R.formes)) == t for R in rs) for t in TRANCHES_SIGHA},
            "par_bases": {t: sum(tranche_sigha(len(R.sigha)) == t for R in rs) for t in TRANCHES_SIGHA},
            "racines_une_sigha": sum(len(R.formes) == 1 for R in rs),
            "racines_une_base": sum(len(R.sigha) == 1 for R in rs)}


def _premier(c: collections.Counter) -> str:
    return f"{c.most_common(1)[0][0]} ({c.most_common(1)[0][1]})" if c else ""


def table_racines(ens: dict[str, Racine]):
    import pandas as pd
    rows = [{"racine": R.racine, "occurrences": R.occurrences, "sourates": len(R.sourates), "sigha": len(R.formes),
             "sigha_dominante": R.formes.most_common(1)[0][0], "part_sigha_dominante": round(R.part_sigha_dominante, 3),
             "bases": len(R.sigha), "base_dominante": R.sigha[0].affichage, "part_base_dominante": round(R.part_dominante, 3),
             "liberte_bits": round(R.liberte, 3), "bases_pour_80": R.pour_80, "mot_avant": _premier(R.avant),
             "mot_apres": _premier(R.apres), "racine_avant": _premier(R.racine_avant), "racine_apres": _premier(R.racine_apres),
             **{f"place_{p}": R.place[p] for p in PLACES}}
            for R in sorted(ens.values(), key=lambda R: (-R.occurrences, R.racine))]
    return pd.DataFrame(rows)


def table_sigha(ens: dict[str, Racine]):
    import pandas as pd
    rows = [{"racine": R.racine, "base": s.affichage, "occurrences": s.occurrences, "sourates": len(s.sourates),
             "sigha": " | ".join(f"{f} ({v})" for f, v in s.formes.most_common())}
            for R in sorted(ens.values(), key=lambda R: -R.occurrences) for s in R.sigha]
    return pd.DataFrame(rows)


def coupures_ta(ens: dict[str, Racine]) -> int:
    """Limite connue de la base : bases dont une ت (devant un pronom) répond à une ة d'une autre base de la racine."""
    ta_marbuta, ta = chr(0x629), chr(0x62A)
    n = 0
    for R in ens.values():
        bs = {s.base for s in R.sigha}
        n += sum(any(ch == ta and s.base[:i] + ta_marbuta in bs for i, ch in enumerate(s.base)) for s in R.sigha)
    return n
