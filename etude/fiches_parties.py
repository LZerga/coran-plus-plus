"""Des fiches de parties communes plus claires (JOURNAL M-78, demande de l'auteur sur M-65 (1)) : la partie en tête, ses
textes alignés sur elle, ce qui change autour en phrases simples, ses prolongements écrits en arabe, ses familles.
Présentation seulement. Essai : `python -m etude.fiches_parties` écrit `fiches_essai.html` (6 fiches)."""

from __future__ import annotations

import collections
import csv
import html

from . import cases as CA
from . import parties as PA
from .chemins import SORTIES
from .pages_tableau import NOMS_FORMES, SCHEMA

E = html.escape
VISIBLES = 15             # textes visibles dans une fiche ; les autres sont repliés
REMPLISSAGES = 12         # remplissages montrés par case
MOTS_MAX = 8

STYLE = """<style>
.fc{border:1px solid var(--line);border-radius:10px;padding:10px 16px 12px;margin:18px 0}
.fc .tete{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 16px}
.fc .partie{direction:rtl;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:28px;font-weight:700;color:var(--s1)}
.fc .forme{font-size:14px;color:var(--ink2)}.fc .forme .sch{font-family:monospace}
.fc .resume{margin:4px 0 8px;font-size:15px}
.fc h4{margin:12px 0 4px;font-size:14px;text-transform:uppercase;letter-spacing:.04em;color:var(--ink2)}
.conc{border-collapse:collapse;direction:rtl;width:100%}
.conc td{padding:3px 6px;border-bottom:1px solid var(--line);font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:19px;vertical-align:middle}
.conc td.fixe{color:var(--s1);font-weight:700;white-space:nowrap}.conc td.av{text-align:left;color:var(--ink2)}
.conc td.ap{text-align:right;color:var(--ink2)}.conc td.tr{text-align:center;background:var(--soft)}
.conc td.ref{direction:ltr;font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:12px;color:var(--ink2);white-space:nowrap}
.conc td.vide{color:var(--grey);font-size:13px}
.cas{margin:6px 0 10px}.cas .nom{font-weight:600}.cas .rem{direction:rtl;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:18px;line-height:2}
.cas .rem span{display:inline-block;border:1px solid var(--line);border-radius:12px;padding:0 9px;margin:2px 3px}
.cas .rem span b{font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:11px;color:var(--ink2);font-weight:400;margin-right:4px}
.cas .phrase{font-size:14px;color:var(--ink2)}
.pro{border-collapse:collapse;margin:2px 0 6px;width:auto}.pro td{padding:2px 10px;border-bottom:1px solid var(--line);vertical-align:middle}
.pro td.qui{font-size:12px;color:var(--ink2);white-space:nowrap}.pro td.nb{font-size:12px;color:var(--ink2);white-space:nowrap}
.pro td.ar{direction:rtl;text-align:right;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:19px}
.pro td.ar a{text-decoration:none}.pro td.ar a:hover{text-decoration:underline}
.pro tr.ici td{background:var(--soft)}.pro tr.ici td.ar{font-weight:700;color:var(--s1)}
.pro .gr{color:var(--grey)}.pro .aj{color:var(--s1);font-weight:700}.pro tr.ici .gr{color:var(--ink2)}
.bt{display:inline-block;height:8px;background:var(--s3);border-radius:2px;vertical-align:middle}
.mxp{border-collapse:collapse;direction:rtl;margin:4px 0 4px auto}
.mxp th{font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:11px;color:var(--ink2);font-weight:400;padding:2px 6px;border:1px solid var(--line)}
.mxp td{border:1px solid var(--line);padding:2px 8px;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:18px;vertical-align:middle;max-width:24em}
.mxp td.fixe{background:var(--soft);color:var(--s1);font-weight:700;white-space:nowrap}
.mxp td.av{text-align:left;color:var(--ink2)}.mxp td.ap{text-align:right;color:var(--ink2)}.mxp td.tr{text-align:center}
.mxp td b{color:var(--ink);font-weight:600}.mxp td.vide{color:var(--grey);text-align:center;font-size:13px}
.mxp td.k0{background:color-mix(in srgb,var(--s1) 30%,transparent)}.mxp td.k1{background:color-mix(in srgb,var(--s2) 30%,transparent)}.mxp td.k2{background:color-mix(in srgb,var(--s3) 30%,transparent)}.mxp td.k3{background:color-mix(in srgb,#9b59b6 30%,transparent)}.mxp td.k4{background:color-mix(in srgb,#d4a017 30%,transparent)}.mxp td.k5{background:color-mix(in srgb,#16a5a5 30%,transparent)}
.mxp td{text-align:center}.mxp td:empty{border-left-color:transparent;border-right-color:transparent}
.mxp td.v{color:var(--ink);font-weight:600}
""" + "".join(f".mxp td.p{i}{{background:color-mix(in srgb,{c} 20%,transparent)}}" for i, c in enumerate(
    ("var(--s1)", "var(--s2)", "var(--s3)", "#9b59b6", "#d4a017", "#16a5a5", "#e67e22", "#e84393", "#27ae60", "#7f8c8d"))) + """
.mxp td.ref{direction:ltr;font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:12px;color:var(--ink2);white-space:nowrap}
.fc .pied{font-size:12px;color:var(--ink2);margin-top:10px;border-top:1px dashed var(--line);padding-top:4px}
</style>"""


