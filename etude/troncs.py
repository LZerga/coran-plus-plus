"""M-143 : le tronc à deux étages (décision de l'auteur, M-142 (2), solution C).

- **étage du haut, le tronc** : ce que les deux textes d'une paire ont en commun, chaque mot à racine écrit par sa racine, `[عذب] [ألم]` ; un mot
  sans racine reste tel quel ;
- **étage du bas, les branches** : la suite telle qu'elle est écrite dans chaque texte (`عَذَاب أَلِيم`, `عَذَابا أَلِيما`).

Lit `tables/seconde_lecture_<d>.csv` (colonnes `tronc`, `ecrit_a`, `ecrit_b`) et l'inventaire. Autour d'un tronc d'un seul tenant : tous les textes du
Coran qui le portent (M-139 : un texte peut être dans plusieurs arbres) ; en plusieurs morceaux : les textes de ses paires. Les parties communes
d'aujourd'hui (mots écrits pareil) ne changent pas. Description seulement.

M-145 : un tronc contenu dans un autre est relié à lui (`emboiter`) : `مِن [قبل] أَن [أتي]`, puis `مِن [قبل] أَن [أتي] [يوم] لَا`.

`python -m etude.troncs` : `tables/troncs_<d>.csv`, `tables/troncs.json`, page `troncs.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import dehors as D
from .chemins import SORTIES
from .contenus import SEP

DECOUPAGES = ("souple", "aya")
WAW = "و"


@dataclass
class Tronc:
    cle: str
    paires: int = 0
    sans_partie: int = 0                                # ses paires qui n'avaient pas de partie commune écrite pareil
    croisees: int = 0
    des_paires: set = field(default_factory=set)        # les textes de ses paires
    textes: dict = field(default_factory=dict)          # texte -> la suite telle qu'il l'écrit
    sous: str = ""                                      # M-145 : le plus long tronc montré qu'il contient
    aussi: list = field(default_factory=list)           # les autres troncs montrés qu'il contient, sans ceux que `sous` contient déjà
    longs: list = field(default_factory=list)           # les troncs placés sous lui, le plus porté d'abord
    fondu: bool = False                                 # il n'ajoute qu'une واو seule à `sous` : pas un étage

    @property
    def mots(self) -> list[str]:
        return self.cle.replace(SEP, " ").split()

    @property
    def racines(self) -> int:
        return sum(m.startswith("[") for m in self.mots)

    @property
    def continu(self) -> bool:
        return SEP not in self.cle

    @property
    def branches(self) -> list[tuple[str, list[str]]]:
        """[(la suite écrite, ses textes)], la plus fréquente d'abord."""
        g = collections.defaultdict(list)
        for t, e in self.textes.items():
            g[e].append(t)
        return sorted(g.items(), key=lambda x: (-len(x[1]), x[0]))


def suite(mots: list) -> tuple[str, ...]:
    return tuple(f"[{m.racine}]" if m.racine else m.forme for m in mots)


def arbres(lignes: list[dict], L: dict) -> dict[str, Tronc]:
    """`lignes` : les paires de la seconde lecture ; `L` : {texte : D.Texte}."""
    out: dict[str, Tronc] = {}
    for x in lignes:
        if not x["tronc"]:
            continue
        t = out.setdefault(x["tronc"], Tronc(x["tronc"]))
        t.paires += 1
        t.sans_partie += not x["partie_1"]
        t.croisees += x["forme_2"] == "croisée"
        for k in "ab":
            t.des_paires.add(x[f"texte_{k}"])
            t.textes.setdefault(x[f"texte_{k}"], x[f"ecrit_{k}"])
    continus = {tuple(t.mots): t for t in out.values() if t.continu}
    longueurs = sorted({len(c) for c in continus})
    for cle, t in L.items():
        s = suite(t.tous)
        for i in range(len(s)):
            for n in longueurs:
                if i + n > len(s):
                    break
                a = continus.get(s[i:i + n])
                if a is not None:
                    a.textes.setdefault(cle, " ".join(m.forme for m in t.tous[i:i + n]))
    return out


def montre(t: Tronc) -> bool:
    """Un arbre à montrer : au moins deux mots, dont un à racine, et au moins trois textes. Les autres sont dans la table.
    La واو seule ne fait pas le second mot (M-135)."""
    return sum(m != WAW for m in t.mots) >= 2 and t.racines >= 1 and len(t.textes) >= 3


def places(p: list[tuple[str, ...]], t: list[tuple[str, ...]]) -> tuple[int, ...] | None:
    """Les places, dans le tronc `t`, des mots du tronc `p` contenu en lui : chaque morceau de `p` d'un seul tenant dans un morceau de `t`, dans le
    même ordre. None s'il n'y est pas."""
    plat, bloc = [], []
    for n, m in enumerate(t):
        plat += m
        bloc += [n] * len(m)
    out, i = [], 0
    for m in p:
        while i + len(m) <= len(plat) and not (tuple(plat[i:i + len(m)]) == m and bloc[i] == bloc[i + len(m) - 1]):
            i += 1
        if i + len(m) > len(plat):
            return None
        out += range(i, i + len(m))
        i += len(m)
    return tuple(out)


