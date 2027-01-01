"""M-111 : le segment seul, écrit comme une formule (réflexion de l'auteur : l'« x qui se répète dans une équation »,
M-68 (5) ; décisions M-110, M-111). Description, sans comparaison.

- **ce qui est fixe** (M-152, `fixe` : une seule définition avec « Les moules ») : les mots sans racine, sauf les noms propres, et les lettres
  collées avant un mot plein (بِـ, لِـ, فَـ…) ; **termes** : les mots pleins. Avant M-152, seuls les حروف étaient fixes ;
- **le moule** : ce qui est fixe, dans l'ordre, chaque suite de termes consécutifs écrite ▢ : `إِنّ فِى ذَٰلِك لَـ ▢ لِـ ▢` ;
- **l'équation** (M-152) : un moule que plusieurs segments ont ; ses solutions : ce que chaque segment met à la place de chaque ▢ ;
- **ce qui revient tel quel** : les unités répétées du texte (méthode M-71 : les plus longues d'abord, sans chevauchement ; suite
  de 2 mots ou plus, ou mot seul, jamais la واو seule) qui contiennent au moins un terme ; **au contact** (deux places qui se
  touchent) ou **à distance** ;
- **le moule répété** : les unités répétées faites seulement de mots fixes (`و لَا … و لَا`) ;
- **la formule** (M-148) : ce qui est fixe est écrit en toutes lettres (mots fixes, lettres fixes, ce qui revient tel quel) ; ce qui **varie** est une
  lettre, X, Y, Z…, une par suite de termes : `X مَا فِى Y و مَا فِى Z`. Un mot dont la racine revient sous une autre forme est à part ; il reprend
  la même lettre, avec un signe : X, X′ (lecture (a + c), M-114). `formule_a` : la même, sans les racines.

Avant M-148, X marquait ce qui revient tel quel, donc ce qui ne change pas : l'auteur a relevé l'erreur.

`python -m etude.segment_seul` : `tables/segment_seul_<d>.csv`, `tables/segment_seul.json`, page `segment_seul.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import composition as CO
from . import fixe as FX
from . import variables as VA
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER

GRAINE = 111
POIDS_MIN = 3                                         # M-152 : une équation se lit sur la page si son moule a trois éléments fixes ou plus (la واو à part)
AUTRES_MAX = 12
LETTRES = VA.LETTRES
SIGNES = ("", "′", "″", "‴")
TROU = FX.TROU
EXEMPLES = (("6:12", "لمن"), ("64:1", "يسبح"), ("16:35", "دونه"))      # les exemples de l'auteur (M-68, M-71)


def lettre(n: int, forme: int = 0) -> str:
    """X, Y, Z… puis X2, Y2… ; `forme` : la même racine sous une autre forme (X′)."""
    tour = n // len(LETTRES)
    return LETTRES[n % len(LETTRES)] + (str(tour + 1) if tour else "") + (SIGNES[forme] if forme < len(SIGNES) else f"({forme})")


def formule(forms: list[str], fixe: list[bool], racine: dict[int, str], colles: list[str] | None = None) -> tuple[str, dict[int, str], dict[str, str]]:
    """(la formule, la lettre de chaque mot qui varie, la lettre de chaque racine qui revient). `colles` : les lettres fixes de chaque mot."""
    out, de, par_rac, vues, n, prec = [], {}, {}, collections.defaultdict(list), 0, None
    for k, w in enumerate(forms):
        r = racine.get(k)
        if colles and colles[k] and not fixe[k]:
            out.append(FX.ecrire(colles[k]))
            w, prec = FX.reste(w, colles[k]), None
        if fixe[k]:
            out.append(w)
            prec = None
        elif r:
            if r not in par_rac:
                par_rac[r], n = n, n + 1
            if w not in vues[r]:
                vues[r].append(w)
            de[k] = lettre(par_rac[r], vues[r].index(w))
            out.append(de[k])
            prec = None
        else:
            if prec is None:
                prec, n = lettre(n), n + 1
                out.append(prec)
            de[k] = prec
    return " ".join(out), de, {r: lettre(i) for r, i in par_rac.items()}


def lettres_fixes(els, h: list[bool], coupe: dict) -> list[str]:
    """Les lettres fixes collées avant chaque mot plein (rien pour un mot fixe : il l'est déjà tout entier)."""
    return ["" if f or e.ref not in coupe else FX.lettres(coupe[e.ref]["avant"]) for e, f in zip(els, h)]


def valeurs(els, h: list[bool], colles: list[str]) -> list[str]:
    """Ce que le texte met à la place de chaque ▢ de son moule, dans l'ordre."""
    out, suite = [], False
    for e, f, c in zip(els, h, colles):
        if f:
            suite = False
            continue
        w = FX.reste(e.form, c)
        if suite and not c:
            out[-1] += " " + w
        else:
            out.append(w)
        suite = True
    return out


def lire(els, h: list[bool], colles: list[str] | None = None) -> dict:
    """La formule d'un texte : moule, ce qui revient tel quel, moule répété, racines qui reviennent, contact. `h` : les mots fixes."""
    colles = colles or [""] * len(els)
    forms = [e.form for e in els]
    units = VA.unites(forms, [e.root is not None for e in els], "c")
    xs, moules = [], []
    for u, pos in units:
        places = [k for p in pos for k in range(p, p + len(u))]
        (moules if all(h[k] for k in places) else xs).append((u, pos))
    xs.sort(key=lambda t: t[1][0])
    dans_x = {}
    for n, (u, pos) in enumerate(xs):
        for p in pos:
            for k in range(p, p + len(u)):
                dans_x[k] = (n, k == p)
    contact = [any(b == a + len(u) for a, b in zip(pos, pos[1:])) for u, pos in xs]
    par_racine = collections.defaultdict(list)
    for k, e in enumerate(els):
        if not h[k] and k not in dans_x and e.root:
            par_racine[e.root].append(k)
    racines = {r: ks for r, ks in par_racine.items() if len(ks) >= 2 and len({forms[k] for k in ks}) >= 2}
    dans_r = {k: r for r, ks in racines.items() for k in ks}
    moule, prec = [], None
    for k in range(len(els)):
        if h[k]:
            moule.append(forms[k])
        elif colles[k]:
            moule += [FX.ecrire(colles[k]), TROU]
        elif prec != TROU:
            moule.append(TROU)
        prec = moule[-1] if moule else None
    dans_m = {k for u, pos in moules for p in pos for k in range(p, p + len(u))}

    fixe = [h[k] or k in dans_x for k in range(len(els))]
    fac, de, lr = formule(forms, fixe, dans_r, colles)
    return {"moule": " ".join(moule), "revient": [(" ".join(u), len(pos)) for u, pos in xs], "contact": contact,
            "moule_repete": [(" ".join(u), len(pos)) for u, pos in moules], "racines": {r: len(ks) for r, ks in racines.items()},
            "formule_a": formule(forms, fixe, {}, colles)[0], "formule_ac": fac, "lettre_racine": lr, "valeurs": valeurs(els, h, colles), "_c": colles, "_l": de, "_x": dans_x, "_r": dans_r, "_m": dans_m}


def html(els, h: list[bool], f: dict) -> str:
    """Le texte, mot par mot : ce qui est fixe en couleur (mots, lettres collées) ; ce qui varie porte sa lettre ; ce qui revient tel quel encadré ;
    racine qui revient soulignée ; moule répété en pointillé."""
    out = []
    for k, e in enumerate(els):
        c = f["_c"][k]
        w = f"<span class='kc'>{E(c)}</span>{E(FX.reste(e.form, c))}" if c and FX.reste(e.form, c) != e.form else E(e.form)
        cls, tt = [], []
        if h[k]:
            cls.append("kc")
        if k in f["_m"]:
            cls.append("km")
            tt.append("moule répété")
        if k in f["_x"]:
            n = f["_x"][k][0]
            cls.append(f"kx kx{n % 4}")
            tt.append("revient tel quel : fixe")
        elif k in f["_l"]:
            tt.append(f"varie : {f['_l'][k]}")
            if k in f["_r"]:
                cls.append("kr")
                tt.append(f"racine {f['_r'][k]} qui revient")
            if k in f["_r"] or f["_l"].get(k - 1) != f["_l"][k]:
                w = f"<sup class='kl' dir='ltr'>{f['_l'][k]}</sup>{w}"
        a = f" class='{' '.join(cls)}'" if cls else ""
        t = f" title='{E(' · '.join(tt))}'" if tt else ""
        out.append(f"<span{a}{t}>{w}</span>")
    return " ".join(out)


def lire_tous(r, coupe: dict) -> list[tuple]:
    """[(texte, ses mots fixes, sa lecture)]."""
    out = []
    for t in r.textes:
        h = FX.drapeaux(t.seg.els)
        out.append((t, h, lire(t.seg.els, h, lettres_fixes(t.seg.els, h, coupe))))
    return out


def equations(lus: list[tuple]) -> dict[str, list[tuple]]:
    """{moule : ses segments}, pour les moules de deux segments ou plus."""
    g = collections.defaultdict(list)
    for x in lus:
        g[x[2]["moule"]].append(x)
    return {m: v for m, v in g.items() if len(v) >= 2}


def poids(moule: str) -> int:
    """Le nombre d'éléments fixes d'un moule, la واو seule ne comptant pas."""
    return sum(w not in (TROU, "و") for w in moule.split(" "))


def mesurer(lus: list[tuple]) -> tuple[dict, list]:
    c = collections.Counter()
    moules = collections.Counter()
    ex_moule = {}
    lignes = []
    eq = equations(lus)
    for t, h, f in lus:
        els = t.seg.els
        c["textes"] += 1
        c["mots"] += len(els)
        c["constantes"] += sum(h)
        c["lettres_fixes"] += sum(bool(x) for x in f["_c"])
        c["avec_repete"] += bool(f["revient"])
        c["repete_contact"] += any(f["contact"])
        c["avec_racine"] += bool(f["racines"])
        c["racine_seule"] += bool(f["racines"]) and not f["revient"]
        c["moule_repete"] += bool(f["moule_repete"])
        c["sans_constante"] += f["moule"] == TROU
        c["dans_une_equation"] += f["moule"] in eq
        moules[f["moule"]] += 1
        ex_moule.setdefault(f["moule"], " ".join(t.forms))
        lignes.append({"texte": " ".join(t.forms), "refs": " ".join(t.refs), "moule": f["moule"],
                       "formule_a": f["formule_a"], "formule_ac": f["formule_ac"], "valeurs": " | ".join(f["valeurs"]),
                       "meme_moule": " ".join(x[0].refs[0] for x in eq.get(f["moule"], []) if x[0] is not t),
                       "revient": " | ".join(f"{u} ({k})" for u, k in f["revient"]),
                       "contact": " ".join("oui" if x else "non" for x in f["contact"]),
                       "moule_repete": " | ".join(f"{u} ({k})" for u, k in f["moule_repete"]),
                       "racines": " | ".join(f"{r_} ({k})" for r_, k in f["racines"].items())})
    c["moules_differents"] = len(moules)
    c["moules_partages"] = sum(1 for n in moules.values() if n >= 2)
    c["equations_lisibles"] = sum(poids(mo) >= POIDS_MIN for mo in eq)
    m = dict(c)
    m["top_moules"] = [(mo, n, ex_moule[mo]) for mo, n in moules.most_common(30)]
    m["repetes_frequents"] = collections.Counter(y.rsplit(" (", 1)[0] for x in lignes for y in x["revient"].split(" | ")
                                                 if y).most_common(25)
    m["mr_frequents"] = collections.Counter(y.rsplit(" (", 1)[0] for x in lignes for y in x["moule_repete"].split(" | ")
                                            if y).most_common(15)
    return m, lignes


def de_droite_a_gauche(formule: str) -> str:
    """La formule à l'écran, dans le sens de l'arabe : X à droite, comme le premier mot du texte. Un seul bloc `<bdi>` : sans
    lui, `pages.isoler` coupe l'arabe en morceaux et le navigateur range tout de gauche à droite. La marque U+200E garde le
    signe ′ contre sa lettre ; U+200F, après chaque lettre, garde le sens quand deux lettres se suivent."""
    return "<bdi class='ar-i' dir='rtl'>" + " ".join(u + ("\u200e" if u[-1] in SIGNES[1:] else "") + "\u200f" if u[0].isascii() and u[0].isalpha() else E(u)
                                                      for u in formule.split(" ")) + "</bdi>"


def table_solutions(moule: str, v: list[tuple], moi=None) -> str:
    """Les solutions d'une équation : une ligne par segment, une colonne par ▢, de droite à gauche."""
    n = moule.split(" ").count(TROU)
    tete = "".join(f"<th>{lettre(k)}</th>" for k in range(n))
    lig = "".join(f"<tr{' class=moi' if t is moi else ''}>" + "".join(f"<td class='ar-i'>{E(x)}</td>" for x in f["valeurs"])
                  + f"<td class='n' dir='ltr'>{E(t.refs[0])}{f' +{len(t.refs) - 1}' if len(t.refs) > 1 else ''}</td></tr>" for t, _, f in v)
    return f"<div class='wrap'><table class='sol' dir='rtl'><tr>{tete}<th class='n'>verset</th></tr>{lig}</table></div>"


def ecrire_moule(moule: str) -> str:
    """Le moule avec une lettre à chaque ▢ : X, Y, Z."""
    out, n = [], 0
    for w in moule.split(" "):
        out.append(lettre(n) if w == TROU else w)
        n += w == TROU
    return de_droite_a_gauche(" ".join(out))


def _fiche(t, h, f, eq: dict) -> str:
    leg = " ; ".join(f"<span class='ar-i'>{E(u)}</span> ({k} fois{', au contact' if f['contact'][n] else ''})"
                     for n, (u, k) in enumerate(f["revient"]))
    rac = " ; ".join(f"<b>{f['lettre_racine'][r]}</b> : racine <span class='ar-i'>{E(r)}</span> ({k} fois)" for r, k in f["racines"].items())
    mr = " ; ".join(f"<span class='ar-i'>{E(u)}</span> ({k} fois)" for u, k in f["moule_repete"])
    det = "<br>".join(x for x in (f"revient tel quel : {leg}" if leg else "", f"racine qui revient : {rac}" if rac else "",
                                  f"moule répété : {mr}" if mr else "") if x)
    v = eq.get(f["moule"], [])
    autres = (f"<details class='small'><summary>{nb(len(v) - 1)} autre{'s' if len(v) > 2 else ''} segment{'s' if len(v) > 2 else ''} de même moule</summary>"
              f"{table_solutions(f['moule'], sorted(v, key=lambda x: x[0] is not t)[:AUTRES_MAX], t)}{'<p>…</p>' if len(v) > AUTRES_MAX else ''}</details>" if v
              else "<div class='pm'>aucun autre segment n'a ce moule</div>")
    return (f"<div class='sg'><div class='ar'>{html(t.seg.els, h, f)}</div>"
            f"<div class='fo'>moule : <span class='ar-i' dir='rtl'>{E(f['moule'])}</span></div>"
            f"<div class='fo'>formule : {de_droite_a_gauche(f['formule_ac'])}</div>"
            + f"<div class='pm'>{E(' '.join(t.refs[:6]))}{' …' if len(t.refs) > 6 else ''}"
            + (f"<br>{det}" if det else "") + f"</div>{autres}</div>")


def exemples(lus: list[tuple]) -> dict:
    from . import text as T
    rnd = random.Random(GRAINE)
    eq = equations(lus)
    auteur = []
    for ref, mot in EXEMPLES:
        for t, h, f in lus:
            if ref in t.refs and any(mot in T.skeleton(w) for w in t.forms):
                auteur.append(_fiche(t, h, f, eq))
                break
    tire = lambda cond, n: [_fiche(*x, eq) for x in rnd.sample([x for x in lus if cond(x[2])], n)]  # noqa: E731
    return {"auteur": auteur, "revient": tire(lambda f: f["revient"], 8), "racine": tire(lambda f: f["racines"] and not f["revient"], 4),
            "moule": tire(lambda f: f["moule_repete"], 4),
            "equations": sorted(((m, v) for m, v in eq.items() if poids(m) >= POIDS_MIN), key=lambda x: (-len(x[1]), -poids(x[0]), x[0]))}


def page_segment(m: dict, ex: dict) -> str:
    s, v = m["souple"], m["aya"]

    def pc(a, b):
        return f"{100 * a / b:.1f} %" if b else "–"
    for x in (s, v):
        x["avec_retour"] = x["avec_repete"] + x["racine_seule"]
    sans = ("textes", "moules_differents", "moules_partages", "equations_lisibles")
    rows = (("textes (distincts)", "textes"), ("avec quelque chose qui revient (tel quel, ou une racine)", "avec_retour"),
            ("… avec des mots qui reviennent tels quels", "avec_repete"), ("… … dont au contact", "repete_contact"),
            ("… avec une racine qui revient sous une autre forme", "avec_racine"),
            ("… … et rien qui revienne tel quel", "racine_seule"), ("avec un moule répété", "moule_repete"),
            ("sans rien de fixe", "sans_constante"), ("moules différents", "moules_differents"),
            ("moules de deux textes ou plus : des équations", "moules_partages"), ("textes qui sont dans une équation", "dans_une_equation"))
    t = "".join(f"<tr><td>{E(n)}</td><td class='n'>{nb(s[k])}</td><td class='n'>{pc(s[k], s['textes']) if k not in sans else ''}</td>"
                f"<td class='n'>{nb(v[k])}</td><td class='n'>{pc(v[k], v['textes']) if k not in sans else ''}</td></tr>"
                for n, k in rows)
    xf = " · ".join(f"<span class='ar-i'>{E(u)}</span> <span class='small'>{nb(n)}</span>" for u, n in s["repetes_frequents"])
    mf = " · ".join(f"<span class='ar-i'>{E(u)}</span> <span class='small'>{nb(n)}</span>" for u, n in s["mr_frequents"])
    e = ex["souple"]
    fiches = "".join(f"<details class='fiche' data-t='{E(mo)}'><summary><span class='ar' style='font-size:20px'>{ecrire_moule(mo)}</span> <span class='small'>— {nb(len(x))} segments</span></summary>"
                     f"<div class='corps'>{table_solutions(mo, x)}</div></details>" for mo, x in e["equations"])
    forte = s["top_moules"][0]
    corps = f"""
<style>.sg{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.sg .ar{{font-size:22px;line-height:2.1}}
.fo{{font-size:14px;color:var(--ink);margin:2px 0}}.fo .ar-i{{unicode-bidi:isolate;font-size:18px}}.pm{{font-size:12px;color:var(--ink2)}}
.kc{{color:var(--s2);font-weight:600}}.km{{text-decoration:underline dotted var(--s2);text-underline-offset:8px}}
.kx{{border-radius:4px;padding:0 3px}}.kx0{{background:color-mix(in srgb,var(--s1) 22%,transparent)}}
.kx1{{background:color-mix(in srgb,var(--s3) 26%,transparent)}}.kx2{{background:color-mix(in srgb,var(--s4) 22%,transparent)}}
.kx3{{background:color-mix(in srgb,var(--s2) 18%,transparent)}}.kl{{font-family:'Segoe UI',sans-serif;font-size:11px;color:var(--ink);margin-inline-end:2px}}
.kr{{border-bottom:2px solid var(--s4);cursor:help}}table.sol td.ar-i{{font-size:18px}}table.sol th{{text-align:right}}tr.moi td{{background:color-mix(in srgb,var(--s1) 12%,transparent)}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Le segment seul</h1>
<p>Votre réflexion (M-68 (5), M-110, M-111) : le segment, unité de l'étude, regardé <b>seul</b>, avant toute comparaison, et écrit comme une formule.</p>
<ul>
<li><b>Ce qui est fixe</b> (<span class='kc'>en couleur</span>) : les mots sans racine, sauf les noms propres (<bdi class='ar-i'>مِن</bdi>, <bdi class='ar-i'>ٱلَّذِين</bdi>, <bdi class='ar-i'>ذَٰلِك</bdi>), et les
lettres collées avant un mot plein (<bdi class='ar-i'>بِـ</bdi>, <bdi class='ar-i'>لِـ</bdi>, <bdi class='ar-i'>فَـ</bdi>). C'est la même définition que dans « <a href='moules.html'>Les moules</a> » (M-152).</li>
<li><b>Le moule</b> : ce qui est fixe, dans l'ordre ; {E(TROU)}‏ est la place des mots pleins.</li>
<li><b>La formule</b> : le moule, et ce qui revient dans ce segment. Une lettre (<b>X</b>, <b>Y</b>, <b>Z</b>…) est ce qui <b>varie</b>. Un mot qui <b>revient tel quel</b> (<span class='kx kx0'>encadré</span>) est écrit en
toutes lettres. Un mot dont la <b>racine revient sous une autre forme</b> (<span class='kr'>souligné</span>) garde sa lettre, avec un signe : X, X′ (M-114). Le <b>moule répété</b> est fait seulement de mots fixes (<span class='km'>pointillé</span>).</li>
<li><b>L'équation</b> : un moule que plusieurs segments ont. Ses <b>solutions</b> sont ce que chaque segment met à la place de X, Y, Z (M-151 (3)).</li>
</ul>
<p>Description seulement : la formule dit la forme, jamais le sens.</p>
<h2>1. Les segments en chiffres</h2>
<div class='wrap'><table><tr><th></th><th class='n'>segments</th><th class='n'>part</th><th class='n'>versets</th><th class='n'>part</th></tr>{t}</table></div>
<p>Ce qui revient le plus souvent tel quel (segments, nombre de textes) : {xf}.</p>
<p>Les moules répétés les plus fréquents : {mf}.</p>
<h2>2. Vos exemples</h2>
<div class='cote'>{''.join(e['auteur'])}</div>
<h2 id='equations'>3. Les équations : un moule, plusieurs segments</h2>
<p>{nb(s['moules_partages'])} moules sont partagés. Beaucoup ne disent presque rien : {de_droite_a_gauche(" ".join("X" if w == TROU else w for w in forte[0].split(" ")))} est celui de {nb(forte[1])} segments. Voici les {nb(len(e['equations']))} qui ont
<b>au moins {POIDS_MIN} éléments fixes</b> (la <bdi class='ar-i'>و</bdi> seule ne compte pas), les plus répandus d'abord. Un même moule ne suffit pas à faire un <bdi>متشابه</bdi> : les mots pleins peuvent être tout autres.</p>
<p><input id='q' placeholder='chercher un mot fixe' dir='rtl'> <span id='nq' class='small'></span></p>
{fiches}
<h2>4. Exemples tirés au sort (graine {GRAINE})</h2>
<h3>Avec des mots qui reviennent tels quels</h3><div class='cote'>{''.join(e['revient'])}</div>
<h3>Avec seulement une racine qui revient sous une autre forme</h3><div class='cote'>{''.join(e['racine'])}</div>
<h3>Avec un moule répété</h3><div class='cote'>{''.join(e['moule'])}</div>
<p class='small'>Tables : <code>tables/segment_seul_souple.csv</code>, <code>segment_seul_aya.csv</code> (texte, références, moule, valeurs de chaque place, autres textes de même moule,
formule (a + c), et la lecture (a) seule, ce qui revient tel quel, contact, moule répété, racines), <code>tables/segment_seul.json</code>.</p>
{CHERCHER}"""
    return page("Le segment seul", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    m, ex, coupe = {}, {}, CO.unites_coupees()
    for d in params["decoupages"]:
        lus = lire_tous(R.recenser(units, d, params), coupe)
        m[d], lignes = mesurer(lus)
        ex[d] = exemples(lus) if d == "souple" else {}
        with open(SORTIES / "tables" / f"segment_seul_{d}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)
        print(d, {k: v for k, v in m[d].items() if not isinstance(v, list)}, round(time.time() - t0), flush=True)
    (SORTIES / "tables" / "segment_seul.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "segment_seul.html").write_text(page_segment(m, ex), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
