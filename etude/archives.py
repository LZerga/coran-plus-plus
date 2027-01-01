"""M-150 : les archives, rangées par sujet et, dans chaque sujet, dans l'ordre du temps. Chaque page a un nom clair, sa date, ce qu'elle montrait et ce qu'elle a donné.
Un essai archivé n'est plus refait par le calcul entier. Présentation seulement."""

from __future__ import annotations

import html

E = html.escape

# (fichier, journal, date, nom, ce qu'elle montrait, ce qu'elle a donné, page d'aujourd'hui ou "")
SUJETS = [
    ("portes", "Trouver les paires : les portes", "Comment les portes ont été construites, essai après essai.", [
        ("paires_souple.html", "M-01", "2026-11-13", "Le premier recensement", "les paires du lot 1, avant les portes", "remplacé par les portes (M-16)", "registre_souple.html"),
        ("2026-11-15_M-11_zones.html", "M-11", "2026-11-15", "Compter les zones", "compter les endroits qui changent, au lieu des opérations", "la porte « une zone » compte ainsi", "materiau.html"),
        ("2026-11-16_M-13_sac.html", "M-13", "2026-11-16", "Le sac de mots", "les mots communs, quelle que soit leur place", "remplacé par l'essai suivant (M-14)", "materiau.html"),
        ("2026-11-16_M-14_structure.html", "M-14", "2026-11-16", "Les mots fréquents dans une suite", "un mot fréquent ne compte que dans une suite commune", "devenu la porte 1", "materiau.html"),
        ("2026-11-16_M-15_portes.html", "M-15", "2026-11-16", "La seconde porte", "un seul endroit change, tout le reste est identique", "devenu la porte 2, puis « une zone » (M-117)", "materiau.html"),
        ("2026-11-17_M-19_suites.html", "M-19", "2026-11-17", "Les suites de petits mots", "une suite de mots fréquents seuls doit-elle compter ?", "non : on aurait perdu de vraies paires ; la porte 1 est restée", "materiau.html"),
        ("2026-11-17_M-20_porte3.html", "M-20", "2026-11-17", "La porte 3", "deux endroits changent au plus", "devenu la porte 3", "materiau.html"),
        ("portes_elargies.html", "M-45", "2026-11-27", "Les portes par bases et par racines", "trouver aussi les paires par la base et par la racine", "devenu les portes « bases » et « racines » (M-46)", "materiau.html"),
        ("vue_a_verifier_souple.html", "M-50, M-91", "2026-11-28", "La vue « à vérifier »", "les paires que seule la porte 3 trouvait", "une marque « à vérifier (A3) » dans le registre (M-95)", "registre_souple.html"),
        ("essai_m108.html", "M-108", "2026-12-20", "La porte relue avec la règle des حروف", "les paires qui restent, sortent ou entrent", "la porte garde les deux lectures ensemble (M-109)", "materiau.html"),
        ("essai_m116.html", "M-116", "2026-12-22", "Vos questions sur les portes", "fusionner deux portes, le seuil de la porte 3, les paires hors du tri", "la porte 2 et la porte courte n'en font qu'une (M-117)", "revue_portes.html"),
        ("essai_m119.html", "M-119", "2026-12-22", "Mots épars et pause", "les mots communs sont-ils proches ? que cache la pause entre deux segments ?", "les mots épars ont leur entrée (M-123 à M-137) ; la pause sera une remarque (M-149)", "epars_problemes.html")]),
    ("mots", "Comparer les mots : la base, la racine, les حروف", "Quel mot se met en face de quel autre, et quand un حرف compte.", [
        ("essai_m96.html", "M-96", "2026-12-14", "Base et racine ; ordre inverse", "deux couleurs pour la même base et la même racine ; cinq règles pour l'ordre inverse", "deux couleurs ; l'ordre inverse est entre deux voisins (M-147)", "registre_souple.html"),
        ("essai_m98.html", "M-98", "2026-12-15", "Le mot pris loin de la partie commune", "avant et après, sur toutes les paires", "le mot le plus proche, puis la structure avant l'élément (M-148)", "registre_souple.html"),
        ("essai_m104.html", "M-104", "2026-12-18", "Les حروف comptés avec leur mot", "votre proposition mesurée : un حرف compte s'il se répète avec un mot", "la règle des حروف (M-107, M-108)", "vue_huruf.html"),
        ("listes_m106.html", "M-106", "2026-12-20", "Deux listes sur les حروف", "les paires qui ne diffèrent que par des حروف ; celles qui n'ont que des حروف en commun", "les secondes ne sont plus des paires (M-113)", "structures_huruf.html")]),
    ("typologie", "Ranger les paires : la typologie", "Les étapes vers la page unique de la typologie.", [
        ("typologie_exemples.html", "M-55", "2026-11-30", "La typologie en exemples", "chaque type avec des paires", "repris dans la page unique (M-74)", "typologie_souple.html"),
        ("typologie_revue.html", "M-57", "2026-11-30", "Revoir la typologie", "la forme de ce que les deux textes partagent", "la typologie par la forme (M-58)", "typologie_souple.html"),
        ("typologie_tableau.html", "M-59", "2026-11-30", "Le tableau général", "toute la typologie en un tableau, et sa lecture", "repris dans la page unique (M-74)", "typologie_souple.html"),
        ("typologie_contenus.html", "M-60", "2026-11-30", "Forme et contenu", "les paires réunies par partie commune identique", "les fiches des parties communes (M-64, M-65)", "parties_souple.html"),
        ("variables_souple.html", "M-71, M-79", "2026-12-05", "La répétition, trois variantes", "ce qui se répète dans un texte, lu de trois façons", "la quatrième question de la typologie (M-89)", "typologie_souple.html")]),
    ("familles", "Réunir les textes : parties communes, familles, règles", "Ce qui réunit plus de deux textes.", [
        ("2026-11-13_exemple_inna_fi_dhalika.html", "M-04", "2026-11-13", "Un exemple complet", "le cadre إِنّ فِى ذَٰلِك لَـ… suivi du début à la fin", "les cadres et leurs règles", "cadres_souple.html"),
        ("2026-11-14_exemple_noyaux.html", "M-08", "2026-11-14", "Découper une grande famille", "une famille trop étendue coupée en noyaux", "les noyaux des familles", "familles_souple.html"),
        ("2026-11-15_mesure_carres.html", "M-10", "2026-11-15", "Les carrés", "deux changements : libres, ou liés ?", "le réseau des familles", "reseau_souple.html"),
        ("surgeneration_souple.html", "M-29, M-96", "2026-11-20", "La surgénération", "les règles apprises sur une moitié retrouvent-elles l'autre ? avec une comparaison au hasard", "arrêté : plus de comparaison au hasard (M-96)", ""),
        ("arbres_souple.html", "M-39", "2026-11-24", "Les arbres", "les suites qui partent d'un mot ou d'une formule", "les prolongements des fiches (M-65), puis les troncs (M-143)", "troncs.html"),
        ("lecture_arbres_souple.html", "M-41", "2026-11-24", "Trois arbres lus pas à pas", "la lecture de trois arbres", "les prolongements des fiches (M-65), puis les troncs (M-143)", "troncs.html"),
        ("fiches_essai.html", "M-78, M-80", "2026-12-12", "L'essai des fiches en couleur", "six parties communes en tableaux colorés", "toutes les fiches (M-81)", "parties_souple.html")]),
    ("ensemble", "L'étude vue d'ensemble", "Des bilans datés.", [
        ("2026-11-22_etat_des_lieux.html", "M-38", "2026-11-22", "État des lieux de novembre", "la carte de l'étude et ce qui restait à faire", "l'état de l'étude, tenu à jour", "etat.html"),
        ("chiffres.html", "lots 1 et 2", "2026-12-14", "Tous les chiffres", "le premier recensement et les résumés de chaque calcul", "l'état de l'étude et la page du matériau", "etat.html"),
        ("evaluation_description.html", "M-93", "2026-12-14", "La revue de la description", "sa logique maillon par maillon, et les problèmes trouvés", "les contrôles de la description (M-95)", "controle_description.html"),
        ("revue_mot_segment.html", "M-151", "2027-01-01", "La revue du mot et du segment", "ce que vaut la composition des mots, ce que vaut la formule du segment ; les mots de même moule (أَلِيم / عَظِيم)",
         "لَهم coupé comme عَلَيهم ; « même verbe, autre personne » ; une seule définition de ce qui est fixe (M-152)", "segment_seul.html")]),
]

