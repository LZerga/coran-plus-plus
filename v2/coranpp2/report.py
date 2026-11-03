"""The v2 report: one HTML page, French text, Arabic examples, charts in SVG."""

from __future__ import annotations

import re
from html import escape
from pathlib import Path

from . import svg

CSS = """
:root{--surface:#fcfcfb;--panel:#f3f2ee;--ink:#0b0b0b;--ink2:#52514e;--muted:#8a8984;--line:#e2e1dc;
--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s0:#c9c8c2;--accent:#2a78d6;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--surface:#1a1a19;--panel:#232321;--ink:#f0efec;
--ink2:#c3c2b7;--muted:#8f8e86;--line:#34342f;--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s0:#4a4a45;--accent:#3987e5;color-scheme:dark}}
:root[data-theme="dark"]{--surface:#1a1a19;--panel:#232321;--ink:#f0efec;--ink2:#c3c2b7;--muted:#8f8e86;--line:#34342f;
--s1:#3987e5;--s2:#d95926;--s3:#199e70;--s0:#4a4a45;--accent:#3987e5;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--surface);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 80px}h1{font-size:1.9rem;margin:.2em 0}h2{font-size:1.35rem;margin-top:2.4em;border-top:1px solid var(--line);padding-top:1em}
h3{font-size:1.08rem;margin-top:1.6em}p,li{color:var(--ink)}.sub{color:var(--ink2)}.note{color:var(--ink2);font-size:.9rem}
.ar{font-family:"Amiri","Noto Naskh Arabic","Traditional Arabic","Segoe UI",serif;direction:rtl;unicode-bidi:isolate;font-size:1.25em}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr));gap:12px;margin:16px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.card>b:first-child{display:block;margin-bottom:4px}.status{display:inline-block;font-size:.78rem;border:1px solid var(--line);border-radius:999px;padding:0 8px;color:var(--ink2);margin-inline-start:6px}
.st-ok{border-color:var(--s3);color:var(--s3)}table{border-collapse:collapse;width:100%;margin:10px 0;font-size:.92rem}
th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:start;vertical-align:top}th{color:var(--ink2);font-weight:600}
.scroll{overflow-x:auto}.mx td{white-space:nowrap;text-align:center}.mx td.ar{direction:rtl}
.k-fixe{background:color-mix(in srgb,var(--s1) 22%,transparent)}.k-pivot{background:color-mix(in srgb,var(--s2) 30%,transparent)}
.k-alternance{background:color-mix(in srgb,var(--s3) 22%,transparent)}.k-facultatif{background:color-mix(in srgb,var(--s1) 8%,transparent)}
.chart{display:block;max-width:100%;height:auto;margin:6px 0}.chart .grid{stroke:var(--line);stroke-width:1}
.chart .axis{fill:var(--muted);font-size:11px}.chart .lab{fill:var(--ink);font-size:13px}.chart .val{fill:var(--ink2);font-size:11px}
.chart .plab{fill:var(--ink2);font-size:12px}.chart .s1{fill:var(--s1)}.chart .s2{fill:var(--s2)}.chart .s3{fill:var(--s3)}.chart .s0{fill:var(--s0)}
.chart .dot{stroke:var(--surface);stroke-width:1.5;opacity:.85}.chart .ci{stroke:var(--ink);stroke-width:2}
.chart .zero{stroke:var(--ink2);stroke-width:1.5}.chart .chance{stroke:var(--ink);stroke-width:2;stroke-dasharray:3 3}.chart .mark:hover rect,.chart .mark:hover circle{opacity:.7}
.legend{font-size:.85rem;color:var(--ink2);display:flex;gap:14px;align-items:center;margin-top:8px}
.key{display:inline-block;width:12px;height:12px;border-radius:3px;margin-inline-end:4px;vertical-align:-1px}
.key.s1{background:var(--s1)}.key.s2{background:var(--s2)}.key.s3{background:var(--s3)}.key.s0{background:var(--s0)}.chart .ln-s1{stroke:var(--s1)}.chart .ln-s2{stroke:var(--s2)}.chart .ln-s3{stroke:var(--s3)}.key.chance-key{border-top:2px dashed var(--ink);height:0;width:16px;border-radius:0}
.toc{columns:2;font-size:.95rem}.pill{font-family:ui-monospace,monospace;font-size:.85em;background:var(--panel);padding:0 4px;border-radius:4px}
details{margin:8px 0}summary{cursor:pointer;color:var(--ink2)}
@media (max-width:640px){.toc{columns:1}h1{font-size:1.5rem}}
"""


def ar(t) -> str:
    return f'<span class="ar">{escape(str(t))}</span>'


def pct(x, d=0) -> str:
    return f"{x * 100:.{d}f} %".replace(".", ",")


def pval(x) -> str:
    """A permutation p is never 0: below the resolution of the draws it is only « < 0.001 »."""
    return "p < 0,001" if x < 0.001 else f"p = {x:.3f}".replace(".", ",")


def num(x) -> str:
    return f"{x:,}".replace(",", " ")


def status(s: str) -> str:
    cls = " st-ok" if s.startswith("مثبت") else ""
    return f'<span class="status{cls}">{escape(s)}</span>'


TR_ORDER = [("répétition exacte", "s3"), ("variation minimale retrouvée", "s3"), ("minimale dans le passage cité", "s1"),
            ("insertion longue", "s0"), ("plus de deux opérations", "s0")]


def _found(tr) -> tuple[int, int, int]:
    st, n = tr["status"], len(tr["pairs"])
    return st.get("répétition exacte", 0) + st.get("variation minimale retrouvée", 0), st.get("minimale dans le passage cité", 0), n


def _tradition(w, tr) -> None:
    bk, P, n = tr["books"], tr["pairs"], len(tr["pairs"])
    found, passage, _ = _found(tr)
    w("<h2 id='tradition'>12. Confrontation avec la tradition du متشابه اللفظي</h2>")
    w("<p>Trois ouvrages lus dans OpenITI 2025.1.9 (CC BY-NC-SA 4.0, voir <span class='pill'>data/SOURCES.md</span>) : "
      + " ; ".join(f"{ar(b['author'])} (m. {b['died']}), {ar(b['title'])}" for b in bk.values())
      + ". Rien n'est repris de mémoire : chaque paire vient d'une citation retrouvée mot pour mot dans le texte Hafs.</p>")
    w("<h3>Comment les passages rapprochés sont extraits</h3><ol>"
      "<li>Chaque ouvrage est coupé en entrées (titre de sourate, numéro, « الآية … », « مسألة … »).</li>"
      f"<li>Les citations sont prises entre les marques propres à chaque auteur ({ar('{…}')} chez الكرماني, {ar('(…)')} chez الإسكافي, "
      "« … » chez ابن الزبير), coupées aux points de suspension.</li>"
      "<li>Chaque fragment est cherché dans le texte uthmani par une clé de consonnes (alif et supports de hamza retirés, "
      f"{ar('ى')} lu comme {ar('ي')}, {ar('ة')} comme {ar('ه')}, lettre doublée écrite une fois ; en second recours sans {ar('و')} ni {ar('ي')}), aux frontières de mots. "
      "Un fragment trouvé dans plusieurs versets n'est gardé que si les sourates nommées dans l'entrée n'en laissent qu'un, ou deux ou trois quand "
      "l'auteur cite une même phrase pour plusieurs endroits.</li>"
      f"<li>Deux versets situés dans la même entrée sont <b>rapprochés</b> s'ils partagent une suite d'au moins {tr['min_run']} cases. Sinon, le second verset "
      "est un argument, pas un parallèle.</li></ol>")
    w("<div class='scroll'><table><tr><th>Ouvrage</th><th>Entrées</th><th>Citations</th><th>Situées</th><th>Paires citées ensemble</th>"
      "<th>Paires rapprochées</th></tr>")
    short = {"iskafi": "الإسكافي", "kirmani": "الكرماني", "zubayr": "ابن الزبير"}
    for b in bk.values():
        w(f"<tr><td>{ar(b['author'])}</td><td>{num(b['entries'])}</td><td>{num(b['fragments'])}</td>"
          f"<td>{num(b['located'])} ({pct(b['located'] / b['fragments'])})</td><td>{num(b['cited_pairs'])}</td><td>{num(b['parallels'])}</td></tr>")
    w(f"<tr><td><b>Ensemble</b> (sans doublons)</td><td></td><td></td><td></td><td>{num(tr['n_cited'])}</td><td><b>{num(n)}</b></td></tr></table></div>")
    w("<p class='note'>Citations non situées : fautes de saisie de l'édition numérique, citations hors Coran (hadith, سيبويه, chez ابن الزبير surtout), "
      "mots isolés trop fréquents pour être situés.</p>")
    cal = [c for c in tr["calibration"] if c[0] <= 6]
    w("<h3>Le seuil « rapproché » contre le hasard</h3>")
    w(svg.paired([(f"≥ {r} cases", o, e) for r, o, e in cal], labels=("versets cités ensemble", "versets tirés au hasard dans les mêmes sourates")))
    c3 = next(c for c in tr["calibration"] if c[0] == tr["min_run"])
    w(f"<p>Une suite commune de {tr['min_run']} cases se trouve dans {pct(c3[1])} des paires citées ensemble et dans {pct(c3[2], 1)} des paires au hasard. "
      f"Faux parallèles attendus : environ {tr['false_parallels']:.0f} sur {num(n)} ({pct(tr['false_parallels'] / n)}).</p>")

    w("<h3>Rappel : que retrouvent nos variations minimales ?</h3>")
    st = tr["status"]
    w(svg.hbars([{"label": lab, "value": st.get(lab, 0) / n, "role": role, "tip": f"{lab} : {st.get(lab, 0)} paires sur {n}"}
                 for lab, role in TR_ORDER], pct=True, label_w=250, xmax=0.6))
    w(f"<p>Sur {num(n)} paires rapprochées par la tradition, notre balayage des segments en retrouve <b>{pct(found / n)}</b> "
      f"(répétition exacte ou variation minimale). Pour <b>{pct(passage / n)}</b> de plus, la différence est bien minimale (une ou deux opérations, "
      "au moins 60 % de cases communes), mais <i>à l'échelle du passage cité</i> : le passage est plus court que le segment, ou à cheval sur deux. "
      f"Exemple : 2:61 {ar('ويقتلون النبيين بغير الحق')} et 3:21 {ar('ويقتلون النبيين بغير حق')}, une opération dans le passage, "
      "quatre entre les segments qui le contiennent. Le reste demande plus de deux opérations : la tradition rapproche aussi des passages "
      "nettement reformulés.</p>")
    p4 = [r for r in P if r["run"] >= 4]
    if p4:
        f4 = sum(r["status"] in ("répétition exacte", "variation minimale retrouvée") for r in p4) / len(p4)
        g4 = sum(r["status"] == "minimale dans le passage cité" for r in p4) / len(p4)
        w(f"<p class='note'>Avec un seuil plus strict (suite commune d'au moins 4 cases, {num(len(p4))} paires), le balayage en retrouve {pct(f4)} "
          f"et {pct(g4)} de plus sont minimales dans le passage : le constat ne dépend pas du seuil.</p>")
    w("<h3>Combien d'opérations séparent les passages rapprochés ?</h3>")
    w(svg.lines([("passage cité", "s1", [(k, a) for k, a, _, _ in tr["curve"]]),
                 ("segments", "s2", [(k, b) for k, _, b, _ in tr["curve"]]),
                 ("versets entiers", "s3", [(k, c) for k, _, _, c in tr["curve"]])],
                xlab="au plus k opérations (part des paires de la tradition)"))
    w("<p>Plus l'unité comparée est grande, plus il faut d'opérations pour passer d'un parallèle à l'autre. À deux opérations, le passage cité "
      f"couvre {pct(tr['curve'][2][1])} des paires, le segment {pct(tr['curve'][2][2])}, le verset {pct(tr['curve'][2][3])}. "
      "La courbe du passage plafonne parce qu'une partie des passages cités ne sont pas comparables entre eux (moins de 60 % de cases communes : "
      "l'auteur cite le mot qui diffère, seul).</p>")
    w("<div class='scroll'><table><tr><th>Ouvrage</th>" + "".join(f"<th>{lab}</th>" for lab, _ in TR_ORDER) + "</tr>")
    for k, b in bk.items():
        sb = tr["status_by_book"][k]
        tb = sum(sb.values())
        w(f"<tr><td>{ar(b['author'])}</td>" + "".join(f"<td>{pct(sb.get(lab, 0) / tb)}</td>" for lab, _ in TR_ORDER) + "</tr>")
    w("</table></div>")
    ov = tr["overlap"]
    three = ov.get("iskafi kirmani zubayr", 0)
    two = sum(v for k2, v in ov.items() if len(k2.split()) == 2)
    w(f"<p>Les trois auteurs se recoupent peu : {three} paires sont chez les trois, {two} chez deux, {n - three - two} chez un seul. "
      "Chacun a son propre corpus de متشابهات.</p>")
    w("<h3>Écarts côté tradition : rapprochés par plusieurs auteurs, manqués par le balayage</h3>"
      "<p class='note'>Texte des passages tel qu'il est dans le mushaf (cases du corpus), retrouvé à partir des citations des auteurs.</p>"
      "<div class='scroll'><table><tr><th>Versets</th><th>Passage (verset 1)</th><th>Passage (verset 2)</th><th>Opérations (passage / segments)</th><th>Auteurs</th></tr>")
    gap = [r for r in P if r["n_books"] >= 2 and r["status"] in ("minimale dans le passage cité", "plus de deux opérations")]
    gap.sort(key=lambda r: (-r["n_books"], r["status"] != "minimale dans le passage cité"))
    for r in gap[:12]:
        fo = "—" if r["frag_ops"] is None else r["frag_ops"]
        so = "—" if r["seg_ops"] >= 99 else r["seg_ops"]
        w(f"<tr><td>{r['a']} / {r['b']}</td><td>{ar(r.get('text_a', r['frag_a']))}</td><td>{ar(r.get('text_b', r['frag_b']))}</td><td>{fo} / {so}</td>"
          f"<td>{ar(' ، '.join(short.get(x, x) for x in r['books'].split()))}</td></tr>")
    w("</table></div>")

    V = tr["variations"]
    tot = tr["treated"] / tr["n_variations"]
    w("<h3>Écarts côté corpus : quelles variations minimales la tradition traite-t-elle ?</h3>")
    w(f"<p>Une variation minimale est dite <b>traitée</b> si deux de ses occurrences sont citées dans une même entrée d'un des trois ouvrages. "
      f"C'est le cas de <b>{tr['treated']} sur {num(tr['n_variations'])}</b> ({pct(tot)}). Le taux change nettement selon l'opération "
      f"(test par permutation des étiquettes : G² = {tr['by_category']['g2']:.0f}, p = {tr['by_category']['p']:.4f}) :</p>")
    w(svg.hbars([{"label": r["label"], "value": r["rate"], "lo": r["lo"], "hi": r["hi"], "tip": f"{r['label']} : {r['k']} traitées sur {r['n']}"}
                 for r in tr["by_category"]["rows"]], pct=True, label_w=230, chance=tot, chance_label="taux de toutes les variations",
                xmax=1.0))
    ce = {r["label"]: r for r in tr["by_end"]["rows"]}
    cc = {r["label"]: r for r in tr["by_cross"]["rows"]}
    w(svg.hbars([{"label": "touche la fin du segment", "value": ce["True"]["rate"], "lo": ce["True"]["lo"], "hi": ce["True"]["hi"]},
                 {"label": "ne touche pas la fin", "value": ce["False"]["rate"], "lo": ce["False"]["lo"], "hi": ce["False"]["hi"]},
                 {"label": "entre deux sourates", "value": cc["True"]["rate"], "lo": cc["True"]["lo"], "hi": cc["True"]["hi"]},
                 {"label": "dans une même sourate", "value": cc["False"]["rate"], "lo": cc["False"]["lo"], "hi": cc["False"]["hi"]}],
                pct=True, label_w=230, chance=tot, chance_label="taux de toutes les variations", xmax=0.4))
    w(f"<p>La tradition s'attache surtout aux <b>petites opérations de construction</b> : un حرف ajouté ou retiré "
      f"({ar('وسنزيد / سنزيد')}), une lettre collée ou un pronom ({ar('يستمع / يستمعون')}), une autre forme de la même racine, l'inversion "
      "(3 cas sur 4). Elle traite beaucoup moins les remplacements d'un mot plein et les ajouts de mots pleins, et moins les changements "
      f"de la dernière case ({pval(tr['by_end']['p'])}), c'est-à-dire justement la logique de transformation la plus massive du texte (section 5). "
      f"Les variations dans une même sourate sont deux fois plus traitées que les variations entre sourates ({pval(tr['by_cross']['p'])}) ; "
      "cet écart peut venir en partie de l'extraction (une citation se situe plus facilement dans la sourate de l'entrée) : "
      f"{status('ملاحظ')}</p>")
    w("<p>Les grandes séries de formules de clôture restent presque hors du champ de la tradition :</p>"
      "<div class='scroll'><table><tr><th>Variation minimale</th><th></th><th>Paires de versets</th><th>Opération</th></tr>")
    for r in sorted([v for v in V if not v["treated"]], key=lambda v: -v["repeats"])[:8]:
        w(f"<tr><td>{ar(r['a'])}</td><td>{ar(r['b'])}</td><td>{r['repeats']}</td><td>{r['category']}</td></tr>")
    w("</table></div>")
    w("<h3>Ce que la confrontation apprend</h3><ol>"
      "<li><b>L'unité de comparaison de la tradition est le passage, pas le segment.</b> Les savants comparent la portion qui diffère, quelle que soit "
      "la ponctuation des pauses. Les variations minimales devraient être cherchées aussi sur des fenêtres libres.</li>"
      "<li><b>La tradition et le balayage ne regardent pas les mêmes choses.</b> Le balayage voit d'abord les formules de clôture, répétées en série ; "
      "la tradition voit d'abord les petites différences de construction entre deux passages longs et presque identiques, souvent dans un récit.</li>"
      "<li><b>Ce que la tradition traite et que le balayage confirme</b> est un noyau commun : "
      f"{found} paires retrouvées, dont les inversions et les حروف ajoutés. C'est ce noyau qui peut servir de référence pour régler la méthode.</li></ol>"
      "<p class='note'>Tables complètes : <span class='pill'>v2/sorties/tradition_paires.csv</span> (chaque paire, ses passages cités, son statut) et "
      "<span class='pill'>v2/sorties/variations_traitees.csv</span> (chaque variation minimale, traitée ou non, par qui).</p>")


