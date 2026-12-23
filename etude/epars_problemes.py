"""M-124 : ranger les paires de mots épars, et montrer celles qui posent problème. Description : rien n'est exclu.

- **Mot plein** : un mot à racine, ou un nom propre. Tout le reste (les حروف, ٱلَّذِين, مَن, هُم…) est une **constante**.
- **L'équation commune** d'une paire : la plus longue suite d'éléments dans le même ordre dans les deux textes. Un mot plein y
  entre s'il a la même base (ou, faute de mieux, la même racine : entre crochets) ; une constante, si elle est identique (ou de
  même base). La واو seule ne compte pas. À poids égal, la suite dont les éléments se touchent.
- **Six sortes**, dans cet ordre : le petit bloc (M-123, « serrée ») ; deux mots pleins ou plus ; un mot plein et un mot de même
  racine ; un mot plein dans un moule (au moins `constantes_min` constantes) ; un mot plein, presque seul ; un moule sans mot plein.
- **Ordre inverse** : deux mots pleins de même base ou plus sont communs, mais pas dans le même ordre ; l'équation n'en garde qu'un.
- **Éloignée** : l'équation tient moins de `densite_min` du passage qu'elle occupe, dans l'un des deux textes.

`python -m etude.epars_problemes` : `tables/epars_equations.csv` (une paire par ligne), `tables/epars_problemes.json`, page
`epars_problemes.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass

from . import huruf as HU
from . import mots_epars as ME
from . import revue_portes as RV
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc

SORTES = ("un petit bloc", "deux mots pleins ou plus", "un mot plein et un mot de même racine", "un mot plein dans un moule",
          "un mot plein, presque seul", "un moule sans mot plein")
PROBLEMES = SORTES[2:]
INVERSE = "deux mots pleins, en ordre inverse"
ELOIGNEE = "deux mots pleins ou plus, mais éloignés"
P_BASE, P_RACINE, P_CONST, P_CONST_BASE, P_CONTACT = 1000, 400, 300, 290, 20      # un mot de même base passe avant tout le reste


def mot_plein(m: ME.Mot, pos: dict) -> bool:
    return m.sorte == "racine" or pos.get(m.ref) == "PN"


def poids(x: ME.Mot, y: ME.Mot, pos: dict) -> int:
    if "و" in (x.forme, y.forme):
        return 0
    px, py = mot_plein(x, pos), mot_plein(y, pos)
    if px and py:
        if x.base == y.base and x.racine == y.racine:
            return P_BASE + (x.forme == y.forme)
        return P_RACINE if x.racine and x.racine == y.racine else 0
    if px or py:
        return 0
    return P_CONST if x.forme == y.forme else P_CONST_BASE if x.base == y.base and x.sorte == y.sorte else 0


def equation(A: list[ME.Mot], B: list[ME.Mot], pos: dict) -> list[tuple[int, int, int]]:
    """[(place dans A, place dans B, poids)] : la suite de même ordre la plus lourde."""
    P = [[(0, None)] * (len(B) + 1) for _ in range(len(A) + 1)]
    M: dict = {}
    for i, x in enumerate(A):
        for j, y in enumerate(B):
            best, w = max(P[i][j + 1], P[i + 1][j], key=lambda z: z[0]), poids(x, y, pos)
            if w:
                av, colle = P[i][j], M.get((i - 1, j - 1))
                if colle and colle[0] + P_CONTACT >= av[0]:
                    av = (colle[0] + P_CONTACT, colle[1])
                M[i, j] = (av[0] + w, (av[1], i, j, w))
                if M[i, j][0] >= best[0]:
                    best = M[i, j]
            P[i + 1][j + 1] = best
    out, q = [], P[-1][-1][1]
    while q:
        out.append(q[1:])
        q = q[0]
    return out[::-1]


@dataclass
class Paire:
    id: str
    a: str
    b: str
    eq: list
    sorte: str
    densite: float
    meme_ordre: bool
    cle: tuple = ()

    @property
    def probleme(self) -> str:
        return self.sorte


def communs(A: list[ME.Mot], B: list[ME.Mot], pos: dict) -> set:
    """Les mots pleins de même base et de même racine présents dans les deux textes, sans regarder l'ordre."""
    return set.intersection(*({(m.base, m.racine) for m in W if mot_plein(m, pos)} for W in (A, B)))


