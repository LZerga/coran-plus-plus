"""Essai M-104 (mesure ; rien n'est changé par défaut) : les حروف comptés seulement quand ils sont ancrés.

Un **حرف** (choix de l'auteur, M-104) : un mot sans racine, sans pronom collé (`لَكُم`, `بِه` sont des أسماء), que
l'annotation range parmi les particules, et qui n'est pas un اسم شرط ou استفهام (مَن، مَا… comme dans le الصرف).
Un حرف **compte** (vue des mots) s'il est aligné à un حرف identique et qu'une chaîne de حروف alignés identiques,
consécutifs dans les deux textes, le relie du même côté à une **ancre** : un mot qui n'est pas un حرف, aligné, identique
ou de même base (règle A) ; la règle B ajoute la même racine. Les autres حروف vont à la vue des حروف.

`python -m etude.essai_m104` : `tables/essai_m104.json`, page `essai_m104.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import composition as CO
from . import couleurs as CL
from . import description as DS
from . import pairs as P
from . import text as T
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 104
N_EX = 6
NOMINAUX = {"PRON", "DEM", "REL", "T", "LOC", "N", "PN", "IMPN", "ADJ", "V"}       # étiquettes de l'annotation : أسماء
ISM_SHART_ISTIFHAM = {T.skeleton(w) for w in (                                      # lus sur la base, sans signes
    "مَن", "مَا", "م", "مَاذَا", "مَال", "أَى", "أَي", "أَيّا", "أَيُّهَا", "أَيَّمَا", "أَيِّى", "كَيْف", "أَنَّى", "أَيْن", "أَيْنَمَا",
    "مَتَى", "أَيَّان", "كَم", "حَيْث", "مَهْمَا")}
ANCRES = {"A": (0, 1, 2), "B": (0, 1, 2, 3)}
SORTES = ("compté", "aligné identique, sans ancre", "aligné, autre forme", "sans vis-à-vis")


def est_harf(e: P.El, pos: dict, coupe: dict) -> bool:
    if e.kind != "harf" or e.has_pron:
        return False
    p = pos.get(e.ref, "")
    if p in NOMINAUX:
        return False
    if p in ("COND", "INTG"):
        c = coupe.get(e.ref)
        if c is not None and T.skeleton(c["base"]) in ISM_SHART_ISTIFHAM:
            return False
    return True


def comptes(A, B, res: P.PairResult, ha: list[bool], hb: list[bool], ancres: tuple[int, ...]) -> tuple[set, set]:
    """Les حروف comptés, dans A et dans B."""
    m = res.matches
    out_a, out_b = set(), set()
    for i, (j, c) in m.items():
        if c != 0 or not (ha[i] and hb[j]):
            continue
        for d in (-1, 1):
            k, l = i + d, j + d
            while 0 <= k < len(A) and 0 <= l < len(B) and m.get(k) == (l, 0) and ha[k] and hb[l]:
                k, l = k + d, l + d
            if 0 <= k < len(A) and 0 <= l < len(B) and k in m and m[k][0] == l and m[k][1] in ancres \
                    and not ha[k] and not hb[l]:
                out_a.add(i)
                out_b.add(j)
                break
    return out_a, out_b


def sorte_harf(i: int, m_a: dict, comptes_: set, ha_vis: list[bool]) -> str:
    if i in comptes_:
        return SORTES[0]
    if i not in m_a:
        return SORTES[3]
    j, c = m_a[i]
    return SORTES[1] if c == 0 and ha_vis[j] else SORTES[2]


def mesurer(d: str, r, pos: dict, coupe: dict, alignement: str) -> tuple[dict, dict]:
    csv.field_size_limit(10 ** 9)
    idx = {" ".join(t.forms): t for t in r.textes}
    c = collections.Counter()
    laisses = collections.Counter()
    ex = collections.defaultdict(list)
    if True:                                         # M-113 : les paires et les structures de حروف
        for x in DS.lire_paires(d):
            A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
            res = P.compare(A, B, choix=alignement)
            ha = [est_harf(e, pos, coupe) for e in A]
            hb = [est_harf(e, pos, coupe) for e in B]
            inv = {j: (i, k) for i, (j, k) in res.matches.items()}
            c["paires"] += 1
            c["mots"] += len(A) + len(B)
            c["harf"] += sum(ha) + sum(hb)
            for regle, anc in ANCRES.items():
                ca, cb = comptes(A, B, res, ha, hb, anc)
                c[f"comptes_{regle}"] += len(ca) + len(cb)
                if regle == "A":
                    s_a = [sorte_harf(i, res.matches, ca, hb) for i in range(len(A)) if ha[i]]
                    s_b = [sorte_harf(j, inv, cb, ha) for j in range(len(B)) if hb[j]]
                    for s in s_a + s_b:
                        c[s] += 1
                    for i in range(len(A)):
                        if ha[i] and i not in ca:
                            laisses[A[i].form] += 1
                    for j in range(len(B)):
                        if hb[j] and j not in cb:
                            laisses[B[j].form] += 1
                    pleins = sum(1 for i, (j, k) in res.matches.items() if not ha[i] and not hb[j])
                    harf_partages = sum(1 for i, (j, k) in res.matches.items() if k == 0 and ha[i] and hb[j])
                    c["mots_communs_avant"] += len(res.matches)
                    c["mots_communs_apres"] += pleins + len(ca)
                    perd = harf_partages - len(ca)
                    if perd:
                        c["paires_qui_perdent"] += 1
                    if pleins == 0:
                        c["paires_sans_mot_plein_commun"] += 1
                        ex["sans_mot_plein"].append(_ex(x, ca, cb, ha, hb))
                    elif perd:
                        ex["perdent"].append(_ex(x, ca, cb, ha, hb))
                    if _tajri(x):
                        ex["tajri"].append(_ex(x, ca, cb, ha, hb))
    rnd = random.Random(GRAINE)
    tires = {k: (v[:N_EX] if k == "tajri" else rnd.sample(v, min(N_EX, len(v)))) for k, v in ex.items()}
    m = dict(c)
    m["laisses"] = laisses.most_common(40)
    return m, tires


def _tajri(x: dict) -> bool:
    return "تَجْرِى مِن تَحْتهَا" in x["texte_a"] and "تَجْرِى تَحْتهَا" in x["texte_b"] or \
        "تَجْرِى تَحْتهَا" in x["texte_a"] and "تَجْرِى مِن تَحْتهَا" in x["texte_b"]


def _ex(x: dict, ca: set, cb: set, ha: list[bool], hb: list[bool]) -> dict:
    return {"id": x["id"], "texte_a": x["texte_a"], "texte_b": x["texte_b"], "refs_a": x["refs_a"], "refs_b": x["refs_b"],
            "couleurs": x["couleurs"], "laisses_a": [i for i, h in enumerate(ha) if h and i not in ca],
            "laisses_b": [j for j, h in enumerate(hb) if h and j not in cb]}


def _html(mots: list[str], toks: list[str], laisses: list[int]) -> str:
    """Le texte en couleur (`couleurs.html`, mot par mot) ; les حروف laissés à la vue des حروف : barrés et gris."""
    out = []
    for i, (w, t) in enumerate(zip(mots, toks)):
        if i in laisses:
            out.append(f"<s style='opacity:.5'>{E(w)}</s>")
            continue
        h = CL.html([w], [t])[len("<span class='tx'>"):-len("</span>")]
        out.append(h.replace("data-i='0'", f"data-i='{i}'", 1))
    return "<span class='tx'>" + " ".join(out) + "</span>"


def _paire(e: dict) -> str:
    ca, cb = CL.lire(e["couleurs"])
    a, b = e["texte_a"].split(), e["texte_b"].split()
    return (f"<div class='pr'><div class='ar'>{_html(a, ca, e['laisses_a'])}</div>"
            f"<div class='ar'>{_html(b, cb, e['laisses_b'])}</div>"
            f"<div class='pm'>{E(e['refs_a'])} / {E(e['refs_b'])} · {E(e['id'])}</div></div>")


def page_essai(m: dict, ex: dict) -> str:
    s, v = m["souple"], m["aya"]

    def pc(a, b):
        return f"{100 * a / b:.1f} %" if b else "–"
    g1 = barres(["compté", "partagé sans ancre", "autre forme", "sans vis-à-vis"],
                [("segments souples", [s.get(k, 0) for k in SORTES], "var(--s1)"),
                 ("versets", [v.get(k, 0) for k in SORTES], "var(--grey)")],
                "Les حروف des paires (les deux textes), règle A")
    g2 = barres(["avant", "après (A)"], [("segments souples", [s["mots_communs_avant"], s["mots_communs_apres"]], "var(--s1)"),
                                          ("versets", [v["mots_communs_avant"], v["mots_communs_apres"]], "var(--grey)")],
                "Les mots alignés d'un texte à l'autre (côté A), avant et après la règle")
    t = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(s.get(k, 0))}</td><td class='n'>{pc(s.get(k, 0), s['harf'])}</td>"
                f"<td class='n'>{nb(v.get(k, 0))}</td><td class='n'>{pc(v.get(k, 0), v['harf'])}</td></tr>"
                for n, k in (("compté (ancré : identique ou même base)", SORTES[0]),
                             ("aligné identique, mais sans ancre", SORTES[1]),
                             ("aligné à un mot d'une autre forme", SORTES[2]),
                             ("sans vis-à-vis (en plus, ou remplacé)", SORTES[3])))
    las = " · ".join(f"<span class='ar-i'>{E(f)}</span> <span class='small'>{nb(n)}</span>" for f, n in s["laisses"][:30])

    def bloc(k):
        return "".join(_paire(e) for e in ex["souple"].get(k, [])) or "<p class='small'>Aucune.</p>"
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Essai M-104 : les حروف comptés seulement quand ils sont ancrés</h1>
<p>Votre proposition, mesurée sans rien changer. Un <b>حرف</b> : un mot sans racine et sans pronom collé, que l'annotation
range parmi les particules ; les pronoms, démonstratifs, relatifs, adverbes, et مَن، مَا… conditionnels ou interrogatifs sont
des أسماء (comme dans le الصرف) ; <span class='ar-i'>لَكُم</span>, <span class='ar-i'>بِه</span> aussi (votre choix). Un حرف
<b>compte</b> s'il se répète avec le mot : aligné tel quel, et relié dans les deux textes, du même côté, à un mot commun
qui n'est pas un حرف (identique ou de même base), directement ou par une chaîne de حروف communs. Les autres vont à la vue
des حروف, étudiée à part (votre discussion séparée).</p>

<h2>1. Les حروف des paires</h2>
<p>En segments : {nb(s['harf'])} حروف sur {nb(s['mots'])} mots des paires (les deux textes, {pc(s['harf'], s['mots'])}). En
versets : {nb(v['harf'])} sur {nb(v['mots'])}.</p>
<div class='wrap'><table><tr><th>le حرف</th><th class='n'>segments</th><th class='n'>part</th><th class='n'>versets</th>
<th class='n'>part</th></tr>{t}</table></div>
{g1}
<p>La règle B (la même racine ancre aussi) compterait {nb(s['comptes_B'])} حروف en segments au lieu de
{nb(s['comptes_A'])} ({nb(s['comptes_B'] - s['comptes_A'])} de plus) ; en versets {nb(v['comptes_B'])} au lieu de
{nb(v['comptes_A'])}.</p>

<h2>2. Ce que la règle change dans les paires</h2>
<p>En segments, {nb(s.get('paires_qui_perdent', 0))} paires sur {nb(s['paires'])} perdent au moins un حرف partagé
({pc(s.get('paires_qui_perdent', 0), s['paires'])}) ; {nb(s.get('paires_sans_mot_plein_commun', 0))} n'ont plus aucun mot commun hors des
حروف : leur place dans le matériau serait à revoir (la porte n'est pas refaite ici). En versets :
{nb(v.get('paires_qui_perdent', 0))} et {nb(v.get('paires_sans_mot_plein_commun', 0))}.</p>
{g2}
<p>Les حروف les plus souvent laissés à la vue des حروف (segments) : {las}.</p>

<h2>3. Exemples</h2>
<p>Le registre en couleur ; les حروف laissés à la vue des حروف sont <s>barrés</s>. Tirés au sort (graine {GRAINE}), en
segments.</p>
{CL.LEGENDE}
<h3>Votre cas : <span class='ar-i'>تَجْرِى مِن تَحْتهَا</span> / <span class='ar-i'>تَجْرِى تَحْتهَا</span></h3>
<p class='small'>Le مِن n'est que d'un côté : il ne se répète pas avec le mot ; il va à la vue des حروف (un حرف en plus).</p>
<div class='cote'>{bloc('tajri')}</div>
<h3>Des paires qui perdent un حرف partagé</h3>
<div class='cote'>{bloc('perdent')}</div>
<h3>Des paires qui n'ont plus de mot commun hors des حروف</h3>
<div class='cote'>{bloc('sans_mot_plein')}</div>
<p class='small'>Table : <code>tables/essai_m104.json</code>.</p>"""
    return page("Essai M-104 : les حروف ancrés", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    from .description import alignement
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    pos = dict(zip(units["ref"], units["ann_pos"]))
    coupe = CO.unites_coupees()
    m, ex = {}, {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        m[d], ex[d] = mesurer(d, r, pos, coupe, alignement(params))
        print(d, {k: v for k, v in m[d].items() if not isinstance(v, list)}, round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "essai_m104.json").write_text(json.dumps({"mesures": m, "exemples": ex}, ensure_ascii=False,
                                                                   indent=1), encoding="utf-8")
    (SORTIES / "essai_m104.html").write_text(page_essai(m, ex), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
