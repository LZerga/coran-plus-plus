"""M-93 : la page de la revue systématique de la description (sa logique, ses entrées, ses données, ses problèmes).

`python -m etude.pages_audit` : lit `tables/audit.json` (écrit par `python -m etude.audit`) et écrit
`evaluation_description.html`. Chaque chiffre de la page vient de ce fichier."""

from __future__ import annotations

import json

from .chemins import SORTIES
from .pages import E, NOMS, barres, page

STYLE = """<style>
.grave{color:var(--s2);font-weight:700}.moyen{color:#b08000;font-weight:700}.leger{color:var(--ink2);font-weight:700}
td.ok{color:var(--s3);font-weight:700}td.non{color:var(--s2);font-weight:700}
.dec{display:inline-block;font-size:12px;padding:0 6px;border-radius:8px;background:var(--soft);border:1px solid var(--line)}
table.chaine td{vertical-align:top}
.prop{border-left:4px solid var(--s1);padding:6px 12px;background:var(--soft);margin:10px 0}
</style>"""


def _n(v) -> str:
    return f"{v:,}".replace(",", " ")


def _pc(a: int, b: int) -> str:
    return f"{100 * a / b:.0f} %" if b else "—"


CHAINE = [   # (maillon, ce qu'il fait, décisions, constat ; le constat peut renvoyer à un problème)
    ("1. Le texte", "Tanzil, texte uthmani, version 1.1 (lecture de حفص), lu sans jamais être modifié", "règles 1 et 2 du projet",
     "juste ; mais aucune page de la description ne nomme la source (problème 5)"),
    ("2. L'annotation", "Quranic Arabic Corpus, morphologie 0.4 (copie en écriture arabe de mustafa0x) : la racine et la "
     "base de chaque mot", "règle 4 ; M-46", "juste ; même remarque (problème 5)"),
    ("3. La forme", "le mot tel qu'écrit, sans les signes de récitation ni la voyelle de sa dernière lettre ; la واو "
     "collée est un mot à part", "D-02, D-04", "juste ; l'écart avec le verset complet (fenêtre du verset) n'est expliqué "
     "nulle part (problème 5)"),
    ("4. Les découpages", "le segment souple, coupé aux pauses م، قلى، ج، صلى ; et le verset", "M-01",
     "juste ; les deux découpages ont les mêmes contrôles"),
    ("5. Les textes", "une suite de formes ; deux textes identiques n'en font qu'un, avec toutes leurs références",
     "M-04", "juste : aucun texte en double, toutes les références existent (contrôles)"),
    ("6. Les paires", "la porte : portes 1, 2 (« une zone »), 3, bases, racines ; elle dit ce qu'est une paire, sans rien conclure",
     "M-16, M-20, M-46, M-50", "juste : les mêmes paires dans toutes les tables (contrôles) ; mais l'explication de « à "
     "vérifier » s'appuie encore sur le hasard (problème 8)"),
    ("7. L'alignement", "le comparateur met les mots en face : identique, même base (pronom, lettre), même racine, autre ; "
     "le reste est ajouté ou retiré", "M-17", "juste ; mais quand un mot revient dans un texte, sa place est un choix du "
     "comparateur (problème 6)"),
    ("8. La description d'une paire", "les couleurs : تطابق (bleu, vert), تشابه (orange), اختلاف (sans couleur)",
     "M-86, M-88", "l'orange dépend encore des trous de la forme, une règle de l'analyse (problème 2)"),
    ("9. Ce qui est montré", "les listes des vues (variation, partage, à vérifier)", "M-16, M-48 bis",
     "une grande part des paires n'est dans aucune page (problème 1)"),
]

