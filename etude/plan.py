"""Le plan des pages : étages, navigation, accueil en carte, archives (JOURNAL M-51). Présentation seulement."""

from __future__ import annotations

import html
import json

E = html.escape

# étage -> pages, dans l'ordre de lecture ; (fichier, nom court, à quoi elle sert, existe aussi en versets)
NIVEAUX = [   # M-73 (décision de l'auteur, 2026-12-12) : décrire d'abord, analyser ensuite ; le contrôle traverse les deux
    ("description", "Niveau 1 · Décrire",
     "Ce qui se lit sur une paire ou un texte, avec les seules notions du document (forme, racine) : ce qui est commun, ce "
     "qui change, où ; qui va avec qui."),
    ("analyse", "Niveau 2 · Analyser",
     "Ce qui met beaucoup de paires ensemble pour en tirer une régularité, toujours comparée au hasard. Deux chemins : "
     "celui des familles, celui des parties communes."),
    ("controle", "Contrôle", "Vos jugements à l'aveugle ; le hasard est une marque sur chaque page."),
    ("archives", "Archives", "Les premiers essais et les pages remplacées."),
]

ETAGES = [
    {"id": "paires", "niveau": "description", "nom": "Les paires",
     "phrase": "Deux textes presque identiques : comment on les trouve, comment on les range (vues, typologie), ce qui change dans leurs trous, ce qu'ils couvrent du Coran.",
     "pages": [
         ("typologie_souple.html", "Typologie", "une seule page : lire une paire en quatre questions, le tableau général, les formes avec leurs exemples, trous, natures, répétition (M-58, M-74, M-89)", True),
         ("vue_variation_souple.html", "Variations", "paires d'un même texte qui varie (au moins la moitié des mots identiques)", True),
         ("vue_formule_souple.html", "Partage", "paires qui partagent moins : formule partagée ou partage faible", True),
         ("vue_a_verifier_souple.html", "À vérifier", "paires de la seule porte 3 hors des sous-types passés dans « variation » (M-50)", True),
         ("mots_souple.html", "Mots", "les mots qui changent dans les trous, par natures et par lettres (M-61)", True),
         ("seconde_lecture_souple.html", "Seconde lecture (racine)", "la forme lue avec les couples de même racine d'un même trou, écrits [racine] ; à juger à l'aveugle (M-83)", False),
         ("structure_souple.html", "Mot seul au milieu", "la forme sans mot seul au milieu (règle (c)), mesurée à côté des règles (a) et (b) ; les mots seuls partagés gardés dans la description (M-87)", False),
         ("sortes_souple.html", "Sorte des mots", "la partie commune sans racine, à racine ou mêlée ; vos jugements par sorte ; la règle « sans racine » mesurée (M-84)", False),
         ("typologie_degrade.html", "Le dégradé des vues", "la carte continue des paires, les vues tracées dessus, vos jugements placés dessus (M-62)", False),
         ("portes_souple.html", "Porte", "comment les paires sont trouvées, et ce que le hasard en produit", True),
         ("couverture.html", "Couverture", "la part du Coran touchée par les paires, et les paires qu'on peut manquer", False)]},
    {"id": "suites", "niveau": "description", "nom": "Les parties communes",
     "phrase": "Ce qui revient à l'identique : les parties communes des paires (une fiche chacune), les formules, les أجزاء, les répétitions.",
     "pages": [
         ("parties_souple.html", "Parties communes", "une fiche par partie commune, en tableau coloré : ses textes, ce qui change autour, ses prolongements, ses familles (M-65, M-81)", True),
         ("formules_souple.html", "Formules", "l'inventaire des suites de mots qui reviennent : une fiche par formule (M-48)", True),
         ("ajza_souple.html", "أجزاء et cadres", "les أجزاء fermés et les cadres « x … y » à trou", True),
         ("squelettes_souple.html", "Squelettes", "tous les mots identiques dans le même ordre, petits mots isolés compris, cherchés dans tout le Coran contre le hasard (M-66)", False),
         ("repetitions.html", "Répétitions", "segments répétés tels quels : refrains et formules entières", False)]},
    {"id": "familles", "niveau": "description", "nom": "Les familles",
     "phrase": "Un même texte qui varie : les textes reliés de proche en proche par les paires « variation ». Une famille n'est pas une partie commune (M-76).",
     "pages": [
         ("familles_souple.html", "Familles", "familles de textes, noyaux, matrices et gabarits", True)]},
    {"id": "ensembles", "niveau": "description", "nom": "Les ensembles des صيغ",
     "phrase": "Le second moteur (M-49) : chaque racine et l'ensemble de ses صيغ, et ses substitutions dans les paires.",
     "pages": [
         ("ensembles.html", "Ensembles des صيغ", "une fiche par racine : ses صيغ, ses formes, ses substitutions dans les paires", False)]},
    {"id": "regles", "niveau": "analyse", "nom": "Chemin des familles",
     "phrase": "La famille → son cadre → les règles : dans chaque cadre, ce qui varie, ce qui ne varie jamais, ce qui va ensemble.",
     "pages": [
         ("cadres_souple.html", "Cadres des familles", "le cadre de chaque famille, cherché dans tout le Coran", True),
         ("reseau_souple.html", "Réseau", "flèches, axes et carrés des changements dans les familles", True),
         ("regles_souple.html", "Règles", "points de choix, liberté, liens, en pourcentages sur tout le Coran", True),
         ("catalogue_souple.html", "Catalogue", "une fiche par cadre : changements liés, indépendants, invariants", True),
         ("classes_souple.html", "Classes", "les mots qui se remplacent les uns les autres", True),
         ("cadres_courts_souple.html", "Cadres courts", "cadres des textes de 2 ou 3 mots, et leurs règles", True),
         ("surgeneration_souple.html", "Surgénération", "les règles apprises sur une moitié devinent-elles l'autre ?", True)]},
    {"id": "cases", "niveau": "analyse", "nom": "Chemin des parties communes",
     "phrase": "La partie commune → ses cases → les ensembles des صيغ où chaque case puise.",
     "pages": [
         ("cases.html", "Cases", "chaque case d'un cadre ou autour d'une formule, et les ensembles où elle puise", False)]},
    {"id": "validations", "niveau": "controle", "nom": "Validations",
     "phrase": "Vos jugements à l'aveugle, et ce qu'ils ont décidé.",
     "pages": [
         ("validations.html", "Validations", "les pages à remplir et leurs résultats", False),
         ("evaluation_description.html", "Revue de la description", "la description revue maillon par maillon : ses entrées, ses données (contrôles), ses problèmes, ce qui est proposé (M-93)", False),
         ("validation_m92_resultats.html", "M-92", "les paires A3 : 18 incertains sur 20 ; toutes ont la même forme (une ouverture, puis un mot partagé décalé)", False),
         ("validation_m83_resultats.html", "M-83", "deux écritures de ce qui est commun : la lecture par racine choisie 38 fois sur 40", False),
         ("validation_m67_resultats.html", "M-67", "les décisions revues : le seuil de 3 mots, le squelette", False),
         ("validation_m63_resultats.html", "M-63", "vos jugements évoluent-ils ? la zone incertaine", False),
         ("validation_m50_resultats.html", "M-50", "la vue « à vérifier », par sous-type", False),
         ("validation_m48_resultats.html", "M-48 bis", "le seuil de 3 mots de la formule", False),
         ("validation_m47_resultats.html", "M-47", "les portes « bases », « racines », « courte »", False),
         ("validation_resultats.html", "M-31", "les trois vues de la porte", False)]},
    {"id": "archives", "niveau": "archives", "nom": "Archives",
     "phrase": "Les premiers essais et les chiffres détaillés, gardés hors du chemin de lecture.",
     "pages": [
         ("archives.html", "Archives", "la liste des pages anciennes", False),
         ("chiffres.html", "Tous les chiffres", "le premier recensement (lots 1 et 2) et les résumés de chaque calcul", False),
         ("paires_souple.html", "Ancien recensement", "les paires du lot 1, avant la porte (caduc)", True)]},
]

