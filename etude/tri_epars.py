"""M-134, M-135 : les trois sortes (M-133 (1), acceptée par l'auteur), appliquées aux paires éparses, puis au registre des segments (`registre`).

- **La petite formule** : le mot plein et ce qui le touche (فِى ٱلْأَرْض), seuls (M-124) ou avec une racine en plus. Elle va à « Formules »
  (M-135, l'auteur : deux mots qui se répètent dans le même ordre sont une formule).
- **Tout est séparé, un mot peu répandu** : la paire reste. Un mot peu répandu : sa racine (ou lui-même, s'il n'en a pas) se trouve dans
  `repandu_max` textes différents au plus.
- **Tout est séparé, des mots répandus seulement** : la forme ne décide pas, on suit la réponse de l'auteur, paire par paire.

Ses réponses sont dans `jugements_equations.json`, attachées **aux deux textes** de chaque paire et non à l'écriture de l'équation : corriger une
base ne les perd pas. Entre deux groupes cochés d'une réponse « une partie seulement », c'est oui ; ailleurs, non."""

from __future__ import annotations

import collections
import csv
import json

from . import epars_problemes as EP
from . import portes as PO
from .chemins import ETUDE_DIR, SORTIES

JUGEMENTS = ETUDE_DIR / "jugements_equations.json"
INVERSES = ETUDE_DIR / "jugements_inverses.json"
SEGMENT = "reste : deux segments de ces versets font déjà une paire"      # M-137 : les versets seulement
RESTE, RARE, JUGEE = "reste : sans question", "reste : un mot peu répandu", "reste : jugée par vous"
FORMULE, FORMULE_R = "va à « Formules » : la formule seule", "va à « Formules » : avec une racine en plus"
FORMULE_F = "va à « Formules » : une seule partie fixe"      # M-146, M-151 : trois mots, ou deux mots voisins (`trois_mots`)
UN_SEUL, SAIT_PAS, NON = "liste à part : un seul mot commun", "liste à part : « je ne sais pas »", "sort : « non »"
MIXTE, ATTEND = "moules mixtes : la page déjà prévue", "attend votre réponse"
SEPARE = "sort : tout est séparé, sans « oui » de vous"                    # M-140 : les versets seulement
INV_OUI, INV_ATTEND = "reste : ordre inverse, vous avez dit oui", "reste : ordre inverse, attend votre réponse"            # M-138
INV_NON, INV_SAIT_PAS = "sort : ordre inverse, « non »", "sort : ordre inverse, « je ne sais pas », mots éloignés"
INV_PROCHE, INV_DROIT = "reste : ordre inverse, « je ne sais pas », mots proches", "reste : les mots sont en fait dans le même ordre"          # M-145
PROCHE = 2                                                                 # M-145 : deux mots voisins, ou un seul mot entre eux (la واو seule ne compte pas)
DEHORS = "reste : vous l'avez fait entrer"
FORMULES, RESTENT = (FORMULE, FORMULE_R), (RESTE, RARE, JUGEE, SEGMENT, INV_OUI, INV_PROCHE, INV_DROIT, INV_ATTEND, DEHORS, ATTEND)      # sans réponse, une paire reste
SORTS = (RESTE, RARE, JUGEE, SEGMENT, INV_OUI, INV_PROCHE, INV_DROIT, INV_ATTEND, DEHORS, FORMULE, FORMULE_R, FORMULE_F, UN_SEUL, SAIT_PAS, NON, SEPARE, INV_NON, INV_SAIT_PAS, MIXTE, ATTEND)
SELON_INV = {"oui": INV_OUI, "non": INV_NON}
SELON = {"oui": JUGEE, "non": NON, "incertain": SAIT_PAS}


def avis() -> dict[frozenset, dict]:
    """{les deux textes : la réponse, l'équation, le commentaire}."""
    out = {}
    for x in json.loads(JUGEMENTS.read_text(encoding="utf-8")):
        for p in x["paires"]:
            k = frozenset((p["a"], p["b"]))
            if k in out:
                raise ValueError(f"tri_epars : deux réponses pour une paire, {p['refs']}")
            out[k] = {"v": p["v"], "equation": x["equation"], "commentaire": x["commentaire"]}
    return out


def inverses() -> dict[tuple, str]:
    """M-138, M-145 : {les mots pleins communs, par leur racine : la réponse}."""
    return {tuple(sorted(x["racines"])): x["v"] for x in json.loads(INVERSES.read_text(encoding="utf-8"))}