EN_VERSETS = {"paires_souple.html", "vue_a_verifier_souple.html", "surgeneration_souple.html"}      # ces pages existent aussi en versets
PAGES = [p for s in SUJETS for p in s[3]]
FICHIERS = [f for p in PAGES for f in ([p[0], p[0].replace("_souple.html", "_aya.html")] if p[0] in EN_VERSETS else [p[0]])]


def _jour(d: str) -> str:
    return "/".join(reversed(d.split("-")))


def page_archives() -> str:
    from .pages import page
    from .plan import _carte, _iso
    carte = _carte()
    somme = "".join(f"<li><a href='#{c}'>{_iso(t)}</a> <span class='small'>— {len(ps)} pages</span></li>" for c, t, _, ps in SUJETS)
    blocs = ""
    for c, t, ph, ps in SUJETS:
        lig = ""
        for f, m, d, n, quoi, donne, auj in ps:
            v = f" <span class='small'>(<a href='{f.replace('_souple.html', '_aya.html')}'>versets</a>)</span>" if f in EN_VERSETS else ""
            nom = carte[auj][2] if auj in carte else "État de l'étude"
            lien = f"<br><span class='small'>aujourd'hui : <a href='{auj}'>{_iso(nom)}</a></span>" if auj else ""
            lig += (f"<tr><td class='small' style='white-space:nowrap'>{_jour(d)}</td><td><a href='{f}'><b>{_iso(n)}</b></a>{v}<br><span class='small'>{E(m)}</span></td>"
                    f"<td>{_iso(quoi)}</td><td>{_iso(donne)}{lien}</td></tr>")
        blocs += (f"<h2 id='{c}'>{_iso(t)}</h2><p>{_iso(ph)}</p><div class='wrap'><table><tr><th>date</th><th>page</th><th>ce qu'elle montrait</th>"
                  f"<th>ce qu'elle a donné</th></tr>{lig}</table></div>")
    return page("Archives", f"""
<h1>Archives</h1>
<p>Les essais finis et les pages remplacées, rangés <b>par sujet</b>, du plus ancien au plus récent. Un essai n'est plus
refait : ses chiffres sont ceux du jour écrit en bas de sa page. Pour l'étude d'aujourd'hui, suivez le lien de la dernière colonne.</p>
<ul>{somme}</ul>
{blocs}""")
