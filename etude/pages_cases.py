"""Page « Cases » (JOURNAL M-49, M-53) : chaque case qui varie et les ensembles où elle puise."""

from __future__ import annotations

from . import cases as CA
from .pages import E, barres, page

N_FICHES = 300
COUL = {"un seul ensemble": "var(--s3)", "un ensemble dominant": "var(--s1)", "dispersée": "var(--s2)",
        "pas assez": "var(--line)"}


def _pc(v) -> str:
    return "—" if v is None else f"{100 * v:.0f} %"


def _ar(t: str, taille: int = 16) -> str:
    return f"<bdi class='ar' style='font-size:{taille}px'>{E(t)}</bdi>"


def _tete(c: CA.Case) -> str:
    vide = "<span class='case'>▢</span>"
    if c.sorte == "cadre":
        x, y = c.fixe.split(" … ")
        return f"<span dir='rtl'>{_ar(x, 20)} {vide} {_ar(y, 20)}</span>"
    if c.sorte == "avant":
        return f"<span dir='rtl'>{vide} {_ar(c.fixe, 20)}</span>"
    return f"<span dir='rtl'>{_ar(c.fixe, 20)} {vide}</span>"


def _multi(rem: str, rb: dict, principale: str | None) -> str:
    """Un remplissage de plusieurs mots ; les mots de la racine principale (lecture étendue) en gras."""
    return "<bdi class='ar' style='font-size:16px'>" + " ".join(
        f"<b style='color:var(--s3)'>{E(w)}</b>" if principale and rb.get(w, (None,))[0] == principale else E(w)
        for w in rem.split()) + "</bdi>"


def fiche(c: CA.Case, rb: dict, n_sigha: dict) -> str:
    par_r = {}
    for f, n in c.a_racine.most_common():
        par_r.setdefault(rb[f][0], []).append((f, n))
    lignes = []
    for r, fs in sorted(par_r.items(), key=lambda x: -sum(n for _, n in x[1])):
        bases = {rb[f][1] for f, _ in fs}
        lignes.append(f"<tr><td class='ar'>{_ar(r, 18)}</td><td class='n'>{sum(n for _, n in fs)}</td>"
                      f"<td class='n'>{len(bases)} / {n_sigha.get(r, '—')}</td>"
                      f"<td class='ar l'>{' · '.join(f'{_ar(f)} <span class=small>{n}</span>' for f, n in fs[:10])}"
                      f"{' …' if len(fs) > 10 else ''}</td></tr>")
    e = c.etendu
    for s in (CA.SANS, CA.PLUSIEURS, CA.VIDE, CA.BORD):
        if not c.autres[s]:
            continue
        if s == CA.BORD:
            detail = "le segment s'arrête là"
        elif s == CA.VIDE:
            detail = "x et y se touchent"
        elif s == CA.PLUSIEURS and e:
            fs = [(f, n) for f, n in c.remplissages.most_common() if CA.ranger(f, rb)[0] == s]
            detail = " · ".join(_multi(f, rb, e["racine"]) + f" <span class=small>{n}</span>" for f, n in fs[:12]) + \
                (" …" if len(fs) > 12 else "")
        else:
            fs = [(f, n) for f, n in c.remplissages.most_common() if CA.ranger(f, rb)[0] == s]
            detail = " · ".join(f"{_ar(f)} <span class=small>{n}</span>" for f, n in fs[:10]) + (" …" if len(fs) > 10 else "")
        lignes.append(f"<tr><td><i>{s}</i></td><td class='n'>{c.autres[s]}</td><td></td><td class='ar l'>{detail}</td></tr>")
    if c.sorte == "cadre":
        ex = " ".join(r for rs in list(c.refs.values())[:12] for r in rs[:1])
    else:
        ex = " ".join(c.refs.get("", []))
    ext = ""
    if e and e["racine"]:
        ext = (f"<p><b>Lecture étendue</b> (M-54, chaque remplissage lu par toutes ses racines) : racine principale "
               f"{_ar(e['racine'])}, présente dans {_pc(e['part'])} des remplissages à racine ; couples de remplissages "
               f"différents qui partagent une racine : <b>{_pc(e['partage'] / e['couples'] if e['couples'] else None)}</b> ; "
               f"sorte étendue : <span class='tag' style='border-color:{COUL[e['genre']]}'>{E(e['genre'])}</span>. "
               f"Remplissages de plusieurs mots : {e['plusieurs']}, dont {e['plusieurs_avec_principale']} contiennent la "
               f"racine principale (en gras).</p>")
    d = c.dominante
    ms = f", dont même <bdi>صيغة</bdi> {_pc(c.meme_sigha / c.couples)}" if c.couples else ""
    return f"""<details class='fiche' data-g='{E(c.genre)}' data-t='{E(c.fixe + ' ' + ' '.join(c.remplissages))}'><summary>{_tete(c)}
<span class='tag' style='border-color:{COUL[c.genre]}'>{E(c.genre)}</span><span class='small'> — {c.textes} textes,
{len(c.remplissages)} remplissages différents, {len(c.racines)} racines</span></summary><div class='corps'>
<p>{'Le trou du cadre' if c.sorte == 'cadre' else 'Le mot ' + c.sorte + ' la formule'} : {sum(c.remplissages.values())}
remplissages. Ensemble principal : {(_ar(d[0]) + ' (' + _pc(d[1]) + ' des mots à racine)') if d else '—'}. Couples de
remplissages différents d'un mot à racine : même racine (تشابه) <b>{_pc(c.part_meme_racine)}</b>{ms}.</p>
{ext}<div class='wrap'><table><tr><th>ensemble (racine)</th><th>remplissages</th><th>صيغ ici / dans tout le Coran</th>
<th>formes</th></tr>{''.join(lignes)}</table></div>
<p class='refs' style='max-width:none'>{E(ex)}</p></div></details>"""


