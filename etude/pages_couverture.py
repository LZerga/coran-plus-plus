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
    c, sv, cl, po = so["coupure"], so["surveilles"], so["court_long"], so["porte"]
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
<h2>2. Ce que la porte a changé</h2>
<p>Trois décisions pèsent sur ces chiffres : la relue sans les حروف libres a fait entrer {po['relue']:,} paires (M-109) ; les
{po['structures']:,} structures de حروف ne sont plus des paires (M-113), et les {po['textes_seulement_en_structure']:,} textes qui
n'étaient en paire que par elles sont comptés dans une autre catégorie ; {po['formule_seule']:,} paires ne partagent qu'une
formule (M-115) : elles comptent ici comme des paires, même si le registre les montre par leur formule.</p>
<h2>3. Les paires qui restent hors de la porte</h2>
<p>Quatre façons connues de rester dehors ; il peut y en avoir d'autres. Les mots de même base ou de même racine n'en font
plus partie : l'échelle les prend depuis M-46.</p>
<h3>(a) Un texte de 2 ou 3 cases et un texte bien plus long</h3>
<p>La porte « une zone » prend un texte court quand la moitié du plus long est identique (M-117). <b>{cl['paires']:,}</b> paires à
une zone, avec 2 mots identiques ou plus, restent en dessous. Elles sont toutes dans
<code>tables/court_long_souple.csv</code>. Les plus proches :</p>
{_exemples(cl['exemples'], 'mots identiques / plus long')}
<h3>(b) Deux textes courts</h3>
<p>{so['courts']['textes']:,} textes ont 2 ou 3 cases ({so['courts']['occurrences']:,} occurrences). La porte « une zone » prend
{so['courts']['pris']:,} paires dont un texte au moins est court. <b>{so['courts']['paires']:,}</b> paires de deux textes courts à une
zone restent dehors : leurs mots identiques sont tous des mots surveillés.</p>
{_exemples(so['courts']['exemples'], '')}
<h3>(c) Des paires faites seulement de mots surveillés</h3>
<p>{sv['paires']:,} paires de textes d'au moins 4 cases ont au moins 4 formes communes, mais pas 4 mots comptés : leurs
mots communs sont des mots surveillés (<bdi class='ar'>و</bdi>, <bdi class='ar'>مِن</bdi>, <bdi class='ar'>ٱللَّه</bdi>…)
hors de toute suite commune. Celles qui ont le plus de formes communes :</p>
{_exemples(sv['exemples'], 'formes communes')}
<h3>(d) La coupure des segments</h3>
<p>Sur les {c['paires_versets']:,} paires de la porte des versets, <b>{c['sans_segments_en_paire']:,}</b> n'ont aucun couple de
segments en paire : la ressemblance passe par-dessus une pause, ou se dilue quand le verset est coupé. Les
<b>{c['dont_variation']:,}</b> de la vue « variation » sont signalées dans le registre des segments, en tête de leurs versets
(M-117) :</p>
{_exemples(c['exemples_variation'], 'mots identiques / plus long')}
<details><summary class='small'>Les autres (vue « partage » ou « à vérifier »), les plus proches</summary>
{_exemples(c['exemples'], 'mots identiques / plus long')}</details>
<p class='small'>Données : <code>tables/couverture.json</code> (calcul : <code>python -m etude.calcul_couverture</code>).</p>"""
    return _page("Couverture du Coran", corps)
