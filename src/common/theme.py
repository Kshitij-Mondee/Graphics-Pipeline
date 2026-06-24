"""Theme tokens = single source of truth (config/theme.json).
Drawing code uses @token@ markers; we substitute them into either CSS
variables (the reusable asset) or baked hex (for raster previews)."""
import json, os, re
_DEF = os.path.join(os.path.dirname(__file__), "..", "..", "config", "theme.json")

def load(path=None):
    with open(path or _DEF) as f:
        return json.load(f)

def palette(theme, name=None):
    return theme["palettes"][name or theme.get("active", "dark")]

def prefix(theme):
    return theme.get("css_var_prefix", "--gp-")

_TOK = re.compile(r"@([a-z0-9_]+)@")

def to_tokens(svg, theme, name=None):
    """@accent@ -> var(--gp-accent, <active-theme hex fallback>)  [the reusable asset]"""
    pal, pre = palette(theme, name), prefix(theme)
    return _TOK.sub(lambda m: f"var({pre}{m.group(1)}, {pal.get(m.group(1), '#888888')})", svg)

def to_baked(svg, theme, name):
    """@accent@ -> concrete hex for the chosen palette  [for PNG/raster previews]"""
    pal = palette(theme, name)
    return _TOK.sub(lambda m: pal.get(m.group(1), "#888888"), svg)

def style_block(theme, name=None):
    pal, pre = palette(theme, name), prefix(theme)
    body = ";".join(f"{pre}{k}:{v}" for k, v in pal.items())
    return f"<style>:root{{{body}}}</style>"

def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