def _windows(w, wr, tr) -> None:
    rc = wr["recall"]
    w("<h2 id='fenetres'>13. Variations minimales à fenêtre libre</h2>")
    w("<p>La confrontation (section 12) montre que la tradition compare des <i>passages</i>, quelle que soit la place des pauses. "
      "J'ai donc cherché les variations minimales sans découper le texte en segments. L'unité est la paire de versets, alignée localement :</p><ol>"
      "<li>les <b>ancres</b> sont les suites d'au moins 2 formes identiques communes aux deux versets, enchaînées dans l'ordre ;</li>"
      "<li>entre deux ancres, l'écart (au plus 4 cases de chaque côté) est mesuré avec les opérations du document (O1, O2-E1 à E4, O3) ; "
      "un écart plus grand coupe la chaîne ; le début et la fin du verset comptent comme contexte commun ;</li>"
      "<li>une <b>variation à fenêtre libre</b> est une différence d'une ou deux opérations entourée de contexte commun, qui s'étend jusqu'à la "
      "différence voisine (au moins 3 cases communes et 60 % de la fenêtre) ;</li>"
      f"<li>un parallèle qui s'arrête sur une variante du même mot ({ar('بغير الحق / بغير حق')}, {ar('معدودة / معدودات')}) compte aussi, "
      "avec un contexte d'un seul côté ; s'il s'arrête sur deux mots sans rapport, c'est la fin du parallèle, pas une variation.</li></ol>"
      "<p>Seules la forme écrite et la racine servent. Les segments du document ne sont pas touchés : les fenêtres sont une couche d'analyse à côté d'eux.</p>")
    seen = wr["seen"]
    w(f"<p>{num(wr['candidates'])} paires de versets partagent au moins 3 cases de suite. Elles donnent <b>{num(wr['windows'])} variations</b> "
      f"dans {num(wr['verse_pairs'])} paires de versets ({num(wr['distinct'])} textes distincts). <b>{pct(seen.get('nouvelle', 0) / wr['windows'])}</b> "
      f"étaient invisibles au balayage par segments : {num(wr['cross_pause'])} enjambent une pause, {num(wr['open'])} sont au bord d'un parallèle, "
      "les autres sont dans des segments trop différents par ailleurs.</p>")
    w("<h3>Rappel des paires de la tradition</h3>")
    w(svg.hbars([{"label": "segments (section 12)", "value": rc["segments"], "role": "s0"},
                 {"label": "fenêtres sur le passage cité", "value": rc["windows_cited"]},
                 {"label": "segments ou fenêtres", "value": rc["union_cited"], "role": "s3"}], pct=True, label_w=230, xmax=1.0))
    bs = rc["by_status"]
    mp, pl = bs.get("minimale dans le passage cité", (0, 1)), bs.get("plus de deux opérations", (0, 1))
    w(f"<p>Le rappel passe de {pct(rc['segments'])} à <b>{pct(rc['union_cited'])}</b>. Les fenêtres retrouvent {mp[0]} des {mp[1]} paires "
      f"« minimales dans le passage cité » et {pl[0]} des {pl[1]} paires « à plus de deux opérations » : une paire de versets éloignés "
      "contient souvent une ou plusieurs variations minimales locales, que la tradition traite une à une. Exemples retrouvés : "
      f"{ar('نجّيناكم / أنجاكم')} (2:49 / 14:6), {ar('النصارى والصابئين / الصابئون والنصارى')} (2:62 / 5:69, inversion), "
      f"{ar('فلأقطعن / فلسوف تعلمون لأقطعن')} (20:71 / 26:49).</p>")

    w("<h3>Où tombe le changement, mesuré sans découpage</h3>")
    pos = wr["positions"]
    w(svg.paired([(p["label"], p["obs"], p["null"]) for p in pos], labels=("changements observés", "case tirée au hasard dans les mêmes versets")))
    po = {p["label"]: p for p in pos}
    w(f"<p>Le segment n'est plus l'unité de comparaison, mais on peut encore demander où tombe le changement. <b>{pct(po['clôture']['obs'])}</b> "
      f"des changements ferment un segment (hasard : {pct(po['clôture']['null'])}), {pct(po['ouverture']['obs'])} en ouvrent un "
      f"(hasard : {pct(po['ouverture']['null'])}), {pct(po['milieu']['obs'])} sont au milieu (hasard : {pct(po['milieu']['null'])}). "
      "La clôture (la فاصلة) est le lieu de transformation ; l'ouverture est à peine au-dessus du hasard. Cela corrige la section 5, "
      "où le bord d'ouverture semblait aussi variable : c'était en partie un effet de la coupe en segments. "
      f"{status('مثبت إحصائيا')}</p>")
    ck = wr.get("chunks")
    if ck:
        w("<h3>Un contrôle qui corrige ces chiffres</h3>"
          f"<p>Une case tirée au hasard est une référence trop basse, car la méthode elle-même avantage les bords : une limite compte comme contexte commun. Pour le mesurer, je coupe le Coran tous les {ck['size']} unités, "
          f"sans tenir compte des versets. Dans ces tronçons arbitraires, {pct(ck['chunks']['close'])} des changements tombent en fin de tronçon et {pct(ck['chunks']['open'])} en début : <b>cet excès vient de la méthode</b>, pas du texte. "
          f"La bonne référence est donc ce tronçon arbitraire.</p>")
        w(svg.paired([("ferme l'unité", ck["verses"]["close"], ck["chunks"]["close"]), ("ouvre l'unité", ck["verses"]["open"], ck["chunks"]["open"]),
                      ("au milieu", ck["verses"]["mid"], ck["chunks"]["mid"])], labels=("versets", "tronçons arbitraires du même texte")))
        w(f"<p>Contre cette référence, une vraie limite de verset attire les changements de clôture ({100 * ck['d_close']:+.0f} points) et repousse ceux d'ouverture ({100 * ck['d_open']:+.0f} points). "
          f"Compté une fois par couple de textes changés, pour qu'une formule répétée ne pèse pas plusieurs fois : {100 * ck['d_close_type']:+.0f} et {100 * ck['d_open_type']:+.0f}. {status('مثبت إحصائيا')}</p>")
    bl = wr["by_left"]
    w("<h3>Deux régimes : les formules et les récits</h3>")
    w(svg.lines([("ferme un segment", "s1", [(i, b["closes_segment"]) for i, b in enumerate(bl)]),
                 ("traitée (tradition)", "s2", [(i, b["treated"]) for i, b in enumerate(bl)])],
                xlab="cases communes avant le changement", xlabels=[b["label"] for b in bl]))
    w("<p>Quand les deux versets partagent un début (contexte à gauche), le changement ferme le segment dans 70 à 78 % des cas, "
      "quelle que soit la longueur du contexte : c'est la logique des <b>formules</b>, un cadre commun qui change sa clôture "
      f"({ar('عزيز حكيم / سميع عليم')}, {ar('لآية / لآيات')}). Plus le passage commun est long, plus la tradition s'y intéresse : "
      f"{pct(bl[1]['treated'])} des variations avec 1 à 3 cases de contexte sont traitées, {pct(bl[-2]['treated'])} de 7 à 10 cases "
      f"({bl[-2]['n']} variations), {pct(bl[-1]['treated'])} au-delà ({bl[-1]['n']} variations seulement). "
      "La tradition traite les <b>récits</b> parallèles (longs passages presque identiques) et laisse de côté la masse des formules.</p>")
    tp = {r["label"]: r for r in wr["treat_by_position"]["rows"]}
    tc = wr["treat_by_category"]
    w(svg.hbars([{"label": r["label"], "value": r["rate"], "lo": r["lo"], "hi": r["hi"], "tip": f"{r['label']} : {r['k']} sur {r['n']}"}
                 for r in tc["rows"] if r["n"] >= 30], pct=True, label_w=230, chance=wr["treated"] / wr["windows"],
                chance_label="taux de toutes les variations", xmax=0.25))
    w(f"<p>Par opération (permutation : {pval(tc['p'])}), la tradition retient d'abord les doubles changements liés, les حروف ajoutés, "
      f"les mots pleins ajoutés et les lettres collées ; elle traite moins les remplacements d'un mot, d'une forme ou d'un groupe. "
      f"Par place : milieu {pct(tp['milieu']['rate'], 1)}, ouverture {pct(tp['ouverture']['rate'], 1)}, clôture {pct(tp['clôture']['rate'], 1)}.</p>")
    ks = wr["kull_sets"]
    w(f"<p><b>Les paradigmes tiennent.</b> Sur les fenêtres, {ks['within_a']} substitutions se font à l'intérieur de "
      f"{ar('{قدير، شهيد، وكيل، حفيظ…}')}, {ks['within_b']} à l'intérieur de {ar('{عليم، بصير، خبير، محيط…}')}, et "
      f"{sum(n for *_, n in ks['cross'])} seulement entre les deux. Les ensembles fermés de la section 6 ne dépendaient pas de la coupe en segments.</p>")
    rows = [r for r in wr["rows"] if r["seen"] == "nouvelle" and r["treated"]]
    rows.sort(key=lambda r: -r["common"])
    w("<details><summary>Variations nouvelles (invisibles aux segments) que la tradition traite</summary><div class='scroll'><table>"
      "<tr><th>Versets</th><th>Change</th><th></th><th>Opération</th></tr>")
    for r in rows[:25]:
        w(f"<tr><td>{r['a']} / {r['b']}</td><td>{ar(r['change_a'] or '∅')}</td><td>{ar(r['change_b'] or '∅')}</td><td>{r['category']}</td></tr>")
    w("</table></div></details>")
    w("<p class='note'>Table complète : <span class='pill'>v2/sorties/variations_fenetres.csv</span> (chaque variation, son contexte, sa place, "
      "traitée ou non par la tradition).</p>")


KNOWN_RECITS = [("15:28-40", "38:71-83", "إبليس والسجود"), ("7:106-111", "26:31-36", "موسى وفرعون : العصا"),
                ("7:121-125", "26:47-50", "إيمان السحرة"), ("2:57-59", "7:160-163", "بنو إسرائيل : القرية"),
                ("27:7-12", "28:29-32", "موسى والنار"), ("7:73-74", "11:84-85", "صالح / شعيب")]


def _recits(w, rc) -> None:
    w("<h2 id='recits'>14. Récits parallèles et rime de la clôture</h2>")
    w("<p>Les fenêtres libres restent à l'intérieur d'un verset. Pour voir les récits, je regroupe les paires de versets qui se suivent : "
      "deux paires (a, b) et (a′, b′) vont ensemble si a′ suit a d'un ou deux versets dans la même sourate, b′ suit b de même, et si chaque paire "
      "partage au moins 3 cases de suite. Chaque bloc est ensuite aligné d'un seul tenant (versets mis bout à bout), ce qui permet à une variation "
      "d'enjamber une limite de verset.</p>")
    rows = {(r["a"], r["b"]): r for r in rc["rows"]}
    w("<h3>Quand un bloc est-il un récit ?</h3><p>Deux versets qui partagent une formule de 3 cases ne font pas un récit. Je mesure la part du texte "
      "partagée (cases des ancres / côté le plus court) sur des récits connus :</p><div class='scroll'><table><tr><th>Bloc</th><th></th><th>Part partagée</th></tr>")
    for a, b, name in KNOWN_RECITS:
        r = rows.get((a, b)) or rows.get((b, a))
        if r:
            w(f"<tr><td>{a} / {b}</td><td>{ar(name)}</td><td>{pct(r['cover'])}</td></tr>")
    w("</table></div>")
    w(f"<p>Les récits connus partagent de 40 à 85 % de leur texte ; les blocs de formules restent sous 30 %. Seuil retenu : "
      f"<b>{pct(rc['min_cover'])}</b>, soit <b>{rc['recits']} récits parallèles</b> sur {num(rc['blocks'])} blocs "
      f"({rc['sensitivity'][0.3]} au seuil de 30 %, {rc['sensitivity'][0.5]} à 50 %).</p>")
    w(svg.hbars([{"label": b["label"], "value": b["treated"], "tip": f"{b['label']} : {b['n']} blocs"} for b in rc["cover_bins"]],
                pct=True, label_w=150, xmax=0.25))
    w("<p class='note'>Part des blocs dont au moins une paire de versets est rapprochée par la tradition, selon la part de texte partagée. "
      f"{status('ملاحظ')}</p>")
    w(f"<p>Plus deux passages se ressemblent, plus la tradition les rapproche, jusqu'à un palier vers 40 % de texte partagé. "
      f"Les {rc['recits']} récits contiennent {rc['recit_variations']} variations minimales ; <b>{rc['recit_straddling']} seulement</b> enjambent une "
      "limite de verset. Les récits parallèles gardent le même découpage en versets : la différence se loge à l'intérieur du verset, "
      "presque jamais à la jointure.</p>")
    w("<div class='scroll'><table><tr><th>Récit</th><th>Cases partagées</th><th>Part</th><th>Variations</th><th>Tradition</th></tr>")
    for r in rc["top"][:12]:
        w(f"<tr><td>{r['a']} / {r['b']}</td><td>{r['shared']}</td><td>{pct(r['cover'])}</td><td>{r['variations']}</td>"
          f"<td>{'rapproché' if r['treated'] else '—'}</td></tr>")
    w(f"</table></div><p class='note'>Les blocs 26:103-109, 26:121-127… (sourate {ar('الشعراء')}) sont les récits des prophètes, construits sur le même "
      f"patron ; ceux de la sourate 55 ({ar('الرحمن')}) sont des suites de refrains.</p>")

    fe, sp = rc["frame_end"], rc["frame_end"]["by_sura_pair"]
    c = fe["counts"]
    w("<h3>Pourquoi la clôture change-t-elle ? La rime de la sourate</h3>")
    w(f"<p>La rime d'un verset est lue sur la forme écrite de son dernier mot : sa dernière lettre et la lettre qui la précède ({ar('و')} ou {ar('ي')}, {ar('ا')}, autre). "
      f"La rime d'une sourate est la rime la plus fréquente de ses versets, le verset testé mis à part ; elle couvre en médiane {pct(rc['sura_rhyme_share'])} "
      "des versets d'une sourate. Le test : deux versets de sourates différentes partagent leur cadre jusqu'au dernier mot. Ce mot est-il gardé ou changé ?</p>")
    w(svg.paired([("sourates de même rime", c["same"][0] / c["same"][1], sp["same_mean"]),
                  ("sourates de rimes différentes", c["diff"][0] / c["diff"][1], sp["diff_mean"])],
                 labels=("par paire de versets", "par couple de sourates")))
    w(f"<p>Le dernier mot change dans <b>{pct(c['diff'][0] / c['diff'][1])}</b> des paires quand les sourates riment différemment, contre "
      f"{pct(c['same'][0] / c['same'][1])} quand elles riment pareil ({num(c['same'][1] + c['diff'][1])} paires de versets ; permutation : "
      f"p = {fe['p']:.4f}). Compté une fois par couple de sourates, pour qu'une formule répétée ne pèse pas plusieurs fois : "
      f"{pct(sp['diff_mean'])} contre {pct(sp['same_mean'])} ({sp['pairs']} couples, p = {sp['p']:.4f}). {status('مثبت إحصائيا')}</p>")
    rh = rc["rhyme"]
    w(f"<p>Quand le mot change entre deux sourates de rimes différentes, chaque forme suit la rime de <i>sa</i> sourate dans "
      f"{rh['own']} cas, celle de l'autre dans {rh['swap']} ({rh['tie']} cas indécis). La rime n'explique pas tout : un tiers des clôtures changent "
      "aussi entre sourates de même rime, et c'est là que jouent les paradigmes de la section 6.</p>")
    w("<div class='scroll'><table><tr><th>Versets</th><th>Dernier mot</th><th></th></tr>")
    seen = set()
    for a, b, x, y in fe["examples"]:
        if (x, y) in seen:
            continue
        seen.add((x, y))
        w(f"<tr><td>{a} / {b}</td><td>{ar(x)}</td><td>{ar(y)}</td></tr>")
        if len(seen) >= 8:
            break
    w("</table></div>")
    d = rc.get("rhyme_dose")
    if d:
        w("<p><b>La rime et la place du changement.</b> Plus une sourate rime de façon régulière, plus la clôture l'emporte sur l'ouverture "
          f"(permutation : {pval(d['p'])}).</p><div class='scroll'><table><tr><th>Rime des sourates</th><th>Part des versets sur la rime dominante</th><th>Ferme</th><th>Ouvre</th><th>Milieu</th></tr>")
        for x in d["groups"]:
            w(f"<tr><td>{x['label']}</td><td>{pct(x['low'])} à {pct(x['high'])}</td><td>{pct(x['close'])}</td><td>{pct(x['open'])}</td><td>{pct(x['mid'])}</td></tr>")
        w("</table></div>")
    w(f"<p class='note'>Remarque : une partie de l'adaptation passe par la construction ({ar('إن الله … قدير')} / {ar('كان الله … قديرا')}) : la forme en "
      "ـا vient avec كان. Le texte décrit ici ce qui change ensemble ; il ne dit pas lequel des deux entraîne l'autre. Table : "
      "<span class='pill'>v2/sorties/recits_paralleles.csv</span>.</p>")


