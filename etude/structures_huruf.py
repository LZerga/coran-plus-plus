"""M-107 (3), M-108 : l'entrée « Structures de حروف » (décision de l'auteur) : les paires qui n'ont en commun que des
حروف, rangées par leur moule (la suite des حروف partagés), toutes, en couleur.

Lit `tables/listes_m106.json` (étape « listes M-106 » du calcul entier). `python -m etude.structures_huruf` : page
`structures_huruf.html`."""

from __future__ import annotations

import collections
import json
import sys

from . import couleurs as CL
from .chemins import SORTIES
from .pages import E, barres, nb, page


def _paire(x: dict) -> str:
    ca, cb = CL.lire(x["couleurs"])
    return (f"<div class='pr'><div class='ar'>{CL.html(x['texte_a'].split(), ca)}</div>"
            f"<div class='ar'>{CL.html(x['texte_b'].split(), cb)}</div>"
            f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])} · {E(x['id'])}</div></div>")


def page_structures(L: dict) -> str:
    def partie(d, titre):
        par = collections.defaultdict(list)
        for x in L[d]["seulement_communs"]:
            par[x["moule"] or "—"].append(x)
        moules = sorted(par.items(), key=lambda t: -len(t[1]))
        g = barres([m for m, _ in moules[:12]], [(titre, [len(v) for _, v in moules[:12]], "var(--s2)")],
                   f"{titre} : les moules (suite des حروف partagés)")
        det = "".join(f"<details class='fiche'><summary><span class='ar-i'>{E(m)}</span> <span class='small'>— {nb(len(v))} "
                      f"paires</span></summary><div class='cote'>{''.join(_paire(x) for x in v)}</div></details>"
                      for m, v in moules)
        return (f"<p>{nb(len(L[d]['seulement_communs']))} paires, {nb(len(moules))} moules.</p>{g}{det}")
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}.fiche{{margin:6px 0}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Structures de حروف</h1>
<p>Votre entrée à part (M-107) : les paires de la porte qui n'ont <b>aucun mot plein commun</b> ; ce qu'elles partagent est
un moule de حروف, comme <span class='ar-i'>و مَا … إِلَّا …</span>. Rangées par moule (la suite des حروف partagés, dans
l'ordre du premier texte). Dans la vue des mots, leurs حروف sont en gris (vue des حروف, M-108).</p>
{CL.LEGENDE}
<h2>Segments souples</h2>{partie('souple', 'segments souples')}
<h2>Versets</h2>{partie('aya', 'versets')}
<p class='small'>Table : <code>tables/listes_m106.json</code> (clé <code>seulement_communs</code>).</p>"""
    return page("Structures de حروف", corps)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    L = json.loads((SORTIES / "tables" / "listes_m106.json").read_text(encoding="utf-8"))
    (SORTIES / "structures_huruf.html").write_text(page_structures(L), encoding="utf-8")
    print("structures", {d: len(L[d]["seulement_communs"]) for d in L})


if __name__ == "__main__":
    main()
