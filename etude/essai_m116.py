"""M-116 : revue des portes et de la couverture (questions de l'auteur, 2026-12-22). Segments souples ; rien ne change.

1. **Les حروف** : ce que sont les mots surveillés de la porte 1 ; trois portes comparées : la porte d'aujourd'hui (les
   deux lectures, M-109), la relue seule (règle B : un حرف compte seulement ancré), les **mots pleins seuls** (aucun
   حرف ne compte, même ancré : la même relue, sans ancrage).
2. **Porte 2 et porte courte** : leurs règles ; les paires qu'aucune porte ne peut prendre (un texte de 2 ou 3 cases et
   un texte de 4 cases ou plus, une zone) ; les paires de deux textes courts que la porte courte laisse.
3. **Le seuil de la porte 3** : la porte 3 refaite sans le seuil de la moitié ; les paires nouvelles par tranche.
4. **Formes et تطابق** : les portes 2, 3 et courte refaites avec un alignement des seules formes identiques.
5. **La couverture** : ce qui a changé depuis ses remarques ; les paires qu'on pourrait sauver.

`python -m etude.essai_m116` : `tables/essai_m116.json`, page `essai_m116.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import couleurs as CL
from . import description as DS
from . import huruf as HU
from . import pairs as P
from . import porte_huruf as PH
from . import portes as PO
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

D = "souple"
TRANCHES = (0.4, 0.3, 0.2, 0.1, 0.0)            # porte 3 sans seuil : part identique, tranches de 0,1
N_EX = 8


def sans_tashabuh(els: list[P.El]) -> list[P.El]:
    """Les mots d'un texte où seule la forme compte (base = forme, pas de racine) : deux mots sont identiques (code 0)
    ou différents (code 4) ; le comparateur n'aligne plus les mots de même base ou de même racine."""
    return [P.El(e.form, e.form, None, e.kind, e.has_pron, e.has_prefix, e.ref) for e in els]


def tranche(part: float) -> float:
    """La tranche (0,4 ; 0,3 ; … ; 0) d'une part identique inférieure à la moitié."""
    return next(t for t in TRANCHES if part >= t - 1e-9)


def _cle(i: int, j: int) -> tuple[int, int]:
    return (i, j) if i < j else (j, i)


def _lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


