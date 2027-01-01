"""M-93, M-95 : les contrôles de la description (revue systématique demandée par l'auteur, M-91 ; refaite à l'arrêt de
la description, M-95).

`python -m etude.audit` : relit le corpus et les tables, vérifie que la description se tient (données, couleurs refaites
sur toutes les paires, registre, pages), écrit `tables/audit.json`. Ne change rien : ni le texte, ni les tables. Chaque
contrôle dit ce qu'il vérifie, ce qu'il trouve, et donne des exemples. (La revue M-93 elle-même est gardée dans
`tables/audit_m93.json`.)"""

from __future__ import annotations

import collections
import csv
import html
import json
import re
import sys
import time

from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES

TABLES = SORTIES / "tables"
EXEMPLES = 5


def _lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    p = TABLES / nom
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _n(v: int) -> str:
    return f"{v:,}".replace(",", " ")


def _cle(a: str, b: str) -> frozenset:
    return frozenset((a, b))


def controle(nom: str, objet: str, ok: bool, trouve: str, exemples: list | None = None) -> dict:
    return {"nom": nom, "objet": objet, "ok": bool(ok), "trouve": trouve, "exemples": (exemples or [])[:EXEMPLES]}


def verifier(d: str, r, nb_versets: dict[int, int], params: dict) -> list[dict]:
    """Les contrôles des données d'un découpage. `r` : le recensement ; `nb_versets` : sourate -> nombre de versets."""
    from . import couleurs as CL
    from . import description as DS
    from . import entiers as EN
    from . import portes as PO
    out = []
    T = r.textes
    textes = {" ".join(t.forms): t for t in T}
    typo, fiches, desc = _lire(f"typologie_{d}.csv"), _lire(f"fiches_{d}.csv"), _lire(f"description_{d}.csv")

    # 1. les textes : chacun une seule fois, avec toutes ses références
    doublons = len(T) - len(textes)
    out.append(controle("textes uniques", "un même texte (mêmes formes) n'est qu'un texte, avec toutes ses références",
                        doublons == 0, f"{_n(len(T))} textes, {doublons} en double"))

    # 2. les références : sourate:verset existants
    mauvaises = []
    for t in T:
        for ref in t.refs:
            m = re.fullmatch(r"(\d+):(\d+)", ref)
            if not m or not (1 <= int(m[1]) <= 114) or not (1 <= int(m[2]) <= nb_versets.get(int(m[1]), 0)):
                mauvaises.append(ref)
    out.append(controle("références valides", "chaque référence est un verset qui existe (sourate:verset)",
                        not mauvaises, f"{len(mauvaises)} référence(s) invalide(s)", mauvaises))

    # 3. les paires : la même liste dans la porte, la description et la typologie
    kt = [_cle(x["texte_a"], x["texte_b"]) for x in typo]
    kf = [_cle(x["texte_a"], x["texte_b"]) for x in fiches]
    kd = [_cle(x["texte_a"], x["texte_b"]) for x in desc]
    st, sf, sd = set(kt), set(kf), set(kd)
    out.append(controle("mêmes paires partout", "les paires de la porte sont celles de la description et de la typologie",
                        st == sf == sd and len(kt) == len(st) and len(kf) == len(sf) and len(kd) == len(sd),
                        f"porte {_n(len(kf))}, description {_n(len(kd))}, typologie {_n(len(kt))} ; seulement dans l'une : "
                        f"{len(sf ^ sd)} (porte / description), {len(sf ^ st)} (porte / typologie)",
                        [" / ".join(sorted(k)) for k in list((sf ^ sd) | (sf ^ st))]))
    memes_num = all(x["id"] == y["id"] and x["texte_a"] == y["texte_a"] for x, y in zip(fiches, desc)) and len(fiches) == len(desc)
    out.append(controle("mêmes numéros", "chaque paire de la description a le numéro et l'ordre de la porte (S00001…)",
                        memes_num, "identiques" if memes_num else "différents"))
    soi = [x["texte_a"] for x in desc if x["texte_a"] == x["texte_b"]]
    out.append(controle("pas de paire d'un texte avec lui-même", "les deux textes d'une paire sont différents",
                        not soi, f"{len(soi)} paire(s)", soi))
    absents = [x["texte_a"] for x in desc if x["texte_a"] not in textes] + [x["texte_b"] for x in desc if x["texte_b"] not in textes]
    out.append(controle("textes des paires connus", "chaque texte d'une paire est un texte du découpage, mot pour mot",
                        not absents, f"{len(absents)} texte(s) inconnu(s)", absents))

    # 4. l'ordre des deux textes d'une paire
    def premiere(t):
        s, a = t.refs[0].split(":")
        return int(s), int(a)
    desordre = [x for x in desc if x["texte_a"] in textes and x["texte_b"] in textes
                and premiere(textes[x["texte_a"]]) > premiere(textes[x["texte_b"]])]
    out.append(controle("ordre des textes", "le texte A vient avant le texte B dans le Coran (première référence)",
                        not desordre, f"{_n(len(desordre))} paire(s) où A vient après B",
                        [f"{x['refs_a']} / {x['refs_b']}" for x in desordre]))

    # 5. les couleurs : une par mot, pour chaque paire
    sans, faux = 0, []
    for x in desc:
        c = CL.lire(x.get("couleurs") or "")
        if not c:
            sans += 1
        elif len(c[0]) != len(x["texte_a"].split()) or len(c[1]) != len(x["texte_b"].split()):
            faux.append(f"{x['refs_a']} / {x['refs_b']}")
    out.append(controle("couleurs complètes", "chaque mot de chaque paire a sa couleur (table de la description)",
                        sans == 0 and not faux, f"{sans} paire(s) sans couleurs, {len(faux)} de longueur fausse", faux))

    # 6. les vis-à-vis : réciproques, et de même sorte ; un mot identique fait face au même mot
    mauvais = []
    for x in desc:
        c = CL.lire(x.get("couleurs") or "")
        if not c:
            continue
        a, b = x["texte_a"].split(), x["texte_b"].split()
        for i, t in enumerate(c[0]):
            k, j, _, _, _ = CL.analyser(t)
            if k == ".":
                continue
            ok = j is not None and j < len(b) and CL.analyser(c[1][j])[:2] == (k, i) and (k == "r" or a[i] == b[j])
            if not ok:
                mauvais.append(f"{x['id']} : {a[i]}")
        nb_a = sum(1 for t in c[0] if CL.sorte(t) != ".")
        nb_b = sum(1 for t in c[1] if CL.sorte(t) != ".")
        if nb_a != nb_b:
            mauvais.append(f"{x['id']} : {nb_a} mots colorés en A, {nb_b} en B")
    out.append(controle("vis-à-vis réciproques", "chaque mot coloré a un vis-à-vis qui le désigne en retour, de la même "
                        "sorte ; un mot identique fait face au même mot", not mauvais, f"{len(mauvais)} écart(s)", mauvais))

    # 7. la marque « à vérifier (A3) » : exactement la vue « à vérifier » de la porte
    ns = DS.fiches_de_la_table(r, fiches)
    av = {x["id"] for x, f in zip(fiches, ns) if PO.nom_vue(f, params) == "a_verifier"}
    marques = {x["id"] for x in desc if x["marque"]}
    out.append(controle("marque « à vérifier (A3) »", "la marque est sur les paires de la vue « à vérifier » de la porte, et "
                        "sur elles seules (M-91, M-94 (1))", av == marques,
                        f"{len(marques)} paires marquées ; vue de la porte : {len(av)}", sorted(av ^ marques)))

    # 8. la typologie (analyse) d'accord avec la description
    vides = [x for x in typo if x["forme"] == "sans partie commune"]
    incoh = [x for x in typo if (x["forme"] == "sans partie commune") != (not x["partie_commune"])]
    out.append(controle("forme et partie commune", "« sans partie commune » si et seulement si la partie commune est vide",
                        not incoh, f"{len(incoh)} paire(s) ; {len(vides)} paires sans partie commune",
                        [f"{x['refs_a']} / {x['refs_b']}" for x in incoh]))
    couleurs = {(x["texte_a"], x["texte_b"]): x["couleurs"] for x in desc}
    bleu_vide = [x for x in vides if any(CL.sorte(t) == "b" for t in (couleurs.get((x["texte_a"], x["texte_b"])) or "").split())]
    out.append(controle("paires sans partie commune", "une paire sans partie commune n'a pas de suite identique (bleu)",
                        not bleu_vide, f"{len(bleu_vide)} paire(s) sans partie commune ont pourtant une suite identique",
                        [f"{x['refs_a']} / {x['refs_b']} : {x['texte_a']} / {x['texte_b']}" for x in bleu_vide]))
    sans_ent = sum(1 for x in typo if x.get("entier") not in EN.ORDRE)
    out.append(controle("un texte dans l'autre", "chaque paire dit si un de ses textes est tout entier dans l'autre (colonne `entier`)",
                        sans_ent == 0, f"{sans_ent} paire(s) sans réponse"))
    sans_rep = sum(1 for x in typo if not x.get("repetition"))
    out.append(controle("répétition complète", "chaque paire a sa répétition (colonne `repetition` de la typologie)",
                        sans_rep == 0, f"{sans_rep} paire(s) sans répétition calculée"))

    # 9. les jugements : les paires jugées sont-elles encore des paires ?
    if d == "aya":                                                             # M-151 : deux paires de versets
        voulues = PO.jugees(d)
        manquent = [" / ".join(sorted(p)) for p in voulues if _cle(*p) not in sd]
        out.append(controle("paires de versets que vous avez fait entrer", "chaque « oui » de la dernière recherche est une paire d'aujourd'hui (M-151)", not manquent,
                            f"{len(voulues)} paires acceptées, {len(manquent)} absente(s)", manquent))
    if d == "souple":
        perdues = []
        sst = {_cle(x["texte_a"], x["texte_b"]) for x in _lire(f"structures_{d}.csv")} \
            if (TABLES / f"structures_{d}.csv").exists() else set()             # M-113 : une paire jugée peut être une structure
        for nom in sorted(p.name for p in TABLES.glob("validation*_cle.csv")):
            for c in _lire(nom):
                if _cle(c["texte_a"], c["texte_b"]) not in sd | sst:
                    perdues.append(f"{nom} n° {c['num']} : {c.get('refs_a', '')} / {c.get('refs_b', '')}")
        out.append(controle("paires jugées toujours présentes", "chaque paire d'une validation est une paire d'aujourd'hui (ou une structure de حروف, M-113)",
                            not perdues, f"{len(perdues)} paire(s) jugée(s) absente(s) des paires actuelles", perdues))
        voulues = PO.jugees()
        manquent = [" / ".join(sorted(p)) for p in voulues if _cle(*p) not in sd]
        out.append(controle("paires que vous avez fait entrer", "chaque « oui » du dehors est une paire d'aujourd'hui (M-138)", not manquent,
                            f"{len(voulues)} paires acceptées, {len(manquent)} absente(s)", manquent))
    return out


