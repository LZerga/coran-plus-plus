"""Small SVG charts for the report. Text stays text (the browser shapes Arabic), colours
are CSS variables defined by the report page (light and dark), every mark has a hover
title. Chart forms: horizontal bars (with optional interval and chance marker), paired
bars observed / chance, scatter with selective labels."""

from __future__ import annotations

from html import escape


def _fmt(v, pct):
    return f"{v * 100:.0f} %" if pct else (f"{v:.2f}" if isinstance(v, float) else str(v))


def nice(v: float) -> float:
    """Round an axis maximum up to 1, 2, 2.5 or 5 × 10^k."""
    import math
    if v <= 0:
        return 1.0
    e = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * e:
            return m * e
    return 10 * e


def hbars(items, *, width=640, bar_h=18, gap=8, label_w=200, xmax=None, pct=False,
          chance=None, chance_label="الصدفة", note="") -> str:
    """items: dicts {label, value, lo?, hi?, role?, tip?}. chance: value or per-item key 'chance'."""
    xmax = xmax or nice(max(max(i.get("hi", i["value"]) for i in items), chance or 0) * 1.05)
    plot_w = width - label_w - 70
    h = len(items) * (bar_h + gap) + 30
    out = [f'<svg class="chart" viewBox="0 0 {width} {h}" width="100%" role="img">']
    x0 = label_w
    for k in range(0, 5):
        x = x0 + plot_w * k / 4
        out.append(f'<line x1="{x:.1f}" y1="4" x2="{x:.1f}" y2="{h - 22}" class="grid"/>')
        out.append(f'<text x="{x:.1f}" y="{h - 6}" class="axis" text-anchor="middle">{_fmt(xmax * k / 4, pct)}</text>')
    for n, it in enumerate(items):
        y = 4 + n * (bar_h + gap)
        w = max(1.5, plot_w * it["value"] / xmax)
        role = it.get("role", "s1")
        tip = escape(it.get("tip", f'{it["label"]} : {_fmt(it["value"], pct)}'))
        out.append(f'<text x="{label_w - 8}" y="{y + bar_h * 0.72:.1f}" class="lab" text-anchor="end">{escape(it["label"])}</text>')
        out.append(f'<g class="mark"><title>{tip}</title><rect x="{x0}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="3" class="{role}"/>')
        if "lo" in it:
            xl, xh = x0 + plot_w * it["lo"] / xmax, x0 + plot_w * it["hi"] / xmax
            out.append(f'<line x1="{xl:.1f}" y1="{y + bar_h / 2}" x2="{xh:.1f}" y2="{y + bar_h / 2}" class="ci"/>')
        out.append("</g>")
        c = it.get("chance", chance)
        if c is not None:
            xc = x0 + plot_w * c / xmax
            out.append(f'<line x1="{xc:.1f}" y1="{y - 2}" x2="{xc:.1f}" y2="{y + bar_h + 2}" class="chance"><title>{escape(chance_label)} : {_fmt(c, pct)}</title></line>')
        end = max(it["value"], it.get("hi", 0))
        if c is not None and 0 <= c - end < xmax * 0.06:   # keep the value label clear of the chance line
            end = c
        xv = x0 + plot_w * end / xmax
        out.append(f'<text x="{xv + 6:.1f}" y="{y + bar_h * 0.72:.1f}" class="val">{_fmt(it["value"], pct)}</text>')
    out.append("</svg>")
    leg = ""
    if chance is not None or any("chance" in i for i in items):
        leg = f'<div class="legend"><span class="key s1"></span>observé <span class="key chance-key"></span>{escape(chance_label)}</div>'
    return leg + "".join(out) + (f'<p class="note">{note}</p>' if note else "")


