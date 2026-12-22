"""Pages HTML de l'étude (sans serveur ; l'arabe est mis en forme par le navigateur)."""

from __future__ import annotations

import html
import re
import json

from .recensement import Recensement

E = html.escape
NOMS = {"souple": "segment souple", "aya": "verset"}
OPS = ["O1", "O2-E4", "O2-E3", "O2-E1", "O2-E2", "O3"]
OPS_NOMS = {"O1": "ajout / retrait", "O2-E4": "remplacement, autre racine", "O2-E3": "remplacement, même racine",
            "O2-E1": "lettre ou pronom ajouté", "O2-E2": "pronom changé", "O3": "inversion"}
OPS_COURTS = {"O1": "ajout", "O2-E4": "autre racine", "O2-E3": "même racine", "O2-E1": "lettre +",
              "O2-E2": "pronom", "O3": "inversion"}

CSS = """
:root{--bg:#fbfaf7;--ink:#1c1b19;--ink2:#56544e;--line:#e5e2da;--soft:#f1efe9;--s1:#2a6fc9;--s2:#e0662e;--s3:#1a9e70;--s4:#7c5cc4;--grey:#a9a69d;--hl:#fde7c2;
--ar:'Sakkal Majalla','Traditional Arabic','Arabic Typesetting','Amiri',serif}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--soft:#262624;--s1:#4a8fe8;--s2:#e0662e;--s3:#22a978;--s4:#9b7fe0;--grey:#6b6a65;--hl:#5a4316}}
body{background:var(--bg);color:var(--ink);font-family:'Segoe UI',system-ui,-apple-system,Arial,sans-serif;font-size:15px;line-height:1.55;margin:0 auto;padding:14px 28px 40px;max-width:1120px}
h1{font-size:25px;font-weight:600;letter-spacing:-.005em;margin:18px 0 10px}
h2{font-size:18px;font-weight:600;margin:34px 0 10px;padding-bottom:5px;border-bottom:1px solid var(--line)}
h3{font-size:15.5px;font-weight:600;margin:22px 0 8px}
p,li{color:var(--ink2);font-size:15px;line-height:1.6}
a{color:var(--s1);text-decoration:none}a:hover{text-decoration:underline}
nav a{margin-right:14px;font-size:14px}
.wrap{overflow-x:auto}table{border-collapse:collapse;font-size:14px;margin:6px 0 16px}
td,th{border:0;border-bottom:1px solid var(--line);padding:6px 12px;vertical-align:top;text-align:left}
th{font-size:12px;color:var(--ink2);font-weight:600;border-bottom:1px solid var(--grey);vertical-align:bottom}
tr:last-child td{border-bottom:0}tbody tr:hover td,table tr:hover td{background:color-mix(in srgb,var(--soft) 70%,transparent)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.ar{direction:rtl;text-align:right;font-family:var(--ar);font-size:21px;line-height:1.85}
.ar-i{font-family:var(--ar);font-size:1.3em;unicode-bidi:isolate}
.ch{background:var(--hl);border-radius:3px;padding:0 2px}
.refs{font-size:12px;color:var(--ink2);direction:ltr;max-width:220px}
.tag{display:inline-block;font-size:11px;border:1px solid var(--line);border-radius:3px;padding:0 4px;margin:1px;white-space:nowrap}
.niv-A{color:var(--s1)}.niv-B{color:var(--s2)}
.filters{display:flex;flex-wrap:wrap;gap:10px;margin:10px 0}.filters select,.filters input{font-size:14px;padding:3px}
.chart text{font-size:11px;fill:var(--ink2)}.chart .t{font-size:12px;fill:var(--ink)}
.small{font-size:12.5px;color:var(--ink2)}
.cb{background:color-mix(in srgb,var(--s1) 18%,transparent);border-radius:3px;padding:0 2px}
.cs{background:color-mix(in srgb,var(--s3) 22%,transparent);border-radius:3px;padding:0 2px}
.cr{background:color-mix(in srgb,var(--s2) 18%,transparent);border-bottom:2px solid var(--s2);border-radius:3px;padding:0 2px;cursor:help}
.cq{background:color-mix(in srgb,var(--s4) 16%,transparent);border-bottom:2px solid var(--s4);border-radius:3px;padding:0 2px;cursor:help}
.cw{text-decoration:underline;text-decoration-color:var(--s3);text-decoration-thickness:2px;text-underline-offset:7px;padding:0 2px}
.chf{color:var(--ink2);opacity:.75;border-bottom:1px dotted var(--ink2);cursor:help}
.nu{text-decoration:underline dotted var(--ink2);text-decoration-thickness:1px;text-underline-offset:9px}
.cw.nu{text-decoration:underline dotted var(--s3);text-decoration-thickness:2px;text-underline-offset:7px}
.inv::after{content:'⇄';font-family:'Segoe UI',sans-serif;font-size:11px;vertical-align:super;color:var(--s2);margin-inline-start:2px}
.hl{box-shadow:0 0 0 2px var(--ink);border-radius:3px}
.legende{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;font-size:13px;color:var(--ink2);margin:10px 0 14px;padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--soft)}
.legende>span{white-space:nowrap}.legende .sep{width:1px;height:16px;background:var(--grey)}.legende .aide{font-size:12px;color:var(--grey)}
.trace{margin-top:40px;padding-top:8px;border-top:1px solid var(--line);font-size:11px;color:var(--grey);line-height:1.5}
.ref{border-bottom:1px dotted var(--s1);cursor:pointer;white-space:nowrap}
#verset{display:none;position:fixed;left:16px;right:16px;bottom:16px;max-width:900px;margin:0 auto;z-index:20;
background:var(--bg);border:1px solid var(--line);border-radius:8px;box-shadow:0 4px 24px rgba(0,0,0,.18);padding:10px 14px}
#verset .v-tete{display:flex;gap:10px;align-items:center;font-size:13px;color:var(--ink2)}
#verset button{font-size:13px;background:var(--soft);border:1px solid var(--line);border-radius:4px;color:var(--ink);cursor:pointer}
#verset .v-texte{direction:rtl;text-align:right;font-family:var(--ar);font-size:26px;line-height:2;color:var(--ink);max-height:40vh;overflow:auto}
"""