RANGEES = [   # pages exploratoires rangées par le tri du 2026-12-04 (M-70) et par M-74 : (fichier, journal, objet, repris par)
    ("typologie_revue.html", "M-57", "revoir la typologie : la forme de ce que les paires partagent", "la typologie M-58"),
    ("typologie_contenus.html", "M-60", "forme et contenu : les paires réunies par partie commune identique", "les fiches des parties communes (M-64, M-65)"),
    ("portes_elargies.html", "M-45", "les portes par bases et par racines (essai)", "l'échelle des portes (M-46)"),
    ("arbres_souple.html", "M-39", "les arbres des suites qui partent d'un mot ou d'une formule", "M-49 et les prolongements des fiches (M-65)"),
    ("lecture_arbres_souple.html", "M-41", "trois arbres lus pas à pas", "M-49 et les prolongements des fiches (M-65)"),
    ("typologie_tableau.html", "M-59", "le tableau général de la typologie, sa lecture, les vues proposées", "la page unique de la typologie (M-74)"),
    ("typologie_exemples.html", "M-55", "la typologie en exemples", "la page unique de la typologie (M-74)"),
    ("fiches_essai.html", "M-78, M-80", "l'essai des fiches en tableaux colorés (six exemples)", "toutes les fiches des parties communes (M-81)"),
    ("variables_souple.html", "M-71, M-79", "l'essai de la répétition : contrôles au hasard des textes, lecture texte par texte et par paire, vos jugements par relation", "la quatrième question de la typologie (M-89)"),
]