def paired(groups, *, width=640, height=240, pct=True, labels=("observé", "hasard")) -> str:
    """groups: list of (label, observed, expected). Vertical paired bars."""
    n = len(groups)
    top = nice(max(max(o, e) for _, o, e in groups) * 1.05)
    pw, ph, x0, y0 = width - 60, height - 50, 44, 10
    bw = pw / n
    out = [f'<div class="legend"><span class="key s1"></span>{labels[0]} <span class="key s0"></span>{labels[1]}</div>',
           f'<svg class="chart" viewBox="0 0 {width} {height}" width="100%" role="img">']
    for k in range(5):
        y = y0 + ph - ph * k / 4
        out.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + pw}" y2="{y:.1f}" class="grid"/>')
        out.append(f'<text x="{x0 - 6}" y="{y + 4:.1f}" class="axis" text-anchor="end">{_fmt(top * k / 4, pct)}</text>')
    for i, (lab, o, e) in enumerate(groups):
        cx = x0 + bw * i + bw / 2
        w = min(26, bw / 3)
        for v, cls, dx, nm in ((o, "s1", -w / 2 - 1, labels[0]), (e, "s0", w / 2 + 1, labels[1])):
            hh = ph * v / top
            out.append(f'<g class="mark"><title>{escape(lab)} — {nm} : {_fmt(v, pct)}</title>'
                       f'<rect x="{cx + dx - w / 2:.1f}" y="{y0 + ph - hh:.1f}" width="{w:.1f}" height="{hh:.1f}" rx="3" class="{cls}"/></g>')
        out.append(f'<text x="{cx:.1f}" y="{height - 22}" class="axis" text-anchor="middle">{escape(lab)}</text>')
    out.append("</svg>")
    return "".join(out)