ENTREES = [   # (étage actuel, entrée, ce qu'elle montre, selon le critère, proposition)
    ("Les paires", "Typologie", "forme, composition, trous et natures, répétition", "analyse (M-91)", "→ analyse"),
    ("Les paires", "Variations, Partage, À vérifier", "les listes des vues", "classes (seuil de la moitié, de 3 mots)",
     "→ analyse (pour ranger, M-59 (1)) ; remplacées dans la description par le registre des paires"),
    ("Les paires", "Mots", "les couples des trous, par natures", "classes", "→ analyse"),
    ("Les paires", "Seconde lecture, Mot seul au milieu, Sorte des mots, Le dégradé des vues",
     "des essais de règles, tous décidés (M-62, M-83, M-84, M-87)", "essais", "→ archives, une fois la décision appliquée"),
    ("Les paires", "Porte, Couverture", "comment les paires sont trouvées, ce qu'elles couvrent", "matériau",
     "→ « Le matériau »"),
    ("Les parties communes", "Parties communes, Formules, أجزاء et cadres, Squelettes",
     "des suites fixes trouvées par une règle (forme, 3 mots, trou de 1 à 3 mots…)", "analyse", "→ analyse"),
    ("Les parties communes", "Répétitions", "les textes répétés tels quels", "matériau (les textes)",
     "→ « Le matériau »"),
    ("Les familles", "Familles", "textes reliés de proche en proche, noyaux, matrices", "analyse",
     "→ analyse (chemin des familles)"),
    ("Les ensembles des صيغ", "Ensembles des صيغ", "une racine à la fois : ses صيغ, ses formes",
     "description (une racine) ; la partie « substitutions dans les paires » est une analyse",
     "→ « Les racines »"),
]

PROBLEMES = [   # (n°, gravité, titre, constat (format avec les mesures), proposition, décision ?)
    (1, "grave", "Une grande part des paires n'est dans aucune page",
     "Les listes « formule partagée » et « partage faible » s'arrêtent à 3 000 paires chacune. Segments : {mont_s} paires "
     "montrées sur {tot_s} ; {cach_s} ({pc_s}) ne sont que dans les tables. Versets : {mont_a} sur {tot_a} ; {cach_a} "
     "({pc_a}) cachées. M-86 demande que tout apparaisse dans la description.",
     "Un registre complet des paires, par sourate et dans l'ordre du texte : chaque texte, puis ses paires, chaque paire "
     "en couleur ; 114 pages légères au lieu de listes de 9 Mo ; un filtre (marques, porte) et une recherche (mot, "
     "référence).", "oui : M-93 (1)"),
    (2, "grave", "Les couleurs dépendent encore d'une règle de l'analyse",
     "Un couple de même base ou de même racine n'est en orange que s'il est dans un même trou de la forme (règle (a)). "
     "Segments : {tc_s} couples alignés par le comparateur sur {ta_s} restent sans couleur ({tp_s}) ; versets : {tc_a} sur "
     "{ta_a} ({tp_a}). Exemple : {tex_s}. Or la forme est passée dans l'analyse (M-91).",
     "Colorer en orange tout couple aligné de même base ou de même racine, où qu'il soit (les couples déplacés aussi) : "
     "la description ne dépend plus que du comparateur et de l'annotation.", "oui : M-93 (2)"),
    (3, "grave", "L'entrée « Les paires » mêle le matériau, la description, l'analyse et des essais",
     "Onze pages ; la page d'entrée de l'étage est la typologie, qui est une analyse (M-91) ; quatre pages sont des essais "
     "déjà décidés. De même, « Les parties communes » et « Les familles » sont construites par des règles.",
     "Trois entrées pour la description : « Le matériau » (sources, forme, découpages, textes et répétitions, porte, "
     "couverture), « Les paires » (le registre), « Les racines » (ensembles des صيغ). Le reste va à l'analyse ou aux "
     "archives (tableau ci-dessus).", "oui : M-93 (1)"),
    (4, "grave", "Deux définitions des vues et de « à vérifier » coexistent",
     "La porte range les paires de segments en variation {pv}, partage {pp}, à vérifier {pa} ; le tableau de la "
     "typologie (M-59 (1)) en {vues_tableau}. Le mot « variation » désigne deux ensembles différents.", "Les vues passent dans l'analyse (une seule définition, celle de M-59 (1), appliquée au "
     "recalcul) ; « à vérifier » devient une marque (M-91) ; la description n'emploie aucune vue.",
     "non (décidé : M-59 (1), M-91)"),
    (5, "moyen", "La traçabilité n'est pas complète",
     "Aucune page, sauf l'accueil, ne dit la source du texte, l'annotation, la forme (D-02, D-04), la version du code ni "
     "la date du calcul. Le dernier calcul entier date du 2026-12-01, avec un code modifié non enregistré ; depuis, une "
     "vingtaine de calculs partiels (M-62 à M-89) ont changé des tables. Code de cette revue : {code}.",
     "Un pied commun à toutes les pages (texte, annotation, forme, découpage, code, date) ; puis un calcul entier depuis "
     "un code enregistré, marqué d'une étiquette : la description arrêtée.", "non"),
    (6, "moyen", "La place d'un mot seul partagé n'est pas toujours unique",
     "Segments : {ms_nu} des {ms_s} mots seuls partagés ({ms_pc}) reviennent dans un des deux textes ; la place colorée est "
     "celle que choisit le comparateur ({ms_nu_sw} sans compter la واو). Exemple : {ms_ex}. Versets : {ma_nu} sur {ma_s}.",
     "Garder la place du comparateur, et la marquer discrètement « place non unique » (la page dit pourquoi).",
     "oui : M-93 (3)"),
    (7, "moyen", "La واو seule colore presque toutes les paires",
     "Segments : {ws} des {ms_s} mots seuls partagés sont une واو ({wpc}) ; versets : {wa} sur {ma_s}. Vous l'avez déjà "
     "mise à part deux fois : hors du squelette (M-68 (2)), hors des unités de la répétition (M-72 (1)).",
     "La montrer plus discrètement (soulignée, sans fond vert) : toujours visible (M-86), sans couvrir le reste.",
     "oui : M-93 (3)"),
    (8, "moyen", "Des textes sont dépassés par vos décisions",
     "{nb_perimes} endroits : {liste_perimes}. La validation M-83, jugée, n'a pas de page de résultats (elle reste « à "
     "juger » dans la liste).", "Les réécrire ; faire la page des résultats de M-83 ; « l'ordre inverse » (M-87) à nommer "
     "dans le registre.", "non"),
    (9, "léger", "La présentation n'est pas uniforme",
     "Nombres écrits avec une virgule (« 9,290 ») dans {nb_virg} pages, avec une espace ailleurs ; pages lourdes "
     "(parties communes {t_parties} Mo, variation {t_variation} Mo) ; dans les listes, des colonnes techniques de la "
     "porte (niveau, disposition, ordre, blocs).", "L'espace partout ; le registre par sourate allège ; les colonnes "
     "techniques restent dans la page de la porte.", "non"),
]


