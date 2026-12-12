"""Pages du lot 2 : familles et noyaux (matrices, gabarits), cadres retrouvés dans tout le Coran. M-76 : la page s'appelle
`familles_*.html` ; le code et les tables gardent le nom `groupe` pour une famille."""

from __future__ import annotations

import collections

from . import groupes as G
from .pages import E, NOMS, barres, page
from .recensement import Recensement

CSS2 = """
.mx{border-collapse:collapse;direction:rtl;margin:6px 0}
.mx td,.mx th{border:1px solid var(--line);padding:2px 6px;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:17px;white-space:nowrap}
.mx th{font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:11px;color:var(--ink2)}
.mx td.lab{font-family:system-ui,'Segoe UI',Arial,sans-serif;font-size:11px;color:var(--ink2);direction:ltr;text-align:left}
.k-fixe,.k-quasi-fixe{background:var(--soft)}.k-alternance{background:var(--hl)}
.k-facultatif{color:var(--s1)}.k-libre{color:var(--s2)}.vide{color:var(--grey);font-size:12px}
.centre td{font-weight:600}
details.nx{border-top:1px solid var(--line);padding:6px 0}details.nx summary{cursor:pointer}
.gab{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:18px}
.bar{display:inline-block;height:12px;vertical-align:middle;border-radius:2px}
"""

SORTES_COURT = {"fixe": "fixe", "quasi-fixe": "q-fixe", "alternance": "alt.", "facultatif": "fac.", "libre": "libre"}


def _refs(t, n=4) -> str:
    rs = t.refs
    return ", ".join(rs[:n]) + (f" … (+{len(rs) - n})" if len(rs) > n else "")


def table_matrice(r: Recensement, m: G.Matrice) -> str:
    head = "<tr><th>texte</th>" + "".join(f"<th>{SORTES_COURT[s]}</th>" for s in m.sortes) + "</tr>"
    rows = []
    for i, k in enumerate(m.lignes):
        t = r.textes[k]
        lab = f"<b class='niv-{t.niveau}'>{t.niveau}</b> {E(_refs(t))} · {t.n_occ}× · {len(t.suras)} s."
        cells = "".join(
            f"<td class='k-{s}'>{E(m.case(i, c)) if m.case(i, c) != 'Ø' else '<span class=vide>Ø</span>'}</td>"
            for c, s in enumerate(m.sortes))
        rows.append(f"<tr class='{'centre' if i == m.centre else ''}'><td class='lab'>{lab}</td>{cells}</tr>")
    return f"<div class='wrap'><table class='mx'>{head}{''.join(rows)}</table></div>"