def _n(v: int) -> str:
    return f"{v:,}".replace(",", " ")


def _pl(n: int, mot: str, pluriel: str | None = None) -> str:
    return f"{_n(n)} {mot if n == 1 else (pluriel or mot + 's')}"


def _court(mots: list[str]) -> str:
    return " ".join(mots) if len(mots) <= MOTS_MAX else " ".join(mots[:MOTS_MAX]) + " …"


def decouper(forms: list[str], pos: list[tuple[int, int]]) -> list[tuple[str, list[str]]]:
    """Un texte coupé sur sa partie commune : [('av', mots), ('fixe', mots), ('tr', mots), ('fixe', mots), …, ('ap', mots)]."""
    out, k = [("av", forms[:pos[0][0]])], 0
    for i, (d, n) in enumerate(pos):
        if i:
            out.append(("tr", forms[k:d]))
        out.append(("fixe", forms[d:d + n]))
        k = d + n
    out.append(("ap", forms[k:]))
    return out


COULEURS = ("var(--s1)", "var(--s2)", "var(--s3)", "#9b59b6", "#d4a017", "#16a5a5")   # un même remplissage, une couleur
PALES = 10                                                                         # couleurs pâles (mots plus loin, M-82)
TEINTE = 30                                                                        # % de la couleur dans le fond


def _fond(c: str) -> str:
    return f"background:color-mix(in srgb,{c} {TEINTE}%,transparent)"


def _cle(sorte: str, mots: list[str]) -> str:
    """Ce que lit la case (M-65 (1) (a)) : avant, le mot voisin (le dernier) ; après, le mot voisin (le premier) ;
    dans un trou, tout le trou ; « » quand il n'y a rien."""
    if not mots:
        return ""
    return mots[-1] if sorte == "av" else mots[0] if sorte == "ap" else " ".join(mots)


def _suite(col: str, mots: list[str]) -> list[str]:
    """Les mots lus depuis la partie (M-82) : avant, vers le début du texte ; après et dans un trou, dans l'ordre."""
    return mots[::-1] if col == "av" else mots


def _ordre(cnt: collections.Counter) -> list[str]:
    """Un seul ordre par colonne (et par place) : le plus fréquent d'abord, puis l'ordre des lettres."""
    return [f for f, _ in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))]


