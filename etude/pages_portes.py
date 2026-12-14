"""Pages du lot 1 bis : la porte, les fiches, les vues (JOURNAL M-16)."""

from __future__ import annotations

import collections

from . import portes as PO
from . import couleurs as CL
from .pages import E, NOMS, barres, page, texte_marque
from .recensement import Recensement

LIMITE_FORMULES = 3000      # la vue « formule » est longue : la page montre les premières, le CSV a tout


def _m(has: dict, cle: str) -> tuple[float, float]:
    x = has.get(cle)
    return (x["reel"], x["moyenne"]) if x else (0, 0.0)


def _pc(h: float, r: float) -> str:
    return f"{100 * h / r:.1f} %" if r else "—"


def graphiques(portes: PO.Portes, has: dict, params: dict) -> str:
    out = []
    for porte, nom in (("1", "porte 1 seulement"), ("2", "porte 2 seulement"), ("1+2", "les portes 1 et 2"),
                       ("3", "la seule porte 3 (à vérifier)")):
        rv = [_m(has, f"porte|{porte}|{t}") for t in range(len(PO.TRANCHES))]
        out.append(barres(PO.NOMS_TRANCHES, [("texte réel", [a for a, _ in rv], "var(--s1)"),
                                             ("hasard (moyenne)", [h for _, h in rv], "var(--grey)")],
                          f"Paires entrées par {nom}, selon la longueur du plus court texte",
                          notes=[f"hasard {_pc(h, a)}" for a, h in rv]))
    q = [_m(has, f"degre|{k}") for k in range(4)]
    out.append(barres(["< 25 %", "25–50 %", "50–75 %", "≥ 75 %"],
                      [("texte réel", [a for a, _ in q], "var(--s1)"), ("hasard (moyenne)", [h for _, h in q], "var(--grey)")],
                      "Toutes les paires : part des mots identiques du plus long texte",
                      notes=[f"hasard {_pc(h, a)}" for a, h in q]))
    var = PO.vue(portes.fiches, "variation", params)
    z = collections.Counter(min(f.zones, 4) for f in var)
    d = collections.Counter(f.disposition for f in var)
    out.append(barres(["1", "2", "3", "4 +"], [("paires", [z[k] for k in (1, 2, 3, 4)], "var(--s3)")],
                      "Vue « variation » : nombre de zones"))
    out.append(barres(["groupés (deux)", "dispersés (un)", "dispersés (deux)"],
                      [("paires", [d[k] for k in PO.DISPOSITIONS], "var(--s2)")],
                      "Vue « variation » : disposition des mots comptés"))
    return "".join(out)