SCRIPTS = "<script src='versets.js' defer></script><script src='refs.js' defer></script>"

# M-42 : chaque référence s:v d'une page s'ouvre sur le texte du verset (Tanzil, lu seulement ; rien n'est modifié)
REFS_JS = r"""(function () {
  var V = window.VERSETS || {};
  var re = /(\d{1,3}):(\d{1,3})(?::\d{1,3})?(?![\d:])/g;
  var NON = {SCRIPT: 1, STYLE: 1, TEXTAREA: 1, INPUT: 1, OPTION: 1, SELECT: 1};
  function cle(s, a) { return s + ":" + a; }
  function voisin(k, d) {
    var p = k.split(":"), s = +p[0], a = +p[1] + d;
    if (V[cle(s, a)]) return cle(s, a);
    if (d > 0 && V[cle(s + 1, 1)]) return cle(s + 1, 1);
    if (d < 0) { for (var x = 300; x > 0; x--) if (V[cle(s - 1, x)]) return cle(s - 1, x); }
    return null;
  }
  var box = document.createElement("div");
  box.id = "verset";
  box.innerHTML = "<div class='v-tete'><b class='v-ref'></b><button data-d='-1'>verset précédent</button>" +
    "<button data-d='1'>verset suivant</button><span style='flex:1'></span><button data-d='0'>fermer ✕</button></div>" +
    "<div class='v-texte'></div>";
  var cour = null;
  function montrer(k) {
    if (!k || !V[k]) return;
    cour = k;
    box.querySelector(".v-ref").textContent = "sourate " + k.split(":")[0] + ", verset " + k.split(":")[1];
    box.querySelector(".v-texte").textContent = V[k];
    box.style.display = "block";
  }
  box.addEventListener("click", function (e) {
    var d = e.target.getAttribute && e.target.getAttribute("data-d");
    if (d === null || d === undefined) return;
    if (+d === 0) box.style.display = "none"; else montrer(voisin(cour, +d));
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") box.style.display = "none"; });
  function marquer(n) {
    var t = n.nodeValue, m, last = 0, frag = null;
    re.lastIndex = 0;
    while ((m = re.exec(t))) {
      var avant = m.index > 0 ? t[m.index - 1] : "";
      var k = cle(+m[1], +m[2]);
      if (/[\d:.,]/.test(avant) || !V[k]) continue;
      frag = frag || document.createDocumentFragment();
      frag.appendChild(document.createTextNode(t.slice(last, m.index)));
      var sp = document.createElement("span");
      sp.className = "ref"; sp.textContent = m[0]; sp.setAttribute("data-v", k); sp.title = V[k];
      frag.appendChild(sp);
      last = m.index + m[0].length;
    }
    if (!frag) return;
    frag.appendChild(document.createTextNode(t.slice(last)));
    n.parentNode.replaceChild(frag, n);
  }
  function parcourir(racine) {
    var w = document.createTreeWalker(racine, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p || NON[p.nodeName] || p.closest("svg,#verset,.ref")) return NodeFilter.FILTER_REJECT;
        return /\d:\d/.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    var l = [];
    while (w.nextNode()) l.push(w.currentNode);
    l.forEach(marquer);
  }
  document.addEventListener("click", function (e) {
    var r = e.target.closest && e.target.closest(".ref");
    if (r) { e.preventDefault(); montrer(r.getAttribute("data-v")); }
  });
  document.addEventListener("toggle", function (e) { if (e.target.open) parcourir(e.target); }, true);
  // M-95 : au survol d'un mot coloré d'une paire, son vis-à-vis dans l'autre texte s'éclaire
  document.addEventListener("mouseover", function (e) {
    var w = e.target.closest && e.target.closest("[data-p]");
    document.querySelectorAll(".hl").forEach(function (x) { x.classList.remove("hl"); });
    if (!w) return;
    var t = w.closest(".tx"), c = t && t.parentElement;
    while (c && c.querySelectorAll(".tx").length < 2) c = c.parentElement;
    if (!c) return;
    var l = c.querySelectorAll(".tx");
    if (l.length !== 2) return;
    var o = l[0] === t ? l[1] : l[0], p = o.querySelector("[data-i='" + w.getAttribute("data-p") + "']");
    w.classList.add("hl");
    if (p) p.classList.add("hl");
  });
  document.body.appendChild(box);
  parcourir(document.body);
})();
"""