def couleurs_refaites(r, desc: list[dict], ordre: str = "voisins", alignement: str = P.LECTURE,
                      huruf: str | None = None) -> tuple[dict, dict]:
    """M-95, M-96 : les couleurs de chaque paire refaites depuis le comparateur, comparées à la table ; et ce que montre
    l'alignement (couples de même base en orange, de même racine en violet)."""
    from . import couleurs as CL
    idx = {" ".join(t.forms): t for t in r.textes}
    ecarts, c = [], collections.Counter()
    for x in desc:
        A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
        res = P.compare(A, B, choix=alignement)
        ca, cb = CL.codes(A, B, res=res, ordre=ordre, huruf=huruf)
        if CL.ecrire(ca, cb) != x["couleurs"]:
            ecarts.append(f"{x['id']} : {x['refs_a']} / {x['refs_b']}")
        for i, (j, k) in res.matches.items():
            if k in (1, 2, 3) and ca[i] != "h" and cb[j] != "h":      # M-108 : un حرف non ancré va à la vue des حروف
                c["alignes"] += 1
                c["orange"] += CL.sorte(ca[i]) == "r"
                c["base" if k in (1, 2) else "racine"] += CL.sorte(ca[i]) == "r"
    ctl = controle("couleurs refaites", "les couleurs de chaque paire, refaites depuis le seul comparateur, sont celles de "
                   "la table ; tout couple aligné de même base (orange) ou de même racine (violet) est en couleur "
                   "(M-93 (2), M-96 (1))",
                   not ecarts and c["alignes"] == c["orange"],
                   f"{len(ecarts)} paire(s) différente(s) ; {_n(c['orange'])} couples en couleur sur {_n(c['alignes'])} "
                   f"alignés ({_n(c['base'])} de même base, {_n(c['racine'])} de même racine)",
                   ecarts)
    return ctl, dict(c)


