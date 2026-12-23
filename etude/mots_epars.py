"""M-123 : l'analyse des mots communs épars : les groupes de mots, l'équation de chaque texte, les racines comme variantes.

- **Unité** : un mot plein aligné dans les deux textes d'une paire (identique, même base ou même racine) ; elle porte le nom
  de sa racine, ou de sa base si elle n'en a pas. Les حروف ne sont pas des unités.
- **Groupe** (a) : l'ensemble exact des unités d'une paire ; ses textes sont ceux de ses paires.
- **Équation** (b) : dans le plus petit passage du texte qui contient toutes les unités, les unités dans leur ordre et, entre
  elles, rien, des حروف seuls (écrits), ou `[·]`.
- **Variantes** (c, remarque de l'auteur) : les صيغ d'une même unité dans le groupe.

`python -m etude.mots_epars` : `tables/epars_groupes.csv` (un groupe par ligne), `tables/epars_textes.csv` (un texte d'un
groupe par ligne, avec son équation), `tables/epars.json`, page `mots_epars.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import couleurs as CL
from . import inventaire as IN
from . import revue_portes as RV
from .chemins import SORTIES
from .essai_m119 import passage

TROU = "[·]"
REVIENT = 3                                             # textes
Mot = collections.namedtuple("Mot", "ref forme base racine sorte")


def unite(m: Mot) -> tuple[str, str] | None:
    """(nom, « racine » ou « base ») ; None pour un حرف."""
    if m.sorte == "harf":
        return None
    return (m.racine, "racine") if m.racine else (m.base, "base")


@dataclass
class Groupe:
    cle: frozenset
    paires: list = field(default_factory=list)          # (id, texte_a, texte_b, unités identiques, unités variantes)
    textes: dict = field(default_factory=dict)          # texte -> Lecture

    @property
    def revient(self) -> bool:
        return len(self.textes) >= REVIENT

    def variantes(self) -> dict:
        out = collections.defaultdict(collections.Counter)
        for t in self.textes.values():
            for u, f in zip(t.ordre, t.formes):
                out[u][f] += 1
        return out


@dataclass
class Lecture:
    ordre: tuple                                        # les unités, dans l'ordre du texte
    formes: tuple                                       # leurs صيغ
    places: tuple                                       # leurs places
    intervalles: tuple                                  # entre deux unités : "" | des حروف | TROU
    bases: tuple = ()

    @property
    def serre(self) -> bool:                            # rien, ou des حروف seuls, entre les unités
        return bool(self.ordre) and TROU not in self.intervalles

    @property
    def equation(self) -> tuple:
        return self.ordre, self.intervalles


def textes_de(inv) -> dict[str, list[list[Mot]]]:
    """Chaque texte de segment -> ses occurrences (les mots, avec leur annotation)."""
    out: dict[str, list] = {}
    for _, g in inv.groupby("segment", sort=True):
        out.setdefault(" ".join(g["forme"]), []).append(
            [Mot(*x) for x in zip(g["ref"], g["forme"], g["base"], g["racine"], g["sorte"])])
    return out


def unites_de_la_paire(x: dict, A: list[Mot], B: list[Mot]) -> tuple[set, set]:
    """(unités identiques, unités dont la صيغة change), lues sur l'alignement de la description."""
    ca, _ = CL.lire(x["couleurs"])
    pareil, autre = set(), set()
    for i, tok in enumerate(ca):
        s, j, _, _, _ = CL.analyser(tok)
        if j is None or s in ("h", "w"):
            continue
        u, v = unite(A[i]), unite(B[j])
        if u is None or u != v:                         # un حرف ancré ; ou مَا حرف / مَا اسم
            continue
        (pareil if A[i].forme == B[j].forme else autre).add(u)
    return pareil, autre - pareil