def sorte_de(eq: list, serree: bool, constantes_min: int, n_communs: int = 0) -> str:
    f = sum(w >= P_BASE for *_, w in eq)
    r = sum(w == P_RACINE for *_, w in eq)
    if serree:
        return SORTES[0]
    if f >= 2:
        return SORTES[1]
    if n_communs >= 2:
        return INVERSE
    if f and r:
        return SORTES[2]
    if f:
        return SORTES[3] if len(eq) - f - r >= constantes_min else SORTES[4]
    return SORTES[5]


def densite(eq: list) -> float:
    if not eq:
        return 0.0
    return min(len(eq) / (eq[-1][k] - eq[0][k] + 1) for k in (0, 1))


def ecrire_cle(A, B, eq, pos) -> tuple:
    """L'équation, en clés : (nom, sorte) et « … » quand deux éléments ne se touchent pas dans les deux textes (la واو à part)."""
    def touche(T, i, j):
        return all(m.forme == "و" for m in T[i + 1:j])
    out, prec = [], None
    for i, j, w in eq:
        if prec and not (touche(A, prec[0], i) and touche(B, prec[1], j)):
            out.append(("…", ""))
        m = A[i]
        out.append((m.racine, "racine") if w == P_RACINE else (m.base, "base", m.racine) if mot_plein(m, pos) else (m.base, "constante"))
        prec = (i, j)
    return tuple(out)


def ranger(gr: dict, T: dict, pos: dict, par: dict) -> tuple[list[Paire], dict]:
    """Toutes les paires éparses, rangées ; et le nom écrit de chaque élément (sa forme la plus fréquente)."""
    out, noms = [], collections.defaultdict(collections.Counter)
    for k, G in gr.items():
        for id_, a, b, *_ in G.paires:
            A, B, x, y = T[a][0], T[b][0], G.textes[a], G.textes[b]
            eq = equation(A, B, pos)
            p = Paire(id_, a, b, eq, sorte_de(eq, len(k) >= 2 and x.serre and y.serre, par["constantes_min"], len(communs(A, B, pos))), densite(eq),
                      x.ordre == y.ordre, ecrire_cle(A, B, eq, pos))
            if p.sorte == SORTES[1] and p.densite < par["densite_min"]:
                p.sorte = ELOIGNEE
            out.append(p)
            for (i, j, _), c in zip(eq, (c for c in p.cle if c[0] != "…")):
                noms[c].update((A[i].forme, B[j].forme))
    return out, noms


def nom(cle: tuple, noms: dict) -> str:
    return " ".join("…" if c[0] == "…" else f"[{c[0]}]" if c[1] == "racine" else noms[c].most_common(1)[0][0] for c in cle) or "rien"


def controler(ps: list[Paire], gr: dict, T: dict) -> None:
    ids = [q[0] for G in gr.values() for q in G.paires]
    if sorted(p.id for p in ps) != sorted(ids):
        raise ValueError("epars_problemes : une paire manque ou est rangée deux fois")
    for p in ps:
        for (i, j, _), (k, l, _) in zip(p.eq, p.eq[1:]):
            if not (i < k and j < l):
                raise ValueError(f"epars_problemes : {p.id}, l'équation n'est pas dans le même ordre des deux côtés")


def resume(ps: list[Paire], juges: dict) -> dict:
    c, o, J = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    t = collections.defaultdict(set)
    e = collections.defaultdict(set)
    for p in ps:
        c[p.sorte] += 1
        o[p.sorte] += not p.meme_ordre
        t[p.sorte] |= {p.a, p.b}
        e[p.sorte].add(p.cle)
        j = juges.get(frozenset((p.a, p.b)))
        if j:
            J[p.sorte][j] += 1
    return {"paires": len(ps), "sortes": dict(c), "autre_ordre": dict(o), "textes": {k: len(v) for k, v in t.items()},
            "equations": {k: len(v) for k, v in e.items()}, "jugements": {k: dict(v) for k, v in J.items()}}