def matrice(p: PA.Partie, T, contexte: int = MOTS_MAX) -> tuple[str, dict[str, dict[str, str]]]:
    """La fiche en tableau : une ligne par texte ; de droite à gauche avant, morceaux de la partie, trous, après ; un même
    remplissage a la même couleur dans sa colonne (M-80). Avant et après, un mot par case, alignés sur la partie ; les
    lignes rangées de proche en proche, mot par mot depuis la partie (M-82). Rend aussi les couleurs du mot voisin (ou du
    trou), par colonne (av, tr0, tr1…, ap)."""
    lignes = []
    for t, pos in p.pos.items():
        cells, k = [], 0
        for sorte, mots in decouper(T[t].forms, pos):
            col = sorte if sorte != "tr" else f"tr{k}"
            k += sorte == "tr"
            cells.append((col, mots))
        lignes.append((t, cells))
    cols = [c for c, _ in lignes[0][1]] if lignes else []
    # une colonne vide dans tous les textes (par exemple « avant » quand la partie ouvre toujours le texte) est retirée
    vides = {c for c in cols if c != "fixe" and all(not dict(cells).get(c) for _, cells in lignes)}
    cols = [c for c in cols if c not in vides]
    lignes = [(t, [(c, m) for c, m in cells if c not in vides]) for t, cells in lignes]
    variables = [c for c in cols if c != "fixe"]
    compte = {c: collections.Counter() for c in variables}          # le mot voisin (ou le trou) : couleurs fortes
    loin = {c: collections.Counter() for c in variables if c in ("av", "ap")}   # les mots plus loin : couleurs pâles
    place = {c: collections.defaultdict(collections.Counter) for c in variables}  # le mot à chaque place : rangement
    for _, cells in lignes:
        for c, mots in cells:
            if c == "fixe":
                continue
            compte[c][_cle(c[:2], mots)] += 1
            s = _suite(c, mots)
            for k, w in enumerate(s):
                place[c][k][w] += 1
            if c in loin:
                loin[c].update(s[1:contexte])
    couleurs = {c: {f: COULEURS[i] for i, f in enumerate([f for f in _ordre(cnt) if f and cnt[f] >= 2][:len(COULEURS)])}
                for c, cnt in compte.items()}
    pales = {c: {f: i for i, f in enumerate([f for f in _ordre(cnt) if cnt[f] >= 2][:PALES])}
             for c, cnt in loin.items()}
    rangs = {c: {k: {w: i for i, w in enumerate(_ordre(cnt))} for k, cnt in pl.items()} for c, pl in place.items()}

    def cle_ligne(x):
        d = dict(x[1])
        return (tuple(tuple(rangs[c][k][w] for k, w in enumerate(_suite(c, d.get(c, []))))
                      for c in ordre_cols), tuple(int(z) for z in T[x[0]].refs[0].split(":")))

    # de proche en proche (M-82) : les trous, puis après, puis avant ; à chaque place, un seul ordre par colonne
    ordre_cols = [c for c in variables if c.startswith("tr")] + [c for c in ("ap", "av") if c in compte]
    lignes.sort(key=cle_ligne)
    larg = {c: min(contexte, max((len(dict(cells).get(c, [])) for _, cells in lignes), default=0)) or 1
            for c in ("av", "ap") if c in compte}
    noms = {"av": "avant", "ap": "après", "fixe": "partie"}
    tete = "".join(f"<th colspan='{larg[c]}'>{noms[c]}</th>" if c in larg else f"<th>{noms.get(c, 'trou')}</th>"
                   for c in cols) + "<th>référence</th>"

    def mot(c, w, k, debut="", fin=""):
        """Une case d'un mot ; k = 0 pour le mot voisin (couleur forte), sinon couleur pâle."""
        if k == 0:
            cl = "v" + (f" k{COULEURS.index(couleurs[c][w])}" if w in couleurs[c] else "")
        else:
            cl = f"p{pales[c][w]}" if w in pales[c] else ""
        return f"<td{(chr(32) + 'class=' + chr(39) + cl + chr(39)) if cl else ''}>{debut}{E(w)}{fin}</td>"

    rows = []
    for t, cells in lignes:
        tds = []
        for c, mots in cells:
            if c == "fixe":
                tds.append(f"<td class='fixe'>{E(' '.join(mots))}</td>")
                continue
            if c in larg:                                        # un mot par case, aligné sur la partie
                n = larg[c]
                s = _suite(c, mots)
                vus = [mot(c, w, k, "… " if c == "av" and k == n - 1 and len(s) > n else "",
                           " …" if c == "ap" and k == n - 1 and len(s) > n else "") for k, w in enumerate(s[:n])]
                if not s:
                    vus = ["<td class='vide'>Ø</td>"]
                vus += ["<td></td>"] * (n - len(vus))
                tds.extend(vus[::-1] if c == "av" else vus)
                continue
            if not mots:
                tds.append("<td class='vide'>Ø</td>")
                continue
            f = _cle(c[:2], mots)
            st = f" k{COULEURS.index(couleurs[c][f])}" if f in couleurs[c] else ""      # une classe courte (taille)
            tds.append(f"<td class='tr{st}'><b>{E(_court(mots))}</b></td>")
        refs = T[t].refs
        r = ", ".join(refs[:3]) + (f" (+{len(refs) - 3})" if len(refs) > 3 else "")
        rows.append(f"<tr>{''.join(tds)}<td class='ref'>{E(r)}</td></tr>")
    vis = "".join(rows[:VISIBLES])
    reste = ""
    if len(rows) > VISIBLES:
        reste = (f"<details><summary class='small'>les {len(rows) - VISIBLES} autres textes</summary>"
                 f"<div class='wrap'><table class='mxp'><tr>{tete}</tr>{''.join(rows[VISIBLES:])}</table></div></details>")
    return f"<div class='wrap'><table class='mxp'><tr>{tete}</tr>{vis}</table></div>{reste}", couleurs


