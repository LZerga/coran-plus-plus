"""Validation humaine : 100 paires à l'aveugle (JOURNAL M-31).

    ../.venv/Scripts/python.exe -m etude.validation tirer          # écrit la page et la clé
    ../.venv/Scripts/python.exe -m etude.validation lire FICHIER   # lit les réponses, écrit la page des résultats

Le tirage part de `sorties/tables/fiches_souple.csv` (lot 1 bis). La page ne dit pas de quelle vue vient une paire ;
la clé est dans `sorties/tables/validation_cle.csv`, à ne pas ouvrir avant d'avoir répondu.
"""

from __future__ import annotations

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


def page(choix: list[dict]) -> str:
    items = "".join(
        f"<div class='item' data-n='{c['num']}'><div class='num'>{c['num']}</div>"
        f"<div class='ar'>{E(c['texte_a'])}</div><div class='refs'>{E(c['refs_a'])}</div>"
        f"<div class='ar'>{E(c['texte_b'])}</div><div class='refs'>{E(c['refs_b'])}</div>"
        f"<div class='rep'>" + "".join(f"<label><input type='radio' name='r{c['num']}' value='{v}'> {v}</label>"
                                       for v in ("oui", "non", "incertain")) +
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
.ar{{direction:rtl;text-align:right;font-family:'Amiri','Traditional Arabic','Arial',serif;font-size:21px;line-height:1.8}}
.refs{{font-size:12px;color:var(--ink2);text-align:right;margin-bottom:6px}}
.rep{{display:flex;flex-wrap:wrap;gap:14px;align-items:center;font-size:15px;margin-top:6px}}
.com{{flex:1;min-width:200px;font-size:14px;padding:3px}}
.barre{{position:sticky;top:0;background:var(--bg);padding:8px 0;border-bottom:1px solid var(--line);display:flex;gap:12px;align-items:center}}
button{{font-size:15px;padding:5px 12px}}
</style></head><body>
<h1>Validation à l'aveugle — 100 paires</h1>
<p>Pour chaque paire, une seule question : <b>ces deux textes forment-ils une vraie متشابهة ?</b> Répondez oui, non ou
incertain ; un commentaire est possible. La page ne dit pas comment l'outil a classé la paire. Vos réponses restent dans
ce navigateur (vous pouvez fermer la page et revenir). À la fin, cliquez sur « Télécharger mes réponses » et donnez le
fichier à Claude Code. N'ouvrez pas <code>validation_cle.csv</code> avant d'avoir fini.</p>
<div class='barre'><span id='cnt'></span><button id='dl'>Télécharger mes réponses</button></div>
{items}
<script>
const CLE='validation_m31';
let etat={{}};try{{etat=JSON.parse(localStorage.getItem(CLE)||'{{}}')}}catch(e){{}}
const maj=()=>{{let n=0;for(const it of document.querySelectorAll('.item')){{const k=it.dataset.n;const r=etat[k]||{{}};
 if(r.v){{n++;it.classList.add('fait')}}else it.classList.remove('fait')}}cnt.textContent=n+' / 100 réponses';}};
for(const it of document.querySelectorAll('.item')){{const k=it.dataset.n;const r=etat[k]||{{}};
 for(const x of it.querySelectorAll('input[type=radio]')){{if(r.v===x.value)x.checked=true;
  x.onchange=()=>{{etat[k]={{...(etat[k]||{{}}),v:x.value}};try{{localStorage.setItem(CLE,JSON.stringify(etat))}}catch(e){{}};maj()}}}}
 const c=it.querySelector('.com');c.value=r.c||'';c.oninput=()=>{{etat[k]={{...(etat[k]||{{}}),c:c.value}};try{{localStorage.setItem(CLE,JSON.stringify(etat))}}catch(e){{}}}}}}
dl.onclick=()=>{{const lignes=['num,reponse,commentaire'];for(let i=1;i<=100;i++){{const r=etat[i]||{{}};
 lignes.push(i+','+(r.v||'')+',"'+(r.c||'').replace(/"/g,'""')+'"')}}
 const b=new Blob(['\\ufeff'+lignes.join('\\n')],{{type:'text/csv'}});const a=document.createElement('a');
 a.href=URL.createObjectURL(b);a.download='validation_reponses.csv';a.click();}};
maj();
</script></body></html>"""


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
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
