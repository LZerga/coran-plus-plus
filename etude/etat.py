"""La page « état de l'étude » (JOURNAL M-70) : sur une seule page, ce qui est décidé, la typologie en un tableau, les
chiffres clés, vos validations, les questions ouvertes (lues dans A_TRANCHER.md), les ponts avec l'étude des racines et
des صيغ, le tri des pages. Présentation seulement : rien n'est recalculé ; la page est refaite avec l'accueil
(`plan.ecrire`)."""

from __future__ import annotations

import collections
import csv
import html
import json
import re
from pathlib import Path

from .chemins import ETUDE_DIR

E = html.escape

# registre court des décisions en vigueur : (journal, date, décision, état)
DECISIONS = [
    ("règle", "—", "Rester dans le Coran : rien ne vient d'ailleurs.", "appliquée"),
    ("M-22, M-40", "2026-11-24", "Le hasard est une marque, jamais un filtre.", "remplacée par M-96"),
    ("—", "2026-11-20", "Pas de tradition (exégèse) comme donnée.", "appliquée"),
    ("M-30 (2)", "2026-11-30", "Pas d'étiquettes de sens.", "appliquée"),
    ("M-31", "2026-11-20", "La vue « variation » (au moins la moitié des mots identiques) est validée.", "appliquée"),
    ("M-40 bis", "2026-11-29", "La surgénération se mesure sur des moitiés de sourates.", "appliquée"),
    ("M-46, M-47", "2026-11-28", "L'échelle des portes (formes, bases, racines, porte courte) ; les trois portes restent dans « variation ».", "appliquée"),
    ("M-48", "2026-11-28", "La formule : une suite fixe d'au moins 3 mots, ou de 2 mots dont un non surveillé ; la واو seule en fin de formule est coupée.", "appliquée"),
    ("M-49", "2026-11-28", "Deux logiques, deux moteurs séparés sur une même base (formes, racines, références), une fiche commune.", "appliquée"),
    ("M-50", "2026-11-28", "A3, A4, A5 passent dans « variation » ; la porte 3 construit les familles (coupées en noyaux).", "appliquée"),
    ("M-52", "2026-11-30", "Une base écrite autrement est une autre base (M-102 : la forme est la صيغة ; ce qui était appelé صيغة ici est la base).", "appliquée"),
    ("M-58", "2026-11-30", "La typologie par la forme : forme, composition (continue ou non ; mot, جزء court, formule), trous, 14 natures ; la quantité n'est qu'une mesure ; un petit mot isolé ne compte qu'au bord.", "appliquée"),
    ("M-59 (4), M-61", "2026-12-01", "Les mots qui changent : tous les couples « un mot pour un mot » des trous, par natures.", "appliquée"),
    ("M-60, M-64, M-65", "2026-12-01", "Chaque paire porte sa partie commune ; une fiche par partie commune.", "appliquée"),
    ("M-61 (1)", "2026-12-01", "فَأَقِيمُوا et أَقِيمُوا restent deux formes ; le rapprochement viendra plus tard.", "appliquée"),
    ("M-63", "2026-12-02", "Vos jugements se lisent par période (ils se sont élargis).", "appliquée"),
    ("M-66", "2026-12-04", "La notion de squelette (tous les mots identiques dans l'ordre) ; page d'exploration (M-67, R2).", "appliquée"),
    ("M-68 (1)", "2026-12-04", "« Partage faible » est fondu dans « formule partagée » : une seule vue « partage » (remplace M-48 bis).", "à appliquer avec les vues"),
    ("M-68 (2)", "2026-12-04", "La واو isolée ne compte pas dans le squelette.", "appliquée"),
    ("M-68 (3)", "2026-12-04", "Une seconde lecture de la forme : un couple de même racine (تشابه) compte comme une place marquée par sa racine (M-83 : les couples d'un même trou) ; jugée : la lecture par racine choisie 38 fois sur 40 ; elle va dans l'analyse, volet indépendant des صيغ (M-86).", "appliquée"),
    ("M-68 (4)", "2026-12-04", "La sorte de la partie commune (sans racine, à racine, mêlée) devient une colonne de la typologie ; les mots surveillés restent à la porte (M-84).", "appliquée"),
    ("M-72 (1)", "2026-12-12", "La répétition : variante (c) (suites, mot seul à racine, petit mot seul sauf la واو) ; 4e question de la typologie (M-89).", "appliquée"),
    ("M-73", "2026-12-12", "L'étude se range en deux niveaux : décrire, puis analyser ; le contrôle traverse les deux.", "appliquée"),
    ("M-74", "2026-12-12", "Une seule page pour la typologie.", "appliquée"),
    ("M-76", "2026-12-12", "Familles et parties communes séparées : deux chemins ; le mot « groupe » n'est plus employé.", "appliquée"),
    ("M-59 (1), (3), (5)", "2026-12-12", "Les quatre vues restent pour ranger, avec la place de chaque paire sur la carte ; la zone incertaine reste dans la vue 1 ; « le milieu commun ».", "à l'étape de l'analyse"),
    ("M-59 (2)", "2026-12-12", "Les familles de proche en proche se construisent sur la vue 1 seulement.", "à l'étape de l'analyse"),
    ("M-72 (2), M-79", "2026-12-13", "La répétition se lit par paire : ce qui se répète et se trouve dans l'autre texte d'abord.", "appliquée"),
    ("M-78, M-81", "2026-12-13", "Les fiches des parties communes sont des tableaux colorés (un même remplissage, une même couleur).", "appliquée"),
    ("M-82", "2026-12-13", "Les lignes des fiches sont rangées de proche en proche (mot par mot depuis la partie) ; prolongements et morceaux réécrits.", "appliquée"),
    ("M-83, M-84", "2026-12-13", "La seconde lecture de la forme (à juger) ; la sorte de la partie commune, colonne cachée par défaut ; vos jugements lus par sorte.", "appliquée"),
    ("M-84 (5), M-86", "2026-12-14", "Proposition (d) : la forme sans mot seul au milieu, quel qu'il soit (règle (c)) ; chaque mot seul partagé gardé dans la description (M-87 : mesurée).", "à l'étape de l'analyse"),
    ("M-86", "2026-12-14", "La description d'une paire montre tout ce qui est commun ; l'analyse choisit (la forme, les parties communes, les familles ; à part, le volet des صيغ).", "appliquée"),
    ("M-87, M-88", "2026-12-14", "La description nomme « deux mots seuls en ordre inverse » ; les mots communs en couleur ; les crochets cliquables (صيغ de la place).", "appliquée"),
    ("M-75 (1), M-89", "2026-12-14", "La répétition est la quatrième question de la typologie (variante (c), lue par paire) ; colonnes de la table, section de la page.", "appliquée"),
    ("M-91", "2026-12-14", "Toute la typologie va dans l'analyse ; « à vérifier » devient une marque ; la description est arrêtée d'abord, l'analyse et la synthèse viennent après.", "appliquée"),
    ("M-92", "2026-12-14", "20 paires A3 (et 5 témoins) jugées : 18 incertains sur 20, le jugement ne tranche pas ; toutes les paires A3 ont la même forme (une ouverture, puis un mot partagé décalé) ; décision M-94.", "jugée"),
    ("M-85", "2026-12-14", "Le hasard n'entre pas dans la méthode : une marque à côté d'un résultat, jamais la raison d'une règle ou d'un seuil.", "remplacée par M-96"),
    ("M-93 (1), M-95", "2026-12-14", "La description en trois entrées : le matériau, les paires (un registre complet par sourate, chaque paire sous ses deux textes), les racines ; tout le reste dans l'analyse.", "appliquée"),
    ("M-93 (2), (3), M-95", "2026-12-14", "Les couleurs prises au seul comparateur (tout couple de même base ou de même racine en orange) ; la واو seule soulignée ; la marque « place non unique » ; l'ordre inverse (M-87) ; le vis-à-vis au survol.", "appliquée"),
    ("M-94 (1)", "2026-12-14", "La marque « à vérifier (A3) » reste ; ces paires ne construisent pas les familles.", "appliquée"),
    ("M-94 (2)", "2026-12-14", "« L'ouverture et le mot décalé » : une forme de l'analyse, à mesurer avec le squelette (M-66) sur toutes les paires.", "à l'étape de l'analyse"),
    ("M-96", "2026-12-14", "Le hasard sort de l'étude : le Coran est décrit tel qu'il est, par sa logique interne ; plus aucune colonne ni comparaison au hasard dans les pages, et la surgénération (qui n'était que cela) passe aux archives.", "appliquée"),
    ("M-96 (1)", "2026-12-14", "Dans les couleurs, la même base (orange : une lettre, un pronom ou une terminaison change) et la même racine (violet : une autre base) sont distinguées (confirmé, M-147).", "appliquée"),
    ("M-96 (2)", "2026-12-14", "« Ordre inverse » : deux voisins (mots, suites, couples de même base ou racine ; rien entre eux, ou une واو) qui échangent leur place d'un texte à l'autre.", "appliquée"),
    ("M-98, M-148", "2027-01-01", "Une seule règle pour mettre les mots face à face, dans la description et dans l'analyse : les suites identiques, puis le mot collé à la partie commune (identique, même base ou même racine), puis le mot le plus près. La structure passe avant l'élément. Les portes gardent leur lecture.", "appliquée"),
    ("M-99, M-102", "2026-12-18", "La forme est la صيغة, le mot tel qu'écrit ; la racine est l'ensemble de ses صيغ ; la base est une catégorie d'analyse. La coupe d'un mot sert à trouver sa base et à lire son bord ; le mot reste entier (M-147).", "appliquée"),
    ("M-103, M-105", "2026-12-18", "La typologie des mots en trois niveaux ; la nature d'un couple de mots est la relation de leurs bases.", "appliquée"),
    ("M-108", "2026-12-20", "Un حرف ne compte que s'il se répète avec un mot commun ; les autres vont à la vue des حروف.", "appliquée"),
    ("M-109", "2026-12-20", "La porte prend les deux lectures ensemble, avec et sans les حروف.", "appliquée"),
    ("M-113", "2026-12-21", "Une paire sans aucun mot plein commun n'est pas une paire : structure de حروف, à part.", "appliquée"),
    ("M-117", "2026-12-22", "La porte 2 et la porte courte n'en font qu'une : « une zone ».", "appliquée"),
    ("M-118, M-119", "2026-12-22", "Pas de graphiques en colonnes ; la vue des paires reste simple, les distinctions vont à l'analyse.", "appliquée"),
    ("M-126, M-134", "2026-12-27", "Le même mot écrit autrement est la même base, partout.", "appliquée"),
    ("M-135, M-137", "2026-12-29", "Après les portes, un tri : ce qui ne tient qu'à une formule, à un moule de حروف ou à des mots trop éloignés se lit ailleurs que dans le registre, en segments et en versets.", "appliquée"),
    ("M-138 à M-146", "2026-12-31", "Les paires que vous avez acceptées hors des portes entrent ; vos « non » sortent.", "appliquée"),
    ("M-140", "2026-12-30", "La typologie a une cinquième question : l'un des textes est-il tout entier dans l'autre ?", "appliquée"),
    ("M-143, M-145", "2026-12-31", "Le tronc a deux étages (les racines, puis les mots écrits) ; les troncs contenus l'un dans l'autre sont reliés.", "appliquée"),
    ("M-145", "2026-12-31", "L'inversion est une propriété de la paire, pas une famille.", "appliquée"),
    ("M-146", "2026-12-31", "« Formules » est une entrée de la description, à côté des paires.", "appliquée"),
    ("M-148 (base)", "2027-01-01", "Le singulier, le pluriel en ون / ين et le duel ont une seule base (كَافِر, كَٰفِرُون, كَٰفِرِين) ; le pluriel brisé et le féminin en ات n'y sont pas.", "appliquée"),
    ("M-148 (X)", "2027-01-01", "Dans « Le segment seul », une lettre (X, Y, Z) est ce qui varie ; ce qui est fixe est écrit en toutes lettres.", "appliquée"),
    ("M-151", "2027-01-01", "Trois sortes de liens : la même phrase dite autrement (registre) ; deux mots voisins seulement (« Formules ») ; les mêmes racines dans deux phrases différentes (« Les cas limites » : la limite du تشابه des structures, non des racines).", "appliquée"),
    ("M-152", "2027-01-01", "لَهم est coupé comme عَلَيهم (la préposition est la base) ; « même verbe, autre personne » a son nom (يَعْلَمُون / تَعْلَمُون) ; une seule définition de ce qui est fixe pour « Le segment seul » et « Les moules » ; les équations ; toutes les questions restantes sont rangées.", "appliquée"),
    ("M-139", "2026-12-29", "Deux sortes de familles, jamais mêlées : par ressemblance ; en arbre, autour d'un morceau commun.", "à l'étape de l'analyse"),
    ("M-127", "2026-12-25", "Une seule typologie : le moule y entrera.", "à l'étape de l'analyse"),
]

