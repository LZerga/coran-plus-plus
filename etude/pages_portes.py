"""Pages du lot 1 bis : la porte, les fiches, les vues (JOURNAL M-16)."""

from __future__ import annotations

import collections

from . import portes as PO
from . import couleurs as CL
from .pages import E, NOMS, barres, nb, page, texte_marque
from .recensement import Recensement

LIMITE_FORMULES = 3000      # la vue « formule » est longue : la page montre les premières, le CSV a tout


def graphiques(portes: PO.Portes, params: dict) -> str:
    """Les paires de la porte, par porte et par longueur du plus court texte ; et par part de mots identiques (M-96 :
    sans le hasard)."""
    c = PO._comptes(portes.fiches, params)
    portes4 = (("1", "porte 1 seulement", "var(--s1)"), ("2", "porte 2 seulement", "var(--s3)"),
               ("1+2", "portes 1 et 2", "var(--s4)"), ("3", "porte 3 seulement", "var(--s2)"))
    ts = [t for t in range(len(PO.TRANCHES)) if any(c[("porte", p, t)] for p, _, _ in portes4)]   # sans tranche vide
    series = [(nom, [c[("porte", p, t)] for t in ts], coul) for p, nom, coul in portes4]
    out = [barres([PO.NOMS_TRANCHES[t] for t in ts], series,
                  "Les paires, par porte et selon la longueur du plus court texte (mots)")]
    out.append(barres(["< 25 %", "25–50 %", "50–75 %", "≥ 75 %"],
                      [("paires", [c[("degre", k)] for k in range(4)], "var(--s1)")],
                      "Les paires, selon la part des mots identiques du plus long texte"))
    return "".join(out)


def page_portes(r: Recensement, portes: PO.Portes, params: dict) -> str:
    """La porte (M-16, M-20, M-46) : comment les paires sont trouvées ; présentation sans le hasard (M-96)."""
    fs = portes.fiches
    pp = params["porte"]
    d = NOMS[r.decoupage]
    suf = r.decoupage
    v = params["vues"]
    n = collections.Counter(f.porte for f in fs)
    corps = f"""
<h1>La porte <span class='small'>({d})</span></h1>
<p>La porte dit quelles paires de textes sont décrites ; elle ne conclut rien. Une paire entre par l'une des portes
ci-dessous, et chacune est décrite, sans seuil, dans <a href='registre_{suf}.html'>le registre des paires</a>.</p>
<div class='wrap'><table>
<tr><th>porte</th><th>ce qu'elle demande</th><th class='n'>paires</th></tr>
<tr><td><b>1</b></td><td>au moins {pp['mots_comptes_min']} mots communs, où qu'ils soient ; les {nb(len(portes.surveilles))} mots
surveillés (sans racine dans l'annotation, ou présents dans au moins {100 * pp['frequent']:.0f} % des textes) ne comptent
que pris dans une suite commune d'au moins {pp['suite_min']} mots identiques</td><td class='n'>{nb(n['1'])}</td></tr>
<tr><td><b>2</b></td><td>une seule zone de changement, tout le reste identique et à la même place (le plus court texte a au
moins {pp['porte2_court_min']} mots, dont au moins {pp['porte2_identiques_min']} identiques)</td><td class='n'>{nb(n['2'])}</td></tr>
<tr><td><b>1 et 2</b></td><td>les deux à la fois</td><td class='n'>{nb(n['1+2'])}</td></tr>
<tr><td><b>3</b></td><td>seulement elle : au plus {pp.get('porte3_zones_max', 2)} zones de toute taille (un mot déplacé compte
pour une zone), le reste identique, au moins {100 * v['variation_degre_min']:.0f} % de mots identiques</td>
<td class='n'>{nb(n['3'])}</td></tr>
<tr><td><b>bases</b></td><td>l'échelle (M-46) : les mots alignés identiques ou de même base (une lettre ou un pronom :
<span class='ar-i'>غَفُور / غَفُورا</span>) font la moitié du plus long texte</td>
<td class='n'>{nb(n['bases'])}</td></tr>
<tr><td><b>racines</b></td><td>la même chose en comptant aussi les mots de même racine, autre base
(<span class='ar-i'>يُجْزَوْن / تُجْزَوْن</span>)</td><td class='n'>{nb(n['racines'])}</td></tr>
<tr><td><b>courte</b></td><td>deux textes de 2 ou 3 mots, une seule zone, au moins 2 mots identiques dont un mot non
surveillé (M-03 assouplie)</td><td class='n'>{nb(n['courte'])}</td></tr>
<tr><td></td><td><b>toutes les paires</b></td><td class='n'><b>{nb(len(fs))}</b></td></tr>
</table></div>
<p>La porte 2 a aussi été essayée avec deux zones d'un seul mot chacune ; cette variante n'est pas retenue (M-17). Les
paires de la seule porte 3, hors des sous-types que vos jugements ont fait passer (M-50), portent dans le registre la marque
« à vérifier (A3) » : une ouverture commune, puis un mot partagé décalé (M-94). Marques de la fiche :
{nb(sum(f.par_suites_surveillees for f in fs))} paires entrées par des suites de mots surveillés seulement ;
{nb(sum(f.inclusion for f in fs))} où le plus court texte est contenu en entier dans le long.</p>
{graphiques(portes, params)}
<p class='small'>Chaque fiche porte sa composition (mots alignés identiques, de même base, de même racine) : tableau complet
dans <code>tables/fiches_{suf}.csv</code> ; tous les couples de mots alignés non identiques dans
<code>tables/tachabuh_{suf}.csv</code>. Les vues (variation, partage) qui rangent ces paires sont dans l'analyse.</p>"""
    return page(f"La porte — {d}", corps)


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
