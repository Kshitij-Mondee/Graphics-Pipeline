"""Parametric, deterministic domain-glyph library -> token SVG bodies.
Every colour is an @token@ marker (resolved by common.theme). No RNG: identical
params -> byte-identical SVG. Fills the gap RedTee's GENRE_AWARE_VISUALS.md names.
Each builder returns (width, height, body_svg)."""
import numpy as np
from scipy.stats import norm
from common import svg as S


def _fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def normal_curve(W=760, H=340, z_crit=1.645, alpha=0.05, two_tailed=False):
    """Normal/bell curve with shaded rejection region(s). The hypothesis-test glyph."""
    x0, x1, base, top = 60, W - 60, H - 70, 40
    xs = np.linspace(-3.8, 3.8, 240); ys = norm.pdf(xs); ymax = ys.max()
    sx = lambda x: x0 + (x + 3.8) / 7.6 * (x1 - x0)
    sy = lambda y: base - (y / ymax) * (base - top)
    g = ["<g>", S.line(x0 - 6, base, x1 + 6, base, "@ink@", 2)]
    for t in (-3, -2, -1, 0, 1, 2, 3):
        g.append(S.line(sx(t), base, sx(t), base + 7, "@muted@", 2))
        g.append(S.text(sx(t), base + 28, str(t), "@muted@", 17))

    def tail(lo, hi):
        m = (xs >= lo) & (xs <= hi)
        pts = [(sx(xs[m][0]), base)] + list(zip(sx(xs[m]), sy(ys[m]))) + [(sx(xs[m][-1]), base)]
        return S.polygon(pts, "@accent@", opacity=0.30)

    if two_tailed:
        g.append(tail(z_crit, 3.8)); g.append(tail(-3.8, -z_crit))
        for zc in (z_crit, -z_crit):
            g.append(S.line(sx(zc), base, sx(zc), sy(norm.pdf(zc)), "@accent2@", 2.2, dash="2 6"))
        g.append(S.text(sx(2.7), sy(0.02) - 10, f"&#945;/2 = {alpha/2}", "@accent@", 18, weight=600))
        g.append(S.text(sx(-2.7), sy(0.02) - 10, f"&#945;/2 = {alpha/2}", "@accent@", 18, weight=600))
    else:
        g.append(tail(z_crit, 3.8))
        g.append(S.line(sx(z_crit), base, sx(z_crit), sy(norm.pdf(z_crit)), "@accent2@", 2.5, dash="2 6"))
        g.append(S.circle(sx(z_crit), sy(norm.pdf(z_crit)), 4.5, "@accent2@"))
        g.append(S.text(sx(2.55), sy(0.02) - 10, f"&#945; = {alpha}", "@accent@", 19, weight=600))
        g.append(S.text(sx(z_crit), base + 50, f"z* = {z_crit}", "@accent2@", 17, weight=600, italic=True))
    g.append(S.line(sx(0), base, sx(0), sy(ymax), "@muted@", 1.5, dash="4 6"))
    g.append(S.polyline(list(zip(sx(xs), sy(ys))), "@accent@", 3.5))
    g.append("</g>")
    return W, H, "\n".join(g)


def confidence_interval(W=760, H=200, lo=42.0, hi=58.0, mean=50.0, dom=(30, 70)):
    pad, axis = 70, H - 70; x0, x1 = pad, W - pad
    sx = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
    g = ["<g>", S.line(x0 - 8, axis, x1 + 8, axis, "@ink@", 2)]
    for t in range(dom[0], dom[1] + 1, 10):
        g.append(S.line(sx(t), axis, sx(t), axis + 7, "@muted@", 2))
        g.append(S.text(sx(t), axis + 28, str(t), "@muted@", 16))
    g.append(S.line(sx(lo), axis - 46, sx(hi), axis - 46, "@accent@", 8))
    for v in (lo, hi):
        g.append(S.line(sx(v), axis - 60, sx(v), axis - 32, "@accent@", 4))
        g.append(S.text(sx(v), axis - 70, _fmt(v), "@muted@", 15))
    g.append(S.circle(sx(mean), axis - 46, 9, "@accent2@", stroke="@surface@", w=3))
    g.append(S.text(sx(mean), axis - 78, f"x&#772; = {_fmt(mean)}", "@ink@", 17, weight=600))
    g.append("</g>")
    return W, H, "\n".join(g)