def _key(k) -> str:
    return k.replace("اسم:", "")


def _pause(w, pa) -> None:
    w("<h2 id='pause'>19. La pause est-elle une vraie frontière ?</h2>")
    w(f"<p>Le document pose que « {ar('المقطع هو البنية وهو وحدة التحليل')} ». Toute la méthode repose sur cette coupe, et elle n'avait jamais été testée. Deux mots pleins à la même distance dans un verset, "
      "avec ou sans pause entre eux : se retrouvent-ils ensemble ailleurs dans le Coran aussi souvent ? La référence est une <b>fausse coupure</b> : autant de coupures que le verset a de pauses, placées au hasard. "
      f"Mêmes versets, mêmes mots, mêmes distances ; seule change la place de la frontière ({num(pa['verses'])} versets d'au moins deux segments).</p>")
    rows = pa["by_distance"]
    w(svg.paired([(f"{x['d']} mot{'s' if x['d'] > 1 else ''}", x["cross"], x["cross_null"]) for x in rows],
                 pct=False, labels=("à travers une vraie pause", "à travers une fausse coupure")))
    w("<p class='note'>Association : log2 du nombre d'autres versets où les deux racines se retrouvent, rapporté à ce que leurs fréquences donnent. Plus c'est haut, plus le couple revient.</p>")
    w("<div class='scroll'><table><tr><th>Distance</th><th>Vraie pause</th><th>Fausse coupure</th><th>Sans coupure</th><th>Paires à travers une pause</th></tr>")
    for x in rows:
        w(f"<tr><td>{x['d']}</td><td>{x['cross']:.2f}</td><td>{x['cross_null']:.2f}</td><td>{x['inside']:.2f}</td><td>{num(x['n_cross'])}</td></tr>")
    w("</table></div>")
    a = rows[0]
    w(f"<p>À une distance d'un mot, l'association vaut {a['cross']:.2f} à travers une pause, {a['cross_null']:.2f} à travers une fausse coupure et {a['inside']:.2f} sans coupure : <b>franchir une pause la divise par deux</b>. "
      f"L'écart diminue avec la distance mais reste de même sens jusqu'à 6 mots (permutation sur toutes les distances : {pval(pa['p'])}). {status('مثبت إحصائيا')}</p>")
    sc = pa.get("scale")
    if not sc:
        return
    fr = {"la": "ne pas s'arrêter", "sala": "liaison préférable", "jaiz": "arrêt permis", "qala": "arrêt préférable", "lazim": "arrêt obligatoire", "fin de verset": "fin de verset"}
    sign = {"la": "لا", "sala": "صلى", "jaiz": "ج", "qala": "قلى", "lazim": "م", "fin de verset": "—"}
    rows_ = [r for r in sc["rows"] if r["mark"] != "sans signe"]
    by = {r["mark"]: r for r in rows_}
    w("<h3>Les signes ont-ils une force ? Non, mais la fin de verset en a une</h3>")
    w("<p>Les signes de pause forment une échelle dans le texte, du plus faible au plus fort. Chaque frontière est comparée à l'absence de tout signe, à la même distance.</p>")
    w(svg.hbars([{"label": fr[r["mark"]], "value": -r["effect"], "lo": -r["hi"], "hi": -r["lo"], "tip": f"{fr[r['mark']]} : {r['pairs']} paires"} for r in rows_], label_w=170, xmax=0.5))
    w("<p class='note'>Perte d'association par rapport à l'absence de signe (moyenne sur 1 à 6 mots de distance), avec son intervalle à 95 % (tirage des versets).</p>")
    w("<div class='scroll'><table><tr><th>Frontière</th><th>Signe</th><th>Paires</th><th>Perte</th></tr>")
    for r in rows_:
        w(f"<tr><td>{fr[r['mark']]}</td><td>{ar(sign[r['mark']])}</td><td>{num(r['pairs'])}</td><td>{-r['effect']:.2f} ({-r['hi']:.2f} à {-r['lo']:.2f})</td></tr>")
    w("</table></div>")
    w(f"<p><b>J'attendais une échelle ; il n'y en a pas.</b> {ar('صلى')}, {ar('ج')} et {ar('قلى')} coupent autant ({-by['sala']['effect']:.2f}, {-by['jaiz']['effect']:.2f}, {-by['qala']['effect']:.2f}), et même {ar('لا')}, qui demande de ne pas s'arrêter, coupe au moins autant. "
      f"Les signes marquent une <b>jointure</b> du texte, quelle que soit la consigne de lecture qu'ils portent. Seule la <b>fin de verset</b> forme un niveau au-dessus ({-by['fin de verset']['effect']:.2f}). "
      f"Pour la question ouverte D-01 (découpage strict ou souple), c'est un argument pour le découpage <b>souple</b> : {ar('صلى')} et {ar('ج')}, que le strict ignore, coupent autant que {ar('قلى')}. La décision reste celle de l'auteur. {status('مثبت إحصائيا')}</p>")
    m = sc["matched"]
    w("<h3>Que doit cet effet à la syntaxe ?</h3><p>Les pauses tombent souvent en fin de proposition. Pour m'en approcher sans grammaire, je compare des frontières suivies <b>du même mot écrit</b> (" + ar(" ، ".join(m[0]["top"][:4])) + "…), avec et sans signe.</p>")
    w(svg.paired([(f"{x['d']} mot{'s' if x['d'] > 1 else ''}", -x["raw"], -x["diff"]) for x in m], pct=False,
                 labels=("écart brut", "même mot écrit après la frontière")))
    w(f"<p>L'écart baisse nettement : de {-m[0]['raw']:.2f} à <b>{-m[0]['diff']:.2f}</b> à un mot de distance, de {-m[1]['raw']:.2f} à {-m[1]['diff']:.2f} à deux mots, et il n'est plus net à quatre mots ({m[3]['lo']:.2f} à {m[3]['hi']:.2f}). "
      f"<b>L'effet est donc réel surtout au contact</b> : deux mots voisins séparés par un signe restent bien moins liés que deux mots voisins non séparés, même devant le même mot. À plus grande distance, l'essentiel vient de la nature de la jointure. "
      f"Ce contrôle reste partiel : un même mot, {ar('و')} par exemple, peut relier deux mots ou deux propositions. Le choix du {ar('مقطع')} comme unité reçoit donc un appui, à cette échelle-là. {status('مثبت إحصائيا')}</p>")


def _ordre(w, o) -> None:
    c, tr = o["coordinated"], o["transitivity"]
    w("<h2 id='ordre'>15. Lois d'ordre et exclusions : ce que la machine ne fait pas</h2>")
    w("<p>Le document demande « في أي ترتيب ؟ » et cite la نظرية القيود : les liens « qui ne peuvent être qu'ainsi ». Jusqu'ici, je n'avais mesuré "
      "que ce qui arrive. Ici, je mesure l'<b>ordre</b> entre racines et ce qui <b>n'arrive jamais</b>.</p>")
    w("<h3>L'ordre dans « X و Y » : là où la grammaire laisse le choix</h3>")
    w(f"<p>Quand deux mots pleins sont reliés par {ar('و')}, la grammaire autorise les deux ordres. Si un ordre domine, ce n'est donc pas elle qui le décide. "
      f"Sur {c['n']} couples de racines vus au moins 4 fois ({num(c['tokens'])} occurrences, textes distincts), l'ordre majoritaire couvre "
      f"<b>{pct(c['mean_share'])}</b> des occurrences, contre {pct(c['mean_share_null'])} si chaque ordre avait une chance sur deux. "
      f"<b>{c['fixed']} couples sont strictement figés</b> ({c['expected_fixed']:.1f} attendus au hasard). {status('مثبت إحصائيا')}</p>")
    w(svg.paired(c["hist"], labels=("couples observés", "si chaque ordre avait une chance sur deux")))
    w("<p class='note'>Part de l'ordre majoritaire, couple par couple.</p>")
    w("<div class='scroll'><table><tr><th>Ordre majoritaire</th><th>Fois</th><th>Dans cet ordre</th><th>Exceptions</th></tr>")
    for r in c["pairs"][:16]:
        ex = " ; ".join(f"{s}:{a}" for _, _, s, a in r["exc"][:4]) or "aucune"
        w(f"<tr><td>{ar(_key(r['first']))} puis {ar(_key(r['second']))}</td><td>{r['n']}</td><td>{pct(r['share'])}</td><td>{ex}</td></tr>")
    w("</table></div>")
    wd, er = o["what_decides"], o["exc_rhyme"]
    w(f"<p><b>Qu'est-ce qui décide cet ordre ?</b> Pas la fréquence : le mot le plus fréquent passe d'abord dans {wd['more_frequent_first']} couples sur "
      f"{wd['n_freq']} (p = {wd['p_freq']:.2f}). Pas la longueur : le plus court passe d'abord dans {wd['shorter_first']} sur {wd['n_len']} (p = {wd['p_len']:.2f}). "
      f"Pas la rime pour les exceptions : sur {er['exc']} exceptions, {er['exc_final']} ferment le verset et {er['served']} seule sert la rime de la sourate "
      f"({ar('هارون و موسى')}, 20:70). Je m'attendais au contraire ; le cas de 20:70 est frappant mais isolé. L'ordre figé reste sans explication simple.</p>")
    w("<h3>Une hiérarchie presque sans cycle</h3>")
    w(f"<p>Dans tous les segments, {o['sig']} couples de racines sur {num(o['pairs'])} ont un ordre significatif. Ces ordres forment une <b>hiérarchie</b> : "
      f"sur {tr['triads']} triplets, {tr['cyclic']} seulement sont cycliques (A avant B, B avant C, C avant A), soit {pct(tr['cyclic_share'], 1)} contre "
      f"{pct(tr['null_cyclic_share'])} si les ordres étaient tirés au hasard. {status('مثبت إحصائيا')}</p>")
    w(f"<div class='cards'><div class='card'><b>Racines qui passent tôt</b>{ar(' ، '.join(_key(x) for x in tr['early'][:10]))}</div>"
      f"<div class='card'><b>Racines qui passent tard</b>{ar(' ، '.join(_key(x) for x in tr['late'][:10]))}</div></div>")
    w(f"<p>Une hiérarchie pourrait n'être que la place habituelle de chaque racine. Contrôle : je prédis l'ordre d'un couple à partir de la place de ses deux racines "
      f"dans les segments où elles ne se rencontrent pas. <b>{o['own_order']} couples ont un ordre que la place n'explique pas</b>, et pour {o['against_place']} d'entre eux, "
      "la place prédirait plutôt l'inverse. Une partie vient de la syntaxe (nom puis adjectif) ; le cas de la coordination, ci-dessus, n'en vient pas.</p>")
    w("<div class='scroll'><table><tr><th>Ordre</th><th>Fois</th><th>Observé</th><th>Prédit par la place</th></tr>")
    for r in o["own_top"][:10]:
        w(f"<tr><td>{ar(_key(r['first']))} puis {ar(_key(r['second']))}</td><td>{r['n']}</td><td>{pct(r['share'])}</td><td>{pct(r['pred'])}</td></tr>")
    w("</table></div>")
    ec, xc = o["exc_compared"], o["exc_cited"]
    w(f"<p><b>La tradition s'intéresse-t-elle aux exceptions ?</b> Je m'y attendais ; ce n'est pas le cas. Les versets qui brisent un ordre rigide sont cités aussi souvent ou moins "
      f"({pct(xc['exc_cited'] / xc['exc_n'])} contre {pct(xc['reg_cited'] / xc['reg_n'])}), et un verset d'exception est moins souvent mis en regard d'un verset régulier "
      f"({pct(ec['exc_hits'] / ec['exc_n'], 2)} des paires) que deux versets réguliers entre eux ({pct(ec['reg_hits'] / ec['reg_n'], 2)}).</p>")
    x = o["exclusions"]
    w("<h3>Les exclusions : ce qui n'arrive jamais alors que ça devrait</h3>")
    w(f"<p>Pour {x['roots']} racines fréquentes, je calcule combien de fois deux racines devraient se rencontrer dans un segment, <b>sourate par sourate</b> "
      "(une racine absente d'une sourate ne peut pas y exclure une autre). Une exclusion est un couple attendu au moins 5 fois et jamais rencontré. "
      f"{x['under']} couples se rencontrent nettement moins qu'attendu, dont {len(x['exclusions'])} jamais. Avec les mots mélangés à l'intérieur de chaque sourate, "
      f"la même méthode en trouve {x['false_under']} et {x['false_exclusions']}. {status('مثبت إحصائيا')}</p>")
    w("<div class='scroll'><table><tr><th>Racines</th><th>Rencontres attendues</th><th>Observées</th></tr>")
    for a, b, e, ob, q in x["exclusions"]:
        w(f"<tr><td>{ar(a)} et {ar(b)}</td><td>{e:.1f}</td><td>{ob}</td></tr>")
    iv = x.get("in_verses")
    if iv:
        w("</table></div>")
        w("<p>Ces racines s'évitent-elles aussi dans le verset ? Non : elles s'y rencontrent, de part et d'autre d'une pause.</p><div class='scroll'><table><tr><th>Racines</th><th>Même verset</th><th>Attendu</th><th>Segments voisins</th><th>Versets</th></tr>")
        for r in iv:
            w(f"<tr><td>{ar(r['a'])} et {ar(r['b'])}</td><td>{r['same_verse']}</td><td>{r['expected']:.1f}</td><td>{r['adjacent']}</td><td>{' ; '.join(r['refs'])}</td></tr>")
        tot, te = sum(r["same_verse"] for r in iv), sum(r["expected"] for r in iv)
        w(f"</table></div><p>{tot} rencontres dans le verset pour {te:.0f} attendues : l'évitement existe aussi à cette échelle, mais il n'est pas total. Ces couples ont été choisis parce qu'ils ne se rencontrent jamais dans un segment : que leurs rencontres soient toutes de part et d'autre d'une pause est donc en partie automatique. Le test général est en section 19.</p>")
        w("<p class='note'>Pourquoi ces couples ne se rencontrent pas reste à examiner, cas par cas. "
      "Tables : <span class='pill'>ordre_coordination.csv</span>, <span class='pill'>exclusions.csv</span>.</p>")


