"""La typologie en exemples (JOURNAL M-55 ; M-58 : la typologie par la forme).

Lit `tables/typologie_souple.csv`. Pour chaque forme et chaque composition, des paires tirées au hasard (graine fixée),
les mots qui changent mis en évidence ; puis un exemple de chaque sorte de trou et de chaque nature. Présentation
seulement. (python -m etude.typologie_exemples)
"""

from __future__ import annotations

import collections
import csv
import difflib
import random

from . import formes as FM
from .chemins import SORTIES
from .pages import E, barres, page

GRAINE = 20261201
N_EX = 2
COMPOSITION_MIN = 20          # une composition a ses exemples à partir de 20 paires ; en dessous, son nombre seulement
SCHEMAS = {"cadre x ▢ y": "les deux bords sont communs, un trou au milieu",
           "chaîne x ▢ y ▢ z": "les deux bords sont communs, plusieurs trous",
           "début commun x ▢": "le début est commun, la fin change : la clôture change",
           "fin commune ▢ y": "la fin est commune, le début change : l'ouverture change",
           "milieu ▢ x ▢": "une partie commune au milieu, les deux bords changent",
           "croisée": "les parties communes ne sont pas dans le même ordre",
           "sans partie commune": "aucune partie commune (paires trouvées par bases ou par racines, ou un seul petit mot isolé)"}