def number_line(W=760, H=170, mark=2.0, dom=(-3, 3), shade=(2, 3)):
    pad, axis = 70, H // 2 + 10; x0, x1 = pad, W - pad
    sx = lambda v: x0 + (v - dom[0]) / (dom[1] - dom[0]) * (x1 - x0)
    g = ["<g>", S.rect(sx(shade[0]), axis - 34, sx(shade[1]) - sx(shade[0]), 34, "@accent@", rx=4, opacity=0.20)]
    g.append(S.line(x0 - 10, axis, x1 + 10, axis, "@ink@", 2.5))
    g.append(S.polygon([(x1 + 20, axis), (x1 + 6, axis - 7), (x1 + 6, axis + 7)], "@ink@"))
    g.append(S.polygon([(x0 - 20, axis), (x0 - 6, axis - 7), (x0 - 6, axis + 7)], "@ink@"))
    for t in range(dom[0], dom[1] + 1):
        g.append(S.line(sx(t), axis - 7, sx(t), axis + 7, "@muted@", 2))
        g.append(S.text(sx(t), axis + 30, str(t), "@muted@", 16))
    g.append(S.circle(sx(mark), axis, 8, "@accent2@", stroke="@surface@", w=3))
    g.append(S.text(sx(mark), axis - 20, _fmt(mark), "@ink@", 16, weight=600))
    g.append("</g>")
    return W, H, "\n".join(g)


def axes_scatter(W=520, H=360):
    x0, y0, x1, y1 = 60, H - 60, W - 30, 30
    px = lambda f: x0 + (x1 - x0) * f
    py = lambda f: y0 - (y0 - y1) * f
    g = ["<g>"]
    for i in range(1, 5):
        g.append(S.line(x0, y0 - (y0 - y1) * i / 5, x1, y0 - (y0 - y1) * i / 5, "@line@", 1, opacity=0.7))
        g.append(S.line(x0 + (x1 - x0) * i / 5, y0, x0 + (x1 - x0) * i / 5, y1, "@line@", 1, opacity=0.7))
    pts = [(0.12, 0.18), (0.22, 0.30), (0.33, 0.28), (0.41, 0.46), (0.52, 0.50),
           (0.60, 0.62), (0.69, 0.58), (0.78, 0.74), (0.86, 0.80), (0.93, 0.88)]
    g.append(S.line(px(0.06), py(0.12), px(0.96), py(0.92), "@accent2@", 3, dash="2 7"))
    for fx, fy in pts:
        g.append(S.circle(px(fx), py(fy), 6, "@accent@"))
    g.append(S.line(x0, y0, x1 + 4, y0, "@ink@", 2.5))
    g.append(S.line(x0, y0, x0, y1 - 4, "@ink@", 2.5))
    g.append(S.polygon([(x1 + 14, y0), (x1 + 2, y0 - 6), (x1 + 2, y0 + 6)], "@ink@"))
    g.append(S.polygon([(x0, y1 - 14), (x0 - 6, y1 - 2), (x0 + 6, y1 - 2)], "@ink@"))
    g.append(S.text((x0 + x1) / 2, H - 18, "input", "@muted@", 17))
    g.append(f'<text x="22" y="{(y0+y1)/2:.1f}" fill="@muted@" font-size="17" text-anchor="middle" '
             f'transform="rotate(-90 22 {(y0+y1)/2:.1f})" {S.FONT}>outcome</text>')
    g.append("</g>")
    return W, H, "\n".join(g)


def bars(W=620, H=340, values=(3, 5, 4, 7, 6), labels=("A", "B", "C", "D", "E")):
    x0, x1, base, top = 70, W - 40, H - 60, 40
    vmax = max(values); n = len(values); slot = (x1 - x0) / n; bw = slot * 0.56
    g = ["<g>", S.line(x0 - 8, base, x1, base, "@ink@", 2)]
    for i, v in enumerate(values):
        cx = x0 + slot * (i + 0.5); h = (v / vmax) * (base - top)
        g.append(S.rect(cx - bw / 2, base - h, bw, h, "@accent@", rx=6))
        g.append(S.text(cx, base - h - 12, str(v), "@ink@", 16, weight=600))
        g.append(S.text(cx, base + 26, labels[i], "@muted@", 16))
    g.append("</g>")
    return W, H, "\n".join(g)


GLYPHS = {
    "normal_tail":          lambda: normal_curve(),
    "normal_two_tailed":    lambda: normal_curve(z_crit=1.96, alpha=0.05, two_tailed=True),
    "confidence_interval":  lambda: confidence_interval(),
    "number_line":          lambda: number_line(),
    "axes_scatter":         lambda: axes_scatter(),
    "bars":                 lambda: bars(),
}
ORDER = list(GLYPHS.keys())
