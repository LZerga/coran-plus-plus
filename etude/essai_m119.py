"""M-119 : les mots communs épars, la pause, la portée (mesures seulement ; la porte ne change pas).

1. **Mots épars** : les paires de segments sans suite identique de 3 mots et sous la moitié (`revue_portes.sorte`) ; le plus
   petit passage de chaque texte qui contient tous les mots communs comptés ; sa densité ; l'ordre.
2. **Pause** : les paires de versets sans aucune paire de segments : une suite de 3 mots par-dessus une pause ; deux
   segments voisins réunis qui passent la porte ; le reste.
3. **Portée** : les racines et les حروف, dans tout le Coran et dans les paires.

`python -m etude.essai_m119` : `tables/essai_m119.json`, page `essai_m119.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import huruf as HU
from . import pairs as P
from . import porte_huruf as PH
from . import portes as PO
from . import revue_portes as RV
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page

DENSITES = ("moins de 1/4", "1/4 à 1/2", "1/2 à 3/4", "3/4 et plus")
CAUSES = ("une suite passe par-dessus la pause", "deux segments voisins réunis", "répandue dans le verset")
N_EX = 6


def passage(X: list[str], S: set[str]) -> tuple[int, int]:
    """Le plus petit passage de X (début, fin exclue) qui contient chaque mot de S."""
    vus, g, best = collections.Counter(), 0, (0, len(X))
    for d, w in enumerate(X):
        if w in S:
            vus[w] += 1
        while len(vus) == len(S):
            if d + 1 - g < best[1] - best[0]:
                best = (g, d + 1)
            if X[g] in S:
                vus[X[g]] -= 1
                if not vus[X[g]]:
                    del vus[X[g]]
            g += 1
    return best


def classe_densite(x: float) -> str:
    return DENSITES[min(int(4 * x), 3)]


def suite_sur_pause(A: list[str], B: list[str], ca: set[int], cb: set[int], n: int = 3) -> list[str] | None:
    """La plus longue suite identique d'au moins n mots qui passe par-dessus une coupure de A ou de B (`ca`, `cb` : les
    places où commence un nouveau segment). Une واو finale ne compte pas (M-48 : elle ouvre ce qui suit)."""
    best, prev = None, [0] * (len(B) + 1)
    for i, x in enumerate(A):
        cur = [0] * (len(B) + 1)
        for j, y in enumerate(B):
            if x == y:
                L = cur[j + 1] = prev[j] + 1
                if x != "و" and L >= n and (best is None or L > len(best)) and (
                        any(k in ca for k in range(i - L + 2, i + 1)) or any(k in cb for k in range(j - L + 2, j + 1))):
                    best = A[i - L + 1:i + 1]
        prev = cur
    return best


def epars(fiches: list[dict], Q: set[str], params: dict, juges: dict) -> dict:
    xs = [x for x in fiches if RV.sorte(x) == RV.SORTES[2]]
    out = {"paires": len(xs), "densite": collections.Counter(), "ordre": collections.Counter(), "croise": collections.Counter(),
           "juges": collections.defaultdict(collections.Counter), "juges_ordre": collections.defaultdict(collections.Counter),
           "portes": collections.Counter(x["porte"] for x in xs), "moins_de_2": 0,
           "forts": collections.Counter(), "juges_forts": collections.defaultdict(collections.Counter)}
    lignes, exemples = [], collections.defaultdict(list)
    for x in xs:
        A, B = x["texte_a"].split(), x["texte_b"].split()
        S = PO.compte(A, B, Q, params["porte"]["suite_min"])
        if len(S) < 2:
            out["moins_de_2"] += 1
            continue
        a, b = passage(A, S), passage(B, S)
        d = min(len(S) / (a[1] - a[0]), len(S) / (b[1] - b[0]))
        o = "même ordre" if float(x["ordre"]) >= 1 else "ordre différent"
        c = classe_densite(d)
        out["densite"][c] += 1
        out["ordre"][o] += 1
        nf = min(sum(w not in Q for w in S), 4)
        out["forts"][nf] += 1
        out["croise"][f"{c} | {o}"] += 1
        v = juges.get(frozenset((x["texte_a"], x["texte_b"])))
        if v:
            out["juges"][c][v] += 1
            out["juges_ordre"][o][v] += 1
            out["juges_forts"][nf][v] += 1
        lignes.append([x["id"], x["porte"], x["texte_a"], x["refs_a"], x["texte_b"], x["refs_b"], len(S), a[1] - a[0],
                       b[1] - b[0], len(A), len(B), round(d, 3), o, nf, v or ""])
        exemples[nf].append((x, sorted(S), a, b, len(S), o))
    # un exemple sur (n / N_EX), dans l'ordre de la table : pas de choix à la main
    out["exemples"] = {c: [{"a": x["texte_a"], "b": x["texte_b"], "ra": x["refs_a"].split()[0], "rb": x["refs_b"].split()[0],
                            "mots": s, "pa": a, "pb": b, "n": n, "ordre": o}
                           for x, s, a, b, n, o in v[::max(1, len(v) // N_EX)][:N_EX]] for c, v in exemples.items()}
    with open(SORTIES / "tables" / "mots_epars_souple.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["id", "porte", "texte_a", "refs_a", "texte_b", "refs_b", "mots_comptes", "passage_a", "passage_b",
                    "longueur_a", "longueur_b", "densite", "ordre", "mots_non_surveilles", "jugement"])
        w.writerows(lignes)
    return out


def _passe(L: PH.Lecteur, i: int, j: int, params: dict) -> bool:
    """La porte 1, 2 ou 3 (ancienne lecture) ou la relue prend le couple (i, j) des textes de L."""
    A, B = L.F[i], L.F[j]
    if len(PO.compte(A, B, L.Q, params["porte"]["suite_min"])) >= params["porte"]["mots_comptes_min"]:
        return True
    ps, plein = L.relue(i, j)
    return plein and bool(ps)


def pause(rs, rv, segs_du_verset: dict[str, list], Q: set[str], Qs: dict, params: dict, sans: list) -> dict:
    sortes: dict = collections.defaultdict(collections.Counter)
    causes, vues, ex = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(list)
    E_, place = [], {}

    def num(ref: str, u: int, n: int) -> int:
        if (ref, u, n) not in place:
            place[(ref, u, n)] = len(E_)
            E_.append([e for s in segs_du_verset[ref][u:u + n] for e in s])
        return place[(ref, u, n)]
    couples, lig = [], []
    for f in sans:
        ra, rb = rv.textes[f.a].refs[0], rv.textes[f.b].refs[0]
        sa, sb = segs_du_verset[ra], segs_du_verset[rb]
        A, B = rv.textes[f.a].forms, rv.textes[f.b].forms
        ca, cb = _coupures(sa), _coupures(sb)
        s = suite_sur_pause(A, B, ca, cb)
        cand = []
        if not s:
            for u in range(len(sa)):
                for n in (1, 2):
                    if u + n <= len(sa):
                        for v in range(len(sb)):
                            for m in (1, 2):
                                if v + m <= len(sb) and n + m > 2:
                                    cand.append((num(ra, u, n), num(rb, v, m)))
        couples.append((f, ra, rb, s, cand))
    L = PH.Lecteur(E_, Q, Qs, params)
    jeux = [set(x) for x in L.F]
    for f, ra, rb, s, cand in couples:
        quoi = " ".join(s) if s else ""
        if s:
            c = CAUSES[0]
        else:
            c = CAUSES[2]
            for i, j in cand:
                if len(jeux[i] & jeux[j]) >= 2 and _passe(L, i, j, params):
                    c, quoi = CAUSES[1], " ".join(L.F[i]) + " / " + " ".join(L.F[j])
                    break
        vue = f.vue
        causes[c] += 1
        vues[vue][c] += 1
        sortes[c][RV.sorte(f.x)] += 1
        lig.append([ra, rb, c, vue, f.porte, round(f.degre, 3), quoi])
        ex[c].append({"ra": ra, "rb": rb, "a": " ".join(rv.textes[f.a].forms), "b": " ".join(rv.textes[f.b].forms),
                      "quoi": quoi, "degre": f.degre})
    with open(SORTIES / "tables" / "pause_versets.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["verset_a", "verset_b", "cause", "vue", "porte", "degre", "ce_qui_se_voit"])
        w.writerows(lig)
    longues = sorted(ex[CAUSES[0]], key=lambda x: -len(x["quoi"].split()))
    exs = {CAUSES[0]: longues[:N_EX]}
    for c in CAUSES[1:]:
        exs[c] = sorted(ex[c], key=lambda x: -x["degre"])[:N_EX]
    return {"paires": len(sans), "causes": causes, "vues": vues, "sortes": sortes, "exemples": exs,
            "suites": collections.Counter(min(len(x["quoi"].split()), 8) for x in ex[CAUSES[0]])}


def _coupures(segs: list[list]) -> set[int]:
    out, n = set(), 0
    for s in segs[:-1]:
        n += len(s)
        out.add(n)
    return out


def portee(rs, dans: set[tuple[int, int]]) -> dict:
    """Occurrences des mots à racine et des حروف : tout le Coran, et dans un segment en paire ; racines avec substitution."""
    en = {k for p in dans for k in p}
    c, rac, rac_p = collections.Counter(), collections.Counter(), collections.Counter()
    for k, t in enumerate(rs.textes):
        n = len(t.refs)
        for e, h in zip(t.seg.els, HU.drapeaux(t.seg.els)):
            cle = "racine" if e.kind == "root" else "harf" if h else "autre"
            c[cle] += n
            if e.kind == "root":
                rac[e.root] += n
            if k in en:
                c[cle + "_paire"] += n
                if e.kind == "root":
                    rac_p[e.root] += n
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / "ensembles_racines.csv", encoding="utf-8-sig", newline="") as f:
        ens = list(csv.DictReader(f))
    return {**c, "racines": len(rac), "racines_dans_une_paire": len(rac_p), "plusieurs_formes": sum(int(x["sigha"]) > 1 for x in ens), "substituees": len({x["racine"] for x in RV._lire("racines_paires.csv")})}


class Textes:
    """Les textes d'un découpage, comme `recensement.recenser`, sans chercher ses paires (long, inutile ici)."""

    def __init__(self, units, decoupage: str, params: dict):
        from . import recensement as R
        from . import variations as V
        types, occ = V.segment_types(V.load_segments(units, decoupage))
        self.textes = [R.Texte(k, s, occ[k], R.niveau(len(s.els), params["niveaux"])) for k, s in enumerate(types)]