def page_evaluation(a: dict) -> str:
    s, v = a["souple"], a["aya"]
    p = a["pages"]

    def cach(x):
        m = sum(x["montrees"].values())
        return m, x["paires"] - m

    mont_s, cach_s = cach(s)
    mont_a, cach_a = cach(v)
    mesures = {
        "mont_s": _n(mont_s), "tot_s": _n(s["paires"]), "cach_s": _n(cach_s), "pc_s": _pc(cach_s, s["paires"]),
        "mont_a": _n(mont_a), "tot_a": _n(v["paires"]), "cach_a": _n(cach_a), "pc_a": _pc(cach_a, v["paires"]),
        "tc_s": _n(s["tashabuh"]["sans_couleur"]), "ta_s": _n(s["tashabuh"]["alignes"]),
        "tp_s": _pc(s["tashabuh"]["sans_couleur"], s["tashabuh"]["alignes"]),
        "tc_a": _n(v["tashabuh"]["sans_couleur"]), "ta_a": _n(v["tashabuh"]["alignes"]),
        "tp_a": _pc(v["tashabuh"]["sans_couleur"], v["tashabuh"]["alignes"]),
        "tex_s": (s["tashabuh"]["exemples"] or ["—"])[0],
        "pv": _n(s["montrees"]["variation"]), "pa": _n(s["montrees"]["a_verifier"]),
        "pp": _n(s["paires"] - s["montrees"]["variation"] - s["montrees"]["a_verifier"]),
        "code": a.get("code", "?"),
        "vues_tableau": ", ".join(f"{k.split(' · ')[-1]} {_n(n)}" for k, n in a.get("vues_tableau", {}).items()),
        "ms_s": _n(s["mots_seuls"]["tous"]), "ms_nu": _n(s["mots_seuls"]["place_non_unique"]),
        "ms_pc": _pc(s["mots_seuls"]["place_non_unique"], s["mots_seuls"]["tous"]),
        "ms_nu_sw": _n(s["mots_seuls"]["place_non_unique_sans_waw"]), "ms_ex": (s["mots_seuls"]["exemples"] or ["—"])[0],
        "ma_s": _n(v["mots_seuls"]["tous"]), "ma_nu": _n(v["mots_seuls"]["place_non_unique"]),
        "ws": _n(s["mots_seuls"]["waw"]), "wpc": _pc(s["mots_seuls"]["waw"], s["mots_seuls"]["tous"]),
        "wa": _n(v["mots_seuls"]["waw"]),
        "nb_perimes": len(p["perimes"]),
        "liste_perimes": " ; ".join(f"{x['ou']} (« {x['texte']} » : {x['contredit']})" for x in p["perimes"]),
        "nb_virg": sum(1 for k in p["nombres_a_virgule"].values() if k),
        "t_parties": str(p["tailles_mo"].get("parties_souple", "?")).replace(".", ","),
        "t_variation": str(p["tailles_mo"].get("vue_variation_souple", "?")).replace(".", ","),
    }
    tous = [c for d in ("souple", "aya") for c in a[d]["controles"]]
    nb_ok, nb_ctl = sum(c["ok"] for c in tous), len(tous)
    ctl = ""
    for d in ("souple", "aya"):
        for c in a[d]["controles"]:
            ctl += (f"<tr><td>{E(NOMS[d])}</td><td>{E(c['nom'])}</td><td>{E(c['objet'])}</td>"
                    f"<td class='{'ok' if c['ok'] else 'non'}'>{'oui' if c['ok'] else 'non'}</td><td>{E(c['trouve'])}</td></tr>")
    chaine = "".join(f"<tr><td><b>{E(m)}</b></td><td>{E(f)}</td><td class='small'>{E(dc)}</td><td>{E(c)}</td></tr>"
                     for m, f, dc, c in CHAINE)
    entrees = "".join(f"<tr><td class='small'>{E(e)}</td><td><b>{E(n)}</b></td><td>{E(m)}</td><td>{E(c)}</td>"
                      f"<td>{E(pr)}</td></tr>" for e, n, m, c, pr in ENTREES)
    probs = "".join(
        f"<tr><td class='n'>{n}</td><td class='{ {'grave': 'grave', 'moyen': 'moyen', 'léger': 'leger'}[g]}'>{E(g)}</td>"
        f"<td><b>{E(t)}</b><br>{E(c.format(**mesures))}</td><td>{E(pr)}</td><td><span class='dec'>{E(dc)}</span></td></tr>"
        for n, g, t, c, pr, dc in PROBLEMES).replace("« 9,290 »", "« <code>9,290</code> »")   # l'exemple garde sa virgule
    ds = ("souple", "aya")
    g1 = barres([NOMS[d] for d in ds],
                [("montrées dans une page", [sum(a[d]["montrees"].values()) for d in ds], "var(--s1)"),
                 ("seulement dans les tables", [a[d]["paires"] - sum(a[d]["montrees"].values()) for d in ds], "var(--s2)")],
                "Problème 1 : les paires montrées dans une page de la description", fmt=lambda x: _n(round(x)))
    g2 = barres([NOMS[d] for d in ds],
                [("en orange (dans un même trou)", [a[d]["tashabuh"]["colores"] for d in ds], "var(--s2)"),
                 ("sans couleur (hors trou)", [a[d]["tashabuh"]["sans_couleur"] for d in ds], "var(--grey)")],
                "Problème 2 : les couples alignés de même base ou de même racine", fmt=lambda x: _n(round(x)))
    g3 = barres([NOMS[d] for d in ds],
                [("واو", [a[d]["mots_seuls"]["waw"] for d in ds], "var(--grey)"),
                 ("autre mot, place unique", [a[d]["mots_seuls"]["tous"] - a[d]["mots_seuls"]["waw"]
                                              - a[d]["mots_seuls"]["place_non_unique_sans_waw"] for d in ds], "var(--s3)"),
                 ("autre mot, place non unique", [a[d]["mots_seuls"]["place_non_unique_sans_waw"] for d in ds], "var(--s1)")],
                "Problèmes 6 et 7 : les mots seuls partagés", fmt=lambda x: _n(round(x)))
    corps = f"""{STYLE}
<h1>La description : revue systématique (M-93)</h1>
<p>Votre demande (M-91) : arrêter la description avant l'analyse et la synthèse ; la revoir de façon systématique (sa
logique, ses entrées, ses données), l'évaluer, régler d'abord ses problèmes. Revue du {E(a.get('date', ''))}, code
{E(a.get('code', ''))}. Chaque chiffre vient de <code>tables/audit.json</code> (<code>python -m etude.audit</code>).</p>
<div class='prop'><b>En bref.</b> Les données sont saines : {nb_ok} contrôles sur {nb_ctl} passent, dans les deux
découpages (mêmes paires partout, références valides, couleurs complètes, toutes les paires jugées encore présentes). Les problèmes sont
ailleurs : la description <b>ne montre pas tout</b> (problème 1), elle <b>dépend encore d'une règle de l'analyse</b>
(problème 2), et elle est <b>rangée avec l'analyse</b> (problèmes 3 et 4). Trois décisions à prendre (M-93 (1) à (3) dans
A_TRANCHER) ; le reste se corrige sans décision.</p>

<h2>1. Ce qu'est une description (le critère)</h2>
<p>Tiré de vos décisions M-73, M-86 et M-91. <b>La description</b> lit un objet à la fois (un texte, une paire, une
racine) et montre tout ce qu'en disent le comparateur et l'annotation, sans classe et sans seuil choisi. <b>L'analyse</b>
range, regroupe, classe (une règle, un seuil, une famille). <b>Le contrôle</b> (vos jugements, le hasard en marque) est à
part. Avant la description vient <b>le matériau</b> : la source, la forme, les découpages, la porte ; il dit ce qu'on
décrit (ce qu'est un texte, ce qu'est une paire), il ne décrit rien lui-même.</p>

<h2>2. La logique, maillon par maillon</h2>
<div class='wrap'><table class='chaine'><tr><th>maillon</th><th>ce qu'il fait</th><th>décisions</th><th>constat</th></tr>{chaine}</table></div>

<h2>3. Les entrées</h2>
<p>Les pages de l'étage « décrire », lues selon le critère.</p>
<div class='wrap'><table><tr><th>étage actuel</th><th>entrée</th><th>ce qu'elle montre</th><th>selon le critère</th>
<th>proposition</th></tr>{entrees}</table></div>
<p>La description proposée tient en <b>trois entrées</b> : <b>Le matériau</b> (la source, la forme, les découpages, les
textes et leurs répétitions, la porte, la couverture), <b>Les paires</b> (le registre complet, par sourate : chaque texte
puis ses paires, chaque paire en couleur, avec ses marques), <b>Les racines</b> (les ensembles des صيغ). Le reste passe
dans l'analyse (typologie, vues, parties communes, formules, أجزاء, squelettes, familles) ou aux archives (les essais
décidés). La description en devient plus légère, comme vous le souhaitez.</p>

<h2>4. Les données : contrôles</h2>
<div class='wrap'><table><tr><th>découpage</th><th>contrôle</th><th>ce qu'il vérifie</th><th>juste ?</th><th>trouvé</th></tr>{ctl}</table></div>

<h2>5. Les problèmes, du plus grave au plus léger</h2>
<div class='wrap'><table><tr><th>n°</th><th>gravité</th><th>constat</th><th>proposition</th><th>décision</th></tr>{probs}</table></div>
{g1}{g2}{g3}

<h2>6. Ce que je propose, dans l'ordre</h2>
<ol>
<li><b>Vos décisions</b> : M-93 (1) la forme de la description (trois entrées, le registre par sourate) ; M-93 (2) les
couleurs sans les trous ; M-93 (3) la واو seule et la place non unique (marques discrètes).</li>
<li><b>Les corrections sans décision</b> : le pied commun de traçabilité, les textes dépassés, la page des résultats de
M-83, les nombres à l'espace.</li>
<li><b>Le calcul entier</b> depuis un code enregistré : la règle (c) (M-87), les vues de M-59 (1), les couleurs, l'ordre
inverse, le registre ; tous les contrôles de cette page refaits et verts ; une étiquette « description arrêtée ».</li>
<li>Ensuite seulement : l'analyse, puis la synthèse (M-91).</li>
</ol>
<p class='small'>Le jugement des 25 paires (M-92) peut se faire en parallèle : il ne change que la marque « à vérifier
(A3) ».</p>"""
    return page("La description : revue systématique (M-93)", corps)