def _foncteur(w, f) -> None:
    from .foncteur import OPS_FR
    w("<h2 id='foncteur'>16. La transformation comme opérateur : l'idée finale du document</h2>")
    w(f"<p>La dernière page du document propose de relier le {ar('تحويل')} d'une forme à l'autre et la {ar('منطق إرتباط')} de chacune, avec {ar('زيادة')} et {ar('نقصان')}, "
      f"et une page plus haut cite la théorie des catégories. La section 8 mesurait la <i>force</i> du changement. "
      "Ici, je mesure sa <b>régularité</b> : une même transformation déplace-t-elle les compagnons de la même façon, quelle que soit la racine ?</p>")
    own = f["own"]
    w("<h3>Part générale, part propre à la racine</h3>")
    w("<p>Je coupe au hasard les segments de chaque racine en deux moitiés, ce qui donne deux estimations indépendantes de son déplacement. Si une racine se répète elle-même "
      "bien mieux qu'elle ne ressemble aux autres, son déplacement lui est propre. La mesure est faite sur les <b>حروف</b>, classe fermée commune à toutes les racines : "
      "c'est la seule comparaison équitable, car deux racines n'ont pas les mêmes compagnons pleins. Contrôle : un <b>monde où la transformation serait une pure règle</b>, "
      "construit en redistribuant les segments entre racines de chaque côté de la transformation.</p>")
    short = {"نكرة → معرفة": "indéf. → déf.", "مفرد → جمع (اسم)": "sing. → plur. (n.)", "ماض → مضارع": "passé → prés.",
             "مفرد → جمع (فعل)": "sing. → plur. (v.)", "غائب → مخاطب": "3e → 2e pers.", "فعل → اسم فاعل": "v. → participe",
             "وزن مجرد → مزيد": "simple → augm.", "فعل → مصدر": "v. → n. d'action"}
    w(svg.paired([(short.get(r["op"], r["op"]), r["common"], f["rule"][r["op"]]["common"]) for r in own],
                 width=900, labels=("part commune, dans le texte", "part commune, monde de la règle")))
    lo, hi = min(r["common"] for r in own), max(r["common"] for r in own)
    wmin = min(f["rule"][r["op"]]["common"] for r in own)
    w(f"<p>La part commune à toutes les racines va de <b>{pct(lo, 1)} à {pct(hi)}</b> ; dans le monde de la règle, elle ne descend jamais sous {pct(wmin)}. "
      f"Le déplacement est donc reproductible, mais pour l'essentiel <b>propre à chaque racine</b>. La méthode pouvait trouver le contraire : c'est ce que montre le contrôle. "
      f"Le document le pose en principe (« {ar('لكل مجال إستعمال للجذر المرجع منطقه الخاص')} ») ; voici une mesure. {status('مثبت إحصائيا')}</p>")
    w("<div class='scroll'><table><tr><th>Transformation</th><th>Racines</th><th>Répétition de soi</th><th>Ressemblance aux autres</th><th>Racines où soi l'emporte</th></tr>")
    for r in own:
        w(f"<tr><td>{OPS_FR.get(r['op'], r['op'])}</td><td>{r['roots']}</td><td>{r['within']:.2f}</td><td>{r['between']:.3f}</td><td>{r['wins']} / {r['roots']}</td></tr>")
    w("</table></div>")
    w("<h3>Reste-t-il un opérateur général ?</h3><p>Oui, petit, surtout pour l'inflexion. Régularité = cosinus moyen entre les déplacements de racines différentes ; "
      "contrôle : direction de chaque racine tirée à pile ou face. Compagnons que la transformation apporte (+) ou retire (−) d'une racine à l'autre :</p>")
    w("<div class='scroll'><table><tr><th>Transformation</th><th>Racines</th><th>Mots pleins</th><th>حروف</th><th>Signature</th></tr>")
    for r in f["ops"]:
        c, h = r["content"], r["harf"]
        sig = []
        for lab, part in (("+", h["brings"]), ("−", h["removes"]), ("+", c["brings"]), ("−", c["removes"])):
            if part:
                sig.append(f"{lab} {ar(' ، '.join(_key(x[0]) for x in part[:5]))}")
        w(f"<tr><td>{OPS_FR.get(r['op'], r['op'])}</td><td>{r['roots']}</td><td>{c['regularity']:.4f} (p = {c['p']:.3f})</td><td>{h['regularity']:.4f} (p = {h['p']:.3f})</td>"
          f"<td>{' '.join(sig) or '—'}</td></tr>")
    w("</table></div>")
    pg = min(r["content"]["p_gain"] for r in f["ops"])
    pl = next(r for r in f["ops"] if r["op"] == "مفرد → جمع (اسم)")
    w(f"<p>L'inflexion verbale (temps, personne, nombre) et le passage au participe ont une direction commune. Le passage au <b>وزن augmenté</b>, au <b>nom d'action</b> et au "
      f"<b>pluriel des noms</b> n'en ont pas sur les mots pleins, malgré {pl['roots']} racines pour le dernier. Apprendre l'opérateur sur d'autres racines ne prédit pas mieux les mots pleins "
      f"d'une racine qu'un opérateur de direction aléatoire (meilleur p = {pg:.2f}) : un opérateur général existe, mais il ne permet pas de deviner les compagnons.</p>")
    cp, z = f["composition"], f["ziyada"]
    w("<h3>Deux tests qui échouent</h3><ul>"
      f"<li><b>Composition.</b> Sur {cp['n']} racines, le double changement (passé 3MS → présent 3MP) est comparé à la somme de deux opérateurs appris sur d'<i>autres</i> racines "
      f"(sinon l'égalité serait automatique). Le cosinus de la somme est {cp['cos_sum']:.2f}, mais le pluriel seul donne déjà {cp['cos_b']:.2f} : le passé n'ajoute rien. "
      "La composition n'est pas démontrée.</li>"
      f"<li><b>{ar('زيادة المبنى')}.</b> Ajouter des lettres élargit-il ou rétrécit-il le champ de compagnons (à nombre de segments égal) ? Même base : {z['même base']['wider']} racines "
      f"s'élargissent, {z['même base']['narrower']} rétrécissent. Autre base : {z['autre base']['wider']} contre {z['autre base']['narrower']} (p = {z['autre base']['p']:.2f}). Aucun effet.</li></ul>")


def _cloture(w, k) -> None:
    e = k["eval"]
    w("<h2 id='decide'>17. Qu'est-ce qui décide le dernier mot d'un verset ?</h2>")
    w(f"<p>La clôture est le lieu de transformation (section 13). Reste à savoir ce qui la décide. Je prends les {num(k['in_classes'])} versets distincts dont le dernier mot est récurrent "
      f"({k['classes']} mots possibles) et je demande à un modèle simple de le deviner, à partir de trois sources : la <b>rime</b> de la sourate, le <b>cadre</b> (l'unité juste avant) et le "
      "<b>corps</b> du verset (ses racines, loin de la clôture). Le modèle apprend sur certaines sourates et prédit sur les autres : ce qui compte voyage d'une sourate à l'autre. "
      "Le document compare cette idée à la prédiction du mot suivant, « pas seulement le mot juste après, mais ce qui lui est lié ».</p>")
    b = e["bits"]
    base = e["base"]
    lab = {("rhyme",): "rime de la sourate", ("body",): "corps du verset", ("frame",): "unité juste avant", ("frame", "rhyme"): "unité + rime",
           ("body", "frame"): "unité + corps", ("body", "frame", "rhyme"): "les trois"}
    w(svg.hbars([{"label": lab[x], "value": b[x] - base, "tip": f"{lab[x]} : {b[x] - base:.2f} bit ; devine juste {pct(e['top1'][x])}"} for x in lab],
                label_w=170, xmax=3.0))
    full = ("body", "frame", "rhyme")
    w(f"<p class='note'>Bits gagnés sur les {-base:.2f} bits à deviner avec les seules fréquences.</p>")
    w(f"<p>Avec les seules fréquences, le modèle trouve le mot du premier coup dans {pct(e['top1'][()])} des cas ; avec les trois sources, dans <b>{pct(e['top1'][full])}</b>. "
      f"L'unité juste avant apporte l'essentiel ({b[('frame',)] - base:.2f} bits), le corps {b[('body',)] - base:.2f}, la rime {b[('rhyme',)] - base:.2f}. "
      f"Il reste <b>{-b[full]:.1f} bits</b> que ces trois sources n'expliquent pas. {status('مثبت إحصائيا')}</p>")
    ec = k["echo"]
    w(f"<p><b>Le corps annonce la clôture, modestement.</b> Quand j'échange les corps entre versets d'une même sourate, en gardant la rime et le cadre, le score tombe de {b[full]:.2f} à "
      f"{e['null_body']:.2f} bits (p = {e['p_body']:.3f}, plus petite valeur possible avec ce nombre de tirages). La corrélation à longue distance existe donc à l'intérieur de la sourate. "
      f"<b>L'écho :</b> la racine de la clôture se trouve déjà dans le corps du verset dans {pct(ec['obs'], 1)} des cas, contre {pct(ec['null'], 1)} si les clôtures sont échangées "
      f"dans la sourate (p = {ec['p']:.3f}).</p>")
    w("<h3>Les signatures : racines du corps qui distinguent chaque clôture</h3><p>Comparaison faite à l'intérieur des sourates où la clôture se trouve, avec correction pour tests multiples. "
      "Des listes, sans commentaire.</p><div class='scroll'><table><tr><th>Clôture</th><th>Versets</th><th>Racines du corps (observé / attendu)</th></tr>")
    for s in k["signatures"][:16]:
        w(f"<tr><td>{ar(s['closing'])}</td><td>{s['n']}</td><td>" + " ، ".join(f"{ar(_key(x['root']))} {x['obs']} / {x['expected']}" for x in s["roots"][:6]) + "</td></tr>")
    w("</table></div><p class='note'>Table complète : <span class='pill'>cloture_signatures.csv</span>.</p>")
    d = k.get("decompose")
    if d:
        order = ["fréquences", "sourate", "1 unité avant", "2 unités avant", "3 unités avant"]
        lab = {"fréquences": "fréquences seules", "sourate": "+ la sourate", "1 unité avant": "+ 1 unité avant", "2 unités avant": "+ 2 unités avant", "3 unités avant": "+ 3 unités avant"}
        w("<h3>Ce qui reste, à l'intérieur du Coran</h3>")
        w(f"<p>Le calcul ci-dessus apprend sur d'<i>autres</i> sourates. Ici, chaque verset est deviné à partir de <i>tous les autres</i> versets du Coran, sans lui-même : c'est ce que le texte dit de lui-même. "
          f"Sur les {num(d['verses'])} versets à clôture récurrente ({d['classes']} mots possibles) :</p>")
        w(svg.hbars([{"label": lab[x], "value": -d["bits"][x], "chance": -d["null"][x], "tip": f"{lab[x]} : {-d['bits'][x]:.2f} bits restants"} for x in order],
                    label_w=170, xmax=10.0, chance_label="même calcul, clôtures échangées dans la sourate"))
        w(f"<p>Bits restants à deviner : de {-d['bits']['fréquences']:.2f} à <b>{-d['bits']['3 unités avant']:.2f}</b>. L'essentiel vient de la première unité avant ; la troisième n'ajoute presque rien. "
          f"<b>La sourate seule n'apporte rien.</b> Avec ces trois unités, le dernier mot est prévu avec au moins une chance sur deux dans <b>{pct(d['determined'])}</b> des versets ; il reste presque imprévisible (moins de 2 %) dans {pct(d['open'])}. "
          f"Quand les clôtures sont échangées dans la sourate, ces unités n'apportent plus rien. Le chiffre de {-b[full]:.1f} bits donné plus haut mesure ce qui voyage d'une sourate à l'autre ; celui-ci inclut les formules de la même sourate. {status('مثبت إحصائيا')}</p>")
    rl = k.get("root_laws")
    if rl:
        w("<h3>La loi de clôture de chaque racine</h3>")
        w(f"<p>Les versets qui ont une racine dans leur corps ferment-ils sur moins de mots différents que des versets tirés au hasard dans les mêmes sourates ? "
          f"Sur {rl['roots']} racines, <b>{rl['tighter']} ont une clôture nettement plus resserrée, et {rl['looser']} plus dispersée</b> (correction pour tests multiples). {status('مثبت إحصائيا')}</p>")
        top = rl["table"][:12]
        w(svg.hbars([{"label": x["root"], "value": x["gain"], "tip": f"{x['root']} : {x['verses']} versets ; " + " ، ".join(f"{a} {n}" for a, n in x["top"])} for x in top],
                    label_w=70, xmax=1.5))
        w("<p class='note'>Bits de moins que des versets tirés au hasard dans les mêmes sourates.</p>")
        w("<div class='scroll'><table><tr><th>Racine dans le corps</th><th>Versets</th><th>Clôtures les plus fréquentes (fois)</th></tr>")
        for x in top:
            w(f"<tr><td>{ar(x['root'])}</td><td>{x['verses']}</td><td dir='rtl'>" + " ، ".join(f"{ar(a)} ({n})" for a, n in x["top"]) + "</td></tr>")
        w("</table></div><p class='note'>Des listes, sans commentaire. Table complète : <span class='pill'>lois_cloture_racines.csv</span>.</p>")
        wf = k.get("without_formulas")
        if wf:
            w("<h3>Que reste-t-il de ces lois sans les formules répétées ?</h3>")
            w(f"<p>Je ne garde qu'un verset par groupe de versets parallèles (reliés par une suite commune), puis je refais le test.</p>")
            w(svg.hbars([{"label": "tous les versets distincts", "value": rl["tighter"] / rl["roots"], "tip": f"{rl['tighter']} racines sur {rl['roots']}"}] +
                        [{"label": f"sans suite commune de {x['run']} formes", "value": x["tighter"] / x["roots"], "tip": f"{x['tighter']} racines sur {x['roots']} ; {x['verses']} versets"} for x in wf],
                        pct=True, label_w=240, xmax=0.5))
            w("<p class='note'>Part des racines dont la clôture est nettement plus resserrée qu'au hasard.</p>")
            detail = " ; ".join(f"suite de {x['run']} formes : {x['tighter']} sur {x['roots']}" for x in wf)
            w(f"<p><b>Ces lois sont surtout portées par la répétition</b> : {rl['tighter']} racines sur {rl['roots']} au départ ; {detail}. Aucune racine n'a jamais une clôture plus dispersée. "
              f"Le test perd de la puissance à mesure qu'il perd des versets, mais l'effet médian baisse lui aussi. Ce résultat rejoint le document, qui fait du {ar('التكرار')} la catégorie première : ce qui ressemble à une règle de la racine passe par la formule répétée. {status('مثبت إحصائيا')}</p>")
        op = k.get("open")
        if op:
            fn = {"length": ("unités par verset", 1), "closing_freq": ("fréquence du mot de clôture", 1), "prev_freq": ("fréquence de l'unité d'avant", 1),
                  "on_rhyme": ("suit la rime de la sourate", 100), "echo": ("racine de la clôture déjà dans le corps", 100), "parallel": ("a un parallèle (suite de 4 formes)", 100)}
            w("<h3>Les clôtures que rien ne prévoit</h3>")
            w(f"<p>Parmi ces versets, {op['n_free']} ont une clôture presque imprévisible à partir des unités d'avant (moins de 2 %) et {op['n_told']} une clôture prévue (au moins une chance sur deux). En quoi diffèrent-ils ?</p>"
              "<div class='scroll'><table><tr><th>Trait</th><th>Imprévisible</th><th>Prévue</th><th>q</th></tr>")
            for x in op["features"]:
                nm, m_ = fn[x["feature"]]
                u_ = " %" if m_ == 100 else ""
                w(f"<tr><td>{nm}</td><td>{x['free'] * m_:.1f}{u_}</td><td>{x['told'] * m_:.1f}{u_}</td><td>{x['q']:.3f}</td></tr>")
            w("</table></div>")
            top_ = op["suras"][:5]
            low_ = op["suras"][-3:]
            w(f"<p>Ces versets <b>ne forment pas de passages</b> : après un verset imprévisible, le suivant l'est dans {pct(op['after_free'])} des cas, autant que si les versets étaient mélangés dans leur sourate ({pct(op['after_free_null'])} ; p = {op['p_gather']:.2f}). "
              "En revanche, la sourate compte : part de ces versets, de "
              + " ; ".join(f"sourate {x['sura']} : {pct(x['free'])}" for x in top_) + " à " + " ; ".join(f"sourate {x['sura']} : {pct(x['free'])}" for x in low_) + ".</p>")
        tw = k.get("two_ways")
        if tw:
            tv, ts, rr, bo = tw["told_vs_not"], tw["told_vs_not_share"], tw["rare_vs_common"], tw["both"]
            w("<h3>Deux façons de régler la clôture : la formule ou la rime</h3>")
            w(f"<p>Le tableau montre que les clôtures imprévisibles suivent <i>davantage</i> la rime. Comme une sourate qui rime beaucoup et a peu de formules suffirait à produire cet effet, le test est fait <b>à l'intérieur de chaque sourate</b>, sur les {num(tv['n'])} versets à clôture récurrente. "
              f"Les versets dont la clôture est prévue par les unités d'avant suivent la rime dans {pct(tv['told'])} des cas, les autres dans {pct(tv['not_told'])} : écart de <b>{100 * tv['diff']:+.0f} points</b> à sourate égale (permutation : {pval(tv['p'])}). "
              f"Avec une mesure qui ne suppose aucune rime dominante (part des autres versets de la sourate ayant la même rime) : {pct(ts['told'])} contre {pct(ts['not_told'])}, écart de {100 * ts['diff']:+.0f} points ({pval(ts['p'])}). "
              f"La formule et la rime se complètent. {status('مثبت إحصائيا')}</p>")
            w(svg.hbars([{"label": "rime seule", "value": bo["rhyme_only"]}, {"label": "formule et rime", "value": bo["told_rhyme"]},
                         {"label": "formule seule", "value": bo["told_only"]}, {"label": "ni l'une ni l'autre", "value": bo["neither"], "role": "s0"}], pct=True, label_w=170, xmax=0.75))
            w(f"<p class='note'>Sur les {num(tw['verses'])} versets distincts. « Formule » : clôture récurrente prévue par les unités d'avant avec au moins une chance sur deux. Un verset à clôture rare ne peut pas compter comme « formule » ici.</p>")
            freq_ = " ; ".join(f"{x['label']} : {pct(x['rate'])}" for x in tw["by_frequency"])
            w(f"<p>Ces deux façons n'épuisent pas tout : {pct(bo['neither'])} des versets n'ont ni l'une ni l'autre. Et l'idée simple « plus le mot est rare, plus il suit la rime » ne se vérifie pas : le lien avec la fréquence du mot n'est pas régulier ({freq_}). "
              f"À l'échelle des sourates, il n'y a pas non plus de compensation : une sourate qui a plus de formules n'a pas moins de rime (ρ = {tw['rho']:.2f}, p = {tw['p_rho']:.2f}). Le lien vaut verset par verset, dans une même sourate.</p>")
        sm = k.get("sura_map")
        if sm:
            big = sm["suras"]
            ext = sorted(big, key=lambda x: x["recurrent"])
            show = {x["sura"] for x in ext[:3] + ext[-3:]}
            w("<h3>Carte des sourates : clôture récurrente ou clôture unique</h3>")
            w(svg.scatter([{"x": x["length"], "y": x["recurrent"], "label": str(x["sura"]), "show": x["sura"] in show,
                            "tip": f"Sourate {x['sura']} : {x['verses']} versets, {x['length']:.1f} unités par verset, {pct(x['recurrent'])} à clôture récurrente"} for x in big],
                          xlab="Unités par verset (moyenne)", ylab="Versets à clôture récurrente", height=340))
            w(f"<p>Plus les versets d'une sourate sont longs, plus ils ferment sur un mot récurrent (ρ = {sm['rho']:.2f}, p = {sm['p']:.4f}, {len(big)} sourates d'au moins 20 versets). "
              "Deux régimes de clôture se dessinent : les longs versets ferment sur des mots qui reviennent, les versets courts sur des mots presque uniques. Le numéro est celui de la sourate.</p>")