class Essai:
    def __init__(self, r, params: dict):
        self.r, self.params = r, params
        self.E = [t.seg.els for t in r.textes]
        self.F = [[e.form for e in x] for x in self.E]
        self.H = [HU.drapeaux(x) for x in self.E]
        self.Q = PO.surveilles(r.textes, params)
        self.Qs = {nom: PO.surveilles_ecriture(r.textes, params, nom) for nom in params["porte"].get("echelle") or []}
        idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
        self.paires = {_cle(idx[x["texte_a"]], idx[x["texte_b"]]): x for x in _lire(f"fiches_{D}.csv")}
        self.structs = {_cle(idx[x["texte_a"]], idx[x["texte_b"]]) for x in _lire(f"structures_{D}.csv")}
        self.formules = {x["formule"] for x in _lire(f"formules_{D}.csv")}
        self.dans = set(self.paires) | self.structs

    # ------------------------------------------------------------ affichage
    def ex(self, k: tuple[int, int], note: str = "") -> dict:
        i, j = k
        ta, tb = self.r.textes[i], self.r.textes[j]
        ca, cb = CL.codes(ta.seg.els, tb.seg.els, ordre=DS.ordre_inverse(self.params),
                          alignement=DS.alignement(self.params), huruf=DS.huruf(self.params))
        return {"a": " ".join(ta.forms), "b": " ".join(tb.forms), "couleurs": CL.ecrire(ca, cb),
                "refs_a": " ".join(ta.refs[:4]), "refs_b": " ".join(tb.refs[:4]), "note": note}

    def poids(self, k: tuple[int, int]) -> int:
        return len(self.r.textes[k[0]].refs) + len(self.r.textes[k[1]].refs)

    # ------------------------------------------------------------ 1. les حروف
    def surveilles(self) -> dict:
        occ, harf, sorte = collections.Counter(), collections.Counter(), {}
        textes = collections.Counter()
        for x, h in zip(self.E, self.H):
            for f in {e.form for e in x}:
                textes[f] += 1
            for e, est in zip(x, h):
                if e.form in self.Q:
                    occ[e.form] += 1
                    harf[e.form] += est
                    sorte.setdefault(e.form, e.kind)
        cls = {}
        for f in occ:
            cls[f] = ("حروف" if 2 * harf[f] > occ[f] else
                      "autres mots sans racine" if sorte[f] == "harf" else "mots pleins fréquents")
        noms = ("حروف", "autres mots sans racine", "mots pleins fréquents")
        self.qh = {f for f in cls if cls[f] == "حروف"}             # les seuls حروف parmi les mots surveillés
        n = len(self.E)
        plein = sorted((f for f in cls if cls[f] == "mots pleins fréquents"), key=lambda f: -textes[f])
        autres = sorted((f for f in cls if cls[f] == "autres mots sans racine"), key=lambda f: -occ[f])
        hf = sorted((f for f in cls if cls[f] == "حروف"), key=lambda f: -occ[f])
        return {"mots": {c: sum(1 for f in cls if cls[f] == c) for c in noms},
                "occurrences": {c: sum(occ[f] for f in cls if cls[f] == c) for c in noms},
                "pleins_frequents": [(f, round(100 * textes[f] / n, 1)) for f in plein[:20]],
                "autres_exemples": autres[:15], "huruf_exemples": hf[:15]}

    def portes_huruf(self) -> dict:
        now = set(self.paires)
        relue_b = {k for k, x in self.paires.items() if x.get("relue", "True") != "False"}
        sauve = HU.ANCRES["B"]
        HU.ANCRES["B"] = ()                                   # aucun حرف ancré : la relue des mots pleins seuls
        try:
            L0 = PH.Lecteur(self.E, self.Q, self.Qs, self.params)
            cand = L0.candidats() | self.dans
            plein, portes0 = set(), collections.Counter()
            for k in cand:
                ps, pl = L0.relue(*k)
                if pl and ps:
                    plein.add(k)
                    portes0[PH.nom_porte(ps)] += 1
        finally:
            HU.ANCRES["B"] = sauve
        L1 = PH.Lecteur(self.E, self.qh, self.Qs, self.params)  # séparée : les حروف ancrés ; tout autre mot compte
        cand1 = L1.candidats() | self.dans
        separee, portes1, portes_g = set(), collections.Counter(), collections.Counter()
        for k in cand1:
            ps, pl = L1.relue(*k)
            if pl and ps:
                separee.add(k)
                portes1[PH.nom_porte(ps)] += 1
                if k not in relue_b:
                    portes_g[PH.nom_porte(ps)] += 1
        deg = lambda k: -float(self.paires[k]["degre"]) if k in self.paires else 0   # noqa: E731
        sep_g = sorted(separee - now, key=lambda k: -self.poids(k))

        def court_vue(k, ancre: bool) -> int:          # le plus court texte, compté sans ses حروف libres
            i, j = k
            A, B, ha, hb = self.E[i], self.E[j], self.H[i], self.H[j]
            ca, cb = HU.ancres(A, B, P.compare(A, B, None), ha, hb) if ancre else (set(), set())
            return min(len(A) - sum(ha) + len(ca), len(B) - sum(hb) + len(cb))
        plein_long = lambda k: min(len(self.F[k[0]]), len(self.F[k[1]])) >= 4   # noqa: E731
        rac_libres = sum(1 for k in now - relue_b if plein_long(k) and court_vue(k, True) < 4)
        rac_ancres = sum(1 for k in relue_b - plein if plein_long(k) and court_vue(k, False) < 4)
        ancres = sorted(relue_b - plein, key=lambda k: (deg(k), -self.poids(k)))
        libres = sorted(now - relue_b, key=lambda k: (deg(k), -self.poids(k)))
        gagnees = sorted(plein - now, key=lambda k: -self.poids(k))
        return {"aujourdhui": len(now), "relue_B": len(relue_b), "pleins_seuls": len(plein),
                "candidats": len(cand), "portes_pleins_seuls": dict(portes0),
                "raccourcies_libres": rac_libres, "raccourcies_ancres": rac_ancres,
                "separee": len(separee), "candidats_separee": len(cand1), "portes_separee": dict(portes1),
                "portes_separee_gagnees": dict(portes_g.most_common()),
                "separee_gagnees": len(sep_g), "separee_perdues": len(now - separee),
                "separee_gagnees_sur_relue": len(separee - relue_b), "separee_perdues_sur_relue": len(relue_b - separee),
                "ex_separee": [self.ex(k) for k in sep_g[:N_EX]],
                "perdues_pleins_seuls": len(now - plein), "gagnees_pleins_seuls": len(gagnees),
                "tenues_par_un_harf_ancre": len(ancres), "tenues_par_un_harf_libre": len(libres),
                "ex_ancres": [self.ex(k, self.paires[k]["porte"]) for k in ancres[:N_EX]],
                "ex_libres": [self.ex(k, self.paires[k]["porte"]) for k in libres[:N_EX]],
                "ex_gagnees": [self.ex(k) for k in gagnees[:N_EX]]}

    # ------------------------------------------------------------ 2. porte 2 et porte courte
    def courtes(self) -> dict:
        F, E, Q = self.F, self.E, self.Q
        court = [k for k, x in enumerate(F) if 2 <= len(x) <= 3]
        pw = collections.defaultdict(set)
        for k, x in enumerate(F):
            for w in set(x):
                if w not in Q:
                    pw[w].add(k)
        mixtes = {_cle(k, j) for k in court for w in set(F[k]) if w not in Q for j in pw[w] if len(F[j]) >= 4}
        trou, par_court, formules = [], collections.Counter(), collections.Counter()
        for a, b in mixtes - self.dans:
            res = P.compare(E[a], E[b], None)
            ident = [i for i, (_, c) in res.matches.items() if c == 0]
            if len(ident) < 2 or not any(F[a][i] not in Q for i in ident) or len(PO.zones(res)) != 1:
                continue
            k = a if len(F[a]) <= 3 else b
            inclus = len(ident) == len(F[k])
            moitie = 2 * len(ident) >= max(len(F[a]), len(F[b]))
            fo = DS.formule_seule(E[a], E[b], self.formules, self.params)
            trou.append(((a, b), inclus, fo, moitie))
            par_court[k] += 1
            if fo:
                formules[fo] += 1
        # deux textes courts : une zone, au moins 2 mots identiques, mais aucun mot non surveillé identique
        post = collections.defaultdict(set)
        for k in court:
            for w in set(F[k]):
                post[w].add(k)
        cc = {(a, b) for ks in post.values() for a in ks for b in ks if a < b}
        laissees, une_zone, dans_porte = [], 0, 0
        for a, b in cc:
            res = P.compare(E[a], E[b], None)
            ident = [i for i, (_, c) in res.matches.items() if c == 0]
            if len(ident) < 2 or len(PO.zones(res)) != 1:
                continue
            une_zone += 1
            if (a, b) in self.dans:
                dans_porte += 1
            elif not any(F[a][i] not in Q for i in ident):
                laissees.append((a, b))
        trou.sort(key=lambda x: -self.poids(x[0]))
        idx = {" ".join(t.forms): k for k, t in enumerate(self.r.textes)}
        fo_desc = {_cle(idx[x["texte_a"]], idx[x["texte_b"]]): x.get("formule", "") for x in _lire(f"description_{D}.csv")}
        p2m = [k for k, x in self.paires.items() if x["porte"] == "2" and float(x["degre"]) < 0.5]
        laissees.sort(key=lambda k: -self.poids(k))
        return {
            "candidats_mixtes": len(mixtes), "trou": len(trou), "trou_inclus": sum(1 for _, i, _, _ in trou if i),
            "trou_remplace": sum(1 for _, i, _, _ in trou if not i), "trou_formule": sum(1 for _, _, f, _ in trou if f),
            "trou_inclus_formule": sum(1 for _, i, f, _ in trou if i and f),
            "trou_remplace_formule": sum(1 for _, i, f, _ in trou if not i and f),
            "trou_moitie": sum(1 for _, _, _, mo in trou if mo),
            "trou_moitie_hors_formule": sum(1 for _, _, f, mo in trou if mo and not f),
            "porte2_sous_moitie": len(p2m), "porte2_sous_moitie_formule": sum(1 for k in p2m if fo_desc.get(k)),
            "porte2_pure": sum(1 for x in self.paires.values() if x["porte"] == "2"),
            "porte2_sous_moitie_racines": sum(
                1 for k in p2m if 2 * sum(int(self.paires[k][c]) for c in ("identiques", "par_base", "par_racine"))
                >= max(len(F[k[0]]), len(F[k[1]]))),
            "court_long_dans_la_porte": dict(collections.Counter(
                (x["porte"] + (" (relue)" if x["lecture"] else "")) for k, x in self.paires.items()
                if min(len(F[k[0]]), len(F[k[1]])) <= 3 < max(len(F[k[0]]), len(F[k[1]])))),
            "textes_courts_touches": len(par_court),
            "courts_les_plus_pris": [(" ".join(F[k]), n) for k, n in par_court.most_common(15)],
            "formules": formules.most_common(10),
            "ex_inclus": [self.ex(k) for k, i, f, _ in trou if i and not f][:N_EX],
            "ex_remplace": [self.ex(k) for k, i, f, _ in trou if not i and not f][:N_EX],
            "courts_une_zone": une_zone, "courts_dans_la_porte": dans_porte, "courts_laissees": len(laissees),
            "ex_laissees": [self.ex(k) for k in laissees[:N_EX]]}

    # ------------------------------------------------------------ 3. le seuil de la porte 3
    def porte3_sans_seuil(self) -> dict:
        F, E, H, pp = self.F, self.E, self.H, self.params["porte"]
        nmin, idmin, zmax = pp["porte2_court_min"], pp["porte2_identiques_min"], pp["porte3_zones_max"]
        post = collections.defaultdict(set)
        for k, x in enumerate(F):
            if len(x) >= nmin:
                for i in range(len(x) - 1):
                    post[(x[i], x[i + 1])].add(k)
        cand = set()
        for ks in post.values():
            if len(ks) > 1:
                ks = sorted(ks)
                cand |= {(a, b) for u, a in enumerate(ks) for b in ks[u + 1:]}
        cnts = [collections.Counter(x) for x in F]
        c = collections.Counter()
        au_dessus, formules = 0, collections.Counter()
        suites = collections.defaultdict(collections.Counter)      # « autre » : la plus longue suite identique
        ex = collections.defaultdict(list)
        for i, j in cand - self.dans:
            if sum((cnts[i] & cnts[j]).values()) < idmin:
                continue
            res = P.compare(E[i], E[j], None)
            if not res.ops:
                continue
            ident = [a for a, (_, cc) in res.matches.items() if cc == 0]
            if len(ident) < idmin or len(PO.zones(res)) > zmax:
                continue
            part = len(ident) / max(len(F[i]), len(F[j]))
            if part >= 0.5 - 1e-9:
                au_dessus += 1
                continue
            t = tranche(part)
            if all(H[i][a] for a in ident):
                sorte = "structure"
            else:
                fo = DS.formule_seule(E[i], E[j], self.formules, self.params)
                sorte = "formule seule" if fo else "autre"
                if fo:
                    formules[fo] += 1
            c[(t, sorte)] += 1
            if sorte == "autre":
                suites[t][min(max((n for _, _, n in res.blocks), default=1), 6)] += 1
            if sorte == "autre" and t >= 0.3:
                ex[t].append((part, len(ident), (i, j)))
        out = {"candidats": len(cand), "au_dessus_hors_porte": au_dessus,
               "tranches": {f"{t:.1f}": {s: c[(t, s)] for s in ("formule seule", "structure", "autre")} for t in TRANCHES},
               "suites": {f"{t:.1f}": {str(n): suites[t][n] for n in range(1, 7)} for t in TRANCHES},
               "formules": formules.most_common(10)}
        for t in (0.4, 0.3):
            xs = sorted(ex[t], key=lambda x: (-x[0], -x[1], -self.poids(x[2])))
            out[f"ex_{t:.1f}"] = [self.ex(k, f"{100 * p:.0f} % identiques") for p, _, k in xs[:N_EX]]
            out[f"n_ex_{t:.1f}"] = len(xs)
        return out

    # ------------------------------------------------------------ 4. formes et تطابق
    def formes_seules(self) -> dict:
        F, E, Q, params = self.F, self.E, self.Q, self.params
        Es = [sans_tashabuh(x) for x in E]
        p1 = set(PO.porte1(F, Q, params))
        avant = {"porte 2": set(PO.porte2(F, E, params)), "porte 3": set(PO.porte3(F, E, params)),
                 "courte": set(PO.porte_courte(E, F, Q, params))}
        apres = {"porte 2": set(PO.porte2(F, Es, params)), "porte 3": set(PO.porte3(F, Es, params)),
                 "courte": set(PO.porte_courte(Es, F, Q, params))}
        out = {"portes": {}}
        for nom in avant:
            out["portes"][nom] = {"avant": len(avant[nom]), "apres": len(apres[nom]),
                                  "perdues": len(avant[nom] - apres[nom]), "gagnees": len(apres[nom] - avant[nom])}
        u_av = p1.union(*avant.values())
        u_ap = p1.union(*apres.values())
        perdues = sorted(u_av - u_ap, key=lambda k: -self.poids(k))
        gagnees = sorted(u_ap - u_av, key=lambda k: -self.poids(k))
        def deplace(k) -> bool:                       # un mot de même base ou de même racine, déplacé
            res = P.compare(E[k[0]], E[k[1]], None)
            return any(o.kind == "O3" and any(res.matches[i][1] in (1, 2, 3) for i in o.a) for o in res.ops)
        out.update({"perdues_deplace": sum(map(deplace, perdues)), "gagnees_deplace": sum(map(deplace, gagnees)),
                    "porte_des_formes_avant": len(u_av), "porte_des_formes_apres": len(u_ap),
                    "perdues": len(perdues), "gagnees": len(gagnees),
                    "ex_perdues": [self.ex(k) for k in perdues[:N_EX]], "ex_gagnees": [self.ex(k) for k in gagnees[:N_EX]],
                    "echelle": dict(collections.Counter(x["porte"] for x in self.paires.values()
                                                        if x["porte"] in ("bases", "racines")))})
        return out

    # ------------------------------------------------------------ 5. la couverture
    def couverture(self, m: dict) -> dict:
        cj = json.loads((SORTIES / "tables" / "couverture.json").read_text(encoding="utf-8"))
        en_paire = {k for p in self.paires for k in p}
        seuls = {k for p in self.structs for k in p} - en_paire
        so = cj["sondes"]
        return {"code": cj["code"], "date": cj["date"],
                "sonde_bases": so["bases"]["nouvelles_variation"], "sonde_racines": so["racines"]["seulement_par_la_racine"],
                "sonde_courts": so["courts"]["paires_une_zone"], "sonde_surveilles": so["surveilles"]["paires"],
                "coupure": so["coupure"]["sans_segments_en_paire"], "coupure_variation": so["coupure"]["dont_variation"],
                "porte_courte": sum(1 for x in self.paires.values() if x["porte"] == "courte"),
                "relue": sum(1 for x in self.paires.values() if x.get("lecture")),
                "structures": len(self.structs), "textes_seulement_en_structure": len(seuls),
                "cases_seulement_en_structure": sum(len(self.F[k]) * len(self.r.textes[k].refs) for k in seuls),
                "formule_seule": sum(1 for x in _lire(f"description_{D}.csv") if x.get("formule")),
                "cases": cj["souple"]["cases"], "cases_total": cj["souple"]["cases_total"],
                "sauver": {"un court et un long (hors formule seule)": m["courtes"]["trou"] - m["courtes"]["trou_formule"],
                           "deux courts sans mot non surveillé": m["courtes"]["courts_laissees"],
                           "porte 3 entre 40 et 50 % (« autre »)": m["porte3"]["tranches"]["0.4"]["autre"],
                           "versets en variation sans paire de segments": so["coupure"]["dont_variation"]}}