def page_groupes(r: Recensement, e: G.Etage2) -> str:
    taille = {gi: len(g) for gi, g in enumerate(e.groupes, 1)}
    nb_noyaux = collections.Counter(n.groupe for n in e.noyaux)
    blocs = []
    for n in e.noyaux:
        niv = collections.Counter(r.textes[k].niveau for k in n.membres)
        if n.m_a is None:
            etat, a_txt = "b", "<i>moins de deux textes A : le gabarit n'existe qu'avec B</i>"
        elif n.gab_a == n.gab_ab:
            etat, a_txt = "eq", "<i>identique à A + B</i>"
        else:
            etat, a_txt = "diff", f"<span class='gab'>{E(n.gab_a)}</span>"
        cad = f"<span class='gab'>{E(str(n.cadre))}</span>" if n.cadre else "<i>aucune colonne fixe</i>"
        decoupe = f" · famille de {taille[n.groupe]} textes en {nb_noyaux[n.groupe]} noyaux" if nb_noyaux[n.groupe] > 1 else ""
        mat_a = f"<p class='small'>Matrice A seul :</p>{table_matrice(r, n.m_a)}" if n.m_a and etat == "diff" else ""
        blocs.append(
            f"<details class='nx' id='{n.nid}' data-e='{etat}' data-d='{int(nb_noyaux[n.groupe] > 1)}' data-n='{len(n.membres)}'>"
            f"<summary><b>{n.nid}</b> <span class='small'>{len(n.membres)} textes (A {niv['A']}, B {niv['B']}){decoupe}</span> "
            f"<span class='gab'>{E(n.gab_ab)}</span></summary>"
            f"<p class='small'>Gabarit A seul : {a_txt}<br>Cadre (colonnes fixes) : {cad}</p>"
            f"{table_matrice(r, n.m_ab)}{mat_a}</details>")
    corps = f"""<style>{CSS2}</style>
<h1>Familles et noyaux — {NOMS[r.decoupage]}</h1>
<p>Une <b>famille</b> réunit les textes reliés de proche en proche par des paires de la vue « variation » (lot 2 bis,
M-18) : un même texte qui varie. Chemin d'analyse : la famille → sa matrice, son gabarit, son cadre → les règles (M-76).
C'est une partie du réseau (voir la page Réseau). Pour l'affichage seulement, une famille étendue est découpée
en <b>noyaux</b> : un texte central (ligne en gras) et les textes qui forment une paire avec lui (M-08). Chaque noyau a sa <b>matrice</b> : les textes alignés sur le centre, colonne par
colonne. Sorte de colonne (chaque ligne pèse le nombre de sourates de son texte, M-04) :
<span class='k-fixe'>fixe</span> (même forme partout), <span class='k-quasi-fixe'>q-fixe</span>
(même forme dans 75 % au moins), <span class='k-alternance'>alt.</span> (2 ou 3 formes, présente
presque partout), <span class='k-facultatif'>fac.</span> (absente souvent, toujours la même forme),
<span class='k-libre'>libre</span>. Le <b>gabarit</b> l'écrit en court : forme fixe, <code>forme*</code>
quasi fixe, <code>{{a|b}}</code> alternance, <code>[forme]</code> facultatif, <code>[…]</code> libre.
Il est calculé sur A + B, puis sur A seul (M-03).</p>
<div class='filters'>
<label>Voir <select id='fe'><option value=''>tous les noyaux</option><option value='diff'>gabarit A seul différent</option>
<option value='eq'>gabarit A seul identique</option><option value='b'>n'existe qu'avec B</option></select></label>
<label><input type='checkbox' id='fd'> familles découpées seulement</label>
<label>Chercher <input id='fq' placeholder='mot ou référence'></label><span id='cnt' class='small'></span></div>
{''.join(blocs)}
<script>
const f=()=>{{const v=fe.value,d=fd.checked,q=fq.value.trim();let c=0;
for(const x of document.querySelectorAll('details.nx')){{
 const ok=(!v||x.dataset.e===v)&&(!d||x.dataset.d==='1')&&(!q||x.textContent.includes(q));
 x.style.display=ok?'':'none';if(ok)c++;}}cnt.textContent=c+' noyaux';}};
fe.onchange=f;fd.onchange=f;fq.oninput=f;f();
if(location.hash){{const x=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(x)x.open=true;}}
</script>"""
    return page(f"Familles — {NOMS[r.decoupage]}", corps)