def mesurer() -> dict:
    import yaml

    from . import corpus as C
    from . import hors_porte as HP
    from . import variations as V
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    rs, rv = Textes(units, "souple", params), Textes(units, "aya", params)
    Q = PO.surveilles(rs.textes, params)
    Qs = {nom: PO.surveilles_ecriture(rs.textes, params, nom) for nom in params["porte"].get("echelle") or []}
    idx = {" ".join(t.forms): k for k, t in enumerate(rs.textes)}
    idv = {" ".join(t.forms): k for k, t in enumerate(rv.textes)}
    fs, fv = RV._lire("fiches_souple.csv"), RV._lire("fiches_aya.csv")
    dans = {tuple(sorted((idx[x["texte_a"]], idx[x["texte_b"]]))) for x in fs}
    out = {"epars": epars(fs, Q, params, RV.jugements()), "portee": portee(rs, dans)}
    segs = collections.defaultdict(list)
    for s in V.load_segments(units, "souple"):
        segs[s.els[0].ref.rsplit(":", 1)[0]].append(s.els)

    class F:                                    # une fiche de verset relue dans la table
        def __init__(self, x):
            self.a, self.b, self.porte, self.degre, self.x = idv[x["texte_a"]], idv[x["texte_b"]], x["porte"], float(x["degre"]), x
    sans = HP.versets_sans_segments(rs.textes, dans, rv.textes, [F(x) for x in fv])
    var = {(x["texte_a"], x["texte_b"]) for x in RV._lire("versets_sans_segments.csv")}
    for f in sans:
        f.vue = "variation" if (f.x["texte_a"], f.x["texte_b"]) in var else "partage"
    out["pause"] = pause(rs, rv, segs, Q, Qs, params, sans)
    return out