def registre(d: str, desc: list[dict], n_textes: int, n_segments: int,
             formules_a_part: bool = False, idx: dict | None = None, sortent: dict | None = None) -> tuple[list[dict], dict]:
    """M-95 : le registre (pages `registre_<d>_*.html`) contient toutes les paires, chacune sous ses deux textes ; chaque
    texte a une première place, et une seule ; chaque segment (ou verset) est à sa place. M-115 : avec `formules_a_part`,
    une paire « formule seule » n'y est pas lue, et ses deux textes renvoient à sa formule. M-135 : une paire de `sortent` ({numéro : sort})
    n'y est pas lue ; elle l'est dans la page de son sort."""
    out = []
    vus, places, renvois, tailles = collections.Counter(), collections.Counter(), 0, {}
    renvoi_f: dict[int, set] = collections.defaultdict(set)
    pages = sorted(SORTIES.glob(f"registre_{d}_[0-9][0-9][0-9].html"))
    for p in pages:
        h = p.read_text(encoding="utf-8")
        tailles[p.name] = round(p.stat().st_size / 1e6, 2)
        m = re.search(r"<script type='application/json' id='donnees'>(.*?)</script>", h, re.S)
        D = json.loads(m.group(1).replace("<\\/", "</")) if m else {"p": {}}
        for k, ps in D["p"].items():
            for x in ps:
                vus[x[5]] += 1
        for k in re.findall(r"class='e0?' id='t(\d+)'", h):          # M-96 : « e » (avec paires) ou « e0 » (sans)
            places[int(k)] += 1
        for bout in h.split(" id='t")[1:]:                                # M-115 : les renvois vers les formules
            mk = re.match(r"(\d+)'", bout)
            if not mk:
                continue
            k = int(mk.group(1))
            ligne = bout.split("<span class='ar'>", 1)[0]
            renvoi_f[k].update(html.unescape(f) for f in re.findall(r"formules_registre_[a-z]+\.html#f-([^']+)'", ligne))
        renvois += h.count("class='er'")
    ids = [x["id"] for x in desc]
    fo = {x["id"] for x in desc if formules_a_part and x.get("formule")}
    sortent = sortent or {}
    mal = [i for i in ids if vus[i] != (0 if i in fo or i in sortent else 2)] + [i for i in vus if i not in set(ids)]
    out.append(controle("chaque paire sous ses deux textes", "dans le registre, chaque paire de la porte se lit sous ses deux "
                        "textes (deux fois), et aucune autre ; une paire « formule seule » (M-115) ou sortie (M-135) n'y est pas lue", not mal,
                        f"{_n(sum(1 for i in ids if vus[i] == 2))} paires sur {_n(len(ids))} lues deux fois, {_n(len(fo))} "
                        f"« formule seule » non lues, {_n(len(sortent))} sorties ; {len(mal)} écart(s)", mal))
    if sortent:
        from .registre import PAGES
        PAGE = PAGES[d]
        lues = {f: set(re.findall(r"\b[SV]\d{5}\b", (SORTIES / f).read_text(encoding="utf-8"))) for f in set(PAGE.values())}
        perdues = [i for i, v in sortent.items() if i not in lues[PAGE[v]]]
        out.append(controle("aucune paire perdue", "chaque paire sortie du registre se lit dans la page où elle va (M-135)", not perdues,
                            f"{_n(len(sortent) - len(perdues))} paires sur {_n(len(sortent))} ; {len(perdues)} perdue(s)", perdues))
    if fo:
        idx = idx or {}
        sans_renvoi = [x["id"] for x in desc if x["id"] in fo
                       and not all(x["formule"].replace(" ", "_") in renvoi_f.get(idx.get(t), ())
                                   for t in (x["texte_a"], x["texte_b"]))]
        out.append(controle("renvoi vers la formule", "les deux textes d'une paire « formule seule » renvoient à sa formule "
                            "(M-115)", not sans_renvoi, f"{len(sans_renvoi)} paire(s) sans renvoi", sans_renvoi))
    sans = [k for k in range(n_textes) if places[k] != 1]
    out.append(controle("chaque texte à sa première place", "chaque texte du découpage a une première place dans le registre, "
                        "et une seule", not sans, f"{_n(n_textes - len(sans))} textes sur {_n(n_textes)} ; {len(sans)} écart(s)",
                        [f"texte {k} : {places[k]} place(s)" for k in sans]))
    total = sum(places.values()) + renvois
    out.append(controle("chaque segment à sa place", "le registre suit tout le texte : une ligne par segment (ou verset), "
                        "première place ou renvoi", total == n_segments,
                        f"{_n(total)} lignes ({_n(renvois)} renvois) pour {_n(n_segments)} {'segments' if d == 'souple' else 'versets'}"))
    entree = SORTIES / f"registre_{d}.html"
    n_a3 = entree.read_text(encoding="utf-8").count("class='pr a3'") if entree.exists() else 0
    m_a3 = sum(1 for x in desc if x["marque"] and x["id"] not in sortent)
    out.append(controle("liste des paires « à vérifier (A3) »", "la page d'entrée du registre réunit les paires marquées",
                        n_a3 == m_a3, f"{n_a3} paires listées, {m_a3} marquées"))
    return out, {"pages": len(pages), "paires_lues_deux_fois": sum(1 for i in ids if vus[i] == 2), "renvois": renvois,
                 "taille_max_mo": max(tailles.values()) if tailles else 0,
                 "taille_totale_mo": round(sum(tailles.values()), 1)}


