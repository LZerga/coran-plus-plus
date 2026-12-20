"""Essai M-108 (4) : la porte relue avec la règle des حروف (règle B ; rien n'est changé par défaut).

Chaque porte est relue dans la vue des mots (protocole M-108) :
- porte 1 : les mots comptés comme avant, sauf qu'une forme حرف ne compte que si l'une de ses occurrences est ancrée ;
- portes 2 et 3, courte, échelle : les zones sans les opérations faites seulement de حروف ; les mots identiques sont les
  mots pleins identiques et les حروف ancrés ; les longueurs se comptent sans les حروف non ancrés ;
- une paire qui n'a aucun mot plein commun va aux « structures de حروف ».
Les paires du matériau sont relues ; des paires nouvelles sont cherchées (candidats des portes sur les textes sans leurs
حروف, et la porte 1 à 3 mots comptés). Limite : une paire à 2 mots comptés qui gagnerait deux حروف ancrés à des mots de
même racine n'est pas cherchée.

`python -m etude.essai_m108` : `tables/essai_m108.json`, page `essai_m108.html`."""

from __future__ import annotations

import collections
import csv
import json
import random
import sys
import time

from . import huruf as HU
from . import pairs as P
from . import portes as PO
from .chemins import ETUDE_DIR, SORTIES
from .pages import E, barres, nb, page

GRAINE = 108
NOMS = ("1", "2", "3", "bases", "racines", "courte")