# validations à l'aveugle : (journal, objet, résultat, décision)
VALIDATIONS = [
    ("M-31", "les trois vues de la porte (100 paires)", "variation 38 oui, 0 non ; formule 14 oui, 7 non", "la vue « variation » est validée"),
    ("M-47", "les portes « bases », « racines », « courte »", "15/16, 13/16, 19/19 ; témoins 9/9", "les trois portes restent dans « variation »"),
    ("M-48 bis", "le seuil de 3 mots de la formule", "bloc ≥ 3 mots 15/16 ; bloc plus court 7/16", "la vue « partage » scindée (défaite par M-67)"),
    ("M-50", "la vue « à vérifier », par sous-type", "A4 17/19, A5 15/16, A3 5/7 (13 incertains)", "A3, A4, A5 passent dans « variation »"),
    ("M-63", "vos jugements évoluent-ils ? la zone incertaine", "38 % de réponses identiques ; presque tout va vers « oui »", "jugements lus par période ; la zone reste dans la vue 1"),
    ("M-67", "les décisions revues : seuil de 3 mots, squelette", "partage faible 16/17 ; formule 20/20 ; squelette 13/13 contre 14/15", "fusion du partage ; le squelette reste exploratoire"),
    ("M-92", "les paires A3 (seule porte 3) : la marque « à vérifier » reste-t-elle ? avec 5 témoins", "A3 : 2 oui, 0 non, 18 incertains ; témoins 5/5", "le jugement ne tranche pas (M-94)"),
    ("M-83", "deux écritures de ce qui est commun : mots identiques seuls, ou avec les places de racine", "lecture par racine 38/40 (non aveugle : les crochets la désignent)", "la lecture par racine va dans l'analyse (M-86)"),
]

