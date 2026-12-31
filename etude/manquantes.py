"""M-141 : ce que les portes manquent. Tous les textes du Coran contre tous, sans passer par les portes : quelles ressemblances ne sont pas en paire ?

Avant (M-128 à M-140), on ne cherchait que du côté des textes sans aucune paire, ou d'un texte tout entier dans un autre. Ici, toute paire manquante
est rangée à son lien le plus fort :
- `base` : au moins `SUITE` mots qui se suivent, les mêmes à la base près, dont deux mots pleins différents ;
- `racines` : la même chose, un mot au moins n'ayant en commun que sa racine ;
- `ordre` : au moins `ORDRE` mots pleins de même racine, dans le même ordre, qui font la moitié des mots pleins des deux textes, sans se suivre.
La واو seule ne compte pas. Une suite de trois mots est comptée, non proposée : le plus souvent une formule (M-43, M-135 ; M-143).

`python -m etude.manquantes` : `tables/manquantes_<d>.csv`, page `manquantes.html`. Ses réponses sont dans `jugements_manquantes.json` (M-142, M-144) ; ses « oui » : ces
paires sont au registre et ne reviennent plus ici. Rien d'autre n'entre.

M-143 : les couples de trois mots, en trois cas (`cas_de_trois`). `moitie` : la suite fait au moins la moitié du plus long texte ; `autres` : au moins
deux autres mots pleins communs, et la moitié des mots pleins du plus court ; sinon, rien d'autre qu'une formule. Les deux premiers sont à juger,
page `manquantes_trois.html`."""

from __future__ import annotations

import collections
import csv
import itertools
import json
import sys
from dataclasses import dataclass

import numpy as np

from . import dehors as D
from . import pages_dehors as PD
from . import portes as PO
from . import tri_epars as TR
from . import versets_tri as VT
from .chemins import SORTIES
from .pages import nb, page
from .pages_ensembles import STYLE
from .pages_moules import CSS, SCRIPT_JUGER

SUITE, ORDRE, MOITIE = 4, 4, 0.5
SORTES = ("base", "racines", "ordre")
REPONSES = "validation_m141"
CAS = ("moitie", "autres", "formule")
REPONSES_TROIS = "validation_m143"


@dataclass
class Manque:
    a: int
    b: int
    sorte: str
    cle: tuple                                          # la suite, en clés ; pour `ordre`, les mots pleins communs
    pa: tuple                                           # ses places dans a, dans b
    pb: tuple


def suite_commune(x: D.Texte, y: D.Texte, cle: str) -> tuple[int, int, int]:
    """(longueur, place dans x, place dans y) : la suite commune qui a le plus de mots pleins différents, puis la plus longue."""
    X, Y = getattr(x, cle), getattr(y, cle)
    m, best, out = [0] * (len(Y) + 1), (0, 0), (0, 0, 0)
    for i, u in enumerate(X, 1):
        p = 0
        for j, v in enumerate(Y, 1):
            q = m[j]
            m[j] = p + 1 if u == v else 0
            if m[j]:
                n = m[j]
                s = (len({X[k] for k in range(i - n, i) if x.plein[k]}), n)
                if s > best:
                    best, out = s, (n, i - n, j - n)
            p = q
    return out


def meme_suite(L: list[D.Texte], cle: str, n: int) -> set[tuple[int, int]]:
    """Les couples de textes qui ont une suite de n mots, dont deux mots pleins différents."""
    idx = collections.defaultdict(set)
    for k, t in enumerate(L):
        K = getattr(t, cle)
        for i in range(len(K) - n + 1):
            if len({K[j] for j in range(i, i + n) if t.plein[j]}) >= 2:
                idx[tuple(K[i:i + n])].add(k)
    return {c for ks in idx.values() for c in itertools.combinations(sorted(ks), 2)}