def ecarts(W: list, mots: tuple) -> dict[tuple, int]:
    """{(l'un, l'autre) : la plus petite distance quand l'un vient avant l'autre}, sans compter la واو seule."""
    v = [(i, EP.nom_plein(m)) for i, m in enumerate(m for m in W if m.forme != "و") if EP.nom_plein(m) in mots]
    out: dict[tuple, int] = {}
    for i, a in v:
        for j, b in v:
            if i < j and a != b:
                out[a, b] = min(out.get((a, b), j - i), j - i)
    return out


def sans_avis(p: EP.Paire, T: dict) -> str:
    """M-145 : la paire dont l'auteur a répondu « je ne sais pas ». Elle reste si deux de ses mots communs sont proches dans les deux textes, ou si
    aucun couple de mots ne change d'ordre ; sinon elle sort."""
    a, b = ecarts(T[p.a][0], p.croises), ecarts(T[p.b][0], p.croises)
    if not any((y, x) in b for x, y in a):
        return INV_DROIT
    return INV_PROCHE if max(min(a.values()), min(b.values())) <= PROCHE else INV_SAIT_PAS


def lire(sorties=SORTIES, d: str = "souple") -> dict[str, str]:
    """{numéro de la paire : son sort}, relu dans `epars_equations.csv` (versets : `epars_versets.csv`). Les paires qui ne sont pas éparses n'y sont pas : elles
    restent, sauf celles qu'une seule partie fixe tient (M-146, M-151), ajoutées ici depuis la description des segments."""
    with open(sorties / "tables" / ("epars_equations.csv" if d == "souple" else "epars_versets.csv"), encoding="utf-8-sig", newline="") as g:
        out = {x["id"]: x["tri"] for x in csv.DictReader(g)}
    f = sorties / "tables" / "description_souple.csv"
    if d == "souple" and f.exists():
        fixes = PO.par_formule()
        with open(f, encoding="utf-8-sig", newline="") as g:
            out |= {x["id"]: FORMULE_F for x in csv.DictReader(g) if frozenset((x["texte_a"], x["texte_b"])) in fixes}
    return out


def repandus(T: dict):
    """Dans combien de textes différents se trouve un élément plein de l'équation."""
    base, racine = collections.Counter(), collections.Counter()
    for occ in T.values():
        base.update({m.base for m in occ[0]})
        racine.update({m.racine for m in occ[0] if m.racine})
    return lambda c: racine[c[0]] if c[1] == "racine" else racine[c[2]] if c[2] else base[c[0]]


def moins_repandu(cle: tuple, f) -> int:
    return min(f(c) for c in cle if c[1] in ("mot", "racine"))


def trier(ps: list, T: dict, par: dict, anciens: dict | None = None, d: str = "souple") -> dict[str, str]:
    """{numéro de la paire : son sort}. Chaque paire éparse en a un, et un seul. `anciens` : ses jugements à l'aveugle (M-31 à M-92) ; une paire
    qui n'a qu'un mot commun reste s'il a dit oui (M-125 (3), M-135)."""
    av, inv, entrees, fixes, f, out = avis(), inverses(), PO.jugees(d), PO.par_formule() if d == "souple" else set(), repandus(T), {}
    for p in ps:
        if frozenset((p.a, p.b)) in fixes:
            s = FORMULE_F
        elif frozenset((p.a, p.b)) in entrees:
            s = DEHORS
        elif p.sorte == EP.INVERSE:
            v = "oui" if (anciens or {}).get(frozenset((p.a, p.b))) == "oui" else inv.get(p.croises, "")
            s = sans_avis(p, T) if v == "incertain" else SELON_INV.get(v, INV_ATTEND)
        elif p.sorte == EP.COLLE:
            s = FORMULE
        elif p.sorte == EP.SEUL:
            s = JUGEE if (anciens or {}).get(frozenset((p.a, p.b))) == "oui" else UN_SEUL
        elif p.sorte == EP.SANS:
            s = MIXTE
        elif p.genre == EP.G_RACINE:
            s = FORMULE_R
        elif p.genre == EP.G_SEPARE:
            v = av.get(frozenset((p.a, p.b)), {}).get("v", "")
            s = RARE if moins_repandu(p.cle, f) <= par["repandu_max"] else SELON.get(v, ATTEND)
        else:
            s = RESTE
        out[p.id] = s
    return out
