"""Page de M-42 : la part du Coran couverte par les paires, et les paires qu'on peut manquer."""

from __future__ import annotations

from .pages import E, page as _page

CATS = [("en paire", "var(--s1)"), ("répété seulement", "var(--s3)"), ("trop court (moins de 4 cases)", "var(--s2)"),
        ("rien", "var(--grey)")]


def _pc(a, b) -> str:
    return f"{100 * a / b:.0f} %" if b else "—"


def _pile(titre: str, vals: dict, total: int) -> str:
    """Une barre empilée horizontale (parts d'un total)."""
    W, x, el = 560, 0.0, []
    for c, col in CATS:
        v = vals.get(c, 0)
        w = W * v / total if total else 0
        if w > 0:
            el.append(f"<rect x='{x:.1f}' y='18' width='{w:.1f}' height='22' style='fill:{col}'><title>{E(c)} : {v:,}</title></rect>")
            if w > 34:
                el.append(f"<text x='{x + w / 2:.1f}' y='33' text-anchor='middle' style='fill:#fff;font-size:11px'>{_pc(v, total)}</text>")
        x += w
    return (f"<svg class='chart' width='{W}' height='46' viewBox='0 0 {W} 46' role='img' aria-label='{E(titre)}'>"
            f"<text class='t' x='0' y='12'>{E(titre)}</text>{''.join(el)}</svg>")


def _legende() -> str:
    return "<div class='small'>" + "".join(
        f"<span style='display:inline-block;width:10px;height:10px;background:{col};margin:0 4px 0 12px;border-radius:2px'></span>{E(c)}"
        for c, col in CATS) + "</div>"


def _sourates(ps: dict) -> str:
    """Part des cases en paire, sourate par sourate (114 barres)."""
    W, H, top, base = 1000, 170, 20, 140
    bw = W / 114
    el = [f"<text class='t' x='0' y='12'>Part des cases dans un segment en paire, par sourate (segments souples)</text>"]
    for y in (0.25, 0.5, 0.75, 1.0):
        yy = base - (base - top) * y
        el.append(f"<line x1='0' x2='{W}' y1='{yy:.0f}' y2='{yy:.0f}' style='stroke:var(--line)'/>"
                  f"<text x='{W}' y='{yy - 2:.0f}' text-anchor='end'>{int(100 * y)} %</text>")
    for s in range(1, 115):
        v = ps.get(str(s), {})
        tot = sum(v.get(c, 0) for c, _ in CATS)
        p = v.get("en paire", 0) / tot if tot else 0
        h = (base - top) * p
        el.append(f"<rect x='{(s - 1) * bw + 0.5:.1f}' y='{base - h:.1f}' width='{bw - 1:.1f}' height='{max(h, 0.5):.1f}' "
                  f"style='fill:var(--s1)'><title>sourate {s} : {100 * p:.0f} % de {tot:,} cases</title></rect>")
        if s in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 114):
            el.append(f"<text x='{(s - 0.5) * bw:.1f}' y='{base + 14}' text-anchor='middle'>{s}</text>")
    return f"<div class='wrap'><svg class='chart' width='{W}' height='{H}' viewBox='0 0 {W} {H}'>{''.join(el)}</svg></div>"


def _exemples(ex: list[dict], col: str) -> str:
    if not ex:
        return "<p class='small'>Aucun exemple.</p>"
    rows = "".join(f"<tr><td class='ar'>{E(x['a'])}<div class='refs'>{E(x['refs_a'])}</div></td>"
                   f"<td class='ar'>{E(x['b'])}<div class='refs'>{E(x['refs_b'])}</div></td>"
                   f"<td class='n'>{x.get('n', '')}</td></tr>" for x in ex)
    return f"<div class='wrap'><table><tr><th>texte 1</th><th>texte 2</th><th>{E(col)}</th></tr>{rows}</table></div>"


