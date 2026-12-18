"""Second moteur (JOURNAL M-49, M-52, M-102) : chaque racine, ses bases et ses صيغ, sur le Coran entier.

M-102 (l'auteur) : la صيغة est la forme écrite ; la racine est l'ensemble de ses صيغ ; la base (la forme sans ses lettres
ni pronoms collés, M-46) est une catégorie d'analyse qui regroupe des صيغ. Une racine → ses bases (`Racine.sigha`, nom
gardé dans le code : la liste des bases) → leurs صيغ (`Sigha.formes`). Une base s'affiche par sa صيغة la plus
fréquente. Puis les substitutions des متشابهات (`tachabuh_*.csv`, couples de formes alignées non identiques de même
racine), chacune « même base » ou « autre base »,
comparées à la part attendue si l'on tirait deux occurrences de formes différentes de la racine selon leurs
fréquences. Notions : forme, racine, base. Description seulement ; le hasard est une marque (M-22).
"""

from __future__ import annotations

import collections
import math
from dataclasses import dataclass, field

TRANCHES_SIGHA = ("1", "2", "3-4", "5-9", "10-19", "20 +")
PAIRES_MIN = 10          # comparaison racine par racine à partir de 10 paires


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
    attendu_meme: float | None                  # part attendue de « même صيغة » (formes différentes tirées au hasard)
    paires: int = 0                             # paires des متشابهات où deux formes de la racine se font face
    paires_meme: int = 0                        # dont même صيغة (une lettre ou un pronom change)
    couples: list[dict] = field(default_factory=list)   # couples de صيغ (ou de formes d'une même صيغة) et leurs paires
    mobilisees: int = 0                         # صيغ de l'ensemble présentes dans au moins une substitution
    p: float | None = None                      # valeur p binomiale de l'écart observé / attendu (marque)
    q: float | None = None                      # après Benjamini-Hochberg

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

    @property
    def part_meme(self) -> float | None:
        return self.paires_meme / self.paires if self.paires else None

    @property
    def marque(self) -> str:
        if self.q is None or self.q > 0.05:
            return ""
        return "plus de même صيغة qu'attendu" if self.part_meme > self.attendu_meme else "moins de même صيغة qu'attendu"


def tranche_sigha(n: int) -> str:
    return "1" if n == 1 else "2" if n == 2 else "3-4" if n <= 4 else "5-9" if n <= 9 else "10-19" if n <= 19 else "20 +"


def attendu_meme(formes: collections.Counter, base_de: dict[str, str]) -> float | None:
    """Part attendue de « même صيغة » parmi deux occurrences de formes différentes tirées selon les fréquences."""
    n = sum(formes.values())
    diff = n * n - sum(v * v for v in formes.values())
    if diff <= 0:
        return None
    par_base = collections.defaultdict(list)
    for f, v in formes.items():
        par_base[base_de[f]].append(v)
    meme = sum(sum(vs) ** 2 - sum(v * v for v in vs) for vs in par_base.values())
    return meme / diff


def ensembles(units) -> tuple[dict[str, Racine], dict[tuple[str, str], str]]:
    """Les ensembles de toutes les racines du Coran. Rend aussi (forme, racine) -> base, pour lire les substitutions."""
    u = units[units["root"].notna() & (units["kind"] == "root")]
    fb = collections.defaultdict(collections.Counter)       # (forme, racine) -> bases
    for f, r, b in zip(u["form"], u["root"], u["base"]):
        fb[(f, r)][b] += 1
    base_de = {k: c.most_common(1)[0][0] for k, c in fb.items()}
    par = collections.defaultdict(lambda: {"f": collections.Counter(), "s": set(),
                                           "b": collections.defaultdict(lambda: [collections.Counter(), set()])})
    for f, r, s in zip(u["form"], u["root"], u["sura"]):
        d = par[r]
        d["f"][f] += 1
        d["s"].add(int(s))
        b = d["b"][base_de[(f, r)]]
        b[0][f] += 1
        b[1].add(int(s))
    out = {}
    for r, d in par.items():
        sig = [Sigha(b, c.most_common(1)[0][0], sum(c.values()), s, c) for b, (c, s) in d["b"].items()]
        sig.sort(key=lambda x: (-x.occurrences, x.affichage))
        out[r] = Racine(r, sum(d["f"].values()), d["s"], d["f"], sig,
                        attendu_meme(d["f"], {f: base_de[(f, r)] for f in d["f"]}))
    return out, base_de


def binom_p(k: int, n: int, p: float) -> float:
    """Valeur p bilatérale exacte (somme des issues pas plus probables que k)."""
    if n == 0 or p is None:
        return 1.0
    p = min(max(p, 1e-12), 1 - 1e-12)
    lp = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * math.log(p) + (n - i) * math.log(1 - p)
          for i in range(n + 1)]
    ref = lp[k] + 1e-9
    return min(1.0, sum(math.exp(x) for x in lp if x <= ref))