def mots_seuls(desc: list[dict]) -> dict:
    """Les mots seuls partagés (côté A), les واو, les « place non unique », l'ordre inverse (M-93 (3), M-87)."""
    from . import couleurs as CL
    c = collections.Counter()
    ex = []
    for x in desc:
        a = x["texte_a"].split()
        ca = CL.lire(x["couleurs"])[0]
        inv = False
        for w, t in zip(a, ca):
            k, _, _, _, mq = CL.analyser(t)
            inv |= "x" in mq
            c["mots_inverses"] += "x" in mq
            if k not in "sw":
                continue
            c["tous"] += 1
            c["waw"] += k == "w"
            if "nu" in mq:
                c["place_non_unique"] += 1
                c["place_non_unique_sans_waw"] += k != "w"
        c["paires_ordre_inverse"] += inv
        if inv and len(ex) < EXEMPLES:
            ex.append(f"{x['refs_a']} / {x['refs_b']} : " + " ".join(w for w, t in zip(a, ca) if "x" in CL.analyser(t)[4]))
        c["paires_a3"] += bool(x["marque"])
    return {**dict(c), "exemples_ordre_inverse": ex}


PERIMES = {   # textes dépassés par une décision (M-93) : (fichier, motif, ce qu'il contredit)
    "plan.py (navigation)": ("etude/plan.py", "trois questions", "M-89, M-140 : cinq questions"),
    "état de l'étude (méthode)": ("sorties/etat.html", "décrite par sa forme", "M-91 : la forme est dans l'analyse"),
    "état de l'étude (hasard)": ("sorties/etat.html", "Tout est comparé au hasard", "M-85 : le hasard est une marque"),
    "état de l'étude (à venir)": ("sorties/etat.html", "À venir (M-68)", "M-83, M-84 : faits"),
    "vue « à vérifier » (raison)": ("sorties/vue_a_verifier_souple.html", "le hasard en produit presque autant",
                                    "M-85, M-91 : « à vérifier » est une marque de votre jugement"),
    "vue « à vérifier » (lot 3)": ("sorties/vue_a_verifier_souple.html", "Les résultats du lot 3 seront donnés",
                                   "le lot 3 est fait depuis M-25"),
    "README (méthode)": ("README.md", "On les range selon les", "M-58, M-73, M-86 : la méthode a changé"),
    "README (groupes)": ("README.md", "en groupes", "M-76 : le mot « groupe » n'est plus employé"),
    "accueil (validations)": ("sorties/index.html", "six validations faites", "M-83 jugée"),
    "version du texte": ("etude/corpus.py", "1.0.2", "le fichier Tanzil lu est la version 1.1"),
}