ARCHIVES = [   # pages datées des premiers essais
    ("2026-11-13_exemple_inna_fi_dhalika.html", "M-04", "exemple travaillé : le cadre إِنّ فِى ذَٰلِك لَـ…"),
    ("2026-11-14_exemple_noyaux.html", "M-08", "découper une famille trop étendue en noyaux"),
    ("2026-11-15_M-11_zones.html", "M-11", "compter les zones de changement au lieu des opérations"),
    ("2026-11-15_mesure_carres.html", "M-10", "mesure des carrés du réseau"),
    ("2026-11-16_M-13_sac.html", "M-13", "le sac de mots : partage, ordre, dispersion"),
    ("2026-11-16_M-14_structure.html", "M-14", "mots fréquents comptés dans une structure commune"),
    ("2026-11-16_M-15_portes.html", "M-15", "la seconde porte"),
    ("2026-11-17_M-19_suites.html", "M-19", "suite « ancrée ou de 3 mots »"),
    ("2026-11-17_M-20_porte3.html", "M-20", "la porte 3, par la structure"),
    ("2026-11-22_etat_des_lieux.html", "M-38", "état des lieux du 22 novembre"),
]


def _carte() -> dict:
    """fichier (version segments) -> (id d'étage, nom de l'étage, nom de la page, description, a des versets)"""
    return {f: (e["id"], e["nom"], n, d, v) for e in ETAGES for f, n, d, v in e["pages"]}


NAV_CSS = """<style>
.nav{font-size:14px;border-bottom:1px solid var(--line,#ddd);padding-bottom:6px;margin-bottom:12px}
.nav .et{display:flex;flex-wrap:wrap;gap:4px 6px;margin-bottom:5px}
.nav .et a{padding:3px 9px;border-radius:12px;text-decoration:none;border:1px solid var(--line,#ddd);color:var(--ink,#111)}
.nav .et a.on{background:var(--s1,#2a78d6);border-color:var(--s1,#2a78d6);color:#fff}
.nav .sous{display:none;flex-wrap:wrap;gap:2px 14px}.nav .sous.on{display:flex}
.nav .sous a{text-decoration:none}.nav .sous a.on{font-weight:600;text-decoration:underline}
.nav .fil{font-size:12px;color:var(--ink2,#555);margin-top:4px}
.nav .niv{font-size:11px;color:var(--ink2,#555);align-self:center;margin-left:6px;text-transform:uppercase;letter-spacing:.04em}
</style>"""

NAV_JS = """<script>(function(){
var f=(location.pathname.split('/').pop()||'index.html'),fs=f.replace('_aya.html','_souple.html'),nav=document.currentScript.parentNode;
var a=nav.querySelector(".sous a[href='"+fs+"']");
if(!a){var e0=nav.querySelector(".et a[href='"+f+"']");if(e0)e0.classList.add('on');return}
var s=a.parentNode;s.classList.add('on');a.classList.add('on');
var e=nav.querySelector(".et a[data-e='"+s.dataset.e+"']");if(e)e.classList.add('on');
var fil=nav.querySelector('.fil'),t=(e?e.textContent+' › ':'')+a.textContent+(a.title?' — '+a.title:'');
fil.textContent=t;
if(a.dataset.v){var aya=f.indexOf('_aya.html')>0,l=document.createElement('a');
 l.href=aya?fs:fs.replace('_souple.html','_aya.html');l.textContent=aya?'voir en segments souples':'voir en versets';
 fil.appendChild(document.createTextNode(aya?' (en versets) · ':' (en segments souples) · '));fil.appendChild(l)}
})();</script>"""


