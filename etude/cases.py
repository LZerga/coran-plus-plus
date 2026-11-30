"""Second moteur (JOURNAL M-49, M-53) : les cases qui varient et les ensembles où elles puisent.

Une case : le trou d'un cadre « x … y » ancré (M-34), ou le mot avant / après une formule (M-48). Chaque remplissage est
rangé : un mot à racine (racine, صيغة = base), un mot sans racine, plusieurs mots, le bord. Parmi les couples de
remplissages différents d'un mot à racine : même racine (تشابه), dont même صيغة, ou autre racine (اختلاف). Contrôle :
les remplissages à racine rebattus entre les cases de même sorte. Description seulement ; le hasard est une marque.
"""

from __future__ import annotations

import collections
from dataclasses import dataclass, field

import numpy as np

BORD = "bord"
SANS, PLUSIEURS, VIDE = "sans racine", "plusieurs mots", "vide"
SORTES_CASE = ("un seul ensemble", "un ensemble dominant", "dispersée", "pas assez")
TEXTES_MIN = 3


@dataclass
class Case:
    sorte: str                                   # « cadre », « avant », « après »
    fixe: str                                    # la partie fixe : « x … y » ou la formule
    textes: int
    remplissages: collections.Counter            # remplissage -> nombre
    refs: dict[str, list[str]] = field(default_factory=dict)   # remplissage -> références (exemples)
    # rempli par mesurer()
    etendu: dict = field(default_factory=dict)  # M-54 : lecture étendue (remplissages de plusieurs mots)
    a_racine: collections.Counter = field(default_factory=collections.Counter)   # forme -> nombre (mots à racine)
    racines: collections.Counter = field(default_factory=collections.Counter)
    autres: collections.Counter = field(default_factory=collections.Counter)     # sans racine / plusieurs mots / bord
    couples: int = 0                             # couples de remplissages différents à racine (pondérés)
    meme_racine: int = 0
    meme_sigha: int = 0

    @property
    def part_meme_racine(self) -> float | None:
        return self.meme_racine / self.couples if self.couples else None

    @property
    def dominante(self) -> tuple[str, float] | None:
        if not self.racines:
            return None
        r, n = self.racines.most_common(1)[0]
        return r, n / sum(self.racines.values())

    @property
    def genre(self) -> str:
        if len(self.a_racine) < 2:
            return "pas assez"
        if len(self.racines) == 1:
            return "un seul ensemble"
        return "un ensemble dominant" if self.dominante[1] >= 0.5 else "dispersée"

    @property
    def famille(self) -> str:
        return "cadre" if self.sorte == "cadre" else "formule"


def correspondance(textes) -> tuple[dict[str, tuple[str | None, str]], int]:
    """forme -> (racine, base), d'après les cases du corpus (la plus fréquente) ; rend aussi le nombre de formes ambiguës."""
    c = collections.defaultdict(collections.Counter)
    for t in textes:
        for e in t.seg.els:
            c[e.form][(e.root if e.kind == "root" else None, e.base)] += 1
    return {f: v.most_common(1)[0][0] for f, v in c.items()}, sum(len(v) > 1 for v in c.values())


def ranger(rem: str, rb: dict) -> tuple[str, str | None, str | None]:
    """(sorte, racine, base) d'un remplissage."""
    if rem in (BORD, "⟨début⟩", "⟨fin⟩"):
        return BORD, None, None
    if rem == "Ø":                                       # trou vide : x et y se touchent
        return VIDE, None, None
    if " " in rem:
        return PLUSIEURS, None, None
    r, b = rb.get(rem, (None, None))
    return ("racine", r, b) if r else (SANS, None, None)