NOM_CASE = {"avant": "Avant la partie (le mot qui la précède)", "après": "Après la partie (le mot qui la suit)",
            "cadre": "Entre deux morceaux (tout le trou)"}


def phrase_case(c: CA.Case) -> str:
    """La lecture d'une case, sans jargon."""
    n = len(c.remplissages)
    out = [f"{_pl(n, 'remplissage différent', 'remplissages différents')} pour {_pl(c.textes, 'texte')}"]
    bord = c.autres.get("bord", 0)
    if bord:
        out.append(f"la partie touche le bord dans {_pl(bord, 'texte')}")
    ar = sum(c.a_racine.values())
    if ar:
        out.append(f"{_pl(ar, 'remplissage')} à racine, de {_pl(len(c.racines), 'racine')}")
        g = c.genre
        if g == "un seul ensemble":
            out.append("tous de la même racine")
        elif g == "un ensemble dominant":
            r, part = c.dominante
            out.append(f"une racine domine : \u2068{r}\u2069 ({100 * part:.0f} %)")
        elif g == "dispersée":
            out.append("des racines variées, aucune ne domine")
        else:
            out.append("trop peu de mots à racine pour dire plus")
        if c.part_meme_racine is not None:
            out.append(f"deux remplissages différents ont la même racine dans {100 * c.part_meme_racine:.0f} % des cas")
    return " ; ".join(out) + "."


BORD = {"avant": "(début du texte)", "après": "(fin du texte)", "cadre": "(rien)"}


def bloc_case(c: CA.Case, couleurs: dict[str, str] | None = None, colores_seulement: bool = False) -> str:
    """Une case : ses remplissages (les mêmes couleurs que le tableau) et une phrase. Avec `colores_seulement`, seuls les
    remplissages colorés sont repris (les autres se lisent dans le tableau ; taille des pages, M-81)."""
    couleurs = couleurs or {}
    rem = [(w, k) for w, k in c.remplissages.most_common() if not colores_seulement or w in couleurs][:REMPLISSAGES]
    items = "".join(f"<span{(chr(32) + 'style=' + chr(39) + _fond(couleurs[w]) + chr(39)) if w in couleurs else ''}>"
                    f"{E(BORD[c.sorte] if w == 'bord' else _court(w.split()))}<b>×{k}</b></span>" for w, k in rem)
    reste = len(c.remplissages) - len(rem)
    plus = f" <i class='small' dir='ltr'>(et {reste} autres{', dans le tableau' if colores_seulement else ''})</i>" if reste > 0 else ""
    return (f"<div class='cas'><div class='nom'>{E(NOM_CASE[c.sorte])}</div><div class='rem'>{items}{plus}</div>"
            f"<div class='phrase'>{E(phrase_case(c))}</div></div>")