def _marque(txt: str, mots: set[str], pas: tuple[int, int]) -> str:
    """Le texte ; ses mots communs en gras, le reste du passage normal, hors du passage en gris."""
    out = []
    for i, w in enumerate(txt.split()):
        c = "ep-c" if w in mots and pas[0] <= i < pas[1] else "ep-p" if pas[0] <= i < pas[1] else "ep-h"
        out.append(f"<span class='{c}'>{E(w)}</span>")
    return " ".join(out)


def _suite(txt: str, quoi: str) -> str:
    q = quoi.split()
    w = txt.split()
    i = next((i for i in range(len(w) - len(q) + 1) if w[i:i + len(q)] == q), None) if q else None
    return _marque(txt, set(q), (i, i + len(q))) if i is not None else E(txt)


def _tableau(tete: str, lignes: dict, total: int) -> str:
    return (f"<div class='wrap'><table><tr><th>{E(tete)}</th><th class='n'>paires</th><th class='n'>part</th></tr>" + "".join(
        f"<tr><td>{E(k)}</td><td class='n'>{nb(v)}</td><td class='n'>{100 * v / total:.0f} %</td></tr>"
        for k, v in lignes.items()) + "</table></div>")


def page_essai(m: dict) -> str:
    e, p, o = m["epars"], m["pause"], m["portee"]
    n = sum(e["densite"].values())
    noms = {k: ("aucun mot non surveillé" if not k else f"{k} mot{'s' if k > 1 else ''} non surveillé{'s' if k > 1 else ''}"
                + (" ou plus" if k == 4 else "")) for k in range(5)}
    ex_e = "".join(f"<h3>{E(noms[c][0].upper() + noms[c][1:])}</h3>" + "".join(
        f"<div class='pr'><div class='ar'>{_marque(x['a'], set(x['mots']), x['pa'])}</div><div class='ar'>"
        f"{_marque(x['b'], set(x['mots']), x['pb'])}</div><div class='small'>{E(x['ra'])} / {E(x['rb'])} · {x['n']} mots communs "
        f"comptés, dans un passage de {x['pa'][1] - x['pa'][0]} et de {x['pb'][1] - x['pb'][0]} mots · {E(x['ordre'])}</div></div>"
        for x in e["exemples"].get(c, [])) for c in noms)
    ex_p = "".join(f"<h3>{E(c[0].upper() + c[1:])}</h3>" + "".join(
        f"<div class='pr'><div class='ar'>{_suite(x['a'], x['quoi'] if c == CAUSES[0] else '')}</div><div class='ar'>"
        f"{_suite(x['b'], x['quoi'] if c == CAUSES[0] else '')}</div><div class='small'>{E(x['ra'])} / {E(x['rb'])}"
        + (f" · les segments réunis : <bdi class='ar-i' dir='rtl'>{E(x['quoi'])}</bdi>" if c == CAUSES[1] else "") + "</div></div>"
        for x in p["exemples"].get(c, [])) for c in CAUSES)
    corps = f"""<style>.ep-c{{font-weight:700;color:var(--ink)}}.ep-p{{color:var(--ink2)}}.ep-h{{opacity:.4}}
.pr{{border-bottom:1px solid var(--line);padding:8px 0}}.pr .ar{{font-size:21px;line-height:1.9}}</style>
<h1>Mots épars, pause, portée (M-119)</h1>
<p>Code {E(m.get('code', ''))}, {E(m.get('date', ''))}. Mesures seulement : la porte ne change pas.</p>
<h2>1. Les mots communs épars</h2>
<p>{nb(e['paires'])} paires de segments ont moins de la moitié de mots identiques et aucune suite identique de 3 mots. Pour
{nb(n)} d'entre elles (au moins 2 mots comptés), on prend le plus petit passage de chaque texte qui contient tous les mots
communs comptés. La <b>densité</b> dit quelle part de ce passage est commune ; on garde le texte le plus dispersé des deux.</p>
{_tableau("densité du passage", {c: e["densite"].get(c, 0) for c in DENSITES}, n)}
{_tableau("ordre des mots communs", e["ordre"], n)}
{RV._tj("vos jugements, par densité", {c: e["juges"].get(c, {}) for c in DENSITES})}
{RV._tj("vos jugements, par ordre", e["juges_ordre"])}
<h3>De quoi sont faits ces mots communs ?</h3>
<p>Un mot <b>surveillé</b> est sans racine, ou présent dans 2 % des textes au moins (<bdi class='ar'>و</bdi>,
<bdi class='ar'>مَا</bdi>, <bdi class='ar'>ٱللَّه</bdi>, <bdi class='ar'>ٱلَّذِين</bdi>…) ; il ne compte que dans une suite commune
de 2 mots, et <bdi class='ar'>و مَا</bdi> ou <bdi class='ar'>و لَا</bdi> suffisent. Mesure ajoutée après les deux premières, en lisant les exemples.</p>
{_tableau("mots communs non surveillés", {noms[k]: e["forts"].get(k, 0) for k in noms}, n)}
{RV._tj("vos jugements, par mots non surveillés", {noms[k]: e["juges_forts"].get(k, {}) for k in noms})}
<p class='small'>En gras, les mots communs comptés ; en gris, ce qui est hors du passage. Exemples pris à pas réguliers dans
la table. Toutes les paires : <code>tables/mots_epars_souple.csv</code>.</p>
{ex_e}
<h2>2. Ce que la pause cache</h2>
<p>{nb(p['paires'])} paires de versets n'ont aucune paire de segments. Elles sont dans le registre des versets, pas dans
celui des segments. Pourquoi :</p>
{_tableau("ce qui les relie", {c: p["causes"].get(c, 0) for c in CAUSES}, p["paires"])}
{_tableau("dont la vue « variation »", {c: p["vues"].get("variation", {}).get(c, 0) for c in CAUSES}, max(1, sum(p["vues"].get("variation", {}).values())))}
<div class='wrap'><table><tr><th>de quoi est faite la ressemblance des deux versets</th>{"".join(f"<th class='n'>{E(c)}</th>" for c in CAUSES)}</tr>{"".join(
        f"<tr><td>{E(k)}</td>" + "".join(f"<td class='n'>{nb(p['sortes'].get(c, {}).get(k, 0))}</td>" for c in CAUSES) + "</tr>" for k in RV.SORTES)}</table></div>
<p class='small'>Une <bdi class='ar'>و</bdi> à la fin de la suite ne compte pas (M-48, M-120) : elle ouvre le segment suivant.
Un verset est lu à sa première place. Toutes les paires : <code>tables/pause_versets.csv</code>.</p>
{ex_p}
<h2>3. Les racines et les حروف : tout le Coran, ou les paires ?</h2>
<div class='wrap'><table><tr><th></th><th class='n'>tout le Coran</th><th class='n'>dans un segment en paire</th></tr>
<tr><td>occurrences de mots à racine</td><td class='n'>{nb(o['racine'])}</td><td class='n'>{nb(o['racine_paire'])}</td></tr>
<tr><td>occurrences de حروف</td><td class='n'>{nb(o['harf'])}</td><td class='n'>{nb(o['harf_paire'])}</td></tr>
<tr><td>racines</td><td class='n'>{nb(o['racines'])}</td><td class='n'>{nb(o['racines_dans_une_paire'])}</td></tr></table></div>
<p>{nb(o['plusieurs_formes'])} racines ont plusieurs صيغ ; {nb(o['substituees'])} racines ont au moins une substitution (deux
صيغ de la racine face à face dans une paire).</p>"""
    return page("Mots épars, pause, portée", corps)


def main() -> None:
    from . import trace
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    m = mesurer()
    m["code"], m["date"] = trace.code(), time.strftime("%Y-%m-%d")
    (SORTIES / "tables" / "essai_m119.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "essai_m119.html").write_text(page_essai(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
