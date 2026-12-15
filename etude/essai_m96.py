"""Essai M-96 (mesure ; la règle « voisins » est appliquée par défaut, votre avis attendu) : base et racine dans les
couleurs ; l'ordre inverse, règles côte à côte.

Lu sur les tables de la description (`tables/description_<d>.csv`, écrites avec la règle `voisins`) et sur les mots du
recensement (base, racine). Pour chaque paire :
- (a) la règle de M-95 : deux mots seuls partagés, chacun à une place unique, en ordre inverse où qu'ils soient ;
- (b) le protocole de M-95 : tout couple aligné qui en croise un autre ;
- (c) un fait du texte : la plus longue suite commune de mots identiques, dans l'ordre, est plus courte que le nombre de
  mots identiques partagés (quel que soit le choix des places) ;
- (d) toutes les inversions d'« unités » (une suite, un mot seul, un couple de même base ou racine) qui valent pour
  toutes leurs places possibles ;
- (f) la règle proposée, « deux voisins qui échangent leur place » (`couleurs.echanges`), celle de la description.

`python -m etude.essai_m96` : `tables/essai_m96.json` et la page `essai_m96.html`."""

from __future__ import annotations

import bisect
import collections
import csv
import json
import random
import sys
import time

from . import couleurs as CL
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 96
N_EX = 6
CATEGORIES = {   # règle (f) : ce que sont les deux voisins
    "f_deux_mots": "deux mots seuls",
    "f_mot_suite": "un mot et une suite",
    "f_deux_suites": "deux suites",
    "f_base_racine": "avec un couple de même base ou de même racine",
}


def lcs(a: list[str], b: list[str]) -> int:
    """Longueur de la plus longue suite commune (plus longue suite croissante des places de B)."""
    pos = collections.defaultdict(list)
    for j, w in enumerate(b):
        pos[w].append(j)
    queues: list[int] = []
    for w in a:
        for j in reversed(pos.get(w, ())):
            k = bisect.bisect_left(queues, j)
            if k == len(queues):
                queues.append(j)
            else:
                queues[k] = j
    return len(queues)


def commun(a: list[str], b: list[str]) -> int:
    ca, cb = collections.Counter(a), collections.Counter(b)
    return sum(min(n, cb[w]) for w, n in ca.items() if w in cb)


def _places(seq: list, sous: list) -> list[tuple[int, int]]:
    n = len(sous)
    return [(k, k + n - 1) for k in range(len(seq) - n + 1) if seq[k:k + n] == sous]


def unites(ca: list[str], fa: list[str], fb: list[str], ea=None, eb=None) -> list[dict]:
    """Les unités d'une paire lues sur les jetons (suites `b`, mots seuls `s` et `w`, couples `r`), avec les bornes de
    toutes leurs places possibles dans A et B (`amin`, `amax`, `bmin`, `bmax`)."""
    couples = []
    for i, t in enumerate(ca):
        k, j, c, _, _ = CL.analyser(t)
        if k != ".":
            couples.append((i, j, k, c))
    out, k = [], 0
    while k < len(couples):
        i, j, s, c = couples[k]
        if s == "b":
            n = 1
            while (k + n < len(couples) and couples[k + n][2] == "b" and couples[k + n][0] == i + n
                   and couples[k + n][1] == j + n):
                n += 1
            sous = fa[i:i + n]
            oa, ob = _places(fa, sous) or [(i, i + n - 1)], _places(fb, sous) or [(j, j + n - 1)]
            k += n
            u = {"sorte": "b", "a": list(range(i, i + n)), "b": list(range(j, j + n)), "taille": n}
        else:
            if s in "sw":
                oa = [(p, p) for p, w in enumerate(fa) if w == fa[i]]
                ob = [(p, p) for p, w in enumerate(fb) if w == fb[j]]
            elif ea is None:
                oa, ob = [(i, i)], [(j, j)]
            elif c in (1, 2):
                oa = [(p, p) for p, e in enumerate(ea) if e.base == ea[i].base]
                ob = [(p, p) for p, e in enumerate(eb) if e.base == eb[j].base]
            else:
                rac = ea[i].root or eb[j].root
                oa = [(p, p) for p, e in enumerate(ea) if e.root == rac] or [(i, i)]
                ob = [(p, p) for p, e in enumerate(eb) if e.root == rac] or [(j, j)]
            k += 1
            u = {"sorte": s, "a": [i], "b": [j], "taille": 1}
        u.update(amin=min(d for d, _ in oa), amax=max(f for _, f in oa), bmin=min(d for d, _ in ob),
                 bmax=max(f for _, f in ob))
        out.append(u)
    return out


