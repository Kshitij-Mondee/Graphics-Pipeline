"""Render every glyph to a token-driven SVG asset (the deliverable) plus baked
PNG preview sheets per theme (for the human eye). Deterministic; no RNG."""
import argparse, io, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../src
sys.path.insert(0, ROOT)
from common import theme as T, svg as S
from glyphs import glyph_lib as G
import cairosvg
from PIL import Image, ImageDraw, ImageFont

OUT_DEFAULT = os.path.join(ROOT, "..", "outputs", "glyphs")

def _font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
              "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def _png(body, w, h, theme, palette, scale):
    baked = T.to_baked(S.wrap(w, h, body, with_bg=False), theme, palette)
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=baked.encode(),
                      output_width=w*scale, output_height=h*scale))).convert("RGBA")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--preview-themes", nargs="*", default=["dark", "light"])
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    if args.list:
        print("\n".join(G.ORDER)); return
    theme = T.load(); os.makedirs(args.out, exist_ok=True)

    # 1) canonical token SVG assets (reusable, reskinnable)
    for name in G.ORDER:
        w, h, body = G.GLYPHS[name]()
        svg = T.style_block(theme) + "\n" + T.to_tokens(S.wrap(w, h, body), theme)
        with open(os.path.join(args.out, f"glyph.{name}.svg"), "w") as f:
            f.write(svg)

    # 2) baked PNG preview sheet per theme (PIL-composited = robust)
    for pal in args.preview_themes:
        imgs = []
        for name in G.ORDER:
            w, h, body = G.GLYPHS[name]()
            imgs.append((name, _png(body, w, h, theme, pal, args.scale)))
        bg = T.hexrgb(T.palette(theme, pal)["bg"]); ink = T.hexrgb(T.palette(theme, pal)["muted"])
        pad, lbl, gap = 48, 56, 40
        W = max(i.width for _, i in imgs) + pad*2
        Ht = pad + sum(lbl + i.height + gap for _, i in imgs) - gap + pad
        sheet = Image.new("RGBA", (W, Ht), bg + (255,)); d = ImageDraw.Draw(sheet); f = _font(30); y = pad
        for name, im in imgs:
            d.text((pad, y), name.upper().replace("_", " "), font=f, fill=ink); y += lbl
            sheet.alpha_composite(im, ((W - im.width)//2, y)); y += im.height + gap
        sheet.convert("RGB").save(os.path.join(args.out, f"preview.gallery.{pal}.png"))
    print(f"[glyphs] {len(G.ORDER)} token SVGs + {len(args.preview_themes)} preview sheets -> {args.out}")

if __name__ == "__main__":
    main()