def dans_l_ordre(L: list[D.Texte], deja: set) -> list[Manque]:
    """Les couples dont au moins la moitié des mots pleins sont de même racine, dans le même ordre."""
    P = [[i for i, p in enumerate(t.plein) if p] for t in L]
    R = [[t.rac[i] for i in p] for t, p in zip(L, P)]
    num: dict = {}
    M = np.zeros((len(L), len({c for r in R for c in r})), np.float32)
    for k, r in enumerate(R):
        for c in r:
            M[k, num.setdefault(c, len(num))] = 1
    lon, dif, out = np.array([len(r) for r in R]), M.sum(1), []
    for i0 in range(0, len(L), 1000):
        C = M[i0:i0 + 1000] @ M.T
        ok = (C >= 2) & (C >= MOITIE * np.maximum(dif[i0:i0 + 1000, None], dif[None]) - 1) & (np.minimum(lon[i0:i0 + 1000, None], lon[None]) >= ORDRE)
        for i, b in zip(*(z.tolist() for z in np.nonzero(ok))):
            a = i0 + i
            if a < b and (a, b) not in deja:
                c = alignes(R[a], R[b])
                if len(c) >= ORDRE and len(c) >= MOITIE * max(len(R[a]), len(R[b])) and len({R[a][x] for x, _ in c}) >= 2:
                    out.append(Manque(a, b, "ordre", tuple(R[a][x] for x, _ in c), tuple(P[a][x] for x, _ in c), tuple(P[b][y] for _, y in c)))
    return out