class Lecteur:
    def __init__(self, r, params: dict):
        self.r, self.params = r, params
        self.E = [t.seg.els for t in r.textes]
        self.F = [[e.form for e in x] for x in self.E]
        self.H = [HU.drapeaux(x) for x in self.E]
        self.Fs = [[f for f, h in zip(x, hs) if not h] for x, hs in zip(self.F, self.H)]
        self.Q = PO.surveilles(r.textes, params)
        self.Qs = {nom: PO.surveilles_ecriture(r.textes, params, nom) for nom in params["porte"].get("echelle") or []}

    def relue(self, i: int, j: int) -> tuple[set[str], bool]:
        """Les portes relues que la paire passe ; et si elle a au moins un mot plein commun."""
        pp, smin = self.params["porte"], self.params["vues"]["variation_degre_min"]
        A, B, FA, FB, ha, hb = self.E[i], self.E[j], self.F[i], self.F[j], self.H[i], self.H[j]
        res = P.compare(A, B, None)
        ca, cb = HU.ancres(A, B, res, ha, hb)
        m = res.matches
        if not any(not ha[k] and not hb[l] for k, (l, _) in m.items()):
            return set(), False
        rw = HU.sans_huruf_libres(res, A, B, ha, hb)
        na, nb_ = len(A) - sum(ha) + len(ca), len(B) - sum(hb) + len(cb)
        lmax, court = max(na, nb_), min(na, nb_)
        garde = [k for k in m if not ha[k] or k in ca]
        e0 = sum(1 for k in garde if m[k][1] == 0)
        z = HU.zones_des_mots(res, ha, hb, A=A, B=B)
        out = set()
        ka = [x for x in range(len(A)) if not ha[x] or x in ca]           # la vue des mots : sans les حروف non ancrés
        kb = [x for x in range(len(B)) if not hb[x] or x in cb]
        wa, wb = [FA[x] for x in ka], [FB[x] for x in kb]
        S = PO.compte(FA, FB, self.Q, pp["suite_min"])
        pa = {FA[k] for k in range(len(A)) if not ha[k]}
        pb = {FB[k] for k in range(len(B)) if not hb[k]}
        if len((S & pa & pb) | {FA[k] for k in ca}) >= pp["mots_comptes_min"]:
            out.add("1")
        o3 = any(o.kind == "O3" and not HU.de_huruf(o, ha, hb) for o in rw.ops)
        debut = next((n for n in range(min(len(wa), len(wb))) if wa[n] != wb[n]), min(len(wa), len(wb)))
        fin = next((n for n in range(min(len(wa), len(wb)) - debut) if wa[-1 - n] != wb[-1 - n]),
                   min(len(wa), len(wb)) - debut)
        # porte 2 : même début et même fin (au moins 3 mots à eux deux), le reste en une zone
        if court >= pp["porte2_court_min"] and debut + fin >= pp["porte2_identiques_min"] \
                and e0 >= pp["porte2_identiques_min"] and len(z) <= 1 and not o3:
            out.add("2")
        # porte 3 : deux mots consécutifs communs ; au plus deux zones ; la moitié des mots identiques
        bigr = {(wa[n], wa[n + 1]) for n in range(len(wa) - 1)} & {(wb[n], wb[n + 1]) for n in range(len(wb) - 1)}
        if court >= pp["porte2_court_min"] and bigr and e0 >= pp["porte2_identiques_min"] and e0 >= smin * lmax \
                and len(z) <= pp["porte3_zones_max"]:
            out.add("3")
        # l'échelle : candidate par la porte 1 écrite par bases ou par racines (4 mots comptés)
        k = collections.Counter(m[x][1] for x in garde)
        cand_e = any(len(PO.compte([PO.ecriture(A[x], nom) for x in ka], [PO.ecriture(B[x], nom) for x in kb],
                                   Qs, pp["suite_min"])) >= pp["mots_comptes_min"] for nom, Qs in self.Qs.items())
        if court >= pp["porte2_court_min"] and cand_e:
            if k[0] + k[1] + k[2] >= smin * lmax:
                out.add("bases")
            elif k[0] + k[1] + k[2] + k[3] >= smin * lmax:
                out.add("racines")
        if 2 <= na <= pp["porte2_court_min"] - 1 and 2 <= nb_ <= pp["porte2_court_min"] - 1 and e0 >= 2 \
                and any(m[x][1] == 0 and FA[x] not in self.Q and not ha[x] for x in garde) and len(z) <= 1:
            out.add("courte")
        return out, True

    def candidats(self) -> set[tuple[int, int]]:
        p = {**self.params, "porte": {**self.params["porte"], "mots_comptes_min": self.params["porte"]["mots_comptes_min"] - 1}}
        cand = set(PO.porte1(self.F, self.Q, p))
        cand |= PO._candidats2(self.Fs, self.params)
        nmin = self.params["porte"]["porte2_court_min"]
        post = collections.defaultdict(set)
        for k, x in enumerate(self.Fs):
            for a in range(len(x) - 1):
                post[(x[a], x[a + 1])].add(k)
        cnts = [collections.Counter(x) for x in self.Fs]
        smin = self.params["vues"]["variation_degre_min"]
        for ks in post.values():
            ks = sorted(ks)
            for u, a in enumerate(ks):
                for b in ks[u + 1:]:
                    borne = sum((cnts[a] & cnts[b]).values()) + min(sum(self.H[a]), sum(self.H[b]))
                    if borne >= 3 and borne >= smin * max(len(self.Fs[a]), len(self.Fs[b])) \
                            and max(len(self.Fs[a]), len(self.Fs[b])) >= 2:
                        cand.add((a, b))
        for nom in self.Qs:
            G = [[PO.ecriture(e, nom) for e in x] for x in self.E]
            Gs = [[g for g, h in zip(x, hs) if not h] for x, hs in zip(G, self.H)]
            cand |= set(PO.porte1(G, self.Qs[nom], self.params)) | set(PO.porte1(Gs, self.Qs[nom], self.params))
        courts = [k for k, x in enumerate(self.Fs) if 1 <= len(x) <= nmin - 1]
        post = collections.defaultdict(set)
        for k in courts:
            for w in set(self.Fs[k]):
                if w not in self.Q:
                    post[w].add(k)
        for ks in post.values():
            ks = sorted(ks)
            cand |= {(a, b) for u, a in enumerate(ks) for b in ks[u + 1:]}
        return cand


