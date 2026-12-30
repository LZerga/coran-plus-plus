"""Moteur 2 des حروف (M-108 (6), M-122) : dans les paires du registre seulement, ce que devient chaque حرف.

Pour chaque paire, chaque حرف de chaque texte reçoit :
- sa **sorte** : commun (ancré, règle B) ; partagé sans ancre ; aligné à un mot d'une autre forme ; remplacé ; en plus ;
  aligné au même mot écrit qui n'est pas un حرف (مَا حرف / مَا اسم) ;
- son **pont** vers la vue des mots : le mot plein qu'il touche (le suivant dans son texte, sinon le précédent), et ce
  que ce mot est dans la vue des mots (commun, ou une différence).
Les lettres collées devant la base (case « avant » de M-99) sont relevées à part : couples alignés de même base dont seule
la case avant change.

Tout est compté deux fois (M-121) : en **paires**, et en **endroits**, les places différentes du Coran, lues dans
l'inventaire. Les structures de حروف (M-113) ne sont pas des paires : elles ont leur page. Le حرف en lui-même, sur tout le
Coran : moteur 1, `huruf_coran`.

`python -m etude.vue_huruf` : `tables/vue_huruf_souple.csv` (un حرف par ligne, avec son pont), `tables/huruf_paires.csv`
(les face-à-face), `tables/vue_huruf.json`, page `vue_huruf.html`."""

from __future__ import annotations

import collections
import csv
import json
import sys
import time
from dataclasses import dataclass, field

from . import couleurs as CL
from . import description as DS
from . import huruf as HU
from . import inventaire as IN
from . import pairs as P
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, nb, page
from .pages_ensembles import CHERCHER, STYLE, _ar, _pc

SORTES = ("commun (ancré)", "partagé sans ancre", "aligné, autre forme", "remplacé", "en plus", "même écriture, pas un حرف en face")
PONTS = ("touche un mot commun", "touche un mot qui diffère", "sans mot plein")
N_FACES, N_EX = 15, 2


def pont(els, h: list[bool], i: int, commun: set[int]) -> tuple[int | None, str]:
    """Le mot plein que touche le حرف i : le suivant dans son texte, sinon le précédent ; et sa place dans la vue des mots."""
    for rng in (range(i + 1, len(els)), range(i - 1, -1, -1)):
        for k in rng:
            if not h[k]:
                return k, PONTS[0] if k in commun else PONTS[1]
    return None, PONTS[2]


def lire_paire(A, B, res: P.PairResult, ha, hb, coupe: dict):
    """(sorte de chaque حرف de A et de B, opérations du catalogue)."""
    m = res.matches
    inv = {j: (i, c) for i, (j, c) in m.items()}
    ca, cb = HU.ancres(A, B, res, ha, hb)
    rempl_a = {o.a[0]: o.b[0] for o in res.ops if o.kind == "O2" and o.code == 4}
    rempl_b = {v: k for k, v in rempl_a.items()}
    commun_a = {i for i, (j, _) in m.items() if not ha[i] and not hb[j]}
    commun_b = {j for i, (j, _) in m.items() if not ha[i] and not hb[j]}

    def sorte(k, h_moi, h_lui, anc, al, rempl):
        if k in anc:
            return SORTES[0]
        if k in al:
            l, c = al[k][0], al[k][1]
            return SORTES[2] if c != 0 else SORTES[1] if h_lui[l] else SORTES[5]      # مَا حرف / مَا اسم : SORTES[5]
        return SORTES[3] if k in rempl else SORTES[4]
    sa = {i: sorte(i, ha, hb, ca, m, rempl_a) for i in range(len(A)) if ha[i]}
    sb = {j: sorte(j, hb, ha, cb, inv, rempl_b) for j in range(len(B)) if hb[j]}
    cat = []
    for i, j in rempl_a.items():
        if ha[i] or hb[j]:
            cat.append(("remplacement", f"{A[i].form} / {B[j].form}", (i,), (j,)))
    for i, (j, c) in m.items():
        if c != 0 and ha[i] and hb[j]:
            cat.append(("remplacement", f"{A[i].form} / {B[j].form}", (i,), (j,)))
        if c in (1, 2) and not ha[i] and not hb[j]:
            x, y = coupe.get(A[i].ref), coupe.get(B[j].ref)
            if x and y and x["base"] == y["base"] and x["avant"] != y["avant"] and x["apres"] == y["apres"]:
                cat.append(("collé", f"{x['avant'] or '∅'} / {y['avant'] or '∅'}", (i,), (j,)))
    for o in res.ops:
        if o.kind == "O1":
            h, els = (ha, A) if o.a else (hb, B)
            pos = o.a or o.b
            if all(h[k] for k in pos):
                cat.append(("ajout", " ".join(els[k].form for k in pos), o.a, o.b))
    return sa, sb, commun_a, commun_b, cat