CSS = """<style>.pr .ar{font-size:20px;line-height:1.9}.k{border-bottom:2px solid var(--ink2)}.iv{background:var(--soft);border-bottom:2px dotted var(--ink2);border-radius:3px;padding:0 2px}
.f{background:color-mix(in srgb,var(--s1) 16%,transparent);border-bottom:2px solid var(--s1);border-radius:3px;padding:0 2px}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:0 22px}@media (max-width:900px){.deux{grid-template-columns:1fr}}</style>"""


def _texte(W: list[ME.Mot], places: dict, autre: dict, pos: dict, com: set = frozenset()) -> str:
    out = []
    for i, m in enumerate(W):
        if i not in places:
            ici = mot_plein(m, pos) and (m.base, m.racine) in com
            out.append(f"<span class='iv'>{E(m.forme)}</span>" if ici else E(m.forme))
            continue
        w = places[i]
        cl = "cq" if w == P_RACINE else "k" if w < P_RACINE else "f" if m.forme == autre[i] else "cr"
        out.append(f"<span class='{cl}'>{E(m.forme)}</span>")
    return " ".join(out)


def montrer(p: Paire, T: dict, pos: dict) -> str:
    A, B = T[p.a][0], T[p.b][0]

    def ref(W):
        s, v = W[0].ref.split(":")[:2]
        return f"<a href='registre_souple_{int(s):03d}.html#v{v}'>{s}:{v}</a>"
    com = communs(A, B, pos) if p.sorte == INVERSE else set()
    ta = _texte(A, {i: w for i, _, w in p.eq}, {i: B[j].forme for i, j, _ in p.eq}, pos, com)
    tb = _texte(B, {j: w for _, j, w in p.eq}, {j: A[i].forme for i, j, _ in p.eq}, pos, com)
    return f"<div class='pr'><div class='ar'>{ta}</div><div class='ar'>{tb}</div><div class='small'>{ref(A)} / {ref(B)} · {E(p.id)}</div></div>"


QUOI = {
    SORTES[0]: ("les mots se touchent", "non : va vers les formules ou les parties communes"),
    SORTES[1]: ("au moins deux mots pleins dans le même ordre", "non : va dans les groupes et les équations"),
    INVERSE: ("deux mots pleins communs, l'un avant l'autre ici, après là", "à voir : تقديم و تأخير, ou rencontre ?"),
    ELOIGNEE: ("deux mots pleins dans le même ordre, mais perdus dans un long passage", "oui"),
    SORTES[2]: ("un seul mot plein sûr ; l'autre n'est parent que par la racine", "oui"),
    SORTES[3]: ("un seul mot plein, avec au moins deux constantes", "oui : vrai moule, ou rencontre ?"),
    SORTES[4]: ("un seul mot plein, avec une constante au plus", "oui"),
    SORTES[5]: ("aucun mot plein sûr : des constantes, parfois un mot de même racine", "oui"),
}
TEXTE = {
    SORTES[4]: "Le cas que vous avez signalé. Ce qui est commun est <bdi class='ar-i'>فِى ٱلْأَرْض</bdi> ou <bdi class='ar-i'>مِن قَبْل</bdi>, "
               "et rien d'autre. <b>Proposition</b> : elles sortent des paires et vont dans une liste à part, « un mot et son "
               "<bdi>حرف</bdi> », comme les structures de <bdi>حروف</bdi> (M-113). Rien n'est perdu.",
    SORTES[3]: "Deux choses mêlées. Un vrai moule : <bdi class='ar-i'>مَن … فَإِنّ ٱللَّه</bdi>. Une simple rencontre : "
               "<bdi class='ar-i'>مَا</bdi>, puis plus loin <bdi class='ar-i'>فِى ٱلْأَرْض</bdi>. Aucun compte ne les sépare bien. "
               "<b>Proposition</b> : vous jugez l'équation, pas la paire ; toutes ses paires suivent.",
    SORTES[2]: "Le deuxième mot n'a que la racine en commun. Parfois c'est une vraie variante ; parfois un autre mot "
               "(<bdi class='ar-i'>شَىْء</bdi> / <bdi class='ar-i'>أَشْيَاءهم</bdi>, <bdi class='ar-i'>إِلَٰه</bdi> / <bdi class='ar-i'>ٱللَّه</bdi>). "
               "<b>Proposition</b> : vous jugez l'équation, comme pour les moules.",
    SORTES[5]: "Aucun mot plein, et pourtant de vrais moules : <bdi class='ar-i'>مَن … فَأُولَٰئِك هُم</bdi>. <b>Proposition</b> : elles "
               "rejoignent les structures de <bdi>حروف</bdi>, élargies aux autres constantes.",
    INVERSE: "Les deux mots sont là, mais dans l'ordre inverse : <bdi class='ar-i'>فِى ٱلْأَرْض و لَا فِى ٱلسَّمَاء</bdi> / "
             "<bdi class='ar-i'>فِى ٱلسَّمَاء … و فِى ٱلْأَرْض</bdi>. Échangés côte à côte, c'est un cas connu des <bdi>متشابهات</bdi> ; loin l'un "
             "de l'autre, c'est souvent une rencontre. <b>Proposition</b> : garder celles où les deux mots échangent leur place de près ; "
             "vous jugez les autres par équation. Les mots en pointillé "
             " sont ceux que l'ordre écarte de l'équation.",
    ELOIGNEE: "Les mots sont bien les mêmes et dans le même ordre, mais très loin l'un de l'autre dans un des deux textes. "
              "<b>Proposition</b> : elles restent des paires, avec une marque « éloignée », et l'analyse décidera.",
}
ORDRE = (SORTES[4], SORTES[3], SORTES[2], INVERSE, SORTES[5], ELOIGNEE)


