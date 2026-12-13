"""Page de M-84 : la sorte de la partie commune ; la règle « un mot sans racine seul ne compte qu'au bord », mesurée."""

from __future__ import annotations

from .contenus import SORTES
from .pages import E, NOMS, barres, page as page_etude
from .sortes import SEUIL_MONTRER

STYLE = """<style>
.arx{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:19px;unicode-bidi:isolate}
td.arx{text-align:right}
.bt{display:inline-block;height:9px;background:var(--s1);border-radius:2px;vertical-align:middle;margin-right:6px}
.alerte{border-left:4px solid var(--s2);padding:4px 10px;background:var(--soft)}
</style>"""
COULEURS = ("var(--grey)", "var(--s1)", "var(--s3)")


def _n(v) -> str:
    return f"{v:,}".replace(",", " ")


def _pc(x: float) -> str:
    return f"{100 * x:.1f}\u00a0%".replace(".", ",")


def _p(x: float) -> str:
    return str(round(x, 3)).replace(".", ",")


def _barre(v: int, vmax: int) -> str:
    return f"<span class='bt' style='width:{max(2, round(150 * v / max(vmax, 1)))}px'></span>{_n(v)}"


def _marque(j: dict) -> str:
    if j["p_haut"] < .05:
        return "plus de « oui » qu'au hasard"
    if j["p_bas"] < .05:
        return "moins de « oui » qu'au hasard"
    return "dans le hasard"


