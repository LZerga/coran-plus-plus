"""Page de M-41 : essai de lecture de trois arbres, avec la méthode fixée avant la lecture."""

from __future__ import annotations

import collections

from .arbres import FIN
from .pages import E, barres, page as _page


def _m(w: str) -> str:
    return "bord du segment" if w == FIN else w


def _ar(w: str) -> str:
    return "<i class='small'>bord du segment</i>" if w == FIN else f"<bdi class='ar'>{E(w)}</bdi>"


def _c(w: str, tag: str = "td", style: str = "") -> str:
    """Une case de tableau : le mot en graphie arabe, ou « bord du segment » en petit."""
    if w == FIN:
        return f"<{tag} class='small'><i>bord du segment</i></{tag}>"
    return f"<{tag} class='ar' style='{style}'>{E(w)}</{tag}>"


def _pc(x: float) -> str:
    return f"{100 * x:.0f} %"


def _branches(face: dict, n: int = 8) -> str:
    rows = "".join(f"<tr>{_c(b['mot'], style='font-size:16px')}<td class='n'>{b['lignes']}</td>"
                   f"<td class='n'>{_pc(b['part'])}</td><td class='n'>{b['sourates']}</td><td class='n'>{_pc(b['fin_de_verset'])}</td>"
                   f"<td class='n'><bdi class='ar'>{E(b['rime'])}</bdi> {_pc(b['rime_part'])}</td></tr>" for b in face["branches"][:n])
    reste = face["branches"][n:]
    if reste:
        rows += (f"<tr><td class='small'>+ {len(reste)} autres branches</td><td class='n'>{sum(b['lignes'] for b in reste)}</td>"
                 f"<td colspan=4 class='small'>dont {sum(b['lignes'] == 1 for b in reste)} d'une seule ligne</td></tr>")
    return ("<div class='wrap'><table><tr><th>branche</th><th>lignes</th><th>part</th><th>sourates</th><th>fin de verset</th>"
            f"<th>rime dominante</th></tr>{rows}</table></div>")


def _harris(a: dict) -> str:
    av, ap = a["faces"]["avant"]["harris"], a["faces"]["après"]["harris"]
    cats = [f"−{h['pas']}" for h in reversed(av)] + [f"+{h['pas']}" for h in ap]
    vals = [h["variete"] for h in reversed(av)] + [h["variete"] for h in ap]
    notes = [_m(h["dominant"])[:14] for h in reversed(av)] + [_m(h["dominant"])[:14] for h in ap]
    return barres(cats, [("suites différentes", vals, "var(--s1)")],
                  "Variété des successeurs le long de la branche dominante (− : avant le tronc, + : après)",
                  notes=notes)


def _croise(cr: list[dict], k: int = 7) -> str:
    av, ap, cell = collections.Counter(), collections.Counter(), collections.Counter()
    for c in cr:
        av[c["avant"]] += c["lignes"]
        ap[c["apres"]] += c["lignes"]
        cell[(c["avant"], c["apres"])] += c["lignes"]
    ra, ca = [w for w, _ in av.most_common(k)], [w for w, _ in ap.most_common(k)]
    vmax = max(cell.values()) if cell else 1
    tete = "<tr><th>avant ↓ / après →</th>" + "".join(_c(w, "th") for w in ca) + "<th>autres</th><th>total</th></tr>"
    lig = ""
    for a in ra:
        cases = ""
        for b in ca:
            v = cell[(a, b)]
            cases += (f"<td class='n' style='background:color-mix(in srgb, var(--s1) {int(70 * v / vmax)}%, transparent)'>"
                      f"{v or '·'}</td>")
        autres = av[a] - sum(cell[(a, b)] for b in ca)
        lig += f"<tr>{_c(a, 'th')}{cases}<td class='n'>{autres}</td><td class='n'>{av[a]}</td></tr>"
    return f"<div class='wrap'><table>{tete}{lig}</table></div>"