def page_portes(r: Recensement, portes: PO.Portes, has: dict, params: dict, critere: tuple[float, bool]) -> str:
    fs = portes.fiches
    pp = params["porte"]
    tot, toth = _m(has, "total")
    av, avh = _m(has, "vue|a_verifier")
    ps, psh = _m(has, "par_suites")
    var, varh = _m(has, "vue|variation")
    frm, frmh = _m(has, "vue|formule")
    d = NOMS[r.decoupage]
    suf = r.decoupage
    corps = f"""
<h1>La porte et les fiches — {d}</h1>
<p>Trois étages (M-16). La <b>porte</b> dit quelles paires de textes on examine ; elle ne conclut rien. La
<b>fiche</b> de chaque paire note tout, sans rien rejeter. Les <b>vues</b> trient les fiches ; leurs seuils sont des
réglages, et le hasard (mots mélangés entre les textes, {params['hasard']['tirages']} tirages) est donné à côté.</p>
<ul>
<li><b>Porte 1</b> : au moins {pp['mots_comptes_min']} mots communs comptés, où qu'ils soient. Les {len(portes.surveilles)} mots
surveillés (sans racine dans l'annotation, ou présents dans au moins {100 * pp['frequent']:.0f} % des textes) ne comptent que
pris dans une suite commune d'au moins {pp['suite_min']} mots identiques.</li>
<li><b>Porte 2</b> : une seule zone de changement, tout le reste identique et à la même place (plus court texte d'au
moins {pp['porte2_court_min']} mots, au moins {pp['porte2_identiques_min']} mots identiques) ; ou deux zones d'un seul mot
chacune — essai écarté : hasard 21,9 % (M-17).</li>
<li><b>Porte 3</b> (M-20) : au plus {pp.get('porte3_zones_max', 2)} zones de toute taille (un mot déplacé compte pour une zone), le
reste identique, au moins {100 * params['vues']['variation_degre_min']:.0f} % de mots identiques. Elle évite de perdre de vraies
متشابهات, mais pour les textes courts sa structure seule ne les distingue pas d'une coïncidence : ses paires forment la
vue « à vérifier », séparée, avec le hasard de leur case. <b>M-50</b> (validation à l'aveugle par sous-type) : les paires
de type {', '.join(params['vues'].get('porte3_variation') or []) or 'aucun'} passent dans la vue « variation » (leur fiche
garde la marque « porte 3 ») ; seules les autres restent « à vérifier ».</li>
<li><b>L'échelle</b> (M-46, décision de l'auteur) : une paire qu'aucune porte par formes n'a fait entrer entre par la porte
<b>« bases »</b> quand ses mots alignés identiques ou de même base (une lettre ou un pronom : <bdi class='ar'>غَفُور</bdi> /
<bdi class='ar'>غَفُورا</bdi>) font au moins {100 * params['vues']['variation_degre_min']:.0f} % du plus long texte ; sinon par la porte
<b>« racines »</b> en comptant aussi les mots de même racine, autre صيغة (<bdi class='ar'>يُجْزَوْن</bdi> / <bdi class='ar'>تُجْزَوْن</bdi>) :
{sum(f.porte == 'bases' for f in fs):,} et {sum(f.porte == 'racines' for f in fs):,} paires, dans la vue « variation ».</li>
<li><b>La porte « courte »</b> (M-46, M-03 assouplie) : deux textes de 2 ou 3 cases, une seule zone, au moins 2 mots
identiques dont un mot non surveillé : {sum(f.porte == 'courte' for f in fs):,} paires (niveau C), dans la vue « variation ».</li>
</ul>
<p>Chaque fiche porte sa <b>composition</b> : le nombre de mots alignés identiques, de même base, de même racine. Tous
les mots alignés non identiques sont réunis dans <code>tables/tachabuh_{suf}.csv</code> (forme, forme, nature, racine,
nombre de paires) : la matière pour l'étude des صيغ.</p>
<p><b>{tot:,}</b> paires entrent (hasard {toth:.0f}, {_pc(toth, tot)}). Vue « variation d'un même texte » (au moins
{100 * params['vues']['variation_degre_min']:.0f} % de mots identiques) : <a href='vue_variation_{suf}.html'><b>{var:,}</b> paires</a>
(hasard {varh:.0f}, {_pc(varh, var)}). Vue « partage » (moins de la moitié de mots identiques) : <a href='vue_formule_{suf}.html'>{frm:,} paires</a>
(hasard {frmh:.0f}, {_pc(frmh, frm)}). Vue « à vérifier » (porte 3, hors des sous-types passés par M-50) : <a href='vue_a_verifier_{suf}.html'>{av:,}
paires</a> (hasard {avh:.0f}, {_pc(avh, av)}).</p>
<p>Marques : <b>par des suites de mots surveillés seulement</b> {ps:,} paires
(hasard {psh:.0f}) ; inclusions {sum(f.inclusion for f in fs):,}.</p>
{graphiques(portes, has, params)}
<p class='small'>Le tableau complet des fiches est dans <code>tables/fiches_{suf}.csv</code>.</p>"""
    return page(f"Porte et fiches — {d}", corps)


SOUS_PARTAGE = {"formule_partagee": "Formule partagée", "partage_faible": "Partage faible"}   # M-48 bis


