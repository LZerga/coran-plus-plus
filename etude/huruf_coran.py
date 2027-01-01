"""Moteur 1 des حروف (M-122) : chaque حرف en lui-même, sur tout le Coran, sans aucune paire. Lu sur l'inventaire.

Un حرف : `huruf.est_harf` (M-104). Une fiche par base (لَا) et ses formes écrites (لَا، فَلَا، أَفَلَا). Ce qui se passe dans
les paires : moteur 2, `vue_huruf`.

`python -m etude.huruf_coran` : `tables/huruf_coran.csv`, `tables/huruf_coran.json`, page `huruf_coran.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
from dataclasses import dataclass, field

from . import inventaire as IN
from .chemins import SORTIES
from .ensembles import PLACES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc, _verset, _voisins

TOUCHE = {"racine": "un mot à racine", "harf": "un autre حرف", "autre": "un mot sans racine qui n'est pas un حرف", "": "rien (bord du segment)"}
C = lambda: field(default_factory=collections.Counter)  # noqa: E731


@dataclass
class Harf:
    base: str
    occurrences: int = 0
    formes: collections.Counter = C()
    places: dict[str, list[str]] = field(default_factory=dict)
    par_sourate: collections.Counter = C()
    place: collections.Counter = C()
    avant: collections.Counter = C()
    apres: collections.Counter = C()
    racine_avant: collections.Counter = C()
    racine_apres: collections.Counter = C()
    touche: collections.Counter = C()                  # la sorte du mot qui le suit
    plus_loin: collections.Counter = C()               # les autres حروف après lui, dans le segment, sans le toucher
    ailleurs: collections.Counter = C()                # la même forme écrite, là où elle n'est pas un حرف

    @property
    def nom(self) -> str:
        """La forme la plus courte parmi les plus simples : la base elle-même si elle est écrite, sinon la plus fréquente."""
        return self.base if self.base in self.formes else self.formes.most_common(1)[0][0]


def relever(inv) -> dict[str, Harf]:
    out: dict[str, Harf] = {}
    autres = collections.Counter(f for f, s in zip(inv["forme"], inv["sorte"]) if s != "harf")
    for _, g in inv.groupby("segment", sort=True):
        ws = list(g.itertuples(index=False))
        for i, w in enumerate(ws):
            if w.sorte != "harf":
                continue
            H = out.setdefault(w.base, Harf(w.base))
            H.occurrences += 1
            H.formes[w.forme] += 1
            H.places.setdefault(w.forme, []).append(w.ref)
            H.par_sourate[int(w.sourate)] += 1
            H.place["seul" if w.longueur == 1 else "début" if i == 0 else "fin" if i == w.longueur - 1 else "milieu"] += 1
            H.touche[ws[i + 1].sorte if i + 1 < len(ws) else ""] += 1
            for c, v in ((H.avant, w.avant), (H.apres, w.apres), (H.racine_avant, w.racine_avant), (H.racine_apres, w.racine_apres)):
                if v:
                    c[v] += 1
            for f in {x.forme for x in ws[i + 2:] if x.sorte == "harf"}:      # un segment compte une fois par place de ce حرف
                H.plus_loin[f] += 1
    for H in out.values():
        H.ailleurs = collections.Counter({f: autres[f] for f in H.formes if autres[f]})
    return out


def controler(hs: dict[str, Harf], inv) -> None:
    n = int((inv["sorte"] == "harf").sum())
    if sum(H.occurrences for H in hs.values()) != n or sum(sum(H.touche.values()) for H in hs.values()) != n:
        raise ValueError("huruf_coran : la somme des حروف n'est pas celle de l'inventaire")


def fiche(H: Harf, dans_paires: bool) -> str:
    formes = " · ".join(f"{_ar(f, 18)} <span class='small'>{nb(n)}</span>" for f, n in H.formes.most_common())
    ail = (f"<p class='small'>La même écriture n'est pas un حرف ailleurs : "
           + " · ".join(f"{_ar(f)} {nb(n)} fois" for f, n in H.ailleurs.most_common()) + ".</p>") if H.ailleurs else ""
    touche = " ; ".join(f"{TOUCHE[k]} {_pc(H.touche[k] / H.occurrences)}" for k in TOUCHE if H.touche[k])
    pl = "".join(f"<p class='pl'>{_ar(f, 18)} ({nb(n)}) : {' '.join(_verset(x) for x in H.places[f])}</p>" for f, n in H.formes.most_common())
    lien = f" <a href='vue_huruf.html#h-{E(H.base)}'>Ce حرف dans les paires</a>." if dans_paires else ""
    place = ", ".join(f"{p} {nb(H.place[p])}" for p in PLACES if H.place[p])
    sou = " · ".join(f"{s} ({n})" for s, n in sorted(H.par_sourate.items(), key=lambda x: (-x[1], x[0]))[:15])
    return f"""<details class='fiche' id='h-{E(H.base)}' data-t='{E(H.base + ' ' + ' '.join(H.formes))}'><summary>{_ar(H.nom, 20)}
<span class='small'> — {nb(H.occurrences)} places, {len(H.par_sourate)} sourates, {len(H.formes)} forme{'s' if len(H.formes) > 1 else ''}</span></summary><div class='corps'>
<p><b>Ses formes écrites</b> : {formes}.{lien}</p>{ail}
<p>Juste après lui : {touche}.</p>
<div class='wrap'><table><tr><th>ses voisins dans le segment</th><th>les plus fréquents</th></tr>{_voisins("le mot avant", H.avant)}{_voisins("le mot après", H.apres)}
{_voisins("la racine avant", H.racine_avant)}{_voisins("la racine après", H.racine_apres)}{_voisins("plus loin dans le segment, un autre حرف", H.plus_loin)}</table></div>
<p class='small'>Place dans le segment : {place}. Sourates : {sou}{' …' if len(H.par_sourate) > 15 else ''}.</p>
<details><summary class='small'>toutes ses places, forme par forme</summary>{pl}</details></div></details>"""


def page_huruf(hs: dict[str, Harf], s: dict, dans_paires: set[str]) -> str:
    ordre = sorted(hs.values(), key=lambda H: (-H.occurrences, H.base))
    corps = f"""{STYLE}
