"""Le plan des pages : étages, navigation, accueil en carte, archives (JOURNAL M-51). Présentation seulement."""

from __future__ import annotations

import html
import json
import re

E = html.escape

# étage -> pages, dans l'ordre de lecture ; (fichier, nom court, à quoi elle sert, existe aussi en versets)
NIVEAUX = [   # M-73, M-91, M-93 (1) : décrire d'abord, analyser ensuite ; le contrôle traverse les deux
    ("description", "Niveau 1 · Décrire",
     "Un objet à la fois (un texte, une paire, une racine), avec les seules notions du document (forme, racine) : tout ce "
     "qui est commun, ce qui diffère, où ; sans classe ni seuil (M-91, M-93)."),
    ("analyse", "Niveau 2 · Analyser",
     "Ce qui range ou regroupe les paires (la typologie, les vues, les parties communes, les familles) pour en tirer des "
     "régularités, par la seule logique interne du texte (M-96). Deux chemins : celui des familles, celui des parties communes."),
    ("controle", "Contrôle", "Vos jugements à l'aveugle, et la revue de la description."),
    ("archives", "Archives", "Les premiers essais et les pages remplacées."),
]

ETAGES = [
    {"id": "materiau", "niveau": "description", "nom": "Le matériau",
     "phrase": "Ce que l'on décrit : le texte et son annotation, la forme des mots, les découpages, les textes et leurs répétitions, la porte qui trouve les paires, la couverture.",
     "pages": [
         ("materiau.html", "Le matériau", "la source, la forme, les découpages, les textes, la porte, la couverture, en une page (M-93 (1))", False),
         ("composition.html", "Composition des mots", "chaque mot en trois cases (lettres collées avant, base, pronoms après) ; tous les schémas rencontrés, un segment mot par mot (M-99)", False),
         ("revue_portes.html", "Revue critique de la porte", "où les portes se chevauchent, ce que « paire » réunit, les seuils fragiles, vos jugements par porte (M-117)", False),
         ("essai_m119.html", "Mots épars et pause", "les paires de mots communs épars : leurs mots sont-ils proches ? ce que la pause cache entre deux versets ; racines et حروف, tout le Coran ou les paires (M-119)", False),
         ("essai_m116.html", "Essai M-116", "vos questions sur les portes : les حروف à part, porte 2 et porte courte, le seuil de la porte 3, formes et racines, la couverture et les paires hors du tri ; mesuré avant la fusion des portes 2 et courte (M-117)", False),
         ("repetitions.html", "Répétitions", "les textes répétés tels quels : refrains et formules entières", False),
         ("couverture.html", "Couverture", "la part du Coran touchée par les paires, et les paires qu'on peut manquer", False),
         ("dehors.html", "Ce qui reste dehors", "les segments et les versets qu'aucune porte ne prend : combien, et leur lien le plus fort avec le reste du Coran (M-128)", False),
         ("manquantes.html", "Ce que les portes manquent", "chaque segment comparé à tous les autres, sans les portes : celles que vous avez acceptées sont entrées (M-142, M-144), les autres restent dehors (M-141)", False),
         ("dernieres.html", "La dernière recherche : à juger", "les textes courts qui ont les mêmes racines sous d'autres formes ou dans un autre ordre (M-148)", False),
         ("manquantes_trois.html", "Trois mots en commun", "les paires qui n'ont que trois mots de suite en commun : au registre ou dans « Formules », selon vos réponses (M-143, M-146)", False),
         ("dehors_juger.html", "Le dehors : à juger", "vos réponses sur les textes du dehors : le même moule, ou tout entier dans un autre texte (M-129)", False),
         ("dehors_autres.html", "D'autres متشابهات : à juger", "ce qui se ressemble encore sans être en paire : la même suite de mots, un texte tout entier dans un autre (M-139)", False)]},
    {"id": "segment", "niveau": "description", "nom": "Le segment seul",
     "phrase": "Le segment, unité de l'étude, regardé seul avant toute comparaison et écrit comme une formule : ses constantes (حروف), son moule, ce qui revient (M-111, M-114).",
     "pages": [
         ("segment_seul.html", "Le segment seul", "chaque segment écrit comme une formule : ce qui est fixe en toutes lettres (حروف, mots qui reviennent), ce qui varie par une lettre (X, Y, Z)", False)]},
    {"id": "paires", "niveau": "description", "nom": "Les paires",
     "phrase": "Le registre complet : chaque texte à sa place, sourate par sourate, avec toutes ses paires en couleur (ce qui est commun, ce qui diffère), sans classe (M-93 (1), M-95).",
     "pages": [
         ("registre_souple.html", "Registre", "les paires, par sourate, dans l'ordre du texte ; les paires « à vérifier (A3) » ; où lire celles qui en sont sorties (M-135)", True),
         ("inversions.html", "Les inversions", "les paires où deux voisins échangent leur place, réunies par échange : une propriété de la paire, pas une famille (M-145)", False),
         ("essai_m96.html", "Essai M-96", "vos deux questions : la base et la racine distinguées ; l'ordre inverse, cinq règles comparées, avec des exemples", False),
         ("essai_m108.html", "Essai M-108", "la porte relue avec la règle des حروف : les paires qui restent, sortent, entrent ; rien de changé", False),
         ("listes_m106.html", "Listes M-106", "les paires qui ne diffèrent que par des حروف ; les paires qui n'ont en commun que des حروف (toutes, en couleur)", False),
         ("essai_m104.html", "Essai M-104", "votre proposition : les حروف comptés seulement quand ils se répètent avec le mot ; mesure, rien de changé", False),
         ("essai_m98.html", "Essai M-98", "votre remarque : le mot de même racine pris loin de la partie commune ; avant et après, sur toutes les paires", False)]},
    {"id": "formules", "niveau": "description", "nom": "Les formules",
     "phrase": "À côté du registre (M-146) : les suites de mots qui reviennent, et les paires de textes qui n'ont en commun qu'une de ces suites.",
     "pages": [
         ("formules_souple.html", "Formules", "les paires qui ne tiennent qu'à une formule ou à une seule partie fixe (M-135, M-146) ; l'inventaire des suites de mots qui reviennent, une fiche par formule (M-48)", True)]},
    {"id": "epars", "niveau": "description", "nom": "Les mots épars",
     "phrase": "Les paires qui n'ont que des mots communs, sans suite de trois mots : décrites et rangées avant toute analyse ; lesquelles sont de vrais متشابهات (M-123 à M-125).",
     "pages": [
         ("epars_problemes.html", "Le rangement", "les paires de mots épars rangées par ce qu'elles ont en commun dans le même ordre ; la liste à part ; l'ordre inverse (M-124, M-125)", False),
         ("epars_tri.html", "Ce qui reste, ce qui sort", "vos réponses appliquées, paire par paire : ce qui reste dans le registre, ce qui en est sorti et où le lire (M-134, M-135)", False),
         ("epars_juger.html", "Équations à juger", "vos réponses, là où le lien est mince : ces groupes vont-ils ensemble ? (M-125, M-131)", False),
         ("versets_tri.html", "Versets : ce qui sort", "le même tri pour les paires de versets : celles qui sortent du registre des versets, toutes, en couleur (M-137)", False),
         ("inverses_juger.html", "Ordre inverse", "les mêmes mots dans l'ordre contraire : ce qui reste, ce qui sort, selon vos réponses (M-138, M-145)", False),
         ("versets_juger.html", "Versets à juger", "les paires de versets où tout est séparé, une par une : vont-ils ensemble ? (M-137)", False),
         ("epars_rangees.html", "Paires acceptées", "les paires à un mot plein que vous avez acceptées : par le mot plein, et par le moule (M-130)", False),
         ("moules.html", "Les moules", "leur typologie : de quoi le moule est fait, comment il se tient, où est le vide (M-125)", False),
         ("moules_mixtes.html", "Moules mixtes", "les moules sans mot plein : حروف et mots sans racine (M-125)", False),
         ("mots_epars.html", "Les groupes de mots", "une fiche par groupe de mots : ses textes en colonnes, les mots fixes et ce qui change entre eux (M-123)", False)]},
    {"id": "racines", "niveau": "description", "nom": "Les racines",
     "phrase": "Deux moteurs, un seul inventaire (M-121) : la racine en elle-même, dans tout le Coran ; la racine dans les paires, quelle صيغة en face de quelle autre.",
     "pages": [
         ("ensembles.html", "Les racines dans le Coran", "tout le Coran, sans les paires : ses bases, ses صيغ, toutes ses places, ses voisins (M-121)", False),
         ("racines_paires.html", "Les racines dans les paires", "les paires seulement : quelle صيغة en face de quelle autre, compté en paires et en endroits (M-121)", False)]},
    {"id": "huruf", "niveau": "description", "nom": "Les حروف",
     "phrase": "Deux moteurs, le même inventaire que les racines (M-122) : le حرف en lui-même, dans tout le Coran ; le حرف dans les paires, ce qu'il y devient.",
     "pages": [
         ("huruf_coran.html", "Les حروف dans le Coran", "tout le Coran, sans les paires : ses formes, toutes ses places, ses voisins, les autres حروف plus loin (M-122)", False),
         ("vue_huruf.html", "Les حروف dans les paires", "les paires seulement : commun, remplacé, en plus ; ce qui lui fait face, compté en paires et en endroits (M-108, M-122)", False),
         ("structures_huruf.html", "Structures de حروف", "les textes qui n'ont en commun que des حروف : plus des paires (M-113), rangés par moule (و مَا … إِلَّا …) ; le registre y renvoie", True)]},
    {"id": "typologie", "niveau": "analyse", "nom": "La typologie",
     "phrase": "Ranger les paires : la forme de ce qu'elles partagent, la composition, les trous et leurs natures, la répétition ; les vues de la porte (M-58, M-89, M-91).",
     "pages": [
         ("typologie_souple.html", "Typologie", "une seule page : lire une paire en cinq questions, le tableau général, les formes avec leurs exemples, trous, natures, répétition, un texte dans l'autre (M-58, M-74, M-89)", True),
         ("typologie_mots.html", "Typologie des mots", "le mot seul ; deux mots face à face, case par case (base, avant, après) ; le mot sans vis-à-vis (M-103)", False),
         ("vue_variation_souple.html", "Variations", "vue de la porte : paires d'un même texte qui varie (au moins la moitié des mots identiques)", True),
         ("vue_formule_souple.html", "Partage", "vue de la porte : paires qui partagent moins (formule partagée ou partage faible)", True),
         ("mots_souple.html", "Mots", "les mots qui changent dans les trous, par natures et par lettres (M-61)", True),
         ("seconde_lecture_souple.html", "Seconde lecture (racine)", "la forme lue avec les couples de même racine d'un même trou, écrits [racine] (M-83)", False),
         ("structure_souple.html", "Mot seul au milieu", "la forme sans mot seul au milieu (règle (c)), mesurée à côté des règles (a) et (b) (M-87)", False),
         ("sortes_souple.html", "Sorte des mots", "la partie commune sans racine, à racine ou mêlée ; vos jugements par sorte (M-84)", False),
         ("typologie_degrade.html", "Le dégradé des vues", "la carte continue des paires, les vues tracées dessus, vos jugements placés dessus (M-62)", False)]},
    {"id": "suites", "niveau": "analyse", "nom": "Les parties communes",
     "phrase": "Ce qui revient à l'identique : les parties communes des paires (une fiche chacune), les troncs, les أجزاء, les squelettes.",
     "pages": [
         ("parties_souple.html", "Parties communes", "une fiche par partie commune, en tableau coloré : ses textes, ce qui change autour, ses prolongements, ses familles (M-65, M-81)", True),
         ("troncs.html", "Troncs et branches", "la partie commune à deux étages : en haut la racine, en dessous chaque forme telle qu'elle est écrite (M-143)", False),
         ("ajza_souple.html", "أجزاء et cadres", "les أجزاء fermés et les cadres « x … y » à trou", True),
         ("squelettes_souple.html", "Squelettes", "tous les mots identiques dans le même ordre, petits mots isolés compris (M-66)", False)]},
    {"id": "familles", "niveau": "analyse", "nom": "Les familles",
     "phrase": "Un même texte qui varie : les textes reliés de proche en proche par les paires « variation ». Une famille n'est pas une partie commune (M-76).",
     "pages": [
         ("familles_souple.html", "Familles", "familles de textes, noyaux, matrices et gabarits", True),
         ("familles_huruf.html", "Familles avant / après les حروف", "les familles faites des paires qui se ressemblent par leurs mots (M-111) : ce qui se sépare, ce qui se rejoint", False)]},
    {"id": "regles", "niveau": "analyse", "nom": "Chemin des familles",
     "phrase": "La famille → son cadre → les règles : dans chaque cadre, ce qui varie, ce qui ne varie jamais, ce qui va ensemble.",
     "pages": [
         ("cadres_souple.html", "Cadres des familles", "le cadre de chaque famille, cherché dans tout le Coran", True),
         ("reseau_souple.html", "Réseau", "flèches, axes et carrés des changements dans les familles", True),
         ("regles_souple.html", "Règles", "points de choix, liberté, liens, en pourcentages sur tout le Coran", True),
         ("catalogue_souple.html", "Catalogue", "une fiche par cadre : changements liés, indépendants, invariants", True),
         ("classes_souple.html", "Classes", "les mots qui se remplacent les uns les autres", True),
         ("cadres_courts_souple.html", "Cadres courts", "cadres des textes de 2 ou 3 mots, et leurs règles", True)]},
    {"id": "cases", "niveau": "analyse", "nom": "Chemin des parties communes",
     "phrase": "La partie commune → ses cases → les ensembles des صيغ où chaque case puise.",
     "pages": [
         ("cases.html", "Cases", "chaque case d'un cadre ou autour d'une formule, et les ensembles où elle puise", False)]},
    {"id": "validations", "niveau": "controle", "nom": "Validations",
     "phrase": "Vos jugements à l'aveugle, et ce qu'ils ont décidé.",
     "pages": [
         ("validations.html", "Validations", "les pages à remplir et leurs résultats", False),
         ("controle_description.html", "Contrôles de la description", "la description arrêtée : tous les contrôles refaits, et chaque problème de la revue M-93 avec ce qui est fait (M-95)", False),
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
    ("vue_a_verifier_souple.html", "M-50, M-91", "la vue « à vérifier » (paires de la seule porte 3 hors des sous-types passés dans « variation »)", "la marque « à vérifier (A3) » du registre (M-95)"),
    ("variables_souple.html", "M-71, M-79", "l'essai de la répétition à trois variantes, lu texte par texte et par paire, vos jugements par relation", "la quatrième question de la typologie (M-89)"),
    ("evaluation_description.html", "M-93", "la revue de la description telle qu'elle était : la logique maillon par maillon, les données, les problèmes", "les contrôles de la description (M-95)"),
    ("surgeneration_souple.html", "M-29, M-96", "la surgénération : les règles apprises sur une moitié devinent-elles l'autre, comparées au hasard", "rien : rangée avec le hasard (M-96)"),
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
.nav{font-size:13.5px;border-bottom:1px solid var(--line,#ddd);padding:2px 0 8px;margin-bottom:14px}
.nav .et{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 4px;margin-bottom:4px}
.nav .et a{padding:3px 7px;text-decoration:none;color:var(--ink2,#555);border-bottom:2px solid transparent;margin:0}
.nav .et a:hover{color:var(--ink,#111)}
.nav .et a.on{color:var(--ink,#111);font-weight:600;border-bottom-color:var(--s1,#2a78d6)}
.nav .sous{display:none;flex-wrap:wrap;gap:2px 16px;padding:2px 7px}.nav .sous.on{display:flex}
.nav .sous a{text-decoration:none;margin:0;font-size:13px}.nav .sous a.on{font-weight:600;color:var(--ink,#111)}
.nav .fil{font-size:12px;color:var(--grey,#999);margin-top:3px;padding:0 7px}
.nav .niv{font-size:10.5px;color:var(--grey,#999);margin-left:12px;padding-left:12px;border-left:1px solid var(--line,#ddd);text-transform:uppercase;letter-spacing:.06em}
</style>"""

NAV_JS = """<script>(function(){
var f=(location.pathname.split('/').pop()||'index.html'),fs=f.replace('_aya.html','_souple.html'),nav=document.currentScript.parentNode;
var rm=f.match(/^registre_(souple|aya)_(\\d+)\\.html$/);if(rm)fs='registre_souple.html';
var a=nav.querySelector(".sous a[href='"+fs+"']");
if(!a){var e0=nav.querySelector(".et a[href='"+f+"']");if(e0)e0.classList.add('on');return}
var s=a.parentNode;s.classList.add('on');a.classList.add('on');
var e=nav.querySelector(".et a[data-e='"+s.dataset.e+"']");if(e)e.classList.add('on');
var fil=nav.querySelector('.fil'),t=(e?e.textContent+' › ':'')+a.textContent+(a.title?' — '+a.title:'');
fil.textContent=t;
if(a.dataset.v){var aya=rm?rm[1]==='aya':f.indexOf('_aya.html')>0,l=document.createElement('a');
 l.href=rm?'registre_'+(aya?'souple':'aya')+'_'+rm[2]+'.html':(aya?fs:fs.replace('_souple.html','_aya.html'));l.textContent=aya?'voir en segments souples':'voir en versets';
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
    return f"{x:,}".replace(",", "\u202f") if isinstance(x, (int, float)) else "—"


def _segment() -> str:
    """M-114 : la ligne de chiffres de l'étage « Le segment seul », lue dans tables/segment_seul.json."""
    from .chemins import SORTIES
    p = SORTIES / "tables" / "segment_seul.json"
    if not p.exists():
        return "—"
    s = json.loads(p.read_text(encoding="utf-8")).get("souple") or {}
    return (f"{_n(s.get('textes'))} segments distincts ; {_n(s.get('avec_repete', 0) + s.get('racine_seule', 0))} avec quelque chose "
            f"qui revient (des mots tels quels, ou une racine) ; {_n(s.get('moules_differents'))} moules")


def chiffres_etages(j: dict) -> dict[str, str]:
    """Une ligne de chiffres par étage, lue dans journal_calcul.json (segments souples)."""
    g = lambda k: (j.get(k) or {}).get("souple") or {}  # noqa: E731
    p, fo, aj, rs, rg, ct, l2 = g("lot1bis"), g("formules"), g("ajza"), g("reseau"), g("regles"), g("catalogue"), g("lot2")
    r, ds = g("resultats"), g("description")
    en, ca = j.get("ensembles") or {}, j.get("cases") or {}
    return {
        "materiau": f"{_n(r.get('textes'))} textes ({_n(r.get('segments'))} segments souples), {_n(p.get('fiches'))} paires "
                    f"trouvées par la porte",
        "segment": _segment(),
        "paires": (f"{_n(ds.get('paires'))} paires, toutes décrites, dont {_n(ds.get('paires_a3'))} « à vérifier (A3) »"
                   + (f" ; {_n(ds.get('paires_formule'))} montrées par leur formule" if ds.get("paires_formule") else "")
                   if ds else f"{_n(p.get('fiches'))} paires"),
        "racines": (f"{_n(en.get('racines'))} racines, {_n(en.get('sigha'))} صيغ, {_n(en.get('bases'))} bases ; {_n(en.get('racines_en_substitution'))} "
                    f"racines substituées dans les paires" if en else "page du second moteur (M-52)"),
        "typologie": f"vues de la porte : {_n(p.get('vue_variation'))} variations, {_n(p.get('vue_formule'))} en partage",
        "suites": f"{_n(fo.get('formules'))} formules (et {_n(fo.get('courtes'))} courtes), {_n(aj.get('ajza'))} أجزاء fermés, "
                  f"{_n(aj.get('cadres'))} cadres « x … y »",
        "familles": f"{_n(l2.get('groupes'))} familles ({_n(l2.get('textes_groupes'))} textes), {_n(l2.get('noyaux'))} noyaux",
        "regles": f"réseau : {_n(rs.get('fleches'))} flèches, {_n(rs.get('carres'))} carrés ; {_n(rg.get('cadres'))} cadres, "
                  f"{_n(rg.get('points_de_choix'))} points de choix ; catalogue : {_n(ct.get('fiches'))} fiches, "
                  f"{_n(ct.get('invariants'))} invariants",
        "cases": (f"{_n((ca.get('cadre') or {}).get('cases'))} cases de cadres, "
                  f"{_n((ca.get('formule') or {}).get('cases'))} autour des formules" if ca else "—"),
        "validations": "huit validations faites : M-31, M-47, M-48 bis, M-50, M-63, M-67, M-83, M-92 ; la revue de la description",
        "archives": "rien n'est perdu : tout reste consultable",
    }


_ARABE = re.compile(r"([\u0600-\u06FF]+(?:[ \u060C]+[\u0600-\u06FF]+)*)")


def _iso(s: str) -> str:
    """Le texte échappé, chaque suite arabe isolée (<bdi>) : les chiffres voisins gardent leur ordre."""
    return _ARABE.sub(r"<bdi>\1</bdi>", E(s))


def page_carte(j: dict) -> str:
    from .pages import page
    ch = chiffres_etages(j)
    blocs, i = [], 0
    for niv, titre, phrase in NIVEAUX:
        cartes = []
        for e in (e for e in ETAGES if e["niveau"] == niv):
            i += 1
            liens = "".join(f"<li><a href='{f}'><b>{_iso(n)}</b></a> — {_iso(d)}"
                            + (f" <span class='small'>(<a href='{f.replace('_souple.html', '_aya.html')}'>en versets</a>)</span>" if v else "")
                            + "</li>" for f, n, d, v in e["pages"])
            cartes.append(f"<section class='carte'><h2><span class='num'>{i}</span> {_iso(e['nom'])}</h2><p>{_iso(e['phrase'])}</p>"
                          f"<p class='ch'>{_iso(ch.get(e['id'], ''))}</p><ul>{liens}</ul></section>")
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
<p>L'étude se lit en deux niveaux (M-73, M-91) : d'abord <b>décrire</b> (le matériau ; les paires, toutes, dans un
registre par sourate ; les racines), sans classe ni seuil ; puis <b>analyser</b> (la typologie, les parties communes, les
familles, et leurs chemins jusqu'aux règles et aux cases). Le contrôle (vos validations, la revue de la description)
traverse les deux. Chaque page a en haut la ligne des étages, les pages de l'étage où vous êtes, et une phrase qui dit à
quoi elle sert ; en bas, d'où viennent ses chiffres (le texte, l'annotation, la forme, le code, la date). Chiffres des
segments souples ; chaque page existe aussi, quand c'est le cas, en versets. Calcul du {E(str(j.get('date', '')))}, code
{E(str(j.get('code', '')))}.</p>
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
    from . import pages_materiau                                # M-95 : la page du matériau, lue dans les tables
    pages_materiau.ecrire(sorties)
    from . import etat
    (sorties / "etat.html").write_text(etat.page_etat(sorties), encoding="utf-8")