# ponts avec l'étude des racines et des صيغ : (journal, ce qui relie, page)
PONTS = [
    ("M-49", "deux moteurs séparés sur une même base (formes, racines, références), une fiche commune", "ensembles.html"),
    ("M-52", "l'ensemble des صيغ de chaque racine ; les substitutions de même racine des paires dans ces ensembles", "ensembles.html"),
    ("M-121", "les racines dans les paires : quelle صيغة en face de quelle autre, en paires et en endroits", "racines_paires.html"),
    ("M-53, M-54", "chaque case d'un cadre ou d'une formule, lue par les racines et les صيغ où elle puise", "cases.html"),
    ("M-58", "les natures تشابه (même base, même racine : une autre base) dans les trous des paires", "typologie_souple.html"),
    ("M-61", "les mots qui changent dans les trous, par natures et par lettres", "mots_souple.html"),
    ("M-65", "les cases des fiches de parties communes, lues par les ensembles", "parties_souple.html"),
    ("M-83, M-86", "les places de racine d'une paire (deux mots d'une même racine à la même place) : le volet des صيغ de l'analyse", "seconde_lecture_souple.html"),
]

# tri des pages encore exploratoires (M-70) : (page, journal, ce qui décidera de sa place)
EN_ATTENTE = [
    ("typologie_degrade.html", "M-62", "la carte des paires : entre dans la typologie si M-59 (1) est adoptée, sinon archives"),
    ("vue_formule_partagee_souple.html", "M-48 bis", "fondue dans « partage » (M-68 (1)) à l'étape de l'analyse, puis archives"),
    ("vue_partage_faible_souple.html", "M-48 bis", "fondue dans « partage » (M-68 (1)) à l'étape de l'analyse, puis archives"),
    ("squelettes_souple.html", "M-66", "reste une page d'exploration (M-67, R2) ; sa sorte de mots entre dans la typologie (M-68 (4))"),
]