def _lire() -> list[dict]:
    with open(SORTIES / "tables" / "typologie_souple.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def marquer(a: list[str], b: list[str]) -> tuple[str, str]:
    """Les deux textes, les mots hors des blocs communs mis en évidence."""
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    ga, gb = set(), set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            ga.update(range(i1, i2))
            gb.update(range(j1, j2))
    f = lambda ws, g: " ".join(f"<mark>{E(w)}</mark>" if i in g else E(w) for i, w in enumerate(ws))  # noqa: E731
    return f(a, ga), f(b, gb)


def colorer(x: dict) -> tuple[str, str]:
    """M-88 : les deux textes d'une paire, les mots communs en couleur (colonne `couleurs` de la typologie) ; sans cette
    colonne, l'ancienne marque (les mots hors des blocs communs mis en évidence)."""
    from . import couleurs as CL
    a, b = x["texte_a"].split(), x["texte_b"].split()
    c = CL.lire(x.get("couleurs") or "")
    if not c or len(c[0]) != len(a) or len(c[1]) != len(b):
        return marquer(a, b)

    def mot(w: str, k: str) -> str:
        if k == ".":
            return E(w)
        if k.startswith("r"):
            r = k[2:]
            return f"<span class='cr' title='{E(r) if r else 'même base'}'>{E(w)}</span>"
        return f"<span class='c{k}'>{E(w)}</span>"
    return " ".join(mot(w, k) for w, k in zip(a, c[0])), " ".join(mot(w, k) for w, k in zip(b, c[1]))


LEGENDE = ("<p class='legende small'>Dans chaque paire (M-88) : <span class='cb'>mots identiques en suite</span> · "
           "<span class='cs'>mot seul partagé</span> · <span class='cr'>même racine ou même base, à la même place "
           "(تشابه ; la racine au survol)</span> · sans couleur : ce qui diffère.</p>")


def exemple(x: dict) -> str:
    ta, tb = colorer(x)
    pc = (f"partie commune (M-64) : <bdi class='ar' style='font-size:15px'>{E(x['partie_commune'])}</bdi> · "
          if x.get("partie_commune") else "")
    info = (f"{pc}{E(x.get('type', ''))} · trous : {E(x.get('trous', ''))} · natures : {E(x.get('natures', '') or '—')} · "
            f"{100 * float(x.get('quantite') or 0):.0f} % de mots identiques · ancien type {E(x.get('type_ancien', ''))}")
    return (f"<div class='ex'><div class='ar t'>{ta}</div><div class='refs'>{E(x['refs_a'])}</div>"
            f"<div class='ar t'>{tb}</div><div class='refs'>{E(x['refs_b'])}</div><div class='small'>{info}</div></div>")


def tirer(xs: list[dict], n: int, rng: random.Random) -> list[dict]:
    xs = sorted(xs, key=lambda x: (x["texte_a"], x["texte_b"]))
    return rng.sample(xs, min(n, len(xs)))


def page_exemples(rows: list[dict]) -> str:
    rng = random.Random(GRAINE)
    par_forme = collections.defaultdict(list)
    for x in rows:
        par_forme[x["forme"]].append(x)
    g1 = barres([f.split(" ")[0] if f != "sans partie commune" else "sans" for f in FM.FORMES],
                [("paires", [len(par_forme[f]) for f in FM.FORMES], "var(--s1)")], "Paires par forme (segments souples)")
    sections = []
    for f in FM.FORMES:
        xs = par_forme[f]
        par_c = collections.defaultdict(list)
        for x in xs:
            par_c[x["composition"]].append(x)
        sous = []
        for c in list(FM.COMPOSITIONS) + ["—"]:
            if not par_c.get(c):
                continue
            n = len(par_c[c])
            ex = "".join(exemple(x) for x in tirer(par_c[c], N_EX, rng)) if n >= COMPOSITION_MIN else ""
            sous.append(f"<h3>{E(c if c != '—' else 'sans partie commune')} <span class='small'>— {n:,} paires</span></h3>{ex}")
        sections.append(f"<section class='type'><h2>{E(f)} <span class='small'>— {len(xs):,} paires</span></h2>"
                        f"<p>{E(SCHEMAS[f])}.</p>{''.join(sous)}</section>")
    trous = []
    for s in FM.TROU_SORTES:
        xs = [x for x in rows if x["trous"] == s]
        if xs:
            trous.append(f"<h3>{E(s)} <span class='small'>— {len(xs):,} paires dont tous les trous sont de cette sorte</span></h3>"
                         f"{''.join(exemple(x) for x in tirer(xs, 1, rng))}")
    natures = []
    for g, ns in FM.GROUPES_NATURES:
        natures.append(f"<h3>{E(g)}</h3>")
        for n in ns:
            xs = [x for x in rows if x["natures"] == n]          # une seule nature dans la paire : l'exemple est net
            if xs:
                natures.append(f"<p><b>{E(n)}</b> <span class='small'>— {len(xs):,} paires n'ont que ce changement</span></p>"
                               f"{''.join(exemple(x) for x in tirer(xs, 1, rng))}")
    corps = f"""
<style>.type{{border-top:1px solid var(--line);margin-top:14px}}.ex{{border-left:3px solid var(--s1);padding:4px 10px;margin:10px 0}}
.ex .t{{font-size:20px;line-height:1.9}}mark{{background:var(--soft);color:var(--s2);font-weight:600;padding:0 2px;border-radius:3px}}
h3{{font-size:15px;margin:12px 0 2px}}</style>
<h1>La typologie en exemples</h1>
<p>M-58 (décision de l'auteur) : chaque paire se lit par sa <b>forme</b> (où est la partie commune), sa <b>composition</b>
(continue ou discontinue ; mot, جزء court ou formule) et ses <b>trous</b> (vide d'un côté, un mot pour un mot, plusieurs
mots), avec la nature de chaque changement. Pour chaque forme et chaque composition d'au moins {COMPOSITION_MIN} paires :
{N_EX} paires tirées au hasard (graine {GRAINE}). Les mots qui changent sont surlignés ; les références ouvrent le
verset ; sous chaque paire, son type, ses trous, ses natures, sa part de mots identiques et son ancien type.</p>
{g1}
{''.join(sections)}
<section class='type'><h2>Les sortes de trous</h2>{''.join(trous)}</section>
<section class='type'><h2>Les natures</h2><p class='small'>Un exemple de chaque nature, pris parmi les paires qui n'ont que ce
changement.</p>{''.join(natures)}</section>"""
    return page("La typologie en exemples", corps)


def ecrire(sorties=SORTIES) -> dict:
    rows = _lire()
    (sorties / "typologie_exemples.html").write_text(page_exemples(rows), encoding="utf-8")
    return {"paires": len(rows), "formes": dict(collections.Counter(x["forme"] for x in rows)),
            "types": dict(collections.Counter(x["type"] for x in rows).most_common(20))}


def main() -> None:
    import json
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(ecrire(), ensure_ascii=False))
    from . import pages
    pages.refaire_nav(SORTIES)


if __name__ == "__main__":
    main()