def page_problemes(ps: list[Paire], noms: dict, T: dict, pos: dict, s: dict, exemple: list[Paire]) -> str:
    n, c = s["paires"], collections.Counter(s["sortes"])
    par = {q: collections.defaultdict(list) for q in ORDRE}
    for p in ps:
        if p.sorte in par:
            par[p.sorte][p.cle].append(p)
    ok = c[SORTES[0]] + c[SORTES[1]]
    lig = "".join(f"<tr><td><b>{E(q)}</b><br><span class='small'>{QUOI[q][0]}</span></td><td class='n'>{nb(c[q])}</td><td class='n'>{_pc(c[q] / n)}</td>"
                  f"<td>{QUOI[q][1]}</td></tr>" for q in (SORTES[0], SORTES[1], *ORDRE))
    rest = sum(v for k, v in s["autre_ordre"].items() if k in (SORTES[1], ELOIGNEE))
    tomb, inv = sum(v for k, v in s["autre_ordre"].items() if k in PROBLEMES), s["autre_ordre"].get(INVERSE, 0)
    blocs = ""
    for k, q in enumerate(ORDRE, 3):
        eqs = sorted(par[q].items(), key=lambda z: (-len({t for p in z[1] for t in (p.a, p.b)}), -len(z[1]), str(z[0])))
        nt = [len({t for p in v for t in (p.a, p.b)}) for _, v in eqs]
        fi = "".join(f"<details class='fiche' data-t='{E(nom(cle, noms))}'><summary>{_ar(nom(cle, noms), 19)} <span class='small'>— {nb(m)} textes, "
                     f"{nb(len(v))} paire{'s' if len(v) > 1 else ''}</span></summary><div class='corps deux'>{''.join(montrer(p, T, pos) for p in v)}</div></details>"
                     for (cle, v), m in zip(eqs, nt))
        blocs += (f"<h2>{k}. {E(q[0].upper() + q[1:])} ({nb(c[q])} paires)</h2><p>{TEXTE[q]}</p><p class='small'>{nb(len(eqs))} équations, dont "
                  f"{nb(sum(m >= 3 for m in nt))} dans 3 textes ou plus.</p>{fi}")
    corps = f"""{STYLE}{CSS}
<h1>Mots épars : ce qui pose problème</h1>
<p>Les {nb(n)} paires de mots épars, rangées pour voir lesquelles sont de vrais <bdi>متشابهات</bdi> (M-124). C'est une description :
<b>rien n'est exclu</b>, la porte et le registre n'ont pas changé.</p>
<ul><li><b>Un mot plein</b> : un mot à racine, ou un nom propre.</li>
<li><b>Une constante</b> : tout le reste, les <bdi>حروف</bdi>, mais aussi <bdi class='ar-i'>ٱلَّذِين</bdi>, <bdi class='ar-i'>مَن</bdi>,
<bdi class='ar-i'>هُم</bdi>. La <bdi class='ar-i'>و</bdi> seule ne compte pas.</li>
<li><b>L'équation commune</b> d'une paire : tout ce que les deux textes ont en commun <b>dans le même ordre</b>. « … » : il y a
autre chose entre les deux.</li></ul>
<h2>1. Le rangement</h2>
<div class='wrap'><table><tr><th>ce que la paire a en commun</th><th class='n'>paires</th><th class='n'>part</th><th>problème ?</th></tr>{lig}</table></div>
<p>{nb(ok)} paires ({_pc(ok / n)}) ne posent pas de problème ; {nb(n - ok)} sont à régler.</p>
<h2>2. Le texte qui sort de la logique de son groupe</h2>
<p>Votre exemple : dans <bdi class='ar-i'>ٱللَّه + ٱلسَّمَٰوَٰت + ٱلْأَرْض</bdi>, 43:84 est seul de son ordre, et il a
<bdi class='ar-i'>إِلَٰه</bdi>, pas <bdi class='ar-i'>ٱللَّه</bdi>. La cause : un groupe réunissait les mêmes racines, <b>sans regarder leur
ordre</b>. L'équation commune règle ce cas : elle ne garde que ce qui est dans le même ordre, et elle nomme l'ordre inverse. Ici, <bdi class='ar-i'>ٱلسَّمَاء</bdi> et <bdi class='ar-i'>ٱلْأَرْض</bdi> échangent
leur place :</p>
<div class='deux'>{''.join(montrer(p, T, pos) for p in exemple)}</div>
<p>Hors des petits blocs, {nb(rest + tomb + inv)} paires avaient leurs mots dans un ordre différent. Une fois l'ordre respecté, {nb(rest)} gardent deux mots
pleins ou plus, donc une vraie équation ; {nb(inv)} ont leurs mots pleins en ordre inverse ; {nb(tomb)} n'en gardent qu'un ou aucun, et tombent dans les cas ci-dessous.</p>
<p class='small'>Dans les paires : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span>
· <span class='k'>constante</span> · <span class='iv'>mot commun, mais dans l'autre ordre</span>.</p>
<p><input id='q' placeholder='chercher une équation' dir='rtl'> <span id='nq' class='small'></span></p>
{blocs}
<p class='small'>Table : <code>tables/epars_equations.csv</code> (chaque paire, sa sorte, son équation).</p>
{CHERCHER}"""
    return page("Mots épars : ce qui pose problème", corps)


