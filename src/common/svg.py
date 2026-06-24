"""Tiny SVG string helpers shared by renderers. Colours are @token@ markers
resolved later by common.theme. Everything here is pure + deterministic."""
FONT = 'font-family="Inter, ui-sans-serif, system-ui, Arial, sans-serif"'

def wrap(w, h, body, style="", with_bg=False):
    bg = f'<rect width="{w}" height="{h}" fill="@bg@"/>' if with_bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">\n{style}\n{bg}\n{body}\n</svg>\n')

def line(x1, y1, x2, y2, stroke, w=2, dash=None, opacity=1):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' stroke-opacity="{opacity}"' if opacity != 1 else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{w}"{d}{o} stroke-linecap="round"/>')

def text(x, y, s, fill, size=20, anchor="middle", weight=400, italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{st} {FONT}>{s}</text>')

def circle(cx, cy, r, fill, stroke=None, w=0):
    s = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ""
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"{s}/>'

def polyline(pts, stroke, w=3):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>'

def polygon(pts, fill, opacity=1):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    o = f' fill-opacity="{opacity}"' if opacity != 1 else ""
    return f'<polygon points="{p}" fill="{fill}"{o}/>'

def rect(x, y, w, h, fill, rx=0, opacity=1):
    o = f' fill-opacity="{opacity}"' if opacity != 1 else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" rx="{rx}"{o}/>'
