"""M-109 : la porte relue sans les حروف non ancrés (règle B, M-108), et les paires qu'elle ajoute à la porte.

La relue suit la définition de chaque porte (`portes.py`), lue dans la vue des mots : un حرف non ancré n'y est ni commun
ni une différence ; les longueurs se comptent sans lui. Contrôle (M-109) : sans la règle, elle redonne exactement la
porte. Avec `porte.huruf: B`, la porte prend les deux lectures ensemble (décision de l'auteur) : `entrees` donne les
paires que seule la relue fait entrer."""

from __future__ import annotations

import collections
import dataclasses

from . import huruf as HU
from . import pairs as P
from . import portes as PO

NOMS = ("1", "2", "3", "bases", "racines", "courte", "court_long")     # les deux derniers : la porte 2 (M-117)
LECTURE = "sans حروف"


class Lecteur:
    """La porte relue sur des textes (`E` : leurs mots), avec les mots surveillés de la porte (`Q`, `Qs`)."""

    def __init__(self, E, Q: set[str], Qs: dict, params: dict):
        self.params, self.E, self.Q, self.Qs = params, E, Q, Qs
        self.pleins = PO.pleins_de_la_porte(E, params)
        self.F = [[e.form for e in x] for x in self.E]
        self.H = [HU.drapeaux(x) for x in self.E]
        self.Fs = [[f for f, h in zip(x, hs) if not h] for x, hs in zip(self.F, self.H)]

    def relue(self, i: int, j: int) -> tuple[set[str], bool]:
        """Les portes relues que la paire passe ; et si elle a au moins un mot plein commun. M-126 : si la base commune
        déplace un couple et ferme la porte, la paire est relue avec les bases telles qu'annotées : rien ne sort."""
        ps, plein = self._relue(self.E[i], self.E[j], i, j)
        if not ps:
            a, b = P.annotes(self.E[i]), P.annotes(self.E[j])
            if a is not None or b is not None:
                ps2, plein2 = self._relue(a or self.E[i], b or self.E[j], i, j)
                if ps2:
                    return ps2, plein2
        return ps, plein

    def _relue(self, A, B, i: int, j: int) -> tuple[set[str], bool]:
        pp, smin = self.params["porte"], self.params["vues"]["variation_degre_min"]
        FA, FB, ha, hb = self.F[i], self.F[j], self.H[i], self.H[j]
        res = P.compare(A, B, None)
        ca, cb = HU.ancres(A, B, res, ha, hb)
        m = res.matches
        if not any(not ha[k] and not hb[l] for k, (l, _) in m.items()):
            return set(), False
        rw = HU.sans_huruf_libres(res, A, B, ha, hb)
        na, nb_ = len(A) - sum(ha) + len(ca), len(B) - sum(hb) + len(cb)
        lmax, court = max(na, nb_), min(na, nb_)
        garde = [k for k in m if not ha[k] or k in ca]
        e0 = sum(1 for k in garde if m[k][1] == 0)
        z = HU.zones_des_mots(res, ha, hb, A=A, B=B)
        out = set()
        ka = [x for x in range(len(A)) if not ha[x] or x in ca]           # la vue des mots : sans les حروف non ancrés
        kb = [x for x in range(len(B)) if not hb[x] or x in cb]
        wa, wb = [FA[x] for x in ka], [FB[x] for x in kb]
        S = PO.compte(FA, FB, self.Q, pp["suite_min"])
        pa = {FA[k] for k in range(len(A)) if not ha[k]}
        pb = {FB[k] for k in range(len(B)) if not hb[k]}
        if len((S & pa & pb) | {FA[k] for k in ca}) >= pp["mots_comptes_min"]:
            out.add("1")
        o3 = any(o.kind == "O3" and not HU.de_huruf(o, ha, hb) for o in rw.ops)
        debut = next((n for n in range(min(len(wa), len(wb))) if wa[n] != wb[n]), min(len(wa), len(wb)))
        fin = next((n for n in range(min(len(wa), len(wb)) - debut) if wa[-1 - n] != wb[-1 - n]),
                   min(len(wa), len(wb)) - debut)
        # porte 2 : même début et même fin (au moins 3 mots à eux deux), le reste en une zone
        if court >= pp["porte2_court_min"] and debut + fin >= pp["porte2_identiques_min"] \
                and e0 >= pp["porte2_identiques_min"] and len(z) <= 1 and not o3:
            out.add("2")
        # porte 3 : deux mots consécutifs communs ; au plus deux zones ; la moitié des mots identiques
        bigr = {(wa[n], wa[n + 1]) for n in range(len(wa) - 1)} & {(wb[n], wb[n + 1]) for n in range(len(wb) - 1)}
        if court >= pp["porte2_court_min"] and bigr and e0 >= pp["porte2_identiques_min"] and e0 >= smin * lmax \
                and len(z) <= pp["porte3_zones_max"]:
            out.add("3")
        # l'échelle : candidate par la porte 1 écrite par bases ou par racines (4 mots comptés)
        k = collections.Counter(m[x][1] for x in garde)
        cand_e = any(len(PO.compte([PO.ecriture(A[x], nom) for x in ka], [PO.ecriture(B[x], nom) for x in kb],
                                   Qs, pp["suite_min"])) >= pp["mots_comptes_min"] for nom, Qs in self.Qs.items())
        if court >= pp["porte2_court_min"] and cand_e:
            if k[0] + k[1] + k[2] >= smin * lmax:
                out.add("bases")
            elif k[0] + k[1] + k[2] + k[3] >= smin * lmax:
                out.add("racines")
        # la porte « une zone » quand le plus court a 2 ou 3 mots (M-46, M-117) : la moitié du plus long identique
        if 2 <= court < pp["porte2_court_min"] and e0 >= 2 and e0 >= smin * lmax \
                and (pp.get("une_zone_long", True) or lmax < pp["porte2_court_min"]) \
                and (any(m[x][1] == 0 and FA[x] not in self.Q and not ha[x] for x in garde)
                     or PO.tient_une_formule(FA, {x: m[x][0] for x in garde if m[x][1] == 0}, self.pleins)) and len(z) <= 1:
            out.add("courte" if lmax < pp["porte2_court_min"] else "court_long")
        return out, True

    def candidats(self) -> set[tuple[int, int]]:
        p = {**self.params, "porte": {**self.params["porte"], "mots_comptes_min": self.params["porte"]["mots_comptes_min"] - 1}}
        cand = set(PO.porte1(self.F, self.Q, p))
        cand |= PO._candidats2(self.Fs, self.params)
        nmin = self.params["porte"]["porte2_court_min"]
        post = collections.defaultdict(set)
        for k, x in enumerate(self.F):                 # deux mots consécutifs, dont au moins un mot plein
            h = self.H[k]
            for a in range(len(x) - 1):
                if not (h[a] and h[a + 1]):
                    post[(x[a], x[a + 1])].add(k)
        cnts = [collections.Counter(x) for x in self.Fs]
        smin = self.params["vues"]["variation_degre_min"]
        for ks in post.values():
            ks = sorted(ks)
            for u, a in enumerate(ks):
                for b in ks[u + 1:]:
                    borne = sum((cnts[a] & cnts[b]).values()) + min(sum(self.H[a]), sum(self.H[b]))
                    if borne >= 3 and borne >= smin * max(len(self.Fs[a]), len(self.Fs[b])) \
                            and max(len(self.Fs[a]), len(self.Fs[b])) >= 2:
                        cand.add((a, b))
        for nom in self.Qs:
            G = [[PO.ecriture(e, nom) for e in x] for x in self.E]
            Gs = [[g for g, h in zip(x, hs) if not h] for x, hs in zip(G, self.H)]
            cand |= set(PO.porte1(G, self.Qs[nom], self.params)) | set(PO.porte1(Gs, self.Qs[nom], self.params))
        post = collections.defaultdict(set)            # un texte court (sans ses حروف) et un texte au plus deux fois plus long
        for k, x in enumerate(self.Fs):
            if 1 <= len(x) <= int((nmin - 1) / smin):
                for w in set(x):
                    if w not in self.Q or w in self.pleins:
                        post[w].add(k)
        for ks in post.values():
            cand |= {(min(a, b), max(a, b)) for a in ks if len(self.Fs[a]) < nmin for b in ks if a != b}
        return cand