def lire_texte(T: list[Mot], cle: frozenset) -> Lecture:
    us = [unite(m) for m in T]
    a, b = passage(us, set(cle))
    vus, ks = set(), []
    for k in range(a, b):
        if us[k] in cle and us[k] not in vus:
            vus.add(us[k])
            ks.append(k)
    if vus != set(cle):
        raise ValueError(f"mots_epars : {T[0].ref} ne contient pas toutes les unités {sorted(cle)}")
    inter = []
    for i, j in zip(ks, ks[1:]):
        entre = T[i + 1:j]
        inter.append("" if not entre else " ".join(m.forme for m in entre) if all(m.sorte == "harf" for m in entre) else TROU)
    return Lecture(tuple(us[k] for k in ks), tuple(T[k].forme for k in ks), tuple(ks), tuple(inter), tuple(T[k].base for k in ks))


def grouper(lignes: list[dict], T: dict[str, list[list[Mot]]]) -> dict[frozenset, Groupe]:
    out: dict[frozenset, Groupe] = {}
    for x in lignes:
        A, B = T[x["texte_a"]][0], T[x["texte_b"]][0]
        p, v = unites_de_la_paire(x, A, B)
        G = out.setdefault(frozenset(p | v), Groupe(frozenset(p | v)))
        G.paires.append((x["id"], x["texte_a"], x["texte_b"], frozenset(p), frozenset(v)))
        for t, W in ((x["texte_a"], A), (x["texte_b"], B)):
            if t not in G.textes:
                G.textes[t] = lire_texte(W, G.cle) if G.cle else Lecture((), (), (), ())
    return out


def ailleurs(gr: dict[frozenset, Groupe], autres: list[dict], T) -> dict[frozenset, int]:
    """Pour chaque groupe de 2 unités ou plus : les paires des deux autres sortes qui ont en commun toutes ses unités."""
    par = collections.defaultdict(set)
    for n, x in enumerate(autres):
        p, v = unites_de_la_paire(x, T[x["texte_a"]][0], T[x["texte_b"]][0])
        for u in p | v:
            par[u].add(n)
    return {k: len(set.intersection(*(par[u] for u in k))) for k in gr if len(k) >= 2}


def resume(gr: dict[frozenset, Groupe], ail: dict, juges: dict) -> dict:
    n = sum(len(G.paires) for G in gr.values())
    tailles = collections.Counter()
    tg = collections.Counter()
    for k, G in gr.items():
        tailles[min(len(k), 5)] += len(G.paires)
        tg[min(len(k), 5)] += 1
    multi = [G for k, G in gr.items() if len(k) >= 2]
    rev = [G for G in multi if G.revient]
    cles = {G.cle for G in rev}
    contient = {k: any(r < k for r in cles) for k in gr if len(k) >= 2 and not gr[k].revient}
    c = collections.Counter()
    J = collections.defaultdict(collections.Counter)
    eq_rev: collections.Counter = collections.Counter()
    for G in multi:
        n_eq = collections.Counter(t.equation for t in G.textes.values())
        n_or = collections.Counter(t.ordre for t in G.textes.values())
        for e, m in n_eq.items():
            eq_rev[min(m, 5)] += 1
        for id_, a, b, p, v in G.paires:
            x, y = G.textes[a], G.textes[b]
            q = ("même équation" if x.equation == y.equation else "même ordre, autres intervalles" if x.ordre == y.ordre
                 else "autre ordre")
            c[q] += 1
            c["avec une variante"] += bool(v)
            serre = x.serre and y.serre
            c["serrée"] += serre
            c["serrée | " + q] += serre
            c["entrée par les racines"] += len(p) < 2
            c["même équation et variante"] += bool(v) and q == "même équation"
            c["dans un groupe qui revient"] += G.revient
            j = juges.get(frozenset((a, b)))
            if j:
                J[q][j] += 1
                J["serrée" if serre else "non serrée"][j] += 1
        if G.revient:
            c["groupes d'un seul ordre"] += len(n_or) == 1
            c["groupes avec une unité qui varie"] += any(len(f) > 1 for f in G.variantes().values())
    for k, G in gr.items():
        if len(k) < 2:
            for id_, a, b, *_ in G.paires:
                j = juges.get(frozenset((a, b)))
                if j:
                    J["une seule unité, ou aucune"][j] += 1
    return {"paires": n, "groupes": len(gr), "paires_par_taille": {str(k): tailles[k] for k in sorted(tailles)},
            "groupes_par_taille": {str(k): tg[k] for k in sorted(tg)}, "groupes_multi": len(multi),
            "paires_multi": sum(len(G.paires) for G in multi), "reviennent": len(rev),
            "paires_reviennent": sum(len(G.paires) for G in rev), "groupes_contiennent": sum(contient.values()),
            "paires_contiennent": sum(len(gr[k].paires) for k, v in contient.items() if v),
            "aussi_ailleurs": sum(1 for G in rev if ail.get(G.cle)), "compte": dict(c),
            "equations_par_textes": {str(k): eq_rev[k] for k in sorted(eq_rev)},
            "jugements": {k: dict(v) for k, v in J.items()}}