<h1>Les حروف dans le Coran</h1>
<p>Chaque حرف pris en lui-même, <b>dans tout le Coran</b>, sans regarder les paires (M-122) : ses formes, ses places, ses voisins.
Ce qu'il devient quand deux textes se ressemblent (il reste, il change, il s'ajoute) est une autre question :
<a href='vue_huruf.html'>les حروف dans les paires</a>. Rien n'est interprété : on relève et on compte.</p>
<p><b>Ce qui est un حرف ici</b> (M-104) : un mot sans racine, sans pronom collé, que l'annotation range parmi les particules.
<bdi class='ar-i'>لَكُم</bdi> et <bdi class='ar-i'>بِه</bdi> n'en sont donc pas, ni <bdi class='ar-i'>مَن</bdi> et
<bdi class='ar-i'>مَا</bdi> quand ils sont des أسماء. Une lettre collée au mot (<bdi class='ar-i'>بِ</bdi>, <bdi class='ar-i'>لِ</bdi>,
<bdi class='ar-i'>فَ</bdi>) reste dans son mot : elle se lit dans <a href='composition.html'>la composition des mots</a>. La
<bdi class='ar-i'>و</bdi> de conjonction est un mot à part.</p>
<p><b>{nb(s['occurrences'])}</b> places, <b>{nb(s['huruf'])}</b> حروف, {nb(s['formes'])} formes écrites. Les cinq premiers font
{_pc(s['part_cinq'])} des places ; la <bdi class='ar-i'>و</bdi> à elle seule {_pc(s['part_waw'])}.</p>
<h2>Comment lire une fiche</h2>
<ul><li>Une fiche par حرف : <bdi class='ar-i'>فَلَا</bdi> et <bdi class='ar-i'>أَفَلَا</bdi> sont dans la fiche de <bdi class='ar-i'>لَا</bdi>.</li>
<li><b>Les voisins</b> sont pris dans le même segment : rien ne passe par-dessus une pause. « La racine avant, après » est la plus
proche, en sautant les mots sans racine.</li>
<li><b>Plus loin dans le segment</b> : les autres حروف qui viennent après lui sans le toucher (<bdi class='ar-i'>مَا … إِلَّا</bdi>). Le nombre
est celui des places de ce حرف que l'autre suit. Le segment entier, écrit avec ce qu'il a de fixe, est dans <a href='segment_seul.html'>le segment seul</a>.</li></ul>
<h2>Les fiches, une par حرف</h2>
<p class='small'>Par nombre de places. Table : <code>tables/huruf_coran.csv</code>, sur l'inventaire <code>tables/inventaire_mots.csv</code>.</p>
<p><input id='q' placeholder='chercher un حرف' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(H, H.base in dans_paires) for H in ordre)}
{CHERCHER}"""
    return page("Les حروف dans le Coran", corps)


def resume(hs: dict[str, Harf]) -> dict:
    n = sum(H.occurrences for H in hs.values())
    tri = sorted(hs.values(), key=lambda H: -H.occurrences)
    return {"occurrences": n, "huruf": len(hs), "formes": sum(len(H.formes) for H in hs.values()),
            "part_cinq": sum(H.occurrences for H in tri[:5]) / n, "part_waw": hs["و"].occurrences / n if "و" in hs else 0,
            "liste": [[H.nom, H.occurrences] for H in tri]}


def calculer(inv, dans_paires: set[str], sorties=SORTIES) -> dict:
    hs = relever(inv)
    controler(hs, inv)
    s = resume(hs)
    with open(sorties / "tables" / "huruf_coran.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["harf", "places", "sourates", "formes", "ailleurs_pas_harf", *[f"place_{p}" for p in PLACES],
                    *[f"suivi_{k or 'rien'}" for k in TOUCHE], "mots_apres", "racines_apres", "huruf_plus_loin"])
        lis = lambda c: " | ".join(f"{a} ({n})" for a, n in c.most_common(20))  # noqa: E731
        for H in sorted(hs.values(), key=lambda H: (-H.occurrences, H.base)):
            w.writerow([H.nom, H.occurrences, len(H.par_sourate), lis(H.formes), lis(H.ailleurs), *[H.place[p] for p in PLACES],
                        *[H.touche[k] for k in TOUCHE], lis(H.apres), lis(H.racine_apres), lis(H.plus_loin)])
    (sorties / "tables" / "huruf_coran.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (sorties / "huruf_coran.html").write_text(page_huruf(hs, s, dans_paires), encoding="utf-8")
    return s


def main() -> None:
    from . import description as DS
    sys.stdout.reconfigure(encoding="utf-8")
    inv = IN.lire()
    textes = {t for x in DS.lire_paires("souple", False) for t in (x["texte_a"], x["texte_b"])}      # pour le lien seulement
    base = {f: b for f, b, s in zip(inv["forme"], inv["base"], inv["sorte"]) if s == "harf"}
    s = calculer(inv, {base[f] for t in textes for f in t.split() if f in base})
    print({k: v for k, v in s.items() if k != "liste"}, s["liste"][:8])


if __name__ == "__main__":
    main()