def _chemins(ch: list[dict]) -> str:
    vus = [c for c in ch if c["lecture"] != "pas assez de cas"]
    if not vus:
        return "<p class='small'>Aucun mot d'avant n'a assez de lignes (au moins 4).</p>"
    rows = "".join(f"<tr>{_c(c['avant'])}{_c(c['apres'])}"
                   f"<td class='n'>{c['suivent']} / {c['quand']}</td><td class='n'><b>{_pc(c['part'])}</b></td>"
                   f"<td class='n'>{_pc(c['part_dans_l_arbre'])}</td></tr>" for c in vus)
    return ("<div class='wrap'><table><tr><th>quand avant</th><th>après (dominant)</th><th>lignes</th><th>part</th>"
            f"<th>cet « après » dans tout l'arbre</th></tr>{rows}</table></div>")


def _absences(ab: list[dict], k: int = 6) -> str:
    if not ab:
        return "<p class='small'>Aucune combinaison absente entre branches d'au moins 3 lignes.</p>"
    return "<ul>" + "".join(f"<li>{_ar(x['avant'])} … tronc … {_ar(x['apres'])} : jamais écrit ; attendu {x['attendu']:.1f} "
                            "si les deux côtés étaient indépendants</li>" for x in ab[:k]) + "</ul>"


def _jumelles(a: dict) -> str:
    out = ""
    for cote in ("avant", "après"):
        f = a["faces"][cote]
        js = "".join(f"<li>{_ar(j['a'])} ({j['textes_a']}) / {_ar(j['b'])} ({j['textes_b']}) — "
                     f"{'une lettre' if j['code'] == 1 else 'un pronom'}"
                     + (f", <b>+ <bdi class='ar'>{E(j['lettres'])}</bdi></b> devant" if j["lettres"] else "") + "</li>"
                     for j in f["jumelles"][:8])
        out += (f"<p><b>{cote}</b> : liberté {f['liberte']:.2f} bit par formes, {f['liberte_bases']:.2f} bit les jumelles "
                f"réunies (par bases).</p><ul>{js or '<li>aucune</li>'}</ul>")
    if a["jumeaux"]:
        out += ("<p class='small'>Formes jumelles du tronc lui-même (ajouté après la première lecture) : chacune a son propre "
                "arbre, séparé de celui-ci : " + ", ".join(f"{_ar(j['forme'])} {j['textes']} textes" for j in a["jumeaux"]) + ".</p>")
    return out


def _lettre(e: dict, lettre: str) -> str:
    """Le nœud d'après lu par lettre : l'« après » commence-t-il par la lettre collée ?"""
    c = collections.Counter()
    tot = collections.Counter()
    for x in e["croise"]:
        c[(x["avant"], x["apres"].startswith(lettre))] += x["lignes"]
        tot[x["avant"]] += x["lignes"]
    rows = "".join(f"<tr>{_c(a)}<td class='n'>{c[(a, True)]}</td><td class='n'>{c[(a, False)]}</td>"
                   f"<td class='n'>{n}</td></tr>" for a, n in tot.most_common(10))
    n1 = sum(v for (a, t), v in c.items() if t)
    return (f"<p>Le même nœud lu <b>par lettre</b> : le mot d'après commence-t-il par <bdi class='ar'>{E(lettre)}</bdi> ? "
            f"({n1} lignes sur {sum(tot.values())})</p><div class='wrap'><table><tr><th>avant</th>"
            f"<th>après commence par <bdi class='ar'>{E(lettre)}</bdi></th><th>non</th><th>lignes</th></tr>{rows}</table></div>")


def _concordance(a: dict) -> str:
    rows = "".join(f"<tr><td class='small'>{E(r['ref'])}</td><td class='ar' style='text-align:left'>{E(r['apres'])}</td>"
                   f"<td class='ar' style='background:var(--hl)'>{E(r['tronc'])}</td><td class='ar' style='text-align:right'>{E(r['avant'])}</td></tr>"
                   for r in a["concordance"])
    return (f"<details><summary>Concordance : les {len(a['concordance'])} lignes, triées par branches</summary>"
            "<div class='wrap'><table><tr><th>réf.</th><th>après</th><th>tronc</th><th>avant</th></tr>"
            f"{rows}</table></div></details>")