def nom_porte(ps: set[str]) -> str:
    """La porte d'une paire nouvelle, dans l'ordre de l'ancienne porte : 1 et 2, puis 3, puis l'échelle, puis courte."""
    if "1" in ps and "2" in ps:
        return "1+2"
    for p in ("1", "2", "3", "bases", "racines", "courte", "court_long"):
        if p in ps:
            return p
    return ""


def vue_des_mots(L: Lecteur, i: int, j: int) -> P.PairResult:
    """Le comparateur de la paire lu dans la vue des mots : sans les couples de حروف non ancrés, sans les opérations
    faites seulement de حروف (la fiche d'une paire nouvelle est faite sur lui)."""
    A, B, ha, hb = L.E[i], L.E[j], L.H[i], L.H[j]
    res = HU.sans_huruf_libres(P.compare(A, B, None), A, B, ha, hb)
    return dataclasses.replace(res, ops=[o for o in res.ops if not HU.de_huruf(o, ha, hb)])


def entrees(E, Q: set[str], Qs: dict, params: dict, dans: set,
            L: Lecteur | None = None) -> dict[tuple[int, int], tuple[str, P.PairResult]]:
    """Les paires (hors de `dans`) que la relue fait entrer : (porte, comparateur dans la vue des mots)."""
    L = L or Lecteur(E, Q, Qs, params)
    out = {}
    for k in sorted(L.candidats() - dans):
        ps, plein = L.relue(*k)
        if plein and ps:
            out[k] = (nom_porte(ps), vue_des_mots(L, *k))
    return out