NIV_COURT = {"description": "décrire", "analyse": "analyser", "controle": "contrôle", "archives": ""}


def nav() -> str:
    et = ""
    for niv, _, _ in NIVEAUX:
        es = [e for e in ETAGES if e["niveau"] == niv]
        if es:
            et += (f"<span class='niv'>{E(NIV_COURT[niv])}</span>" if NIV_COURT[niv] else "") + "".join(
                f"<a data-e='{e['id']}' href='{e['pages'][0][0]}'>{E(e['nom'])}</a>" for e in es)
    sous = "".join(f"<div class='sous' data-e='{e['id']}'>" + "".join(
        f"<a href='{f}' title='{E(d)}'{' data-v=1' if v else ''}>{E(n)}</a>" for f, n, d, v in e["pages"]) + "</div>"
        for e in ETAGES)
    return (f"<nav class='nav'>{NAV_CSS}<div class='et'><a href='index.html'>Accueil</a><a href='etat.html'>État de l'étude</a>"
            f"{et}</div>{sous}"
            f"<div class='fil'></div>{NAV_JS}</nav>")


def _n(x) -> str:
    return f"{x:,}".replace(",", " ") if isinstance(x, (int, float)) else "—"


def chiffres_etages(j: dict) -> dict[str, str]:
    """Une ligne de chiffres par étage, lue dans journal_calcul.json (segments souples)."""
    g = lambda k: (j.get(k) or {}).get("souple") or {}  # noqa: E731
    p, fo, aj, rs, rg, ct, l2 = g("lot1bis"), g("formules"), g("ajza"), g("reseau"), g("regles"), g("catalogue"), g("lot2")
    en, ca = j.get("ensembles") or {}, j.get("cases") or {}
    return {
        "paires": f"{_n(p.get('fiches'))} paires : {_n(p.get('vue_variation'))} variations, {_n(p.get('vue_formule'))} en partage, "
                  f"{_n(p.get('vue_a_verifier'))} à vérifier",
        "suites": f"{_n(fo.get('formules'))} formules (et {_n(fo.get('courtes'))} courtes), {_n(aj.get('ajza'))} أجزاء fermés, "
                  f"{_n(aj.get('cadres'))} cadres « x … y »",
        "familles": f"{_n(l2.get('groupes'))} familles ({_n(l2.get('textes_groupes'))} textes), {_n(l2.get('noyaux'))} noyaux",
        "regles": f"réseau : {_n(rs.get('fleches'))} flèches, {_n(rs.get('carres'))} carrés ; {_n(rg.get('cadres'))} cadres, "
                  f"{_n(rg.get('points_de_choix'))} points de choix ; catalogue : {_n(ct.get('fiches'))} fiches, "
                  f"{_n(ct.get('invariants'))} invariants",
        "ensembles": (f"{_n(en.get('racines'))} racines, {_n(en.get('sigha'))} صيغ ; {_n(en.get('racines_en_substitution'))} "
                      f"racines substituées dans les paires" if en else "page du second moteur (M-52)"),
        "cases": (f"{_n((ca.get('cadre') or {}).get('cases'))} cases de cadres, "
                  f"{_n((ca.get('formule') or {}).get('cases'))} autour des formules" if ca else "—"),
        "validations": "huit validations faites : M-31, M-47, M-48 bis, M-50, M-63, M-67, M-83, M-92",
        "archives": "rien n'est perdu : tout reste consultable",
    }