def page_cadres(r: Recensement, e: G.Etage2) -> str:
    lien = f"familles_{r.decoupage}.html"
    vmax = max((len(c.textes) for c in e.cadres), default=1)
    rows = []
    for c in e.cadres:
        dans = len(c.textes) - len(c.hors_paires)
        occ = sum(r.textes[k].n_occ for k in c.textes)
        bar = (f"<span class='bar' style='width:{120 * dans / vmax:.0f}px;background:var(--s1)'></span>"
               f"<span class='bar' style='width:{120 * len(c.hors_paires) / vmax:.0f}px;background:var(--s3)'></span>")
        hors = "".join(f"<li><span class='ar'>{E(' '.join(r.textes[k].forms))}</span> "
                       f"<span class='small'>{E(_refs(r.textes[k]))}</span></li>" for k in c.hors_paires[:40])
        plus = f"<li class='small'>… et {len(c.hors_paires) - 40} autres (voir la table CSV)</li>" if len(c.hors_paires) > 40 else ""
        det = f"<details><summary class='small'>textes trouvés en plus</summary><ul>{hors}{plus}</ul></details>" if c.hors_paires else ""
        nx = " ".join(f"<a href='{lien}#{E(i)}'>{E(i)}</a>" for i in c.noyaux)
        rows.append(f"<tr><td class='ar'>{E(str(c.cadre))}{det}</td><td class='n'>{len(c.textes)}</td><td class='n'>{occ}</td>"
                    f"<td class='n'>{G.sourates(r, c.textes)}</td><td>{bar} <span class='small'>{dans} + {len(c.hors_paires)}</span></td>"
                    f"<td class='n'>{c.hasard['moyenne']:.1f} <span class='small'>(max {c.hasard['max']})</span></td><td class='small'>{nx}</td></tr>")
    courts = "".join(f"<tr><td class='ar'>{E(str(c))}</td><td class='small'>{' '.join(f'<a href={lien}#{E(i)}>{E(i)}</a>' for i in ns)}</td></tr>"
                     for c, ns in sorted(e.cadres_courts, key=lambda x: str(x[0])))
    corps = f"""<style>{CSS2}</style>
<h1>Cadres retrouvés dans tout le Coran — {NOMS[r.decoupage]}</h1>
<p>Le <b>cadre</b> d'un noyau est fait de ses colonnes fixes, dans l'ordre ; <code>…2</code> marque un
écart d'au plus deux cases entre deux formes fixes. On le cherche ensuite dans <b>tous</b> les textes du
Coran : on retrouve ainsi des textes que les paires n'avaient pas reliés à cette famille (trop d'opérations,
ou trop peu de cases communes). Barres : <span class='bar' style='width:12px;background:var(--s1)'></span> textes du
noyau, <span class='bar' style='width:12px;background:var(--s3)'></span> textes trouvés en plus par le
cadre. Hasard : textes porteurs du cadre quand les mots sont mélangés entre segments (longueurs gardées,
même graine que le lot 1). Ce contrôle montre seulement que le cadre est une vraie suite de mots et non
une rencontre de mots fréquents ; il ne dit rien encore des règles (lot 3).</p>
<div class='wrap'><table><tr><th>cadre</th><th>textes</th><th>occurrences</th><th>sourates</th>
<th>noyau + en plus</th><th>hasard</th><th>noyaux</th></tr>{''.join(rows)}</table></div>
<h2>Cadres de moins de 3 cases (renvoyés au lot 4)</h2>
<div class='wrap'><table><tr><th>cadre</th><th>noyaux</th></tr>{courts}</table></div>"""
    return page(f"Cadres — {NOMS[r.decoupage]}", corps)