def lines(series, *, width=640, height=280, xlab="", pct=True, xlabels=None) -> str:
    """series: list of (name, role, [(x, y), …]) on a shared x axis; each line is
    labelled at its end (direct label) and in the legend."""
    xs = sorted({x for _, _, pts in series for x, _ in pts})
    top = nice(max(y for _, _, pts in series for _, y in pts) * 1.05) if not pct else 1.0
    x0, y0, pw, ph = 46, 10, width - 190, height - 50
    sx = lambda v: x0 + pw * (v - xs[0]) / ((xs[-1] - xs[0]) or 1)  # noqa: E731
    sy = lambda v: y0 + ph - ph * v / top  # noqa: E731
    out = ['<div class="legend">' + " ".join(f'<span class="key {r}"></span>{escape(n)}' for n, r, _ in series) + "</div>",
           f'<svg class="chart" viewBox="0 0 {width} {height}" width="100%" role="img">']
    for k in range(5):
        yv = top * k / 4
        out.append(f'<line x1="{x0}" y1="{sy(yv):.1f}" x2="{x0 + pw}" y2="{sy(yv):.1f}" class="grid"/>')
        out.append(f'<text x="{x0 - 6}" y="{sy(yv) + 4:.1f}" class="axis" text-anchor="end">{_fmt(yv, pct)}</text>')
    for x in xs:
        lab = xlabels[x] if xlabels else x
        out.append(f'<text x="{sx(x):.1f}" y="{height - 24}" class="axis" text-anchor="middle">{escape(str(lab))}</text>')
    for name, role, pts in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(x):.1f},{sy(y):.1f}" for i, (x, y) in enumerate(pts))
        out.append(f'<path d="{d}" fill="none" class="ln-{role}" stroke-width="2"/>')
        for x, y in pts:
            out.append(f'<g class="mark"><title>{escape(name)} — {x} : {_fmt(y, pct)}</title>'
                       f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4" class="{role} dot"/></g>')
        lx, ly = pts[-1]
        out.append(f'<text x="{sx(lx) + 8:.1f}" y="{sy(ly) + 4:.1f}" class="plab">{escape(name)} {_fmt(ly, pct)}</text>')
    out.append(f'<text x="{x0 + pw / 2}" y="{height - 6}" class="axis" text-anchor="middle">{escape(xlab)}</text>')
    out.append("</svg>")
    return "".join(out)


def signed(groups, *, width=720, label_w=190, bar_h=14, gap=16, labels=("a", "b"), span=None) -> str:
    """groups: list of (label, a, b), values in points of percentage, positive or negative,
    drawn from a central zero: two bars per group, with a text value."""
    m = span or max(abs(x) for _, a, b in groups for x in (a, b)) * 1.1
    pw = width - label_w - 50
    x0 = label_w + pw / 2
    h = len(groups) * (2 * bar_h + 3 + gap) + 26
    sx = lambda v: x0 + pw / 2 * v / m  # noqa: E731
    out = [f'<div class="legend"><span class="key s1"></span>{escape(labels[0])} <span class="key s2"></span>{escape(labels[1])}</div>',
           f'<svg class="chart" viewBox="0 0 {width} {h}" width="100%" role="img">',
           f'<line x1="{x0:.1f}" y1="2" x2="{x0:.1f}" y2="{h - 20}" class="zero"/>']
    for k in (-1, -0.5, 0.5, 1):
        xg = sx(m * k)
        out.append(f'<line x1="{xg:.1f}" y1="2" x2="{xg:.1f}" y2="{h - 20}" class="grid"/>')
        out.append(f'<text x="{xg:.1f}" y="{h - 6}" class="axis" text-anchor="middle">{m * k:+.0f}</text>')
    for n, (lab, a, b) in enumerate(groups):
        y = 4 + n * (2 * bar_h + 3 + gap)
        out.append(f'<text x="{label_w - 8}" y="{y + bar_h + 5:.1f}" class="lab" text-anchor="end">{escape(lab)}</text>')
        for v, role, dy, nm in ((a, "s1", 0, labels[0]), (b, "s2", bar_h + 3, labels[1])):
            xa, xb = sorted((x0, sx(v)))
            out.append(f'<g class="mark"><title>{escape(lab)} — {escape(nm)} : {v:+.0f} points</title>'
                       f'<rect x="{xa:.1f}" y="{y + dy}" width="{max(xb - xa, 1.5):.1f}" height="{bar_h}" rx="3" class="{role}"/></g>')
            tx = xb + 5 if v >= 0 else xa - 5
            anchor = "start" if v >= 0 else "end"
            out.append(f'<text x="{tx:.1f}" y="{y + dy + bar_h - 3}" class="val" text-anchor="{anchor}">{v:+.0f}</text>')
    out.append("</svg>")
    return "".join(out)


def scatter(points, *, width=640, height=360, xlab="", ylab="", xlog=False, yline=None, label_key="label") -> str:
    """points: dicts {x, y, label, show (bool), role}."""
    import math
    xs = [math.log10(p["x"]) if xlog else p["x"] for p in points]
    ys = [p["y"] for p in points]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys + [yline or ys[0]]) * 0.95, max(ys + [yline or ys[0]]) * 1.03
    x0, y0, pw, ph = 50, 10, width - 70, height - 50
    sx = lambda v: x0 + pw * ((math.log10(v) if xlog else v) - xmin) / (xmax - xmin or 1)
    sy = lambda v: y0 + ph - ph * (v - ymin) / (ymax - ymin or 1)
    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" width="100%" role="img">']
    for k in range(5):
        yv = ymin + (ymax - ymin) * k / 4
        out.append(f'<line x1="{x0}" y1="{sy(yv):.1f}" x2="{x0 + pw}" y2="{sy(yv):.1f}" class="grid"/>')
        out.append(f'<text x="{x0 - 6}" y="{sy(yv) + 4:.1f}" class="axis" text-anchor="end">{yv:.2f}</text>')
    for k in range(5):
        xv = xmin + (xmax - xmin) * k / 4
        lab = f"{10 ** xv:.0f}" if xlog else f"{xv:.2f}"
        out.append(f'<text x="{x0 + pw * k / 4:.1f}" y="{height - 26}" class="axis" text-anchor="middle">{lab}</text>')
    if yline is not None:
        out.append(f'<line x1="{x0}" y1="{sy(yline):.1f}" x2="{x0 + pw}" y2="{sy(yline):.1f}" class="chance"/>')
        out.append(f'<text x="{x0 + pw}" y="{sy(yline) - 5:.1f}" class="axis" text-anchor="end">الصدفة = 1</text>')
    for p in points:
        cx, cy = sx(p["x"]), sy(p["y"])
        out.append(f'<g class="mark"><title>{escape(p.get("tip", p[label_key]))}</title>'
                   f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" class="{p.get("role", "s1")} dot"/></g>')
        if p.get("show"):
            if p.get("anchor") == "end":      # label on the left of a point near the right edge
                out.append(f'<text x="{cx - 7:.1f}" y="{cy + 4:.1f}" class="plab" text-anchor="end">{escape(p[label_key])}</text>')
            else:
                out.append(f'<text x="{cx + 7:.1f}" y="{cy + 4:.1f}" class="plab">{escape(p[label_key])}</text>')
    out.append(f'<text x="{x0 + pw / 2}" y="{height - 6}" class="axis" text-anchor="middle">{escape(xlab)}</text>')
    out.append(f'<text x="12" y="{y0 + ph / 2}" class="axis" transform="rotate(-90 12 {y0 + ph / 2})" text-anchor="middle">{escape(ylab)}</text>')
    out.append("</svg>")
    return "".join(out)