def _lien(g: str, par: dict, page: str = "", liens: set[str] | None = None) -> str:
    """Un lien vers la fiche quand elle est sur la page (`liens`), sinon la partie écrite en arabe."""
    q = par[g]
    n = f" <span class='small'>({_pl(q.textes, 'texte')})</span>"
    if liens is not None and g not in liens:
        return f"<span class='ar'>{E(q.partie)}</span>{n}"
    return f"<a href='{page}#{g}'>{E(q.partie)}</a>{n}"


ENFANTS_MAX = 10          # parties plus longues montrées dans une fiche


def ajoutes(court: str | None, long: str) -> str:
    """La partie `long`, les mots de `court` en gris, les mots ajoutés en couleur (M-82). Sans `court`, tout en couleur."""
    w = long.split()
    c = court.split() if court else []
    i = next((k for k in range(len(w) - len(c) + 1) if c and w[k:k + len(c)] == c), None)
    if i is None:
        return f"<span class='aj'>{E(long)}</span>"
    morceaux = [("aj", w[:i]), ("gr", c), ("aj", w[i + len(c):])]
    return " ".join(f"<span class='{k}'>{E(' '.join(m))}</span>" for k, m in morceaux if m)


def _barre(n: int, haut: int) -> str:
    return f"<span class='bt' style='width:{max(2, round(70 * n / max(haut, 1)))}px'></span> {_pl(n, 'texte')}"


def _rang_pro(nom: str, contenu: str, n: int, haut: int, ici: bool = False) -> str:
    return (f"<tr{' class=ici' if ici else ''}><td class='qui'>{nom}</td><td class='ar'>{contenu}</td>"
            f"<td class='nb'>{_barre(n, haut)}</td></tr>")


def _vers(g: str, par: dict, page: str, liens: set[str] | None, contenu: str) -> str:
    if liens is not None and g not in liens:
        return contenu
    return f"<a href='{page}#{g}'>{contenu}</a>"


def prolongements(p: PA.Partie, par: dict, page: str = "", liens: set[str] | None = None) -> str:
    """M-82 : un petit arbre (la partie plus courte, la partie de la fiche, les parties plus longues ; les mots ajoutés en
    couleur), ou, pour une partie en morceaux, un tableau de ses morceaux."""
    if p.continue_ and p.forme in PA.CO.CONTINUES:
        if not p.parent and not p.enfants:
            return ""
        haut = max([p.textes] + [par[g].textes for g in p.enfants] + ([par[p.parent].textes] if p.parent else []))
        rows = []
        if p.parent:
            q = par[p.parent]
            rows.append(_rang_pro("plus courte", _vers(q.groupe, par, page, liens, f"<span class='gr'>{E(q.partie)}</span>"),
                                  q.textes, haut))
        rows.append(_rang_pro("cette fiche", ajoutes(par[p.parent].partie, p.partie) if p.parent else E(p.partie),
                              p.textes, haut, True))
        for g in p.enfants[:ENFANTS_MAX]:
            q = par[g]
            rows.append(_rang_pro("plus longue", _vers(g, par, page, liens, ajoutes(p.partie, q.partie)), q.textes, haut))
        reste = len(p.enfants) - ENFANTS_MAX
        plus = f"<p class='small'>et {_pl(reste, 'autre partie plus longue', 'autres parties plus longues')}.</p>" if reste > 0 else ""
        return f"<table class='pro'>{''.join(rows)}</table>{plus}"
    if p.morceaux:
        rows = []
        for k, (m, g) in enumerate(p.morceaux, 1):
            if g:
                q = par[g]
                rows.append(f"<tr><td class='qui'>morceau {k}</td><td class='ar'>{_vers(g, par, page, liens, E(m))}</td>"
                            f"<td class='nb'>partie commune à lui seul : {_pl(q.textes, 'texte')}</td></tr>")
            else:
                rows.append(f"<tr><td class='qui'>morceau {k}</td><td class='ar'><span class='gr'>{E(m)}</span></td>"
                            f"<td class='nb'>pas une partie commune à lui seul</td></tr>")
        return f"<table class='pro'>{''.join(rows)}</table>"
    return ""


