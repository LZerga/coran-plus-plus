"""M-151 : revue de « Composition des mots » et du « Segment seul », à la demande de l'auteur. Elle mesure et propose ; elle ne change aucun calcul.

- **le mot** : ce que la coupe (avant, base, après) explique des mots qui changent dans le registre ; ce qu'elle coupe de deux façons ; ce qu'elle ne voit pas ;
- **le segment** : où tombent les changements, dans les mots fixes ou dans ceux qui varient (X) ; trois façons de choisir ce qui est fixe ; l'équation.

Mots fixes, ici : les mots sans racine qui ne sont pas des noms propres (comme dans « Les moules »), et, pour la formule la plus fine, les lettres collées ب ل ك ف س أ.
`python -m etude.revue_mot_segment` : `tables/revue_mot_segment.json`, page `revue_mot_segment.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import unicodedata

import yaml

from . import corpus as C
from . import huruf as HU
from . import recensement as R
from . import tri_epars as TR
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import STYLE, _ar
from .terminaisons import squelette as sk

TROU, COLLEES = "▢", {"ب", "ل", "ك", "ف", "س", "ا"}
HAMZA = "ءأإؤئآٔ"
MEME, ECRITE, RACINE, DEUX = "même base", "même base, écrite autrement", "même racine, autre base", "autre racine : deux mots à racine"


def lire(nom: str) -> list[dict]:
    csv.field_size_limit(10 ** 9)
    with open(SORTIES / "tables" / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def moule_du_mot(base: str, racine: str) -> str | None:
    """La base, chaque lettre de la racine remplacée par son rang : عَظِيم → 1َ2ِي3. None si une lettre de la racine ne se lit pas dans le mot."""
    n = lambda c: "ء" if c in HAMZA else c  # noqa: E731
    out, r = list(unicodedata.normalize("NFC", base)), [n(x) for x in racine if x.strip()]
    lettres = [i for i, c in enumerate(out) if unicodedata.category(c) == "Lo" or c in "ٱٔ"]
    for k in range(len(r) - 1, -1, -1):
        while lettres and n(out[lettres[-1]]) != r[k]:
            lettres.pop()
        if not lettres:
            return None
        out[lettres.pop()] = str(k + 1)
    return "".join(out)


def personne(x: str, y: str) -> bool:
    """Deux bases de verbes qui ne diffèrent que par la lettre du début (ي ت ن أ)."""
    a, b = sk(x), sk(y)
    return a[:1] != b[:1] and a[1:] == b[1:] and {a[:1], b[:1]} <= set("يتنا")


def formules(textes, comp: dict) -> dict[str, dict[str, str]]:
    """{façon de choisir ce qui est fixe : {texte : sa formule}}."""
    out = {"huruf": {}, "sans_racine": {}, "collees": {}}
    for t in textes:
        els, cle = t.seg.els, " ".join(t.forms)
        h = HU.drapeaux(els)
        for nom in out:
            f = []
            for e, x in zip(els, h):
                if x or (nom != "huruf" and e.kind == "harf"):
                    f.append(e.form)
                    continue
                col = [z for z in (comp[e.ref]["avant"].split() if e.ref in comp else []) if sk(z) in COLLEES] if nom == "collees" else []
                f += [z + "ـ" for z in col]
                if col or not f or f[-1] != TROU:
                    f.append(TROU)
            out[nom][cle] = " ".join(f)
    return out


def solutions(textes, f: dict[str, str], comp: dict, voulue: str) -> list[tuple[str, list[str]]]:
    """Les textes d'une formule, avec ce qui remplit chaque trou."""
    out = []
    for t in textes:
        if f[" ".join(t.forms)] != voulue:
            continue
        v, prec = [], False
        for e in t.seg.els:
            if e.kind == "harf":
                prec = False
                continue
            col = [z for z in comp[e.ref]["avant"].split() if sk(z) in COLLEES]
            w = e.form
            for z in col:
                w = w[len(z):]
            if prec and not col:
                v[-1] += " " + w
            else:
                v.append(w)
            prec = True
        out.append((t.refs[0], v))
    return out