@dataclass
class Compte:
    paires: set = field(default_factory=set)
    endroits: set = field(default_factory=set)
    vue: tuple | None = None                           # (ligne de la description, places dans A, places dans B)

    def ajouter(self, x: dict, lieux: set[str], pa=(), pb=()) -> None:
        self.paires.add(x["id"])
        self.endroits |= lieux
        self.vue = self.vue or (x, tuple(pa), tuple(pb))


@dataclass
class HarfP:
    base: str
    formes: collections.Counter = field(default_factory=collections.Counter)      # par endroits
    presente: set = field(default_factory=set)
    sortes: dict = field(default_factory=lambda: {s: Compte() for s in SORTES})
    faces: dict = field(default_factory=lambda: collections.defaultdict(Compte))
    ajouts: dict = field(default_factory=lambda: collections.defaultdict(Compte))


def mesurer(lignes: list[dict], textes: dict[str, list], els: dict[str, list], base_de: dict[str, str], alignement: str,
            chemin=None) -> tuple[dict[str, HarfP], dict]:
    """(base -> le حرف dans les paires, le reste). `textes` : `inventaire.textes` ; `els` : les mots d'un texte, avec leur
    annotation ; `base_de` : référence d'un حرف -> sa base."""
    _, coupe = HU.contexte()
    hs: dict[str, HarfP] = {}
    colles = collections.defaultdict(Compte)
    faces, ajouts = collections.defaultdict(Compte), collections.defaultdict(Compte)
    ponts, sortes, gris = collections.Counter(), collections.Counter(), 0
    ecrit = []
    autrement: set[str] = set()                        # même texte, mais l'annotation n'y dit pas حرف (ou l'inverse) : pas compté

    def lieux(occ, h, places) -> set[str]:
        out = set()
        for o in occ:
            for k in places:
                (out if (o[k][0] in base_de) == h[k] else autrement).add(o[k][0])
        return out
    for x in lignes:
        ta, tb = x["texte_a"], x["texte_b"]
        A, B, oa, ob = els[ta], els[tb], textes[ta], textes[tb]
        gris += sum(t == "h" for c in CL.lire(x["couleurs"]) for t in c)
        ha, hb = HU.drapeaux(A), HU.drapeaux(B)
        sa, sb, coa, cob, ops = lire_paire(A, B, P.compare(A, B, choix=alignement), ha, hb, coupe)
        for cote, X, h, s, co, occ in (("a", A, ha, sa, coa, oa), ("b", B, hb, sb, cob, ob)):
            for k, so in sorted(s.items()):
                q, pn = pont(X, h, k, co)
                ici = lieux(occ, h, (k,))
                H = hs.setdefault(base_de[X[k].ref], HarfP(base_de[X[k].ref]))
                H.presente |= ici
                H.sortes[so].ajouter(x, ici, *(((k,), ()) if cote == "a" else ((), (k,))))
                sortes[so] += 1
                ponts[(so, pn)] += 1
                ecrit.append([x["id"], cote, X[k].ref, X[k].form, so, X[q].ref if q is not None else "",
                              X[q].form if q is not None else "", pn])
        for kind, cle, pa, pb in ops:
            la, lb = lieux(oa, ha, pa), lieux(ob, hb, pb)
            if kind == "collé":
                u, v = _lettres(cle).split(" / ")              # ٱلْ et ٱل (devant un حرف شمسي) : le même article
                if u == v:
                    continue
                colles[" / ".join(sorted((u, v)))].ajouter(x, la | lb, pa, pb)
            elif kind == "remplacement":
                i, j = pa[0], pb[0]
                f = tuple(sorted((A[i].form, B[j].form)))
                faces[f].ajouter(x, la | lb, pa, pb)
                for b_ in {base_de[X[k].ref] for X, k, h in ((A, i, ha), (B, j, hb)) if h[k]}:
                    hs[b_].faces[f].ajouter(x, la | lb, pa, pb)
            else:
                X, pos = (A, pa) if pa else (B, pb)
                ajouts[cle].ajouter(x, la | lb, pa, pb)
                for b_ in {base_de[X[k].ref] for k in pos}:
                    hs[b_].ajouts[cle].ajouter(x, la | lb, pa, pb)
    if chemin:
        with open(chemin, "w", encoding="utf-8-sig", newline="") as g:
            w = csv.writer(g)
            w.writerow(["paire", "cote", "ref", "forme", "sorte", "pont_ref", "pont_forme", "pont"])
            w.writerows(ecrit)
    return hs, {"sortes": sortes, "ponts": ponts, "colles": colles, "faces": faces, "ajouts": ajouts, "gris": gris,
                "autrement": sorted(autrement)}