def bh(ps: list[float]) -> list[float]:
    m = len(ps)
    ordre = sorted(range(m), key=lambda i: ps[i])
    q, prec = [0.0] * m, 1.0
    for rang in range(m, 0, -1):
        i = ordre[rang - 1]
        prec = min(prec, ps[i] * m / rang)
        q[i] = prec
    return q


def substitutions(ens: dict[str, Racine], base_de: dict[tuple[str, str], str], tachabuh: list[dict]) -> dict:
    """Range les couples de même racine de la table تشابه dans les ensembles. Rend les comptes de contrôle."""
    nature_differe, inconnues = 0, 0
    for r in ens.values():
        r.paires = r.paires_meme = r.mobilisees = 0
        r.p = r.q = None
        r.couples = []
    agg = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, []]))
    for t in tachabuh:
        r = t.get("racine") or ""
        if r not in ens:
            continue
        f1, f2, n = t["forme_1"], t["forme_2"], int(t["paires"])
        if (f1, r) not in base_de or (f2, r) not in base_de:
            inconnues += n
            continue
        b1, b2 = base_de[(f1, r)], base_de[(f2, r)]
        meme = b1 == b2
        if meme != (t["nature"] == "base"):
            nature_differe += n
        R = ens[r]
        R.paires += n
        R.paires_meme += n if meme else 0
        cle = (b1,) if meme else tuple(sorted((b1, b2)))
        a = agg[r][cle]
        a[0] += n
        a[1].append((f1, f2, n, t.get("exemples", "")))
    for r, cs in agg.items():
        R = ens[r]
        aff = {s.base: s.affichage for s in R.sigha}
        mob = set()
        for cle, (n, fs) in sorted(cs.items(), key=lambda x: -x[1][0]):
            mob.update(cle)
            fs.sort(key=lambda x: -x[2])
            R.couples.append({"sigha": [aff[b] for b in cle], "meme": len(cle) == 1, "paires": n,
                              "formes": [(f1, f2, k) for f1, f2, k, _ in fs[:6]],
                              "exemples": " ".join(fs[0][3].split()[:6])})
        R.mobilisees = len(mob)
    testees = [R for R in ens.values() if R.paires >= PAIRES_MIN and R.attendu_meme is not None]
    for R in testees:
        R.p = binom_p(R.paires_meme, R.paires, R.attendu_meme)
    for R, q in zip(testees, bh([R.p for R in testees])):
        R.q = q
    tot = sum(R.paires for R in ens.values())
    att = sum(R.paires * R.attendu_meme for R in ens.values() if R.paires and R.attendu_meme is not None)
    return {"paires": tot, "paires_meme": sum(R.paires_meme for R in ens.values()),
            "attendu_meme": att / tot if tot else None, "nature_differe": nature_differe, "inconnues": inconnues,
            "racines_testees": len(testees),
            "marques_plus": sum(R.marque.startswith("plus") for R in testees),
            "marques_moins": sum(R.marque.startswith("moins") for R in testees)}


def resume(ens: dict[str, Racine]) -> dict:
    rs = list(ens.values())
    avec = [R for R in rs if R.paires]
    return {"racines": len(rs), "occurrences": sum(R.occurrences for R in rs),
            "sigha": sum(len(R.formes) for R in rs), "bases": sum(len(R.sigha) for R in rs),
            "formes": sum(len(R.formes) for R in rs),
            "par_sigha": {t: sum(tranche_sigha(len(R.formes)) == t for R in rs) for t in TRANCHES_SIGHA},
            "par_bases": {t: sum(tranche_sigha(len(R.sigha)) == t for R in rs) for t in TRANCHES_SIGHA},
            "racines_une_sigha": sum(len(R.formes) == 1 for R in rs),
            "racines_une_base": sum(len(R.sigha) == 1 for R in rs),
            "racines_en_substitution": len(avec),
            "occurrences_racines_en_substitution": sum(R.occurrences for R in avec),
            "bases_mobilisees": sum(R.mobilisees for R in avec),
            "bases_des_racines_en_substitution": sum(len(R.sigha) for R in avec)}


def table_racines(ens: dict[str, Racine]):
    import pandas as pd
    rows = [{"racine": R.racine, "occurrences": R.occurrences, "sourates": len(R.sourates), "sigha": len(R.formes),
             "sigha_dominante": R.formes.most_common(1)[0][0], "part_sigha_dominante": round(R.part_sigha_dominante, 3),
             "bases": len(R.sigha), "base_dominante": R.sigha[0].affichage, "part_base_dominante": round(R.part_dominante, 3),
             "liberte_bits": round(R.liberte, 3), "bases_pour_80": R.pour_80, "paires": R.paires,
             "paires_meme_base": R.paires_meme,
             "part_meme": None if R.part_meme is None else round(R.part_meme, 3),
             "attendu_meme": None if R.attendu_meme is None else round(R.attendu_meme, 3),
             "q": None if R.q is None else round(R.q, 4), "marque": R.marque, "bases_mobilisees": R.mobilisees}
            for R in sorted(ens.values(), key=lambda R: (-R.paires, -R.occurrences))]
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