def mesurer(c: Case, rb: dict) -> Case:
    c.a_racine, c.racines, c.autres = collections.Counter(), collections.Counter(), collections.Counter()
    base = {}
    for rem, n in c.remplissages.items():
        s, r, b = ranger(rem, rb)
        if s == "racine":
            c.a_racine[rem] += n
            c.racines[r] += n
            base[rem] = (r, b)
        else:
            c.autres[s] += n
    N = sum(c.a_racine.values())
    c.couples = N * N - sum(v * v for v in c.a_racine.values())
    par_r, par_b = collections.defaultdict(list), collections.defaultdict(list)
    for f, v in c.a_racine.items():
        par_r[base[f][0]].append(v)
        par_b[base[f]].append(v)
    c.meme_racine = sum(sum(vs) ** 2 - sum(v * v for v in vs) for vs in par_r.values())
    c.meme_sigha = sum(sum(vs) ** 2 - sum(v * v for v in vs) for vs in par_b.values())
    return c


def cases_cadres(cadres, F, Q: set[str], refs_de) -> list[Case]:
    out = []
    for cd in cadres:
        if cd.frequents or len(cd.occ) < TEXTES_MIN or all(w in Q for w in cd.x + cd.y):
            continue
        rem = collections.Counter()
        refs = collections.defaultdict(list)
        for k in sorted(cd.occ):
            x = cd.remplissage(F, k)
            rem[x] += 1
            if len(refs[x]) < 3:
                refs[x].append(refs_de(k))
        out.append(Case("cadre", str(cd), len(cd.occ), rem, dict(refs)))
    return out


def cases_formules(fs) -> list[Case]:
    out = []
    for f in fs:
        if f.courte or f.textes < TEXTES_MIN:
            continue
        for sorte, cnt in (("avant", f.avant), ("après", f.apres)):
            rem = collections.Counter()
            for w, n in cnt.items():
                rem[BORD if w.startswith("⟨") else w] += n
            out.append(Case(sorte, f.texte, f.textes, rem, {"": f.refs[:12]}))
    return out