def pages_du_calcul() -> list[str]:
    """Les pages que le calcul entier écrit (M-95) : la navigation (sauf les résultats des anciennes validations), le
    registre, l'accueil, l'état, les archives, le matériau. Les pages d'essai rangées ne sont pas refaites. Les deux pages
    de la revue sont écrites depuis ces contrôles, après eux : elles ne se contrôlent pas elles-mêmes."""
    from . import plan
    anciennes = {"validation_resultats.html", "validation_m47_resultats.html", "validation_m48_resultats.html",
                 "validation_m50_resultats.html", "validation_m63_resultats.html", "validation_m67_resultats.html",
                 "controle_description.html", "evaluation_description.html"}
    noms = ["index.html", "etat.html", "archives.html", "materiau.html", "vue_a_verifier_souple.html",
            "vue_a_verifier_aya.html", "registre_souple.html", "registre_aya.html"]
    for e in plan.ETAGES:
        for f, _, _, v in e["pages"]:
            if f in anciennes or f == "archives.html":
                continue
            noms.append(f)
            if v:
                noms.append(f.replace("_souple.html", "_aya.html"))
    noms += sorted(p.name for p in SORTIES.glob("registre_*_[0-9][0-9][0-9].html"))
    return list(dict.fromkeys(noms))


HISTOIRE = {"etat.html", "archives.html", "chiffres.html", "vue_a_verifier_souple.html", "vue_a_verifier_aya.html"}
# pages qui gardent l'histoire des décisions (le registre, les archives, la vue rangée) : elles peuvent nommer le hasard