def ecrire_versets(units, dossier) -> None:
    """versets.js (le texte de chaque verset, tel que Tanzil l'écrit, mots dans l'ordre ; basmala des sourates
    exclue comme partout) et refs.js (les références cliquables)."""
    u = units[~units.basmala].sort_values(["sura", "aya", "word", "part"])
    mots = u.groupby(["sura", "aya", "word"], sort=True)["raw"].apply("".join)
    v = mots.groupby(level=[0, 1]).apply(" ".join)
    data = {f"{s}:{a}": t for (s, a), t in v.items()}
    (dossier / "versets.js").write_text("window.VERSETS=" + json.dumps(data, ensure_ascii=False) + ";", encoding="utf-8")
    (dossier / "refs.js").write_text(REFS_JS, encoding="utf-8")


def ajouter_scripts(dossier) -> int:
    """Pose les scripts des références dans les pages déjà écrites (sans refaire le calcul)."""
    n = 0
    for f in dossier.glob("*.html"):
        s = f.read_text(encoding="utf-8")
        if "refs.js" in s or "</body>" not in s:
            continue
        s = s.replace("</body>", SCRIPTS + "</body>", 1)
        if ".ref{" not in s and "</style>" in s:
            s = s.replace("</style>", CSS[CSS.index(".ref{"):] + "</style>", 1)
        f.write_text(s, encoding="utf-8")
        n += 1
    return n


from .plan import nav as _nav  # noqa: E402  (M-51 : navigation par étages)

NAV = _nav()


def refaire_nav(dossier) -> int:
    """Remet la navigation actuelle dans les pages déjà écrites (pages faites hors du calcul principal)."""
    import re
    n = 0
    for f in dossier.glob("*.html"):
        s = f.read_text(encoding="utf-8")
        t = re.sub(r"<nav(?: class='nav')?>(?:<style>|<a href='index.html'>Accueil</a>).*?</nav>", lambda m: NAV, s,
                   count=1, flags=re.S)
        t = t if GRAPHIQUES else sans_graphiques(t)             # M-118 : aussi les archives, qu'on ne recalcule pas
        if t != s:
            f.write_text(t, encoding="utf-8")
            n += 1
    return n


_MILLIERS = re.compile(r"(?<![\d.,:])([1-9]\d{0,2})((?:,\d{3})+)(?![\d,])")
_BALISES = re.compile(r"(<script.*?</script>|<style.*?</style>|<code>.*?</code>|<[^>]+>)", re.S)
FINE = "\u202f"     # espace fine insécable