def controle(cases: list[Case], rb: dict, tirages: int = 200, graine: int = 20261130) -> dict:
    """Rebat les remplissages à racine entre les cases d'une même famille ; part « même racine » et cases « un seul
    ensemble », observées et au hasard."""
    out = {}
    for fam in ("cadre", "formule"):
        cs = [c for c in cases if c.famille == fam]
        formes, case_id = [], []
        for i, c in enumerate(cs):
            for f, n in c.a_racine.items():
                formes += [f] * n
                case_id += [i] * n
        if not formes:
            continue
        fid = {f: j for j, f in enumerate(sorted(set(formes)))}
        rid = {r: j for j, r in enumerate(sorted({rb[f][0] for f in fid}))}
        F = np.array([fid[f] for f in formes])
        R_of_f = np.array([rid[rb[f][0]] for f in sorted(fid, key=fid.get)])
        C = np.array(case_id)
        nC = len(cs)

        def mesure(Fp):
            Rp = R_of_f[Fp]
            n = np.bincount(C, minlength=nC).astype(float)
            cle_f, cf = np.unique(C * len(fid) + Fp, return_counts=True)
            sf = np.bincount(cle_f // len(fid), weights=cf.astype(float) ** 2, minlength=nC)
            cle_r, cr = np.unique(C * len(rid) + Rp, return_counts=True)
            sr = np.bincount(cle_r // len(rid), weights=cr.astype(float) ** 2, minlength=nC)
            nr = np.bincount(cle_r // len(rid), minlength=nC)
            nf = np.bincount(cle_f // len(fid), minlength=nC)
            # même racine, formes différentes : Σ_r (n_r² − Σ_{f∈r} n_f²) = Σ_r n_r² − Σ_f n_f²
            couples, meme = (n * n - sf).sum(), (sr - sf).sum()
            seul = int(((nr == 1) & (nf >= 2)).sum())
            return meme / couples if couples else 0.0, seul

        obs = mesure(F)
        rng = np.random.default_rng(graine)
        parts, seuls = [], []
        for _ in range(tirages):
            p, s = mesure(rng.permutation(F))
            parts.append(p)
            seuls.append(s)
        parts, seuls = np.array(parts), np.array(seuls)
        out[fam] = {"cases": nC, "remplissages_a_racine": len(formes), "tirages": tirages, "graine": graine,
                    "part_meme_racine": obs[0], "hasard_part_moyenne": float(parts.mean()),
                    "hasard_part_max": float(parts.max()), "p_part": float((1 + (parts >= obs[0]).sum()) / (tirages + 1)),
                    "un_seul_ensemble": obs[1], "hasard_seul_moyenne": float(seuls.mean()),
                    "hasard_seul_max": int(seuls.max()), "p_seul": float((1 + (seuls >= obs[1]).sum()) / (tirages + 1))}
    return out


def resume(cases: list[Case], ambigues: int) -> dict:
    out = {"formes_ambigues": ambigues}
    for fam in ("cadre", "formule"):
        cs = [c for c in cases if c.famille == fam]
        tot = collections.Counter()
        for c in cs:
            tot["racine"] += sum(c.a_racine.values())
            tot.update(c.autres)
        cp = sum(c.couples for c in cs)
        out[fam] = {"cases": len(cs), "genres": {g: sum(c.genre == g for c in cs) for g in SORTES_CASE},
                    "remplissages": dict(tot), "couples": cp,
                    "meme_racine": sum(c.meme_racine for c in cs) / cp if cp else None,
                    "meme_sigha": sum(c.meme_sigha for c in cs) / cp if cp else None}
    return out


def _cols_etendu(c: Case) -> dict:
    e = c.etendu
    if not e:
        return {"genre_etendu": "", "racine_principale_etendue": "", "part_principale_etendue": None,
                "part_partage_etendue": None, "plusieurs_avec_principale": None}
    return {"genre_etendu": e["genre"], "racine_principale_etendue": e["racine"] or "",
            "part_principale_etendue": round(e["part"], 3) if e["racine"] else None,
            "part_partage_etendue": round(e["partage"] / e["couples"], 3) if e["couples"] else None,
            "plusieurs_avec_principale": e["plusieurs_avec_principale"]}


def table(cases: list[Case]):
    import pandas as pd
    top = lambda c, n=10: " | ".join(f"{w} ({v})" for w, v in c.most_common(n))  # noqa: E731
    rows = []
    for c in cases:
        d = c.dominante
        rows.append({"sorte": c.sorte, "partie_fixe": c.fixe, "textes": c.textes,
                     "remplissages": sum(c.remplissages.values()), "differents": len(c.remplissages),
                     "racines": len(c.racines), "genre": c.genre, "racine_dominante": d[0] if d else "",
                     "part_dominante": round(d[1], 3) if d else None,
                     "part_meme_racine": None if c.part_meme_racine is None else round(c.part_meme_racine, 3),
                     "part_meme_sigha": round(c.meme_sigha / c.couples, 3) if c.couples else None,
                     "sans_racine": c.autres[SANS], "plusieurs_mots": c.autres[PLUSIEURS], "vide": c.autres[VIDE],
                     "bord": c.autres[BORD],
                     **_cols_etendu(c), "remplissages_detail": top(c.remplissages), "racines_detail": top(c.racines)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- M-54 : remplissages de plusieurs mots, par racine

def racines_de(rem: str, rb: dict) -> frozenset:
    if rem in (BORD, "Ø") or rem.startswith("⟨"):
        return frozenset()
    return frozenset(rb[w][0] for w in rem.split() if w in rb and rb[w][0])


def _partage(noms: list[str], poids: np.ndarray, rac: dict[str, frozenset]) -> tuple[float, float, str | None, float, int]:
    """(couples, couples qui partagent une racine, racine principale, sa part, remplissages à racine différents)."""
    keep = [i for i, s in enumerate(noms) if rac[s]]
    if not keep:
        return 0.0, 0.0, None, 0.0, 0
    noms = [noms[i] for i in keep]
    w = poids[keep].astype(float)
    rs = sorted(set().union(*(rac[s] for s in noms)))
    idx = {r: j for j, r in enumerate(rs)}
    M = np.zeros((len(noms), len(rs)))
    for i, s in enumerate(noms):
        for r in rac[s]:
            M[i, idx[r]] = 1
    N = w.sum()
    couples = N * N - (w * w).sum()
    S = (M @ M.T) > 0
    partage = w @ S @ w - (w * w).sum()
    par_r = w @ M
    j = int(par_r.argmax())
    return couples, partage, rs[j], float(par_r[j] / N), len(noms)


def genre_de(part: float, n: int) -> str:
    if n < 2:
        return "pas assez"
    return "un seul ensemble" if part >= 1 - 1e-9 else "un ensemble dominant" if part >= 0.5 else "dispersée"


def etendre(c: Case, rb: dict) -> dict:
    """Lecture étendue d'une case (M-54) ; rend un dict rangé aussi dans `c.etendu`."""
    rac = {s: racines_de(s, rb) for s in c.remplissages}
    noms = list(c.remplissages)
    w = np.array([c.remplissages[s] for s in noms])
    couples, partage, r, part, n = _partage(noms, w, rac)
    multi = [(s, k) for s, k in c.remplissages.items() if " " in s]
    c.etendu = {"couples": couples, "partage": partage, "racine": r, "part": part, "genre": genre_de(part, n),
                "plusieurs": sum(k for _, k in multi), "plusieurs_a_racine": sum(k for s, k in multi if rac[s]),
                "plusieurs_avec_principale": sum(k for s, k in multi if r in rac[s]), "racines": rac}
    return c.etendu


def controle_etendu(cases: list[Case], rb: dict, tirages: int = 100, graine: int = 20261130) -> dict:
    cs = [c for c in cases if c.famille == "cadre"]
    noms = sorted({s for c in cs for s in c.remplissages})
    sid = {s: i for i, s in enumerate(noms)}
    rac = {s: racines_de(s, rb) for s in noms}
    occ = np.array([sid[s] for c in cs for s, k in c.remplissages.items() for _ in range(k)])
    bornes = np.cumsum([0] + [sum(c.remplissages.values()) for c in cs])

    def mesure(o):
        tot = part = 0.0
        seul = 0
        for i in range(len(cs)):
            u, k = np.unique(o[bornes[i]:bornes[i + 1]], return_counts=True)
            cp, pt, _, p, n = _partage([noms[x] for x in u], k, rac)
            tot, part = tot + cp, part + pt
            seul += genre_de(p, n) == "un seul ensemble"
        return part / tot if tot else 0.0, seul

    obs = mesure(occ)
    rng = np.random.default_rng(graine)
    h = [mesure(rng.permutation(occ)) for _ in range(tirages)]
    parts, seuls = np.array([x[0] for x in h]), np.array([x[1] for x in h])
    return {"cases": len(cs), "tirages": tirages, "graine": graine, "part_partage": obs[0],
            "hasard_part_moyenne": float(parts.mean()), "hasard_part_max": float(parts.max()),
            "p_part": float((1 + (parts >= obs[0]).sum()) / (tirages + 1)),
            "un_seul_ensemble": obs[1], "hasard_seul_moyenne": float(seuls.mean()), "hasard_seul_max": int(seuls.max()),
            "p_seul": float((1 + (seuls >= obs[1]).sum()) / (tirages + 1))}


def resume_etendu(cases: list[Case]) -> dict:
    cs = [c for c in cases if c.famille == "cadre"]
    e = [c.etendu for c in cs]
    return {"genres": {g: sum(x["genre"] == g for x in e) for g in SORTES_CASE},
            "plusieurs": sum(x["plusieurs"] for x in e), "plusieurs_a_racine": sum(x["plusieurs_a_racine"] for x in e),
            "plusieurs_avec_principale": sum(x["plusieurs_avec_principale"] for x in e),
            "genres_avant": {g: sum(c.genre == g for c in cs) for g in SORTES_CASE}}
