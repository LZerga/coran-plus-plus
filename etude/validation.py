"""Validation humaine : 100 paires à l'aveugle (JOURNAL M-31).

    ../.venv/Scripts/python.exe -m etude.validation tirer          # écrit la page et la clé
    ../.venv/Scripts/python.exe -m etude.validation lire FICHIER   # lit les réponses, écrit la page des résultats
    ../.venv/Scripts/python.exe -m etude.validation tirer47        # M-47 : les nouvelles portes (80 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire47 FICHIER
    ../.venv/Scripts/python.exe -m etude.validation tirer48        # M-48 : le seuil de 3 mots de la formule (40 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire48 [FICHIER]
    ../.venv/Scripts/python.exe -m etude.validation tirer50        # M-50 : la vue « à vérifier », par sous-type (70 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire50 [FICHIER]
    ../.venv/Scripts/python.exe -m etude.validation tirer63        # M-63 : rejugement à l'aveugle et zone incertaine (80 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire63 [FICHIER]
    ../.venv/Scripts/python.exe -m etude.validation tirer67        # M-67 : seuil de 3 mots revu, squelette (80 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire67 [FICHIER]
    ../.venv/Scripts/python.exe -m etude.validation lire83 [FICHIER]   # M-83 : la seconde lecture (40 paires)
    ../.venv/Scripts/python.exe -m etude.validation tirer92        # M-92 : 20 paires A3 et 5 témoins (25 paires)
    ../.venv/Scripts/python.exe -m etude.validation lire92 [FICHIER]

Le tirage part de `sorties/tables/fiches_souple.csv` (lot 1 bis). La page ne dit pas de quelle vue vient une paire ;
la clé est dans `sorties/tables/validation_cle.csv`, à ne pas ouvrir avant d'avoir répondu.
"""

from __future__ import annotations

import collections
import csv
import html
import json
import math
import random
import sys

from .chemins import SORTIES

E = html.escape
GRAINE = 20261113
PARTS = {"variation": 40, "a_verifier": 30, "formule": 30}
VUES_NOMS = {"variation": "variation d'un même texte", "a_verifier": "à vérifier", "formule": "formule partagée"}


def vue(ligne: dict, seuil: float = 0.5) -> str:
    if ligne["porte"] == "3":
        return "a_verifier"
    return "variation" if float(ligne["degre"]) >= seuil else "formule"


def tirer(fiches: list[dict], graine: int = GRAINE) -> list[dict]:
    rng = random.Random(graine)
    par_vue = {v: [f for f in fiches if vue(f) == v] for v in PARTS}
    choix = []
    for v, n in PARTS.items():
        for f in rng.sample(par_vue[v], n):
            choix.append({**f, "vue": v})
    rng.shuffle(choix)
    for i, c in enumerate(choix, 1):
        c["num"] = i
    return choix


# ---------------------------------------------------------------- M-47 : les nouvelles portes, à l'aveugle

GRAINE_47 = 20261127


def _bloc(f: dict) -> int:
    return max([int(x) for x in str(f.get("suites", "")).split()] or [0])


GROUPES_47 = {      # groupe -> (critère sur une ligne de fiches_souple.csv, nombre de paires)
    "bases": (lambda f: f["porte"] == "bases", 20),
    "racines": (lambda f: f["porte"] == "racines", 20),
    "courte": (lambda f: f["porte"] == "courte" or f.get("court") == "True", 20),
    "témoin variation": (lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) >= 0.5, 10),
    "témoin partage faible": (lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) < 0.5 and _bloc(f) < 3, 10),
}


# M-48 (point 5 de M-43, M-32) : le seuil de 3 mots qui sépare « partage d'une formule » et « partage faible »
GRAINE_48 = 20261128
_PARTAGE = lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) < 0.5  # noqa: E731
GROUPES_48 = {
    "bloc de 3 mots ou plus": (lambda f: _PARTAGE(f) and _bloc(f) >= 3, 20),
    "bloc de moins de 3 mots": (lambda f: _PARTAGE(f) and _bloc(f) < 3, 20),
}


# M-50 : la vue « à vérifier » (porte 3), par sous-type de la typologie
GRAINE_50 = 20261129
_AV = lambda f, t: f["porte"] == "3" and f.get("type") == t  # noqa: E731
GROUPES_50 = {
    "A4 plusieurs changements": (lambda f: _AV(f, "A4"), 20),
    "A5 un mot déplacé": (lambda f: _AV(f, "A5"), 20),
    "A3 ajout ou retrait": (lambda f: _AV(f, "A3"), 20),
    "témoin variation": (lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) >= 0.5, 10),
}


def joindre_types(fiches: list[dict], typologie: list[dict]) -> list[dict]:
    t = {(x["texte_a"], x["texte_b"]): x.get("type_ancien") or x["type"] for x in typologie}   # M-58 : l'ancien type
    return [{**f, "type": t.get((f["texte_a"], f["texte_b"]), "")} for f in fiches]


def verdict50(res: dict) -> dict[str, str]:
    """Règle fixée avant le tirage (M-50) : décision par sous-type."""
    R = res["groupes"]
    tv = R["témoin variation"]["part_oui"]
    out = {}
    for g in GROUPES_50:
        if g.startswith("témoin"):
            continue
        p = R[g]["part_oui"]
        if tv is None or tv < 2 / 3:
            out[g] = "rien n'est appliqué (le témoin est sous 2 sur 3)"
        elif p is None:
            out[g] = "pas de réponse tranchée"
        else:
            out[g] = ("passe dans « variation »" if p >= 2 / 3 else
                      "sort des vues de paires" if p < 0.5 else "reste « à vérifier »")
    return out


