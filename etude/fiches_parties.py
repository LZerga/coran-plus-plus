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
.fc .partie{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:28px;font-weight:700;color:var(--s1)}
.fc .forme{font-size:14px;color:var(--ink2)}.fc .forme .sch{font-family:monospace}
.fc .resume{margin:4px 0 8px;font-size:15px}
.fc h4{margin:12px 0 4px;font-size:14px;text-transform:uppercase;letter-spacing:.04em;color:var(--ink2)}
.conc{border-collapse:collapse;direction:rtl;width:100%}
.conc td{padding:3px 6px;border-bottom:1px solid var(--line);font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:19px;vertical-align:middle}
.conc td.fixe{color:var(--s1);font-weight:700;white-space:nowrap}.conc td.av{text-align:left;color:var(--ink2)}
.conc td.ap{text-align:right;color:var(--ink2)}.conc td.tr{text-align:center;background:var(--soft)}
.conc td.ref{direction:ltr;font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:12px;color:var(--ink2);white-space:nowrap}
.conc td.vide{color:var(--grey);font-size:13px}
.cas{margin:6px 0 10px}.cas .nom{font-weight:600}.cas .rem{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:18px;line-height:2}
.cas .rem span{display:inline-block;border:1px solid var(--line);border-radius:12px;padding:0 9px;margin:2px 3px}
.cas .rem span b{font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:11px;color:var(--ink2);font-weight:400;margin-right:4px}
.cas .phrase{font-size:14px;color:var(--ink2)}
.pro a,.pro span.ar{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:18px}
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


def concordance(p: PA.Partie, T) -> str:
    """Les textes de la partie, alignés sur elle (de droite à gauche : avant, partie, trou, partie, après)."""
    lignes = []
    for t, pos in sorted(p.pos.items(), key=lambda kv: tuple(int(z) for z in T[kv[0]].refs[0].split(":"))):
        cells = []
        for sorte, mots in decouper(T[t].forms, pos):
            if sorte == "fixe":
                cells.append(f"<td class='fixe'>{E(' '.join(mots))}</td>")
            else:
                # avant la partie, on garde les mots les plus proches d'elle (les derniers)
                txt = (_court(mots) if sorte != "av" or len(mots) <= MOTS_MAX else "… " + " ".join(mots[-MOTS_MAX:]))
                cells.append(f"<td class='{sorte}'>{E(txt)}</td>" if mots else f"<td class='{sorte} vide'>—</td>")
        refs = T[t].refs
        r = ", ".join(refs[:3]) + (f" (+{len(refs) - 3})" if len(refs) > 3 else "")
        lignes.append(f"<tr>{''.join(cells)}<td class='ref'>{E(r)}</td></tr>")
    vis = "".join(lignes[:VISIBLES])
    reste = ""
    if len(lignes) > VISIBLES:
        reste = (f"<details><summary class='small'>les {len(lignes) - VISIBLES} autres textes</summary>"
                 f"<table class='conc'>{''.join(lignes[VISIBLES:])}</table></details>")
    return f"<div class='wrap'><table class='conc'>{vis}</table></div>{reste}"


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


def bloc_case(c: CA.Case) -> str:
    items = "".join(f"<span>{E(BORD[c.sorte] if w == 'bord' else _court(w.split()))}<b>×{k}</b></span>"
                    for w, k in c.remplissages.most_common(REMPLISSAGES))
    reste = len(c.remplissages) - REMPLISSAGES
    plus = f" <span class='small'>… et {reste} autres</span>" if reste > 0 else ""
    return (f"<div class='cas'><div class='nom'>{E(NOM_CASE[c.sorte])}</div><div class='rem'>{items}{plus}</div>"
            f"<div class='phrase'>{E(phrase_case(c))}</div></div>")


def _lien(g: str, par: dict, page: str = "") -> str:
    q = par[g]
    return f"<a href='{page}#{g}'>{E(q.partie)}</a> <span class='small'>({_pl(q.textes, 'texte')})</span>"