# ---------------------------------------------------------------- page

def _paires(xs: list[dict]) -> str:
    if not xs:
        return "<p class='small'>Aucune.</p>"
    out = []
    for x in xs:
        ca, cb = CL.lire(x["couleurs"])
        out.append(f"<div class='pr'><div class='ar'>{CL.html(x['a'].split(), ca)}</div>"
                   f"<div class='ar'>{CL.html(x['b'].split(), cb)}</div>"
                   f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])}"
                   + (f" · {E(x['note'])}" if x.get("note") else "") + "</div></div>")
    return f"<div class='cote'>{''.join(out)}</div>"


def _liste(xs) -> str:
    return " · ".join(f"<span style='unicode-bidi:isolate;white-space:nowrap'><bdi class='ar-i' dir='rtl'>{E(a)}</bdi>"
                      + (f" <span class='small'>({E(str(b))})</span>" if str(b) else "") + "</span>" for a, b in xs)


def page_essai(m: dict) -> str:
    s, ph, co, p3, fs, cv = (m["surveilles"], m["portes_huruf"], m["courtes"], m["porte3"], m["formes"],
                             m["couverture"])
    g1 = barres(list(s["occurrences"]), [("occurrences dans les textes", list(s["occurrences"].values()), "var(--s1)")],
                "Les mots surveillés de la porte 1, par sorte (occurrences)", fmt=nb,
                notes=[f"{nb(v)} formes" for v in s["mots"].values()])
    g2 = barres(["aujourd'hui", "relue seule (B)", "séparée", "mots pleins seuls"],
                [("paires", [ph["aujourdhui"], ph["relue_B"], ph["separee"], ph["pleins_seuls"]], "var(--s1)")],
                "Quatre portes : nombre de paires (segments)", fmt=nb)
    g3 = barres(["le court inclus", "une zone remplacée"],
                [("formule seule (M-115)", [co["trou_inclus_formule"], co["trou_remplace_formule"]], "var(--s4)"),
                 ("autre", [co["trou_inclus"] - co["trou_inclus_formule"], co["trou_remplace"] - co["trou_remplace_formule"]],
                  "var(--s1)")], "Un texte court et un long, une zone : paires hors de toute porte", fmt=nb)
    tr = p3["tranches"]
    cats = [f"{t}–{float(t) + 0.1:.1f}".replace(".", ",") for t in tr]
    g4 = barres(cats, [(n, [tr[t][n] for t in tr], col) for n, col in
                       (("formule seule", "var(--s4)"), ("structure", "var(--grey)"), ("autre", "var(--s1)"))],
                "Porte 3 sans seuil : paires nouvelles par part de mots identiques", fmt=nb)
    pts = fs["portes"]
    g5 = barres(list(pts), [("perdues", [pts[k]["perdues"] for k in pts], "var(--s2)"),
                            ("gagnées", [pts[k]["gagnees"] for k in pts], "var(--s1)")],
                "Alignement des seules formes identiques : ce qui change")
    sv = cv["sauver"]
    g6 = barres(["un court, un long", "deux courts", "porte 3, 40–50 %", "versets"],
                [("paires", list(sv.values()), "var(--s1)")], "Paires hors du tri qu'on pourrait sauver", fmt=nb,
                notes=["hors formule seule", "sans mot non surveillé", "« autre »", "sans paire de segments"])
    tp = "".join(f"<tr><td>{E(k)}</td><td class='n'>{nb(v['avant'])}</td><td class='n'>{nb(v['apres'])}</td>"
                 f"<td class='n'>{nb(v['perdues'])}</td><td class='n'>{nb(v['gagnees'])}</td></tr>" for k, v in pts.items())
    t3 = "".join(f"<tr><td>{c}</td>" + "".join(f"<td class='n'>{nb(tr[t][n])}</td>" for n in ("formule seule", "structure", "autre"))
                 + f"<td class='n'>{nb(sum(tr[t].values()))}</td></tr>" for c, t in zip(cats, tr))
    cumul = 0
    cum = []
    for t in tr:
        cumul += sum(tr[t].values())
        cum.append(f"seuil {t.replace('.', ',')} : +{nb(cumul)}")
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:20px;line-height:1.9}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}
.regles td{{vertical-align:top}}</style>
<h1>Essai M-116 : revue des portes et de la couverture</h1>
<p>Vos questions du 22 décembre (code {E(m.get('code', ''))}, {E(m.get('date', ''))}). Segments souples, matériau d'aujourd'hui ({nb(ph['aujourdhui'])} paires, {nb(cv['structures'])}
structures de حروف). <b>Rien n'est changé</b> : chaque mesure refait une porte autrement et compte ce qui bouge.</p>
{CL.LEGENDE}