def familles_de(p: PA.Partie, T, fam: dict[str, tuple[str, str]], d: str = "souple") -> str:
    """fam : texte -> (famille, premier noyau). Dans combien de familles sont les textes de la partie."""
    c = collections.Counter()
    noyau = {}
    hors = 0
    for t in p.pos:
        x = fam.get(" ".join(T[t].forms))
        if x:
            c[x[0]] += 1
            noyau.setdefault(x[0], x[1])
        else:
            hors += 1
    if not c:
        return "<p>Aucun de ses textes n'est dans une famille.</p>"
    liens = " · ".join(f"<a href='familles_{d}.html#{E(noyau[f])}'>famille n° {E(f)}</a> : {_pl(n, 'texte')}"
                       for f, n in c.most_common(8)) + (" …" if len(c) > 8 else "")
    h = f" {_pl(hors, 'texte')} n'{'est' if hors == 1 else 'sont'} dans aucune famille." if hors else ""
    return f"<p>Ses textes sont dans {_pl(len(c), 'famille')} ({liens}).{h}</p>"


def corps(p: PA.Partie, par: dict, T, fam: dict, page: str = "", liens: set[str] | None = None, d: str = "souple",
          contexte: int = MOTS_MAX, colores_seulement: bool = False) -> str:
    """Le corps d'une fiche (M-80) : résumé, tableau coloré, ce qui change, prolongements, familles, pied."""
    clo = (f" Elle finit {_pl(p.cloture_textes, 'texte')} ; dans le Coran, ces textes ont "
           f"{_pl(p.cloture_occ, 'occurrence')}, dont {p.cloture_fin_verset} en fin de verset."
           if p.cloture_textes else " Elle ne finit aucun texte.")
    resume = f"Dans {_pl(p.textes, 'texte')}, réunis par {_pl(len(p.paires), 'paire')}.{clo}"
    places = ", ".join(f"{k} ({v})" for k, v in p.places.most_common())
    table, couleurs = matrice(p, T, contexte)
    cles, k = [], 0
    for c in p.cases:                                  # la case et sa colonne dans le tableau
        cles.append("av" if c.sorte == "avant" else "ap" if c.sorte == "après" else f"tr{k}")
        k += c.sorte == "cadre"
    cases = "".join(bloc_case(c, couleurs.get(cl), colores_seulement) for c, cl in zip(p.cases, cles)) or \
        "<p class='small'>Forme croisée : l'ordre change, pas de case.</p>"
    pro = prolongements(p, par, page, liens)
    pied = (f"n° {E(p.groupe)} · composition : {E(p.composition)}"
            + (f" · formule de l'inventaire (M-48) : {p.formule} segments dans tout le Coran" if p.formule else "")
            + f" · place dans les textes : {E(places)}"
            + (f" · mots : {E(p.sorte)} (M-84)" if getattr(p, "sorte", "") else ""))
    return f"""<p class='resume'>{resume}</p>
<h4>Les textes</h4>{table}
<h4>Ce qui change</h4>{cases}
{('<h4>' + ('Ses morceaux' if p.morceaux and not p.continue_ else 'Plus courte, plus longues') + '</h4>' + pro) if pro else ''}
<h4>Ses familles</h4>{familles_de(p, T, fam, d)}
<div class='pied'>{pied}</div>"""


def tete(p: PA.Partie) -> str:
    return (f"<span class='partie'>{E(p.partie)}</span> <span class='forme'><span class='sch'>{E(SCHEMA[p.forme])}</span> "
            f"{E(NOMS_FORMES.get(p.forme, p.forme))}</span>")


def fiche(p: PA.Partie, par: dict, T, fam: dict, page: str = "") -> str:
    return (f"<section class='fc' id='{E(p.groupe)}'><div class='tete'>{tete(p)}</div>"
            f"{corps(p, par, T, fam, page)}</section>")


def lire_familles(d: str) -> dict[str, tuple[str, str]]:
    p = SORTIES / "tables" / f"noyaux_{d}.csv"
    out = {}
    if p.exists():
        csv.field_size_limit(10 ** 9)
        with open(p, encoding="utf-8-sig", newline="") as f:
            for x in csv.DictReader(f):
                out.setdefault(x["texte"], (x["groupe"], x["noyau"]))
    return out