def milliers(h: str) -> str:
    """M-93 (correction sans décision) : un nombre écrit avec des virgules de milliers (12,824) s'écrit avec une espace
    fine (12 824), dans le texte seulement (pas dans les scripts, les styles, le code cité, ni les balises)."""
    out = []
    for k, x in enumerate(_BALISES.split(h)):
        out.append(x if k % 2 else _MILLIERS.sub(lambda m: m.group(1) + m.group(2).replace(",", FINE), x))
    return "".join(out)


_ARABE = "\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF"
_SUITE_ARABE = re.compile(f"[{_ARABE}]+(?:[ \u00a0]+[{_ARABE}]+)*")
_LATIN = re.compile(r"[A-Za-zÀ-ÿ0-9]")
_A_SAUTER = re.compile(r"(<script.*?</script>|<style.*?</style>|<code>.*?</code>|<svg.*?</svg>|<select.*?</select>|"
                       r"<textarea.*?</textarea>|<bdi\b.*?</bdi>|<[^>]+>)", re.S)


def isoler(h: str) -> str:
    """M-96 : dans un texte où le français et l'arabe se mêlent, chaque suite de mots arabes est isolée (`<bdi>`) ; les
    nombres et la ponctuation qui la touchent restent alors à leur place. Les textes tout arabes, les scripts, les
    styles, le code cité, les graphiques et les balises ne sont pas touchés."""
    out = []
    for k, x in enumerate(_A_SAUTER.split(h)):
        if k % 2 or not _LATIN.search(x) or not _SUITE_ARABE.search(x):
            out.append(x)
        else:
            out.append(_SUITE_ARABE.sub(lambda m: f"<bdi>{m.group(0)}</bdi>", x))
    return "".join(out)


def nb(x) -> str:
    """Un nombre entier, les milliers séparés par une espace fine."""
    return f"{x:,}".replace(",", FINE) if isinstance(x, (int, float)) else "—"


GRAPHIQUES = False      # M-118 (décision de l'auteur) : aucune page ne montre de graphique ; True : comme avant

_LEGENDE = re.compile(r"\s*<div class='small leg'>|\s*<div class='small'>\s*<span (?:style='display:inline-block;width:10px|class='c' style='background)")
_OUVRE, _FERME = re.compile(r"<div class='wrap'>\s*$"), re.compile(r"\s*</div>")
_BARRES = re.compile(r"<span class='(?:bt|bar)' style='[^']*'></span>\s*|<td style='width:4[05]%'>(?:<div style='[^']*'></div>)+</td>"
                     r"|<th>textes du Coran (?:\(bleu\)|qui le portent \(échelle logarithmique\))[^<]*</th>")
_PHRASES = [(re.compile(a), b) for a, b in (      # les phrases qui disaient comment lire un graphique
    (r"Barres :\s*textes du\s+noyau,\s*textes trouvés en plus par le\s+cadre\.",
     "Une colonne compte les textes du noyau, plus ceux que le cadre trouve ailleurs."),
    (r"\(\s*dans le noyau,\s*trouvés en plus\) :", "(dans le noyau + trouvés en plus) :"),
    (r" ; la barre donne le nombre de textes\.", "."),
    (r"<p class='small'>Sous chaque barre : [^<]*</p>", ""),
    (r", chacune un point\.", "."))]
_VIDES = (re.compile(r"<details[^>]*>\s*<summary[^>]*>(?:(?!</summary>)[\s\S]){0,300}</summary>\s*</details>"),
          re.compile(r"\0<h2[^>]*>[^\n]{0,200}?</h2>(?=\s*\0?(?:<h2|<footer|</body|$))"), re.compile(r"\0<h3[^>]*>[^\n]{0,200}?</h3>(?=\s*\0?(?:<h[23]|<footer|</body|$))"))


