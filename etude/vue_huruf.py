"""M-108 (6) : la vue des حروف, matériau de l'étude séparée des حروف (décision de l'auteur, M-104, M-107).

Pour chaque paire du matériau, chaque حرف de chaque texte reçoit :
- sa **sorte** : commun (ancré, règle B) ; partagé sans ancre ; aligné à un mot d'une autre forme ; remplacé ; en plus ;
- son **pont** vers la vue des mots : le mot plein qu'il touche (le suivant dans son texte, sinon le précédent), et ce
  que ce mot est dans la vue des mots (commun, ou une différence).
Les lettres collées devant la base (case « avant » de M-99) sont relevées à part : couples alignés de même base dont seule
la case avant change.
Catalogue : les remplacements, les ajouts, les lettres collées qui changent, par fréquence, avec exemples.

`python -m etude.vue_huruf` : `tables/vue_huruf_<d>.csv` (un حرف par ligne, avec son pont), `tables/vue_huruf.json`,
page `vue_huruf.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import huruf as HU
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

SORTES = ("commun (ancré)", "partagé sans ancre", "aligné, autre forme", "remplacé", "en plus")
PONTS = ("touche un mot commun", "touche un mot qui diffère", "sans mot plein")
N_EX = 3


def pont(els, h: list[bool], i: int, commun: set[int]) -> tuple[int | None, str]:
    """Le mot plein que touche le حرف i : le suivant dans son texte, sinon le précédent ; et sa place dans la vue des mots."""
    for rng in (range(i + 1, len(els)), range(i - 1, -1, -1)):
        for k in rng:
            if not h[k]:
                return k, PONTS[0] if k in commun else PONTS[1]
    return None, PONTS[2]


def lire_paire(A, B, res: P.PairResult, ha, hb, coupe: dict):
    """(sorte de chaque حرف de A et de B, opérations du catalogue)."""
    m = res.matches
    inv = {j: (i, c) for i, (j, c) in m.items()}
    ca, cb = HU.ancres(A, B, res, ha, hb)
    rempl_a = {o.a[0]: o.b[0] for o in res.ops if o.kind == "O2" and o.code == 4}
    rempl_b = {v: k for k, v in rempl_a.items()}
    commun_a = {i for i, (j, _) in m.items() if not ha[i] and not hb[j]}
    commun_b = {j for i, (j, _) in m.items() if not ha[i] and not hb[j]}

    def sorte(k, h_moi, h_lui, anc, al, rempl):
        if k in anc:
            return SORTES[0]
        if k in al:
            l, c = al[k][0], al[k][1]
            return SORTES[1] if c == 0 and h_lui[l] else SORTES[2]
        return SORTES[3] if k in rempl else SORTES[4]
    sa = {i: sorte(i, ha, hb, ca, m, rempl_a) for i in range(len(A)) if ha[i]}
    sb = {j: sorte(j, hb, ha, cb, inv, rempl_b) for j in range(len(B)) if hb[j]}
    cat = []
    for i, j in rempl_a.items():
        if ha[i] or hb[j]:
            cat.append(("remplacement", f"{A[i].form} / {B[j].form}", (i,), (j,)))
    for i, (j, c) in m.items():
        if c != 0 and ha[i] and hb[j]:
            cat.append(("remplacement", f"{A[i].form} / {B[j].form}", (i,), (j,)))
        if c in (1, 2) and not ha[i] and not hb[j]:
            x, y = coupe.get(A[i].ref), coupe.get(B[j].ref)
            if x and y and x["base"] == y["base"] and x["avant"] != y["avant"] and x["apres"] == y["apres"]:
                cat.append(("collé", f"{x['avant'] or '∅'} / {y['avant'] or '∅'}", (i,), (j,)))
    for o in res.ops:
        if o.kind == "O1":
            h, els = (ha, A) if o.a else (hb, B)
            pos = o.a or o.b
            if all(h[k] for k in pos):
                cat.append(("ajout", " ".join(els[k].form for k in pos), o.a, o.b))
    return sa, sb, commun_a, commun_b, cat


def mesurer(d: str, r, alignement: str) -> dict:
    csv.field_size_limit(10 ** 9)
    pos_, coupe = HU.contexte()
    idx = {" ".join(t.forms): t for t in r.textes}
    c_sorte = collections.Counter()
    c_pont = collections.Counter()
    c_sorte_pont = collections.Counter()
    cat = {k: collections.Counter() for k in ("remplacement", "ajout", "collé")}
    ex = {k: collections.defaultdict(list) for k in cat}
    n_paires = 0
    with open(SORTIES / "tables" / f"description_{d}.csv", encoding="utf-8-sig", newline="") as f, \
            open(SORTIES / "tables" / f"vue_huruf_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["paire", "cote", "ref", "forme", "sorte", "pont_ref", "pont_forme", "pont"])
        for x in csv.DictReader(f):
            n_paires += 1
            A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
            res = P.compare(A, B, choix=alignement)
            ha, hb = HU.drapeaux(A), HU.drapeaux(B)
            sa, sb, coa, cob, ops = lire_paire(A, B, res, ha, hb, coupe)
            for cote, els, h, s, co in (("a", A, ha, sa, coa), ("b", B, hb, sb, cob)):
                for k, so in sorted(s.items()):
                    p, pn = pont(els, h, k, co)
                    c_sorte[so] += 1
                    c_pont[pn] += 1
                    c_sorte_pont[(so, pn)] += 1
                    w.writerow([x["id"], cote, els[k].ref, els[k].form, so, els[p].ref if p is not None else "",
                                els[p].form if p is not None else "", pn])
            for kind, cle, pa, pb in ops:
                cat[kind][cle] += 1
                if len(ex[kind][cle]) < N_EX:
                    ex[kind][cle].append({"id": x["id"], "texte_a": x["texte_a"], "texte_b": x["texte_b"],
                                          "refs_a": x["refs_a"], "refs_b": x["refs_b"], "a": list(pa), "b": list(pb)})
    top = {k: v.most_common(40) for k, v in cat.items()}
    return {"paires": n_paires, "sortes": dict(c_sorte), "ponts": dict(c_pont),
            "sorte_pont": [[s, p, n] for (s, p), n in c_sorte_pont.items()], "catalogue": top,
            "exemples": {k: {cle: ex[k][cle] for cle, _ in top[k][:15]} for k in top}}


def _texte(t: str, places: list[int]) -> str:
    return " ".join(f"<b class='hr'>{E(w)}</b>" if i in places else E(w) for i, w in enumerate(t.split()))


def _ex(e: dict) -> str:
    return (f"<div class='pr'><div class='ar'>{_texte(e['texte_a'], e['a'])}</div><div class='ar'>{_texte(e['texte_b'], e['b'])}</div>"
            f"<div class='pm'>{E(e['refs_a'])} / {E(e['refs_b'])} · {E(e['id'])}</div></div>")


def page_vue(m: dict) -> str:
    s, v = m["souple"], m["aya"]
    tot = sum(s["sortes"].values())
    g1 = barres(list(SORTES), [("segments souples", [s["sortes"].get(k, 0) for k in SORTES], "var(--s1)"),
                               ("versets", [v["sortes"].get(k, 0) for k in SORTES], "var(--grey)")],
                "Les حروف des paires, par sorte (règle B)")
    sp = {(a, b): n for a, b, n in s["sorte_pont"]}
    g2 = barres(list(SORTES), [(p, [sp.get((so, p), 0) for so in SORTES], col)
                               for p, col in zip(PONTS, ("var(--s1)", "var(--s2)", "var(--grey)"))],
                "Segments : le pont de chaque حرف (le mot plein qu'il touche est commun ou diffère)")

    def bloc(kind, titre, note):
        lignes = s["catalogue"][kind]
        g = barres([k for k, _ in lignes[:12]], [("segments souples", [n for _, n in lignes[:12]], "var(--s2)")], titre)
        det = "".join(f"<details class='fiche'><summary><span class='ar-i'>{E(k)}</span> <span class='small'>— {nb(n)}</span>"
                      f"</summary><div class='cote'>{''.join(_ex(e) for e in s['exemples'][kind].get(k, []))}</div></details>"
                      for k, n in lignes[:15])
        reste = " · ".join(f"<span class='ar-i'>{E(k)}</span> <span class='small'>{nb(n)}</span>" for k, n in lignes[15:40])
        return f"<p>{note}</p>{g}{det}<p class='small'>Puis : {reste}</p>"
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}.fiche{{margin:6px 0}}
.hr{{background:var(--s2);color:#fff;border-radius:4px;padding:0 3px}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>La vue des حروف</h1>
<p>Le matériau de votre étude séparée des حروف (M-104, M-107, M-108). Les paires sont celles du matériau ; chaque حرف de
chaque texte a sa sorte et son <b>pont</b> vers la vue des mots : le mot plein qu'il touche (le suivant, sinon le
précédent) et ce que ce mot y est. Rien n'est interprété : on relève et on compte.</p>
<h2>1. Les حروف des paires</h2>
<p>Segments : {nb(tot)} حروف dans {nb(s['paires'])} paires (les deux textes).</p>
{g1}
<h2>2. Les ponts</h2>
<p>Un حرف qui diffère et touche un mot commun est une différence de حرف dans un cadre de mots communs (comme
<span class='ar-i'>تَجْرِى مِن تَحْتهَا / تَجْرِى تَحْتهَا</span>) : c'est là que la vue des mots garde un repère.</p>
{g2}
<h2>3. Les remplacements</h2>
{bloc('remplacement', 'Segments : un حرف en face d’un autre mot, à la même place', 'Un حرف en face d’un autre حرف, ou d’un mot plein, à la même place (A / B).')}
<h2>4. Les ajouts</h2>
{bloc('ajout', 'Segments : des حروف présents d’un seul côté', 'Une suite de حروف présente d’un seul côté.')}
<h2>5. Les lettres collées devant la base</h2>
{bloc('collé', 'Segments : la case avant qui change (même base)', 'Deux mots de même base, alignés, dont seules les lettres collées avant changent (case avant de M-99 ; ∅ : aucune).')}
<p class='small'>Tables : <code>tables/vue_huruf_souple.csv</code> et <code>vue_huruf_aya.csv</code> (un حرف par ligne,
avec son pont), <code>tables/vue_huruf.json</code>.</p>"""
    return page("La vue des حروف", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    from .description import alignement
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    m = {}
    for d in params["decoupages"]:
        m[d] = mesurer(d, R.recenser(units, d, params), alignement(params))
        print(d, m[d]["sortes"], m[d]["ponts"], m[d]["catalogue"]["remplacement"][:5], round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "vue_huruf.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "vue_huruf.html").write_text(page_vue(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