def page_controle(a: dict, m: dict) -> str:
    """M-95 : la description arrêtée ; les contrôles refaits, et chaque problème de la revue M-93 avec ce qui est fait
    (`a` : tables/audit.json ; `m` : la revue M-93, tables/audit_m93.json)."""
    from .pages import nb
    ds = ("souple", "aya")
    s, v = a["souple"], a["aya"]
    ms, mv = m.get("souple", {}), m.get("aya", {})
    vu = lambda x: sum((x.get("montrees") or {}).values())  # noqa: E731
    tous = [c for d in ds for c in a[d]["controles"]] + a["controles_pages"]
    ctl = ""
    for d in ds:
        for c in a[d]["controles"]:
            ctl += (f"<tr><td>{E(NOMS[d])}</td><td>{E(c['nom'])}</td><td>{E(c['objet'])}</td>"
                    f"<td class='{'ok' if c['ok'] else 'non'}'>{'oui' if c['ok'] else 'non'}</td><td>{E(c['trouve'])}</td></tr>")
    for c in a["controles_pages"]:
        ctl += (f"<tr><td>pages</td><td>{E(c['nom'])}</td><td>{E(c['objet'])}</td>"
                f"<td class='{'ok' if c['ok'] else 'non'}'>{'oui' if c['ok'] else 'non'}</td><td>{E(c['trouve'])}</td></tr>")
    ma, mo = s["mots_seuls"], v["mots_seuls"]
    al, alv = s["alignement"], v["alignement"]
    p = a["pages"]
    lourdes = ", ".join(f"{k} {str(x).replace('.', ',')} Mo" for k, x in p["lourdes_mo"][:4]) or "aucune"
    rs, rv = s["registre"], v["registre"]
    lignes = [
        ("1", "Une grande part des paires n'était dans aucune page",
         f"segments : {nb(vu(ms))} paires montrées sur {nb(ms.get('paires', 0))} ; versets : {nb(vu(mv))} sur "
         f"{nb(mv.get('paires', 0))}",
         f"le registre : chaque paire sous ses deux textes, sauf celles que vos décisions ont fait sortir (M-135) ({nb(rs['paires_lues_deux_fois'])} sur "
         f"{nb(s['paires'])} en segments, {nb(rv['paires_lues_deux_fois'])} sur {nb(v['paires'])} en versets), "
         f"114 pages par découpage (la plus lourde : {str(rv['taille_max_mo']).replace('.', ',')} Mo)", "réglé"),
        ("2", "Les couleurs dépendaient d'une règle de l'analyse",
         f"{nb((ms.get('tashabuh') or {}).get('sans_couleur', 0))} couples de même base ou racine sans couleur en segments, "
         f"{nb((mv.get('tashabuh') or {}).get('sans_couleur', 0))} en versets",
         f"le seul comparateur : {nb(al['orange'])} couples en orange sur {nb(al['alignes'])} en segments, "
         f"{nb(alv['orange'])} sur {nb(alv['alignes'])} en versets", "réglé"),
        ("3", "L'entrée « Les paires » mêlait matériau, description, analyse et essais",
         "onze pages, la typologie en tête", "trois entrées pour décrire : le matériau, les paires (le registre), les "
         "racines ; tout le reste dans « Analyser » ; la vue « à vérifier » aux archives", "réglé"),
        ("4", "Deux définitions des vues coexistaient", "la porte et le tableau de M-59 (1)",
         "la description n'emploie plus aucune vue ; « à vérifier » est une marque "
         f"({nb(ma.get('paires_a3', 0))} paires de segments, {nb(mo.get('paires_a3', 0))} de versets) ; dans l'analyse, "
         "les vues de M-59 (1) s'appliqueront à l'étape de l'analyse", "réglé pour la description"),
        ("5", "La traçabilité n'était pas complète", "aucune page ne disait la source, la forme, le code ; dernier calcul "
         "entier avec un code modifié", f"un pied sur chaque page du calcul ; le calcul entier en une commande, depuis le "
         f"code {a.get('code', '?')} ; la version du texte corrigée (Tanzil 1.1, et non 1.0.2)", "réglé"),
        ("6", "La place d'un mot seul partagé n'est pas toujours unique",
         f"{nb((ms.get('mots_seuls') or {}).get('place_non_unique', 0))} mots seuls partagés (côté A, segments)",
         f"marqués « place non unique » : {nb(ma.get('place_non_unique', 0))} en segments, "
         f"{nb(mo.get('place_non_unique', 0))} en versets", "réglé"),
        ("7", "La واو seule colorait presque toutes les paires",
         f"{nb((ms.get('mots_seuls') or {}).get('waw', 0))} واو seules sur fond vert (segments, côté A)",
         f"soulignées, sans fond : {nb(ma.get('waw', 0))} en segments, {nb(mo.get('waw', 0))} en versets", "réglé"),
        ("8", "Des textes étaient dépassés", f"{len((m.get('pages') or {}).get('perimes', []))} endroits",
         f"{len(p['perimes'])} restant(s) ; « ordre inverse » nommé (M-87) : {nb(ma.get('paires_ordre_inverse', 0))} "
         f"paires de segments, {nb(mo.get('paires_ordre_inverse', 0))} de versets", "réglé" if not p["perimes"] else "en partie"),
        ("9", "La présentation n'était pas uniforme",
         f"nombres à virgule dans {sum(1 for k in ((m.get('pages') or {}).get('nombres_a_virgule') or {}).values() if k)} pages",
         f"nombres à virgule : {len(p['nombres_a_virgule'])} page(s) ; pages lourdes (5 Mo et plus, de l'analyse) : {lourdes}",
         "réglé pour la description"),
    ]
    probs = "".join(f"<tr><td class='n'>{n}</td><td><b>{E(t)}</b></td><td>{E(av)}</td><td>{E(ap)}</td>"
                    f"<td class='{'ok' if st == 'réglé' else 'moyen'}'>{E(st)}</td></tr>" for n, t, av, ap, st in lignes)
    g1 = barres([f"{NOMS[d]}, M-93" for d in ds] + [f"{NOMS[d]}, M-95" for d in ds],
                [("montrées dans une page", [vu(ms), vu(mv), a["souple"]["registre"]["paires_lues_deux_fois"],
                                             a["aya"]["registre"]["paires_lues_deux_fois"]], "var(--s1)"),
                 ("dans aucune page", [ms.get("paires", 0) - vu(ms), mv.get("paires", 0) - vu(mv),
                                       s["paires"] - rs["paires_lues_deux_fois"], v["paires"] - rv["paires_lues_deux_fois"]],
                  "var(--s2)")],
                "Problème 1 : les paires dans les pages de la description (nombre de paires)", fmt=lambda x: _n(round(x)))
    g2 = barres([f"{NOMS[d]}, M-93" for d in ds] + [f"{NOMS[d]}, M-95" for d in ds],
                [("en orange", [(ms.get("tashabuh") or {}).get("colores", 0), (mv.get("tashabuh") or {}).get("colores", 0),
                                al["orange"], alv["orange"]], "var(--s2)"),
                 ("sans couleur", [(ms.get("tashabuh") or {}).get("sans_couleur", 0),
                                   (mv.get("tashabuh") or {}).get("sans_couleur", 0),
                                   al["alignes"] - al["orange"], alv["alignes"] - alv["orange"]], "var(--grey)")],
                "Problème 2 : les couples alignés de même base ou de même racine", fmt=lambda x: _n(round(x)))
    g3 = barres([NOMS[d] for d in ds],
                [("واو seule (soulignée)", [ma.get("waw", 0), mo.get("waw", 0)], "var(--grey)"),
                 ("autre mot seul, place unique", [ma.get("tous", 0) - ma.get("waw", 0) - ma.get("place_non_unique_sans_waw", 0),
                                                   mo.get("tous", 0) - mo.get("waw", 0) - mo.get("place_non_unique_sans_waw", 0)],
                  "var(--s3)"),
                 ("autre mot seul, place non unique", [ma.get("place_non_unique_sans_waw", 0),
                                                       mo.get("place_non_unique_sans_waw", 0)], "var(--s1)")],
                "Problèmes 6 et 7 : les mots seuls partagés (côté A) et leurs marques", fmt=lambda x: _n(round(x)))
    ex = "".join(f"<li>{E(x)}</li>" for x in ma.get("exemples_ordre_inverse", []))
    corps = f"""{STYLE}
<h1>La description arrêtée : contrôles (M-95)</h1>
<div class='prop'><b>{a['justes']} contrôles justes sur {a['total']}</b>, dans les deux découpages et sur les pages.
Calcul et contrôles du {E(a.get('date', ''))}, code {E(a.get('code', ''))}. Chaque chiffre vient de
<code>tables/audit.json</code> (<code>python -m etude.audit</code>) ; ceux de la revue M-93 viennent de
<code>tables/audit_m93.json</code> (<a href='evaluation_description.html'>la revue M-93</a>, gardée telle quelle).</div>

<h2>1. Les problèmes de la revue M-93, et ce qui est fait</h2>
<div class='wrap'><table><tr><th>n°</th><th>problème (M-93)</th><th>avant</th><th>maintenant (M-95)</th><th>état</th></tr>{probs}</table></div>
{g1}{g2}{g3}

<h2>2. L'ordre inverse (M-87, M-96 (2))</h2>
<p>Deux voisins (deux mots, un mot et une suite, deux suites, ou un couple de même base ou de même racine ; rien entre eux,
ou une seule واو) qui échangent leur place d'un texte à l'autre, et jamais dans l'ordre de l'un dans l'autre ; le plus
court des deux porte un petit ⇄ (les deux s'ils ont la même longueur). Segments : {nb(ma.get('paires_ordre_inverse', 0))}
paires ({nb(ma.get('mots_inverses', 0))} mots côté A) ; versets : {nb(mo.get('paires_ordre_inverse', 0))} paires. La
règle de M-95 (deux mots seuls à place unique, où qu'ils soient) marquait 876 paires de segments, surtout des mots
éloignés l'un de l'autre, et laissait de côté des inversions célèbres (<span class='ar-i'>ٱلْكِتَٰب و قُرْءَان</span> /
<span class='ar-i'>ٱلْقُرْءَان و كِتَاب</span>, 15:1 / 27:1) : voir la page d'essai M-96. Les autres déplacements se voient
au survol : le vis-à-vis d'un mot s'éclaire.</p>
<ul class='small'>{ex}</ul>

<h2>3. Les contrôles</h2>
<div class='wrap'><table><tr><th>découpage</th><th>contrôle</th><th>ce qu'il vérifie</th><th>juste ?</th><th>trouvé</th></tr>{ctl}</table></div>"""
    return page("La description : contrôles (M-95, M-96)", corps)


def main() -> None:
    import sys

    from . import pages
    sys.stdout.reconfigure(encoding="utf-8")
    t = SORTIES / "tables"
    m93 = t / "audit_m93.json"
    if m93.exists():           # la revue M-93, gardée telle quelle (ses données sont figées)
        (SORTIES / "evaluation_description.html").write_text(
            page_evaluation(json.loads(m93.read_text(encoding="utf-8"))), encoding="utf-8")
    a = json.loads((t / "audit.json").read_text(encoding="utf-8"))
    if "controles_pages" in a:
        m = json.loads(m93.read_text(encoding="utf-8")) if m93.exists() else {}
        (SORTIES / "controle_description.html").write_text(page_controle(a, m), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print("écrit :", SORTIES / "controle_description.html")


if __name__ == "__main__":
    main()
