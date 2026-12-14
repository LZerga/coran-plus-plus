"""Page de M-83 : la seconde lecture de la forme (les couples de même racine comptent comme une place de la forme)."""

from __future__ import annotations

from .pages import E, NOMS, barres, page as page_etude

STYLE = """<style>
.arx{direction:rtl;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:19px;unicode-bidi:isolate}
td.arx{text-align:right}
.bt{display:inline-block;height:9px;background:var(--s1);border-radius:2px;vertical-align:middle;margin-right:6px}
.rac{color:var(--s2);cursor:pointer;border-bottom:1px dotted var(--s2)}
.rac .rf{display:none}
.rac.ouv .rf{display:inline-block;margin:0 4px;padding:1px 8px;background:var(--soft);border:1px solid var(--line);
border-radius:5px;font-size:17px;color:var(--ink);cursor:default}
.rf .k{font-size:12px;color:var(--ink2);font-family:system-ui,sans-serif}
</style>"""


def _boite(formes: list) -> str:
    """Les صيغ d'une place : chaque forme et son nombre de textes."""
    return " · ".join(f"{E(f)} <span class='k'>{n}</span>" for f, n in formes)


def crochets(p: str, formes: list[list] | None) -> str:
    """M-88 : chaque [racine] de l'écriture devient cliquable ; un clic montre les صيغ de cette place."""
    import re
    morceaux, k, out = re.split(r"(\[[^\]]*\])", p), 0, []
    for m in morceaux:
        if m.startswith("[") and m.endswith("]"):
            fs = formes[k] if formes and k < len(formes) else []
            k += 1
            if fs:
                out.append(f"<span class='rac' title='cliquer : les صيغ de cette place' "
                           f"onclick=\"this.classList.toggle('ouv')\">{E(m)}<span class='rf'>{_boite(fs)}</span></span>")
                continue
        out.append(E(m))
    return "".join(out)


def _n(v) -> str:
    return f"{v:,}".replace(",", " ")


def _pc(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}\u00a0%".replace(".", ",") if b else "—"


def _barre(v: int, vmax: int) -> str:
    return f"<span class='bt' style='width:{max(2, round(160 * v / max(vmax, 1)))}px'></span>{_n(v)}"