def mesurer() -> dict:
    comp = {x["ref"]: x for x in lire("composition_mots")}
    mots = [x for x in comp.values() if x["basmala"] == "False"]
    u = C.load()
    pos = dict(zip(u["ref"], u["ann_pos"]))
    W = C.read_tanzil()
    C.attach_morph(W, C.read_morph())
    inacc = {f"{w.sura}:{w.aya}:{w.pos}" for w in W if any("IMPF" in s.feats for s in w.segs)}
    est_inacc = lambda r: r.rstrip("ab") in inacc  # noqa: E731
    r = R.recenser(u, "souple", yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8")))
    fixe = {e.ref: h or e.kind == "harf" for t in r.textes for e, h in zip(t.seg.els, HU.drapeaux(t.seg.els))}
    hors = {i for i, v in TR.lire().items() if v not in TR.RESTENT}

    env = collections.defaultdict(set)
    for x in mots:
        if x["racine"]:
            env[x["base"]].add((sk(x["avant"]), sk(x["apres"]), x["autre"]))
    s = {"mots": len(mots), "formes": len({x["forme"] for x in mots}), "bases": len({x["base"] for x in mots}),
         "avant": [len({f(x["avant"]) for x in mots} - {""}) for f in (str, sk)], "apres": [len({f(x["apres"]) for x in mots} - {""}) for f in (str, sk)],
         "bases_racine": len(env), "une_enveloppe": sum(len(v) == 1 for v in env.values()),
         "enveloppes": [[b, len(v)] for b, v in sorted(env.items(), key=lambda z: (-len(z[1]), z[0]))[:4]],
         "lettre_pronom": sum(bool(x["avant"]) and pos.get(x["ref"]) == "PRON" for x in mots),
         "particule_pronom": sum(bool(x["apres"]) and not x["racine"] and pos.get(x["ref"]) != "PRON" for x in mots),
         "ayy": sum(x["racine"] == "أيي" and sk(x["base"]) in ("اي", "ايها") for x in mots),
         "a_racine": sum(bool(x["racine"]) for x in mots), "moule_lisible": sum(bool(x["racine"] and moule_du_mot(x["base"], x["racine"])) for x in mots)}

    desc = [x for x in lire("description_souple") if x["id"] not in hors]
    x_long = {x["id"]: (len(x["texte_a"].split()), len(x["texte_b"].split())) for x in desc}
    s["part_fixe"] = sum(fixe.values()) / len(fixe)
    c, ou, vus = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    par_moule = collections.Counter()
    for x in lire("typologie_mots_souple"):
        if x["id"] in hors:
            continue
        a, b = comp[x["ref_a"]], comp[x["ref_b"]]
        c["tous"] += 1
        c[x["base"]] += 1
        fa, fb = fixe.get(x["ref_a"]), fixe.get(x["ref_b"])
        if fa is None or fb is None:
            raise ValueError(f"revue : mot hors des segments : {x['ref_a']} / {x['ref_b']}")
        ou["varie" if not (fa or fb) else "melange" if fa != fb else "bord" if x["base"] in (MEME, ECRITE) else "fixe"] += 1
        if x["base"] == RACINE:
            if est_inacc(x["ref_a"]) and est_inacc(x["ref_b"]) and personne(a["base"], b["base"]):
                c["personne"] += 1
                vus["personne"].add(x["id"])
            if x["racine_a"] == "أيي" and (sk(a["base"]) in ("اي", "ايها")) != (sk(b["base"]) in ("اي", "ايها")):
                c["ayy"] += 1
        if x["base"] == DEUX:
            p, q = moule_du_mot(a["base"], x["racine_a"]), moule_du_mot(b["base"], x["racine_b"])
            c["moule_illisible" if not p or not q else "moule_meme" if p == q else "moule_autre"] += 1
            if p and p == q:
                vus["moule"].add(x["id"])
                par_moule[p] += 1
                c["moule_fin"] += int(x["i"]) == x_long[x["id"]][0] - 1 and int(x["j"]) == x_long[x["id"]][1] - 1
    s |= {"couples": dict(c), "ou": dict(ou), "paires_personne": len(vus["personne"]), "paires_moule": len(vus["moule"]), "moules": par_moule.most_common(6)}

    F = formules(r.textes, comp)
    s["textes"], s["paires"] = len(r.textes), len(desc)
    s["formules"] = {}
    for nom, f in F.items():
        n = collections.Counter(f.values())
        s["formules"][nom] = {"formules": len(n), "partagees": sum(v > 1 for v in n.values()), "textes": sum(v for v in n.values() if v > 1), "sans_fixe": n[TROU],
                              "paires": sum(f[x["texte_a"]] == f[x["texte_b"]] for x in desc), "fortes": [[k, v] for k, v in n.most_common(3)]}
    long_ = collections.Counter()
    for t in r.textes:
        n = 0
        for x in [*HU.drapeaux(t.seg.els), True]:
            if not x:
                n += 1
            elif n:
                long_[min(n, 4)] += 1
                n = 0
    s["longueur_x"] = {str(k): v for k, v in sorted(long_.items())}
    ex = next(k for k, v in collections.Counter(F["collees"].values()).most_common() if sum(w not in (TROU, "و") for w in k.split()) >= 4)
    s["equation"] = {"formule": ex, "solutions": solutions(r.textes, F["collees"], comp, ex)}
    return s


def _pc(a: int, b: int) -> str:
    return f"{100 * a / b:.0f} %"


def _tab(tete: list[str], lignes: list[list[str]]) -> str:
    return ("<div class='wrap'><table><tr>" + "".join(f"<th{' class=n' if i else ''}>{t}</th>" for i, t in enumerate(tete)) + "</tr>"
            + "".join("<tr>" + "".join(f"<td{' class=n' if i else ''}>{x}</td>" for i, x in enumerate(z)) + "</tr>" for z in lignes) + "</table></div>")


def page_revue(s: dict) -> str:
    c, ou, f = s["couples"], s["ou"], s["formules"]
    tous, a = c["tous"], lambda t: _ar(t, 20)
    meme = c[MEME] + c[ECRITE]
    autres = tous - meme - c[RACINE] - c[DEUX]
    eq = s["equation"]
    lettres = iter("XYZTUVW")
    ecrite = f"<bdi dir='rtl'>{' '.join(E(w) if w != TROU else next(lettres) + chr(0x200f) for w in eq['formule'].split())}</bdi>"
    ntrous = eq["formule"].split().count(TROU)
    sol = "".join("<tr>" + "".join(f"<td>{a(v)}</td>" for v in reversed(vs)) + f"<td class='n'>{r}</td></tr>" for r, vs in eq["solutions"])
    tete = "".join(f"<th>{x}</th>" for x in reversed("XYZTUVW"[:ntrous]))
    nx = sum(s["longueur_x"].values())
    corps = f"""{STYLE}
<h1>Revue : le mot et le segment</h1>
<p>Vous sentez que la composition des mots est importante, et vous demandez si l'on a raison de voir le segment comme une équation (M-151). Cette page mesure et propose.
<b>Rien n'est changé</b> : chaque proposition attend votre accord.</p>

<h2>En bref</h2>
<ul>
<li><b>Le mot et le segment ont la même structure</b> : une part fixe, et des places qui varient. Dans {a('عَظِيم')}, les lettres de la racine remplissent un moule ; dans un segment, les mots remplissent une formule.</li>
<li><b>La composition des mots explique à elle seule {_pc(meme, tous)} des mots qui changent</b> dans le registre : la base reste, seul le bord du mot change.</li>
<li>Elle a <b>trois défauts à corriger</b>, et il lui manque <b>une chose</b> : l'intérieur de la base.</li>
<li>Un segment seul est une <b>formule</b>. L'<b>équation</b> naît quand plusieurs segments ont la même formule. C'est un bon outil, avec des limites (partie 4).</li>
</ul>

<h2>1. La composition des mots : à quoi elle sert</h2>
<p>Le Coran a {nb(s['mots'])} mots, qui font {nb(s['formes'])} mots écrits différents. Ils sont tous bâtis avec {nb(s['bases'])} bases, {s['avant'][1]} débuts et {s['apres'][1]} fins. C'est bien l'ensemble de départ.
Mais cette combinatoire est peu employée : parmi les bases à racine, {nb(s['une_enveloppe'])} sur {nb(s['bases_racine'])} n'ont qu'un seul habillage. À l'autre bout, {a(s['enveloppes'][0][0])} en a {s['enveloppes'][0][1]}, {a(s['enveloppes'][1][0])} {s['enveloppes'][1][1]}.</p>
<p>Dans les paires de segments du registre, {nb(tous)} fois un mot est en face d'un mot différent. Ce qui change :</p>
{_tab(["", "fois", "part", "exemple"], [
    ["<b>le bord du mot</b> : la base est la même", nb(meme), _pc(meme, tous), a("رَبّكَ") + " / " + a("رَبّكُم")],
    ["<b>l'intérieur du mot</b> : même racine, autre base", nb(c[RACINE]), _pc(c[RACINE], tous), a("كَفَرُوا") + " / " + a("كَٰفِرُون")],
    ["la racine : deux mots à racine", nb(c[DEUX]), _pc(c[DEUX], tous), a("أَلِيم") + " / " + a("عَظِيم")],
    ["les autres, où un mot au moins n'a pas de racine", nb(autres), _pc(autres, tous), a("مَا") + " / " + a("مَن")]])}
<p>Dans les trois quarts des cas, le mot garde donc sa base ou sa racine. Pour l'analyse, c'est la réponse à « qu'est-ce qui change, et qu'est-ce qui tient ? ».</p>

<h2>2. À réviser</h2>
<h3>a. {a('لَهم')} et {a('عَلَيهم')} ne sont pas coupés de la même façon</h3>
<p>{a('عَلَيهم')} se lit « {a('عَلَي')} + pronom ». Mais {a('لَهم')} se lit « lettre {a('لَ')} + base {a('هم')} » : le pronom devient la base. Donc {a('عَلَيهم')} / {a('عَلَيكُم')} ont la même base, et {a('لَهم')} / {a('لَكُم')} non ;
et {a('لَهم')} / {a('هُم')} ont la même base, ce qui est faux. {nb(s['lettre_pronom'])} mots sont touchés, contre {nb(s['particule_pronom'])} mots sans racine bien coupés.
<br><b>Je propose</b> : {a('لَهم')} = base {a('لَ')} + pronom {a('هم')} ; de même pour {a('بِه')}.</p>
<h3>b. Le verbe perd sa fin, mais garde son début</h3>
<p>Vous avez décidé que la fin du verbe est un pronom : {a('يَعْلَمُون')} = {a('يَعْلَم')} + {a('ون')}. Mais la lettre du début, {a('يـ')} ou {a('تـ')}, qui dit aussi la personne, reste dans la base.
Donc {a('يَعْلَمُون')} / {a('تَعْلَمُون')} ont deux bases différentes : {nb(c['personne'])} fois, dans {nb(s['paires_personne'])} paires. C'est un des changements les plus fréquents, et il est caché dans « même racine, autre base ».
<br><b>Je propose</b> de le nommer : « même verbe, autre personne ». La base ne change pas, et aucune paire ne bouge.</p>
<h3>c. {a('أَيُّهَا')} a la racine de {a('ءَايَة')}</h3>
<p>L'annotation donne la racine {a('أيي')} aux deux. Dans {c['ayy']} cas, le programme met donc {a('يَٰأَيُّهَا')} en face de {a('ءَايَة')} comme « même racine ». {nb(s['ayy'])} mots {a('أَىّ')} et {a('أَيُّهَا')} sont concernés.
<br><b>Je propose</b> de les lire sans racine, comme {a('مَن')} et {a('مَا')}.</p>
<h3>d. Le catalogue de la page compte l'écriture, pas la lettre</h3>
<p>{a('ٱلْ')}, {a('ٱل')}, {a('ٱلَّ')} y sont trois lignes pour un seul article. Par les lettres, {s['avant'][0]} débuts deviennent {s['avant'][1]}, et {s['apres'][0]} fins deviennent {s['apres'][1]}. C'est de l'affichage ; aucun calcul n'en dépend.</p>

<h2>3. À ajouter : l'intérieur de la base</h2>
<p>Quand la racine change, la page ne dit plus rien. Pourtant {a('أَلِيم')} et {a('عَظِيم')} se ressemblent : ce sont deux racines dans le même moule. {nb(c['moule_meme'])} fois, dans {nb(s['paires_moule'])} paires, deux racines différentes se font face dans un même moule
({a('قَدِير')} / {a('وَكِيل')}, {a('ٱلظَّٰلِمُون')} / {a('ٱلْخَٰسِرُون')}). Dans {nb(c['moule_fin'])} cas, ce sont les derniers mots des deux textes.</p>
<p>Le moule du mot se lit dans l'écriture : on remplace les lettres de la racine par 1, 2, 3. Deux limites :</p>
<ul><li>pour {_pc(s['a_racine'] - s['moule_lisible'], s['a_racine'])} des mots à racine, une lettre de la racine ne se voit pas ({a('قَال')}, {a('رَبّ')}) ; il faudrait le dire, et ne rien deviner ;</li>
<li>c'est proche du <bdi>وزن</bdi> du <bdi>الصرف</bdi>, que votre règle 4 tient hors de l'analyse. C'est donc à vous d'ouvrir cette porte, ou non.</li></ul>

<h2>4. Le segment : formule ou équation ?</h2>
<p>Un segment seul n'a pas de signe « égal ». {a('إِنّ فِى ذَٰلِك لَـَٔايَٰت لِقَوْم يَعْقِلُون')} est une <b>formule</b> : des mots fixes, et des places. L'équation apparaît quand plusieurs segments ont la même formule. Chacun en est alors une <b>solution</b> :</p>
<p style='text-align:center'><span class='ar' style='font-size:25px'>{ecrite}</span></p>
<div class='wrap'><table><tr>{tete}<th class='n'>verset</th></tr>{sol}</table></div>
<p>C'est là que votre idée est la plus forte. Mais elle ne couvre pas tout : {nb(f['huruf']['paires'])} paires sur {nb(s['paires'])} ont la même formule des deux côtés ({_pc(f['huruf']['paires'], s['paires'])}).
Les autres sont deux formules voisines : un mot fixe de plus, une place de plus. L'équation est donc un très bon outil pour lire une famille ; elle ne peut pas remplacer la définition de la paire.</p>

<h3>Ce qui tient : les mots fixes changent peu</h3>
<p>Les mêmes {nb(tous)} changements, rangés selon l'endroit où ils tombent :</p>
{_tab(["", "fois", "part"], [
    ["dans ce qui varie (X, Y…)", nb(ou["varie"]), _pc(ou["varie"], tous)],
    [f"dans un mot fixe, mais à son bord seulement ({a('عَلَيهم')} / {a('عَلَيكُم')})", nb(ou["bord"]), _pc(ou["bord"], tous)],
    [f"un mot fixe remplacé par un autre ({a('مَا')} / {a('مَن')})", nb(ou["fixe"]), _pc(ou["fixe"], tous)],
    ["un mot fixe en face d'un mot qui varie", nb(ou["melange"]), _pc(ou["melange"], tous)]])}
<p class='small'>Mots fixes : ceux qui n'ont pas de racine, sauf les noms propres ; ils font {100 * s['part_fixe']:.0f} % des mots des segments. Seuls sont comptés les mots mis face à face ; un mot ajouté ou retiré n'y est pas.</p>

<h3>Ce qui ne tient pas</h3>
<ul>
<li><b>X est trop gros.</b> X prend tous les mots qui se suivent entre deux <bdi>حروف</bdi>. {_pc(sum(v for k, v in s['longueur_x'].items() if int(k) >= 3), nx)} des X ont trois mots ou plus : ce qui s'y passe ne se voit plus.</li>
<li><b>Des mots de charpente sont dans X.</b> La page ne fixe que les <bdi>حروف</bdi> ; {a('ٱلَّذِين')}, {a('مَن')}, {a('إِذَا')}, {a('ذَٰلِك')} sont comptés comme ce qui varie. La page « Les moules », elle, les tient pour fixes : l'étude a aujourd'hui <b>deux définitions du moule</b>.</li>
<li><b>Les lettres collées ne se voient pas.</b> {a('مِن')} est fixe parce qu'il s'écrit seul ; {a('بِـ')} et {a('لِـ')} disparaissent dans X parce qu'ils sont collés. C'est ici que la composition des mots sert au segment.</li>
<li><b>La même formule ne suffit pas à faire un <bdi>متشابه</bdi>.</b> {a('و X')} est la formule de {nb(next(v for k, v in f['huruf']['fortes'] if k == 'و ' + TROU))} textes : elle ne dit presque rien d'eux.</li>
</ul>
<p>Trois façons de choisir ce qui est fixe, sur les {nb(s['textes'])} segments différents :</p>
{_tab(["ce qui est fixe", "formules", "formules de plusieurs textes", "textes sans rien de fixe", "paires de même formule"], [
    [t, nb(f[k]["formules"]), nb(f[k]["partagees"]), nb(f[k]["sans_fixe"]), nb(f[k]["paires"])] for k, t in (
        ("huruf", "les <bdi>حروف</bdi> (aujourd'hui)"), ("sans_racine", "tous les mots sans racine (comme « Les moules »)"), ("collees", "les mêmes, et les lettres collées"))])}
<p>Plus la formule est fine, moins elle réunit de textes, mais plus elle dit quelque chose. <b>Je propose la troisième</b> : elle donne l'équation du haut, et une seule définition du moule dans toute l'étude.</p>

<h2>5. Ce que cela change pour l'analyse</h2>
<ul>
<li><b>Dire où tombe chaque changement</b> : dans le fixe, au bord d'un mot fixe, ou dans X. C'est une lecture de plus pour la typologie, sans nouvelle catégorie de paires.</li>
<li><b>L'équation devient le titre d'une famille</b>, quand ses textes ont la même formule, et la table des solutions la résume, comme ci-dessus.</li>
<li><b>Le pont avec les racines</b> : toutes les valeurs d'un même X sont des racines que le Coran met à la même place ({a('يَعْقِلُون')}, {a('يَتَفَكَّرُون')}, {a('يَسْمَعُون')}).</li>
</ul>
<p class='small'>Table : <code>tables/revue_mot_segment.json</code>. Pages revues : <a href='composition.html'>Composition des mots</a>, <a href='segment_seul.html'>Le segment seul</a>, <a href='moules.html'>Les moules</a>, <a href='typologie_mots.html'>Typologie des mots</a>.</p>"""
    return page("Revue : le mot et le segment", corps)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    s = mesurer()
    (SORTIES / "tables" / "revue_mot_segment.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "revue_mot_segment.html").write_text(page_revue(s), encoding="utf-8")
    print({k: v for k, v in s.items() if k not in ("equation",)})


if __name__ == "__main__":
    main()