def alignes(x: list, y: list) -> list[tuple[int, int]]:
    n, m = len(x), len(y)
    T = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            T[i][j] = T[i + 1][j + 1] + 1 if x[i] == y[j] else max(T[i + 1][j], T[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if x[i] == y[j] and T[i][j] == T[i + 1][j + 1] + 1:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif T[i + 1][j] >= T[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


def chercher(L: list[D.Texte], paires: set[tuple[int, int]]) -> tuple[list[Manque], dict, list[Manque]]:
    """(les couples manquants, chacun à son lien le plus fort ; les comptes : combien de couples ont une telle suite, combien manquent ; les couples
    de trois mots, rangés par cas)."""
    out, vu, comptes = [], set(paires), {}
    trois = meme_suite(L, "base", 3)
    for sorte, cle in (("base", "base"), ("racines", "rac")):
        tous = meme_suite(L, cle, SUITE)
        comptes[sorte] = (len(tous), len(tous - paires))
        for a, b in sorted(tous - vu):
            n, i, j = suite_commune(L[a], L[b], cle)
            if n < SUITE:                               # deux suites se disputent la place : on garde celle qui a au moins `SUITE` mots
                n, i, j = _premiere(L[a], L[b], cle)
            out.append(Manque(a, b, sorte, tuple(getattr(L[a], cle)[i:i + n]), tuple(range(i, i + n)), tuple(range(j, j + n))))
            vu.add((a, b))
    ordre = dans_l_ordre(L, vu)
    comptes["ordre"] = (None, len(ordre))
    reste = trois - vu - {(m.a, m.b) for m in ordre}                                  # sans les couples déjà proposés plus haut
    comptes["trois"] = (len(trois), len(reste))
    t = [cas_de_trois(L, a, b) for a, b in sorted(reste)]
    comptes["cas"] = {c: sum(m.sorte == c for m in t) for c in CAS}
    return out + ordre, comptes, t


def cas_de_trois(L: list[D.Texte], a: int, b: int) -> Manque:
    """M-143 : le couple et son cas. Pour `autres`, les autres mots pleins communs sont aussi dans ses places, pour être vus en couleur."""
    x, y = L[a], L[b]
    n, i, j = suite_commune(x, y, "base")
    pa, pb = tuple(range(i, i + n)), tuple(range(j, j + n))
    cle = tuple(x.base[i:i + n])
    if n >= MOITIE * max(len(x.mots), len(y.mots)):
        return Manque(a, b, "moitie", cle, pa, pb)
    R = [{t.rac[k] for k in range(len(t.rac)) if t.plein[k]} for t in (x, y)]
    dans = {x.rac[k] for k in pa if x.plein[k]}
    if len((R[0] & R[1]) - dans) < 2 or len(R[0] & R[1]) < MOITIE * min(map(len, R)):
        return Manque(a, b, "formule", cle, pa, pb)
    autres = sorted((R[0] & R[1]) - dans, key=str)
    for r in autres:
        pa += (next(k for k in range(len(x.rac)) if x.plein[k] and x.rac[k] == r),)
        pb += (next(k for k in range(len(y.rac)) if y.plein[k] and y.rac[k] == r),)
    return Manque(a, b, "autres", (*cle, None, *autres), pa, pb)      # une question par ensemble de mots communs, pas par suite seule


def _premiere(x: D.Texte, y: D.Texte, cle: str) -> tuple[int, int, int]:
    X, Y = getattr(x, cle), getattr(y, cle)
    for i in range(len(X) - SUITE + 1):
        for j in range(len(Y) - SUITE + 1):
            if X[i:i + SUITE] == Y[j:j + SUITE] and len({X[k] for k in range(i, i + SUITE) if x.plein[k]}) >= 2:
                n = SUITE
                while i + n < len(X) and j + n < len(Y) and X[i + n] == Y[j + n]:
                    n += 1
                return n, i, j
    raise ValueError("manquantes : suite introuvable")


def lire_paires(d: str, L: list[D.Texte]) -> set[tuple[int, int]]:
    ix, out = {t.cle: k for k, t in enumerate(L)}, set()
    csv.field_size_limit(10 ** 9)
    for nom in (f"fiches_{d}", f"structures_{d}"):
        with open(SORTIES / "tables" / f"{nom}.csv", encoding="utf-8-sig", newline="") as f:
            out |= {tuple(sorted((ix[x["texte_a"]], ix[x["texte_b"]]))) for x in csv.DictReader(f)}
    return out


def couverts(L: list[D.Texte], ms: list[Manque], couples: set[frozenset]) -> list[Manque]:
    """Les couples de versets que rien ne relie : ni un segment de l'un et un segment de l'autre en paire, ni une paire qui manque en segments."""
    return [m for m in ms if not any(frozenset((x, y)) in couples for x in L[m.a].refs for y in L[m.b].refs)]


TITRES = {"base": ("La même suite de mots", "Quatre mots ou plus qui se suivent, les mêmes à un pronom ou une lettre près."),
          "racines": ("La même suite, par les racines", "La même chose, mais un mot au moins n'a en commun que sa racine."),
          "ordre": ("Les mêmes mots, séparés", "Quatre mots pleins ou plus, dans le même ordre, qui font la moitié des mots pleins des deux textes, sans se suivre.")}
FORT = {"base": 3, "racines": 3, "ordre": 4}            # mots pleins différents ; en dessous, la question est repliée


def pleins(L: list[D.Texte], m: Manque) -> int:
    return len({L[m.a].rac[i] for i in m.pa if L[m.a].plein[i]})


def questions(L: list[D.Texte], ms: list[Manque]) -> dict[str, list[tuple[tuple, list[Manque]]]]:
    """{sorte : [(la suite, ses couples)]}, les plus longues d'abord."""
    g: dict = {s: collections.defaultdict(list) for s in SORTES}
    for m in ms:
        g[m.sorte][m.cle].append(m)
    return {s: sorted(x.items(), key=lambda z: (-pleins(L, z[1][0]), -len(z[0]), -len(z[1]), str(z[0]))) for s, x in g.items()}


def _lignes(L: list[D.Texte], v: list[Manque]) -> list[str]:
    """Une ligne par texte, chaque mot de la suite face au texte de son premier couple."""
    vu: dict[int, tuple] = {}
    for m in v:
        for k, pk, j, pj in ((m.a, m.pa, m.b, m.pb), (m.b, m.pb, m.a, m.pa)):
            vu.setdefault(k, (pk, {i: (L[j].mots[z].forme, L[j].base[z]) for i, z in zip(pk, pj)}))
    return [PD._ligne(L[k], *vu[k], False) for k in sorted(vu, key=lambda k: tuple(map(int, L[k].refs[0].split(":"))))]


def page_manquantes(L: list[D.Texte], ms: list[Manque], comptes: dict, versets: dict) -> str:
    blocs, n, resume = [], 0, []
    qs = questions(L, ms)
    for s in SORTES:
        if not qs[s]:                                   # M-144 : tout ce qui était de cette sorte est entré
            continue
        fort, faible, pf, pp = [], [], 0, 0
        for cle, v in qs[s]:
            m = v[0]
            t = " ".join(L[m.a].mots[i].forme for i in m.pa)
            lg = _lignes(L, v)
            h = PD._question(f"{s} {PD.signature(cle)}", t, f"{nb(len(lg))} textes, {nb(len(v))} paire{'s' if len(v) > 1 else ''}", lg, f"m{n}")
            n += 1
            if pleins(L, m) >= FORT[s]:
                fort.append(h)
                pf += len(v)
            else:
                faible.append(h)
                pp += len(v)
        titre, phrase = TITRES[s]
        resume.append((titre, s, (len(fort), pf, len(faible), pp)))
        if not fort:                                    # M-142 : il juge les plus faibles à leur tour, rien n'est replié
            fort, faible, titre_n = faible, [], f"{titre} <span class='small'>({nb(len(faible))} questions)</span>"
        else:
            titre_n = titre
        reste = f"<details><summary>{nb(len(faible))} questions plus faibles : moins de {'trois' if FORT[s] == 3 else 'quatre'} mots pleins différents</summary>{''.join(faible)}</details>" if faible else ""
        blocs.append(f"<h2 id='{s}'>{len(blocs) + 1}. {titre_n}</h2><p>{phrase}</p>{''.join(fort)}{reste}")
    k = 0 if any(c[0] for _, _, c in resume) else 2          # M-142 : les fortes sont entrées, leurs deux colonnes seraient vides
    tete = ("questions", "paires", "questions plus faibles" if not k else "questions", "paires")[k:]
    lignes = "".join(f"<tr><td><a href='#{s}'>{t}</a></td>{''.join(f'<td class=n>{nb(x)}</td>' for x in c[k:])}</tr>" for t, s, c in resume)
    corps = f"""{STYLE}{CSS}<style>.lg{{padding:2px 0}}.lg .ar{{font-size:20px;line-height:1.8}}.juge{{padding:12px 0}}</style>
<h1>Ce que les portes manquent : à juger</h1>
<p>Les portes comptent surtout les mots écrits pareil. Entre deux longs textes, une suite comme
<span class='ar-i'>مَا بَيْن أَيْدِينَا و مَا خَلْفنَا</span> / <span class='ar-i'>مَا بَيْن أَيْدِيهم و مَا خَلْفهم</span> (19:64 / 21:28) ne passe donc pas.
Ici, chaque segment du Coran a été comparé à tous les autres, sans les portes (M-141).</p>
{_entrees()}
<div class='wrap'><table><tr><th>ce qui est commun</th>{''.join(f'<th class=n>{t}</th>' for t in tete)}</tr>{lignes}</table></div>
<p>Pour chaque question : <b>ces textes sont-ils de vrais <bdi>متشابهات</bdi> ?</b> Vous pouvez cocher, ou me répondre d'un mot pour toute une partie.
Rien n'entre avant que vous me le disiez.</p>
<p class='small'>Non proposées : {nb(comptes['trois'][1])} paires qui n'ont qu'une suite de trois mots (la واو non comptée) et dont le reste diffère : les plus ressemblantes sont <a href='manquantes_trois.html'>à juger</a>, les autres ne tiennent qu'à une <a href='formules_souple.html'>formule</a> (M-143).
En versets : {nb(versets['manquent'])} paires manquent de la même façon, et rien ne les relie par leurs segments ; {nb(versets['apres'])} resteraient si tout ce qui est ici entrait.</p>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> · <span class='k'>constante</span>.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
{''.join(blocs)}
{SCRIPT_JUGER % (REPONSES, "questions jugées")}"""
    return page("Ce que les portes manquent", corps)


TITRES_TROIS = {"moitie": ("Les trois mots font la moitié du texte, ou plus", "La suite commune tient au moins la moitié du plus long des deux textes."),
                "autres": ("Trois mots de suite, et d'autres mots communs", "En plus de la suite, au moins deux autres mots pleins sont communs, ailleurs dans le texte. Ils sont écrits après le signe +, et en couleur aussi. Une question par ensemble de mots communs.")}


def _suite(cle: tuple) -> tuple:
    return cle[:cle.index(None)] if None in cle else cle


def page_trois(L: list[D.Texte], ts: list[Manque], comptes: dict) -> str:
    """M-143 : les deux premiers cas, une question par suite."""
    blocs, resume, n = [], [], 0
    for cas, (titre, phrase) in TITRES_TROIS.items():
        g = collections.defaultdict(list)
        for m in ts:
            if m.sorte == cas:
                g[m.cle].append(m)
        qs = []
        par_suite = collections.Counter()
        for cle, v in g.items():
            par_suite[_suite(cle)] += len(v)
        for cle, v in sorted(g.items(), key=lambda z: (-par_suite[_suite(z[0])], str(_suite(z[0])), -len(z[1]), str(z[0]))):
            m, lg, c = v[0], _lignes(L, v), _suite(cle)
            f = [L[m.a].mots[i].forme for i in m.pa]
            t = " ".join(f[:len(c)]) + "".join(f" + {w}" for w in f[len(c):])
            sig = PD.signature(c) + "".join(f" +{r[-1]}" for r in cle[len(c) + 1:])
            qs.append(PD._question(f"{cas} {sig}", t, f"{nb(len(lg))} textes, {nb(len(v))} paire{'s' if len(v) > 1 else ''}", lg, f"t{n}"))
            n += 1
        resume.append(f"<tr><td><a href='#{cas}'>{titre}</a></td><td class='n'>{nb(len(g))}</td><td class='n'>{nb(comptes['cas'][cas])}</td></tr>")
        blocs.append(f"<h2 id='{cas}'>{len(blocs) + 1}. {titre} <span class='small'>({nb(len(g))} questions)</span></h2><p>{phrase}</p>{''.join(qs)}")
    corps = f"""{STYLE}{CSS}<style>.lg{{padding:2px 0}}.lg .ar{{font-size:20px;line-height:1.8}}.juge{{padding:12px 0}}</style>
<h1>Trois mots en commun : à juger</h1>
<p>{nb(comptes['trois'][1])} paires de segments ont trois mots qui se suivent en commun, à un pronom ou une lettre près (la <bdi>واو</bdi> non comptée), et ne sont pas
dans <a href='registre_souple.html'>les paires</a>. Voici les plus ressemblantes. Pour les {nb(comptes['cas']['formule'])} autres, il n'y a presque rien d'autre que ces
trois mots, comme <span class='ar-i'>مِن دُون ٱللَّه</span> : elles restent hors des paires, comme des <a href='formules_souple.html'>formules</a> (M-143).</p>
<div class='wrap'><table><tr><th>ce qui est commun</th><th class='n'>questions</th><th class='n'>paires</th></tr>{''.join(resume)}</table></div>
<p>Pour chaque question : <b>ces textes sont-ils de vrais <bdi>متشابهات</bdi> ?</b> Vous pouvez cocher, ou me répondre d'un mot pour toute une partie.
Rien n'entre avant que vous me le disiez.</p>
<p class='small'>Dans les textes : <span class='f'>même mot</span> · <span class='cr'>même base</span> · <span class='cq'>même racine seulement</span> · <span class='k'>constante</span>.</p>
<div class='barre'><b id='cnt'></b> · <label><input type='checkbox' id='reste'> cacher les questions jugées</label> · <span id='srv' class='small'></span></div>
{''.join(blocs)}
{SCRIPT_JUGER % (REPONSES_TROIS, "questions jugées")}"""
    return page("Trois mots en commun : à juger", corps)


def _entrees() -> str:
    """Ce que l'auteur a déjà fait entrer (M-142)."""
    J = [x for x in json.loads(PO.MANQUANTES.read_text(encoding="utf-8")) if x["v"] == "oui"]
    return (f"<p><b>Vous en avez fait entrer {nb(len(J))}</b> ({nb(sum(len(x['paires']) for x in J))} paires, M-142 et M-144). Elles sont dans "
            f"<a href='registre_souple.html'>les paires</a>. La page montre les autres : celles où vous avez répondu « incertain » ou « non ». Elles restent dehors ; vous pouvez changer d'avis.</p>")


def ecrire_table(L: list[D.Texte], ms: list[Manque], d: str) -> None:
    with open(SORTIES / "tables" / f"manquantes_{d}.csv", "w", encoding="utf-8-sig", newline="") as g:
        w = csv.writer(g)
        w.writerow(["sorte", "mots_pleins", "refs_a", "refs_b", "commun_a", "commun_b", "texte_a", "texte_b"])
        for m in ms:
            a, b = L[m.a], L[m.b]
            w.writerow([m.sorte, pleins(L, m), " ".join(a.refs), " ".join(b.refs), " ".join(a.mots[i].forme for i in m.pa),
                        " ".join(b.mots[i].forme for i in m.pb), a.cle, b.cle])


def calculer() -> dict:
    from . import epars_problemes as EP
    from . import inventaire as IN
    from . import pairs as P
    inv, cx = IN.lire(), EP.Contexte.lire()
    inv["base"] = [P.base_commune(f, b, r or None) for f, b, r in zip(inv["forme"], inv["base"], inv["racine"])]
    o = {}
    for d in ("souple", "aya"):
        L = list(D.textes(inv, d, cx).values())
        ms, comptes, trois = chercher(L, lire_paires(d, L))
        o[d] = {"L": L, "ms": ms, "comptes": comptes, "trois": trois}
    L, ms = o["souple"]["L"], o["souple"]["ms"]
    deja = VT.couples_de_versets(VT._table("description_souple"), TR.lire())
    apres = deja | {frozenset((x, y)) for m in ms for x in L[m.a].refs for y in L[m.b].refs}
    a = o["aya"]
    o["versets"] = {"manquent": len(couverts(a["L"], a["ms"], deja)), "apres": len(couverts(a["L"], a["ms"], apres))}
    return o


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    o = calculer()
    for d in ("souple", "aya"):
        ecrire_table(o[d]["L"], o[d]["ms"], d)
    x = o["souple"]
    (SORTIES / "manquantes.html").write_text(page_manquantes(x["L"], x["ms"], x["comptes"], o["versets"]), encoding="utf-8")
    (SORTIES / "manquantes_trois.html").write_text(page_trois(x["L"], x["trois"], x["comptes"]), encoding="utf-8")
    ecrire_table(x["L"], [m for m in x["trois"] if m.sorte != "formule"], "trois")
    res = {**{d: {"paires": dict(collections.Counter(m.sorte for m in o[d]["ms"])), "comptes": o[d]["comptes"]} for d in ("souple", "aya")}, "versets": o["versets"]}
    (SORTIES / "tables" / "manquantes.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