def page(res: dict) -> str:
    ds = list(res)
    s = res.get("souple") or res[ds[0]]
    lignes = (("paires de la porte", "paires", None),
              ("… qui ont au moins une place de racine", "avec_place_de_racine", "paires"),
              ("places de racine en tout", "places", None),
              ("couples de même base sans racine (restés dans le trou)", "meme_base_sans_racine", None),
              ("couples de même racine hors de leur trou (déplacements, restés tels)", "hors_trou", None),
              ("… paires dont la forme change", "forme_change", "paires"),
              ("… paires dont la composition change", "composition_change", "paires"),
              ("… paires dont la partie commune change", "partie_change", "paires"),
              ("parties communes, première lecture", "parties_1", None),
              ("parties communes, seconde lecture", "parties_2", None),
              ("… dont avec une place de racine", "parties_2_avec_racine", None),
              ("paires qui rejoignent une partie commune plus grande", "rejoignent_plus_grande", "paires"))
    tab = "".join(f"<tr><td>{E(t)}</td>" + "".join(
        f"<td class='n'>{_n(res[d][k])}{(' (' + _pc(res[d][k], res[d][base]) + ')') if base else ''}</td>" for d in ds)
        + "</tr>" for t, k, base in lignes)
    g1 = barres(["forme", "composition", "partie commune"],
                [(NOMS[d], [res[d]["forme_change"], res[d]["composition_change"], res[d]["partie_change"]], c)
                 for d, c in zip(ds, ("var(--s1)", "var(--s3)"))], "Paires qui changent avec la seconde lecture")
    ctl = barres([NOMS[d] for d in ds],
                 [("observé", [res[d]["controle"]["observe"] for d in ds], "var(--s1)"),
                  ("hasard, moyenne", [res[d]["controle"]["hasard_moyenne"] for d in ds], "var(--grey)"),
                  ("hasard, au plus", [res[d]["controle"]["hasard_max"] for d in ds], "var(--s2)")],
                 "Parties communes d'au moins 3 textes avec une place de racine")
    c = s["controle"]
    tr = list(s["transitions"].items())
    vmax = max((v for _, v in tr), default=1)
    trans = "".join(f"<tr><td>{E(k)}</td><td>{_barre(v, vmax)}</td></tr>" for k, v in tr[:15])
    rmax = max((v for _, v, _ in s["racines"]), default=1)
    fr = s.get("formes_racine", {})
    rac = "".join(f"<tr><td class='arx'>{crochets(f'[{rt}]', [fr.get(rt, [])])}</td><td>{_barre(v, rmax)}</td>"
                  f"<td class='small'>{E(' ; '.join(ex))}</td></tr>" for rt, v, ex in s["racines"])
    gmax = max((g[2] for g in s["grandes_avec_racine"]), default=1)
    gr = "".join(f"<tr><td class='arx'>{crochets(g[1], g[3] if len(g) > 3 else None)}</td><td class='small'>{E(g[0])}</td>"
                 f"<td>{_barre(g[2], gmax)}</td></tr>" for g in s["grandes_avec_racine"][:25])
    rj = "".join(f"<tr><td class='small'>{E(x['refs'])}</td><td class='arx'>{E(x['partie_1']) or '—'}</td>"
                 f"<td class='n'>{x['textes_1']}</td><td class='arx'>{crochets(x['partie_2'], x.get('formes'))}</td><td class='n'>{x['textes_2']}</td></tr>"
                 for x in s["exemples_rejoint"])
    corps = f"""{STYLE}
<h1>La seconde lecture de la forme (M-83)</h1>
<p><b>M-83</b> (2026-12-13), protocole de votre décision M-68 (3). La forme d'une paire ne retient aujourd'hui que les
mots identiques (تطابق) ; deux mots alignés de même racine (تشابه) restent dans le trou. Dans la <b>seconde lecture</b>,
un tel couple devient une place de la forme, écrite par sa racine entre crochets : pour 2:270 / 3:92, la partie commune
<bdi class='arx'>و مَا … فَإِنّ ٱللَّه</bdi> (début commun) devient
<bdi class='arx'>{crochets('و مَا [نفق] مِن … فَإِنّ ٱللَّه … [علم]', [[('أَنفَقْتُم', 1), ('تُنفِقُوا', 1)], [('يَعْلَمه', 1), ('عَلِيم', 1)]])}</bdi> (chaîne) : <bdi class='arx'>أَنفَقْتُم</bdi> /
<bdi class='arx'>تُنفِقُوا</bdi> font la place <bdi class='arx'>[نفق]</bdi>, qui se colle à <bdi class='arx'>و مَا</bdi> et à
<bdi class='arx'>مِن</bdi>, et <bdi class='arx'>يَعْلَمه</bdi> / <bdi class='arx'>عَلِيم</bdi>, à la fin, la place
<bdi class='arx'>[علم]</bdi>. Même alignement,
mêmes paires. Seuls les couples d'un même trou entrent (c'est le تشابه de M-58) ; un mot de même racine aligné hors de son
trou reste un déplacement. Deux mots de même base <b>sans</b> racine (deux pronoms, par exemple) restent dans le trou. <b>La première
lecture reste la référence</b> jusqu'à votre jugement à l'aveugle (<a href='validation_m83.html'>validation M-83</a>,
40 paires). Description seulement.</p>
<h2>Ce qui change</h2>
<div class='wrap'><table><tr><th></th>{''.join(f'<th>{E(NOMS[d])}</th>' for d in ds)}</tr>{tab}</table></div>
{g1}
<h2>D'une forme à l'autre ({E(NOMS['souple'] if 'souple' in res else NOMS[ds[0]])})</h2>
<p class='small'>Les passages les plus fréquents ; les autres paires gardent leur forme (leur partie commune peut
changer).</p>
<div class='wrap'><table><tr><th>première lecture → seconde lecture</th><th>paires</th></tr>{trans}</table></div>
<h2>Les racines qui entrent le plus dans la forme</h2>
<p class='small'>Un clic sur une racine entre crochets, ici et plus bas, montre les صيغ qui s'y trouvent, avec le nombre de
textes de chacune (M-88).</p>
<div class='wrap'><table><tr><th>racine</th><th>places</th><th>exemples (références)</th></tr>{rac}</table></div>
<h2>Les parties communes de la seconde lecture</h2>
<p>Contrôle (une marque, pas un filtre) : <b>{c['observe']}</b> parties communes d'au moins 3 textes ont une place de
racine ; quand les racines sont rebattues entre les places de racine des paires de même forme ({c['tirages']} tirages,
graine {c['graine']}) : {c['hasard_moyenne']:.1f} en moyenne, {c['hasard_max']} au plus (p = {str(round(c['p'], 3)).replace('.', ',')}).</p>
{ctl}
<h3>Les plus grandes parties communes qui ont une place de racine</h3>
<div class='wrap'><table><tr><th>partie commune</th><th>forme</th><th>textes</th></tr>{gr}</table></div>
<h3>Des paires qui rejoignent une partie commune plus grande</h3>
<p class='small'>La partie commune de la paire dans chaque lecture, et le nombre de textes de cette partie commune.</p>
<div class='wrap'><table><tr><th>paire</th><th>première lecture</th><th>textes</th><th>seconde lecture</th><th>textes</th></tr>{rj}</table></div>
<p class='small'>Tables : <code>tables/seconde_lecture_souple.csv</code>, <code>tables/seconde_lecture_aya.csv</code>
(chaque paire, ses deux lectures) ; <code>tables/seconde_lecture.json</code>.</p>"""
    return page_etude("Seconde lecture de la forme (M-83)", corps)