def main() -> None:
    import yaml
    sys.stdout.reconfigure(encoding="utf-8")
    par = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))["epars"]
    gr, _, T, _ = ME.calculer()
    pos, _ = HU.contexte()
    ps, noms = ranger(gr, T, pos, par)
    controler(ps, gr, T)
    s = resume(ps, RV.jugements())
    with open(SORTIES / "tables" / "epars_equations.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["id", "sorte", "equation", "mots_pleins", "densite", "meme_ordre_du_groupe", "refs_a", "refs_b", "texte_a", "texte_b"])
        for p in sorted(ps, key=lambda p: p.id):
            r = [" ".join(o[0].ref.rsplit(":", 1)[0] for o in T[t]) for t in (p.a, p.b)]
            w.writerow([p.id, p.sorte, nom(p.cle, noms), sum(x[2] >= P_BASE for x in p.eq), round(p.densite, 3), p.meme_ordre, *r, p.a, p.b])
    (SORTIES / "tables" / "epars_problemes.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    ex = [p for p in ps if any(T[t][0][0].ref.startswith("43:84:") for t in (p.a, p.b)) and p.sorte != SORTES[0]
          and {"أله", "سمو", "أرض"} == {u[0] for k, G in gr.items() if any(q[0] == p.id for q in G.paires) for u in k}]
    (SORTIES / "epars_problemes.html").write_text(page_problemes(ps, noms, T, pos, s, ex), encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False))


if __name__ == "__main__":
    main()