FORMES = ["début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢", "cadre x ▢ y", "chaîne x ▢ y ▢ z", "croisée", "sans partie commune"]


def _lire_csv(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def questions_ouvertes(a_trancher: Path) -> list[tuple[str, str]]:
    """Les lignes du tableau « À trancher » : (numéro, première phrase en gras)."""
    if not a_trancher.exists():
        return []
    out = []
    for ligne in a_trancher.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (M-[^|]+?) \| (.+?) \|", ligne)
        if m and m.group(1) != "N°":
            g = re.search(r"\*\*(.+?)\*\*", m.group(2))
            out.append((m.group(1).strip(), (g.group(1) if g else m.group(2)[:120]).strip()))
    return out


def tableau_typologie(rows: list[dict]) -> str:
    """Forme × composition : nombre de paires, case colorée selon la part du total."""
    if not rows:
        return "<p class='small'>Table de la typologie absente (lancer le calcul).</p>"
    c = collections.Counter((r["forme"], r["composition"] or "—") for r in rows)
    formes = [f for f in FORMES if any(k[0] == f for k in c)] + sorted({k[0] for k in c} - set(FORMES))
    comps = sorted({k[1] for k in c}, key=lambda x: (x.startswith("discontinue"), x))
    mx = max(c.values())
    tete = "".join(f"<th>{E(x)}</th>" for x in comps)
    corps = ""
    for f in formes:
        cases = ""
        for k in comps:
            v = c.get((f, k), 0)
            a = 0.08 + 0.4 * v / mx
            cases += (f"<td class='n' style='background:color-mix(in srgb,var(--s1) {100 * a:.0f}%,transparent)'>"
                      f"{_n(v)}</td>" if v else "<td class='n'>·</td>")
        tot = sum(c.get((f, k), 0) for k in comps)
        corps += f"<tr><th style='text-align:left'>{E(f)}</th>{cases}<td class='n'><b>{_n(tot)}</b></td></tr>"
    return (f"<div class='wrap'><table><tr><th>forme</th>{tete}<th>total</th></tr>{corps}</table></div>"
            f"<p class='small'>{_n(len(rows))} paires (segments souples), table <code>tables/typologie_souple.csv</code>. "
            f"Plus la case est foncée, plus elle a de paires.</p>")


def _n(x: int) -> str:
    return f"{x:,}".replace(",", " ")


def _chiffres(sorties: Path) -> list[tuple[str, str]]:
    jf = sorties / "journal_calcul.json"
    j = json.loads(jf.read_text(encoding="utf-8")) if jf.exists() else {}
    p = (j.get("lot1bis") or {}).get("souple") or {}
    fo = (j.get("formules") or {}).get("souple") or {}
    en = j.get("ensembles") or {}
    sq = {}
    sf = sorties / "tables" / "squelettes.json"
    if sf.exists():
        s = json.loads(sf.read_text(encoding="utf-8"))
        sq = s.get("resume", s)
    n = lambda x: f"{x:,}".replace(",", " ") if isinstance(x, (int, float)) else "—"  # noqa: E731
    return [
        ("paires trouvées par la porte (segments souples)", n(p.get("fiches"))),
        ("dans la vue « variation »", n(p.get("vue_variation"))),
        ("dans la vue « partage »", n(p.get("vue_formule"))),
        ("dans la vue « à vérifier »", n(p.get("vue_a_verifier"))),
        ("formules (et formules courtes)", f"{n(fo.get('formules'))} ({n(fo.get('courtes'))})"),
        ("paires au squelette plus riche que leur partie commune", n(sq.get("enrichies"))),
        ("racines, bases et صيغ (second moteur)", f"{n(en.get('racines'))}, {n(en.get('bases'))} et {n(en.get('sigha'))}"),
        ("calcul complet", f"{j.get('date', '—')}, code {j.get('code', '—')}"),
    ]


def tri_des_pages() -> str:
    from . import archives, plan
    lig = ""
    for f, m, raison in EN_ATTENTE:
        lig += (f"<tr><td><a href='{f}'>{E(f)}</a></td><td>{E(m)}</td><td>exploratoire, en attente</td>"
                f"<td>{E(raison)}</td></tr>")
    principales = sum(len(e["pages"]) for e in plan.ETAGES if e["id"] not in ("validations", "archives"))
    return (f"<p>{principales} pages restent sur le chemin de lecture (étages de la navigation). "
            f"{len(archives.PAGES)} pages d'essais ou remplacées sont aux <a href='archives.html'>archives</a>, rangées par sujet ; "
            f"{len(EN_ATTENTE)} attendent une décision. Toutes restent consultables.</p>"
            f"<div class='wrap'><table><tr><th>page</th><th>journal</th><th>état</th><th>pourquoi, et la suite</th></tr>"
            f"{lig}</table></div>")


def page_etat(sorties: Path, a_trancher: Path | None = None) -> str:
    from .pages import barres, page
    a_trancher = a_trancher or ETUDE_DIR / "A_TRANCHER.md"
    rows = _lire_csv(sorties / "tables" / "typologie_souple.csv")
    qs = questions_ouvertes(a_trancher)
    etats = collections.Counter(d[3] for d in DECISIONS)
    graphe = barres(["appliquées", "à appliquer", "à juger", "protocole écrit", "protocole à écrire", "questions ouvertes"],
                    [("nombre", [etats["appliquée"], etats["à appliquer avec les vues"] + etats["au recalcul entier"] + etats["appliquée en partie"] + etats["à l'étape de l'analyse"],
                                 etats["calculée, à juger"],
                                 etats["protocole écrit"], etats["protocole à écrire"], len(qs)],
                      "var(--s1)")], "Décisions et questions", hauteur=170)
    chif = "".join(f"<tr><td>{E(a)}</td><td class='n'>{E(b)}</td></tr>" for a, b in _chiffres(sorties))
    dec = "".join(f"<tr><td>{E(m)}</td><td>{E(d)}</td><td>{E(t)}</td><td class='small'>{E(e)}</td></tr>"
                  for m, d, t, e in DECISIONS)
    val = "".join(f"<tr><td>{E(m)}</td><td>{E(o)}</td><td>{E(r)}</td><td>{E(d)}</td></tr>" for m, o, r, d in VALIDATIONS)
    que = "".join(f"<li><b>{E(n)}</b> — {E(t)}</li>" for n, t in qs) or "<li>aucune</li>"
    pon = "".join(f"<tr><td>{E(m)}</td><td>{E(t)}</td><td>" + (f"<a href='{p}'>{E(p)}</a>" if p else "—") + "</td></tr>"
                  for m, t, p in PONTS)
    corps = f"""
<h1>L'état de l'étude des المتشابهات</h1>
<p><b>La méthode en une ligne.</b> Une porte trouve les paires de textes qui partagent des mots. La
<b>description</b> montre chaque paire mot à mot, sans rien classer : ce qui est identique, ce qui est de même base ou de
même racine, ce qui diffère (M-86, M-88). L'<b>analyse</b> range et regroupe : la typologie, les vues, les parties
communes, les familles, les règles, et le volet des صيغ (M-91). Rien n'est comparé au hasard : le Coran est lu tel qu'il
est, par sa logique interne (M-96). Description, pas d'interprétation. La description est arrêtée (M-95) : le
<a href='materiau.html'>matériau</a>, le <a href='registre_souple.html'>registre des paires</a>, les
<a href='ensembles.html'>racines</a> ; ses <a href='controle_description.html'>contrôles</a> (et la
<a href='evaluation_description.html'>revue M-93</a> qui les a demandés).</p>
<h2>Ce qui attend votre décision</h2>
{graphe}
<ul>{que}</ul>
<p class='small'>Lu dans <code>A_TRANCHER.md</code>, le seul fichier à lire ; chaque question y a son défaut.</p>
<h2>La typologie en un tableau (analyse, M-91)</h2>
<p>Chaque paire a une <b>forme</b> (lignes : où est ce qui est commun) et une <b>composition</b> (colonnes : d'un seul
tenant ou en morceaux ; le plus long bloc commun : un mot, un جزء court de 2 mots, une formule de 3 mots ou plus). À
côté, dans les tables : ses trous, ses natures (تشابه, اختلاف, ajout, remplacement, déplacement), sa quantité, sa sorte
de mots (M-84) et sa répétition (M-89).</p>
{tableau_typologie(rows)}
<h2>Les chiffres clés</h2>
<div class='wrap'><table>{chif}</table></div>
<h2>Vos validations à l'aveugle</h2>
<div class='wrap'><table><tr><th>journal</th><th>objet</th><th>résultat (oui sur réponses tranchées)</th>
<th>décision</th></tr>{val}</table></div>
<h2>Le registre des décisions en vigueur</h2>
<p>Une ligne par décision ; le détail est au journal (<code>JOURNAL.md</code>, entrée M-nn).</p>
<div class='wrap'><table><tr><th>journal</th><th>date</th><th>décision</th><th>état</th></tr>{dec}</table></div>
<h2>Les ponts avec l'étude des racines et des صيغ</h2>
<p>Les deux études se rejoignent à ces endroits (M-49 : deux moteurs, une même base, une fiche commune).</p>
<div class='wrap'><table><tr><th>journal</th><th>ce qui relie</th><th>page</th></tr>{pon}</table></div>
<h2>Le tri des pages (M-70)</h2>
{tri_des_pages()}"""
    return page("État de l'étude", corps)