def page(out: dict) -> str:
    s, a, so = out["souple"], out["aya"], out["sondes"]
    lig = ""
    for nom, c in (("segments souples", s), ("versets", a)):
        for c_, _ in CATS:
            lig += (f"<tr><td>{E(nom)}</td><td>{E(c_)}</td><td class='n'>{c['cases'].get(c_, 0):,}</td>"
                    f"<td class='n'>{_pc(c['cases'].get(c_, 0), c['cases_total'])}</td>"
                    f"<td class='n'>{c['mots'].get(c_, 0):,}</td><td class='n'>{_pc(c['mots'].get(c_, 0), c['mots_total'])}</td>"
                    f"<td class='n'>{c['versets'].get(c_, 0):,}</td><td class='n'>{_pc(c['versets'].get(c_, 0), c['versets_total'])}</td></tr>")
    vues = "".join(f"<li>vue « {E({'formule': 'partage'}.get(v, v))} » : {s['cases'].get('vue ' + v, 0):,} cases ({_pc(s['cases'].get('vue ' + v, 0), s['cases_total'])})</li>"
                   for v in ("variation", "formule", "a_verifier"))
    b, c, sv, r = so["bases"], so["coupure"], so["surveilles"], so["racines"]
    corps = f"""
<h1>Couverture du Coran et paires manquées (M-42)</h1>
<p>Combien du Coran les paires touchent-elles, et quelles paires la porte peut-elle manquer ? Description, sans test.
Une <b>case</b> est un mot du texte (la واو collée comptée à part, D-02), basmala exclue. Un mot ou un verset est rangé
dans la meilleure catégorie qui le touche (« en paire » d'abord). Code {E(out['code'])}, {E(out['date'])}. Toutes les
références s'ouvrent sur le texte du verset (cliquer).</p>
<h2>1. La part du Coran touchée</h2>
{_pile("Segments souples : les cases du Coran", s['cases'], s['cases_total'])}
{_pile("Versets pris comme textes : les cases du Coran", a['cases'], a['cases_total'])}
{_legende()}
<div class='wrap'><table><tr><th>découpage</th><th>catégorie</th><th>cases</th><th>part</th><th>mots</th><th>part</th>
<th>versets touchés</th><th>part</th></tr>{lig}</table></div>
<p class='small'>Segments souples : {s['segments']:,} segments, {s['textes']:,} textes différents, {s['textes_en_paire']:,} textes
dans au moins une des {s['fiches']:,} paires de la porte. Par vue (un segment peut être dans plusieurs) :</p><ul>{vues}</ul>
{_sourates(s['par_sourate'])}
<h2>2. Les paires qu'on peut manquer : quatre sondes</h2>
<h3>(a) Par bases : des mots qui ne diffèrent que d'une lettre collée ou d'un pronom</h3>
<p>La porte compte des formes identiques ; <bdi class='ar'>عَلِيم</bdi> et <bdi class='ar'>عَلِيما</bdi> n'y sont pas un mot
commun. Refaite sur les bases, la porte 1 compte {b['paires_bases']:,} paires ; <b>{b['nouvelles']:,}</b> n'étaient pas dans
la porte par formes, dont <b>{b['nouvelles_variation']:,}</b> où au moins la moitié des bases du plus long texte sont
communes (des « variations » qu'on ne voit qu'aux bases). Les plus proches :</p>
{_exemples(b['exemples'], 'part des bases communes')}
<h3>(e) Par racines : le même ensemble des صيغ (M-44)</h3>
<p>Chaque mot est écrit par sa racine quand il en a une. La porte 1 refaite ainsi compte {r['paires_racines']:,} paires ;
{r['nouvelles']:,} n'étaient ni dans la porte par formes, ni dans la porte par bases. Sur les {r['paires']:,} paires (textes
d'au moins 4 cases) qui entrent par les bases ou par les racines mais pas par les formes, combien ont la moitié des mots
du plus long texte alignés :</p>
<ul><li>en comptant les seules formes identiques (تطابق) : <b>{r['formes']:,}</b> ;</li>
<li>en comptant aussi les mots de même base (une lettre ou un pronom) : <b>{r['bases']:,}</b> ;</li>
<li>en comptant aussi les mots de même racine, autre صيغة : <b>{r['racines']:,}</b>, dont {r['seulement_par_la_racine']:,}
grâce à la racine seule. Les plus proches :</li></ul>
{_exemples(r['exemples'], 'part des mots alignés (formes, bases, racines)')}
<h3>(b) Les textes trop courts</h3>
<p>{so['courts']['textes']:,} textes de 2 ou 3 cases ({so['courts']['occurrences']:,} occurrences) n'entrent jamais dans une paire
(M-03) ; ils ne sont vus que par les cadres courts (lot 4) et les أجزاء. Parmi eux, <b>{so['courts']['paires_une_zone']:,}</b>
paires ne diffèrent que par une seule zone avec au moins 2 mots identiques (elles servent déjà à construire les cadres
courts, mais ne sont montrées nulle part comme paires), et {so['courts']['paires_par_base']:,} de plus le feraient en
comptant les mots de même base. Les plus répétées :</p>
{_exemples(so['courts']['exemples'], '')}
<h3>(c) Des paires faites seulement de mots surveillés</h3>
<p>{sv['paires']:,} paires de textes d'au moins 4 cases ont au moins 4 formes communes, mais pas 4 mots comptés : leurs
mots communs sont des mots surveillés (<bdi class='ar'>و</bdi>, <bdi class='ar'>مِن</bdi>, <bdi class='ar'>ٱللَّه</bdi>…)
hors de toute suite commune. Celles qui ont le plus de formes communes :</p>
{_exemples(sv['exemples'], 'formes communes')}
<h3>(d) La coupure des segments</h3>
<p>Sur les {c['paires_versets']:,} paires de la porte des versets, <b>{c['sans_segments_en_paire']:,}</b> n'ont aucun couple de
segments en paire (dont {c['dont_variation']:,} de la vue « variation ») : la ressemblance passe par-dessus une pause, ou
se dilue quand le verset est coupé. Les {c['dont_variation']:,} de la vue « variation » :</p>
{_exemples(c['exemples_variation'], 'mots identiques / plus long')}
<details><summary class='small'>Les autres (vue « partage » ou « à vérifier »), les plus proches</summary>
{_exemples(c['exemples'], 'mots identiques / plus long')}</details>
<p class='small'>Données : <code>tables/couverture.json</code> (calcul : <code>python -m etude.calcul_couverture</code>).</p>"""
    return _page("Couverture du Coran", corps)