def _identite(w, i) -> None:
    w("<h2 id='identite'>18. Identité formelle et identité narrative</h2>")
    w("<p>Le document décrit d'abord l'identité de la racine (ses formes réalisées), puis son « هوية سردية » (ses associations). Vont-elles ensemble ? Pour "
      f"{i['roots']} racines, je compare deux tableaux de distances (test de Mantel, étiquettes des racines permutées) : profil de formes contre profil de compagnons pleins.</p>")
    a, pa, v, n = i["all"], i["all_partial"], i["verbal"], i["nominal"]
    linked = pa["p"] < 0.05
    w(f"<p>{'Le lien est <b>réel mais minuscule</b>' if linked else '<b>Aucun lien établi</b>'} : r = {pa['r']:.3f} (p = {pa['p']:.3f}, écart de fréquence retiré) ; à l'intérieur des racines surtout nominales, r = {n['r']:.3f} "
      f"(p = {n['p']:.3f}, {n['n']} racines) ; surtout verbales, r = {v['r']:.3f} (p = {v['p']:.3f}, {v['n']} racines). Deux racines de formes semblables n'ont presque pas plus de compagnons "
      f"communs que deux autres. Le document le note sur un cas ({ar('قوم')} et {ar('قوما')}, proches en forme, disjoints en usage) ; cela vaut pour l'ensemble. "
      + (f"{status('ملاحظ')} pour la force du lien" if linked else "") + "</p>")
    fb = i["forms_breadth"]
    w(f"<p>Le nombre de formes réalisées ne dit rien non plus de la largeur du champ, fréquence retirée (r = {fb['r']:.2f}, p = {fb['p']:.2f}).</p>")
    w("<h3>Les lettres portent-elles quelque chose ?</h3>")
    w(svg.hbars([{"label": l["relation"], "value": l["similarity"], "chance": l["null"], "tip": f"{l['pairs']} couples ; p = {l['p']:.2f}"} for l in i["letters"]],
                label_w=230, xmax=0.12, chance_label="mêmes couples, racines permutées"))
    ls = {l["relation"]: l for l in i["letters"]}
    w(f"<p>Exploration hors du document : deux racines qui partagent des lettres ont-elles des compagnons plus proches (le الاشتقاق الكبير de la tradition) ? Non : mêmes lettres dans un autre ordre, "
      f"p = {ls['mêmes lettres, autre ordre']['p']:.2f} ; deux lettres à la même place, p = {ls['deux lettres à la même place']['p']:.2f}.</p>")


def _choix(w, c) -> None:
    w("<h2 id='choix'>20. Les choix de la machine : obligations et interdits de formes</h2>")
    w(f"<p>Le document écrit que la machine « choisit » : « {ar('هذه الصيغ فقط مضارعة')} … {ar('هذه الكلمة بالضرورة في المفرد وتلك في الجمع')} ». C'est le niveau 0 de la méthode, où les catégories du {ar('الصرف')} sont permises. "
      "Pour chaque racine, je compare chaque valeur d'une dimension (temps, voix, personne, nombre, défini) à ce que font les mêmes parties du discours <b>dans les mêmes sourates</b>. "
      "Seules les dimensions ouvertes à tout verbe ou à tout nom sont gardées : que <span class='ar'>الله</span> ne soit jamais un verbe relève du lexique, pas d'un choix. "
      f"De même, les noms propres, les adverbes de lieu et de temps et les interrogatifs ({ar('آدم')}, {ar('عند')}, {ar('فوق')}, {ar('حيث')}, {ar('كيف')}) sont écartés du nombre et de ال : dire qu'ils ne le prennent jamais ne ferait que répéter ce qu'ils sont. "
      "Un <b>interdit</b> est une valeur attendue au moins 5 fois et jamais vue ; une <b>obligation</b> est une valeur qui couvre au moins 90 % des occurrences alors que le taux habituel est sous 70 %.</p>")
    ct = c["control"]
    mx = max(x["sig"] for x in ct)
    w("<div class='scroll'><table><tr><th></th><th>Écarts significatifs</th><th>Interdits</th><th>Obligations</th></tr>"
      f"<tr><td><b>Texte</b> ({num(c['tests'])} tests, {c['roots']} racines)</td><td>{num(c['sig'])}</td><td>{len(c['forbidden'])}</td><td>{len(c['obliged'])}</td></tr>"
      f"<tr><td>Racines redistribuées dans chaque sourate ({len(ct)} tirages)</td><td>{mx} au plus</td><td>{max(x['forbidden'] for x in ct)}</td><td>{max(x['obliged'] for x in ct)}</td></tr>")
    for t in c["thin"]:
        w(f"<tr><td>Sans suite commune de {t['run']} formes ({num(t['verses'])} versets)</td><td>{num(t['sig'])}</td><td>{t['forbidden']}</td><td>{t['obliged']}</td></tr>")
    w("</table></div>")
    fr = {"PERF": "accompli", "IMPF": "inachevé", "IMPV": "impératif", "passif": "passif", "actif": "actif", "1": "1re personne", "2": "2e personne", "3": "3e personne", "S": "singulier", "D": "duel", "P": "pluriel", "défini": "défini (ال)", "sans ال": "sans ال"}
    stable = {x["dim"]: x for x in c["stable"]}
    t4 = c["thin"][-1]
    w(f"<p><b>Contrairement aux lois de clôture (section 17), ces choix survivent sans les formules</b> : sans suites communes de {t4['run']} formes, il reste {t4['forbidden']} interdits et {t4['obliged']} obligations, là où il ne restait aucune loi de clôture. {status('مثبت إحصائيا')}</p>")
    w("<h3>Une préférence qui se répète d'un groupe de sourates à l'autre</h3>")
    lab = {"temps": "temps", "voix": "voix", "personne": "personne", "nombre": "nombre", "défini": "défini"}
    w(svg.paired([(lab[k], stable[k]["r"], stable[k]["null"]) for k in ("temps", "voix", "personne", "nombre", "défini")], pct=False,
                 labels=("corrélation entre deux groupes de sourates", "mêmes racines, étiquettes permutées")))
    lo = min(x["r"] for x in c["stable"])
    hi = max(x["r"] for x in c["stable"])
    w(f"<p>Les sourates sont coupées au hasard en deux groupes (20 coupes). L'écart d'une racine au taux habituel dans un groupe prédit celui de l'autre groupe : <b>r = {lo:.2f} à {hi:.2f}</b>, contre environ 0 quand les racines sont permutées. "
      "Une racine garde ses préférences de forme où qu'elle se trouve. C'est le résultat le plus stable de ce rapport sur l'identité de la racine. " + status("مثبت إحصائيا") + "</p>")
    def table(rows, title, cols):
        w(f"<h3>{title}</h3><div class='scroll'><table><tr>" + "".join(f"<th>{x}</th>" for x in cols) + "</tr>")
        for x in rows:
            yield x
        w("</table></div>")
    verbs = [x for x in c["forbidden"] if x["dim"] in ("temps", "voix", "personne")][:10]
    for x in table(verbs, "Interdits, verbes", ("Racine", "Jamais", "Occurrences", "Attendu")):
        w(f"<tr><td>{ar(x['root'])}</td><td>{fr[x['value']]}</td><td>{x['n']}</td><td>{x['exp']:.0f}</td></tr>")
    noun = [x for x in c["forbidden"] if x["dim"] in ("nombre", "défini")][:10]
    for x in table(noun, "Interdits, noms", ("Racine", "Jamais", "Occurrences", "Attendu")):
        w(f"<tr><td>{ar(x['root'])}</td><td>{fr[x['value']]}</td><td>{x['n']}</td><td>{x['exp']:.0f}</td></tr>")
    ob = [x for x in c["obliged"] if x["share"] >= 0.9][:14]
    for x in table(ob, "Obligations", ("Racine", "Presque toujours", "Occurrences", "Part", "Taux habituel")):
        w(f"<tr><td>{ar(x['root'])}</td><td>{fr[x['value']]}</td><td>{x['n']}</td><td>{pct(x['share'])}</td><td>{pct(x['usual'])}</td></tr>")
    tc = c["tense_companions"]
    st = c["sample_tenses"]
    w(f"<h3>Choix de forme et compagnons</h3><p>Deux racines aux mêmes compagnons prennent-elles les mêmes temps ? Non : sur {tc['verbs']} verbes, r = {tc['r']:.2f} (p = {tc['p']:.2f}). J'imaginais des paires se partageant les temps, comme {ar('جاء')} et {ar('أتى')} : "
      f"{ar('جاء')} n'a que l'accompli ({st['جيأ'].get('PERF', 0)} fois), mais {ar('أتى')} a les trois ({st['أتي'].get('PERF', 0)}, {st['أتي'].get('IMPF', 0)}, {st['أتي'].get('IMPV', 0)}) : ce n'est pas un partage. Le choix de forme et le champ d'association sont deux choses séparées, comme en section 18.</p>")
    w(f"<p class='note'>Limites : ces mesures ne disent pas si un choix vient de la langue ou du texte, et beaucoup relèvent sans doute du lexique de l'arabe ; l'étude reste dans le Coran et ne peut pas les séparer. Un mot marqué une seule fois comme nom propre, adverbe ou interrogatif est écarté partout : c'est prudent, mais cela retire aussi des mots comme {ar('يوم')}. L'annotation grammaticale du corpus est citée comme source (niveau 0). "
      "Table : <span class='pill'>choix_formes.csv</span>.</p>")


def _bilan(w, r) -> None:
    o, f, k, i = r["ordre"], r["foncteur"], r["cloture"], r["identite"]
    c, e = o["coordinated"], k["eval"]
    lo, hi = min(x["common"] for x in f["own"]), max(x["common"] for x in f["own"])
    full = ("body", "frame", "rhyme")
    w("<h2 id='bilan'>21. Bilan : ce qui tient, ce qui tombe</h2>")
    w("<p>Les trois colonnes sont à lire ensemble : les hypothèses rejetées sont des résultats au même titre que les autres, et plusieurs étaient les miennes.</p>")
    w("<div class='scroll'><table><tr><th>Idée testée</th><th>Mesure</th><th>Verdict</th></tr>")
    rows = [
        ("L'ordre de « X و Y » est figé alors que la grammaire laisse le choix", f"{c['fixed']} couples figés sur {c['n']} ({c['expected_fixed']:.1f} attendus)", "tient"),
        ("Les ordres entre racines forment une hiérarchie", f"{pct(o['transitivity']['cyclic_share'], 1)} de cycles ({pct(o['transitivity']['null_cyclic_share'])} au hasard)", "tient"),
        ("Une transformation de la forme est surtout propre à la racine", f"part commune {pct(lo, 1)} à {pct(hi)}", "tient"),
        ("Certains couples fréquents ne se rencontrent jamais", f"{len(o['exclusions']['exclusions'])} exclusions, 0 dans le contrôle", "tient"),
        ("Une racine garde ses préférences de forme d'un groupe de sourates à l'autre", f"r = {min(x['r'] for x in r['choix']['stable']):.2f} à {max(x['r'] for x in r['choix']['stable']):.2f}", "tient"),
        ("Une racine a des interdits et des obligations de forme, même sans formules", f"{len(r['choix']['forbidden'])} et {len(r['choix']['obliged'])} ; {r['choix']['thin'][-1]['forbidden']} et {r['choix']['thin'][-1]['obliged']} sans parallèles", "tient"),
        ("La pause délimite les associations (le مقطع est une vraie unité)", f"{r['pause']['by_distance'][0]['cross']:.2f} contre {r['pause']['by_distance'][0]['cross_null']:.2f} à un mot de distance", "tient"),
        ("La clôture dépend de l'unité juste avant", f"+{e['bits'][('frame',)] - e['base']:.2f} bits", "tient"),
        ("La racine de la clôture revient du corps du verset", f"{pct(k['echo']['obs'], 1)} contre {pct(k['echo']['null'], 1)}", "tient"),
        ("Le corps du verset annonce la clôture", f"+{e['bits'][('body',)] - e['base']:.2f} bit", "modeste"),
        ("Formule et rime se complètent, verset par verset, dans une même sourate", f"{pct(k['two_ways']['told_vs_not']['told'])} contre {pct(k['two_ways']['told_vs_not']['not_told'])} sur la rime", "tient"),
        ("Les clôtures imprévisibles forment des passages", f"p = {k['open']['p_gather']:.2f}", "rejetée"),
        ("Des racines aux mêmes compagnons prennent les mêmes temps", f"r = {r['choix']['tense_companions']['r']:.2f}", "rejetée"),
        ("Une sourate à formules a moins de rime", f"ρ = {k['two_ways']['rho']:.2f}", "rejetée"),
        ("Les signes de pause coupent selon leur force", "صلى، ج، قلى coupent autant, لا aussi", "rejetée"),
        ("Chaque racine a sa loi de clôture, hors formules répétées", f"{k['root_laws']['tighter']} racines, {k['without_formulas'][-1]['tighter']} sans les parallèles", "rejetée"),
        ("La rime décide la clôture", f"+{e['bits'][('rhyme',)] - e['base']:.2f} bit ; {pct(r['recits']['frame_end']['by_sura_pair']['diff_mean'])} contre {pct(r['recits']['frame_end']['by_sura_pair']['same_mean'])} (section 14)", "modeste"),
        ("Il existe un opérateur général pour l'inflexion", "petit, ne prédit pas les mots pleins", "modeste"),
        ("Identité formelle et identité narrative vont ensemble", f"r = {i['all_partial']['r']:.3f}, p = {i['all_partial']['p']:.2f}", "modeste" if i["all_partial"]["p"] < 0.05 else "rejetée"),
        ("Le mot le plus fréquent ou le plus court passe d'abord", f"p = {o['what_decides']['p_freq']:.2f} et {o['what_decides']['p_len']:.2f}", "rejetée"),
        ("Les exceptions d'ordre servent la rime", f"{o['exc_rhyme']['served']} cas sur {o['exc_rhyme']['exc']}", "rejetée"),
        ("La tradition s'attache aux exceptions d'ordre", "moins citées, moins comparées", "rejetée"),
        ("Les opérateurs se composent par addition", "le pluriel seul fait aussi bien", "rejetée"),
        ("Ajouter des lettres change la largeur du champ (زيادة المبنى)", "aucun effet", "rejetée"),
        ("Partager des lettres rapproche les compagnons", "aucun effet", "rejetée"),
        ("Plus de formes réalisées, champ plus large", f"p = {i['forms_breadth']['p']:.2f}", "rejetée"),
    ]
    for a, b, v in rows:
        cls = " st-ok" if v == "tient" else ""
        w(f"<tr><td>{a}</td><td>{b}</td><td><span class='status{cls}'>{v}</span></td></tr>")
    w("</table></div>")
    w("<h3>L'image d'ensemble</h3><p>La « machine » du document apparaît à deux étages. Un étage <b>général</b>, très rigide : un ordre presque sans cycle, des couples figés, des exclusions, "
      "un lieu de transformation (la clôture), une dépendance forte au voisin immédiat. Un étage <b>propre à chaque racine</b>, qui porte l'essentiel de ce que fait une transformation de la forme, "
      "et que ni la forme, ni la fréquence, ni les lettres ne laissent deviner. "
      f"Ce que la grammaire peut décrire tient surtout au premier étage, et encore : l'ordre figé de « X و Y » lui échappe. Pour la clôture, il reste {-e['bits'][full]:.1f} bits sur {-e['base']:.1f} de ce qui voyage d'une sourate à l'autre, et {-k['decompose']['bits']['3 unités avant']:.1f} quand tout le Coran est connu.</p>"
      "<p>Ce bilan dit ce que fait le texte, comparé à lui-même. Il ne dit pas ce qui n'appartiendrait qu'à lui.</p>")