def sous_partage(f) -> str:
    """M-48 bis (seuil confirmé à l'aveugle) : le plus long bloc commun fait-il au moins 3 mots ?"""
    return "formule_partagee" if max(f.suites or [0]) >= 3 else "partage_faible"


def page_partage(r: Recensement, portes: PO.Portes, params: dict) -> str:
    """La vue « partage », scindée (M-48 bis) : une page d'entrée vers les deux sous-vues."""
    fs = PO.vue(portes.fiches, "formule", params)
    n = {k: sum(sous_partage(f) == k for f in fs) for k in SOUS_PARTAGE}
    s = 100 * params["vues"]["variation_degre_min"]
    g = barres(list(SOUS_PARTAGE.values()), [("paires", [n[k] for k in SOUS_PARTAGE], "var(--s1)")],
               "Vue « partage » : les deux sous-vues (paires)")
    corps = f"""
<h1>Vue « partage » — {NOMS[r.decoupage]}</h1>
<p>Paires des portes 1 et 2 dont moins de {s:.0f} % des mots du plus long texte sont identiques. Depuis M-48 bis, elle est
scindée en deux, selon le plus long bloc de mots identiques à la suite que les deux textes partagent. Ce seuil de 3 mots
a été confirmé à l'aveugle : 15 « oui » sur 16 réponses tranchées pour les paires à bloc de 3 mots ou plus, 7 sur 16
pour les autres.</p>
<ul><li><a href='vue_formule_partagee_{r.decoupage}.html'><b>Formule partagée</b></a> : bloc commun d'au moins 3 mots
(les deux textes partagent une formule, page « Formules ») : <b>{n['formule_partagee']:,}</b> paires ;</li>
<li><a href='vue_partage_faible_{r.decoupage}.html'><b>Partage faible</b></a> : plus long bloc commun de moins de 3 mots :
<b>{n['partage_faible']:,}</b> paires.</li></ul>
{g}"""
    return page(f"Vue « partage » — {NOMS[r.decoupage]}", corps)


def page_vue(r: Recensement, portes: PO.Portes, nom: str, params: dict) -> str:
    if nom in SOUS_PARTAGE:
        fs = sorted((f for f in PO.vue(portes.fiches, "formule", params) if sous_partage(f) == nom),
                    key=lambda f: (-f.degre, f.zones))
        total = len(fs)
        fs = fs[:LIMITE_FORMULES]
        expl = ((f"Paires de la vue « partage » dont les deux textes partagent un bloc d'au moins 3 mots identiques à la suite "
                 f"(une formule)." if nom == "formule_partagee" else
                 f"Paires de la vue « partage » dont le plus long bloc commun fait moins de 3 mots.")
                + f" Seuil confirmé à l'aveugle (M-48 bis). La page montre les {len(fs):,} premières sur {total:,} ; le "
                  f"tableau complet est dans <code>tables/fiches_{r.decoupage}.csv</code>.")
        return _page_liste(r, fs, f"Vue « {SOUS_PARTAGE[nom].lower()} »", expl, portes.surveilles)
    fs = sorted(PO.vue(portes.fiches, nom, params), key=lambda f: (-f.degre, f.zones))
    total = len(fs)
    if nom == "formule":
        fs = fs[:LIMITE_FORMULES]
    titre = {"variation": "Vue « variation d'un même texte »", "formule": "Vue « partage »",
             "a_verifier": "Vue « variation à vérifier »"}[nom]
    s = 100 * params["vues"]["variation_degre_min"]
    p3 = ", ".join(params["vues"].get("porte3_variation") or [])
    expl = (f"Paires des portes 1 et 2 dont au moins {s:.0f} % des mots du plus long texte sont identiques (réglage d'affichage), "
            f"les paires des portes « bases », « racines » et « courte » (M-46)"
            + (f", et les paires de la seule porte 3 de type {p3} (M-50, marque « porte 3 »)." if p3 else ".")
            if nom == "variation" else
            "Page rangée aux archives (M-95) : ces paires portent la marque « à vérifier (A3) » dans le registre des paires "
            "(registre_souple.html), où elles sont décrites comme les autres et réunies dans une liste. Ce sont les paires qui "
            "n'entrent que par la porte 3 (M-20 : au plus deux zones, le reste identique, au moins la moitié des mots "
            "identiques), hors des sous-types passés dans « variation » (M-50). Vous ne les avez pas tranchées (M-50 ; M-92 : "
            "18 incertains sur 20) : elles ne construisent pas les familles (M-91, M-94 (1))."
            + (f" Sous-types passés dans « variation » : {p3}." if p3 else "")
            if nom == "a_verifier" else
            f"Paires dont moins de {s:.0f} % des mots du plus long texte sont identiques : surtout des formules (page « Formules ») prises dans "
            f"des textes différents ; cette vue s'appelait « formule » avant M-48. La page montre les {len(fs):,} premières sur {total:,}, par part décroissante ; le "
            f"tableau complet est dans <code>tables/fiches_{r.decoupage}.csv</code>.")
    return _page_liste(r, fs, titre, expl, portes.surveilles)


