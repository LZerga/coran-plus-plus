"""M-99 : la composition des mots, un mot à la fois, puis un segment à la fois ; aucune comparaison.

Un mot (une case : la واو de conjonction est un mot à part, D-02) se lit en trois cases, d'après le découpage de
l'annotation (celui qui donne déjà la base) :
- **avant** : les lettres collées devant la base (ف، ب، ل، ك، س، أ، l'article ٱل…), dans l'ordre ;
- **base** ;
- **après** : les pronoms collés (les terminaisons du verbe que l'annotation marque comme pronoms en sont : M-99,
  décision de l'auteur), et toute autre lettre collée après la base que l'annotation sépare (notée à part).

Le schéma d'un mot : le nombre de lettres collées avant (en pièces de l'annotation), la base, le nombre de pronoms
après, et « autre après » s'il y en a. Contrôle : les lettres des trois cases redonnent celles de la forme.

`python -m etude.composition` : `tables/composition_mots.csv`, `tables/composition.json`, page `composition.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import corpus as C
from . import text as T
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 99
N_SEG = 12


def _parts(pieces) -> list[tuple[str, str]]:
    """(rôle, lettres écrites) de chaque pièce, comme `corpus._form_of` les écrit : `avant`, `base`, `pronom`, `autre`."""
    out = []
    last, k = len(pieces) - 1, C.particule(pieces)
    for i, (raw, seg) in enumerate(pieces):
        t = T.level1(raw)
        pron = seg.pos == "PRON" and (seg.is_suffix or (i > 0 and pieces[i - 1][1].pos == "P"))
        stem = not seg.is_prefix and not seg.is_suffix and not pron
        nxt = pieces[i + 1][1] if i < last else None
        if stem and nxt is not None and nxt.pos == "PRON":
            if seg.tag in ("N", "P"):
                t, _ = T.strip_final(t)
            elif "IMPF" in seg.feats and T.skeleton(pieces[i + 1][0]) not in C.SUBJ_IMPF:
                t, _ = T.strip_final(t)
        if pron:
            t = T.harmonic_he(t)
        if i == last and not (pron and T.skeleton(t) in C.KEEP_VOWEL_PRON):
            t, _ = T.strip_final(t)
        role = "base" if i == k else "avant" if seg.is_prefix else "pronom" if pron else "autre" if seg.is_suffix else "base"
        out.append((role, t))
    return out


def unites_coupees() -> dict[str, dict]:
    """Chaque case du texte (sa référence, comme dans `corpus`) : ses trois cases et son schéma."""
    words = C.read_tanzil()
    C.attach_morph(words, C.read_morph())
    out = {}
    for w in words:
        if not w.segs:
            continue
        ref = f"{w.sura}:{w.aya}:{w.pos}"
        sizes = [C._letters(g.text.replace(" ", "")) for g in w.segs]
        if sum(sizes) != C._letters(w.raw):
            sizes = C._fit_sizes(sizes, C._letters(w.raw), w.segs)
        pieces = list(zip(C._cut(w.raw, sizes), w.segs))
        first = w.segs[0]
        lem = next((f[4:] for f in first.feats if f.startswith("LEM:")), "")
        if len(pieces) > 1 and first.is_prefix and lem == "و" and first.pos in C.WAW_TAGS:
            groupes = [(ref + "a", pieces[:1], True), (ref + "b", pieces[1:], False)]
        else:
            groupes = [(ref, pieces, False)]
        for r, ps, waw in groupes:
            parts = [("base", T.level1(ps[0][0]))] if waw else _parts(ps)
            # une pièce « base » placée après un pronom (rare) reste dans la base : les cases suivent l'ordre écrit
            av, ba, ap, au, queue = [], [], [], [], []
            vu_base = False
            for role, t in parts:
                if role == "avant" and not vu_base:
                    av.append(t)
                elif role in ("pronom", "autre") and vu_base:
                    (ap if role == "pronom" else au).append(t)
                    queue.append(("p" if role == "pronom" else "a") + ":" + T.drop_liaison(t))
                else:
                    vu_base = True
                    ba.append(t)
            npron = sum(1 for role, _ in parts if role == "pronom" and vu_base)
            out[r] = {"avant": [T.drop_liaison(x) for x in av], "base": T.drop_liaison("".join(ba)),
                      "apres": [T.drop_liaison(x) for x in ap], "autre": [T.drop_liaison(x) for x in au],
                      "n_pron": npron, "queue": " ".join(queue), "ecrit": T.drop_liaison("".join(t for _, t in parts))}
    return out


def schema(c: dict) -> str:
    av, ap = len(c["avant"]), c["n_pron"]
    s = []
    if av:
        s.append(f"{av} lettre{'s' if av > 1 else ''} avant" if av > 1 else "1 lettre avant")
    s.append("base")
    if ap:
        s.append(f"{ap} pronom{'s' if ap > 1 else ''}")
    if c["autre"]:
        s.append("autre après")
    return " + ".join(s)


def recenser(units, coupe: dict[str, dict]) -> tuple[list[dict], dict, list[str]]:
    rows, ecarts = [], []
    for u in units.itertuples(index=False):
        c = coupe.get(u.ref)
        if c is None:                    # la basmala écrite avant une sourate : sans annotation, hors du recensement
            continue
        if T.skeleton(c["ecrit"]) != T.skeleton(u.form):
            ecarts.append(f"{u.ref} {u.form} : {'·'.join(c['avant'])}|{c['base']}|{'·'.join(c['apres'] + c['autre'])}")
        rows.append({"ref": u.ref, "forme": u.form, "avant": " ".join(c["avant"]), "base": c["base"],
                     "apres": " ".join(c["apres"]), "autre": " ".join(c["autre"]), "queue": c["queue"], "schema": schema(c),
                     "racine": u.root if isinstance(u.root, str) else "", "seg_souple": u.seg_souple,
                     "seg_aya": u.seg_aya, "basmala": bool(u.basmala)})
    return rows, {}, ecarts


def mesurer(rows: list[dict]) -> dict:
    mots = [r for r in rows if not r["basmala"]]
    sch = collections.Counter(r["schema"] for r in mots)
    ex = collections.defaultdict(collections.Counter)
    for r in mots:
        ex[r["schema"]][r["forme"]] += 1
    av = collections.Counter(r["avant"] for r in mots if r["avant"])
    ap = collections.Counter(r["apres"] for r in mots if r["apres"])
    au = collections.Counter(r["autre"] for r in mots if r["autre"])
    sch_rac = collections.Counter((r["schema"], bool(r["racine"])) for r in mots)
    out = {"mots": len(mots), "schemas": sch.most_common(),
           "schemas_racine": {s: [sch_rac[(s, True)], sch_rac[(s, False)]] for s in sch},
           "exemples": {s: [f for f, _ in ex[s].most_common(8)] for s in sch},
           "avant": av.most_common(), "apres": ap.most_common(), "autre": au.most_common()}
    for d, col in (("souple", "seg_souple"), ("aya", "seg_aya")):
        prof = collections.defaultdict(collections.Counter)
        for r in mots:
            prof[r[col]][r["schema"]] += 1
        n_sch = collections.Counter(len(p) for p in prof.values())
        part = collections.Counter()
        for p in prof.values():
            tot = sum(p.values())
            nu = p.get("base", 0)
            part[min(9, int(10 * (tot - nu) / tot))] += 1
        out[d] = {"segments": len(prof), "nombre_de_schemas": sorted(n_sch.items()),
                  "part_mots_composes": sorted(part.items())}
    return out


def _mot(r: dict) -> str:
    av = "".join(f"<span class='kav'>{E(x)}</span>" for x in r["avant"].split())
    ap = "".join(f"<span class='{'kap' if x[:1] == 'p' else 'kau'}'>{E(x[2:])}</span>" for x in r["queue"].split())
    return f"<span class='mot' title='{E(r['schema'])} · {E(r['ref'])}'>{av}<span class='kba'>{E(r['base'])}</span>{ap}</span>"


def par_lettres(v: list) -> list[tuple[str, int, int]]:
    """M-152 : [(l'écriture la plus fréquente, nombre de mots, nombre d'écritures)] : ٱلْ, ٱل et ٱلَّ sont un seul article."""
    from .terminaisons import squelette
    g = collections.defaultdict(list)
    for x, n in v:
        g[" ".join(squelette(z) for z in x.split())].append((x, n))
    return sorted(((max(z, key=lambda y: y[1])[0], sum(n for _, n in z), len(z)) for z in g.values()), key=lambda y: (-y[1], y[0]))


def page_composition(m: dict, segs: list[list[dict]], ecarts: list[str]) -> str:
    sch = m["schemas"]
    total = m["mots"]
    lignes = "".join(
        f"<tr><td>{E(s)}</td><td class='n'>{nb(n)}</td><td class='n'>{100 * n / total:.1f} %</td>"
        f"<td class='n'>{nb(m['schemas_racine'][s][0])}</td><td class='n'>{nb(m['schemas_racine'][s][1])}</td>"
        f"<td class='ar-i'>{E(' · '.join(m['exemples'][s][:6]))}</td></tr>" for s, n in sch)
    g1 = barres([s.replace(" + ", "+") for s, _ in sch[:8]], [("mots", [n for _, n in sch[:8]], "var(--s1)")],
                "Les schémas des mots (les plus fréquents)")

    def liste(cle: str, k: int = 40) -> str:
        return " · ".join(f"<span class='ar-i'>{E(x)}</span> <span class='small'>{nb(n)}</span>" for x, n, _ in par_lettres(m[cle])[:k])
    s, v = m["souple"], m["aya"]
    g2 = barres([f"{k}" for k, _ in s["nombre_de_schemas"]],
                [("segments souples", [n for _, n in s["nombre_de_schemas"]], "var(--s1)")],
                "Segments souples : combien de schémas différents dans un segment")
    g3 = barres([f"{10 * k}-{10 * k + 9} %" if k < 9 else "90-100 %" for k, _ in s["part_mots_composes"]],
                [("segments souples", [n for _, n in s["part_mots_composes"]], "var(--s2)")],
                "Segments souples : part des mots qui ne sont pas « base seule »")
    blocs = "".join(
        f"<div class='seg'><div class='ar'>{' '.join(_mot(r) for r in sg)}</div>"
        f"<div class='pm'>{E(sg[0]['ref'])} – {E(sg[-1]['ref'])} · "
        + " ; ".join(f"{E(k)} {n}" for k, n in collections.Counter(r['schema'] for r in sg).most_common())
        + "</div></div>" for sg in segs)
    ec = (f"<p>Tous les mots se recomposent : les lettres des trois cases redonnent celles de la forme écrite.</p>"
          if not ecarts else
          f"<p>{nb(len(ecarts))} mot(s) ne se recomposent pas exactement (listés ci-dessous).</p>"
          f"<details><summary>la liste</summary><p class='small ar-i'>{'<br>'.join(E(x) for x in ecarts[:300])}</p></details>")
    corps = f"""