def build(res: dict, path: Path) -> None:
    ch, yq, ru, va = res["check"], res["yaqdir"], res["roots_usage"], res["variations"]
    fi, mc, pz, hu, cl = res["fields"], res["morphctx"], res["polarity"], res["huruf"], res["close"]
    H = []
    w = H.append
    w(f"<!doctype html><html lang='fr'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
      f"<title>Coran++ v2 — résultats</title><style>{CSS}</style></head><body><main>")
    w("<p class='sub'>Coran++ · قواعد انتظام الجذر في القرآن · reconstruction v2</p>")
    w("<h1>Ce que le texte fait, mesuré : corrélations et transformations</h1>")
    w(f"<p class='sub'>Lotfi Zerga (auteur de la méthode) · calcul du {res['journal']['date']} · code {res['journal']['code']} · graine {res['journal']['seed']} · lecture Hafs (Tanzil), annotation du Quranic Arabic Corpus</p>")

    # --- synthèse -------------------------------------------------------------------
    w("<h2>Synthèse</h2><div class='cards'>")
    y = yq["souple"]
    w(f"<div class='card'><b>1. La méthode retrouve l'analyse faite à la main</b>Les 12 segments de {ar('يقدر')} se rangent en "
      f"<b>9 + 2 + 1</b> (formule {ar('يبسط الرزق لمن يشاء … ويقدر')}, les deux {ar('النحل')}, {ar('البلد')} isolé), sous les trois découpages, "
      f"sans aucun seuil réglé à la main : le lien entre deux segments est tiré du hasard. L'ancienne règle donnait 11 + 1.</div>")
    wr = res.get("windows")
    close = ""
    if wr:
        po = {p["label"]: p for p in wr["positions"]}
        close = (f" Mesuré sans découpage (fenêtres libres), {pct(po['clôture']['obs'])} des changements ferment un segment.")
        if wr.get("chunks"):
            ck_ = wr["chunks"]
            close += (f" Par rapport au même texte coupé arbitrairement : fermeture {100 * ck_['d_close']:+.0f} points, "
                      f"ouverture {100 * ck_['d_open']:+.0f}.")
    w(f"<div class='card'><b>2. Le milieu tient, la clôture varie</b>Dans {num(va['minimal_pairs'])} paires de segments presque identiques, "
      f"<b>{pct(va['last_share'])}</b> des changements touchent le dernier élément du segment (hasard : {pct(va['last_base'])}).{close} "
      f"L'ordre ne change presque jamais : {va['ops'].get('O3', 0)} inversions sur {num(sum(va['ops'].values()))} opérations. {status('مثبت إحصائيا')}</div>")
    w(f"<div class='card'><b>3. Le texte définit ses propres ensembles fermés</b>Les substitutions dessinent des paradigmes sans aucune grammaire : "
      f"{ar('قدير ، شهيد ، وكيل ، حفيظ')} d'un côté, {ar('عليم ، بصير ، خبير ، محيط')} de l'autre, qui ne se remplacent presque jamais entre eux. "
      f"Le حرف avant {ar('كل شيء')} ({ar('على')} / {ar('ب')}) les sépare. {status('مثبت إحصائيا')}</div>")
    w(f"<div class='card'><b>4. Aucun champ d'association n'est plus large que le hasard</b>Sur {fi['n']} racines, <b>{pct(fi['share_narrow'])}</b> ont un champ "
      f"significativement plus étroit que le hasard, {pct(fi['share_broad'])} plus large. Le résultat tient sans les répétitions exactes "
      f"(corrélation {fi['dedup_corr']:.2f}). {status('مثبت إحصائيا')}</div>")
    w(f"<div class='card'><b>5. Plus la transformation morphologique est profonde, plus le contexte change</b>Changer la personne, le pronom ou le temps garde "
      f"{pct(mc['inflection_median'])} de la continuité du contexte ; changer le وزن, le type de nom, le nombre ou passer du verbe au nom n'en garde que "
      f"{pct(mc['derivation_median'])} (p = {mc['p']:.1e}). {status('مثبت إحصائيا')}</div>")
    w(f"<div class='card'><b>6. La négation a ses racines</b>{pct(pz['aspect'].get('IMPF', 0))} des verbes à l'inachevé sont niés contre "
      f"{pct(pz['aspect'].get('PERF', 0))} à l'accompli. Certaines racines sont presque toujours niées ({ar('شعر')}, {ar('غني')}, {ar('نفع')}), "
      f"d'autres jamais ({ar('رزق')}, {ar('نجو')}). La remarque sur {ar('يقدر')} est un cas de cette loi. {status('مثبت إحصائيا')} "
      f"<span class='note'>(grammaire citée, couche d'analyse)</span></div>")
    w(f"<div class='card'><b>7. Les حروف se rangent par place, pas par fonction</b>La typologie tirée des données recouvre mal la typologie reçue "
      f"(indice de Rand ajusté {hu['ari'][12]:.2f}) : elle range ensemble les حروف d'ouverture, ceux d'avant le verbe, ceux d'entre deux mots pleins.</div>")
    w(f"<div class='card'><b>8. {ar('قلب')}, {ar('فؤاد')}, {ar('صدر')} : trois champs distincts</b>Peu de compagnons en commun ; "
      f"{ar('فؤاد')} va avec {ar('سمع')} et {ar('بصر')}, {ar('صدر')} avec {ar('علم')}, {ar('قلب')} avec {ar('مرض')} et {ar('طبع')}. "
      f"{status('ملاحظ')} (sauf {ar('صدر')} ~ {ar('علم')}, établi)</div>")
    tr = res.get("tradition")
    if tr:
        found, passage, n = _found(tr)
        cat = {r["label"]: r["rate"] for r in tr["by_category"]["rows"]}
        r_harf, r_pron, r_full = cat["ajout d'un حرف"], cat["lettre collée ou pronom"], cat["ajout d'un mot plein"]
        w(f"<div class='card'><b>9. La tradition compare des passages, pas des segments</b>{ar('الإسكافي، الكرماني، ابن الزبير')} rapprochent "
          f"{num(n)} paires de versets. Le balayage en retrouve {pct(found / n)} ; {pct(passage / n)} de plus ne diffèrent que d'une ou deux opérations "
          f"<i>dans le passage cité</i>. En retour, ils traitent {pct(tr['treated'] / tr['n_variations'])} de nos variations minimales, surtout "
          f"un حرف ajouté ({pct(r_harf)}) ou une lettre collée ({pct(r_pron)}), "
          f"peu les mots pleins ({pct(r_full)}). {status('مثبت إحصائيا')}</div>")
    if wr:
        bl = wr["by_left"]
        w(f"<div class='card'><b>10. Fenêtres libres : deux régimes de transformation</b>Sans découpage, {num(wr['windows'])} variations minimales "
          f"(dont {pct(wr['seen'].get('nouvelle', 0) / wr['windows'])} invisibles aux segments) ; le rappel de la tradition passe de "
          f"{pct(wr['recall']['segments'])} à {pct(wr['recall']['union_cited'])}. Les <b>formules</b> changent leur clôture ; les <b>récits</b> "
          f"parallèles changent à l'intérieur, et c'est eux que la tradition traite ({pct(bl[1]['treated'])} → {pct(bl[-1]['treated'])} quand le "
          f"passage commun s'allonge). {status('مثبت إحصائيا')}</div>")
    if res.get("ordre"):
        oo, ff, kk = res["ordre"], res["foncteur"], res["cloture"]["eval"]
        cc = oo["coordinated"]
        lo_, hi_ = min(x["common"] for x in ff["own"]), max(x["common"] for x in ff["own"])
        fl = ("body", "frame", "rhyme")
        w(f"<div class='card'><b>12. L'ordre échappe à la grammaire</b>Dans « X و Y », où les deux ordres sont permis, {cc['fixed']} couples sur {cc['n']} sont strictement figés "
          f"({cc['expected_fixed']:.1f} attendus). Les ordres entre racines forment une hiérarchie : {pct(oo['transitivity']['cyclic_share'], 1)} de cycles ({pct(oo['transitivity']['null_cyclic_share'])} au hasard). "
          f"Ni la fréquence ni la longueur ne l'expliquent. {status('مثبت إحصائيا')}</div>")
        w(f"<div class='card'><b>13. Une transformation est surtout propre à la racine</b>Quand la forme change, le déplacement des حروف se reproduit, mais la part commune à toutes les racines "
          f"ne dépasse pas {pct(hi_)} (de {pct(lo_, 1)} à {pct(hi_)}). Dans un monde de pure règle, construit comme contrôle, elle serait bien plus haute. {status('مثبت إحصائيا')}</div>")
        w(f"<div class='card'><b>14. Ce qui décide la clôture</b>Sur {-kk['base']:.1f} bits à deviner, appris sur d'autres sourates : unité juste avant +{kk['bits'][('frame',)] - kk['base']:.2f}, "
          f"corps du verset +{kk['bits'][('body',)] - kk['base']:.2f}, rime +{kk['bits'][('rhyme',)] - kk['base']:.2f}. Il reste {-kk['bits'][fl]:.1f} bits inexpliqués. {status('مثبت إحصائيا')}</div>")
        w(f"<div class='card'><b>15. Ce qui ne marche pas</b>Douze hypothèses rejetées, dont plusieurs à moi : les lettres partagées, زيادة المبنى, la composition des opérateurs, "
          f"les exceptions au service de la rime… Voir le <a href='#bilan'>bilan</a>.</div>")
    if res.get("pause"):
        pa_ = res["pause"]["by_distance"][0]
        w(f"<div class='card'><b>16. La pause est une vraie frontière</b>À distance égale, deux mots séparés par une pause se retrouvent ensemble ailleurs bien moins que deux mots séparés par une coupure placée au hasard "
          f"({pa_['cross']:.2f} contre {pa_['cross_null']:.2f} à un mot de distance). L'effet tient surtout au contact ; tous les signes coupent autant, seule la fin de verset coupe davantage. {status('مثبت إحصائيا')}</div>")
        lw = res["cloture"]
        w(f"<div class='card'><b>17. La loi de clôture passe par la formule</b>{lw['root_laws']['tighter']} racines sur {lw['root_laws']['roots']} ferment sur moins de mots qu'au hasard, aucune sur davantage. "
          f"Sans les versets parallèles, il n'en reste que {lw['without_formulas'][-1]['tighter']}. Ce qui ressemble à une règle de la racine passe par le {ar('التكرار')}. {status('مثبت إحصائيا')}</div>")
    if res.get("choix"):
        ch_ = res["choix"]
        w(f"<div class='card'><b>19. La racine choisit ses formes</b>{len(ch_['forbidden'])} interdits et {len(ch_['obliged'])} obligations de forme, aucun dans le contrôle ({ar('جاء')} jamais à l'inachevé, {ar('أرض')} toujours au singulier). "
          f"Ils se répètent d'un groupe de sourates à l'autre (r = {min(x['r'] for x in ch_['stable']):.2f} à {max(x['r'] for x in ch_['stable']):.2f}) et survivent sans les formules. {status('مثبت إحصائيا')}</div>")
    if res.get("cloture", {}).get("two_ways"):
        tw_ = res["cloture"]["two_ways"]["told_vs_not"]
        w(f"<div class='card'><b>18. La clôture : la formule ou la rime</b>À l'intérieur d'une même sourate, les versets dont la clôture est prévue par les unités d'avant suivent moins la rime ({pct(tw_['told'])} contre {pct(tw_['not_told'])}). "
          f"Les deux façons de régler la clôture se complètent, verset par verset. {status('مثبت إحصائيا')}</div>")
    rc = res.get("recits")
    if rc:
        fe = rc["frame_end"]["by_sura_pair"]
        w(f"<div class='card'><b>11. La clôture suit la rime de la sourate</b>Deux versets de sourates différentes qui partagent leur cadre "
          f"jusqu'au dernier mot changent ce mot dans <b>{pct(fe['diff_mean'])}</b> des cas quand les deux sourates riment différemment, "
          f"contre {pct(fe['same_mean'])} quand elles riment pareil ({fe['pairs']} couples de sourates). Les {rc['recits']} récits parallèles, eux, "
          f"gardent le même découpage en versets : {rc['recit_straddling']} variations sur {rc['recit_variations']} enjambent une limite. "
          f"{status('مثبت إحصائيا')}</div>")
    w("</div>")
    w("<p class='note'>Statuts (SPEC §2.9) : <b>ملاحظ</b> = observé, piste ; <b>مثبت إحصائيا</b> = comparé au hasard, après correction pour tests multiples. "
      "Aucune phrase de ce rapport ne dit ce qu'un mot signifie : les listes sont des listes.</p>")

    w("<nav><h3>Sommaire</h3><ol class='toc'><li><a href='#methode'>Méthode v2</a></li><li><a href='#socle'>Socle et contrôle</a></li>"
      "<li><a href='#yaqdir'>يقدر : la méthode réparée</a></li><li><a href='#racine'>Types d'usage d'une racine</a></li>"
      "<li><a href='#transfo'>Logiques de transformation</a></li><li><a href='#paradigmes'>Ensembles fermés</a></li>"
      "<li><a href='#champs'>Champs d'association</a></li><li><a href='#morph'>Forme ↔ contexte</a></li>"
      "<li><a href='#neg'>Négation</a></li><li><a href='#huruf'>Les حروف</a></li><li><a href='#proches'>Racines proches</a></li>"
      "<li><a href='#tradition'>Confrontation avec la tradition</a></li><li><a href='#fenetres'>Fenêtres libres</a></li><li><a href='#recits'>Récits et rime</a></li><li><a href='#ordre'>Ordre et exclusions</a></li><li><a href='#foncteur'>La transformation comme opérateur</a></li><li><a href='#decide'>Ce qui décide la clôture</a></li><li><a href='#identite'>Identité formelle et narrative</a></li><li><a href='#pause'>La pause, vraie frontière</a></li><li><a href='#choix'>Obligations et interdits de formes</a></li><li><a href='#bilan'>Bilan</a></li><li><a href='#decisions'>Décisions prises</a></li><li><a href='#limites'>Remarques et limites</a></li></ol></nav>")

    # --- méthode ---------------------------------------------------------------------
    w("<h2 id='methode'>1. Méthode v2</h2>")
    w("<p>J'ai repris le projet à zéro dans <span class='pill'>v2/</span>, sans toucher au texte brut ni à l'ancien code. Le principe du document est gardé "
      "tel quel : <b>la typologie est première, la matrice est seconde</b>, et rien n'est interprété. Trois changements de fond :</p><ol>"
      "<li><b>Les seuils viennent du hasard, pas d'un nombre choisi.</b> Deux segments sont liés s'ils se ressemblent plus que 99 % des segments pris au hasard "
      "(même longueur) ne ressemblent à chacun d'eux. Une famille se forme par <i>moyenne</i> (deux groupes fusionnent si, en moyenne, leurs segments se "
      "ressemblent plus que le hasard), ce qui supprime l'enchaînement A~B~C qui faisait des familles géantes (D-15, Q36, Q43).</li>"
      "<li><b>Deux couches séparées.</b> La <i>description</i> n'utilise que la forme écrite, la racine, la place et l'ordre. L'<i>analyse</i> peut interroger "
      "les résultats avec l'annotation grammaticale du corpus, citée comme source, jamais pour construire segments, familles ou matrices.</li>"
      "<li><b>Trois échelles.</b> La forme (méthode du document), la racine (types d'usage), et <b>tout le Coran</b> (transformations entre segments presque identiques, "
      "paradigmes, champs d'association), car les logiques de transformation que cherche l'auteur se voient d'abord à cette échelle.</li></ol>"
      "<p>Chaque colonne de matrice reçoit un des cinq comportements de la lecture manuelle : <b>fixe</b>, <b>quasi-fixe</b> (≥ 75 %), "
      "<b>alternance</b> dans un petit ensemble fermé, <b>facultatif</b> (même élément, présent ou absent), <b>libre</b>. Les contraintes "
      "(équivalence, implication, exclusion) sont cherchées dès 2 lignes, au statut ملاحظ, et deviennent مثبت à partir de 3 lignes si la probabilité "
      "exacte (hypergéométrique, corrigée) est sous 5 %.</p>")

    # --- socle --------------------------------------------------------------------
    w("<h2 id='socle'>2. Socle : corpus réimplémenté, puis comparé à l'ancien</h2>")
    ob = ch.get("old_base", {})
    w(f"<p>Le corpus est relu depuis les fichiers bruts (Tanzil + annotation morphologique). Résultat : {num(ch['units'])} cases dont "
      f"{num(ch['detached_waw'])} واو mises à part, {num(ch['forms'])} formes distinctes, et {ch['segments']['souple']} / {ch['segments']['strict']} / "
      f"{ch['segments']['aya']} segments (souple / strict / verset), <b>exactement</b> comme l'ancienne base. {ar('يقدر')} est dans les 12 versets attendus (D-02).</p>")
    if ob:
        w(f"<p>Comparées case par case avec l'ancienne base, {num(ob['form_diffs'])} formes diffèrent, toutes pour deux raisons voulues : "
          f"(a) <b>{num(ob['diff_person_vowel'])}</b> cases gardent la voyelle de {ar('تَ / تُ / تِ')} et {ar('كَ / كِ')}, qui dit la personne ou le genre "
          f"(l'ancienne base confondait {ar('كُنتَ')} « tu étais » et {ar('كُنتُ')} « j'étais », {ar('رَبّكَ')} et {ar('رَبّكِ')}) ; "
          f"(b) <b>{num(ob['diff_other'])}</b> cases gardent la voyelle d'un verbe devant son pronom ({ar('كَفَرُوا')}, {ar('جَعَلْنَا')}, {ar('خَلَقَكُم')}) : "
          f"ce n'est pas du الإعراب (D-04).</p>")

    # --- يقدر ------------------------------------------------------------------------
    w("<h2 id='yaqdir'>3. يقدر : la méthode du document, réparée</h2>")
    w("<table><tr><th>Découpage</th><th>Nouvelle règle (hasard, moyenne)</th><th>Règle précédente (composantes)</th></tr>")
    for s in ("souple", "strict", "aya"):
        e = yq[s]
        nw = " + ".join(str(len(f)) for f in e["families"]) + (f" + {len(e['isolated'])} isolé ({', '.join(e['isolated'])})" if e["isolated"] else "")
        od = " + ".join(str(len(f)) for f in e["old_rule"]) + (f" + {len(e['old_isolated'])} isolé" if e["old_isolated"] else "")
        w(f"<tr><td>{s}</td><td><b>{nw}</b></td><td>{od}</td></tr>")
    w("</table>")
    w(f"<p>Les 66 paires de segments se répartissent ainsi : {', '.join(f'{k} : {v}' for k, v in sorted(y['types'].items()))}. "
      "Le seuil de lien de chaque segment (99<sup>e</sup> centile de sa ressemblance avec 300 segments au hasard) va de "
      f"{min(y['thr']):.2f} à {max(y['thr']):.2f} : un segment fait de mots fréquents demande plus pour être lié.</p>")
    mx = y["matrices"][0]
    w(f"<h3>Matrice de la famille de 9 segments</h3><p>Gabarit : {ar(mx['template'])}</p>")
    keep = [c for c, k in enumerate(mx["kinds"]) if k != "libre" or sum(1 for r in mx["cells"] if r[c] != "Ø") >= 2]
    w("<div class='scroll'><table class='mx'><tr><th></th>" + "".join(f"<th class='k-{mx['kinds'][c]}'>{mx['kinds'][c]}</th>" for c in reversed(keep)) + "</tr>")
    for lab, row in zip(mx["rows"], mx["cells"]):
        w(f"<tr><th>{lab}</th>" + "".join(f"<td class='ar k-{mx['kinds'][c]}'>{escape(row[c])}</td>" for c in reversed(keep)) + "</tr>")
    w("</table></div><p class='note'>Lecture de droite à gauche. Colonnes remplies une seule fois masquées.</p>")
    w("<table><tr><th>Contrainte</th><th>Support</th><th>Segments</th><th>p exacte</th><th>Statut</th></tr>")
    for c in mx["constraints"]:
        if c["kind"] == "implication" or c["status"] != "ملاحظ":
            w(f"<tr><td>{c['kind']} : {ar(c['a'])} ⇒ {ar(c['b'])}</td><td>{c['support']}</td><td>{', '.join(c['rows'])}</td><td>{c['p']:.3f}</td><td>{status(c['status'])}</td></tr>")
    w("</table><p>L'implication {0} ⇒ {1}, vue à la main par l'auteur et invisible dans l'ancienne version, est retrouvée. Elle reste ملاحظ : "
      "deux cas ne suffisent pas pour la dire plus forte que le hasard.</p>".format(ar("له"), ar("من عباده")))

    # --- racine ---------------------------------------------------------------------
    w("<h2 id='racine'>4. Types d'usage d'une racine entière (niveau 5)</h2>")
    for root, e in ru.items():
        w(f"<h3>{ar(root)} — {e['occurrences']} occurrences : {len(e['families'])} types d'usage, {len(e['isolated'])} usages isolés</h3>")
        w(f"<p class='note'>Avec la règle des composantes connexes (même seuil du hasard), la plus grande famille compterait "
          f"{max(e['old_rule_sizes'])} segments. L'ancien logiciel, qui laissait les حروف relier les segments, en faisait une seule de 132 pour {ar('قدر')} (Q36).</p>")
        w("<table><tr><th>Segments</th><th>Formes de la racine</th><th>Gabarit (élément présent dans moins de 25 % des lignes = […])</th></tr>")
        for f in e["families"][:12]:
            forms = "، ".join(f"{a} ({b})" for a, b in f["forms"][:4])
            w(f"<tr><td>{f['size']}</td><td>{ar(forms)}</td><td>{ar(f['template'][:160])}</td></tr>")
        w("</table>")

    # --- transformations ------------------------------------------------------------
    w("<h2 id='transfo'>5. Logiques de transformation, dans tout le Coran</h2>")
    w(f"<p>{num(va['segments'])} segments donnent {num(va['types'])} textes distincts ; {va['repeated_types']} textes reviennent à l'identique "
      f"({num(va['repeated_occ'])} occurrences : c'est la répétition, التكرار). Entre textes distincts, je retiens les paires qui partagent l'essentiel "
      f"(au moins 60 % des cases) et ne diffèrent que par une ou deux opérations : <b>{num(va['minimal_pairs'])} paires de variation minimale</b> "
      f"({va['by_nops'].get(1, 0)} à une opération, {va['by_nops'].get(2, 0)} à deux).</p>")
    tot = sum(va["pos_obs"])
    base = sum(va["pos_base"])
    labs = ["début", "", "milieu", "", "fin"]
    w("<h3>Où le changement tombe-t-il dans le segment ?</h3>")
    w(svg.paired([(labs[i] or f"{i * 20}–{i * 20 + 20} %", va["pos_obs"][i] / tot, va["pos_base"][i] / base) for i in range(5)],
                 labels=("changements observés", "toutes les cases (hasard)")))
    w(f"<p>Les changements évitent le milieu et se concentrent sur les deux bords, surtout la fin : {pct(va['last_share'])} touchent la dernière case "
      f"contre {pct(va['last_base'])} attendus. Le segment se comporte comme un cadre fixe ouvert à ses deux extrémités : une case d'ouverture "
      f"(le lien avec ce qui précède) et une case de clôture (la فاصلة). Mesuré sur des fenêtres libres (section 13), seule la clôture "
      f"reste nettement au-dessus du hasard : le bord d'ouverture tient en partie à la coupe en segments.</p>")
    opn = {"O1": "ajout / retrait (O1)", "O2-E4": "remplacement, autre racine (O2-E4)", "O2-E3": "remplacement, même racine (O2-E3)",
           "O2-E1": "même base, lettre ou pronom (O2-E1)", "O2-E2": "même base, pronom changé (O2-E2)", "O3": "inversion (O3)"}
    tops = sum(va["ops"].values())
    w("<h3>Quelles opérations ?</h3>")
    w(svg.hbars([{"label": opn.get(k, k), "value": v / tops} for k, v in sorted(va["ops"].items(), key=lambda kv: -kv[1])], pct=True, label_w=260))
    w(f"<p>L'ordre est la dimension la plus stable : {va['ops'].get('O3', 0)} inversions seulement. Quand deux segments presque identiques diffèrent, "
      "c'est par ajout ou par remplacement, presque jamais par déplacement.</p>")
    w("<h3>Changements liés</h3><p>Paires à deux opérations, combinaisons les plus fréquentes :</p><table><tr><th>Combinaison</th><th>Paires</th></tr>")
    for combo, n in va["combos"][:8]:
        w(f"<tr><td>{' + '.join(combo)}</td><td>{n}</td></tr>")
    w("</table>")
    ay = res["ayat_frame"]
    if ay:
        w(f"<p>Exemple de changement lié : dans le cadre {ar('إن في ذلك لآية / لآيات …')}, le nombre de {ar('آية')} et la clôture changent ensemble :</p>"
          "<table><tr><th></th><th>Clôture</th><th>Fois</th></tr>")
        for a, b, n in ay:
            if n >= 2:
                w(f"<tr><td>{ar(a)}</td><td>{ar(b)}</td><td>{n}</td></tr>")
        w("</table>")

    # --- paradigmes -----------------------------------------------------------------
    w("<h2 id='paradigmes'>6. Les ensembles fermés que le texte définit (paradigmes)</h2>")
    w(f"<p>Deux éléments forment un paradigme quand ils se remplacent l'un l'autre dans des segments par ailleurs identiques plus souvent que leurs "
      f"fréquences ne le prévoient (loi de Poisson, correction de Benjamini-Hochberg) : {va['n_sig']} couples sur {va['n_sub_pairs']}. "
      "Les groupes ci-dessous sont les composantes de ce graphe de substitutions. Aucune catégorie grammaticale n'y entre.</p><div class='cards'>")
    for g in va["paradigms"][:16]:
        w(f"<div class='card'><b>{len(g)} éléments</b>{ar(' ، '.join(f for f, _ in g[:12]))}</div>")
    w("</div>")
    fk = res["frame_kull_shay"]
    w(f"<h3>Le cadre {ar('… كل شيء X')} : le حرف décide de l'ensemble</h3><table><tr><th>Avant {ar('كل شيء')}</th><th>Racine de X (fois)</th></tr>")
    for p, d in fk["frame"].items():
        w(f"<tr><td>{ar(p)}</td><td>{ar(' ، '.join(f'{k} {v}' for k, v in sorted(d.items(), key=lambda kv: -kv[1])))}</td></tr>")
    w(f"</table><p>Dans les variations minimales, les substitutions à l'intérieur de {ar('{قدير، شهيد، وكيل، حفيظ…}')} : {fk['within_a']} ; à l'intérieur de "
      f"{ar('{عليم، بصير، خبير، محيط…}')} : {fk['within_b']} ; <b>entre les deux : {sum(n for *_, n in fk['cross'])}</b> "
      f"({', '.join(f'{a}/{b}' for a, b, _ in fk['cross'])}), et jamais dans le cadre {ar('كل شيء')}.</p>")
    w("<details><summary>Les 40 substitutions les plus fréquentes</summary><table><tr><th>Couple</th><th>Fois</th><th>Code</th><th>Attendu</th><th>q</th></tr>")
    for s in va["substitutions"][:40]:
        w(f"<tr><td>{ar(' / '.join(s['key']))}</td><td>{s['n']}</td><td>{s['code']}</td><td>{s['expected']:.2f}</td><td>{s['q']:.1e}</td></tr>")
    w("</table></details>")

    # --- champs ---------------------------------------------------------------------
    w("<h2 id='champs'>7. Logiques de corrélation : le champ d'association de chaque racine</h2>")
    w("<p>Le document demande « combien de racines une racine attire-t-elle ? » et en fait l'identité narrative de la racine. Je compare le nombre de "
      "racines compagnes observé au nombre attendu si les autres cases de <i>ses propres segments</i> étaient tirées au hasard dans le texte "
      "(rapport 1 = comme le hasard ; 0,5 = deux fois moins de compagnons).</p>")
    t = fi["table"]
    pts = [{"x": r["segments"], "y": r["ratio"], "label": r["root"], "tip": f"{r['root']} : {r['segments']} segments, rapport {r['ratio']:.2f}, compagnon principal {r['top_companion']}",
            "show": False, "role": "s2" if r["z"] < -3 else "s0"} for r in t]
    srt = sorted(t, key=lambda r: r["ratio"])
    show = {r["root"] for r in srt[:6]} | {r["root"] for r in sorted(t, key=lambda r: -r["segments"])[:3]}
    for p in pts:
        p["show"] = p["label"] in show
    w("<div class='legend'><span class='key' style='background:var(--s2)'></span>plus étroit que le hasard (z &lt; −3) <span class='key s0'></span>non distinct du hasard</div>")
    w(svg.scatter(pts, xlog=True, yline=1.0, xlab="segments où la racine apparaît (échelle log)", ylab="compagnons observés / attendus"))
    w(f"<p><b>{pct(fi['share_narrow'])}</b> des {fi['n']} racines (au moins 15 segments) ont un champ significativement plus étroit que le hasard ; "
      f"<b>aucune</b> n'a un champ plus large. Sans les répétitions exactes, la proportion reste {pct(fi['dedup_share_narrow'])}.</p>")
    w("<table><tr><th>Champs les plus étroits</th><th>Segments</th><th>Rapport</th><th>Compagnon principal (part des segments)</th></tr>")
    for r in srt[:12]:
        w(f"<tr><td>{ar(r['root'])}</td><td>{r['segments']}</td><td>{r['ratio']:.2f}</td><td>{ar(r['top_companion'])} ({pct(r['top_share'])})</td></tr>")
    w("</table><table><tr><th>Champs les plus proches du hasard</th><th>Segments</th><th>Rapport</th><th>Compagnon principal</th></tr>")
    for r in srt[-8:]:
        w(f"<tr><td>{ar(r['root'])}</td><td>{r['segments']}</td><td>{r['ratio']:.2f}</td><td>{ar(r['top_companion'])} ({pct(r['top_share'])})</td></tr>")
    w("</table>")
    w("<h3>Le sens de l'attirance (ΔP)</h3><p>ΔP(B|A) = P(B dans le segment | A) − P(B | pas A). Couples les plus asymétriques (associations établies, q &lt; 0,01, au moins 8 segments communs) :</p>"
      "<table><tr><th>A</th><th>B</th><th>Ensemble</th><th>ΔP(B|A)</th><th>ΔP(A|B)</th></tr>")
    for r in res["attraction"][:14]:
        w(f"<tr><td>{ar(r['a'])} ({r['n_a']})</td><td>{ar(r['b'])} ({r['n_b']})</td><td>{r['joint']}</td><td>{r['dP_b_given_a']:.2f}</td><td>{r['dP_a_given_b']:.2f}</td></tr>")
    w("</table><p class='note'>Lecture : quand {0} est là, {1} y est presque toujours (ΔP 0,97) ; l'inverse est faux (0,05). L'attirance a un sens.</p>".format(ar("حبط"), ar("عمل")))

    # --- morph ----------------------------------------------------------------------
    w("<h2 id='morph'>8. Transformation de la forme ↔ transformation du contexte</h2>")
    w(f"<p>C'est la question laissée ouverte à la fin du document (p. 25). Pour {num(mc['pairs'])} paires de formes d'une même racine "
      f"({num(mc['forms'])} formes d'au moins 4 occurrences), je mesure la <b>continuité du contexte</b> : ressemblance de leurs compagnons, divisée par la "
      "ressemblance obtenue en mélangeant leurs segments au hasard (1 = changer de forme ne change pas plus le contexte qu'un partage au hasard). "
      "Le type de passage d'une forme à l'autre est lu dans l'annotation (couche d'analyse).</p>")
    w(svg.hbars([{"label": r["type"].replace(" (E1)", "").replace(" (E2)", ""), "value": r["median"], "lo": r["q1"], "hi": r["q3"], "tip": f"{r['type']} : médiane {r['median']:.2f} (quartiles {r['q1']:.2f}–{r['q3']:.2f}), {r['pairs']} paires"}
                 for r in mc["by_type"]], label_w=270, xmax=1.0, chance=1.0, chance_label="partage au hasard",
                note="Barre : médiane ; trait : quartiles. Survol pour le nombre de paires."))
    w(f"<p>Les changements de <b>flexion</b> (personne, pronom, temps) gardent une continuité médiane de {mc['inflection_median']:.2f} ; les changements de "
      f"<b>dérivation</b> (autre وزن, autre type de nom, nombre, verbe ↔ nom) {mc['derivation_median']:.2f}. Différence très nette "
      f"(probabilité qu'une paire de flexion dépasse une paire de dérivation : {mc['auc']:.2f} ; p = {mc['p']:.1e}). "
      "Il existe donc une échelle des transformations : plus on s'éloigne de la forme, plus les compagnons changent.</p>")

    # --- négation -----------------------------------------------------------------------
    w("<h2 id='neg'>9. La négation (grammaire citée, dans l'analyse seulement)</h2>")
    w(f"<p>Point de départ : la remarque de l'auteur sur {ar('يقدر')}. Généralisée à {num(pz['verbs'])} verbes : un verbe est « nié » si une particule de "
      f"négation (étiquette NEG du corpus : {ar('لا ، لم ، لن ، ما')}…) se trouve dans les deux cases qui le précèdent, dans le même segment.</p>")
    names = {"1 مفرد": "المتكلم المفرد", "1 جمع (نحن)": "المتكلم الجمع (نحن)", "2 مفرد": "المخاطب المفرد",
             "2 جمع": "المخاطب الجمع", "2 مثنى": "المخاطب المثنى", "3 مفرد": "الغائب المفرد",
             "3 جمع": "الغائب الجمع", "3 مثنى": "الغائب المثنى"}
    w(svg.hbars([{"label": names.get(r["group"], r["group"]), "value": r["rate"], "lo": r["lo"], "hi": r["hi"], "tip": f"{r['group']} : {r['negated']} niés sur {r['verbs']}"}
                 for r in pz["by_group"]], pct=True, chance=pz["rate"], chance_label="moyenne", label_w=170,
                note="Taux de verbes niés selon la personne du verbe (accompli et inachevé ; intervalle à 95 %)."))
    w(f"<p>La négation est d'abord un fait de l'inachevé ({pct(pz['aspect'].get('IMPF', 0))} contre {pct(pz['aspect'].get('PERF', 0))}). "
      f"Sur {pz['roots']} racines verbales (au moins 20 verbes), {len(pz['sig_high'])} sont niées plus souvent que la moyenne ({pct(pz['p0'])}) et "
      f"{len(pz['sig_low'])} moins souvent, après correction.</p>")
    hi_ = pz["sig_high"][:16]
    lo_ = pz["sig_low"][:12]
    w("<div class='cards'><div class='card'><b>Racines le plus souvent niées</b>")
    w(svg.hbars([{"label": r["root"], "value": r["rate"], "tip": f"{r['root']} : {r['negated']}/{r['verbs']}"} for r in hi_], pct=True,
                chance=pz["p0"], chance_label="moyenne", label_w=70, width=420, xmax=1.0))
    w("</div><div class='card'><b>Racines presque jamais niées</b>")
    w(svg.hbars([{"label": r["root"], "value": r["rate"], "tip": f"{r['root']} : {r['negated']}/{r['verbs']}", "role": "s0"} for r in lo_], pct=True,
                chance=pz["p0"], chance_label="moyenne", label_w=70, width=420, xmax=1.0))
    w("</div></div>")
    w(f"<p>Pour {ar('قدر')}, les formes niées sont : " + "، ".join(f"{ar(r['form'])} ({r['ref'].rsplit(':', 1)[0]}, {r['person']})" for r in pz["qdr_neg"]) +
      ". Elles sont toutes à la 2<sup>e</sup> ou 3<sup>e</sup> personne, et surtout au pluriel ; la 1<sup>re</sup> personne du pluriel ({0}) n'est niée qu'à l'intérieur d'un {1} (21:87). "
      "La remarque de l'auteur se lit donc comme un cas d'une loi plus large : la négation a des racines et des personnes préférées.</p>".format(ar("نقدر"), ar("ظن")))

    # --- حروف -----------------------------------------------------------------------
    w("<h2 id='huruf'>10. Les حروف : typologie des données contre typologie reçue</h2>")
    w(f"<p>{hu['forms']} حروف وضمائر fréquents (au moins 40 fois), décrits seulement par ce qui vient avant et après eux et par leur place dans le segment, "
      f"puis regroupés. Accord avec les {hu['received_classes']} familles reçues (étiquettes du corpus) : indice de Rand ajusté "
      + ", ".join(f"{v:.2f} ({k} groupes)" for k, v in hu["ari"].items()) + ". Les données ne retrouvent pas la grammaire ; elles rangent par place :</p>")
    w("<table><tr><th>Groupe tiré des données</th><th>Éléments (famille reçue)</th></tr>")
    for i, c in enumerate(hu["clusters"][:6], 1):
        w(f"<tr><td>{i}</td><td>{ar(' ، '.join(f'{f} ({r})' for f, r, _ in c[:12]))}</td></tr>")
    w("</table><p>Une même graphie couvre plusieurs fonctions ; c'est pourquoi la comparaison des formes écrites (règle 3) compte parfois comme « même élément » "
      "deux حروف différents :</p><table><tr><th>Graphie</th><th>Fois</th><th>Fonctions selon le corpus</th></tr>")
    for f, n, rc in hu["ambiguous"][:10]:
        w(f"<tr><td>{ar(f)}</td><td>{n}</td><td>{ar(' ، '.join(f'{a} {b}' for a, b in rc))}</td></tr>")
    w("</table>")

    # --- proches ---------------------------------------------------------------------
    w("<h2 id='proches'>11. Racines proches : قلب, فؤاد, صدر</h2>")
    occ = cl["occ"]
    rs = ["قلب", "فأد", "صدر"]
    w(f"<p>Segments : {ar('قلب')} {occ.get('قلب')}, {ar('صدر')} {occ.get('صدر')}, {ar('فأد')} {occ.get('فأد')}. Pour chaque racine, les compagnons "
      "qui la <b>distinguent</b> : part de ses segments où ils se trouvent, moins la plus forte part chez les deux autres (au moins 2 segments). "
      "Les compagnons communs à tout le texte (الله، قول) disparaissent ainsi.</p>")
    tab = cl["table"]
    w("<div class='cards'>")
    for r, role in (("قلب", "s1"), ("فأد", "s2"), ("صدر", "s3")):
        others = [o for o in rs if o != r]
        cand = [x for x in tab if x[f"n_{r}"] >= 2]
        for x in cand:
            x["_d"] = x[f"share_{r}"] - max(x[f"share_{o}"] for o in others)
        top = sorted(cand, key=lambda x: -x["_d"])[:8]
        w(f"<div class='card'><b>{ar(r)}</b>")
        w(svg.hbars([{"label": x["companion"], "value": x[f"share_{r}"], "role": role,
                      "chance": max(x[f"share_{o}"] for o in others),
                      "tip": f"{x['companion']} : {x[f'n_{r}']} segments ; " + " ; ".join(f"{o} {x[f'n_{o}']}" for o in others)} for x in top],
                    pct=True, label_w=60, width=300, bar_h=14, gap=6, xmax=0.5, chance_label="plus forte part chez les deux autres"))
        w("</div>")
    alm = next(x for x in tab if x["companion"] == "علم")
    w(f"</div><p>Chaque racine a ses compagnons propres, presque absents chez les deux autres : {ar('فؤاد')} avec {ar('بصر')} et {ar('سمع')}, "
      f"{ar('صدر')} avec {ar('علم')}, {ar('قلب')} avec {ar('مرض')}, {ar('طبع')}, {ar('كفر')}. Avec {occ.get('فأد')} segments pour {ar('فؤاد')}, ces écarts "
      f"restent ملاحظ ; seul {ar('صدر')} ~ {ar('علم')} est établi ({alm['n_صدر']} segments sur {occ.get('صدر')}, contre {alm['n_قلب']} sur {occ.get('قلب')} "
      f"pour {ar('قلب')} ; q = {alm['q']:.3f}).</p>")

    # --- tradition -------------------------------------------------------------------
    if res.get("tradition"):
        _tradition(w, res["tradition"])
    if res.get("windows"):
        _windows(w, res["windows"], res.get("tradition"))
    if res.get("recits"):
        _recits(w, res["recits"])
    if res.get("ordre"):
        _ordre(w, res["ordre"])
        _foncteur(w, res["foncteur"])
        _cloture(w, res["cloture"])
        _identite(w, res["identite"])
        if res.get("pause"):
            _pause(w, res["pause"])
        if res.get("choix"):
            _choix(w, res["choix"])
        _bilan(w, res)

    # --- décisions -------------------------------------------------------------------
    w("<h2 id='decisions'>22. Décisions prises au nom de l'auteur</h2><table><tr><th>Question</th><th>Décision v2</th></tr>"
      "<tr><td>D-08, D-15, Q23, Q36, Q43 (seuil et enchaînement des familles)</td><td>Lien = ressemblance supérieure au 99<sup>e</sup> centile du hasard pour les deux segments ; familles par moyenne. Plus aucun seuil choisi à la main.</td></tr>"
      "<tr><td>D-09, Q30, Q43 (types de colonnes)</td><td>Cinq comportements : fixe, quasi-fixe, alternance, facultatif, libre.</td></tr>"
      "<tr><td>Q37, Q39, Q43 (contraintes à petit support)</td><td>Affichées dès 2 lignes au statut ملاحظ ; مثبت seulement à partir de 3 lignes avec p exacte corrigée &lt; 5 %.</td></tr>"
      "<tr><td>Q27 (voyelle finale), Q42</td><td>Gardées, avec une correction : la voyelle de تَ/تُ/تِ et de كَ/كِ reste dans la forme (personne, genre) ; la voyelle d'un verbe devant son pronom aussi.</td></tr>"
      "<tr><td>D-01 (strict / souple)</td><td>Souple par défaut ; les résultats principaux sont vérifiés sous les trois découpages.</td></tr>"
      "<tr><td>Règle 4, grammaire (discussion du 26-10)</td><td>Admise dans l'<i>analyse</i> seulement, citée comme source (corpus), jamais dans la construction.</td></tr>"
      "<tr><td>D-17 (pas de comparaison entre racines)</td><td>Respectée au niveau 5 ; l'étude de racines proches (11) suit l'exemple explicite du document (p. 4), à part.</td></tr>"
      "<tr><td>D-11 (pivot)</td><td>Pivot gardé pour les formes ; comparaison sans pivot pour les variations de tout le Coran.</td></tr>"
      "<tr><td>Basmala</td><td>Exclue des analyses (112 répétitions identiques qui écrasaient les comptes).</td></tr>"
      "<tr><td>Q45 (tradition)</td><td>Paire rapprochée = deux versets cités dans la même entrée et partageant au moins 3 cases de suite (contrôlé contre le hasard).</td></tr>"
      "<tr><td>Q48 (fenêtres libres)</td><td>Couche d'analyse à côté des segments, qui ne changent pas : une différence de 1 ou 2 opérations entourée de contexte commun.</td></tr>"
      "<tr><td>Q50 à Q53 (ordre, opérateur, clôture, identité)</td><td>Couche d'analyse : annotation citée comme source pour nommer les transformations et les profils de formes ; la description reste faite sur les formes et les racines. Voir QUESTIONS.md.</td></tr>"
      "<tr><td>D-01 (découpage)</td><td>Tranché par l'auteur le 2026-11-02 : découpage souple.</td></tr>"
      "<tr><td>Q49 (récits, rime)</td><td>Récit parallèle = bloc de paires de versets consécutives partageant au moins 40 % du texte ; rime = dernière lettre et lettre précédente de la forme écrite (notion dérivée de la forme, à valider).</td></tr></table>")

    # --- limites --------------------------------------------------------------------
    w("<h2 id='limites'>23. Remarques critiques et limites</h2><ol>"
      "<li><b>« Plus étroit que le hasard » ne veut pas dire « propre au Coran ».</b> L'étude reste dans le Coran (décision de l'auteur) : tous les contrôles comparent le texte à lui-même. "
      "Aucun résultat de ce rapport n'est présenté comme propre au Coran. Une partie des régularités vient de la langue : "
      f"{ar('قدير على')} et {ar('عليم ب')} relèvent de la تعدية. Ce qui ne vient pas de la langue, c'est le choix des racines admises dans chaque cadre et leur fréquence.</li>"
      "<li><b>Le seuil du hasard dépend du découpage et du tirage.</b> Le partage 9 + 2 + 1 de يقدر tient sous les trois découpages et plusieurs graines ; "
      "pour des racines dispersées (قلب), beaucoup de segments restent isolés : c'est une description honnête, pas un échec.</li>"
      "<li><b>Les variations minimales ne voient que ce qui tient dans un segment.</b> La confrontation avec الإسكافي، الكرماني، ابن الزبير (section 12) "
      "le mesure : la tradition compare des <i>passages</i>, souvent plus courts qu'un segment ou à cheval sur deux, et accepte des écarts de plus de deux opérations.</li>"
      "<li><b>L'annotation grammaticale est une interprétation.</b> La négation et les types de transformation viennent du corpus ; ils servent à examiner, pas "
      "à construire. Les erreurs d'annotation passent dans ces analyses.</li>"
      "<li><b>Les lectures (riwāyāt)</b> ne sont pas encore appliquées aux résultats : aucun résultat n'a le statut « robuste ».</li>"
      "<li><b>Petits nombres.</b> فؤاد (15 segments), les implications à 2 lignes : pistes, pas résultats.</li></ol>")
    w("<h3>Suites proposées</h3><ol><li>Passer les résultats principaux sur les 8 riwāyāt (statut « robuste ») : "
      "à faire après la décision sur les écarts entre lectures (QUESTIONS.md, Q47).</li>"
      "<li>Rime : distinguer ce qui vient de la grammaire (forme en ـا après كان) de ce qui vient du choix du mot (section 14).</li>"
      "<li>Examiner une à une les exclusions (section 15), et les versets dont la clôture reste imprévisible (section 17).</li>"
      "<li>Étendre les types d'usage (niveau 5) à 20 racines de tailles variées et comparer leurs profils.</li>"
      "</ol>")
    w(f"<h3>Reproduire</h3><p><span class='pill'>.venv/Scripts/python.exe v2/run_all.py</span> refait tout depuis les fichiers bruts ; "
      f"<span class='pill'>.venv/Scripts/python.exe -m pytest v2/tests</span> pour les tests. Sources : Tanzil {res['journal']['sources']['tanzil'][:12]}…, "
      f"morphologie {res['journal']['sources']['morphology'][:12]}…. Tables complètes en CSV dans <span class='pill'>v2/sorties/</span>.</p>")
    w("</main></body></html>")
    page = re.sub(r"(<table\b[^>]*>)", r"<div class='scroll'>\1", "".join(H)).replace("</table>", "</table></div>")
    path.write_text(page, encoding="utf-8")