def _ligne(L: Lecteur, i: int, j: int, portes_: set, note: str = "") -> dict:
    ta, tb = L.r.textes[i], L.r.textes[j]
    return {"texte_a": " ".join(ta.forms), "refs_a": " ".join(ta.refs), "texte_b": " ".join(tb.forms),
            "refs_b": " ".join(tb.refs), "portes": "+".join(p for p in NOMS if p in portes_), "note": note}


def mesurer(d: str, r, params: dict) -> dict:
    csv.field_size_limit(10 ** 9)
    t0 = time.time()
    L = Lecteur(r, params)
    idx = {" ".join(t.forms): k for k, t in enumerate(r.textes)}
    mat, avant = set(), {}
    with open(SORTIES / "tables" / f"description_{d}.csv", encoding="utf-8-sig", newline="") as f:
        for x in csv.DictReader(f):
            i, j = sorted((idx[x["texte_a"]], idx[x["texte_b"]]))
            mat.add((i, j))
            avant[(i, j)] = x["porte"]
    c = collections.Counter()
    par_porte = collections.Counter()
    sortent, structures = [], []
    for k in sorted(mat):
        ps, plein = L.relue(*k)
        if not plein:
            c["structures"] += 1
            structures.append(_ligne(L, *k, ps, avant[k]))
        elif not ps:
            c["sortent"] += 1
            sortent.append(_ligne(L, *k, ps, avant[k]))
        else:
            c["restent"] += 1
            for p in ps:
                par_porte[p] += 1
    print(d, "relu", dict(c), round(time.time() - t0), flush=True)
    cand = L.candidats() - mat
    print(d, "candidats", len(cand), round(time.time() - t0), flush=True)
    entrent, par_entree = [], collections.Counter()
    for k in sorted(cand):
        ps, plein = L.relue(*k)
        if plein and ps:
            entrent.append(_ligne(L, *k, ps))
            for p in ps:
                par_entree[p] += 1
    c["entrent"] = len(entrent)
    c["materiau"] = len(mat)
    c["candidats"] = len(cand)
    sorties_par_porte = collections.Counter(x["note"] for x in sortent)
    print(d, dict(c), round(time.time() - t0), flush=True)
    return {"comptes": dict(c), "restent_par_porte": dict(par_porte), "entrent_par_porte": dict(par_entree),
            "sortent_par_porte_avant": dict(sorties_par_porte), "sortent": sortent, "entrent": entrent,
            "structures": structures}


def _paire(x: dict) -> str:
    return (f"<div class='pr'><div class='ar'>{E(x['texte_a'])}</div><div class='ar'>{E(x['texte_b'])}</div>"
            f"<div class='pm'>{E(x['refs_a'])} / {E(x['refs_b'])} · "
            f"{('porte avant : ' + E(x['note'])) if x['note'] else ('portes relues : ' + E(x['portes']))}</div></div>")