def controler(hs: dict[str, HarfP], m: dict, inv) -> None:
    """Bloquant : chaque endroit est un حرف de cette base dans l'inventaire ; autant de حروف non communs que de mots en gris
    pointillé dans le registre."""
    ici = {r: b for r, b, s in zip(inv["ref"], inv["base"], inv["sorte"]) if s == "harf"}
    for b, H in hs.items():
        if any(ici.get(e) != b for e in H.presente):
            raise ValueError(f"vue_huruf : un endroit de {b} n'est pas ce حرف dans l'inventaire")
    libres = sum(n for s, n in m["sortes"].items() if s != SORTES[0])
    if libres != m["gris"]:
        raise ValueError(f"vue_huruf : {libres} حروف non communs, {m['gris']} en gris dans le registre")


def _tri(d: dict, n: int | None = None) -> list:
    return sorted(d.items(), key=lambda t: (-len(t[1].endroits), -len(t[1].paires), str(t[0])))[:n]


def _marques(texte: str, places) -> str:
    return " ".join(f"<b class='hr'>{E(w)}</b>" if i in places else E(w) for i, w in enumerate(texte.split()))


def _ex(c: Compte) -> str:
    x, pa, pb = c.vue
    return (f"<div class='pr'><div class='ar'>{_marques(x['texte_a'], pa)}</div><div class='ar'>{_marques(x['texte_b'], pb)}</div>"
            f"<div class='small'>{E(x['refs_a'].split()[0])} / {E(x['refs_b'].split()[0])}</div></div>")


def _table(titre: str, lignes: list, nom) -> str:
    if not lignes:
        return ""
    return (f"<div class='wrap'><table><tr><th>{titre}</th><th class='n'>endroits</th><th class='n'>paires</th></tr>" + "".join(
        f"<tr><td class='ar'>{nom(k)}</td><td class='n'>{nb(len(c.endroits))}</td><td class='n'>{nb(len(c.paires))}</td></tr>"
        for k, c in lignes) + "</table></div>")


def _face(k) -> str:
    return f"{_ar(k[0], 18)} / {_ar(k[1], 18)}"