def controler(gr: dict[frozenset, Groupe], lignes: list[dict], inv) -> None:
    if sum(len(G.paires) for G in gr.values()) != len(lignes):
        raise ValueError("mots_epars : la somme des groupes n'est pas le nombre de paires")
    noms = {(r, "racine") for r in inv["racine"] if r} | {(b, "base") for b, r in zip(inv["base"], inv["racine"]) if not r}
    if not set().union(*gr) <= noms:
        raise ValueError("mots_epars : une unité n'est pas dans l'inventaire")


def nom_unite(u: tuple[str, str], formes: collections.Counter) -> str:
    return formes.most_common(1)[0][0] if formes else u[0]


def ecrire_equation(L: Lecture, noms: dict) -> str:
    out = []
    for k, u in enumerate(L.ordre):
        out.append(noms[u])
        if k < len(L.intervalles) and L.intervalles[k]:
            out.append(L.intervalles[k])
    return " ".join(out)


def ecrire(gr, ail, T, chemin) -> None:
    ordre = sorted(gr.values(), key=lambda G: (-len(G.textes), -len(G.paires), str(sorted(G.cle))))
    with open(chemin / "epars_groupes.csv", "w", encoding="utf-8-sig", newline="") as g, \
            open(chemin / "epars_textes.csv", "w", encoding="utf-8-sig", newline="") as h:
        w, z = csv.writer(g), csv.writer(h)
        w.writerow(["groupe", "unites", "nombre_unites", "textes", "paires", "ordres", "equations", "variantes", "paires_autres_sortes", "ids"])
        z.writerow(["groupe", "texte", "refs", "ordre", "equation", "sigha"])
        for n, G in enumerate(ordre, 1):
            va = G.variantes()
            noms = {u: nom_unite(u, f) for u, f in va.items()}
            w.writerow([n, " + ".join(sorted(u[0] for u in G.cle)), len(G.cle), len(G.textes), len(G.paires),
                        len({t.ordre for t in G.textes.values()}), len({t.equation for t in G.textes.values()}),
                        " ; ".join(f"{u[0]} : " + ", ".join(f"{f} ({k})" for f, k in c.most_common()) for u, c in sorted(va.items())),
                        ail.get(G.cle, ""), " ".join(p[0] for p in G.paires)])
            for t, L in G.textes.items():
                z.writerow([n, t, " ".join(o[0].ref.rsplit(":", 1)[0] for o in T[t]), " ".join(u[0] for u in L.ordre),
                            ecrire_equation(L, noms), " ".join(L.formes)])


def calculer(sorties=SORTIES) -> tuple[dict, dict, dict, dict]:
    csv.field_size_limit(10 ** 9)

    def table(n):
        with open(sorties / "tables" / f"{n}.csv", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    inv = IN.lire(sorties)
    T = textes_de(inv)
    sorte = {x["id"]: RV.sorte(x) for x in table("fiches_souple")}
    D = table("description_souple")
    lignes = [x for x in D if sorte[x["id"]] == RV.SORTES[2]]
    gr = grouper(lignes, T)
    controler(gr, lignes, inv)
    ail = ailleurs(gr, [x for x in D if sorte[x["id"]] != RV.SORTES[2]], T)
    s = resume(gr, ail, RV.jugements())
    ecrire(gr, ail, T, sorties / "tables")
    (sorties / "tables" / "epars.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    return gr, ail, T, s


def main() -> None:
    from .pages_mots_epars import page_epars
    sys.stdout.reconfigure(encoding="utf-8")
    gr, ail, T, s = calculer()
    (SORTIES / "mots_epars.html").write_text(page_epars(gr, ail, T, s), encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