<h2>1. Les حروف : peut-on séparer leur tri de celui des autres mots ?</h2>
<p>Aujourd'hui les حروف agissent à trois endroits : (1) la porte 1 les range parmi les <b>mots surveillés</b>, avec d'autres
mots : un mot surveillé ne compte que pris dans une suite commune de 2 mots identiques ; (2) les portes 2, 3 et courte les
comptent comme des mots (mots identiques, zones) ; (3) la relue (M-109) les met à part (règle B : un حرف compte s'il est
ancré à un mot plein commun) et la porte prend <b>les deux lectures ensemble</b>.</p>
{g1}
<p>Les mots surveillés mêlent trois sortes : {nb(s['mots']['حروف'])} حروف ({nb(s['occurrences']['حروف'])} occurrences),
{nb(s['mots']['autres mots sans racine'])} autres mots sans racine (pronoms, démonstratifs, relatifs :
{_liste([(w, '') for w in s['autres_exemples'][:8]])}), et {nb(s['mots']['mots pleins fréquents'])} mots pleins
fréquents, présents dans 2 % des textes ou plus (part des textes, en %) : {_liste(s['pleins_frequents'][:14])}.</p>
{g2}
<div class='wrap'><table><tr><th>porte</th><th class='n'>paires</th><th>ce qu'elle lit</th></tr>
<tr><td>aujourd'hui</td><td class='n'>{nb(ph['aujourdhui'])}</td><td>l'ancienne lecture (les حروف comptent comme des mots) <b>ou</b> la relue</td></tr>
<tr><td>relue seule (règle B)</td><td class='n'>{nb(ph['relue_B'])}</td><td>un حرف compte seulement ancré à un mot plein commun</td></tr>
<tr><td>séparée</td><td class='n'>{nb(ph['separee'])}</td><td>la relue (règle B), où <b>seuls les حروف</b> ont leur règle (l'ancrage) :
tout autre mot compte toujours, même fréquent ou sans racine</td></tr>
<tr><td>mots pleins seuls</td><td class='n'>{nb(ph['pleins_seuls'])}</td><td>aucun حرف ne compte, même ancré</td></tr></table></div>
<p>Séparer entièrement (porte des mots pleins seuls) : {nb(ph['perdues_pleins_seuls'])} paires d'aujourd'hui sortiraient,
{nb(ph['gagnees_pleins_seuls'])} entreraient. Parmi celles qui sortiraient, {nb(ph['tenues_par_un_harf_libre'])} ne tiennent
que par un حرف <b>libre</b> (elles sortent déjà de la relue seule) et {nb(ph['tenues_par_un_harf_ancre'])} ne tiennent que par
un حرف <b>ancré</b> (la relue seule les garde).</p>
<p><b>Une part de ces pertes vient des longueurs, non de la ressemblance.</b> Les portes demandent 4 cases au plus court
texte (les portes 1, 2, 3 et l'échelle) ; sans ses حروف, un texte raccourcit. Des {nb(ph['tenues_par_un_harf_libre'])} paires
tenues par un حرف libre, {nb(ph['raccourcies_libres'])} passent sous 4 cases quand on retire leurs حروف libres ; des
{nb(ph['tenues_par_un_harf_ancre'])} tenues par un حرف ancré, {nb(ph['raccourcies_ancres'])} passent sous 4 cases sans aucun
حرف. Elles tombent alors dans le trou de la section 2 (un court et un long).</p>
<p><b>La porte séparée</b> (une règle par sorte de mot : les حروف par l'ancrage, tous les autres mots comptés) :
{nb(ph['separee'])} paires ; par rapport à la relue seule, {nb(ph['separee_gagnees_sur_relue'])} entrent et
{nb(ph['separee_perdues_sur_relue'])} sortent (portes d'entrée :
{', '.join(f"{p} : {nb(n)}" for p, n in ph['portes_separee_gagnees'].items())}) ; par rapport à aujourd'hui, {nb(ph['separee_gagnees'])} entrent et
{nb(ph['separee_perdues'])} sortent.</p>
<details><summary>Ce que la porte séparée fait entrer (les plus répétées)</summary>{_paires(ph['ex_separee'])}</details>
<h3>Tenues seulement par un حرف ancré (les plus proches)</h3>{_paires(ph['ex_ancres'])}
<h3>Tenues seulement par un حرف libre</h3>{_paires(ph['ex_libres'])}
<details><summary>Les paires que la porte des mots pleins seuls ferait entrer</summary>{_paires(ph['ex_gagnees'])}</details>

<h2>2. Porte 2 et porte courte : la même logique ?</h2>
<div class='wrap'><table class='regles'><tr><th></th><th>porte 2</th><th>porte courte</th></tr>
<tr><td>règle</td><td colspan='2'><b>une seule zone de changement, tout le reste identique et à sa place</b></td></tr>
<tr><td>longueur</td><td>le plus court texte a 4 cases ou plus</td><td>les <b>deux</b> textes ont 2 ou 3 cases</td></tr>
<tr><td>mots identiques</td><td>au moins 3 (même début et même fin)</td><td>au moins 2, dont un mot non surveillé</td></tr>
<tr><td>un mot déplacé</td><td>refusé</td><td>compté comme une zone</td></tr>
<tr><td>vue</td><td>« variation » si la moitié des mots est identique, sinon « partage »</td><td>toujours « variation » (2 sur 3 au moins)</td></tr></table></div>
<p>Oui : c'est la même règle, appliquée à deux tranches de longueur, avec des minimums différents. Mais la limite laisse
un trou : la porte 2 veut 4 cases au plus court, la porte courte deux textes courts, les portes 1, 3 et l'échelle 4 cases.
Un texte de 2 ou 3 cases et un texte de 4 cases ou plus n'entrent donc par aucune porte de l'ancienne lecture ; seule la
relue en prend ({nb(sum(co['court_long_dans_la_porte'].values()))}), quand le long, sans ses حروف libres, n'a plus que 2 ou
3 mots.</p>
{g3}
<p>Paires à une zone entre un texte court et un long : <b>{nb(co['trou'])}</b> ({nb(co['textes_courts_touches'])} textes
courts) ; le court est inclus en entier dans le long dans {nb(co['trou_inclus'])} cas ; {nb(co['trou_formule'])} sont des
« formule seule » (M-115). Les textes courts qui en font le plus : {_liste(co['courts_les_plus_pris'][:10])}.</p>
<h3>Le court inclus dans le long (hors formule seule)</h3>{_paires(co['ex_inclus'])}
<h3>Une zone remplacée (hors formule seule)</h3>{_paires(co['ex_remplace'])}
<p>Si la règle fusionnée gardait aussi le seuil de la porte 3 (au moins la moitié du plus long texte identique), elle
prendrait {nb(co['trou_moitie'])} de ces paires ({nb(co['trou_moitie_hors_formule'])} hors formule seule), et
{nb(co['porte2_sous_moitie'])} des {nb(co['porte2_pure'])} paires de la seule porte 2 sortiraient (dont
{nb(co['porte2_sous_moitie_formule'])} « formule seule », M-115 ; l'échelle pourrait en reprendre au plus
{nb(co['porte2_sous_moitie_racines'])}) : la porte 2 n'a pas de seuil, c'est d'elle que viennent la
plupart des paires « formule seule ».</p>
<p>Deux textes courts à une zone : {nb(co['courts_une_zone'])} paires ; {nb(co['courts_dans_la_porte'])} sont dans la porte ;
<b>{nb(co['courts_laissees'])}</b> restent dehors parce qu'aucun de leurs mots identiques n'est un mot non surveillé.</p>
<details><summary>Les plus répétées</summary>{_paires(co['ex_laissees'])}</details>

<h2>3. Le seuil de la porte 3 est-il indispensable ?</h2>
<p>La porte 3 prend deux textes de 4 cases ou plus, au plus 2 zones, le reste identique, au moins 3 mots identiques, et
<b>au moins la moitié des mots du plus long texte identiques</b>. Refaite sans ce dernier seuil, elle ferait entrer :</p>
{g4}
<div class='wrap'><table><tr><th>part identique</th><th class='n'>formule seule</th><th class='n'>structure de حروف</th>
<th class='n'>autre</th><th class='n'>total</th></tr>{t3}</table></div>
<p class='small'>En cumul : {' ; '.join(cum)}. Formules les plus fréquentes : {_liste(p3['formules'][:6])}.</p>
<p>Les paires « autre » entre 40 et 50 %, par la longueur de leur plus longue suite de mots identiques :
{' ; '.join(f"{n}{' et plus' if n == '6' else ''} mot{'s' if n != '1' else ''} : <b>{nb(v)}</b>" for n, v in p3['suites']['0.4'].items())}.</p>
<h3>« Autre », entre 40 et 50 % ({nb(p3.get('n_ex_0.4', 0))} paires)</h3>{_paires(p3.get('ex_0.4', []))}
<details><summary>« Autre », entre 30 et 40 % ({nb(p3.get('n_ex_0.3', 0))} paires)</summary>{_paires(p3.get('ex_0.3', []))}</details>

<h2>4. Racines, bases, formes : séparées de la تطابق ?</h2>
<p>Les portes 1, 2, 3 et courte comptent les <b>formes identiques</b> (تطابق) ; l'échelle (M-46) prend ensuite, à part, les
paires par bases ({nb(fs['echelle'].get('bases', 0))}) et par racines ({nb(fs['echelle'].get('racines', 0))}), qui ne
construisent pas les familles. Mais le comparateur aligne aussi les mots de même base ou de même racine, et les portes 2,
3 et courte lisent ses zones et ses mots déplacés. Refaites avec un alignement des seules formes identiques :</p>
{g5}
<div class='wrap'><table><tr><th>porte</th><th class='n'>avant</th><th class='n'>formes seules</th><th class='n'>perdues</th>
<th class='n'>gagnées</th></tr>{tp}</table></div>
<p>Porte des formes (1, 2, 3, courte ensemble) : {nb(fs['porte_des_formes_avant'])} paires avant, {nb(fs['porte_des_formes_apres'])}
avec les formes seules ; {nb(fs['perdues'])} perdues (dont {nb(fs['perdues_deplace'])} où un mot de même base ou de même
racine est déplacé), {nb(fs['gagnees'])} gagnées (dont {nb(fs['gagnees_deplace'])}).</p>
<details><summary>Perdues</summary>{_paires(fs['ex_perdues'])}</details>
<details><summary>Gagnées</summary>{_paires(fs['ex_gagnees'])}</details>

<h2>5. La couverture</h2>
<p>Ses chiffres sont refaits à chaque calcul entier (code {E(cv['code'])}, {E(cv['date'])}) : ils sont à jour. Ses phrases
ne le sont pas toutes :</p>
<ul>
<li>(a) « par bases » : il ne reste que <b>{nb(cv['sonde_bases'])}</b> paires ; (e) « par racines » : <b>{nb(cv['sonde_racines'])}</b>.
Depuis M-46, l'échelle prend ces paires : les deux sondes ne trouvent plus rien.</li>
<li>(b) « les textes de 2 ou 3 cases n'entrent jamais dans une paire » : faux depuis M-46 ; la porte courte en prend
{nb(cv['porte_courte'])}. Mais le trou de la section 2 (un court et un long) n'y est pas décrit.</li>
<li>(c) les {nb(cv['sonde_surveilles'])} paires de mots surveillés seuls et (d) la coupure ({nb(cv['coupure'])} paires de
versets sans paire de segments, dont {nb(cv['coupure_variation'])} en « variation ») restent justes.</li>
<li>Rien n'y dit encore : la relue (M-109, {nb(cv['relue'])} paires entrées), les structures de حروف (M-113 :
{nb(cv['structures'])} paires sorties ; {nb(cv['textes_seulement_en_structure'])} textes n'étaient en paire que par elles et
comptent maintenant hors des paires), les {nb(cv['formule_seule'])} paires « formule seule » (M-115 ; toujours des paires).</li>
</ul>
{g6}
<p class='small'>Table : <code>tables/essai_m116.json</code>. Calcul : <code>python -m etude.essai_m116</code>.</p>"""
    return page("Essai M-116", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    if "--page" in sys.argv:                                # la page seule, depuis la table
        m = json.loads((SORTIES / "tables" / "essai_m116.json").read_text(encoding="utf-8"))
        (SORTIES / "essai_m116.html").write_text(page_essai(m), encoding="utf-8")
        return
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    r = R.recenser(C.load(), D, params)
    es = Essai(r, params)
    m = {}
    for nom, f in (("surveilles", es.surveilles), ("portes_huruf", es.portes_huruf), ("courtes", es.courtes),
                   ("formes", es.formes_seules), ("porte3", es.porte3_sans_seuil)):
        m[nom] = f()
        print(nom, {k: v for k, v in m[nom].items() if not isinstance(v, (list, dict))}, round(time.time() - t0), flush=True)
    m["couverture"] = es.couverture(m)
    from . import trace
    m["code"], m["date"] = trace.code(), time.strftime("%Y-%m-%d")
    (SORTIES / "tables" / "essai_m116.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "essai_m116.html").write_text(page_essai(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