def choisir(ps: list[PA.Partie]) -> list[PA.Partie]:
    """L'exemple de M-77, puis, pour chaque forme, la partie la plus portée parmi celles de 5 à 25 textes (M-78)."""
    out = [p for p in ps if p.groupe == "S00936"][:1]          # و مَا … مِن دُون ٱللَّه (réponse à M-59 (2))
    for f in ("cadre x ▢ y", "chaîne x ▢ y ▢ z", "début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢"):
        xs = [p for p in ps if p.forme == f and 5 <= p.textes <= 25 and p not in out]
        if xs:
            out.append(max(xs, key=lambda p: (p.textes, len(p.paires), p.groupe)))
    return out


def page_essai(choisies: list[PA.Partie], par: dict, T, fam: dict) -> str:
    from .pages import page
    sommaire = "".join(f"<li><a href='#{E(p.groupe)}'><bdi class='ar'>{E(p.partie)}</bdi></a> — "
                       f"{E(NOMS_FORMES.get(p.forme, p.forme))} · <a href='parties_souple.html#{E(p.groupe)}'>l'ancienne fiche</a></li>"
                       for p in choisies)
    corps = f"""{STYLE}
<h1>Essai : des fiches de parties communes plus claires (M-78, M-80)</h1>
<p>Chaque fiche est un <b>tableau</b>, comme les matrices des familles : une ligne par texte, de droite à gauche ce qui
précède la partie, la partie (fond gris, en bleu), le trou s'il y en a un, ce qui suit, puis la référence. Dans les
colonnes qui changent, <b>un même remplissage a la même couleur</b> : on voit d'un coup d'œil ce qui revient. Avant et
après, la couleur suit le mot voisin de la partie (en gras). Sous le tableau, les mêmes couleurs dans « ce qui change »,
puis les prolongements et les familles. Six exemples (segments souples) ; « l'ancienne fiche » permet de comparer.
Rien n'est recalculé.</p>
<p><b>Prolongements, morceaux et fiches.</b> Une <b>fiche</b> décrit une seule partie commune. Ses
<b>prolongements</b> sont d'autres parties communes, plus longues ou plus courtes, qui commencent ou finissent pareil :
<bdi class='ar'>إِنّ فِى ذَٰلِك</bdi> se prolonge en <bdi class='ar'>إِنّ فِى ذَٰلِك لَءَايَة</bdi> et
<bdi class='ar'>إِنّ فِى ذَٰلِك لَءَايَٰت</bdi>, qui ont chacune leur fiche. Ses <b>morceaux</b> : une partie faite de
plusieurs morceaux (un cadre <bdi class='ar'>و مَا … مِن دُون ٱللَّه</bdi>) a chaque morceau pris seul
(<bdi class='ar'>و مَا</bdi>, <bdi class='ar'>مِن دُون ٱللَّه</bdi>), lui aussi partie commune avec sa fiche. Dans
l'ancienne page, la section « Prolongements et morceaux » montrait les plus grands arbres de prolongements à part ; ici,
chaque fiche donne les siens.</p>
<ol>{sommaire}</ol>
{''.join(fiche(p, par, T, fam, 'parties_souple.html') for p in choisies)}"""
    return page("Essai de fiches (M-78)", corps)


def main() -> None:
    import sys

    import yaml

    from . import calcul_parties as CP
    from . import corpus as C
    from . import pages
    from . import portes as PO
    from . import recensement as R
    from . import regles as RG
    from .chemins import ETUDE_DIR
    sys.stdout.reconfigure(encoding="utf-8")
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    d = "souple"
    r = R.recenser(units, d, params)
    Q = PO.surveilles(r.textes, params)
    cl, _ = CP.classes_de_la_table(r, CP._lire(SORTIES / "tables" / f"typologie_{d}.csv"), Q)
    ps, _ = CP.calculer(units, r, cl, RG.occurrences(units, r), CP.formules_de_la_table(d))
    par = {p.groupe: p for p in ps}
    ch = choisir(ps)
    (SORTIES / "fiches_essai.html").write_text(page_essai(ch, par, r.textes, lire_familles(d)), encoding="utf-8")
    pages.refaire_nav(SORTIES)
    print("fiches_essai.html :", ", ".join(f"{p.groupe} {p.partie}" for p in ch))


if __name__ == "__main__":
    main()