def pages_et_textes() -> dict:
    """Les pieds de page, les nombres à virgule, les textes dépassés, le poids des pages."""
    sans_pied, virgules, tailles, absentes, hasard = [], {}, {}, [], {}
    for nom in pages_du_calcul():
        f = SORTIES / nom
        if not f.exists():
            absentes.append(nom)
            continue
        h = f.read_text(encoding="utf-8")
        tailles[nom] = round(f.stat().st_size / 1e6, 2)
        if "class='trace'" not in h:
            sans_pied.append(nom)
        t = re.sub(r"<script.*?</script>|<style.*?</style>|<code>.*?</code>|<[^>]+>", " ", h, flags=re.S)
        n = len(re.findall(r"(?<![\d:.,])[1-9]\d{0,2},\d{3}(?!\d)", t))
        if n:
            virgules[nom] = n
        if nom not in HISTOIRE:                     # M-96 : le hasard sort de l'étude
            th = re.sub(r"<nav.*?</nav>|<script.*?</script>|<style.*?</style>|<code>.*?</code>|<[^>]+>", " ", h, flags=re.S)
            k = len(re.findall(r"hasard", th, flags=re.I))
            if k:
                hasard[nom] = k
    perimes = []
    for nom, (fichier, motif, raison) in PERIMES.items():
        f = ETUDE_DIR / fichier
        if f.exists() and motif in f.read_text(encoding="utf-8"):
            perimes.append({"ou": nom, "fichier": fichier, "texte": motif, "contredit": raison})
    lourdes = sorted(((v, k) for k, v in tailles.items() if v >= 5), reverse=True)
    return {"pages": len(tailles), "absentes": absentes, "sans_pied": sans_pied, "nombres_a_virgule": virgules,
            "perimes": perimes, "lourdes_mo": [[k, v] for v, k in lourdes], "hasard": hasard}