def _section(i: int, a: dict, dessin: str, note: str) -> str:
    pl = ", ".join(f"{k} {v}" for k, v in sorted(a["place"].items(), key=lambda z: -z[1]))
    ch = a["choix"]
    if "couple" in ch:
        pourquoi = (f"mot de clôture du premier couple des classes qui relie deux mots de fin de verset ({_ar(ch['couple'])}, "
                    f"{ch['paires']} paires de textes)")
    elif "lettre" in ch:
        pourquoi = (f"la lettre collée qui sépare le plus souvent deux branches sœurs est <bdi class='ar'>{E(ch['lettre'])}</bdi> "
                    f"({ch['fois']} fois) ; ce جزء en porte le plus (à égalité, le plus de textes)")
    else:
        pourquoi = (f"le y du fuseau {_ar(ch['cadre'])} : y est précédé de x dans {_pc(float(ch['y_precede_de_x']))} de ses "
                    f"textes, x suivi de y dans {float(ch['x_suivi_de_y']) * 100:.1f} % des siens")
    av, ap = a["faces"]["avant"], a["faces"]["après"]
    ov = a["autres_vues"]
    et = a["etendu"]
    jointure = ""
    if et:
        jointure = (f"<h3>8 bis. À la jointure (ajouté après la première lecture)</h3><p>Le tronc prolongé tant que la suite "
                    f"dominante porte au moins 90 % des lignes : <bdi class='ar' style='font-size:18px'>{E(et['tronc'])}</bdi> "
                    f"({et['lignes']} lignes). Le tableau croisé y est relu.</p>{_croise(et['croise'])}{_chemins(et['chemins'])}")
        if "lettre" in ch:
            jointure += _lettre(et, ch["lettre"])
    return f"""
<h2 id='a{i}'>{i}. {E(a['nom'])} : <bdi class='ar' style='font-size:22px'>{E(a['tronc'])}</bdi></h2>
<p class='small'>Choix (fixé avant la lecture) : {pourquoi}.</p>
<div class='note'>{note}</div>
{dessin}
<h3>1. Le tronc</h3>
<p>{a['textes']} textes ({a['occurrences']} occurrences dans le Coran), {a['sourates']} sourates ; place dans le segment :
{E(pl)} ; {_pc(a['fin_de_verset'])} des occurrences sont dans un segment qui finit le verset.</p>
<h3>2. Le premier nœud, et 5. le contexte de chaque branche</h3>
<p><b>Avant</b> : {av['nombre']} branches, liberté {av['liberte']:.2f} bit.</p>{_branches(av)}
<p><b>Après</b> : {ap['nombre']} branches, liberté {ap['liberte']:.2f} bit.</p>{_branches(ap)}
<h3>3. Variété des successeurs (Harris)</h3>{_harris(a)}
<p class='small'>Sous chaque barre : la suite dominante prise pour avancer d'un pas. Une barre haute : beaucoup de suites
différentes, donc une jointure ; une barre basse : le texte continue presque toujours de la même façon.</p>
<h3>4. Les chemins : ce qui est avant va-t-il avec ce qui est après ?</h3>{_croise(a['croise'])}{_chemins(a['chemins'])}
<h3>6. Les jumelles</h3>{_jumelles(a)}
<h3>7. Les absences</h3>{_absences(a['absences'])}
{jointure}
<h3>9. Face aux autres vues</h3>
<p>Les {a['textes']} textes de l'arbre se dispersent dans <b>{ov['familles']}</b> familles (la plus grande en porte
{ov['plus_grande_famille']}) ; <b>{ov['textes_hors_familles']}</b> ne sont dans aucune famille. Le catalogue a
<b>{ov['fiches_du_catalogue']}</b> fiches dont le cadre contient le tronc : {', '.join(_ar(f) for f in ov['fiches'])}.</p>
<h3>8. Retour au texte</h3>{_concordance(a)}"""