def fiche(H: HarfP, nom: str) -> str:
    fa, aj = _tri(H.faces, N_FACES), _tri(H.ajouts, 8)
    so = "".join(f"<tr><td>{EXPLIQUE[s]}</td><td class='n'>{nb(len(H.sortes[s].endroits))}</td><td class='n'>{nb(len(H.sortes[s].paires))}</td></tr>"
                 for s in SORTES if H.sortes[s].paires)
    ex = "".join(_ex(c) for _, c in (fa[:N_EX] + aj[:1]))
    plus = f"<p class='small'>… et {nb(len(H.faces) - N_FACES)} autres face-à-face (table <code>huruf_paires.csv</code>).</p>" if len(H.faces) > N_FACES else ""
    return f"""<details class='fiche' id='h-{E(H.base)}' data-t='{E(H.base + ' ' + ' '.join(H.formes))}'><summary>{_ar(nom, 20)}
<span class='small'> — {nb(len(H.presente))} endroits dans les paires ; {nb(len(H.faces))} face-à-face</span></summary><div class='corps'>
<p><a href='huruf_coran.html#h-{E(H.base)}'>Ce حرف dans tout le Coran</a>. Un même endroit peut être dans plusieurs lignes : il est commun
dans une paire, en plus dans une autre.</p>
<div class='wrap'><table><tr><th>ce qu'il est dans la paire</th><th class='n'>endroits</th><th class='n'>paires</th></tr>{so}</table></div>
{_table("en face de lui", fa, _face)}{plus}{_table("en plus d'un seul côté (la suite de حروف ajoutée)", aj, lambda k: _ar(k, 18))}{ex}</div></details>"""


EXPLIQUE = {SORTES[0]: "commun, avec le mot qu'il accompagne", SORTES[1]: "partagé, mais pas avec un mot commun",
            SORTES[2]: "en face d'une autre forme de même base", SORTES[3]: "remplacé par un autre mot", SORTES[4]: "en plus d'un seul côté",
            SORTES[5]: "en face du même mot écrit, qui n'est pas un حرف là (مَا)"}


def page_vue(hs: dict[str, HarfP], m: dict, noms: dict[str, str], n_paires: int) -> str:
    ordre = sorted(hs.values(), key=lambda H: (-len(H.presente), H.base))
    end = {s: set().union(*(H.sortes[s].endroits for H in hs.values())) for s in SORTES}
    so = "".join(f"<tr><td>{EXPLIQUE[s]}</td><td class='n'>{nb(len(end[s]))}</td><td class='n'>{nb(m['sortes'][s])}</td></tr>" for s in SORTES)
    po = "".join(f"<tr><td>{EXPLIQUE[s]}</td>" + "".join(f"<td class='n'>{nb(m['ponts'][(s, p)])}</td>" for p in PONTS) + "</tr>" for s in SORTES)
    corps = f"""{STYLE}<style>.hr{{background:var(--s2);color:#fff;border-radius:4px;padding:0 3px}}</style>
<h1>Les حروف dans les paires</h1>
<p>Cette page ne regarde que les {nb(n_paires)} paires de segments, celles du registre et celles qui se lisent ailleurs. Quand deux textes se ressemblent, un حرف peut rester,
changer, ou n'être que d'un côté. Pour un حرف pris en lui-même, dans tout le Coran : <a href='huruf_coran.html'>les حروف dans le
Coran</a>. Les textes qui n'ont <b>que</b> des حروف en commun ne sont pas des paires : <a href='structures_huruf.html'>structures de
حروف</a>. Rien n'est interprété : on relève et on compte.</p>
<p><b>Deux comptes</b> : les <b>paires</b>, où un passage répété pèse beaucoup ; les <b>endroits</b>, les places différentes du Coran.
Les listes sont rangées par endroits.</p>
<h2>1. Ce que deviennent les حروف</h2>
<div class='wrap'><table><tr><th>dans la paire, le حرف est</th><th class='n'>endroits</th><th class='n'>fois, dans toutes les paires</th></tr>{so}</table></div>
<p class='small'>Un même endroit peut être dans plusieurs lignes. Les حروف qui ne sont pas communs sont ceux que le registre met en
gris pointillé ({nb(m['gris'])} fois).{_note(m['autrement'])}</p>
<h2>2. Le mot qu'il accompagne</h2>
<p>Le mot plein que le حرف touche (le suivant, sinon le précédent) est-il commun aux deux textes ? Un حرف qui diffère à côté d'un
mot commun est une différence de حرف seule (<bdi class='ar-i'>تَجْرِى مِن تَحْتهَا</bdi> / <bdi class='ar-i'>تَجْرِى تَحْتهَا</bdi>).</p>
<div class='wrap'><table><tr><th>le حرف est</th>{''.join(f"<th class='n'>{E(p)}</th>" for p in PONTS)}</tr>{po}</table></div>
<h2>3. Un حرف en face d'un autre mot</h2>
{_table("face à face", _tri(m["faces"], 25), _face)}
<h2>4. Des حروف en plus d'un seul côté</h2>
{_table("la suite de حروف ajoutée", _tri(m["ajouts"], 25), lambda k: _ar(k, 18))}
<h2>5. Les lettres collées devant la base</h2>
<p>Deux mots de même base, face à face, dont seules les lettres collées avant changent (∅ : aucune).</p>
{_table("lettres avant", _tri(m["colles"], 20), lambda k: _ar(k, 18))}
<h2>6. Les fiches, une par حرف</h2>
<p><input id='q' placeholder='chercher un حرف' dir='rtl'> <span id='nq' class='small'></span></p>
{''.join(fiche(H, noms.get(H.base, H.base)) for H in ordre)}
<p class='small'>Tables : <code>tables/vue_huruf_souple.csv</code> (un حرف par ligne, avec le mot qu'il touche),
<code>tables/huruf_paires.csv</code> (tous les face-à-face et tous les ajouts).</p>
{CHERCHER}"""
    return page("Les حروف dans les paires", corps)


