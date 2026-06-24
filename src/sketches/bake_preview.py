"""Bake the sketch SVGs (var(--gp-*) colours) into PNG previews per theme."""
import argparse, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from common import theme as T
import cairosvg

def bake(svg, pal):
    svg = re.sub(r"var\(--gp-([a-z0-9_]+),\s*#[0-9a-fA-F]+\)", lambda m: pal.get(m.group(1), "#888"), svg)
    rect = f'<rect x="0" y="0" width="100%" height="100%" fill="{pal["bg"]}"/>'
    return svg.replace("<style>", rect + "<style>", 1)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "..", "outputs", "sketches"))
    ap.add_argument("--themes", nargs="*", default=["dark", "light"])
    ap.add_argument("--scale", type=int, default=2)
    a = ap.parse_args()
    theme = T.load()
    svgs = [f for f in os.listdir(a.out) if f.startswith("sketch.") and f.endswith(".svg")]
    for fn in svgs:
        s = open(os.path.join(a.out, fn)).read(); base = fn[:-4]
        for th in a.themes:
            cairosvg.svg2png(bytestring=bake(s, T.palette(theme, th)).encode(),
                             write_to=os.path.join(a.out, f"preview.{base.split('.',1)[1]}.{th}.png"), scale=a.scale)
    print(f"[sketches] baked {len(svgs)} sketches x {len(a.themes)} themes -> {a.out}")

if __name__ == "__main__":
    main()