def controles_pages(p: dict) -> list[dict]:
    return [
        controle("pages présentes", "chaque page de la navigation et du registre existe", not p["absentes"],
                 f"{p['pages']} pages ; {len(p['absentes'])} absente(s)", p["absentes"]),
        controle("pied de traçabilité", "chaque page écrite par le calcul dit le texte, l'annotation, la forme, le code et "
                 "la date (M-93, M-95)", not p["sans_pied"], f"{len(p['sans_pied'])} page(s) sans pied", p["sans_pied"]),
        controle("nombres écrits avec une espace", "aucun nombre écrit avec une virgule de milliers (12 824, pas 12,824)",
                 not p["nombres_a_virgule"], f"{len(p['nombres_a_virgule'])} page(s)",
                 [f"{k} : {v}" for k, v in p["nombres_a_virgule"].items()]),
        controle("le hasard retiré", "aucune page vivante ne compare au hasard ni n'en parle (M-96) ; seuls le registre des "
                 "décisions et les archives le nomment", not p.get("hasard"),
                 f"{len(p.get('hasard') or {})} page(s)", [f"{k} : {v}" for k, v in (p.get("hasard") or {}).items()]),
        controle("textes à jour", "aucun des textes dépassés relevés par la revue M-93", not p["perimes"],
                 f"{len(p['perimes'])} texte(s) dépassé(s)", [f"{x['ou']} : « {x['texte']} »" for x in p["perimes"]]),
    ]


def _code() -> str:
    from . import trace
    return trace.code()


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    nb = {int(k): int(v) for k, v in units.groupby("sura")["aya"].max().to_dict().items()}
    res = {}
    for d in params["decoupages"]:
        r = R.recenser(units, d, params)
        desc = _lire(f"description_{d}.csv")
        ctl = verifier(d, r, nb, params)
        from . import tri_epars as TR
        from .description import alignement as choix_alignement, huruf as choix_huruf, ordre_inverse
        c_coul, alignement = couleurs_refaites(r, desc, ordre_inverse(params), choix_alignement(params),
                                                    choix_huruf(params))
        c_reg, reg = registre(d, desc, len(r.textes), r.n_segments,                      # M-115
                              bool(params["description"].get("formules_a_part")),
                              {" ".join(t.forms): k for k, t in enumerate(r.textes)},
                              {k: v for k, v in TR.lire(d=d).items() if v not in TR.RESTENT})   # M-135
        res[d] = {"controles": ctl + [c_coul] + c_reg, "paires": len(desc), "alignement": alignement, "registre": reg,
                  "mots_seuls": mots_seuls(desc)}
        for c in res[d]["controles"]:
            print(d, "OK " if c["ok"] else "NON", c["nom"], "—", c["trouve"], flush=True)
    res["pages"] = pages_et_textes()
    res["controles_pages"] = controles_pages(res["pages"])
    for c in res["controles_pages"]:
        print("pages", "OK " if c["ok"] else "NON", c["nom"], "—", c["trouve"], flush=True)
    res["date"] = time.strftime("%Y-%m-%d")
    res["code"] = _code()
    tous = [c for d in params["decoupages"] for c in res[d]["controles"]] + res["controles_pages"]
    res["justes"], res["total"] = sum(c["ok"] for c in tous), len(tous)
    (TABLES / "audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{res['justes']} contrôles justes sur {res['total']} ; durée {round(time.time() - t0)} s", flush=True)


if __name__ == "__main__":
    main()