def _note(refs: list[str]) -> str:
    if not refs:
        return ""
    return (f" À {nb(len(refs))} endroits ({E(', '.join(refs))}), l'annotation ne range pas le mot comme dans un autre verset où le même "
            "texte est écrit (حرف ici, اسم là) : ils ne sont pas comptés.")


def _lettres(cle: str) -> str:
    """« ['بِ'] / ∅ » -> « بِ / ∅ »."""
    return cle.replace("\u0652", "").replace("[", "").replace("]", "").replace("'", "").replace(",", " +")


def ecrire_table(m: dict, chemin) -> None:
    with open(chemin, "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["sorte", "un_cote", "autre_cote", "endroits", "paires", "exemple"])
        for nom, d in (("face à face", m["faces"]), ("en plus", m["ajouts"]), ("lettres collées", m["colles"])):
            for k, c in _tri(d):
                a, b = k if isinstance(k, tuple) else (k.split(" / ") if nom == "lettres collées" else (k, ""))
                x = c.vue[0]
                w.writerow([nom, a, b, len(c.endroits), len(c.paires), f"{x['refs_a'].split()[0]}/{x['refs_b'].split()[0]}"])


def main() -> None:
    import yaml

    from . import corpus as C
    from . import variations as V
    from .description import alignement
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    inv = IN.lire()
    els: dict[str, list] = {}
    for s in V.load_segments(C.load(), "souple"):
        els.setdefault(" ".join(e.form for e in s.els), s.els)
    lignes = DS.lire_paires("souple", avec_structures=False)
    base_de = {r: b for r, b, s in zip(inv["ref"], inv["base"], inv["sorte"]) if s == "harf"}
    T_ = SORTIES / "tables"
    hs, m = mesurer(lignes, IN.textes(inv), els, base_de, alignement(params), T_ / "vue_huruf_souple.csv")
    controler(hs, m, inv)
    formes = collections.defaultdict(collections.Counter)
    for f, b, s in zip(inv["forme"], inv["base"], inv["sorte"]):
        if s == "harf":
            formes[b][f] += 1
    noms = {b: b if b in c else c.most_common(1)[0][0] for b, c in formes.items()}
    for H in hs.values():
        H.formes = formes[H.base]
    ecrire_table(m, T_ / "huruf_paires.csv")
    res = {"paires": len(lignes), "sortes": dict(m["sortes"]), "gris": m["gris"], "autrement": m["autrement"], "huruf": len(hs),
           "endroits": sum(len(H.presente) for H in hs.values()), "faces": len(m["faces"]),
           "ponts": [[s, p, n] for (s, p), n in m["ponts"].items()],
           "premieres_faces": [[*k, len(c.endroits), len(c.paires)] for k, c in _tri(m["faces"], 40)]}
    (T_ / "vue_huruf.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "vue_huruf.html").write_text(page_vue(hs, m, noms, len(lignes)), encoding="utf-8")
    print({k: v for k, v in res.items() if k != "premieres_faces"}, res["premieres_faces"][:6], "durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
