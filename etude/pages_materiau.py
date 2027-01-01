"""La page « Le matériau » (M-95, décision M-93 (1)) : ce que la description décrit et comment on l'obtient, en une
page. Présentation seulement : les chiffres sont lus dans `journal_calcul.json`, `tables/description_*.csv` et
`tables/couverture.json`."""

from __future__ import annotations

import collections
import csv
import json

from . import trace
from .pages import E, nb, page

PORTES = [   # (porte, ce qu'elle demande) : portes.py, M-16, M-20, M-46
    ("1", "au moins 4 mots communs comptés, où qu'ils soient ; un mot surveillé (sans racine, ou présent dans au moins "
          "2 % des textes) ne compte que pris dans une suite commune d'au moins 2 mots identiques (M-16)"),
    ("2", "une seule zone de changement, tout le reste identique et à la même place (le plus court texte a au moins 4 "
          "mots, dont au moins 3 identiques) (M-16) ; si le plus court n'a que 2 ou 3 mots : au moins 2 identiques, dont un "
          "mot non surveillé, et la moitié du plus long texte (M-117)"),
    ("1+2", "les deux à la fois"),
    ("3", "seulement par la porte 3 : au plus deux zones de toute taille, le reste identique, au moins la moitié des mots "
          "identiques (M-20)"),
    ("bases", "l'échelle : les mots alignés identiques ou de même base font la moitié du plus long texte (M-46)"),
    ("racines", "l'échelle : en comptant aussi les mots de même racine (M-46)"),
    ("jugée", "aucune porte : vous les avez acceptées comme متشابهات dans ce que les portes laissent (M-138 à M-146)"),
]
NOMS_D = {"souple": "segments souples", "aya": "versets"}


def _lire(sorties, d: str) -> list[dict]:
    p = sorties / "tables" / f"fiches_{d}.csv"
    if not p.exists():
        return []
    csv.field_size_limit(10 ** 9)
    with open(p, encoding="utf-8-sig", newline="") as f:
        return [{"porte": x["porte"], "a": len(x["texte_a"].split()), "b": len(x["texte_b"].split()), "degre": x.get("degre")} for x in csv.DictReader(f)]


LONGUEURS = (("2 ou 3", 2, 3), ("4", 4, 4), ("5", 5, 5), ("6", 6, 6), ("7 à 10", 7, 10), ("11 et plus", 11, 10 ** 6))
PARTS = (("moins d'un quart", 0, .25), ("d'un quart à la moitié", .25, .5), ("de la moitié aux trois quarts", .5, .75), ("trois quarts et plus", .75, 1.01))


def _deux_tableaux(ps: dict[str, list[dict]]) -> str:
    """Les paires selon la longueur du plus court texte, et selon la part de mots identiques (venus de la page « Porte », M-141)."""
    def tab(titre, lignes, de):
        lig = "".join(f"<tr><td>{E(n)}</td>" + "".join(f"<td class='n'>{nb(sum(de(x, a, b) for x in ps[d]))}</td>" for d in ("souple", "aya")) + "</tr>" for n, a, b in lignes)
        return f"<div class='wrap'><table><tr><th>{titre}</th><th class='n'>segments</th><th class='n'>versets</th></tr>{lig}</table></div>"
    if not any(ps.values()):
        return ""
    return (tab("mots du plus court texte", LONGUEURS, lambda x, a, b: a <= min(x["a"], x["b"]) <= b)
            + tab("part de mots identiques, dans le plus long texte", PARTS, lambda x, a, b: a <= float(x["degre"] or 0) < b))