def page(res: dict) -> str:
    ds = list(res)
    s = res.get("souple") or res[ds[0]]
    # 1. mots à racine, sans racine
    mmax = max((v for _, v, _ in s["mots_frequents"]), default=1)
    mots = "".join(f"<tr><td class='arx'>{E(w)}</td><td>{_barre(v, mmax)}</td><td class='n'>{_n(c.get('à racine', 0))}</td>"
                   f"<td class='n'>{_n(c.get('sans racine', 0))}</td></tr>" for w, v, c in s["mots_frequents"])
    ec = "".join(f"<tr><td class='arx'>{E(a)}</td><td class='arx'>{E(b) or '—'}</td><td class='arx'>{E(c) or '—'}</td>"
                 f"<td class='n'>{v}</td></tr>" for (a, b, c), v in s["ecarts_racine"])
    # 2. la sorte
    cats = list(SORTES) + ["sans partie commune"]
    tab = "".join(f"<tr><td>{E(c)}</td>" + "".join(
        f"<td class='n'>{_n(res[d]['par_sorte'].get(c, 0))} ({_pc(res[d]['par_sorte'].get(c, 0) / res[d]['paires'])})</td>"
        for d in ds) + "</tr>" for c in cats)
    g1 = barres([NOMS[d] for d in ds], [(c, [res[d]["par_sorte"].get(c, 0) for d in ds], col)
                                       for c, col in zip(SORTES, COULEURS)], "Les paires, par sorte de partie commune")
    formes = [f for f in ("début commun x ▢", "fin commune ▢ y", "milieu ▢ x ▢", "cadre x ▢ y", "chaîne x ▢ y ▢ z", "croisée")
              if f in s["sorte_par_forme"]]
    courts = {"début commun x ▢": "début commun", "fin commune ▢ y": "fin commune", "milieu ▢ x ▢": "milieu",
              "cadre x ▢ y": "cadre", "chaîne x ▢ y ▢ z": "chaîne", "croisée": "croisée"}
    g2 = barres([courts[f] for f in formes],
                [(c, [s["sorte_par_forme"][f].get(c, 0) for f in formes], col) for c, col in zip(SORTES, COULEURS)],
                f"La sorte, par forme ({NOMS['souple']})", hauteur=220)
    pp = "".join(f"<tr><td>{E(c)}</td>" + "".join(
        f"<td class='n'>{_n(res[d]['parties_par_sorte'].get(c, 0))}</td><td class='n'>{_n(res[d]['parties_par_sorte_3_textes'].get(c, 0))}</td>"
        for d in ds) + "</tr>" for c in SORTES)
    # 3. vos jugements
    j = s.get("jugements") or {}
    jt, gj = "", ""
    if j:
        jt = "".join(f"<tr><td>{E(c)}</td><td class='n'>{j[c]['jugements']}</td><td class='n'>{_pc(j[c]['part_oui'])}</td>"
                     f"<td class='n'>{_pc(j[c]['hasard_moyenne'])} ({_pc(j[c]['hasard_bas'])} – {_pc(j[c]['hasard_haut'])})</td>"
                     f"<td>{_marque(j[c])} <span class='small'>(p = {_p(min(j[c]['p_haut'], j[c]['p_bas']))})</span></td></tr>"
                     for c in SORTES if c in j)
        gj = barres([c for c in SORTES if c in j],
                    [("vos « oui »", [100 * j[c]["part_oui"] for c in SORTES if c in j], "var(--s1)"),
                     ("hasard, moyenne", [100 * j[c]["hasard_moyenne"] for c in SORTES if c in j], "var(--grey)")],
                    "La part de « oui » dans vos jugements, par sorte (%)")
    # 4. la règle sans racine
    rd = "".join(f"<tr><td>{E(NOMS[d])}</td><td class='n'>{_n(res[d]['regle_forme_change'])} ({_pc(res[d]['regle_part'])})</td>"
                 f"<td class='n'>{_n(res[d]['regle_composition_change'])}</td><td class='n'>{_n(res[d]['regle_partie_change'])}</td></tr>"
                 for d in ds)
    montrer = any(res[d]["regle_a_montrer"] for d in ds)
    if montrer:
        qui = " ; ".join(f"{NOMS[d]} : {_pc(res[d]['regle_part'])}" for d in ds)
        verdict = (f"<p class='alerte'><b>Plus de {_pc(SEUIL_MONTRER)} des paires changent de forme</b> dans au moins un "
                   f"découpage ({qui}) : comme le prévoit le protocole, la règle <b>n'est pas appliquée</b> ; les exemples "
                   "ci-dessous sont à regarder avant de décider.</p>")
    else:
        verdict = (f"<p class='alerte'>Moins de {_pc(SEUIL_MONTRER)} des paires changent de forme : comme le prévoit le "
                   "protocole, la règle sera appliquée au recalcul entier.</p>")
    tr = "".join(f"<tr><td>{E(k)}</td><td class='n'>{_n(v)}</td></tr>" for k, v in s["regle_transitions"].items())
    ca = "".join(f"<tr><td class='arx'>{E(w)}</td><td class='n'>{_n(v)}</td></tr>" for w, v in s["regle_causes_ajoutes"])
    cr = "".join(f"<tr><td class='arx'>{E(w)}</td><td class='n'>{_n(v)}</td></tr>" for w, v in s["regle_causes_retires"])
    ex = "".join(f"<tr><td class='small'>{E(x['refs'])}</td><td class='small'>{E(x['forme_1'])}</td><td class='arx'>{E(x['partie_1']) or '—'}</td>"
                 f"<td class='small'>{E(x['forme_3'])}</td><td class='arx'>{E(x['partie_3']) or '—'}</td></tr>" for x in s["regle_exemples"])
    iso = s.get("isoles") or {}
    giso = barres(["vos paires", "hasard (moyenne)", "hasard (au plus)"],
                  [("part", [100 * iso.get("part", 0), 100 * iso.get("hasard_moyenne", 0), 100 * iso.get("hasard_max", 0)],
                    "var(--s1)")], "Un mot fréquent à racine, seul au milieu : la part des paires (%)", fmt=lambda v: f"{v:.1f}") if iso else ""
    corps = f"""{STYLE}
<h1>La sorte de la partie commune ; les mots surveillés hors de la forme (M-84)</h1>
<p><b>M-84</b> (2026-12-13), protocole de votre décision M-68 (4). Un mot est <b>à racine</b> ou <b>sans racine</b>
d'après l'annotation du corpus (la seule notion du document). La <b>sorte</b> d'une partie commune : « sans racine
seulement », « à racine seulement » ou « mêlée ». C'est une colonne de la typologie, cachée par défaut (pied des fiches,
filtre « Mots » de la page des parties communes). Puis la règle des mots surveillés sort de la description de la forme :
on la mesure ici, à côté de la règle actuelle, avant de l'appliquer. Description seulement.</p>
<h2>1. À racine ou sans racine : ce que dit l'annotation</h2>
<p class='small'>Les 20 mots les plus fréquents des parties communes ({E(NOMS['souple'])}) ; à droite, leurs occurrences
dans les textes, avec et sans racine.</p>
<div class='wrap'><table><tr><th>mot</th><th>dans les parties communes</th><th>à racine</th><th>sans racine</th></tr>{mots}</table></div>
<p class='small'>Mots identiques alignés dont la racine est donnée dans un texte et pas dans l'autre :
{_n(s['ecarts_racine_total'])} {('; les plus fréquents :' if ec else '.')}</p>
{f"<div class='wrap'><table><tr><th>mot</th><th>racine (texte A)</th><th>racine (texte B)</th><th>fois</th></tr>{ec}</table></div>" if ec else ''}
<h2>2. La sorte de la partie commune</h2>
<div class='wrap'><table><tr><th>sorte</th>{''.join(f'<th>{E(NOMS[d])}</th>' for d in ds)}</tr>{tab}</table></div>
{g1}{g2}
<p class='small'>Les parties communes (même forme, même partie commune ; M-64), par sorte :</p>
<div class='wrap'><table><tr><th>sorte</th>{''.join(f'<th>{E(NOMS[d])}</th><th>dont 3 textes ou plus</th>' for d in ds)}</tr>{pp}</table></div>
<h2>3. Vos jugements, par sorte</h2>
<p>Vos réponses des validations à l'aveugle (M-31 à M-67) sur les paires de la porte ; la part de « oui » dans chaque
sorte, et au hasard : les sortes rebattues entre les paires jugées de la même validation
({j.get('_', {}).get('tirages', '—')} tirages, graine {j.get('_', {}).get('graine', '—')} ; entre parenthèses, 95 % des
tirages). Une marque, pas un filtre. {_n(j.get('_', {}).get('jugements', 0))} jugements.</p>
{f"<div class='wrap'><table><tr><th>sorte</th><th>jugements</th><th>« oui »</th><th>hasard</th><th></th></tr>{jt}</table></div>" if jt else "<p>Aucun jugement trouvé.</p>"}
{gj}
<h2>4. Un mot <i>sans racine</i> seul ne compte qu'au bord (règle proposée)</h2>
<p>Règle actuelle (M-58, point 5) : un mot <b>surveillé</b> seul (sans racine, ou dans au moins 2 % des textes) ne compte
dans la partie commune que s'il tient un bord. Règle proposée : un mot <b>sans racine</b> seul ne compte qu'au bord ; un
mot à racine seul compte partout, même très fréquent. Les paires dont la forme, la composition ou la partie commune
change :</p>
<div class='wrap'><table><tr><th></th><th>forme</th><th>composition</th><th>partie commune</th></tr>{rd}</table></div>
{verdict}
<h3>Les mots qui en sont la cause ({E(NOMS['souple'])})</h3>
<div style='display:flex;gap:30px;flex-wrap:wrap'>
<div><p class='small'>Un mot seul qui <b>entre</b> dans la partie commune :</p><table><tr><th>mot</th><th>paires</th></tr>{ca}</table></div>
<div><p class='small'>Un mot seul qui <b>sort</b> de la partie commune :</p><table><tr><th>mot</th><th>paires</th></tr>{cr}</table></div>
</div>
<h3>D'une forme à l'autre</h3>
<div class='wrap'><table><tr><th>règle actuelle → règle proposée</th><th>paires</th></tr>{tr}</table></div>
<h3>Le hasard (constat de M-39)</h3>
<p>Les paires où un mot fréquent à racine (surveillé) est dans les deux textes, hors des blocs de plusieurs mots :
{_n(iso.get('paires', 0))}. Avec la règle proposée, ce mot devient un bloc seul au milieu dans
<b>{_pc(iso.get('part', 0))}</b> d'entre elles ; quand le second texte est remplacé par un texte tiré de même longueur qui
contient ce mot ({iso.get('tirages', '—')} tirages, graine {iso.get('graine', '—')}) : {_pc(iso.get('hasard_moyenne', 0))} en
moyenne, {_pc(iso.get('hasard_max', 0))} au plus{" ; <b>moins qu'au hasard</b> : tous les tirages donnent au moins autant" if iso.get('p', 0) >= 1 else f" (p = {_p(iso.get('p', 1))})"}. Une marque, pas un filtre.</p>
{giso}
<h3>Exemples (une paire sur {max(1, s['regle_forme_change'] // 30)} parmi celles qui changent de forme)</h3>
<div class='wrap'><table><tr><th>paire</th><th>forme actuelle</th><th>partie commune</th><th>forme proposée</th><th>partie commune</th></tr>{ex}</table></div>
<p class='small'>Tables : <code>tables/sortes_souple.csv</code>, <code>tables/sortes_aya.csv</code> (chaque paire) ; la
colonne <code>sorte</code> de <code>tables/typologie_*.csv</code> ; <code>tables/sortes.json</code>.</p>"""
    return page_etude("Sorte de la partie commune (M-84)", corps)