def section_accueil(res2: dict, e: dict, rec: dict) -> str:
    """Section du lot 2 sur la page d'accueil. res2 / e / rec : par découpage."""
    bins = [("2", lambda n: n == 2), ("3", lambda n: n == 3), ("4", lambda n: n == 4),
            ("5–9", lambda n: 5 <= n <= 9), ("10–19", lambda n: 10 <= n <= 19), ("20 +", lambda n: n >= 20)]
    tailles = barres([b for b, _ in bins],
                     [(NOMS[d], [sum(1 for g in e[d].groupes if f(len(g))) for _, f in bins], col)
                      for d, col in (("souple", "var(--s1)"), ("aya", "var(--s2)"))],
                     "Familles selon leur nombre de textes")
    s = res2["souple"]
    tot_ab = sum(s["sortes_colonnes"].values()) or 1
    tot_a = sum(s["sortes_colonnes_A"].values()) or 1
    sortes = barres([SORTES_COURT[k] for k in G.KINDS],
                    [("A + B", [100 * s["sortes_colonnes"].get(k, 0) / tot_ab for k in G.KINDS], "var(--s1)"),
                     ("A seul", [100 * s["sortes_colonnes_A"].get(k, 0) / tot_a for k in G.KINDS], "var(--grey)")],
                    "Sortes de colonnes dans les matrices (segments, % des colonnes)")
    comp = barres(["même gabarit", "gabarit différent", "même cadre", "n'existe qu'avec B"],
                  [("noyaux", [s["gabarit_A_egal_AB"], s["noyaux_avec_A"] - s["gabarit_A_egal_AB"],
                               s["cadre_A_egal_AB"], s["noyaux"] - s["noyaux_avec_A"]], "var(--s3)")],
                  f"A seul contre A + B ({s['noyaux']} noyaux, segments)")
    r = rec["souple"]
    top = e["souple"].cadres[:12]
    vmax = max((len(c.textes) for c in top), default=1)
    lignes = "".join(
        f"<tr><td class='ar'>{E(str(c.cadre))}</td><td>"
        f"<span class='bar' style='width:{260 * (len(c.textes) - len(c.hors_paires)) / vmax:.0f}px;background:var(--s1)'></span>"
        f"<span class='bar' style='width:{260 * len(c.hors_paires) / vmax:.0f}px;background:var(--s3)'></span> "
        f"<span class='small'>{len(c.textes) - len(c.hors_paires)} + {len(c.hors_paires)} · {G.sourates(r, c.textes)} sourates · "
        f"hasard {c.hasard['moyenne']:.1f}</span></td></tr>" for c in top)
    return f"""<style>{CSS2}</style>
<h2>Lot 2 bis : familles, matrices, cadres</h2>
<p>Les paires de la vue « variation » relient {s['textes_groupes']:,} textes en <b>{s['groupes']} familles</b> (segments). La plupart
sont petits ; quelques-uns s'étendent de proche en proche (la plus grande compte {s['plus_grand_groupe']} textes) :
{s['groupes_decoupes']} familles sont découpées en noyaux, d'où <b>{s['noyaux']} noyaux</b> (M-08).</p>{tailles}
<p>Les matrices sont faites surtout de colonnes fixes et de cases facultatives (ajouts) ; les alternances
sont les cases où une forme en remplace une autre.</p>{sortes}
<p>Sur A seul, {s['gabarit_A_egal_AB']} des {s['noyaux_avec_A']} noyaux qui ont au moins deux textes A gardent le même
gabarit, et {s['cadre_A_egal_AB']} le même cadre. {s['noyaux'] - s['noyaux_avec_A']} noyaux n'existent qu'avec B
(résultats à marquer).</p>{comp}
<h3>Les cadres retrouvés dans tout le Coran</h3>
<p>{s['cadres']} cadres de 3 cases ou plus ({s['cadres_courts']} cadres plus courts vont au lot 4). Cherchés dans
tous les textes, ils en retrouvent {s['cadres_textes']:,} (un texte peut porter plusieurs cadres), dont
{s['cadres_hors_paires']} hors de la famille qui a donné le cadre. <b>{s['textes_sans_paire_trouves']} textes</b> distincts ne
sont reliés par aucune paire et ne sont retrouvés que par un cadre. Les plus fréquents
(<span class='bar' style='width:12px;background:var(--s1)'></span> dans le noyau,
<span class='bar' style='width:12px;background:var(--s3)'></span> trouvés en plus) :</p>
<div class='wrap'><table>{lignes}</table></div>
<p class='small'>Pages : <a href='familles_souple.html'>familles (segments)</a>, <a href='cadres_souple.html'>cadres (segments)</a>,
<a href='familles_aya.html'>familles (versets)</a>, <a href='cadres_aya.html'>cadres (versets)</a>.</p>"""


REDIRECTION = ("<!doctype html><html lang=fr><head><meta charset=utf-8><meta http-equiv='refresh' content='0; url={n}'>"
               "<title>Familles</title></head><body><p>Cette page s'appelle maintenant <a href='{n}'>{n}</a> (M-76).</p>"
               "</body></html>")


def ecrire(d: str, r: Recensement, e: G.Etage2, sorties) -> None:
    """Les pages des familles et de leurs cadres ; l'ancien nom `groupes_*.html` renvoie vers `familles_*.html` (M-76)."""
    (sorties / f"familles_{d}.html").write_text(page_groupes(r, e), encoding="utf-8")
    (sorties / f"cadres_{d}.html").write_text(page_cadres(r, e), encoding="utf-8")
    (sorties / f"groupes_{d}.html").write_text(REDIRECTION.format(n=f"familles_{d}.html"), encoding="utf-8")
