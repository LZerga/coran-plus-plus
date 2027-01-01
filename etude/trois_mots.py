"""M-146 : les paires qui n'ont que trois mots de suite en commun, jugées par l'auteur ou finies par sa règle. Tout est dans `jugements_trois.json`,
paire par paire : où elle va (`va`), pourquoi (`raison`), et si l'auteur a répondu à la question ou si la règle l'a finie (`par`).

- **registre** : les trois mots font au moins la moitié du plus long texte, ou les deux textes ont deux parties communes : une seconde suite d'au
  moins deux mots voisins des deux côtés (la واو seule ne compte pas), l'un d'eux à racine ;
- **formule** : une seule partie fixe, et des mots dispersés. La paire se lit dans « Formules », sous sa partie fixe.

Toutes sont des paires de la porte (`jugée`) : elles ont un numéro. Pages : la section des parties fixes de `formules_souple.html` (écrite par
`epars_problemes`), et `manquantes_trois.html`, ce qui a été décidé (écrite par `manquantes`)."""

from __future__ import annotations

import collections
import json

from . import couleurs as CL
from . import portes as PO
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar

AUTEUR = "l'auteur"
CSS = """<style>.pc{display:grid;grid-template-columns:1fr 1fr;gap:2px 22px;border-bottom:1px solid var(--line);padding:6px 0}.pc:last-child{border-bottom:0}
.pc .ar{font-size:20px}.pc .small{grid-column:1/-1}@media (max-width:700px){.pc{grid-template-columns:1fr}}</style>"""


def lire() -> list[dict]:
    """[une ligne par paire, avec sa question]."""
    return [p | {"question": x["question"], "par": x["par"], "commentaire": x.get("commentaire", "")}
            for x in json.loads(PO.TROIS.read_text(encoding="utf-8")) for p in x["paires"]]


def de_deux_mots() -> list[dict]:
    """M-151, M-152 : les paires de la dernière recherche que tient une seule partie fixe de deux mots voisins : lues par l'auteur, ou rangées par sa règle."""
    return [p | {"par": n} for n, v in ((AUTEUR, PO.derniers("souple")), ("la règle", PO.restes("souple"))) for p in v if p["va"] == "formule"]


def cle_fixe(p: dict) -> str:
    """La partie fixe, à un pronom ou une lettre près : la question sans ses autres mots."""
    return p["question"].split(" ", 1)[1].split(" +")[0]


def _s(n: int, mot: str) -> str:
    return f"{nb(n)} {mot}{'s' if n > 1 else ''}"


def paire_html(p: dict, x: dict) -> str:
    """`x` : la ligne de la paire dans la description."""
    ca, cb = CL.lire(x["couleurs"])
    ra, rb = (" ".join(x[k].split()[:6]) + (" …" if len(x[k].split()) > 6 else "") for k in ("refs_a", "refs_b"))
    par = "" if p["par"] == AUTEUR else " · par la règle"
    return (f"<div class='pc'><div class='ar'>{CL.html(x['texte_a'].split(), ca)}</div><div class='ar'>{CL.html(x['texte_b'].split(), cb)}</div>"
            f"<div class='small'>{ra} / {rb} · {x['id']}{par}</div></div>")


def fiches(ps: list[dict], desc: dict[frozenset, dict]) -> str:
    """Une fiche par partie fixe, celle qui a le plus de paires d'abord."""
    g = collections.defaultdict(list)
    for p in ps:
        g[cle_fixe(p)].append(p)
    out = []
    for _, v in sorted(g.items(), key=lambda z: (-len(z[1]), z[0])):
        t = collections.Counter(p["fixe"] for p in v).most_common(1)[0][0]
        out.append(f"<details class='fiche' data-t='{E(t)}'><summary>{_ar(t, 19)} <span class='small'>— {_s(len({y for p in v for y in (p['a'], p['b'])}), 'texte')}, {_s(len(v), 'paire')}</span></summary>"
                   f"<div class='corps'>{''.join(paire_html(p, desc[frozenset((p['a'], p['b']))]) for p in v)}</div></details>")
    return "".join(out)


def par_textes(rows: list[dict]) -> dict[frozenset, dict]:
    return {frozenset((x["texte_a"], x["texte_b"])): x for x in rows}


def section(rows: list[dict]) -> str:
    """La section de « Formules ». `rows` : la table de la description des segments."""
    v, deux = [p for p in lire() if p["va"] == "formule"], de_deux_mots()
    return f"""{CSS}<h2 id='fixes'>Les paires tenues par une seule partie fixe de trois mots ({nb(len(v))})</h2>
<p>Trois mots qui se suivent, et autour d'eux des mots communs dispersés, souvent très répandus. Votre décision (M-146) : elles se lisent ici, sous leur partie fixe, et non au registre.
« Par la règle » : vous n'avez pas répondu à cette question ; elle suit votre décision. L'arbre de chaque partie fixe est dans <a href='troncs.html'>Troncs et branches</a>.</p>
{CL.LEGENDE}{fiches(v, par_textes(rows))}
<h3 id='fixes2'>Une partie fixe de deux mots voisins ({nb(len(deux))})</h3>
<p>Les mêmes racines ailleurs dans la phrase, mais deux mots seulement se suivent des deux côtés (M-135, M-151, M-152).</p>{fiches(deux, par_textes(rows))}"""


def page_decisions(rows: list[dict]) -> str:
    d, tout = par_textes(rows), lire()
    parts = (("moitie", "1. Les trois mots font au moins la moitié du texte", "la moitié du texte"), ("deux", "2. Deux parties communes", "deux parties communes"))
    lig, blocs = [], []
    for i, t, r in parts:
        v = [p for p in tout if p["raison"] == r]
        lig.append((f"<a href='#{i}'>{t[3:]}</a>", "registre", v))
        blocs.append(f"<h2 id='{i}'>{t} ({_s(len(v), 'paire')})</h2>{fiches(v, d)}")
    lig.append(("<a href='formules_souple.html#fixes'>Une seule partie fixe</a>", "Formules", [p for p in tout if p["va"] == "formule"]))
    tab = "".join(f"<tr><td>{t}</td><td>{ou}</td><td class='n'>{nb(sum(p['par'] == AUTEUR for p in v))}</td><td class='n'>{nb(sum(p['par'] != AUTEUR for p in v))}</td><td class='n'>{nb(len(v))}</td></tr>" for t, ou, v in lig)
    corps = f"""{STYLE}{CSS}
<h1>Trois mots en commun</h1>
<p>Ces {nb(len(tout))} paires ont trois mots qui se suivent en commun, à un pronom ou une lettre près, et les portes ne les prenaient pas. Vous en avez jugé une grande partie ; vos remarques ont donné
la règle qui range tout (M-146) : <b>une partie fixe suffit si elle fait la moitié du texte ; sinon il faut une seconde partie commune</b>, au moins deux mots voisins.</p>
<div class='wrap'><table><tr><th>ce qui est commun</th><th>où la lire</th><th class='n'>vous avez répondu</th><th class='n'>par la règle</th><th class='n'>paires</th></tr>{tab}</table></div>
<p class='small'>La règle a été trouvée en regardant vos réponses et ces paires : elle les résume, elle ne les prouve pas. Vos réponses et vos remarques : <code>jugements_trois.json</code>.</p>
{CL.LEGENDE}
<p><input id='q' placeholder='chercher une partie fixe' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(blocs)}
{CHERCHER}"""
    return page("Trois mots en commun", corps)