def _textes(r: Recensement, f, Q: set[str] | None) -> tuple[str, str]:
    """M-88 : avec les mots surveillés `Q`, les mots communs en couleur ; sinon, l'ancienne marque."""
    ta, tb = r.textes[f.a], r.textes[f.b]
    if Q is None:
        return texte_marque(ta.forms, set(f.pos_a)), texte_marque(tb.forms, set(f.pos_b))
    ca, cb = CL.codes(ta.seg.els, tb.seg.els, Q)
    return CL.html(ta.forms, ca), CL.html(tb.forms, cb)


def _page_liste(r: Recensement, fs: list, titre: str, expl: str, Q: set[str] | None = None) -> str:
    rows = []
    for f in fs:
        ta, tb = r.textes[f.a], r.textes[f.b]
        xa, xb = _textes(r, f, Q)
        tags = f"<span class='tag'>porte {f.porte}</span>"
        tags += "<span class='tag'>deux zones</span>" if f.deux_zones else ""
        tags += "<span class='tag' title='n’entre que par des suites de mots surveillés'>suites surv.</span>" if f.par_suites_surveillees else ""
        tags += "<span class='tag'>inclusion</span>" if f.inclusion else ""
        comp = PO.composition_txt(f.composition) if f.composition else ""
        z = min(f.zones, 4)
        rows.append(
            f"<tr data-n='{f.niveau}' data-p='{f.porte}' data-z='{z}' data-d='{PO.DISPOSITIONS.index(f.disposition)}'>"
            f"<td class='niv-{f.niveau}'><b>{f.niveau}</b><br>{tags}</td>"
            f"<td class='ar'>{xa}</td><td class='refs'>{E(', '.join(ta.refs))}</td>"
            f"<td class='ar'>{xb}</td><td class='refs'>{E(', '.join(tb.refs))}</td>"
            f"<td class='small'>{f.zones} : {'<br>'.join(E(c) for c in f.contenu)}<br><i>{E(comp)}</i></td>"
            f"<td class='n'>{100 * f.degre:.0f} %</td><td class='small'>{E(f.disposition)}, ordre {100 * f.ordre:.0f} %"
            f"<br><i>blocs :</i> {E(f.disposition_blocs)}, ordre {100 * f.ordre_blocs:.0f} %</td></tr>")
    corps = f"""
<h1>{titre} — {NOMS[r.decoupage]}</h1>
<p>{expl} {"Les mots communs sont en couleur (M-88)." if Q is not None else "Les mots changés sont surlignés."} Zones : nombre de zones « milieu », puis leur contenu (opérations, mots du
premier texte → mots du second). Disposition et ordre des mots comptés : d'abord avec toutes leurs occurrences, puis
(« blocs ») un mot surveillé ne gardant que ses occurrences prises dans une suite commune (M-18). Niveau A : le plus
court a 5 mots ou plus ; B : 4 ; C : 2 ou 3 (porte « courte »). Sous les zones, la composition de la paire (mots
alignés identiques, par base, par racine).</p>
{CL.LEGENDE if Q is not None else ""}
<div class='filters'>
<label>Niveau <select id='fn'><option value=''>tous</option><option>A</option><option>B</option><option>C</option></select></label>
<label>Porte <select id='fp'><option value=''>toutes</option><option value='1'>1 seulement</option><option value='2'>2 seulement</option><option value='1+2'>1 et 2</option><option value='3'>3 seulement</option><option value='bases'>bases</option><option value='racines'>racines</option><option value='courte'>courte</option></select></label>
<label>Zones <select id='fz'><option value=''>toutes</option><option>1</option><option>2</option><option>3</option><option value='4'>4 et plus</option></select></label>
<label>Disposition <select id='fd'><option value=''>toutes</option>{''.join(f"<option value='{k}'>{E(x)}</option>" for k, x in enumerate(PO.DISPOSITIONS))}</select></label>
<label>Chercher <input id='fq' placeholder='mot ou référence'></label>
<span id='cnt' class='small'></span></div>
<div class='wrap'><table id='t'><tr><th>niv.</th><th>texte 1</th><th>réf.</th><th>texte 2</th><th>réf.</th><th>zones</th><th>mots identiques</th><th>disposition</th></tr>
{''.join(rows)}</table></div>
<script>
const f=()=>{{const q=fq.value.trim();let c=0;
for(const tr of document.querySelectorAll('#t tr[data-n]')){{
 const ok=(!fn.value||tr.dataset.n===fn.value)&&(!fp.value||tr.dataset.p===fp.value)&&(!fz.value||tr.dataset.z===fz.value)&&(!fd.value||tr.dataset.d===fd.value)&&(!q||tr.textContent.includes(q));
 tr.style.display=ok?'':'none';if(ok)c++;}}cnt.textContent=c+' paires';}};
for(const el of [fn,fp,fz,fd]) el.onchange=f; fq.oninput=f; f();
</script>"""
    return page(f"{titre} — {NOMS[r.decoupage]}", corps)