def page_resultats50(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    gs = list(GROUPES_50)
    R = res["groupes"]
    dec = verdict50(res)

    def sr(g):
        return R[g]["paires"] - R[g]["oui"] - R[g]["non"] - R[g]["incertain"]

    def pinc(g):
        return R[g]["incertain"] / max(1, R[g]["paires"] - sr(g))

    def pc(v):
        return "—" if v is None else f"{100 * v:.0f} %"

    g1 = intervalles(gs, [R[g]["part_oui"] for g in gs], [tuple(R[g]["wilson"]) for g in gs],
                     "Part de « oui » parmi les réponses tranchées, avec la marge à 95 %")
    g2 = barres([g.split(" ")[0] if not g.startswith("témoin") else "témoin" for g in gs],
                [("oui", [R[g]["oui"] for g in gs], "var(--s3)"), ("non", [R[g]["non"] for g in gs], "var(--s2)"),
                 ("incertain", [R[g]["incertain"] for g in gs], "var(--grey)"),
                 ("sans réponse", [sr(g) for g in gs], "var(--line)")],
                "Vos réponses par groupe (nombre de paires)")
    tab = "".join(f"<tr><td>{E(g)}</td><td class='n'>{R[g]['paires']}</td><td class='n'>{R[g]['oui']}</td>"
                  f"<td class='n'>{R[g]['non']}</td><td class='n'>{R[g]['incertain']}</td><td class='n'>{sr(g)}</td>"
                  f"<td class='n'>{pc(R[g]['part_oui'])}</td>"
                  f"<td class='n'>{100 * R[g]['wilson'][0]:.0f}–{100 * R[g]['wilson'][1]:.0f} %</td>"
                  f"<td class='n'>{pc(pinc(g))}</td><td>{E(dec.get(g, 'repère'))}</td></tr>" for g in gs)
    beaucoup = [g for g in gs if not g.startswith("témoin") and pinc(g) >= 1 / 3]
    note = (f"Au moins un tiers d'incertains : {', '.join(beaucoup)}. Ces paires relèvent de la lecture par cases et "
            f"ensembles (M-49) plus que d'un oui ou d'un non." if beaucoup else "Aucun sous-type n'a un tiers d'incertains.")

    def rp(c):
        return reponses.get(int(c["num"]), ("", ""))[0] or "sans réponse"

    autres = sorted((c for c in cle if not c["groupe"].startswith("témoin") and rp(c) != "oui"),
                    key=lambda c: (gs.index(c["groupe"]), rp(c), int(c["num"])))
    lignes = "".join(f"<tr><td class='n'>{c['num']}</td><td>{E(c['groupe'])}</td><td>{E(rp(c))}</td>"
                     f"<td class='ar'>{E(c['texte_a'])}<br><span class='refs'>{E(c['refs_a'])}</span></td>"
                     f"<td class='ar'>{E(c['texte_b'])}<br><span class='refs'>{E(c['refs_b'])}</span></td>"
                     f"<td class='small'>{E(c.get('contenu', ''))}</td></tr>" for c in autres)
    total = sum(R[g]["paires"] for g in gs)
    faites = total - sum(sr(g) for g in gs)
    corps = f"""
<h1>La vue « à vérifier », par sous-type : les résultats (M-50)</h1>
<p>70 paires à l'aveugle : 20 de chaque sous-type de la vue « à vérifier » (A4 plusieurs changements, A5 un mot déplacé,
A3 ajout ou retrait) et 10 témoins de la vue « variation » ; aucune déjà jugée. Règle fixée avant le tirage : au moins
2 « oui » sur 3 → vue « variation » ; moins de la moitié → hors des vues de paires ; entre les deux → reste « à
vérifier ». Réponses : {faites} sur {total}.</p>
<div class='wrap'><table><tr><th>groupe</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th><th>sans réponse</th>
<th>part de oui</th><th>marge à 95 %</th><th>part d'incertains</th><th>décision</th></tr>{tab}</table></div>
<p><b>{E(note)}</b></p>
{g1}{g2}
<p>Repère de M-31 : la vue « à vérifier » avait eu 13 « oui », 3 « non » et 14 incertains sur 30.</p>
<h2>Les paires qui n'ont pas eu « oui », avec leurs changements</h2>
<div class='wrap'><table><tr><th>n°</th><th>groupe</th><th>réponse</th><th>texte 1</th><th>texte 2</th><th>changements</th></tr>
{lignes}</table></div>"""
    return page_etude("Validation M-50 : résultats", corps)


def tirer_groupes(fiches: list[dict], groupes: dict = GROUPES_47, graine: int = GRAINE_47,
                  exclure: set | None = None) -> list[dict]:
    """`exclure` : couples (texte_a, texte_b) déjà jugés dans un échantillon précédent."""
    rng = random.Random(graine)
    exclure = exclure or set()
    choix = []
    for g, (crit, n) in groupes.items():
        for f in rng.sample([f for f in fiches if crit(f) and (f["texte_a"], f["texte_b"]) not in exclure
                             and (f["texte_b"], f["texte_a"]) not in exclure], n):
            choix.append({**f, "groupe": g})
    rng.shuffle(choix)
    for i, c in enumerate(choix, 1):
        c["num"] = i
    return choix


def mesurer_groupes(cle: list[dict], reponses: dict[int, tuple[str, str]], groupes=GROUPES_47) -> dict:
    out = {"groupes": {}, "sans_reponse": sum(1 for c in cle if not reponses.get(int(c["num"]), ("",))[0])}
    for g in groupes:
        rep_ = [reponses.get(int(c["num"]), ("", ""))[0] for c in cle if c["groupe"] == g]
        oui, non = rep_.count("oui"), rep_.count("non")
        part = oui / (oui + non) if oui + non else None
        out["groupes"][g] = {"paires": len(rep_), "oui": oui, "non": non, "incertain": rep_.count("incertain"),
                             "part_oui": part, "wilson": wilson(oui, oui + non),
                             "garde": None if part is None else part >= 2 / 3}
    return out


QUESTION = ("Pour chaque paire, une seule question : <b>ces deux textes forment-ils une vraie متشابهة ?</b> Répondez "
            "oui, non ou incertain ; un commentaire est possible. La page ne dit pas comment l'outil a classé la paire.")


def _ecritures(c: dict) -> str:
    """M-83 : deux écritures de ce que la paire a en commun, A et B, quand la clé les donne."""
    if "ecriture_A" not in c:
        return ""
    return "".join(f"<div class='ecr'><span class='lettre'>{k}</span> <span class='ar2'>{E(c['ecriture_' + k])}</span></div>"
                   for k in ("A", "B"))


def page(choix: list[dict], titre: str = "Validation à l'aveugle — 100 paires", stockage: str = "validation_m31",
         fichier: str = "validation_reponses.csv", cle_fichier: str = "validation_cle.csv", scripts: str = "",
         question: str = QUESTION, valeurs: tuple[str, ...] = ("oui", "non", "incertain")) -> str:
    items = "".join(
        f"<div class='item' data-n='{c['num']}'><div class='num'>{c['num']}</div>"
        f"<div class='ar'>{E(c['texte_a'])}</div><div class='refs'>{E(c['refs_a'])}</div>"
        f"<div class='ar'>{E(c['texte_b'])}</div><div class='refs'>{E(c['refs_b'])}</div>{_ecritures(c)}"
        f"<div class='rep'>" + "".join(f"<label><input type='radio' name='r{c['num']}' value='{v}'> {v}</label>"
                                       for v in valeurs) +
        f"<input class='com' placeholder='commentaire (facultatif)'></div></div>" for c in choix)
    return f"""<!doctype html><html lang=fr><head><meta charset=utf-8>
<meta name=viewport content='width=device-width,initial-scale=1'><title>Validation à l'aveugle</title>
<style>
:root{{--bg:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e3de;--s1:#2a78d6;--hl:#fde7c2}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--s1:#3987e5;--hl:#5a4316}}}}
body{{background:var(--bg);color:var(--ink);font-family:system-ui,'Segoe UI',Arial,sans-serif;margin:0 auto;padding:16px;max-width:900px}}
p{{color:var(--ink2);font-size:14px;line-height:1.55}}
.item{{border:1px solid var(--line);border-radius:6px;padding:10px 14px;margin:12px 0}}
.item.fait{{border-color:var(--s1)}}
.num{{font-size:12px;color:var(--ink2)}}
.ar{{direction:rtl;text-align:right;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:21px;line-height:1.8}}
.refs{{font-size:12px;color:var(--ink2);text-align:right;margin-bottom:6px}}
.rep{{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:15px;margin-top:6px}}
.com{{flex:1;min-width:200px;font-size:14px;padding:3px}}
.ecr{{display:flex;gap:10px;align-items:baseline;justify-content:flex-end;border-top:1px dashed var(--line);padding:4px 0}}
.lettre{{font-weight:700;color:var(--s1)}}.ar2{{direction:rtl;font-family:var(--ar,'Sakkal Majalla','Traditional Arabic',serif);font-size:21px}}
.barre{{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center}}
button{{font-size:15px;padding:5px 12px}}
</style></head><body>
<h1>{E(titre)}</h1>
<p>{question} N'ouvrez pas <code>{E(cle_fichier)}</code> avant d'avoir fini.</p>
<p>Ouverte depuis Claude Code (adresse <code>http://127.0.0.1:8765/…</code>), la page <b>enregistre chaque réponse
aussitôt dans le projet</b> : rien à télécharger, dites seulement à Claude Code que vous avez fini. Ouverte comme simple
fichier, elle garde les réponses dans ce navigateur ; à la fin, « Copier mes réponses » puis collez le texte dans la
conversation (ou « Télécharger »).</p>
<div class='barre'><span id='cnt'></span><span id='etat_srv'></span><button id='cp'>Copier mes réponses</button><button id='dl'>Télécharger</button></div>
<textarea id='zone' readonly style='display:none;width:100%;height:160px;font-size:12px'></textarea>
{items}
<script>
const CLE='{stockage}';const N={len(choix)};const SRV=location.protocol.startsWith('http');
let etat={{}};try{{etat=JSON.parse(localStorage.getItem(CLE)||'{{}}')}}catch(e){{}}
const texte=()=>{{const lignes=['num,reponse,commentaire'];for(let i=1;i<=N;i++){{const r=etat[i]||{{}};
 lignes.push(i+','+(r.v||'')+',"'+(r.c||'').replace(/"/g,'""')+'"')}}return lignes.join('\\n')}};
const sauver=()=>{{try{{localStorage.setItem(CLE,JSON.stringify(etat))}}catch(e){{}}
 if(SRV)fetch('/reponses/'+CLE,{{method:'POST',body:JSON.stringify({{n:N,etat}})}})
  .then(r=>{{etat_srv.textContent=r.ok?' — enregistré dans le projet':' — ÉCHEC de l\\'enregistrement'}})
  .catch(()=>{{etat_srv.textContent=' — ÉCHEC de l\\'enregistrement'}})}};
const maj=()=>{{let n=0;for(const it of document.querySelectorAll('.item')){{const k=it.dataset.n;const r=etat[k]||{{}};
 if(r.v){{n++;it.classList.add('fait')}}else it.classList.remove('fait')}}cnt.textContent=n+' / '+N+' réponses';}};
const remplir=()=>{{for(const it of document.querySelectorAll('.item')){{const k=it.dataset.n;const r=etat[k]||{{}};
 for(const x of it.querySelectorAll('input[type=radio]')){{x.checked=(r.v===x.value);
  x.onchange=()=>{{etat[k]={{...(etat[k]||{{}}),v:x.value}};sauver();maj()}}}}
 const c=it.querySelector('.com');c.value=r.c||'';c.oninput=()=>{{etat[k]={{...(etat[k]||{{}}),c:c.value}};sauver()}}}}maj()}};
cp.onclick=()=>{{zone.style.display='block';zone.value=texte();zone.select();
 try{{navigator.clipboard.writeText(zone.value).then(()=>{{cp.textContent='Copié ✓'}},()=>{{}})}}catch(e){{}}}};
dl.onclick=()=>{{const b=new Blob(['\\ufeff'+texte()],{{type:'text/csv'}});const a=document.createElement('a');
 a.href=URL.createObjectURL(b);a.download='{fichier}';a.click();}};
remplir();
if(SRV)fetch('/reponses/'+CLE).then(r=>r.ok?r.json():{{}}).then(s=>{{let ajout=false;
 for(const k in s){{if(!(etat[k]&&etat[k].v)&&s[k]){{etat[k]={{...s[k],...(etat[k]||{{}})}};ajout=true}}}}
 if(ajout){{try{{localStorage.setItem(CLE,JSON.stringify(etat))}}catch(e){{}};remplir()}}
 etat_srv.textContent=' — enregistrement dans le projet actif'}}).catch(()=>{{etat_srv.textContent=' — serveur absent : réponses gardées dans ce navigateur seulement'}});
</script>{scripts}</body></html>"""


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def kappa(paires: list[tuple[str, str]]) -> float | None:
    """Kappa de Cohen entre deux jugements oui / non."""
    n = len(paires)
    if not n:
        return None
    po = sum(a == b for a, b in paires) / n
    pa = sum(a == "oui" for a, _ in paires) / n
    pb = sum(b == "oui" for _, b in paires) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def mesurer(cle: list[dict], reponses: dict[int, tuple[str, str]]) -> dict:
    out = {"vues": {}, "incertain": 0, "sans_reponse": 0}
    for v in PARTS:
        items = [c for c in cle if c["vue"] == v]
        rep = [reponses.get(int(c["num"]), ("", ""))[0] for c in items]
        oui, non = rep.count("oui"), rep.count("non")
        out["vues"][v] = {"paires": len(items), "oui": oui, "non": non, "incertain": rep.count("incertain"),
                          "part_oui": oui / (oui + non) if oui + non else None, "wilson": wilson(oui, oui + non)}
    outil = {"variation": "oui", "formule": "non"}
    paires = [(outil[c["vue"]], reponses[int(c["num"])][0]) for c in cle
              if c["vue"] in outil and reponses.get(int(c["num"]), ("",))[0] in ("oui", "non")]
    out["kappa"] = kappa(paires)
    out["incertain"] = sum(1 for r in reponses.values() if r[0] == "incertain")
    out["sans_reponse"] = sum(1 for c in cle if not reponses.get(int(c["num"]), ("",))[0])
    out["desaccords"] = [{**c, "reponse": reponses[int(c["num"])][0], "commentaire": reponses[int(c["num"])][1]}
                         for c in cle if c["vue"] in outil and reponses.get(int(c["num"]), ("",))[0] in ("oui", "non")
                         and reponses[int(c["num"])][0] != outil[c["vue"]]]
    return out


def page_resultats(res: dict, cle: list[dict], reponses: dict, fiches: list[dict]) -> str:
    """Page des résultats ; la dernière partie (bloc commun, marque) est une observation faite après coup (M-31)."""
    from .pages import barres, page as page_etude
    vues = ["variation", "a_verifier", "formule"]
    g1 = barres([VUES_NOMS[v] for v in vues],
                [("oui", [res["vues"][v]["oui"] for v in vues], "var(--s3)"),
                 ("non", [res["vues"][v]["non"] for v in vues], "var(--s2)"),
                 ("incertain", [res["vues"][v]["incertain"] for v in vues], "var(--grey)")],
                "Vos réponses selon la vue de l'outil")
    info = {(f["texte_a"], f["texte_b"]): f for f in fiches}

    def bloc(c):
        f = info.get((c["texte_a"], c["texte_b"]), {})
        return max([int(x) for x in str(f.get("suites", "")).split()] or [0])
    form = [c for c in cle if c["vue"] == "formule"]
    rep = lambda c: reponses[int(c["num"])][0]  # noqa: E731
    g2 = barres(["bloc commun de 3 mots ou plus", "bloc commun de 2 mots"],
                [(r, [sum(1 for c in form if rep(c) == r and (bloc(c) >= 3) == b) for b in (True, False)], col)
                 for r, col in (("oui", "var(--s3)"), ("non", "var(--s2)"), ("incertain", "var(--grey)"))],
                "Vue « formule » : vos réponses selon le plus long bloc commun")
    lignes = "".join(f"<tr><td class='n'>{c['num']}</td><td>{E(VUES_NOMS[c['vue']])}</td><td>{E(c['reponse'])}</td>"
                     f"<td class='ar'>{E(c['texte_a'])}<br><span class='refs'>{E(c['refs_a'])}</span></td>"
                     f"<td class='ar'>{E(c['texte_b'])}<br><span class='refs'>{E(c['refs_b'])}</span></td>"
                     f"<td class='n'>{bloc(c)}</td></tr>" for c in res["desaccords"])
    lw = lambda v: f"{100 * res['vues'][v]['wilson'][0]:.0f}–{100 * res['vues'][v]['wilson'][1]:.0f} %"  # noqa: E731
    pc = lambda v: "—" if res["vues"][v]["part_oui"] is None else f"{100 * res['vues'][v]['part_oui']:.0f} %"  # noqa: E731
    tab = "".join(f"<tr><td>{E(VUES_NOMS[v])}</td><td class='n'>{res['vues'][v]['paires']}</td><td class='n'>{res['vues'][v]['oui']}</td>"
                  f"<td class='n'>{res['vues'][v]['non']}</td><td class='n'>{res['vues'][v]['incertain']}</td><td class='n'>{pc(v)}</td>"
                  f"<td class='n'>{lw(v)}</td></tr>" for v in vues)
    corps = f"""
<h1>Validation à l'aveugle : les résultats</h1>
<p>M-31. 100 paires (segments) tirées au sort dans trois vues, mêlées, jugées par l'auteur sans savoir d'où elles venaient :
« ces deux textes forment-ils une vraie متشابهة ? ». Mesures fixées avant le tirage.</p>
<div class='wrap'><table><tr><th>vue</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th><th>part de oui (sans incertains)</th>
<th>marge à 95 %</th></tr>{tab}</table></div>{g1}
<p>Accord entre l'outil (variation = oui, formule = non) et l'auteur, sur les réponses oui / non : kappa de Cohen
{res['kappa']:.2f}. {len(res['desaccords'])} désaccords, tous dans le même sens : des paires « formule » que l'auteur juge
متشابهة.</p>
<h2>Observation faite après coup (à confirmer)</h2>
<p>Dans la vue « formule », l'auteur dit oui quand les deux textes partagent un bloc d'au moins 3 mots identiques à la
suite, et non quand le plus long bloc commun n'a que 2 mots. Ce critère n'était pas fixé avant le tirage : il demande
une confirmation sur un autre échantillon.</p>{g2}
<h2>Les désaccords</h2>
<div class='wrap'><table><tr><th>n°</th><th>vue</th><th>réponse</th><th>texte 1</th><th>texte 2</th><th>bloc commun</th></tr>{lignes}</table></div>"""
    return page_etude("Validation : résultats", corps)


NOMS_47 = {"bases": "porte « bases »", "racines": "porte « racines »", "courte": "porte « courte »",
           "témoin variation": "témoin : variation par formes", "témoin partage faible": "témoin : partage faible"}


def intervalles(noms: list[str], parts: list[float | None], bornes: list[tuple[float, float]], titre: str,
                seuil: float = 2 / 3) -> str:
    """Part de « oui » (point) et marge à 95 % (trait) par groupe, avec la ligne de la règle (2 sur 3)."""
    W, top, lh, left, right = 640, 30, 30, 210, 20
    H = top + lh * len(noms) + 26
    x = lambda v: left + (W - left - right) * v  # noqa: E731
    out = [f"<svg class='chart' width='{W}' height='{H}' role='img' aria-label='{E(titre)}' viewBox='0 0 {W} {H}'>",
           f"<text class='t' x='0' y='14'>{E(titre)}</text>"]
    bas = top + lh * len(noms)
    for v in (0, 0.25, 0.5, 0.75, 1):
        out.append(f"<line x1='{x(v):.1f}' x2='{x(v):.1f}' y1='{top - 4}' y2='{bas}' style='stroke:var(--line)'/>"
                   f"<text x='{x(v):.1f}' y='{bas + 14}' text-anchor='middle'>{100 * v:.0f} %</text>")
    out.append(f"<line x1='{x(seuil):.1f}' x2='{x(seuil):.1f}' y1='{top - 4}' y2='{bas}' style='stroke:var(--s2);stroke-dasharray:4 3'/>"
               f"<text x='{x(seuil) + 4:.1f}' y='{top - 8}' style='fill:var(--s2)'>règle : 2 sur 3</text>")
    for i, (n, p, (a, b)) in enumerate(zip(noms, parts, bornes)):
        y = top + lh * i + lh / 2
        out.append(f"<text x='0' y='{y + 4:.1f}'>{E(n)}</text>")
        if p is None:
            continue
        col = "var(--s1)" if p >= seuil else "var(--grey)"
        out.append(f"<line x1='{x(a):.1f}' x2='{x(b):.1f}' y1='{y:.1f}' y2='{y:.1f}' style='stroke:{col};stroke-width:3;stroke-linecap:round'/>"
                   f"<circle cx='{x(p):.1f}' cy='{y:.1f}' r='6' style='fill:{col};stroke:var(--bg);stroke-width:2'>"
                   f"<title>{E(n)} · {100 * p:.0f} % (marge {100 * a:.0f}–{100 * b:.0f} %)</title></circle>"
                   f"<text x='{x(p):.1f}' y='{y - 9:.1f}' text-anchor='middle' class='t'>{100 * p:.0f} %</text>")
    out.append("</svg>")
    return f"<div class='wrap'>{''.join(out)}</div>"


def page_resultats47(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    gs = list(GROUPES_47)
    R = res["groupes"]
    g1 = barres([NOMS_47[g].replace("témoin : ", "témoin ") for g in gs],
                [("oui", [R[g]["oui"] for g in gs], "var(--s3)"), ("non", [R[g]["non"] for g in gs], "var(--s2)"),
                 ("incertain", [R[g]["incertain"] for g in gs], "var(--grey)")],
                "Vos réponses par groupe (nombre de paires)")
    g2 = intervalles([NOMS_47[g] for g in gs], [R[g]["part_oui"] for g in gs], [tuple(R[g]["wilson"]) for g in gs],
                     "Part de « oui » parmi les réponses tranchées, avec la marge à 95 %")
    pc = lambda v: "—" if v is None else f"{100 * v:.0f} %"  # noqa: E731
    dec = lambda g: ("—" if R[g]["garde"] is None else  # noqa: E731
                     ("repère" if g.startswith("témoin") else ("reste dans « variation »" if R[g]["garde"] else "passe dans « à vérifier »")))
    tab = "".join(f"<tr><td>{E(NOMS_47[g])}</td><td class='n'>{R[g]['paires']}</td><td class='n'>{R[g]['oui']}</td>"
                  f"<td class='n'>{R[g]['non']}</td><td class='n'>{R[g]['incertain']}</td><td class='n'>{pc(R[g]['part_oui'])}</td>"
                  f"<td class='n'>{100 * R[g]['wilson'][0]:.0f}–{100 * R[g]['wilson'][1]:.0f} %</td><td>{dec(g)}</td></tr>" for g in gs)
    autres = [c for c in cle if reponses.get(int(c["num"]), ("",))[0] in ("non", "incertain")]
    autres.sort(key=lambda c: (gs.index(c["groupe"]), reponses[int(c["num"])][0], int(c["num"])))
    lignes = "".join(f"<tr><td class='n'>{c['num']}</td><td>{E(NOMS_47[c['groupe']])}</td><td>{E(reponses[int(c['num'])][0])}</td>"
                     f"<td class='ar'>{E(c['texte_a'])}<br><span class='refs'>{E(c['refs_a'])}</span></td>"
                     f"<td class='ar'>{E(c['texte_b'])}<br><span class='refs'>{E(c['refs_b'])}</span></td>"
                     f"<td class='small'>{E(c.get('composition', ''))}</td></tr>" for c in autres)
    nouvelles = [g for g in gs if not g.startswith("témoin")]
    gardees = [g for g in nouvelles if R[g]["garde"]]
    temoin_ok = bool(R["témoin variation"]["garde"])
    if not temoin_ok:
        verdict = "Le témoin « variation » est lui-même sous 2 sur 3 : la règle n'est pas appliquée (M-47), on en parle d'abord."
    else:
        verdict = (f"Le témoin « variation » est au-dessus de 2 sur 3, la règle s'applique. "
                   f"{len(gardees)} porte(s) sur {len(nouvelles)} restent dans la vue « variation » : "
                   f"{', '.join(NOMS_47[g] for g in gardees) or 'aucune'}."
                   + ("" if len(gardees) == len(nouvelles) else " Les autres passent dans la vue « à vérifier »."))
    corps = f"""
<h1>Validation à l'aveugle des nouvelles portes : les résultats (M-47)</h1>
<p>80 paires tirées au sort (graine 20261127) : 20 de chaque nouvelle porte et 20 témoins, mêlées, jugées par l'auteur
sans savoir d'où elles venaient : « ces deux textes forment-ils une vraie متشابهة ? ». Règle fixée avant le tirage : une
porte reste dans la vue « variation » si au moins 2 réponses tranchées sur 3 sont « oui ».
Réponses : {sum(1 for c in cle if reponses.get(int(c['num']), ('',))[0])} sur {len(cle)}.</p>
<p><b>{E(verdict)}</b></p>
<div class='wrap'><table><tr><th>groupe</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th>
<th>part de oui (sans incertains)</th><th>marge à 95 %</th><th>décision</th></tr>{tab}</table></div>
{g2}{g1}
<p>Repères de M-31 (même question, autre échantillon) : vue « variation » 38 oui sur 38 tranchés ; vue « formule » 14 sur
21 ; vue « à vérifier » 13 sur 16. Les deux témoins de M-47 s'écartent nettement l'un de l'autre : les réponses ne sont
pas des « oui » donnés à tout.</p>
<p class='small'>Les marges sont larges (20 paires par porte) : une porte est gardée par la règle, pas mesurée au
pourcent près.</p>
<h2>Les paires jugées « non » ou « incertain », avec leur origine</h2>
<p class='small'>La clé est maintenant ouverte. La composition dit combien de mots de la paire sont identiques, ou alignés par la
base ou par la racine (M-46).</p>
<div class='wrap'><table><tr><th>n°</th><th>groupe</th><th>réponse</th><th>texte 1</th><th>texte 2</th><th>composition</th></tr>
{lignes}</table></div>"""
    return page_etude("Validation M-47 : résultats", corps)


def verdict48(res: dict) -> tuple[bool, str]:
    """Règle fixée avant le tirage (M-48 bis)."""
    b, d = res["groupes"]["bloc de 3 mots ou plus"]["part_oui"], res["groupes"]["bloc de moins de 3 mots"]["part_oui"]
    ok = b is not None and d is not None and b >= 2 / 3 and d < 0.5
    return ok, ("Le seuil de 3 mots est confirmé : la vue « partage » est scindée en « formule partagée » et « partage "
                "faible »." if ok else "Le seuil n'est pas confirmé : rien n'est appliqué, on en parle d'abord.")


def page_resultats48(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    gs = list(GROUPES_48)
    R = res["groupes"]
    ok, verdict = verdict48(res)
    m = [R[g]["paires"] - R[g]["oui"] - R[g]["non"] - R[g]["incertain"] for g in gs]
    pire_b = R[gs[0]]["oui"] / (R[gs[0]]["oui"] + R[gs[0]]["non"] + m[0]) if R[gs[0]]["oui"] + R[gs[0]]["non"] + m[0] else 0
    pire_d = (R[gs[1]]["oui"] + m[1]) / (R[gs[1]]["oui"] + R[gs[1]]["non"] + m[1]) if R[gs[1]]["oui"] + R[gs[1]]["non"] + m[1] else 1
    robuste = ("" if not sum(m) else
               f"Les {sum(m)} paires sans réponse ne changent pas la décision : même comptées toutes dans le sens contraire, "
               f"les parts seraient {100 * pire_b:.0f} % et {100 * pire_d:.0f} %." if ok and pire_b >= 2 / 3 and pire_d < 0.5 else
               f"Attention : {sum(m)} paires sans réponse pourraient changer la décision.")
    g1 = intervalles(gs, [R[g]["part_oui"] for g in gs], [tuple(R[g]["wilson"]) for g in gs],
                     "Part de « oui » parmi les réponses tranchées, avec la marge à 95 %")
    g2 = barres(gs, [("oui", [R[g]["oui"] for g in gs], "var(--s3)"), ("non", [R[g]["non"] for g in gs], "var(--s2)"),
                     ("incertain", [R[g]["incertain"] for g in gs], "var(--grey)"),
                     ("sans réponse", [R[g]["paires"] - R[g]["oui"] - R[g]["non"] - R[g]["incertain"] for g in gs], "var(--line)")],
                "Vos réponses par groupe (nombre de paires)")
    tab = "".join(f"<tr><td>{E(g)}</td><td class='n'>{R[g]['paires']}</td><td class='n'>{R[g]['oui']}</td><td class='n'>{R[g]['non']}</td>"
                  f"<td class='n'>{R[g]['incertain']}</td><td class='n'>{R[g]['paires'] - R[g]['oui'] - R[g]['non'] - R[g]['incertain']}</td>"
                  f"<td class='n'>{100 * R[g]['part_oui']:.0f} %</td><td class='n'>{100 * R[g]['wilson'][0]:.0f}–{100 * R[g]['wilson'][1]:.0f} %</td></tr>"
                  for g in gs)
    rp = lambda c: reponses.get(int(c["num"]), ("", ""))[0] or "sans réponse"  # noqa: E731
    autres = sorted((c for c in cle if (c["groupe"] == gs[0] and rp(c) != "oui") or (c["groupe"] == gs[1] and rp(c) != "non")),
                    key=lambda c: (gs.index(c["groupe"]), rp(c), int(c["num"])))
    lignes = "".join(f"<tr><td class='n'>{c['num']}</td><td>{E(c['groupe'])}</td><td>{E(rp(c))}</td>"
                     f"<td class='ar'>{E(c['texte_a'])}<br><span class='refs'>{E(c['refs_a'])}</span></td>"
                     f"<td class='ar'>{E(c['texte_b'])}<br><span class='refs'>{E(c['refs_b'])}</span></td>"
                     f"<td class='n'>{_bloc(c)}</td></tr>" for c in autres)
    corps = f"""
<h1>Second échantillon à l'aveugle : le seuil de 3 mots (M-48 bis)</h1>
<p>40 paires de la vue « partage » (portes 1 et 2, moins de la moitié de mots identiques), aucune déjà jugée en M-31 ou
M-47 : 20 dont les deux textes partagent un bloc d'au moins 3 mots identiques à la suite, 20 dont le bloc commun est plus
court. Règle fixée avant le tirage : seuil confirmé si au moins 2 réponses tranchées sur 3 sont « oui » dans le premier
groupe et moins de la moitié dans le second. Réponses : {40 - res['sans_reponse']} sur 40.</p>
<p><b>{E(verdict)}</b> {robuste}</p>
<div class='wrap'><table><tr><th>groupe</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th><th>sans réponse</th>
<th>part de oui</th><th>marge à 95 %</th></tr>{tab}</table></div>
{g1}{g2}
<p>Repère de M-47 : le témoin « partage faible » (bloc de moins de 3 mots) avait eu 3 « oui » sur 8. Réunis, les deux
échantillons donnent 10 « oui » sur 24 réponses tranchées pour les paires à bloc court.</p>
<h2>Les paires qui ne suivent pas le seuil, avec leur plus long bloc commun</h2>
<p class='small'>Bloc de 3 mots ou plus jugé autrement que « oui », bloc plus court jugé autrement que « non ».</p>
<div class='wrap'><table><tr><th>n°</th><th>groupe</th><th>réponse</th><th>texte 1</th><th>texte 2</th><th>bloc commun</th></tr>
{lignes}</table></div>"""
    return page_etude("Validation M-48 bis : résultats", corps)


# ---------------------------------------------------------------- M-63 : rejugement à l'aveugle et zone incertaine

GRAINE_63 = 20261203
PAR_REPONSE_63 = 5            # paires rejugées par validation et par ancienne réponse
ZONE_63 = 22                  # paires nouvelles de la zone incertaine (M-59 (3))
REPONSES = ("oui", "non", "incertain")
CHAMPS_63 = ["num", "origine", "validation", "num_ancien", "reponse_ancienne", "commentaire_ancien", "zone_incertaine",
             "vue_m59", "texte_a", "refs_a", "texte_b", "refs_b"]


def anciennes_reponses() -> list[dict]:
    """Les paires des quatre validations (M-31, M-47, M-48 bis, M-50) et la réponse donnée alors."""
    from .tableau import VALIDATIONS as ANCIENNES
    out = []
    for nom, cle_p, rep_p in ANCIENNES:
        rep = {int(z["num"]): (z["reponse"].strip(), z.get("commentaire", "")) for z in _lire_csv(rep_p)}
        for c in _lire_csv(cle_p):
            r, com = rep.get(int(c["num"]), ("", ""))
            out.append({"validation": nom, "num_ancien": int(c["num"]), "reponse_ancienne": r, "commentaire_ancien": com,
                        "texte_a": c["texte_a"], "refs_a": c["refs_a"], "texte_b": c["texte_b"], "refs_b": c["refs_b"]})
    return out


def _paire(x: dict) -> frozenset:
    return frozenset((x["texte_a"], x["texte_b"]))


def tirer63(anciennes: list[dict], typologie: list[dict], graine: int = GRAINE_63,
            par_reponse: int = PAR_REPONSE_63, zone_n: int = ZONE_63) -> list[dict]:
    """Règle de M-63 : par validation et par ancienne réponse, `par_reponse` paires (toutes s'il y en a moins) ; puis
    `zone_n` paires jamais jugées de la zone incertaine ; le tout mêlé."""
    from . import tableau as TB
    rng = random.Random(graine)
    par_textes = {_paire(x): x for x in typologie}
    noms = list(dict.fromkeys(a["validation"] for a in anciennes))
    choix, pris = [], set()
    for nom in noms:
        for r in REPONSES:
            cands = [a for a in anciennes if a["validation"] == nom and a["reponse_ancienne"] == r]
            for a in rng.sample(cands, min(par_reponse, len(cands))):
                if _paire(a) in pris:                     # une paire jugée dans deux validations n'est montrée qu'une fois
                    continue
                pris.add(_paire(a))
                choix.append({**a, "origine": "rejugée"})
    deja = {_paire(a) for a in anciennes}
    zone = sorted((x for x in typologie if TB.zone_incertaine(x) and _paire(x) not in deja),
                  key=lambda x: (x["texte_a"], x["texte_b"]))
    for x in rng.sample(zone, min(zone_n, len(zone))):
        choix.append({"origine": "zone incertaine", "validation": "", "num_ancien": "", "reponse_ancienne": "",
                      "commentaire_ancien": "", "texte_a": x["texte_a"], "refs_a": x["refs_a"], "texte_b": x["texte_b"],
                      "refs_b": x["refs_b"]})
    for c in choix:
        x = par_textes.get(_paire(c))
        c["zone_incertaine"] = "oui" if x and TB.zone_incertaine(x) else "non"
        c["vue_m59"] = TB.vue(x) if x else ""
    rng.shuffle(choix)
    for i, c in enumerate(choix, 1):
        c["num"] = i
    return choix


def kappa_k(paires: list[tuple[str, str]], cats=REPONSES) -> float | None:
    """Kappa de Cohen entre deux jugements à plusieurs réponses."""
    n = len(paires)
    if not n:
        return None
    po = sum(a == b for a, b in paires) / n
    pe = sum((sum(a == k for a, _ in paires) / n) * (sum(b == k for _, b in paires) / n) for k in cats)
    return None if pe == 1 else (po - pe) / (1 - pe)


def accord(paires: list[tuple[str, str]], poids: dict[str, float] | None = None) -> dict:
    """paires : (ancienne réponse, nouvelle) ; `poids` : part de chaque ancienne réponse dans toute la validation."""
    m = {a: {b: sum(1 for x, y in paires if x == a and y == b) for b in REPONSES} for a in REPONSES}
    tr = [(a, b) for a, b in paires if a in ("oui", "non") and b in ("oui", "non")]
    out = {"paires": len(paires), "matrice": m,
           "identiques": sum(a == b for a, b in paires), "part_identiques": None, "kappa": kappa_k(paires),
           "tranchees_deux_fois": len(tr), "meme_sens": sum(a == b for a, b in tr), "part_meme_sens": None,
           "changements": {"incertain → tranché": m["incertain"]["oui"] + m["incertain"]["non"],
                           "non → oui": m["non"]["oui"], "oui → non": m["oui"]["non"],
                           "tranché → incertain": m["oui"]["incertain"] + m["non"]["incertain"]}}
    if paires:
        out["part_identiques"] = out["identiques"] / len(paires)
    if tr:
        out["part_meme_sens"] = out["meme_sens"] / len(tr)
    if poids:
        est, tot = 0.0, 0.0
        for a, w in poids.items():
            xs = [y for x, y in paires if x == a]
            if xs:
                est += w * sum(y == a for y in xs) / len(xs)
                tot += w
        out["estimation_identiques"] = est / tot if tot else None
    return out


def mesurer63(cle: list[dict], reponses: dict[int, tuple[str, str]], anciennes: list[dict]) -> dict:
    def rep(c):
        return reponses.get(int(c["num"]), ("", ""))[0]

    noms = list(dict.fromkeys(a["validation"] for a in anciennes))
    out = {"paires": len(cle), "sans_reponse": sum(1 for c in cle if not rep(c)), "validations": {}}
    toutes = []
    for nom in noms:
        tot = [a["reponse_ancienne"] for a in anciennes if a["validation"] == nom and a["reponse_ancienne"]]
        poids = {r: tot.count(r) / len(tot) for r in REPONSES if tot.count(r)}
        ps = [(c["reponse_ancienne"], rep(c)) for c in cle if c["validation"] == nom and rep(c)]
        toutes += ps
        out["validations"][nom] = accord(ps, poids)
    out["ensemble"] = accord(toutes)
    z = [rep(c) for c in cle if c["zone_incertaine"] == "oui" and rep(c)]
    oui, non, inc = z.count("oui"), z.count("non"), z.count("incertain")
    out["zone"] = {"reponses": len(z), "oui": oui, "non": non, "incertain": inc,
                   "nouvelles": sum(1 for c in cle if c["origine"] == "zone incertaine" and rep(c)),
                   "part_oui": oui / (oui + non) if oui + non else None, "wilson": wilson(oui, oui + non),
                   "part_incertain": inc / len(z) if z else None}
    return out


def verdict63(res: dict) -> dict[str, str]:
    """Règles fixées avant le tirage (M-63)."""
    e = res["ensemble"]["part_meme_sens"]
    par_v = [v["part_meme_sens"] for v in res["validations"].values()]
    if e is None:
        r1 = "pas de paire tranchée les deux fois : rien à conclure"
    elif e >= 0.9 and all(p is None or p >= 0.75 for p in par_v):
        r1 = "les 290 jugements se cumulent"
    else:
        r1 = "les jugements se lisent par période (relectures à refaire validation par validation)"
    z = res["zone"]
    if not z["reponses"]:
        r2 = "pas de réponse dans la zone"
    elif z["part_incertain"] >= 1 / 3 or (z["part_oui"] is not None and z["part_oui"] < 2 / 3):
        r2 = "soutenue : la zone incertaine deviendrait la vue « à vérifier »"
    else:
        r2 = "non soutenue : la zone reste dans la vue 1"
    return {"R1 (cumuler ou lire par période)": r1, "R2 (zone incertaine, M-59 (3))": r2}


COUL_63 = {"oui": "var(--s3)", "non": "var(--s2)", "incertain": "var(--grey)"}


def barres63(res: dict) -> str:
    """Graphique de M-63 : pour chaque ancienne réponse (toutes validations, puis validation par validation), ce
    qu'elle est devenue ; une dernière barre pour la zone incertaine. Barres empilées, en part des paires."""
    lignes = []
    for nom, a in [("toutes", res["ensemble"])] + list(res["validations"].items()):
        for r in REPONSES:
            lignes.append((f"{nom} · {r}", a["matrice"][r], nom == "toutes"))
    z = res["zone"]
    lignes.append(("zone incertaine", {k: z[k] for k in REPONSES}, True))
    G, L, H, ECART = 150, 420, 16, 5
    y, svg = 22, ""
    for k, (lab, m, fort) in enumerate(lignes):
        if k and (k % 3 == 0):
            y += 8
        n = sum(m.values())
        x = G
        svg += (f"<text x='{G - 6}' y='{y + 12}' text-anchor='end' class='{'t' if fort else ''}'>{E(lab)} "
                f"({n})</text>")
        for r in REPONSES:
            if not m[r]:
                continue
            w = L * m[r] / n
            svg += (f"<rect x='{x:.1f}' y='{y}' width='{w:.1f}' height='{H}' style='fill:{COUL_63[r]}'>"
                    f"<title>{E(lab)} → {r} : {m[r]}</title></rect>")
            if w > 16:
                svg += f"<text x='{x + w / 2:.1f}' y='{y + 12}' text-anchor='middle' style='fill:#fff'>{m[r]}</text>"
            x += w
        y += H + ECART
    for q in (0, .5, 1):
        svg += (f"<line x1='{G + L * q}' x2='{G + L * q}' y1='16' y2='{y}' style='stroke:var(--line)'/>"
                f"<text x='{G + L * q}' y='12' text-anchor='middle'>{100 * q:.0f} %</text>")
    leg = "".join(f"<span style='display:inline-block;width:11px;height:11px;margin:0 4px 0 12px;"
                  f"background:{COUL_63[r]}'></span>{r}" for r in REPONSES)
    return (f"<p class='small'>Ligne : l'ancienne réponse (entre parenthèses, le nombre de paires) ; couleur : la "
            f"nouvelle réponse. {leg}</p><svg class='chart' viewBox='0 0 {G + L + 26} {y + 4}' "
            f"style='max-width:{G + L + 26}px;width:100%'>{svg}</svg>")


def page_resultats63(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import page as page_etude
    v = verdict63(res)

    def pc(x):
        return "—" if x is None else f"{100 * x:.0f} %"

    lignes = ""
    for nom, a in list(res["validations"].items()) + [("toutes", res["ensemble"])]:
        ch = a["changements"]
        kap = "—" if a["kappa"] is None else f"{a['kappa']:.2f}"
        lignes += (f"<tr><th>{E(nom)}</th><td class='n'>{a['paires']}</td><td class='n'>{pc(a['part_identiques'])}</td>"
                   f"<td class='n'>{pc(a.get('estimation_identiques'))}</td><td class='n'>{kap}</td>"
                   f"<td class='n'>{a['meme_sens']} / {a['tranchees_deux_fois']} ({pc(a['part_meme_sens'])})</td>"
                   + "".join(f"<td class='n'>{ch[k]}</td>" for k in ch) + "</tr>")
    mats = ""
    for nom, a in res["validations"].items():
        m = a["matrice"]
        corps_m = "".join(f"<tr><th>{r}</th>" + "".join(
            f"<td class='n' style='background:color-mix(in srgb, var(--s1) {50 if r == s and m[r][s] else 0}%, "
            f"transparent)'>{m[r][s]}</td>" for s in REPONSES) + "</tr>" for r in REPONSES)
        mats += (f"<div style='display:inline-block;margin:0 18px 12px 0;vertical-align:top'><p class='small'><b>{E(nom)}"
                 f"</b> (ligne : ancienne réponse ; colonne : nouvelle)</p><table><tr><th></th>"
                 + "".join(f"<th>{r}</th>" for r in REPONSES) + f"</tr>{corps_m}</table></div>")
    chang = ""
    for c in cle:
        r, com = reponses.get(int(c["num"]), ("", ""))
        if c["origine"] == "rejugée" and r and r != c["reponse_ancienne"]:
            chang += (f"<tr><td class='small'>{E(c['validation'])} n° {E(c['num_ancien'])}</td>"
                      f"<td>{E(c['reponse_ancienne'])}<div class='small'>{E(c['commentaire_ancien'])}</div></td>"
                      f"<td>{E(r)}<div class='small'>{E(com)}</div></td>"
                      f"<td class='ar'>{E(c['texte_a'])}<div class='refs'>{E(c['refs_a'])}</div>{E(c['texte_b'])}"
                      f"<div class='refs'>{E(c['refs_b'])}</div></td></tr>")
    z = res["zone"]
    corps = f"""
<h1>Vos jugements évoluent-ils ? Les résultats (M-63)</h1>
<p>{res['paires']} paires : des paires déjà jugées dans M-31, M-47, M-48 bis et M-50, rejugées sans le savoir, et des
paires nouvelles de la zone incertaine (M-59 (3)). Sans réponse : {res['sans_reponse']}. L'échantillon est tiré par
ancienne réponse (5 oui, 5 non, 5 incertains par validation) : la part brute de réponses identiques décrit cet
échantillon ; l'estimation la ramène à la part de chaque réponse dans toute la validation.</p>
<h2>Règles fixées avant le tirage</h2>
<ul>{''.join(f'<li><b>{E(k)}</b> : {E(x)}</li>' for k, x in v.items())}</ul>
<h2>L'accord entre l'ancien et le nouveau jugement</h2>
<div class='wrap'><table><tr><th>validation</th><th>paires</th><th>réponses identiques</th><th>estimation pour toute la
validation</th><th>kappa</th><th>même sens (tranchées les deux fois)</th>{''.join(f'<th>{E(k)}</th>' for k in res['ensemble']['changements'])}</tr>
{lignes}</table></div>
<h2>Ce que chaque ancienne réponse est devenue</h2>
{barres63(res)}
{mats}
<h2>La zone incertaine</h2>
<p>{z['reponses']} réponses ({z['nouvelles']} paires nouvelles, les autres rejugées) : {z['oui']} oui, {z['non']} non,
{z['incertain']} incertains ; part de oui parmi les tranchées {pc(z['part_oui'])} (marge de Wilson
{pc(z['wilson'][0])} à {pc(z['wilson'][1])}) ; part d'incertains {pc(z['part_incertain'])}.</p>
<h2>Les paires dont la réponse a changé</h2>
<div class='wrap'><table><tr><th>d'où</th><th>avant</th><th>maintenant</th><th>la paire</th></tr>{chang}</table></div>
<p class='small'>Clé : <code>tables/validation_m63_cle.csv</code> ; mesures : <code>tables/validation_m63_resultats.json</code>.
Description de vos jugements, pas du Coran.</p>"""
    return page_etude("Validation M-63 : résultats", corps)


# M-67 : revoir les décisions prises sur vos anciens jugements (seuil de 3 mots de M-48 bis) et le squelette (M-66)
GRAINE_67 = 20261205
_SQ = lambda x: x.get("sans_mot_ancre") == "1" and x.get("croisee") == "0"  # noqa: E731
_VAR = lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) >= 0.5  # noqa: E731
GROUPES_67 = {      # groupe -> (source, critère, nombre de paires) ; tirés dans cet ordre, sans doublon
    "G3 squelette enrichi": ("squelettes", lambda x: _SQ(x) and int(x["mots_ajoutes"]) >= 1 and " … " in x["squelette"], 15),
    "G5 squelette non enrichi": ("squelettes", lambda x: _SQ(x) and x["mots_ajoutes"] == "0", 15),
    "G1 partage faible": ("fiches", lambda f: _PARTAGE(f) and _bloc(f) < 3, 20),
    "G2 formule partagée": ("fiches", lambda f: _PARTAGE(f) and _bloc(f) >= 3, 20),
    "G4 témoin variation": ("fiches", _VAR, 10),
}
CHAMPS_67 = ["num", "groupe", "texte_a", "refs_a", "texte_b", "refs_b", "partie_commune", "squelette", "mots_ajoutes",
             "porte", "degre", "suites"]
CLES_JUGEES = ("validation_cle.csv", "validation_m47_cle.csv", "validation_m48_cle.csv", "validation_m50_cle.csv",
               "validation_m63_cle.csv")


def deja_jugees(tables) -> set[frozenset]:
    return {_paire(c) for nom in CLES_JUGEES if (tables / nom).exists() for c in _lire_csv(tables / nom)}


def squelettes_et_paires(typologie: list[dict], squel: list[dict]) -> list[dict]:
    """Les deux tables ont les paires dans le même ordre (`squelettes.py` écrit une ligne par ligne de la typologie)."""
    assert len(typologie) == len(squel)
    out = []
    for t, s in zip(typologie, squel):
        assert (t["texte_a"], t["texte_b"]) == (s["texte_a"], s["texte_b"])
        out.append({**t, **s})
    return out


def tirer67(sources: dict[str, list[dict]], deja: set[frozenset], graine: int = GRAINE_67,
            groupes: dict = GROUPES_67) -> list[dict]:
    rng = random.Random(graine)
    pris, choix = set(deja), []
    for g, (src, crit, n) in groupes.items():
        cands = {}
        for x in sources[src]:
            k = _paire(x)
            if k not in pris and k not in cands and crit(x):
                cands[k] = x
        for x in rng.sample(sorted(cands.values(), key=lambda x: (x["texte_a"], x["texte_b"])), min(n, len(cands))):
            pris.add(_paire(x))
            choix.append({**x, "groupe": g})
    rng.shuffle(choix)
    for i, c in enumerate(choix, 1):
        c["num"] = i
    return choix


def verdict67(res: dict) -> dict[str, str]:
    """Règles fixées avant le tirage (M-67)."""
    R = res["groupes"]
    p = lambda g: R[g]["part_oui"]  # noqa: E731
    t = p("G4 témoin variation")
    if t is None or t < 2 / 3:
        x = "le témoin « variation » est sous 2 sur 3 : rien n'est appliqué, on en parle d'abord"
        return {"R1 (M-48 bis revue)": x, "R2 (le squelette, M-66)": x}
    g1, g2, g3, g5 = p("G1 partage faible"), p("G2 formule partagée"), p("G3 squelette enrichi"), p("G5 squelette non enrichi")
    if g1 is None or g2 is None:
        r1 = "pas assez de réponses tranchées"
    elif g2 >= 2 / 3 and g1 < 1 / 2:
        r1 = "la décision tient : « formule partagée » et « partage faible » restent séparées"
    elif g1 >= 2 / 3:
        r1 = ("la scission ne suit plus votre jugement : proposition de fondre « partage faible » dans « formule "
              "partagée » (à vous de trancher)")
    else:
        r1 = "la scission tient, avec la note « zone où l'identité des mots ne décide pas »"
    if g3 is None or g5 is None:
        r2 = "pas assez de réponses tranchées"
    elif g3 >= 2 / 3 and g3 - g5 >= 0.20:
        r2 = ("le squelette sépare vos réponses : proposition de le donner à chaque paire de la typologie, à côté de la "
              "partie commune (à vous de trancher)")
    else:
        r2 = "le squelette ne sépare pas vos réponses : il reste une page d'exploration"
    return {"R1 (M-48 bis revue)": r1, "R2 (le squelette, M-66)": r2}


def page_resultats67(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    gs = list(GROUPES_67)
    R = res["groupes"]
    v = verdict67(res)
    g1 = intervalles(gs, [R[g]["part_oui"] for g in gs], [tuple(R[g]["wilson"]) for g in gs],
                     "Part de « oui » parmi les réponses tranchées, avec la marge à 95 %")
    g2 = barres([g.split(" ", 1)[0] for g in gs],
                [("oui", [R[g]["oui"] for g in gs], "var(--s3)"), ("non", [R[g]["non"] for g in gs], "var(--s2)"),
                 ("incertain", [R[g]["incertain"] for g in gs], "var(--grey)")],
                "Vos réponses par groupe (nombre de paires)")
    pc = lambda x: "—" if x is None else f"{100 * x:.0f} %"  # noqa: E731
    tab = "".join(f"<tr><td>{E(g)}</td><td class='n'>{R[g]['paires']}</td><td class='n'>{R[g]['oui']}</td>"
                  f"<td class='n'>{R[g]['non']}</td><td class='n'>{R[g]['incertain']}</td><td class='n'>{pc(R[g]['part_oui'])}</td>"
                  f"<td class='n'>{100 * R[g]['wilson'][0]:.0f}–{100 * R[g]['wilson'][1]:.0f} %</td></tr>" for g in gs)
    autres = [c for c in cle if reponses.get(int(c["num"]), ("",))[0] in ("non", "incertain")]
    autres.sort(key=lambda c: (gs.index(c["groupe"]), reponses[int(c["num"])][0], int(c["num"])))
    lignes = "".join(
        f"<tr><td class='n'>{c['num']}</td><td>{E(c['groupe'])}</td><td>{E(reponses[int(c['num'])][0])}"
        f"<div class='small'>{E(reponses[int(c['num'])][1])}</div></td>"
        f"<td class='ar'>{E(c['texte_a'])}<div class='refs'>{E(c['refs_a'])}</div>{E(c['texte_b'])}"
        f"<div class='refs'>{E(c['refs_b'])}</div></td>"
        f"<td class='ar' style='font-size:15px'>{E(c.get('squelette', ''))}</td></tr>" for c in autres)
    corps = f"""
<h1>Revoir les décisions prises sur vos anciens jugements : les résultats (M-67)</h1>
<p>80 paires jamais jugées, tirées au sort (graine {GRAINE_67}) et mêlées : G1 « partage faible » et G2 « formule
partagée » (comme M-48 bis), G3 et G5 parmi les paires dont la partie commune n'a que des mots surveillés, avec ou sans
squelette enrichi (M-66), G4 témoins « variation ». Réponses : {len(cle) - res['sans_reponse']} sur {len(cle)}.</p>
<h2>Règles fixées avant le tirage</h2>
<ul>{''.join(f'<li><b>{E(k)}</b> : {E(x)}</li>' for k, x in v.items())}</ul>
<div class='wrap'><table><tr><th>groupe</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th>
<th>part de oui (sans incertains)</th><th>marge à 95 %</th></tr>{tab}</table></div>
{g1}{g2}
<p>Repères : M-48 bis (2026-11-28) : bloc de 3 mots ou plus 15 oui sur 16 ; bloc de moins de 3 mots 7 sur 16.</p>
<h2>Les paires jugées « non » ou « incertain »</h2>
<div class='wrap'><table><tr><th>n°</th><th>groupe</th><th>réponse</th><th>la paire</th><th>squelette</th></tr>{lignes}
</table></div>
<p class='small'>Clé : <code>tables/validation_m67_cle.csv</code> ; mesures : <code>tables/validation_m67_resultats.json</code>.
Description de vos jugements, pas du Coran.</p>"""
    return page_etude("Validation M-67 : résultats", corps)


# ---------------------------------------------------------------- M-83 : les résultats (lus en M-86)

def mesurer83(cle: list[dict], reponses: dict[int, tuple[str, str]]) -> dict:
    """Chaque réponse A ou B rapportée à la lecture qu'elle désigne (la clé dit laquelle est A)."""
    out = collections.Counter()
    par_forme = collections.defaultdict(collections.Counter)
    for c in cle:
        r = reponses.get(int(c["num"]), ("", ""))[0]
        if r in ("A", "B"):
            choix = c["A_est"] if r == "A" else ("seconde lecture" if c["A_est"] == "première lecture" else "première lecture")
        else:
            choix = r or "sans réponse"
        out[choix] += 1
        par_forme["la forme change" if c["forme_1"] != c["forme_2"] else "même forme"][choix] += 1
    return {"choix": dict(out), "par_forme": {k: dict(v) for k, v in par_forme.items()}}


def page_resultats83(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    ch = res["choix"]
    cats = ["seconde lecture", "première lecture", "pareil"]
    g = barres(["même forme", "la forme change"],
               [(c, [res["par_forme"].get(k, {}).get(c, 0) for k in ("même forme", "la forme change")], col)
                for c, col in zip(cats, ("var(--s2)", "var(--s1)", "var(--grey)"))],
               "Vos choix, selon que la forme change ou non entre les deux lectures")
    par = {int(c["num"]): c for c in cle}
    com = "".join(f"<li>n° {n} ({E(par[n]['refs_a'])} / {E(par[n]['refs_b'])}) : {E(t)}</li>"
                  for n, (_, t) in sorted(reponses.items()) if t and n in par)
    corps = f"""
<h1>Validation M-83 : résultats</h1>
<p>40 paires ; pour chacune, deux écritures de ce que les deux textes ont en commun : les mots identiques seuls
(première lecture), ou avec les places de racine <code>[racine]</code> (seconde lecture), dans un ordre tiré au sort.
Question : laquelle dit le mieux ce que les deux textes ont en commun ?</p>
<p><b>Seconde lecture</b> (avec les places de racine) : <b>{ch.get('seconde lecture', 0)}</b> ; première lecture :
{ch.get('première lecture', 0)} ; pareil : {ch.get('pareil', 0)} ; sans réponse : {ch.get('sans réponse', 0)}.</p>
{g}
<p>Limite : les crochets désignent la lecture par racine ; le jugement n'est donc pas aveugle sur ce point. Il dit que
vous voyez ces places comme communes. Votre décision (M-85, M-86) : la lecture par racine va dans l'analyse, volet
indépendant des صيغ.</p>
{f"<p>Vos commentaires :</p><ul>{com}</ul>" if com else ""}
<p class='small'>Clé : <code>tables/validation_m83_cle.csv</code> ; réponses : <code>tables/validation_m83_reponses.csv</code>.
Description de vos jugements, pas du Coran.</p>"""
    return page_etude("Validation M-83 : résultats", corps)


# ---------------------------------------------------------------- M-92 : 20 paires A3, la marque « à vérifier »

GRAINE_92 = 20261214


def _courte(f: dict) -> bool:
    """La longueur des paires A3 : 10 à 12 mots pour les deux textes."""
    return 10 <= len(f["texte_a"].split()) + len(f["texte_b"].split()) <= 12


GROUPES_92 = {
    "A3 ajout ou retrait": (lambda f: _AV(f, "A3"), 20),
    "témoin variation": (lambda f: f["porte"] in ("1", "2", "1+2") and float(f["degre"]) >= 0.5 and _courte(f), 5),
}
CLES_TOUTES = CLES_JUGEES + ("validation_m67_cle.csv", "validation_m83_cle.csv")
M50_A3 = {"oui": 5, "non": 2, "incertain": 13}


def verdict92(res: dict) -> dict[str, str]:
    """Règle fixée avant le tirage (M-92), celle de M-50 appliquée à la marque « à vérifier (A3) »."""
    R = res["groupes"]
    tv, p = R["témoin variation"]["part_oui"], R["A3 ajout ou retrait"]["part_oui"]
    if tv is None or tv < 2 / 3:
        v = "rien n'est appliqué (les témoins sont sous 2 sur 3)"
    elif p is None:
        v = "pas de réponse tranchée"
    else:
        v = ("la marque « à vérifier (A3) » est retirée : ces paires construisent les familles" if p >= 2 / 3 else
             "la marque reste ; elles ne construisent pas les familles" if p < 0.5 else "la marque reste")
    g = R["A3 ajout ou retrait"]
    tranche = g["oui"] + g["non"] + g["incertain"]
    inc = g["incertain"] / tranche if tranche else 0
    return {"A3 ajout ou retrait": v, "incertains": f"{100 * inc:.0f} %" + (" (au moins un tiers : noté)" if inc >= 1 / 3 else "")}


def forme_a3(fiches: list[dict], typologie: list[dict]) -> dict:
    """M-94 : ce que les paires A3 (seule porte 3) ont en commun, lu dans leurs couleurs (M-88), sans rien calculer de
    nouveau : l'ouverture identique (les premiers mots, identiques et à la même place), puis les mots partagés plus loin,
    et si leur place diffère d'un texte à l'autre (décalée)."""
    from . import couleurs as CL
    typo = {(x["texte_a"], x["texte_b"]): x for x in typologie}
    c, ouv, mots = collections.Counter(), collections.Counter(), collections.Counter()
    for f in fiches:
        if not (f["porte"] == "3" and f.get("type") == "A3"):
            continue
        x = typo[(f["texte_a"], f["texte_b"])]
        a, b = x["texte_a"].split(), x["texte_b"].split()
        ca, cb = CL.couleurs_de(x["texte_a"], x["texte_b"], "souple") or ([], [])
        ca = [CL.sorte(t) for t in ca]
        n = 0
        while n < min(len(a), len(b)) and ca[n] in ("b", "s", "w") and a[n] == b[n]:
            n += 1
        c["paires"] += 1
        c[f"ouverture de {n} mot(s)"] += 1
        ouv[" ".join(a[:n]) or "(aucune)"] += 1
        apres = [(i, w) for i, w in enumerate(a) if i >= n and ca[i] in ("b", "s", "w")]
        c["un mot partagé après l'ouverture"] += bool(apres)
        c["mot partagé décalé"] += any(w in b and a.index(w) != b.index(w) for _, w in apres)
        c["même racine après l'ouverture"] += any(k == "r" for k in ca[n:])
        mots.update(w for _, w in apres)
    return {"comptes": dict(c), "ouvertures": ouv.most_common(10), "mots": mots.most_common(12)}


def page_resultats92(res: dict, cle: list[dict], reponses: dict) -> str:
    from .pages import barres, page as page_etude
    gs = list(GROUPES_92)
    R = res["groupes"]
    dec = verdict92(res)

    def pc(v):
        return "—" if v is None else f"{100 * v:.0f} %"
    tab = "".join(f"<tr><td>{E(g)}</td><td class='n'>{R[g]['paires']}</td><td class='n'>{R[g]['oui']}</td>"
                  f"<td class='n'>{R[g]['non']}</td><td class='n'>{R[g]['incertain']}</td><td class='n'>{pc(R[g]['part_oui'])}</td>"
                  f"<td class='n'>{100 * R[g]['wilson'][0]:.0f}–{100 * R[g]['wilson'][1]:.0f} %</td></tr>" for g in gs)
    g1 = barres(["A3, M-50 (2026-11-28)", "A3, M-92", "témoins, M-92"],
                [("oui", [M50_A3["oui"], R[gs[0]]["oui"], R[gs[1]]["oui"]], "var(--s3)"),
                 ("non", [M50_A3["non"], R[gs[0]]["non"], R[gs[1]]["non"]], "var(--s2)"),
                 ("incertain", [M50_A3["incertain"], R[gs[0]]["incertain"], R[gs[1]]["incertain"]], "var(--grey)")],
                "Vos réponses (nombre de paires) ; M-50 pour mémoire, d'autres paires A3")
    com = "".join(f"<li>n° {n} : {E(c)}</li>" for n, (_, c) in sorted(reponses.items()) if c)
    corps = f"""
<style>.alerte{{border-left:4px solid var(--s2);padding:4px 10px;background:var(--soft)}}
.ex{{border-left:3px solid var(--line);padding:4px 10px;margin:10px 0}}.ex .t{{font-size:19px;line-height:1.9}}</style>
<h1>Validation M-92 : résultats</h1>
<p>20 paires A3 (seule porte 3, ajout ou retrait ; jamais jugées) et 5 témoins « variation » de même longueur, mêlés.
Question : « ces deux textes forment-ils une vraie متشابهة ? ». Règle fixée avant le tirage (M-92).</p>
<div class='wrap'><table><tr><th>groupe</th><th>paires</th><th>oui</th><th>non</th><th>incertain</th><th>oui parmi les
tranchées</th><th>marge à 95 %</th></tr>{tab}</table></div>
{g1}
<p><b>Selon la lettre de la règle</b> : {E(dec['A3 ajout ou retrait'])}. Incertains parmi les A3 : {E(dec['incertains'])}.</p>
<p class='alerte'><b>Lecture</b> : la lettre de la règle repose sur {R[gs[0]]['oui'] + R[gs[0]]['non']} réponse(s)
tranchée(s) sur {R[gs[0]]['paires']} (marge de {100 * R[gs[0]]['wilson'][0]:.0f} à {100 * R[gs[0]]['wilson'][1]:.0f} %) ;
{R[gs[0]]['incertain']} paires sont « incertaines ». La même règle (M-50, M-92) dit qu'au-delà d'un tiers d'incertains, ces
paires ne relèvent pas d'un oui ou d'un non. Le jugement ne tranche donc pas ; la décision vous revient (M-94).</p>
{_forme_a3_html(res.get('forme_a3'))}
<h2>Les 25 paires, en couleur, avec vos réponses</h2>
{_paires92(cle, reponses)}
<p class='small'>Clé : <code>tables/validation_m92_cle.csv</code> ; réponses : <code>tables/validation_m92_reponses.csv</code>.
Description de vos jugements, pas du Coran.</p>"""
    return page_etude("Validation M-92 : résultats", corps)


def _forme_a3_html(fa: dict | None) -> str:
    from .pages import barres
    if not fa:
        return ""
    c = fa["comptes"]
    g = barres([w for w, _ in fa["mots"]], [("paires", [v for _, v in fa["mots"]], "var(--s3)")],
               "Le mot partagé après l'ouverture (toutes les paires A3)", hauteur=170)
    ouv = "".join(f"<tr><td class='ar'>{E(o)}</td><td class='n'>{v}</td></tr>" for o, v in fa["ouvertures"])
    return f"""<h2>Ce que les paires A3 ont en commun (toutes, pas seulement les 20 jugées)</h2>
<p>Lu dans les couleurs des {c.get('paires', 0)} paires A3, sans nouveau calcul. Une <b>ouverture identique de deux mots</b>
dans {c.get('ouverture de 2 mot(s)', 0)} paires (tableau ci-dessous ; « aucune » : la paire finit pareil au lieu de
commencer pareil) ; puis <b>un mot partagé</b> plus loin dans
{c.get("un mot partagé après l'ouverture", 0)} paires, <b>décalé</b> (pas à la même place d'un texte à l'autre) dans
{c.get('mot partagé décalé', 0)} ; tout le reste diffère (aucun couple de même racine après l'ouverture :
{c.get("même racine après l'ouverture", 0)}). Exemple : <bdi class='ar'>و كَان ٱللَّه عَلِيما حَكِيما</bdi> /
<bdi class='ar'>و كَان عِند ٱللَّه وَجِيها</bdi>.</p>
<div style='display:flex;gap:30px;flex-wrap:wrap;align-items:flex-start'>
<div><table><tr><th>l'ouverture</th><th>paires</th></tr>{ouv}</table></div><div>{g}</div></div>"""


def _paires92(cle: list[dict], reponses: dict) -> str:
    from . import couleurs as CL
    out = []
    for c in sorted(cle, key=lambda c: int(c["num"])):
        r, t = reponses.get(int(c["num"]), ("", ""))
        ha, hb = CL.paire_html(c["texte_a"], c["texte_b"])
        out.append(f"<div class='ex'><div class='small'>n° {c['num']} · {E(c['groupe'])} · votre réponse : <b>{E(r or '—')}</b>"
                   f"{(' · « ' + E(t) + ' »') if t else ''}</div><div class='ar t'>{ha}</div><div class='refs'>{E(c['refs_a'])}</div>"
                   f"<div class='ar t'>{hb}</div><div class='refs'>{E(c['refs_b'])}</div></div>")
    return CL.LEGENDE + "".join(out)


VALIDATIONS = [   # (journal, page à remplir, clé de stockage, nombre de paires, page des résultats, objet)
    ("M-92", "validation_m92.html", "validation_m92", 25, "validation_m92_resultats.html",
     "les paires A3 (seule porte 3, ajout ou retrait) : la marque « à vérifier » reste-t-elle ? avec des témoins de même longueur"),
    ("M-83", "validation_m83.html", "validation_m83", 40, "validation_m83_resultats.html",
     "la seconde lecture de la forme : deux écritures de la partie commune (A, B), laquelle dit le mieux ce qui est commun"),
    ("M-67", "validation_m67.html", "validation_m67", 80, "validation_m67_resultats.html",
     "revoir le seuil de 3 mots (partage faible, formule partagée) avec vos jugements d'aujourd'hui ; le squelette (M-66)"),
    ("M-63", "validation_m63.html", "validation_m63", 80, "validation_m63_resultats.html",
     "vos jugements évoluent-ils ? des paires déjà jugées (rejugées sans le savoir), mêlées à des paires de la zone incertaine"),
    ("M-50", "validation_m50.html", "validation_m50", 70, "validation_m50_resultats.html",
     "la vue « à vérifier », par sous-type (plusieurs changements, un mot déplacé, ajout ou retrait), avec des témoins"),
    ("M-48 bis", "validation_m48.html", "validation_m48", 40, "validation_m48_resultats.html",
     "le seuil de 3 mots de la formule : paires de la vue « partage », bloc commun de 3 mots ou plus, ou moins"),
    ("M-47", "validation_m47.html", "validation_m47", 80, "validation_m47_resultats.html",
     "les nouvelles portes « bases », « racines », « courte », avec des témoins"),
    ("M-31", "validation_100.html", "validation_m31", 100, "validation_resultats.html",
     "les trois vues de la porte : variation, formule (aujourd'hui « partage »), à vérifier"),
]


def page_validations() -> str:
    """Page d'entrée des validations à l'aveugle ; le nombre de réponses enregistrées se lit en direct (serveur)."""
    from .pages import page as page_etude
    lignes = []
    for j, pg, cle, n, res, objet in VALIDATIONS:
        fait = (SORTIES / res).exists()
        etat = "résultats faits" if fait else f"<span class='nrep' data-cle='{cle}' data-n='{n}'>à juger</span>"
        lien_res = f"<a href='{res}'>résultats</a>" if fait else "—"
        lignes.append(f"<tr><td>{E(j)}</td><td><a href='{pg}'><b>{E(pg)}</b></a></td><td class='n'>{n}</td>"
                      f"<td>{E(objet)}</td><td>{etat}</td><td>{lien_res}</td></tr>")
    corps = f"""
<h1>Validations à l'aveugle</h1>
<p>Chaque page présente des paires mêlées, sans dire d'où elles viennent ; le plus souvent, une seule question :
« ces deux textes forment-ils une vraie متشابهة ? » (M-83 pose une autre question, dite dans sa page). Ouvertes à l'adresse <code>http://127.0.0.1:8765/…</code> (le fichier
<code>ouvrir_pages.bat</code>, ou Claude Code), les pages enregistrent chaque réponse dans le projet dès qu'elle est
donnée : il suffit de dire à Claude Code que c'est fini.</p>
<div class='wrap'><table><tr><th>journal</th><th>page à remplir</th><th>paires</th><th>objet</th><th>état</th><th></th></tr>
{''.join(lignes)}</table></div>
<script>
if(location.protocol.startsWith('http'))for(const s of document.querySelectorAll('.nrep'))
 fetch('/reponses/'+s.dataset.cle).then(r=>r.json()).then(e=>{{const k=Object.values(e).filter(x=>x&&x.v).length;
 s.textContent=k+' / '+s.dataset.n+' réponses enregistrées'+(k==+s.dataset.n?' — fini, à dire à Claude Code':'')}}).catch(()=>{{}});
</script>"""
    return page_etude("Validations", corps)


def ecrire_validations() -> None:
    (SORTIES / "validations.html").write_text(page_validations(), encoding="utf-8")


def _lire_csv(chemin) -> list[dict]:
    with open(chemin, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main(argv: list[str]) -> None:
    tables = SORTIES / "tables"
    if argv[:1] == ["tirer"]:
        choix = tirer(_lire_csv(tables / "fiches_souple.csv"))
        (SORTIES / "validation_100.html").write_text(page(choix), encoding="utf-8")
        with open(tables / "validation_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["num", "vue", "texte_a", "refs_a", "texte_b", "refs_b", "degre", "zones", "porte"])
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c[k] for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_100.html")
    elif argv[:1] == ["lire"] and len(argv) == 2:
        cle = _lire_csv(tables / "validation_cle.csv")
        rep = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(argv[1])}
        res = mesurer(cle, rep)
        (tables / "validation_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({k: v for k, v in res.items() if k != "desaccords"}, ensure_ascii=False, indent=1))
        print("désaccords :", len(res["desaccords"]))
        (SORTIES / "validation_resultats.html").write_text(
            page_resultats(res, cle, rep, _lire_csv(tables / "fiches_souple.csv")), encoding="utf-8")
    elif argv[:1] == ["tirer47"]:
        from .pages import SCRIPTS
        choix = tirer_groupes(_lire_csv(tables / "fiches_souple.csv"))
        (SORTIES / "validation_m47.html").write_text(
            page(choix, "Validation à l'aveugle — 80 paires (M-47)", "validation_m47", "validation_m47_reponses.csv",
                 "validation_m47_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m47_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["num", "groupe", "porte", "texte_a", "refs_a", "texte_b", "refs_b", "degre",
                                              "zones", "composition"])
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m47.html")
    elif argv[:1] == ["tirer48"]:
        from .pages import SCRIPTS
        deja = {(c["texte_a"], c["texte_b"]) for nom in ("validation_cle.csv", "validation_m47_cle.csv")
                for c in _lire_csv(tables / nom)}
        choix = tirer_groupes(_lire_csv(tables / "fiches_souple.csv"), GROUPES_48, GRAINE_48, deja)
        (SORTIES / "validation_m48.html").write_text(
            page(choix, "Validation à l'aveugle — 40 paires (M-48)", "validation_m48", "validation_m48_reponses.csv",
                 "validation_m48_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m48_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["num", "groupe", "porte", "texte_a", "refs_a", "texte_b", "refs_b", "degre",
                                              "suites", "zones", "composition"])
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m48.html")
    elif argv[:1] == ["lire48"]:
        cle = _lire_csv(tables / "validation_m48_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m48_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer_groupes(cle, rep_, GROUPES_48)
        (tables / "validation_m48_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m48_resultats.html").write_text(page_resultats48(res, cle, rep_), encoding="utf-8")
        print(verdict48(res)[1])
    elif argv[:1] == ["tirer50"]:
        from .pages import SCRIPTS
        deja = {(c["texte_a"], c["texte_b"]) for nom in ("validation_cle.csv", "validation_m47_cle.csv", "validation_m48_cle.csv")
                for c in _lire_csv(tables / nom)}
        fiches = joindre_types(_lire_csv(tables / "fiches_souple.csv"), _lire_csv(tables / "typologie_souple.csv"))
        choix = tirer_groupes(fiches, GROUPES_50, GRAINE_50, deja)
        (SORTIES / "validation_m50.html").write_text(
            page(choix, "Validation à l'aveugle — 70 paires (M-50)", "validation_m50", "validation_m50_reponses.csv",
                 "validation_m50_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m50_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["num", "groupe", "type", "porte", "texte_a", "refs_a", "texte_b", "refs_b",
                                              "degre", "suites", "zones", "contenu", "composition"])
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m50.html")
    elif argv[:1] == ["lire50"]:
        cle = _lire_csv(tables / "validation_m50_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m50_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer_groupes(cle, rep_, GROUPES_50)
        (tables / "validation_m50_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m50_resultats.html").write_text(page_resultats50(res, cle, rep_), encoding="utf-8")
        print(json.dumps(verdict50(res), ensure_ascii=False))
    elif argv[:1] == ["tirer63"]:
        from .pages import SCRIPTS
        choix = tirer63(anciennes_reponses(), _lire_csv(tables / "typologie_souple.csv"))
        (SORTIES / "validation_m63.html").write_text(
            page(choix, f"Validation à l'aveugle — {len(choix)} paires (M-63)", "validation_m63",
                 "validation_m63_reponses.csv", "validation_m63_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m63_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CHAMPS_63)
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m63.html", len(choix), "paires")
    elif argv[:1] == ["lire63"]:
        cle = _lire_csv(tables / "validation_m63_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m63_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer63(cle, rep_, anciennes_reponses())
        res["verdicts"] = verdict63(res)
        (tables / "validation_m63_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m63_resultats.html").write_text(page_resultats63(res, cle, rep_), encoding="utf-8")
    elif argv[:1] == ["tirer67"]:
        from .pages import SCRIPTS
        sources = {"fiches": _lire_csv(tables / "fiches_souple.csv"),
                   "squelettes": squelettes_et_paires(_lire_csv(tables / "typologie_souple.csv"),
                                                      _lire_csv(tables / "squelettes_paires_souple.csv"))}
        choix = tirer67(sources, deja_jugees(tables))
        (SORTIES / "validation_m67.html").write_text(
            page(choix, f"Validation à l'aveugle — {len(choix)} paires (M-67)", "validation_m67",
                 "validation_m67_reponses.csv", "validation_m67_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m67_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CHAMPS_67)
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m67.html", len(choix), "paires")
    elif argv[:1] == ["lire67"]:
        cle = _lire_csv(tables / "validation_m67_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m67_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer_groupes(cle, rep_, GROUPES_67)
        res["verdicts"] = verdict67(res)
        (tables / "validation_m67_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m67_resultats.html").write_text(page_resultats67(res, cle, rep_), encoding="utf-8")
    elif argv[:1] == ["lire47"] and len(argv) == 2:
        cle = _lire_csv(tables / "validation_m47_cle.csv")
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(argv[1])}
        res = mesurer_groupes(cle, rep_)
        (tables / "validation_m47_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m47_resultats.html").write_text(page_resultats47(res, cle, rep_), encoding="utf-8")
        print("écrit :", SORTIES / "validation_m47_resultats.html")
    elif argv[:1] == ["lire83"]:
        cle = _lire_csv(tables / "validation_m83_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m83_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer83(cle, rep_)
        (tables / "validation_m83_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m83_resultats.html").write_text(page_resultats83(res, cle, rep_), encoding="utf-8")
    elif argv[:1] == ["tirer92"]:
        from .pages import SCRIPTS
        if (tables / "validation_m92_cle.csv").exists():
            print("clé M-92 déjà écrite : le tirage n'est pas refait")
            return
        deja = {(c["texte_a"], c["texte_b"]) for nom in CLES_TOUTES if (tables / nom).exists()
                for c in _lire_csv(tables / nom)}
        fiches = joindre_types(_lire_csv(tables / "fiches_souple.csv"), _lire_csv(tables / "typologie_souple.csv"))
        choix = tirer_groupes(fiches, GROUPES_92, GRAINE_92, deja)
        (SORTIES / "validation_m92.html").write_text(
            page(choix, "Validation à l'aveugle — 25 paires (M-92)", "validation_m92", "validation_m92_reponses.csv",
                 "validation_m92_cle.csv", SCRIPTS), encoding="utf-8")
        with open(tables / "validation_m92_cle.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["num", "groupe", "type", "porte", "texte_a", "refs_a", "texte_b", "refs_b",
                                              "degre", "zones", "composition"])
            w.writeheader()
            for c in sorted(choix, key=lambda c: c["num"]):
                w.writerow({k: c.get(k, "") for k in w.fieldnames})
        print("écrit :", SORTIES / "validation_m92.html", len(choix), "paires")
    elif argv[:1] == ["lire92"]:
        cle = _lire_csv(tables / "validation_m92_cle.csv")
        src = argv[1] if len(argv) == 2 else tables / "validation_m92_reponses.csv"
        rep_ = {int(r["num"]): (r["reponse"].strip(), r.get("commentaire", "")) for r in _lire_csv(src)}
        res = mesurer_groupes(cle, rep_, GROUPES_92)
        res["verdicts"] = verdict92(res)
        res["forme_a3"] = forme_a3(joindre_types(_lire_csv(tables / "fiches_souple.csv"),
                                                 _lire_csv(tables / "typologie_souple.csv")),
                                   _lire_csv(tables / "typologie_souple.csv"))
        (tables / "validation_m92_resultats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=1))
        (SORTIES / "validation_m92_resultats.html").write_text(page_resultats92(res, cle, rep_), encoding="utf-8")
    elif argv[:1] == ["index"]:
        ecrire_validations()
        print("écrit :", SORTIES / "validations.html")
    else:
        print(__doc__)
        return
    ecrire_validations()


if __name__ == "__main__":
    main(sys.argv[1:])