<style>.mot{{display:inline-block;margin:0 3px;padding:0 2px;border-bottom:1px solid var(--line)}}
.kav{{color:#b4581d}}.kba{{color:var(--ink)}}.kap{{color:#2d6fb0}}.kau{{color:#7c5cc4}}td.n{{white-space:nowrap}}
.seg{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.seg .ar{{font-size:22px;line-height:2}}
.pm{{font-size:12px;color:var(--ink2)}}</style>
<h1>La composition des mots (M-99)</h1>
<p>Votre question : la typologie des mots couvre-t-elle tous les cas ? Avant de comparer deux segments, chaque mot est lu
seul, en trois cases, d'après le découpage de l'annotation (celui qui donne déjà la base) :
<span class='kav'>les lettres collées avant</span> (ف، ب، ل، ك، س، أ, l'article ٱل…), <b>la base (الجذع)</b>,
<span class='kap'>les pronoms collés après</span> (avec les terminaisons du verbe, comme l'annotation : M-99, votre
décision), et <span class='kau'>les autres lettres collées après</span> que l'annotation sépare (le نّ de
<span class='ar-i'>لَتَجِدَنَّهم</span>, le لِ ك de <span class='ar-i'>ذَٰلِك</span>). Quand une préposition collée porte un pronom, elle est la base :
<span class='ar-i'>لَهم</span> = <span class='ar-i'>لَ</span> + <span class='ar-i'>هم</span>, comme <span class='ar-i'>عَلَيهم</span> = <span class='ar-i'>عَلَي</span> + <span class='ar-i'>هم</span> (M-152). La واو de conjonction est un mot à part (D-02). Aucun mot n'est comparé à un autre. La terminaison du pluriel (ون, ين) et du duel
est lue ici avec la base, comme dans l'annotation ; quand deux mots sont comparés, elle est mise à part (M-148).</p>

<h2>1. Les schémas : tous les cas rencontrés</h2>
<p>{nb(total)} mots (sans la basmala écrite avant les sourates). Un schéma compte les pièces de l'annotation :
« 2 lettres avant » est par exemple <span class='ar-i'>فَ + بِ</span> ou <span class='ar-i'>لِ + ٱل</span>. La liste n'est
pas fixée à l'avance : c'est celle que donne le texte.</p>
<div class='wrap'><table><tr><th>schéma</th><th class='n'>mots</th><th class='n'>part</th><th class='n'>à racine</th>
<th class='n'>sans racine</th><th>exemples (les plus fréquents)</th></tr>{lignes}</table></div>
{g1}

<h2>2. Ce qui se colle avant la base</h2>
<p>Toutes les suites de lettres collées avant, avec leur nombre de mots ({nb(len(par_lettres(m['avant'])))} suites différentes) ;
les écritures d'une même suite sont réunies (<span class='ar-i'>ٱلْ</span>, <span class='ar-i'>ٱل</span>, <span class='ar-i'>ٱلَّ</span> : un seul article, M-152) :</p>
<p>{liste('avant', 60)}</p>

<h2>3. Ce qui se colle après la base</h2>
<p>Les pronoms collés après ({nb(len(par_lettres(m['apres'])))} suites différentes ; deux pronoms sont écrits séparés par une espace) :</p>
<p>{liste('apres', 60)}</p>
<p>Autres lettres collées après, que l'annotation sépare de la base sans en faire un pronom
({nb(len(par_lettres(m['autre'])))} suites) : {liste('autre', 20) or 'aucune'}.</p>

<h2>4. Un segment, mot par mot</h2>
<p>Segments souples : {nb(s['segments'])} ; versets : {nb(v['segments'])}. Combien de schémas différents dans un segment,
et quelle part de ses mots n'est pas « base seule » :</p>
{g2}
{g3}
<p>Des segments tirés au sort (graine {GRAINE}), chaque mot en trois cases (le schéma au survol) :</p>
{blocs}

<h2>5. Contrôle</h2>
{ec}
<p class='small'>Tables : <code>tables/composition_mots.csv</code> (un mot par ligne : référence, forme, trois cases, schéma,
racine, segment), <code>tables/composition.json</code>.</p>"""
    return page("La composition des mots (M-99)", corps)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    units = C.load()
    rows, _, ecarts = recenser(units, unites_coupees())
    m = mesurer(rows)
    m["ecarts"] = ecarts
    (SORTIES / "tables").mkdir(parents=True, exist_ok=True)
    with open(SORTIES / "tables" / "composition_mots.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (SORTIES / "tables" / "composition.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    par_seg = collections.defaultdict(list)
    for r in rows:
        if not r["basmala"]:
            par_seg[r["seg_souple"]].append(r)
    rnd = random.Random(GRAINE)
    tires = [par_seg[k] for k in sorted(rnd.sample(sorted(par_seg), N_SEG))]
    (SORTIES / "composition.html").write_text(page_composition(m, tires, ecarts), encoding="utf-8")
    print(json.dumps({"mots": m["mots"], "schemas": m["schemas"], "ecarts": len(ecarts)}, ensure_ascii=False))
    print("avant", m["avant"][:15])
    print("apres", m["apres"][:15])
    print("autre", m["autre"][:10])
    print("ecarts", ecarts[:10])
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