def page_carte(j: dict) -> str:
    from .pages import page
    ch = chiffres_etages(j)
    blocs, i = [], 0
    for niv, titre, phrase in NIVEAUX:
        cartes = []
        for e in (e for e in ETAGES if e["niveau"] == niv):
            i += 1
            liens = "".join(f"<li><a href='{f}'><b>{E(n)}</b></a> — {E(d)}"
                            + (f" <span class='small'>(<a href='{f.replace('_souple.html', '_aya.html')}'>en versets</a>)</span>" if v else "")
                            + "</li>" for f, n, d, v in e["pages"])
            cartes.append(f"<section class='carte'><h2><span class='num'>{i}</span> {E(e['nom'])}</h2><p>{E(e['phrase'])}</p>"
                          f"<p class='ch'>{E(ch.get(e['id'], ''))}</p><ul>{liens}</ul></section>")
        blocs.append(f"<section class='niveau n-{niv}'><h2 class='tn'>{E(titre)}</h2><p>{E(phrase)}</p>"
                     f"<div class='cartes'>{''.join(cartes)}</div></section>")
    corps = f"""
<style>.cartes{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}}
.carte{{border:1px solid var(--line);border-radius:8px;padding:4px 14px 8px}}.carte h2{{margin:10px 0 4px;font-size:17px}}
.carte .num{{display:inline-block;width:22px;height:22px;border-radius:11px;background:var(--s1);color:#fff;text-align:center;font-size:13px;line-height:22px;margin-right:4px}}
.carte .ch{{font-size:13px;color:var(--ink);background:var(--soft);border-radius:4px;padding:3px 6px}}
.carte ul{{padding-left:18px;margin:6px 0}}.carte li{{font-size:14px;color:var(--ink2);margin:3px 0}}
.niveau{{margin:22px 0 8px}}.niveau .tn{{font-size:20px;border-bottom:2px solid var(--s1);padding-bottom:4px}}
.n-controle .tn,.n-archives .tn{{border-color:var(--line)}}</style>
<h1>Étude des المتشابهات dans tout le Coran</h1>
<p><b>Pour commencer : <a href='etat.html'>l'état de l'étude</a></b> (ce qui est décidé, la typologie en un
tableau, vos validations, ce qui attend votre décision), sur une seule page.</p>
<p>L'étude se lit en deux niveaux (M-73) : d'abord <b>décrire</b> (les paires, leurs parties communes, les familles,
les ensembles des صيغ), puis <b>analyser</b> (le chemin des familles jusqu'aux règles ; le chemin des parties communes
jusqu'aux cases). Le contrôle (vos validations, le hasard) traverse les deux. Chaque page a en haut la ligne des étages,
les pages de l'étage où vous êtes, et une phrase qui dit à quoi elle sert. Chiffres des segments souples ; chaque page existe aussi, quand c'est le cas, en versets. Calcul du
{E(str(j.get('date', '')))}, code {E(str(j.get('code', '')))}.</p>
{''.join(blocs)}
<p class='small'>Tables complètes : <code>sorties/tables/</code> (CSV). Le calcul : <code>lancer.bat</code> ; les pages
sans recalcul : <code>ouvrir_pages.bat</code>.</p>"""
    return page("Étude des المتشابهات", corps)


def page_archives() -> str:
    from .pages import page
    lignes = "".join(f"<tr><td>{E(m)}</td><td><a href='{f}'>{E(f)}</a></td><td>{E(d)}</td></tr>" for f, m, d in ARCHIVES)
    rangees = "".join(f"<tr><td>{E(m)}</td><td><a href='{f}'>{E(f)}</a></td><td>{E(d)}</td><td>{E(r)}</td></tr>"
                      for f, m, d, r in RANGEES)
    corps = f"""
<h1>Archives</h1>
<p>Pages des premiers essais et chiffres détaillés. Elles restent justes pour le moment où elles ont été faites, mais
le chemin de lecture passe par l'accueil.</p>
<ul><li><a href='chiffres.html'><b>Tous les chiffres</b></a> : le premier recensement (lots 1 et 2) et les résumés de
chaque calcul (l'ancien accueil).</li>
<li><a href='paires_souple.html'><b>Ancien recensement</b></a> (<a href='paires_aya.html'>versets</a>) : les paires du
lot 1, avant la porte (caduc depuis M-16).</li></ul>
<h2>Pages exploratoires rangées (tri du 2026-12-04, M-70)</h2>
<p>Leur travail est repris ailleurs ; elles restent justes pour le moment où elles ont été faites.</p>
<div class='wrap'><table><tr><th>journal</th><th>page</th><th>objet</th><th>repris par</th></tr>{rangees}</table></div>
<h2>Essais datés</h2>
<div class='wrap'><table><tr><th>journal</th><th>page</th><th>objet</th></tr>{lignes}</table></div>"""
    return page("Archives", corps)


def ecrire(sorties) -> None:
    """Accueil (si le journal du calcul existe) et archives, sans recalcul."""
    jf = sorties / "journal_calcul.json"
    if jf.exists():
        (sorties / "index.html").write_text(page_carte(json.loads(jf.read_text(encoding="utf-8"))), encoding="utf-8")
    (sorties / "archives.html").write_text(page_archives(), encoding="utf-8")
    from . import etat
    (sorties / "etat.html").write_text(etat.page_etat(sorties), encoding="utf-8")