def sans_graphiques(h: str) -> str:
    """M-118 : une page sans ses graphiques (dessins `svg` et leur légende, barres dans les tableaux). Les arbres de suites
    (`svg` de classe `arb`) sont du texte rangé : ils restent. Un titre ou un pli resté vide part aussi."""
    if "<svg" not in h and not _BARRES.search(h):
        return h
    out, i = [], 0
    while (a := h.find("<svg", i)) >= 0:
        b = h.index("</svg>", a) + 6
        if h.startswith("<svg class='arb'", a):
            out.append(h[i:b])
            i = b
            continue
        avant, m = h[i:a], _OUVRE.search(h, max(i, a - 60), a)
        f = _FERME.match(h, b)
        if m and f:
            avant, b = h[i:m.start()], f.end()
        if (leg := _LEGENDE.match(h, b)):
            b = h.index("</div>", leg.end()) + 6
        # le titre qui n'avait que ce graphique : marqué (\0), ôté plus bas s'il n'a plus rien sous lui
        t = re.search(r"<h[23][^>]*>[^\n]{0,200}?</h[23]>\s*$", avant[-400:])
        if t:
            k = len(avant) - (len(avant[-400:]) - t.start())
            avant = avant[:k] + "\0" + avant[k:]
        out.append(avant)
        i = b
    s = _BARRES.sub("", "".join(out) + h[i:])
    for a, b in _PHRASES:
        s = a.sub(b, s)
    for v in _VIDES:
        s = v.sub("", s)
    return s.replace("\0", "")


def page(titre: str, corps: str) -> str:
    from .trace import pied
    corps = corps if GRAPHIQUES else sans_graphiques(corps)
    return (f"<!doctype html><html lang=fr><head><meta charset=utf-8>"
            f"<meta name=viewport content='width=device-width,initial-scale=1'><title>{E(titre)}</title>"
            f"<style>{CSS}</style></head><body>{NAV}{milliers(isoler(corps))}{pied()}{SCRIPTS}</body></html>")


def barres(cats: list[str], series: list[tuple[str, list[float], str]], titre: str,
           fmt=lambda v: f"{v:.0f}", hauteur: int = 190, notes: list[str] | None = None) -> str:
    """Barres groupées en SVG ; une seule échelle ; valeur écrite au-dessus de chaque barre."""
    W, H, top, bottom, left = 560, hauteur, 28, 34, 8
    vmax = max(max(v) for _, v, _ in series) or 1
    gw = (W - left) / len(cats)
    bw = min(34, (gw - 16) / len(series))
    out = [f"<svg class='chart' width='{W}' height='{H}' role='img' aria-label='{E(titre)}' viewBox='0 0 {W} {H}'>",
           f"<text class='t' x='0' y='14'>{E(titre)}</text>"]
    base = H - bottom
    for i, c in enumerate(cats):
        x0 = left + i * gw + (gw - bw * len(series)) / 2
        for s, (_, vals, col) in enumerate(series):
            v = vals[i]
            h = (base - top) * v / vmax
            x = x0 + s * bw
            out.append(f"<rect x='{x + 1:.1f}' y='{base - h:.1f}' width='{bw - 2:.1f}' height='{max(h, 0.5):.1f}' rx='3' style='fill:{col}'><title>{E(c)} · {fmt(v)}</title></rect>")
            out.append(f"<text x='{x + bw / 2:.1f}' y='{base - h - 4:.1f}' text-anchor='middle'>{fmt(v)}</text>")
        out.append(f"<text x='{left + i * gw + gw / 2:.1f}' y='{base + 14}' text-anchor='middle'>{E(c)}</text>")
        if notes:
            out.append(f"<text x='{left + i * gw + gw / 2:.1f}' y='{base + 27}' text-anchor='middle'>{E(notes[i])}</text>")
    out.append(f"<line x1='0' x2='{W}' y1='{base}' y2='{base}' style='stroke:var(--line)'/>")
    leg = "".join(f"<span style='display:inline-block;width:10px;height:10px;background:{col};margin:0 4px 0 12px;border-radius:2px'></span>{E(n)}"
                  for n, _, col in series)
    out.append("</svg>")
    return f"<div class='wrap'>{''.join(out)}</div><div class='small'>{leg}</div>"


def texte_marque(forms: list[str], marques: set[int]) -> str:
    return " ".join(f"<span class='ch'>{E(f)}</span>" if k in marques else E(f) for k, f in enumerate(forms))