def inversions(us: list[dict]) -> list[tuple[int, int]]:
    """(d) : les couples d'unités dont l'ordre s'inverse pour toutes leurs places possibles."""
    out = []
    for p in range(len(us)):
        u = us[p]
        for q in range(p + 1, len(us)):
            v = us[q]
            if (u["amax"] < v["amin"] and v["bmax"] < u["bmin"]) or (v["amax"] < u["amin"] and u["bmax"] < v["bmin"]):
                out.append((p, q))
    return out


def regle_a(ca: list[str], fa: list[str], fb: list[str]) -> tuple[set[int], set[int]]:
    """(a) : la règle de M-95, refaite sur les jetons (deux mots seuls à place unique qui se croisent)."""
    uniques = []
    for i, t in enumerate(ca):
        k, j, _, _, _ = CL.analyser(t)
        if k in "sw" and fa.count(fa[i]) == 1 and fb.count(fb[j]) == 1:
            uniques.append((i, j))
    cr = CL.croisements(sorted(uniques))
    return {i for i, _ in cr}, {j for _, j in cr}


def croise(ca: list[str]) -> bool:
    """(b) : un couple aligné en croise un autre."""
    cs = sorted((i, CL.analyser(t)[1]) for i, t in enumerate(ca) if CL.analyser(t)[0] != ".")
    return bool(CL.croisements(cs))


def avec_marques(ca: list[str], cb: list[str], ma: set[int], mb: set[int]) -> str:
    """Les jetons de la paire, la marque `+x` mise aux places données (et seulement là)."""
    na = [t.replace("+x", "") + ("+x" if i in ma and t != "." else "") for i, t in enumerate(ca)]
    nb_ = [t.replace("+x", "") + ("+x" if j in mb and t != "." else "") for j, t in enumerate(cb)]
    return CL.ecrire(na, nb_)


def categorie(ca: list[str]) -> str:
    """Ce que sont les voisins marqués par (f), lu sur les jetons marqués de A : un couple de même base ou racine ; une
    suite marquée (deux suites échangées) ; deux mots seuls marqués côte à côte (rien entre eux, ou une واو) ; sinon un
    mot seul marqué, dont le voisin, plus long, est une suite (un mot et une suite)."""
    marques = [(i, CL.analyser(t)[0]) for i, t in enumerate(ca) if "+x" in t]
    sortes = {k for _, k in marques}
    if "r" in sortes:
        return "f_base_racine"
    if "b" in sortes:
        return "f_deux_suites"
    mots = sorted(i for i, k in marques if k in "sw")
    if any(0 < j - i <= 2 for i, j in zip(mots, mots[1:])):
        return "f_deux_mots"
    return "f_mot_suite"