def section_accueil(res: dict, has: dict, crit: dict) -> str:
    rows = ""
    for d, x in res.items():
        h = has[d]
        rows += (f"<tr><td>{NOMS[d]}</td><td class='n'>{x['fiches']:,}</td><td class='n'>{h['total']['moyenne']:.0f}</td>"
                 f"<td class='n'><a href='vue_variation_{d}.html'>{x['vue_variation']:,}</a></td>"
                 f"<td class='n'>{h['vue|variation']['moyenne']:.0f}</td>"
                 f"<td class='n'><a href='vue_formule_{d}.html'>{x['vue_formule']:,}</a></td>"
                 f"<td class='n'><a href='vue_a_verifier_{d}.html'>{x['vue_a_verifier']:,}</a></td>"
                 f"<td class='n'>{h.get('vue|a_verifier', {}).get('moyenne', 0):.0f}</td><td class='n'>{x['par_suites_surveillees']:,}</td>"
                 f"<td><a href='portes_{d}.html'>porte et graphiques</a></td></tr>")
    return f"""
<h2>Lot 1 bis : la porte, les fiches, les vues (M-16)</h2>
<p>La porte (union des portes 1, 2 et 3) remplace la règle d'admission du lot 1 (60 %, inclusion, filtre de 6 cases).
Aucune paire n'est rejetée après la porte : chacune a sa fiche, et les vues sont des tris. La vue « à vérifier » réunit
les paires de la seule porte 3 (M-20). Les familles, les cadres et le réseau (lot 2 bis) sont construits sur la vue
« variation ».</p>
<div class='wrap'><table><tr><th>découpage</th><th>paires (fiches)</th><th>hasard</th><th>vue « variation »</th><th>hasard</th>
<th>vue « partage »</th><th>vue « à vérifier »</th><th>hasard</th><th>par suites surveillées</th><th></th></tr>{rows}</table></div>"""
