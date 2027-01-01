"""M-103 : la typologie des mots en trois niveaux (M-100, notions de M-102 : la صيغة est le mot écrit, la racine
l'ensemble de ses صيغ, la base (الجذع) une catégorie d'analyse ; les trois cases d'un mot : M-99).

1. Le mot seul : racine (à racine, nom propre, sans racine), schéma (M-99), répété tel quel dans son segment ou non.
2. Deux mots face à face (couples alignés de la description, alignement M-98 ; et « un mot pour un mot » du comparateur) :
   même صيغة ; sinon la case base (même base ; même base écrite autrement : l'alif du تنوين ; même verbe, autre personne (M-152) ; même racine, autre base ; autre racine ; à racine / sans racine ; deux sans
   racine), et les cases avant et après (même ; autre ; d'un seul côté ; rien), comparées par leurs lettres.
3. Un mot sans vis-à-vis : les relations de place de la typologie (M-58), reprises de sa table.

`python -m etude.typologie_mots` : `tables/typologie_mots_<d>.csv`, `tables/typologie_mots.json`, page
`typologie_mots.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import composition as CO
from . import couleurs as CL
from . import formes as FM
from . import pairs as P
from . import text as T
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 103
N_EX = 4
BASES = FM.NATURES_MOTS                      # M-105, M-152 : les mêmes sept relations que la typologie des paires
CASES = ("même", "autre", "d'un seul côté", "rien")
GROUPES_PLACE = ("ajout ou retrait", "remplacement de plusieurs mots", "déplacement")


def nature_mot(e: P.El) -> str:
    return "à racine" if e.root and e.kind == "root" else "nom propre" if e.kind == "name" else "sans racine"


def case(x: str, y: str) -> str:
    """Deux cases (avant, ou après), comparées par leurs lettres."""
    x, y = T.skeleton(x), T.skeleton(y)
    if not x and not y:
        return "rien"
    if x == y:
        return "même"
    return "d'un seul côté" if not x or not y else "autre"


def relation_base(a: P.El, b: P.El) -> str:
    if P.meme_base(a, b):
        return FM.NATURES_MOTS[0]
    if a.root and a.root == b.root:
        return FM.NATURES_MOTS[2] if FM.meme_verbe(a, b) else FM.NATURES_MOTS[3]
    ra, rb = a.kind == "root", b.kind == "root"
    return FM.NATURES_MOTS[4] if ra and rb else FM.NATURES_MOTS[5] if ra or rb else FM.NATURES_MOTS[6]


def nature_m58(A, B, o) -> str:
    """Les natures d'avant (M-58), pour les mettre en face des types : ce qu'elles cachaient."""
    if o.code == 1:
        return "même base : un pronom en plus" if A[o.a[0]].has_pron != B[o.b[0]].has_pron else "même base : une lettre en plus"
    return "même base : un autre pronom" if o.code == 2 else "même racine : une autre base"


def _cases(c: dict | None) -> tuple[str, str]:
    if c is None:
        return "", ""
    return "".join(c["avant"]), "".join(c["apres"]) + "".join(c["autre"])


def type_couple(a: P.El, b: P.El, ca: dict | None, cb: dict | None) -> dict:
    if a.form == b.form:
        return {"base": "même صيغة", "avant": "", "apres": ""}
    (av_a, ap_a), (av_b, ap_b) = _cases(ca), _cases(cb)
    rb = relation_base(a, b)
    if rb == FM.NATURES_MOTS[0] and ca and cb and T.skeleton(ca["base"]) != T.skeleton(cb["base"]) and not (P.fin(a) or P.fin(b)):
        rb = FM.NATURES_MOTS[1]     # l'alif du تنوين (عَذَاب / عَذَابا) ; ى écrit ي devant un pronom (فِى / فِيهَا)
    return {"base": rb, "avant": case(av_a, av_b), "apres": case(P.fin(a) + ap_a, P.fin(b) + ap_b)}     # M-148 : ون, ين, ان après la base


def couples(A, B, res: P.PairResult) -> list[tuple[int, int, int]]:
    """Les couples face à face : alignés (codes 0-3) et « un mot pour un mot » (code 4)."""
    out = [(i, j, c) for i, (j, c) in res.matches.items()]
    out += [(o.a[0], o.b[0], 4) for o in res.ops if o.kind == "O2" and o.code == 4]
    return sorted(out)


def mesurer(d: str, r, coupe: dict, alignement: str) -> tuple[dict, list[dict], dict]:
    csv.field_size_limit(10 ** 9)
    idx = {" ".join(t.forms): t for t in r.textes}
    c = collections.Counter()
    combi = collections.Counter()
    ancien = collections.Counter()
    ex = collections.defaultdict(list)
    rows, ecarts = [], []
    with open(SORTIES / "tables" / f"description_{d}.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
            res = P.compare(A, B, choix=alignement)
            for i, j, code in couples(A, B, res):
                a, b = A[i], B[j]
                t = type_couple(a, b, coupe.get(a.ref), coupe.get(b.ref))
                c["couples"] += 1
                c[t["base"]] += 1
                if t["base"] == "même صيغة":
                    continue
                k = (t["base"], t["avant"], t["apres"])
                combi[k] += 1
                if code in (1, 2, 3):
                    o = nature_m58(A, B, P.Op("O2", code, (i,), (j,), -1))
                    ancien[(o, k)] += 1
                if code in (1, 2) and not t["base"].startswith("même base"):
                    ecarts.append(f"{x['id']} {a.form} / {b.form} : code {code}, case base « {t['base']} »")
                if code == 4:
                    c["un_mot_pour_un_mot"] += 1
                rows.append({"id": x["id"], "i": i, "j": j, "sigha_a": a.form, "sigha_b": b.form, "ref_a": a.ref,
                             "ref_b": b.ref, "base": t["base"], "avant": t["avant"], "apres": t["apres"],
                             "racine_a": a.root or "", "racine_b": b.root or ""})
                ex[k].append({"id": x["id"], "a": a.form, "b": b.form, "texte_a": x["texte_a"], "texte_b": x["texte_b"],
                              "refs_a": x["refs_a"], "refs_b": x["refs_b"], "couleurs": x["couleurs"], "i": i, "j": j})
    rnd = random.Random(GRAINE)
    tires = {" | ".join(k): rnd.sample(v, min(N_EX, len(v))) for k, v in ex.items()}
    m = dict(c)
    m["types"] = [[*k, n] for k, n in combi.most_common()]
    m["ancien"] = [[o, *k, n] for (o, k), n in ancien.most_common()]
    m["ecarts"] = ecarts
    return m, rows, tires


def mot_seul(coupe: dict, units) -> dict:
    """Niveau 1 : chaque mot seul (Coran entier, sans la basmala écrite avant les sourates) ; répété dans son segment."""
    u = units[~units.basmala]
    nat = collections.Counter()
    sch_nat = collections.Counter()
    rep = collections.Counter()
    par_seg = collections.defaultdict(collections.Counter)
    for f, s in zip(u["form"], u["seg_souple"]):
        par_seg[s][f] += 1
    for r in u.itertuples(index=False):
        ra = r.root if isinstance(r.root, str) else None
        e = P.El(r.form, P.base_commune(r.form, r.base, ra), ra, r.kind, False, False)
        n = nature_mot(e)
        nat[n] += 1
        c = coupe.get(r.ref)
        if c is not None:
            sch_nat[(CO.schema(c), n)] += 1
        rep["répété dans son segment" if par_seg[r.seg_souple][r.form] > 1 else "une seule fois"] += 1
    return {"natures": nat.most_common(), "schemas": [[s, n, k] for (s, n), k in sch_nat.most_common()],
            "repetition": rep.most_common(), "mots": len(u)}


def lieux(d: str) -> dict:
    """Niveau 3 : les relations de place, reprises de la table de la typologie (paires qui ont chaque nature)."""
    csv.field_size_limit(10 ** 9)
    c = collections.Counter()
    groupes = dict(FM.GROUPES_NATURES)
    with open(SORTIES / "tables" / f"typologie_{d}.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            ns = {n.strip() for n in x["natures"].split("|") if n.strip()}
            for g in GROUPES_PLACE:
                for n in groupes[g]:
                    if n in ns:
                        c[n] += 1
    return {n: c[n] for g in GROUPES_PLACE for n in groupes[g]}


def _ex(e: dict) -> str:
    ca, cb = CL.lire(e["couleurs"])
    a, b = e["texte_a"].split(), e["texte_b"].split()
    ha = CL.html(a, ca).replace(f"data-i='{e['i']}'", f"data-i='{e['i']}' style='outline:2px solid #333;border-radius:3px'", 1)
    hb = CL.html(b, cb).replace(f"data-i='{e['j']}'", f"data-i='{e['j']}' style='outline:2px solid #333;border-radius:3px'", 1)
    return (f"<div class='pr'><div class='ar'>{ha}</div><div class='ar'>{hb}</div>"
            f"<div class='pm'>{E(e['refs_a'])} / {E(e['refs_b'])} · {E(e['id'])}</div></div>")


def page_typo(un: dict, m: dict, lx: dict, ex: dict) -> str:
    s, v = m["souple"], m["aya"]
    t1 = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(k)}</td><td class='n'>{100 * k / un['mots']:.1f} %</td></tr>"
                 for n, k in un["natures"])
    sch = collections.defaultdict(dict)
    for sc, n, k in un["schemas"]:
        sch[sc][n] = k
    ordre = sorted(sch, key=lambda x: -sum(sch[x].values()))
    t1b = "".join(f"<tr><td>{E(sc)}</td>" + "".join(f"<td class='n'>{nb(sch[sc].get(n, 0))}</td>"
                                                    for n in ("à racine", "nom propre", "sans racine")) + "</tr>" for sc in ordre)
    rep = dict(un["repetition"])
    courts = ["même base", "écrite autrement", "même verbe", "même racine", "deux à racine", "racine / sans", "deux sans racine"]
    g0 = barres(courts, [("segments souples", [s.get(k, 0) for k in BASES], "var(--s1)"),
                         ("versets", [v.get(k, 0) for k in BASES], "var(--grey)")],
                "Deux صيغ différentes face à face : la case base")
    # avant × après pour chaque relation de base (segments)
    grilles = []
    for bse in BASES:
        g = collections.Counter()
        for b_, av, ap, n in s["types"]:
            if b_ == bse:
                g[(av, ap)] += n
        tot = sum(g.values())
        if not tot:
            continue
        corps = "".join(f"<tr><th>avant : {E(av)}</th>" + "".join(
            f"<td class='n' style='background:rgba(46,111,176,{min(0.75, g[(av, ap)] / tot * 2):.2f})'>"
            f"{nb(g[(av, ap)]) if g[(av, ap)] else ''}</td>" for ap in CASES) + "</tr>" for av in CASES)
        grilles.append(f"<h3>{E(bse)} : {nb(tot)} couples</h3><div class='wrap'><table class='grille'><tr><th></th>"
                       + "".join(f"<th>après : {E(ap)}</th>" for ap in CASES) + f"</tr>{corps}</table></div>")
    types = "".join(f"<tr><td>{E(b_)}</td><td>{E(av)}</td><td>{E(ap)}</td><td class='n'>{nb(n)}</td></tr>"
                    for b_, av, ap, n in s["types"])
    anc = collections.defaultdict(collections.Counter)
    for o, b_, av, ap, n in s["ancien"]:
        anc[o][f"{b_} · avant {av} · après {ap}"] += n
    t_anc = "".join(f"<tr><td>{E(o)}</td><td class='small'>" + " ; ".join(f"{E(k)} <b>{nb(n)}</b>" for k, n in cs.most_common())
                    + "</td></tr>" for o, cs in anc.items())
    t3 = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(k)}</td></tr>" for n, k in lx["souple"].items())
    exs = "".join(f"<h3>{E(k.replace(' | ', ' · avant ', 1).replace(' | ', ' · après ', 1))}</h3>"
                  f"<div class='cote'>{''.join(_ex(e) for e in es)}</div>"
                  for k, es in sorted(ex["souple"].items(), key=lambda kv: -len(kv[1]))
                  if k.split(" | ")[0] in BASES)
    ec = ("<p>Contrôle : chaque couple a un type ; tout couple de même base selon le comparateur a la case base « même ». </p>"
          if not s["ecarts"] and not v["ecarts"] else
          f"<p>Contrôle : {nb(len(s['ecarts']) + len(v['ecarts']))} écart(s) : {E('; '.join((s['ecarts'] + v['ecarts'])[:20]))}</p>")
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}
table.grille td,table.grille th{{text-align:center}}</style>
<h1>La typologie des mots (M-103)</h1>
<p>Trois niveaux (M-100), avec vos notions (M-102) : la <b>صيغة</b> est le mot tel qu'il est écrit ; la <b>racine</b>,
l'ensemble de ses صيغ ; la <b>base (الجذع)</b>, une catégorie d'analyse : la صيغة sans ses lettres collées ni ses
pronoms. Chaque mot se lit en trois cases : avant, base, après (page « Composition des mots »).</p>

<h2>1. Le mot seul</h2>
<p>{nb(un['mots'])} mots (sans la basmala écrite avant les sourates). {nb(rep.get('répété dans son segment', 0))} reviennent
tels quels dans leur segment, {nb(rep.get('une seule fois', 0))} n'y sont qu'une fois.</p>
<div class='wrap'><table><tr><th>le mot</th><th class='n'>mots</th><th class='n'>part</th></tr>{t1}</table></div>
<div class='wrap'><table><tr><th>schéma</th><th class='n'>à racine</th><th class='n'>nom propre</th><th class='n'>sans racine</th></tr>{t1b}</table></div>

<h2>2. Deux mots face à face</h2>
<p>Chaque couple de mots alignés dans une paire de la description, et chaque mot remplacé par un mot dans un trou :
{nb(s['couples'])} couples en segments, {nb(v['couples'])} en versets. {nb(s.get('même صيغة', 0))} (segments) et
{nb(v.get('même صيغة', 0))} (versets) sont deux fois la même صيغة : rien de plus à dire ;
sinon, la base, puis ce qui est avant et après. Les cases sont comparées par leurs lettres. « Même base, écrite
autrement » : la base est la même, mais ses lettres changent, sans lettre collée ni pronom de plus : l'alif du تنوين
(<span class='ar-i'>عَذَاب / عَذَابا</span>), ou le ى écrit ي devant un pronom (<span class='ar-i'>فِى / فِيهَا</span>,
<span class='ar-i'>عَلَى / عَلَيكُم</span>). « Même verbe, autre personne » (M-152) : <span class='ar-i'>يَعْلَمُون / تَعْلَمُون</span>, le même verbe à
l'inaccompli, où seule change la lettre du début (<span class='ar-i'>ي، ت، ن، أ</span>).</p>
{g0}
<h3>Avant et après, pour chaque relation de base (segments)</h3>
{''.join(grilles)}
<details><summary>Tous les types rencontrés ({len(s['types'])}), segments</summary>
<div class='wrap'><table><tr><th>base</th><th>avant</th><th>après</th><th class='n'>couples</th></tr>{types}</table></div></details>
<h3>Ce que cachaient les natures d'avant (M-58)</h3>
<p>Pour les couples de même base ou de même racine, la nature d'avant et les types qu'elle regroupe (segments) :</p>
<div class='wrap'><table><tr><th>nature d'avant</th><th>types (M-103)</th></tr>{t_anc}</table></div>
{ec}

<h2>3. Un mot sans vis-à-vis</h2>
<p>Ce sont des relations de place, pas de mots : elles restent celles de la typologie (M-58). Paires de segments qui en ont
au moins une :</p>
<div class='wrap'><table><tr><th>relation de place</th><th class='n'>paires</th></tr>{t3}</table></div>

<h2>4. Exemples</h2>
<p>Tirés au sort (graine {GRAINE}), segments ; le couple est encadré.</p>
{CL.LEGENDE}
{exs}
<p class='small'>Tables : <code>tables/typologie_mots_souple.csv</code>, <code>tables/typologie_mots_aya.csv</code>,
<code>tables/typologie_mots.json</code>.</p>"""
    return page("Typologie des mots (M-103)", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    from .description import alignement
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    coupe = CO.unites_coupees()
    un = mot_seul(coupe, units)
    m, ex, lx = {}, {}, {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        m[d], rows, ex[d] = mesurer(d, r, coupe, alignement(params))
        lx[d] = lieux(d)
        with open(SORTIES / "tables" / f"typologie_mots_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(d, {k: v for k, v in m[d].items() if not isinstance(v, list)}, len(m[d]["ecarts"]), round(time.time() - t0),
              flush=True)
    (SORTIES / "tables" / "typologie_mots.json").write_text(
        json.dumps({"mot_seul": un, "face_a_face": m, "lieux": lx}, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "typologie_mots.html").write_text(page_typo(un, m, lx, ex), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