def mesurer(d: str, r=None) -> tuple[dict, dict]:
    """Les comptes d'un découpage, et des exemples tirés au sort (graine 96)."""
    csv.field_size_limit(10 ** 9)
    idx = {" ".join(t.forms): t for t in r.textes} if r else {}
    c = collections.Counter()
    codes_r = collections.Counter()
    couples_r = {k: collections.Counter() for k in (1, 2, 3)}
    exemples = collections.defaultdict(list)
    with open(SORTIES / "tables" / f"description_{d}.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            ca, cb = CL.lire(x["couleurs"])
            fa, fb = x["texte_a"].split(), x["texte_b"].split()
            c["paires"] += 1
            vus = set()
            for i, t in enumerate(ca):
                k, j, code, rac, _ = CL.analyser(t)
                if k == "r":
                    codes_r[code] += 1
                    couples_r[code][(fa[i], fb[j], rac or "")] += 1
                    vus.add("base" if code in (1, 2) else "racine")
            for v in vus:
                c[f"paires_{v}"] += 1
            c["paires_base_et_racine"] += vus == {"base", "racine"}
            aa, ab = regle_a(ca, fa, fb)
            fa_m = {i for i, t in enumerate(ca) if "+x" in t}
            a, f_ = bool(aa), bool(fa_m)
            b = croise(ca)
            dep = commun(fa, fb) - lcs(fa, fb)
            ta, tb = idx.get(x["texte_a"]), idx.get(x["texte_b"])
            inv = inversions(unites(ca, fa, fb, ta.seg.els if ta else None, tb.seg.els if tb else None))
            c["a"] += a
            c["b"] += b
            c["c"] += dep > 0
            c["d"] += bool(inv)
            c["f"] += f_
            c["a_et_f"] += a and f_
            c["mots_a"] += len(aa)
            c["mots_f"] += len(fa_m)
            ex = {"id": x["id"], "texte_a": x["texte_a"], "refs_a": x["refs_a"], "texte_b": x["texte_b"],
                  "refs_b": x["refs_b"], "f": x["couleurs"], "a": avec_marques(ca, cb, aa, ab)}
            if f_:
                cat = categorie(ca)
                c[cat] += 1
                exemples[cat].append(ex)
                if not a:
                    exemples["f_nouveau"].append(ex)
            elif a:
                exemples["a_perdu"].append(ex)
            if inv and not f_ and not a:
                exemples["d_seulement"].append(ex)
    rnd = random.Random(GRAINE)
    tires = {k: rnd.sample(v, min(N_EX, len(v))) for k, v in sorted(exemples.items())}
    res = dict(c)
    res["couples_r"] = {str(k): v for k, v in sorted(codes_r.items())}
    res["exemples_r"] = {str(k): [[a, b, r, n] for (a, b, r), n in v.most_common(8)] for k, v in couples_r.items()}
    res["nombres_exemples"] = {k: len(v) for k, v in exemples.items()}
    return res, tires


def _paire(ex: dict, cle: str) -> str:
    ca, cb = CL.lire(ex[cle])
    a, b = ex["texte_a"].split(), ex["texte_b"].split()
    return (f"<div class='pr'><div class='ar'>{CL.html(a, ca)}</div><div class='ar'>{CL.html(b, cb)}</div>"
            f"<div class='pm'>{E(ex['refs_a'])} / {E(ex['refs_b'])} · <span class='pid'>{E(ex['id'])}</span></div></div>")


def page_essai(m: dict, ex: dict) -> str:
    s, v = m["souple"], m["aya"]
    cr_s, cr_v = s["couples_r"], v["couples_r"]
    base_s, rac_s = cr_s.get("1", 0) + cr_s.get("2", 0), cr_s.get("3", 0)
    base_v, rac_v = cr_v.get("1", 0) + cr_v.get("2", 0), cr_v.get("3", 0)
    g1 = barres(["segments souples", "versets"],
                [("même base (orange)", [base_s, base_v], "var(--s2)"), ("même racine (violet)", [rac_s, rac_v], "var(--s4)")],
                "Les couples alignés de même base et de même racine")
    noms_code = {"1": "même base : une lettre ou un pronom en plus ou en moins",
                 "2": "même base : le pronom change", "3": "même racine : une autre صيغة"}
    exr = "".join(f"<tr><td class='small'>{E(noms_code[k])}</td><td class='n'>{nb(cr_s.get(k, 0))}</td><td>"
                  + " · ".join(f"<span class='ar-i'>{E(a)} / {E(b)}</span> <span class='small'>{n}</span>"
                               for a, b, _, n in s["exemples_r"][k][:5]) + "</td></tr>" for k in ("1", "2", "3"))
    regles = [("(a) M-95 : deux mots seuls à place unique, où qu'ils soient", "a"),
              ("(b) tout couple qui en croise un autre", "b"),
              ("(c) le texte ne peut pas garder ses mots identiques dans l'ordre", "c"),
              ("(d) toutes les inversions, pour toutes les places", "d"),
              ("(f) deux voisins qui échangent leur place (proposée)", "f")]
    g2 = barres(["a", "b", "c", "d", "f"], [("segments souples", [s[k] for _, k in regles], "var(--s1)"),
                                             ("versets", [v[k] for _, k in regles], "var(--grey)")],
                "Paires marquées « ordre inverse », selon la règle")
    t2 = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(s[k])}</td><td class='n'>{nb(v[k])}</td></tr>" for n, k in regles)
    cats = list(CATEGORIES)
    g3 = barres(["deux mots", "mot et suite", "deux suites", "base ou racine"],
                [("segments souples", [s.get(k, 0) for k in cats], "var(--s1)"),
                 ("versets", [v.get(k, 0) for k in cats], "var(--grey)")],
                "Règle (f) : ce que sont les deux voisins (paires)")
    es = ex["souple"]

    def bloc(cle: str, regle: str) -> str:
        return "".join(_paire(x, regle) for x in es.get(cle, [])) or "<p class='small'>Aucune.</p>"
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:22px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}.pid{{color:var(--grey)}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Essai M-96 : la base et la racine ; l'ordre inverse</h1>
<p>Vos deux questions sur la description, mesurées sur toutes les paires. Ce qui est montré ici est déjà appliqué au
registre, par défaut ; votre avis décide (A_TRANCHER, M-96 (1) et (2)).</p>
{CL.LEGENDE}

<h2>1. Distinguer la même base et la même racine</h2>
<p>Le comparateur les sépare déjà : <b>même base</b>, le même mot dont seule une lettre collée ou un pronom change
(<span class='ar-i'>رَبّكَ / رَبّكُم</span>) ; <b>même racine</b>, un autre mot de la même racine, une autre صيغة
(<span class='ar-i'>ٱلسَّمَاء / ٱلسَّمَٰوَٰت</span>). Les deux pèsent autant : en segments, {nb(base_s)} couples de
même base et {nb(rac_s)} de même racine ; {nb(s.get('paires_base', 0))} paires ont au moins un couple de même base,
{nb(s.get('paires_racine', 0))} au moins un de même racine. Dans le registre : <span class='cr'>orange</span> pour la même
base, <span class='cq'>violet</span> pour la même racine.</p>
{g1}
<div class='wrap'><table><tr><th>ce que dit le comparateur</th><th class='n'>couples (segments)</th><th>les plus fréquents</th></tr>{exr}</table></div>
<p class='small'>À noter : <span class='ar-i'>لِلَّه / ٱللَّه</span> est « même racine » et non « même base », parce que la
lettre ل et l'article se fondent dans l'écriture (votre règle de M-52 : une صيغة écrite autrement est une autre صيغة) ;
et <span class='ar-i'>ٱلسَّمَاء / ٱلسَّمَٰوَٰت</span>, <span class='ar-i'>قُل / قَال</span>, <span class='ar-i'>يَشَاء / شَىْء</span> sont ensemble en violet : même racine, une autre صيغة (M-96, votre remarque). La couleur ne dit pas laquelle ; l'écart d'une صيغة à l'autre est lu dans le volet des صيغ (M-86, analyse).</p>

<h2>2. L'ordre inverse : ne pas perdre de vraies متشابهات</h2>
<p>Rien ne se perd dans le registre : toutes les paires y sont, en couleur, et le vis-à-vis de chaque mot s'éclaire au
survol. La question porte sur le signe ⇄. Cinq règles, sur les mêmes paires :</p>
<div class='wrap'><table><tr><th>règle</th><th class='n'>segments souples</th><th class='n'>versets</th></tr>{t2}</table></div>
{g2}
<p>La règle de M-95 (a) marque surtout des mots seuls <b>éloignés</b>, pris dans deux propositions différentes, et elle
oublie des inversions célèbres dès qu'elles touchent une suite ou un couple de même racine. Les règles larges (b, c, d)
marquent de 22 % à 30 % des paires de segments, surtout pour des petits mots qui reviennent (و، مَا، مِن، فِى، لَا) à des
places sans lien. La règle (f) ne marque que <b>deux voisins qui échangent leur place</b> (rien entre eux, ou une seule
و), et jamais quand l'ordre de l'un se lit aussi dans l'autre : c'est la permutation que l'on retient en récitant
(<span class='ar-i'>ٱلْغَفُور ٱلرَّحِيم / ٱلرَّحِيم ٱلْغَفُور</span>). Elle compte les suites et les couples de même base ou de
même racine ; la واو seule n'y est qu'un lien.</p>
{g3}
<h3>Gagnées : marquées par (f), pas par l'ancienne règle</h3>
<div class='cote'>{bloc('f_nouveau', 'f')}</div>
<h3>Perdues : marquées par l'ancienne règle, pas par (f)</h3>
<p class='small'>Le signe ⇄ est ici celui de l'ancienne règle.</p>
<div class='cote'>{bloc('a_perdu', 'a')}</div>
<h3>Par sorte de voisins (règle f)</h3>
{''.join(f"<h4>{E(CATEGORIES[k])}</h4><div class='cote'>{bloc(k, 'f')}</div>" for k in cats)}
<h3>Ce que (f) laisse à l'analyse</h3>
<p>Un mot qui passe de l'autre côté d'une suite <b>à distance</b> (d'autres mots entre eux) n'est pas marqué ; par exemple
<span class='ar-i'>عَذَابا أَلِيما فِى ٱلدُّنْيَا و ٱلْـَٔاخِرَة</span> / <span class='ar-i'>فِى ٱلدُّنْيَا و ٱلْـَٔاخِرَة و لَهم
عَذَاب عَظِيم</span> (9:74 / 24:23). Il se voit au vis-à-vis, et il rejoint dans l'analyse le mot décalé de M-94 (2).
Exemples d'inversions de la règle (d) que (f) ne marque pas :</p>
<div class='cote'>{bloc('d_seulement', 'f')}</div>
<p class='small'>Exemples tirés au sort (graine {GRAINE}), en segments souples. Table : <code>tables/essai_m96.json</code>.</p>"""
    return page("Essai M-96 : base et racine ; ordre inverse", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    tout, ex = {}, {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        tout[d], ex[d] = mesurer(d, r)
        print(d, json.dumps({k: v for k, v in tout[d].items() if not isinstance(v, dict)}, ensure_ascii=False),
              round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "essai_m96.json").write_text(json.dumps({"mesures": tout, "exemples": ex}, ensure_ascii=False,
                                                                  indent=1), encoding="utf-8")
    (SORTIES / "essai_m96.html").write_text(page_essai(tout, ex), encoding="utf-8")
    print("durée", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