def page_cases(cases: list[CA.Case], rb: dict, n_sigha: dict, s: dict, ctl: dict) -> str:
    fams = ("cadre", "formule")
    g1 = barres(list(CA.SORTES_CASE), [(f"cases de {f}s", [s[f]["genres"][g] for g in CA.SORTES_CASE], col)
                                       for f, col in zip(fams, ("var(--s1)", "var(--s3)"))],
                "Les cases selon les ensembles où elles puisent")
    kinds = ("racine", CA.SANS, CA.PLUSIEURS, CA.VIDE, CA.BORD)
    g2 = barres(["mot à racine", "mot sans racine", "plusieurs mots", "vide", "bord"],
                [(f"cases de {f}s", [s[f]["remplissages"].get(k, 0) for k in kinds], col)
                 for f, col in zip(fams, ("var(--s1)", "var(--s3)"))],
                "Ce qui remplit les cases (nombre de remplissages)")
    g3 = barres(["cadres", "formules"],
                [("observé", [100 * ctl[f]["part_meme_racine"] for f in fams], "var(--s3)"),
                 ("hasard (moyenne)", [100 * ctl[f]["hasard_part_moyenne"] for f in fams], "var(--grey)")],
                "Même racine parmi les couples de remplissages différents (%)", fmt=lambda v: f"{v:.1f}")
    g4 = barres(["cadres", "formules"],
                [("observé", [ctl[f]["un_seul_ensemble"] for f in fams], "var(--s3)"),
                 ("hasard (moyenne)", [ctl[f]["hasard_seul_moyenne"] for f in fams], "var(--grey)")],
                "Cases « un seul ensemble »", fmt=lambda v: f"{v:.0f}")
    ge = s["etendu"]
    g5 = barres(list(CA.SORTES_CASE), [("un mot seulement (M-53)", [ge["genres_avant"][g] for g in CA.SORTES_CASE], "var(--grey)"),
                                       ("tous les remplissages (M-54)", [ge["genres"][g] for g in CA.SORTES_CASE], "var(--s1)")],
                "Cases de cadres : leur sorte, lue sur un mot ou sur tous les remplissages")
    g6 = barres(["partagent une racine"], [("observé", [100 * ctl["etendu"]["part_partage"]], "var(--s3)"),
                                           ("hasard (moyenne)", [100 * ctl["etendu"]["hasard_part_moyenne"]], "var(--grey)")],
                "Cases de cadres : couples de remplissages différents qui partagent une racine (%)", fmt=lambda v: f"{v:.1f}")
    choix = {f: sorted((c for c in cases if c.famille == f and c.genre != "pas assez"),
                       key=lambda c: (-c.textes, c.fixe))[:N_FICHES] for f in fams}
    opts = "".join(f"<option value='{E(g)}'>{E(g)}</option>" for g in CA.SORTES_CASE[:3])
    corps = f"""
<style>.fiche{{border-bottom:1px solid var(--line);padding:4px 0}}.fiche summary{{cursor:pointer}}
.fiche .corps{{padding:2px 0 8px 18px}}.fiche p{{margin:4px 0}}td.l{{text-align:right;line-height:1.9}}
.case{{display:inline-block;min-width:26px;border:1.5px dashed var(--s2);border-radius:4px;text-align:center;color:var(--s2);margin:0 4px}}
#q{{font-size:18px;padding:4px 8px;width:min(100%,380px)}}</style>
<h1>Les cases et leurs ensembles</h1>
<p>M-49, M-53 : le second moteur, deuxième pas. Une متشابهة a une <b>partie fixe</b> (une formule, un cadre « x … y ») et
des <b>cases</b> qui varient. Ici, chaque case est lue par les <b>ensembles</b> où elle puise : la racine de chaque mot qui
la remplit, et sa صيغة (page « Ensembles des صيغ »). Deux remplissages différents d'une même case sont de même racine
(تشابه : une autre صيغة, ou une lettre, un pronom) ou d'autre racine (اختلاف). Cases : le trou de chaque cadre « x … y »
ancré d'au moins {CA.TEXTES_MIN} textes, et le mot avant et après chaque formule d'au moins 3 mots présente dans au moins
{CA.TEXTES_MIN} textes. Segments souples, Coran entier. Description seulement.</p>
<p><b>{s['cadre']['cases']:,}</b> cases de cadres et <b>{s['formule']['cases']:,}</b> cases de formules. Un remplissage
fait de plusieurs mots, un mot sans racine ou le bord du segment sont comptés à part : ils ne sont pas lus par racine
ici.</p>
{g1}{g2}
<h2>Les cases puisent-elles dans un même ensemble plus que le hasard ?</h2>
<p>Contrôle : les remplissages d'un mot à racine sont rebattus entre les cases de même sorte (cadres ; formules), chaque
case gardant sa taille ({ctl['cadre']['tirages']} tirages, graine {ctl['cadre']['graine']}). <b>Cadres</b> : même racine
{100 * ctl['cadre']['part_meme_racine']:.1f} % des couples de remplissages différents, contre {100 * ctl['cadre']['hasard_part_moyenne']:.1f} %
au hasard (au plus {100 * ctl['cadre']['hasard_part_max']:.1f} %) ; {ctl['cadre']['un_seul_ensemble']} cases « un seul ensemble »
contre {ctl['cadre']['hasard_seul_moyenne']:.0f} (au plus {ctl['cadre']['hasard_seul_max']}). <b>Formules</b> :
{100 * ctl['formule']['part_meme_racine']:.1f} % contre {100 * ctl['formule']['hasard_part_moyenne']:.1f} % ;
{ctl['formule']['un_seul_ensemble']} cases « un seul ensemble » contre {ctl['formule']['hasard_seul_moyenne']:.0f}. Valeur p de
permutation p &lt; {1 / (ctl['cadre']['tirages'] + 1):.3f} pour les quatre mesures.</p>
{g3}{g4}
<h2>Les remplissages de plusieurs mots (M-54)</h2>
<p>Dans les cases de cadres, {s['etendu']['plusieurs']:,} remplissages font plusieurs mots ; {s['etendu']['plusieurs_a_racine']:,} ont au
moins un mot à racine. Chaque remplissage est maintenant lu par <b>toutes ses racines</b> : deux remplissages différents
« partagent » un ensemble s'ils ont au moins une racine commune. Couples de remplissages différents qui partagent une
racine : <b>{100 * ctl['etendu']['part_partage']:.1f} %</b>, contre {100 * ctl['etendu']['hasard_part_moyenne']:.1f} % si les
remplissages sont rebattus entre les cases (au plus {100 * ctl['etendu']['hasard_part_max']:.1f} %, {ctl['etendu']['tirages']} tirages) ;
cases « un seul ensemble » : {ctl['etendu']['un_seul_ensemble']} contre {ctl['etendu']['hasard_seul_moyenne']:.0f} (au plus
{ctl['etendu']['hasard_seul_max']}). {s['etendu']['plusieurs_avec_principale']:,} remplissages de plusieurs mots contiennent la racine
principale de leur case.</p>
{g5}{g6}
<h2>Les fiches</h2>
<p class='small'>Les {N_FICHES} cases de cadres et les {N_FICHES} cases de formules qui ont le plus de textes, parmi celles qui ont au
moins deux mots à racine différents. La case est le carré pointillé. Chaque fiche range les remplissages par ensemble
(racine) : combien, combien de صيغ de la racine sont employées ici sur celles du Coran entier, et les formes ; puis les
mots sans racine, les remplissages de plusieurs mots, le bord ; puis des versets cliquables. Toutes les cases sont
dans <code>tables/cases_ensembles.csv</code>.</p>
<p><input id='q' placeholder='chercher (avec ou sans voyelles)' dir='rtl'>
<label class='small'>sorte <select id='g'><option value=''>toutes</option>{opts}</select></label>
<span id='nq' class='small'></span></p>
<h2>Cases de cadres « x ▢ y »</h2>
{''.join(fiche(c, rb, n_sigha) for c in choix['cadre'])}
<h2>Cases autour des formules</h2>
{''.join(fiche(c, rb, n_sigha) for c in choix['formule'])}
<script>
(function(){{const q=document.getElementById('q'),g=document.getElementById('g'),nq=document.getElementById('nq'),fs=[...document.querySelectorAll('.fiche')];
const nu=s=>s.replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED]/g,'').replace(/\\u0671/g,'\\u0627');
const tx=fs.map(f=>nu(f.dataset.t));
const go=()=>{{const v=nu(q.value.trim()),w=g.value;let n=0;fs.forEach((f,i)=>{{const ok=(!v||tx[i].includes(v))&&(!w||f.dataset.g===w);
f.style.display=ok?'':'none';if(ok)n++}});nq.textContent=(v||w)?n+' fiches':''}};q.oninput=go;g.onchange=go;}})();
</script>"""
    return page("Cases et ensembles", corps)