NOTES = {
    1: """<b>Ce que la lecture montre.</b> Le nœud d'avant est libre (20 branches), celui d'après l'est peu
(<i>bord du segment</i> dans 65 % des lignes). Ce sont les <b>chemins</b> qui portent le fait : après
<bdi class='ar'>سَمِيع</bdi> ou <bdi class='ar'>شَىْء</bdi>, le segment finit toujours sur le tronc (6 sur 6 chacun) ;
après <bdi class='ar'>ٱللَّه</bdi> directement, il ne finit <b>jamais</b> sur le tronc (0 ligne pour 9,7 attendues) :
il continue (<bdi class='ar'>بِمَا</bdi>, <bdi class='ar'>بِذَات</bdi>, <bdi class='ar'>حَكِيم</bdi>…). Le catalogue
répartit ces textes en 7 fiches, les familles en 4 (et 11 textes hors familles) ; aucune des deux vues ne pose côte à
côte le mot d'avant et le mot d'après. Limite : les formes jumelles du tronc (<bdi class='ar'>ٱلْعَلِيم</bdi> 19 textes,
<bdi class='ar'>عَلِيما</bdi> 13) ont chacune leur arbre ; la clôture « entière » demande de lire les trois.""",
    2: """<b>Ce que la lecture montre.</b> La variété des successeurs trouve seule la jointure : avant le tronc, le texte
est presque figé sur deux pas (<bdi class='ar'>ءَامَنُوا</bdi> 96 %, puis <bdi class='ar'>ٱلَّذِين</bdi>), puis s'ouvre
(16 suites) ; après le tronc, il s'ouvre tout de suite (29 branches). La formule est donc
<bdi class='ar'>ٱلَّذِين ءَامَنُوا و عَمِلُوا ٱلصَّٰلِحَٰت</bdi>, encadrée par deux nœuds libres. Les jumelles
<bdi class='ar'>لَهم</bdi> / <bdi class='ar'>فَلَهم</bdi> séparent la lettre <bdi class='ar'>فَ</bdi> ; lue par lettre à la
jointure, elle forme un chemin : les 5 lignes qui ont <bdi class='ar'>أَمَّا</bdi> ou <bdi class='ar'>فَأَمَّا</bdi> avant
ont toutes un mot en <bdi class='ar'>فَ</bdi> après, et une seule autre ligne en a un (95:6, après
<bdi class='ar'>إِلَّا</bdi>). C'est le lien que la grammaire impose après <bdi class='ar'>أَمَّا</bdi> (à marquer comme
« la grammaire décide ») ; l'arbre le montre sans qu'on le cherche, mais ne dit rien de plus. Lu par formes, ce chemin
est invisible (branches d'une ou deux lignes). La lecture par lettre compte les mots qui commencent par
<bdi class='ar'>فَ</bdi> ; un mot dont la racine commence par cette lettre compterait aussi : ici les 6 sont des
<bdi class='ar'>فَ</bdi> collés (vu sur la concordance).""",
    3: """<b>Ce que la lecture montre.</b> Ce n'est pas une formule : la variété est maximale dès le premier pas des deux
côtés (48 et 50 branches, près de 5 bits), et 71 des 107 textes ne sont dans aucune famille. L'arbre agit ici comme une
<b>concordance</b> : il fait sortir des chemins locaux, <bdi class='ar'>ءَاتَيْنَا</bdi> → <bdi class='ar'>ٱلْكِتَٰب</bdi>
(9 sur 13), <bdi class='ar'>قَال</bdi> → <bdi class='ar'>لِقَوْمه</bdi> (6 sur 17), <bdi class='ar'>إِلَى</bdi> →
<bdi class='ar'>أَن</bdi> (4 sur 7), <bdi class='ar'>أَرْسَلْنَا</bdi> → <bdi class='ar'>بِـَٔايَٰتنَا</bdi> (3 sur 4), qui sont
autant de troncs plus longs à relire à leur tour. Le fuseau <bdi class='ar'>و … مُوسَى</bdi> est tenu par
<bdi class='ar'>مُوسَى</bdi> seul : <bdi class='ar'>و</bdi> n'est suivi de <bdi class='ar'>مُوسَى</bdi> que dans 1,1 % de
ses textes ; son côté <bdi class='ar'>و</bdi> n'ajoute rien à l'arbre inversé. Forme jumelle à part :
<bdi class='ar'>يَٰمُوسَى</bdi>, 24 textes.""",
}