def page_paires(r: Recensement) -> str:
    rows = []
    for i, p in enumerate(r.paires, 1):
        ta, tb = r.textes[p.a], r.textes[p.b]
        ma = {k for o in p.ops for k in o.pos_a}
        mb = {k for o in p.ops for k in o.pos_b}
        ops = "".join(f"<span class='tag'>{E(o.nom)}</span>" for o in p.ops)
        pid = f"{'S' if r.decoupage == 'souple' else 'V'}{i:04d}"
        incl = "<br><span class='small' title='le plus court est contenu en entier dans le long (M-07)'>incl.</span>" if p.admise == "inclusion" else ""
        rows.append(
            f"<tr data-n='{p.niveau}' data-o='{E(' '.join(o.nom for o in p.ops))}' data-k='{len(p.ops)}' data-a='{p.admise}'>"
            f"<td class='small'>{pid}</td><td class='niv-{p.niveau}'><b>{p.niveau}</b>{incl}</td><td>{ops}</td>"
            f"<td class='ar'>{texte_marque(ta.forms, ma)}</td><td class='refs'>{E(', '.join(ta.refs))}</td>"
            f"<td class='ar'>{texte_marque(tb.forms, mb)}</td><td class='refs'>{E(', '.join(tb.refs))}</td>"
            f"<td class='n'>{p.poids}</td></tr>")
    opts = "".join(f"<option value='{o}'>{o} — {OPS_NOMS[o]}</option>" for o in OPS)
    corps = f"""
<h1>Paires de variation minimale — {NOMS[r.decoupage]} (ancien recensement)</h1>
<p><b>Ancien recensement (M-07)</b>, remplacé par la porte et les fiches du lot 1 bis (M-16) ; il reste calculé
parce que le lot 2 l'utilise encore, jusqu'au lot 2 bis. Chaque ligne compare deux textes distincts qui ne diffèrent que par 1 ou 2 opérations. Les cases
touchées sont surlignées. Niveau A : le plus court des deux a 5 cases ou plus ; B : 4 cases. Les
paires de niveau C (3 cases ou moins) ne sont pas listées : elles relèvent des cadres (lot 4).
Poids : sourates du premier × sourates du second (un texte compte une fois par sourate).
Admission (M-07) : les deux textes partagent au moins 60 % des cases du plus long, ou bien le plus
court est contenu en entier dans le long (marqué <i>incl.</i>).</p>
<div class='filters'>
<label>Niveau <select id='fn'><option value=''>tous</option><option>A</option><option>B</option></select></label>
<label>Opération <select id='fo'><option value=''>toutes</option>{opts}</select></label>
<label>Nombre <select id='fk'><option value=''>1 ou 2</option><option>1</option><option>2</option></select></label>
<label>Admise <select id='fa'><option value=''>toutes</option><option value='part'>60 % du plus long</option><option value='inclusion'>inclusion</option></select></label>
<label>Chercher <input id='fq' placeholder='mot ou référence'></label>
<span id='cnt' class='small'></span></div>
<div class='wrap'><table id='t'><tr><th>id</th><th>niv.</th><th>opérations</th><th>texte 1</th><th>réf.</th><th>texte 2</th><th>réf.</th><th>poids</th></tr>
{''.join(rows)}</table></div>
<script>
const f=()=>{{const n=fn.value,o=fo.value,k=fk.value,q=fq.value.trim();let c=0;
for(const tr of document.querySelectorAll('#t tr[data-n]')){{
 const ok=(!n||tr.dataset.n===n)&&(!o||tr.dataset.o.split(' ').includes(o))&&(!k||tr.dataset.k===k)&&(!fa.value||tr.dataset.a===fa.value)&&(!q||tr.textContent.includes(q));
 tr.style.display=ok?'':'none';if(ok)c++;}}cnt.textContent=c+' paires';}};
for(const el of [fn,fo,fk,fa]) el.onchange=f; fq.oninput=f; f();
</script>"""
    return page(f"Paires — {NOMS[r.decoupage]}", corps)


def page_repetitions(r: Recensement) -> str:
    rep = sorted((t for t in r.textes if t.n_occ > 1), key=lambda t: (-t.n_occ, -len(t.suras)))
    rows = "".join(
        f"<tr><td class='n'>{t.n_occ}</td><td class='n'>{len(t.suras)}</td><td>{t.sorte}</td>"
        f"<td class='ar'>{E(' '.join(t.forms))}</td><td class='refs'>{E(', '.join(t.refs))}</td></tr>" for t in rep)
    corps = f"""
<h1>Répétitions — {NOMS[r.decoupage]}</h1>
<p>Textes de segment qui reviennent à l'identique. <b>Refrain</b> : il reste dans une seule sourate ;
<b>formule</b> : il passe d'une sourate à l'autre. Dans les comptes de l'étude, un texte compte une
fois par sourate (M-04) ; le nombre d'occurrences est donné ici.</p>
<div class='wrap'><table><tr><th>fois</th><th>sourates</th><th>sorte</th><th>texte</th><th>références</th></tr>{rows}</table></div>"""
    return page("Répétitions", corps)
