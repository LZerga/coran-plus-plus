"""M-106 : deux listes pour juger la règle des حروف (M-104).

1. Les paires qui ne diffèrent que par des حروف : tous les mots qui ne sont pas des حروف, des deux côtés, sont alignés à
   un mot identique ; ce qui diffère n'est fait que de حروف.
2. Les paires qui n'ont en commun que des حروف : aucun mot aligné hors des حروف ; le moule commun est la suite des حروف
   partagés.

`python -m etude.listes_m106` : `tables/listes_m106.json`, page `listes_m106.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time

from . import composition as CO
from . import couleurs as CL
from . import essai_m104 as M
from . import description as DS
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page


def lire(d: str, r, pos: dict, coupe: dict, alignement: str) -> dict:
    csv.field_size_limit(10 ** 9)
    idx = {" ".join(t.forms): t for t in r.textes}
    seulement_diff, seulement_communs, avec_colles = [], [], []
    diff_par_harf = collections.Counter()
    moules = collections.Counter()
    if True:                                         # M-113 : les paires et les structures de حروف
        for x in DS.lire_paires(d):
            A, B = idx[x["texte_a"]].seg.els, idx[x["texte_b"]].seg.els
            res = P.compare(A, B, choix=alignement)
            ha = [M.est_harf(e, pos, coupe) for e in A]
            hb = [M.est_harf(e, pos, coupe) for e in B]
            m = res.matches
            inv = {j: i for i, (j, _) in m.items()}
            pleins_a = [i for i in range(len(A)) if not ha[i]]
            pleins_b = [j for j in range(len(B)) if not hb[j]]
            ligne = {"id": x["id"], "texte_a": x["texte_a"], "refs_a": x["refs_a"], "texte_b": x["texte_b"],
                     "refs_b": x["refs_b"], "couleurs": x["couleurs"]}
            # 1. ne diffèrent que par des حروف
            if pleins_a and all(i in m and m[i][1] == 0 and not hb[m[i][0]] for i in pleins_a) \
                    and all(j in inv for j in pleins_b):
                dif_a = [A[i].form for i in range(len(A)) if ha[i] and not (i in m and m[i][1] == 0)]
                dif_b = [B[j].form for j in range(len(B)) if hb[j] and not (j in inv and m[inv[j]][1] == 0)]
                if dif_a or dif_b:
                    ligne["difference"] = " ".join(dif_a) + " / " + " ".join(dif_b)
                    seulement_diff.append(ligne)
                    for w in dif_a + dif_b:
                        diff_par_harf[w] += 1
            # 1 bis. aussi des حروف collés avant la base : couples de même base dont seule la case avant change
            def colle(i):
                j, c = m[i]
                if c == 0:
                    return True
                if c not in (1, 2) or hb[j]:
                    return False
                ca_, cb_ = coupe.get(A[i].ref), coupe.get(B[j].ref)
                return bool(ca_ and cb_) and ca_["base"] == cb_["base"] and ca_["apres"] == cb_["apres"] \
                    and ca_["autre"] == cb_["autre"] and ca_["avant"] != cb_["avant"]
            if pleins_a and all(i in m and colle(i) for i in pleins_a) and all(j in inv for j in pleins_b) \
                    and "difference" not in ligne and any(m[i][1] != 0 for i in pleins_a):
                ligne["difference"] = " ; ".join(f"{A[i].form} / {B[m[i][0]].form}" for i in pleins_a if m[i][1] != 0)
                avec_colles.append(dict(ligne))
            # 2. rien en commun hors des حروف
            if not any(not ha[i] and not hb[j] for i, (j, _) in m.items()):
                moule = " … ".join(A[i].form for i in sorted(m) if m[i][1] == 0 and ha[i] and hb[m[i][0]])
                ligne["moule"] = moule
                seulement_communs.append(ligne)
                moules[moule] += 1
    return {"seulement_diff": seulement_diff, "diff_par_harf": diff_par_harf.most_common(30), "avec_colles": avec_colles,
            "seulement_communs": seulement_communs, "moules": moules.most_common(30)}


def _paire(x: dict, note: str) -> str:
    ca, cb = CL.lire(x["couleurs"])
    return (f"<div class='pr'><div class='ar'>{CL.html(x['texte_a'].split(), ca)}</div>"
            f"<div class='ar'>{CL.html(x['texte_b'].split(), cb)}</div>"
            f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])} · {E(x['id'])} · <span class='ar-i'>{E(note)}</span></div></div>")


def page_listes(L: dict) -> str:
    s, v = L["souple"], L["aya"]

    def liste(ls, cle, titre):
        return (f"<details class='fiche'><summary><b>{E(titre)}</b> <span class='small'>— {nb(len(ls))} paires</span></summary>"
                f"<div class='cote'>{''.join(_paire(x, x[cle]) for x in ls)}</div></details>")
    g1 = barres([w for w, _ in s["diff_par_harf"][:12]], [("segments souples", [n for _, n in s["diff_par_harf"][:12]], "var(--s1)")],
                "Paires qui ne diffèrent que par des حروف : les حروف qui font la différence")
    g2 = barres([m_ or "—" for m_, _ in s["moules"][:10]], [("segments souples", [n for _, n in s["moules"][:10]], "var(--s2)")],
                "Paires qui n'ont en commun que des حروف : les moules les plus fréquents")
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}.fiche{{margin:10px 0}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Listes M-106 : les paires et les حروف</h1>
<p>Deux listes pour juger la règle des حروف (M-104). Un حرف : un mot sans racine et sans pronom collé, rangé parmi les
particules (ni pronom, ni démonstratif, ni relatif, ni اسم شرط ou استفهام). Page faite avant la décision ; la règle retenue ensuite est dans M-108, M-109 et M-113.</p>
{CL.LEGENDE}

<h2>1. Les paires qui ne diffèrent que par des حروف</h2>
<p>Tous les mots qui ne sont pas des حروف sont communs, à la même place relative ; ce qui diffère n'est fait que de
حروف : <b>{nb(len(s['seulement_diff']))}</b> paires en segments, <b>{nb(len(v['seulement_diff']))}</b> en versets. Avec la
règle, ces paires sont « identiques » dans la vue des mots ; toute leur différence est dans la vue des حروف.</p>
{g1}
{liste(s['seulement_diff'], 'difference', 'segments souples : la liste (la différence : A / B)')}
{liste(v['seulement_diff'], 'difference', 'versets : la liste')}
<p>En comptant aussi les حروف <b>collés devant la base</b> (un mot de même base dont seules les lettres collées avant
changent, comme <span class='ar-i'>فَأَقِيمُوا / أَقِيمُوا</span>, le reste identique) : <b>{nb(len(s['avec_colles']))}</b>
paires de plus en segments, <b>{nb(len(v['avec_colles']))}</b> en versets.</p>
{liste(s['avec_colles'], 'difference', 'segments souples : avec des حروف collés (la différence)')}
{liste(v['avec_colles'], 'difference', 'versets : avec des حروف collés')}

<h2>2. Les paires qui n'ont en commun que des حروف</h2>
<p>Aucun mot commun hors des حروف : <b>{nb(len(s['seulement_communs']))}</b> paires en segments,
<b>{nb(len(v['seulement_communs']))}</b> en versets. Ce qu'elles partagent est un moule de حروف (la suite des حروف
communs) ; avec la règle, elles quitteraient la vue des mots et resteraient entières dans la vue des حروف. Elles pourraient
faire une entrée à part.</p>
{g2}
{liste(s['seulement_communs'], 'moule', 'segments souples : la liste (le moule commun)')}
{liste(v['seulement_communs'], 'moule', 'versets : la liste')}
<p class='small'>Table : <code>tables/listes_m106.json</code>.</p>"""
    return page("Listes M-106 : les paires et les حروف", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    from .description import alignement
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    pos = dict(zip(units["ref"], units["ann_pos"]))
    coupe = CO.unites_coupees()
    L = {}
    for d in params["decoupages"]:
        L[d] = lire(d, R.recenser(units, d, params), pos, coupe, alignement(params))
        print(d, len(L[d]["seulement_diff"]), len(L[d]["avec_colles"]), len(L[d]["seulement_communs"]), L[d]["diff_par_harf"][:8], L[d]["moules"][:5],
              round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "listes_m106.json").write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "listes_m106.html").write_text(page_listes(L), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