def page_materiau(sorties) -> str:
    jf, cf = sorties / "journal_calcul.json", sorties / "tables" / "couverture.json"
    j = json.loads(jf.read_text(encoding="utf-8")) if jf.exists() else {}
    cv = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() else {}
    res = j.get("resultats") or {}
    s = trace.sources()
    t, a = s.get("texte", {}), s.get("annotation", {})
    ps = {d: _lire(sorties, d) for d in ("souple", "aya")}
    pt = {d: collections.Counter(x["porte"] for x in ps[d]) for d in ps}
    lignes_portes = "".join(
        f"<tr><td><b>{E(p)}</b></td><td>{E(txt)}</td><td class='n'>{nb(pt['souple'].get(p, 0))}</td>"
        f"<td class='n'>{nb(pt['aya'].get(p, 0))}</td></tr>" for p, txt in PORTES)
    total = f"<tr><td></td><td><b>toutes les paires décrites</b></td><td class='n'><b>{nb(sum(pt['souple'].values()))}</b></td>" \
            f"<td class='n'><b>{nb(sum(pt['aya'].values()))}</b></td></tr>"

    def r(d, k):
        return nb((res.get(d) or {}).get(k)) if (res.get(d) or {}).get(k) is not None else "—"
    lignes_textes = "".join(
        f"<tr><td>{NOMS_D[d]}</td><td class='n'>{r(d, 'segments')}</td><td class='n'>{r(d, 'textes')}</td>"
        f"<td class='n'>{r(d, 'repetes')}</td><td class='n'>{r(d, 'occurrences_repetees')}</td>"
        f"<td class='n'>{r(d, 'refrains')}</td><td class='n'>{r(d, 'formules')}</td></tr>" for d in ("souple", "aya"))
    cs = cv.get("souple") or {}
    couv = (f"<p>En segments souples, {nb(cs.get('textes_en_paire'))} textes sur {nb(cs.get('textes'))} sont dans au moins "
            f"une paire. Le détail (la part des mots, des cases, des versets touchés ; les paires qu'on peut manquer) : "
            f"<a href='couverture.html'>la couverture</a> (calculée le {E(str(cv.get('date', '')))}, code "
            f"{E(str(cv.get('code', '')))}).</p>" if cs else "<p><a href='couverture.html'>La couverture</a>.</p>")
    corps = f"""
<h1>Le matériau</h1>
<p>Ce que la description décrit, et comment on l'obtient. Rien ici n'est une classe : ce sont les données, la forme des
mots, les découpages et la façon de trouver les paires. La description elle-même : <a href='registre_souple.html'>les
paires</a> (le registre) et <a href='ensembles.html'>les racines</a>.</p>

<h2>1. Le texte et son annotation</h2>
<div class='wrap'><table>
<tr><th></th><th>source</th><th>empreinte SHA-256 du fichier lu</th></tr>
<tr><td>texte</td><td>{E(t.get('nom', ''))} ; lu sans jamais être modifié (règles 1 et 2 du projet)</td><td class='small'><code>{E(t.get('empreinte', ''))}</code></td></tr>
<tr><td>annotation</td><td>{E(a.get('nom', ''))} ; lue pour la racine et la base de chaque mot</td><td class='small'><code>{E(a.get('empreinte', ''))}</code></td></tr>
</table></div>
<p class='small'>Provenance, licences et dates de téléchargement : <code>data/SOURCES.md</code> du projet. La basmala en tête
des sourates est mise à part (elle n'est un verset qu'en 1:1).</p>

<h2>2. La forme d'un mot</h2>
<ul>
<li>Le mot est pris <b>tel qu'écrit</b> : un pronom ou une lettre collés restent dans le mot (<span class='ar-i'>لَقَٰدِرُون، لَه، عَلَيْه</span>) ;
<span class='ar-i'>قَوْم</span> et <span class='ar-i'>ٱلْقَوْم</span> sont deux
formes (D-02).</li>
<li>Seule la <b>واو</b> collée en tête de mot est un mot à part : <span class='ar-i'>و يَقْدِر</span>
(D-02).</li>
<li>Le الشكل intérieur est gardé (<span class='ar-i'>يَقْدِر</span> et
<span class='ar-i'>يُقَدِّر</span> sont deux formes) ; les signes de récitation et de pause sont ôtés
(D-03).</li>
<li>La <b>voyelle finale</b> est mise à part, comme celle du pronom en ه qui la suit (D-04).</li>
<li>De l'annotation, on lit seulement la <b>racine</b> d'un mot (s'il en a une) et sa <b>base</b> (le mot sans ses lettres et
pronoms collés), dont se sert le comparateur.</li>
</ul>

<h2>3. Les découpages et les textes</h2>
<p>Deux découpages (M-01) : le <b>segment souple</b> (le verset coupé à ses pauses <span class='ar-i'>لازم، قلى، جائز، صلى</span>) et le
<b>verset</b>. Deux segments faits des mêmes formes dans le même ordre sont un seul <b>texte</b>, avec toutes ses
références (M-04). Un texte répété dans une seule sourate est un refrain ; d'une sourate à l'autre, une formule
entière.</p>
<div class='wrap'><table><tr><th>découpage</th><th class='n'>segments</th><th class='n'>textes</th><th class='n'>textes répétés</th>
<th class='n'>leurs occurrences</th><th class='n'>refrains</th><th class='n'>formules entières</th></tr>{lignes_textes}</table></div>
<p class='small'>Les textes répétés, un par un : <a href='repetitions.html'>les répétitions</a>.</p>

<h2>4. La porte : comment les paires sont trouvées</h2>
<p>La porte dit quelles paires de textes on décrit ; elle ne conclut rien (M-16). Une paire est notée par les portes 1
et 2 qui l'acceptent ; sinon par la porte 3 ; sinon par l'échelle (bases, puis racines).</p>
<div class='wrap'><table><tr><th>porte</th><th>ce qu'elle demande</th><th class='n'>segments souples</th><th class='n'>versets</th></tr>
{lignes_portes}{total}</table></div>
{_deux_tableaux(ps)}
<p class='small'>Ce que les portes laissent : <a href='dehors.html'>ce qui reste dehors</a> ; ce qu'elles manquent, et que vous avez en partie
fait entrer : <a href='manquantes.html'>la même suite de mots</a>, <a href='cas_limites.html'>les mêmes racines</a> (M-148, M-151).</p>
<p class='small'>Après les portes, un tri (M-135 à M-146) : une paire qui ne tient qu'à une formule, à un moule de حروف ou à des mots trop éloignés quitte le registre et se lit dans
<a href='formules_souple.html'>Formules</a>, <a href='moules_mixtes.html'>Moules mixtes</a>, <a href='inverses_juger.html'>Ordre inverse</a> ou <a href='epars_tri.html'>Ce qui reste, ce qui sort</a>. Rien n'est perdu.</p>

<h2>5. La couverture</h2>
{couv}"""
    return page("Le matériau", corps)


def ecrire(sorties) -> None:
    (sorties / "materiau.html").write_text(page_materiau(sorties), encoding="utf-8")