def page_essai(m: dict) -> str:
    s, v = m["souple"], m["aya"]
    cs, cv = s["comptes"], v["comptes"]
    g1 = barres(["restent", "sortent", "structures de حروف", "entrent"],
                [("segments souples", [cs.get("restent", 0), cs.get("sortent", 0), cs.get("structures", 0), cs.get("entrent", 0)], "var(--s1)"),
                 ("versets", [cv.get("restent", 0), cv.get("sortent", 0), cv.get("structures", 0), cv.get("entrent", 0)], "var(--grey)")],
                "Les paires du matériau relues avec la règle des حروف (règle B)")
    g2 = barres(list(NOMS), [("restent", [s["restent_par_porte"].get(p, 0) for p in NOMS], "var(--s1)"),
                             ("entrent", [s["entrent_par_porte"].get(p, 0) for p in NOMS], "var(--s2)")],
                "Segments souples : par porte relue (une paire peut passer plusieurs portes)")
    rnd = random.Random(GRAINE)

    def liste(ls, titre):
        return (f"<details class='fiche'><summary><b>{E(titre)}</b> <span class='small'>— {nb(len(ls))} paires</span></summary>"
                f"<div class='cote'>{''.join(_paire(x) for x in ls)}</div></details>")

    def tires(ls):
        return "".join(_paire(x) for x in rnd.sample(ls, min(6, len(ls)))) or "<p class='small'>Aucune.</p>"
    sp = ", ".join(f"porte {E(k)} : {nb(n)}" for k, n in sorted(s["sortent_par_porte_avant"].items(), key=lambda t: -t[1]))
    corps = f"""
<style>.pr{{border:1px solid var(--line);border-radius:8px;padding:6px 14px;margin:8px 0}}.pr .ar{{font-size:21px;line-height:1.95}}
.pr .ar+.ar{{border-top:1px dashed var(--line)}}.pm{{font-size:12px;color:var(--ink2)}}.fiche{{margin:10px 0}}
.cote{{display:grid;grid-template-columns:1fr 1fr;gap:4px 18px}}@media (max-width:900px){{.cote{{grid-template-columns:1fr}}}}</style>
<h1>Essai M-108 : la porte relue avec la règle des حروف</h1>
<p>Votre règle (B, M-108) appliquée à la porte, en essai : rien n'est changé dans le matériau. Chaque porte est relue dans
la vue des mots : les حروف non ancrés ne sont ni communs ni une différence, et les longueurs se comptent sans eux. Une paire
qui n'a aucun mot plein commun va aux structures de حروف (votre entrée à part).</p>
<h2>1. Le matériau relu</h2>
<p>Segments : sur {nb(cs['materiau'])} paires, <b>{nb(cs.get('restent', 0))}</b> restent, <b>{nb(cs.get('sortent', 0))}</b>
sortent, <b>{nb(cs.get('structures', 0))}</b> vont aux structures de حروف ; <b>{nb(cs.get('entrent', 0))}</b> paires nouvelles
entrent. Versets : {nb(cv.get('restent', 0))} restent, {nb(cv.get('sortent', 0))} sortent, {nb(cv.get('structures', 0))}
structures, {nb(cv.get('entrent', 0))} entrent.</p>
{g1}{g2}
<h2>2. Les paires qui sortent</h2>
<p>Elles ont un mot plein commun, mais ne passent plus aucune porte : ce qui les faisait entrer était surtout fait de حروف.
Segments, par porte d'entrée d'avant : {sp}.</p>
<h3>Tirées au sort (graine {GRAINE})</h3><div class='cote'>{tires(s['sortent'])}</div>
{liste(s['sortent'], 'segments souples : toutes')}{liste(v['sortent'], 'versets : toutes')}
<h2>3. Les paires qui entrent</h2>
<p>Elles ne passaient aucune porte ; sans leurs حروف non ancrés, elles en passent une : leurs mots pleins se ressemblent
assez, les حروف les séparaient.</p>
<h3>Tirées au sort (graine {GRAINE})</h3><div class='cote'>{tires(s['entrent'])}</div>
{liste(s['entrent'], 'segments souples : toutes')}{liste(v['entrent'], 'versets : toutes')}
<h2>4. Les structures de حروف</h2>
<p>Les paires sans mot plein commun : {nb(cs.get('structures', 0))} en segments, {nb(cv.get('structures', 0))} en versets
(voir « Listes M-106 »).</p>
<p class='small'>Limite de la recherche des paires nouvelles : une paire à 2 mots comptés qui gagnerait deux حروف ancrés
à des mots de même racine n'est pas cherchée ({nb(cs['candidats'])} candidats relus en segments). Table :
<code>tables/essai_m108.json</code>.</p>"""
    return page("Essai M-108 : la porte relue", corps)


def main() -> None:
    import yaml

    from . import corpus as C
    from . import recensement as R
    sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    params = yaml.safe_load((ETUDE_DIR / "parametres.yaml").read_text(encoding="utf-8"))
    units = C.load()
    m = {d: mesurer(d, R.recenser(units, d, params), params) for d in params["decoupages"]}
    (SORTIES / "tables" / "essai_m108.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    (SORTIES / "essai_m108.html").write_text(page_essai(m), encoding="utf-8")
    print("durée", round(time.time() - t0))


if __name__ == "__main__":
    main()