def prolongements(p: PA.Partie, par: dict, page: str = "") -> str:
    out = []
    if p.continue_ and p.forme in PA.CO.CONTINUES:
        out.append("Plus courte : " + (_lien(p.parent, par, page) if p.parent else "<span class='small'>aucune</span>"))
        if p.enfants:
            out.append(f"Plus longues ({len(p.enfants)}) : " + " · ".join(_lien(g, par, page) for g in p.enfants[:10])
                       + (" …" if len(p.enfants) > 10 else ""))
    elif p.morceaux:
        out.append("Ses morceaux : " + " · ".join(
            (_lien(g, par, page) if g else f"<span class='ar'>{E(m)}</span> <span class='small'>(pas une partie commune à lui seul)</span>")
            for m, g in p.morceaux))
    return "<div class='pro'>" + "<br>".join(out) + "</div>" if out else ""


def familles_de(p: PA.Partie, T, fam: dict[str, tuple[str, str]]) -> str:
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
    liens = " · ".join(f"<a href='familles_souple.html#{E(noyau[f])}'>famille n° {E(f)}</a> : {_pl(n, 'texte')}"
                       for f, n in c.most_common(8)) + (" …" if len(c) > 8 else "")
    h = f" {_pl(hors, 'texte')} n'{'est' if hors == 1 else 'sont'} dans aucune famille." if hors else ""
    return f"<p>Ses textes sont dans {_pl(len(c), 'famille')} ({liens}).{h}</p>"


def fiche(p: PA.Partie, par: dict, T, fam: dict, page: str = "") -> str:
    nom = NOMS_FORMES.get(p.forme, p.forme)
    clo = (f" Elle finit {_pl(p.cloture_textes, 'texte')} ; dans le Coran, ces textes ont "
           f"{_pl(p.cloture_occ, 'occurrence')}, dont {p.cloture_fin_verset} en fin de verset."
           if p.cloture_textes else " Elle ne finit aucun texte.")
    resume = f"Dans {_pl(p.textes, 'texte')}, réunis par {_pl(len(p.paires), 'paire')}.{clo}"
    places = ", ".join(f"{k} ({v})" for k, v in p.places.most_common())
    cases = "".join(bloc_case(c) for c in p.cases) or "<p class='small'>Forme croisée : l'ordre change, pas de case.</p>"
    pro = prolongements(p, par, page)
    pied = (f"n° {E(p.groupe)} · composition : {E(p.composition)}"
            + (f" · formule de l'inventaire (M-48) : {p.formule} segments dans tout le Coran" if p.formule else "")
            + f" · place dans les textes : {E(places)}")
    return f"""
<section class='fc' id='{E(p.groupe)}'>
<div class='tete'><span class='partie'>{E(p.partie)}</span>
<span class='forme'><span class='sch'>{E(SCHEMA[p.forme])}</span> {E(nom)}</span></div>
<p class='resume'>{resume}</p>
<h4>Les textes</h4>{concordance(p, T)}
<h4>Ce qui change</h4>{cases}
{'<h4>Elle se prolonge</h4>' + pro if pro else ''}
<h4>Ses familles</h4>{familles_de(p, T, fam)}
<div class='pied'>{pied}</div>
</section>"""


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
<h1>Essai : des fiches de parties communes plus claires (M-78)</h1>
<p>Votre demande (M-65 (1)) : des fiches mieux écrites. Chaque fiche montre d'abord <b>la partie</b> et sa forme, puis
<b>ses textes alignés sur elle</b> (de droite à gauche : ce qui précède, la partie en couleur, le trou, ce qui suit),
puis <b>ce qui change</b> autour en phrases simples, <b>ses prolongements</b> écrits en arabe et <b>ses familles</b>.
Six exemples (segments souples) ; le lien « l'ancienne fiche » permet de comparer. Rien n'est recalculé : ce sont les
mêmes chiffres. Si la forme vous convient, toutes les fiches seront refaites ainsi.</p>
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