def page(out: dict, dessins: list[str]) -> str:
    A = out["arbres"]
    g = barres([a["tronc"][:22] for a in A],
               [("liberté avant", [a["faces"]["avant"]["liberte"] for a in A], "var(--s1)"),
                ("liberté après", [a["faces"]["après"]["liberte"] for a in A], "var(--s3)")],
               "Liberté du premier nœud de chaque côté (bits)", fmt=lambda v: f"{v:.1f}")
    g2 = barres([a["tronc"][:22] for a in A],
                [("familles", [a["autres_vues"]["familles"] for a in A], "var(--s2)"),
                 ("textes hors familles", [a["autres_vues"]["textes_hors_familles"] for a in A], "var(--grey)"),
                 ("fiches du catalogue", [a["autres_vues"]["fiches_du_catalogue"] for a in A], "var(--s3)")],
                "Ce que les autres vues font des textes de chaque arbre")
    resume = "".join(f"<tr><td><a href='#a{i}'>{E(a['nom'])}</a></td><td class='ar' style='font-size:16px'>{E(a['tronc'])}</td>"
                     f"<td class='n'>{a['textes']}</td><td class='n'>{a['sourates']}</td>"
                     f"<td class='n'>{a['faces']['avant']['nombre']} / {a['faces']['après']['nombre']}</td>"
                     f"<td class='n'>{sum(c['lecture'] in ('toujours', 'le plus souvent') for c in a['chemins'])}</td>"
                     f"<td class='ar'>{E(a['etendu']['tronc']) if a['etendu'] else '—'}</td></tr>" for i, a in enumerate(A, 1))
    corps = f"""
<h1>Essai de lecture de trois arbres (M-41)</h1>
<p>Trois troncs fixés avant la lecture, lus avec la même méthode, fixée elle aussi à l'avance (journal M-41) : 1. le
tronc ; 2. le premier nœud de chaque côté ; 3. la variété des successeurs (Harris) ; 4. les chemins (le mot d'avant
va-t-il avec le mot d'après ?) ; 5. le contexte de chaque branche (fin de verset, rime, sourates) ; 6. les jumelles ;
7. les absences ; 8. le retour au texte ; 9. la comparaison avec les familles et le catalogue. Segments souples, Coran
entier, en تكرارات ; une ligne = une occurrence du tronc dans un texte distinct. Rien n'est testé, rien n'est
interprété : les encadrés « ce que la lecture montre » disent des comptes, pas un sens. Code {E(out['code'])},
{E(out['date'])}.</p>
<h2>En bref</h2>
<div class='wrap'><table><tr><th>arbre</th><th>tronc</th><th>textes</th><th>sourates</th><th>branches avant / après</th>
<th>chemins d'au moins 50 % (4 lignes ou plus)</th><th>tronc prolongé à la jointure</th></tr>{resume}</table></div>
{g}{g2}
<p><b>Ce que l'essai suggère, pour votre jugement</b> : la lecture apporte surtout par les <b>chemins</b> (étape 4) et par
la <b>variété des successeurs</b> (étape 3), deux choses qu'aucune autre vue ne donnait : où une formule s'arrête, et
ce qui est avant qui décide de ce qui est après. Elle apporte peu par la liberté seule, gonflée par les branches d'une
ligne, et par les absences, presque toutes trop petites pour compter (sauf une, arbre 1). Les jumelles ne se lisent
bien que <b>par lettre</b> (arbre 2). Enfin un arbre n'est pas toujours une formule (arbre 3) : sur un mot libre, c'est
une concordance, utile pour trouver de nouveaux troncs.</p>
{''.join(_section(i, a, d, NOTES[i]) for i, (a, d) in enumerate(zip(A, dessins), 1))}
<p class='small'>Données : <code>tables/lecture_arbres.json</code> (calcul : <code>python -m etude.calcul_lecture</code>).</p>"""
    return _page("Lecture de trois arbres", corps)