def emboiter(A: dict[str, Tronc]) -> None:
    """M-145 : chaque tronc montré est placé sous le plus long tronc montré qu'il contient ; les autres qu'il contient sont nommés (`aussi`). Un tronc croisé
    (ses textes n'ont pas tous le même ordre) ne va que sous un tronc d'un seul tenant. Un tronc qui n'ajoute qu'une واو seule n'est pas un étage (`fondu`).
    Un texte autour d'un tronc est aussi autour de celui qui est contenu dedans."""
    v = sorted((t for t in A.values() if montre(t)), key=lambda t: (len(t.mots), -t.cle.count(SEP), t.cle))
    M = {t.cle: [tuple(m.split()) for m in t.cle.split(SEP)] for t in v}
    par_mot = collections.defaultdict(set)
    for t in v:
        par_mot[min(set(t.mots), key=lambda m: (not m.startswith("["), m))].add(t.cle)
    for t in v:
        c = {p for m in set(t.mots) for p in par_mot[m] if p != t.cle and len(A[p].mots) <= len(t.mots) and not (t.croisees and len(M[p]) > 1)
             and places(M[p], M[t.cle]) is not None}
        haut = [p for p in c if not any(q != p and places(M[p], M[q]) is not None for q in c)]
        haut.sort(key=lambda p: (-len(A[p].mots), -len(A[p].textes), p))
        t.sous = haut[0] if haut else ""
        t.aussi = haut[1:]
    for t in reversed(v):                               # du plus long au plus court : les textes montent
        for p in [t.sous, *t.aussi]:
            if p:
                k = places(M[p], M[t.cle])
                for x, e in t.textes.items():
                    w = e.replace(SEP, " ").split()
                    i, f = 0, []
                    for m in M[p]:
                        f.append(" ".join(w[z] for z in k[i:i + len(m)]))
                        i += len(m)
                    A[p].textes.setdefault(x, SEP.join(f))
    sans = lambda t: [m for m in t.mots if m != WAW]  # noqa: E731
    for t in v:                                         # du plus court au plus long : la واو seule ne fait pas un étage (M-135)
        t.fondu = bool(t.sous) and sans(t) == sans(A[t.sous])
        if t.sous and A[t.sous].fondu:
            t.sous = A[t.sous].sous
        if t.sous and not t.fondu:
            A[t.sous].longs.append(t.cle)
    for t in v:
        haut, p = {t.sous}, t.sous
        while p:
            p = A[p].sous
            haut.add(p)
        t.aussi = [k for k in dict.fromkeys(A[k].sous if A[k].fondu else k for k in t.aussi) if k not in haut]
        t.longs.sort(key=lambda k: (-len(A[k].textes), k))


def resume(lignes: list[dict], A: dict[str, Tronc]) -> dict:
    v = [t for t in A.values() if montre(t)]
    return {"paires": len(lignes), "avec_tronc": sum(bool(x["tronc"]) for x in lignes), "avec_partie": sum(bool(x["partie_1"]) for x in lignes),
            "troncs": len(A), "continus": sum(t.continu for t in A.values()), "un_mot": sum(len(t.mots) == 1 for t in A.values()),
            "sans_racine": sum(not t.racines for t in A.values()), "deux_textes": sum(len(t.textes) == 2 for t in A.values()),
            "montres": len(v), "sommets": sum(not t.sous for t in v), "fondus": sum(t.fondu for t in v), "places": sum(bool(t.sous) and not t.fondu for t in v), "montres_plusieurs_branches": sum(len(t.branches) > 1 for t in v),
            "textes_montres": len({x for t in v for x in t.textes})}


def lire(d: str) -> tuple[list[dict], dict]:
    from . import epars_problemes as EP
    from . import inventaire as IN
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"seconde_lecture_{d}.csv", encoding="utf-8-sig", newline="") as f:
        lignes = list(csv.DictReader(f))
    return lignes, {t.cle: t for t in D.textes(IN.lire(), d, EP.Contexte.lire()).values()}


def ecrire_table(A: dict[str, Tronc], L: dict, d: str) -> None:
    with open(SORTIES / "tables" / f"troncs_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["tronc", "mots", "racines", "continu", "textes", "textes_des_paires", "paires", "paires_sans_partie_commune", "paires_croisees", "branches", "refs", "sous", "contient_aussi", "fondu"])
        for t in sorted(A.values(), key=lambda t: (-len(t.textes), t.cle)):
            w.writerow([t.cle, len(t.mots), t.racines, t.continu, len(t.textes), len(t.des_paires), t.paires, t.sans_partie, t.croisees,
                        " | ".join(f"{e} ({len(v)})" for e, v in t.branches), " ".join(L[x].refs[0] for x in t.textes), t.sous, " | ".join(t.aussi), t.fondu])


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    from . import pages_troncs as PT
    res, garde = {}, None
    for d in DECOUPAGES:
        lignes, L = lire(d)
        A = arbres(lignes, L)
        emboiter(A)
        ecrire_table(A, L, d)
        res[d] = resume(lignes, A)
        garde = garde or (A, L)
    (SORTIES / "tables" / "troncs.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "troncs.html").write_text(PT.page_troncs(*garde, res), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
