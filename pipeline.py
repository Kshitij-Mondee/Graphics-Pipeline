#!/usr/bin/env python3
"""
Graphics Pipeline - one entry point to render animations, GIFs, glyphs and
hand-drawn illustrations. Everything is code-rendered, deterministic, and
theme-token driven (config/theme.json is the single source of truth).

    python pipeline.py doctor                 # what's installed / what YOU must install
    python pipeline.py glyphs                 # token-SVG domain glyphs + previews
    python pipeline.py sketches               # rough.js hand-drawn SVGs + previews
    python pipeline.py anim --concept clt     # concept animation -> GIF (no Manim needed)
    python pipeline.py anim --engine manim --scene CLTScene   # premium clip (needs local Manim)
    python pipeline.py gif <frames_dir> <out.gif>
    python pipeline.py all                     # everything renderable here
"""
import argparse, importlib.util, os, platform, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "outputs")
PY = sys.executable
OS = platform.system()

def _hint(win, mac, linux):
    return {"Windows": win, "Darwin": mac}.get(OS, linux)

def run(cmd, **kw):
    print("  $ " + " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, **kw)

# ---------------- doctor ----------------
def _pydep(mod):
    return importlib.util.find_spec(mod) is not None

def doctor(_a=None):
    print("\nGraphics Pipeline - environment check  (OS: %s)\n" % OS)
    rows = []
    core = all(_pydep(m) for m in ("numpy", "scipy", "matplotlib", "PIL", "cairosvg"))
    rows.append(("Python deps (numpy/scipy/matplotlib/pillow/cairosvg)", core, "REQUIRED",
                 "pip install -r requirements.txt"))
    rows.append(("ffmpeg (GIF/video encode)", bool(shutil.which("ffmpeg")), "REQUIRED",
                 _hint("winget install Gyan.FFmpeg", "brew install ffmpeg", "sudo apt install ffmpeg")))
    rows.append(("Node.js + npm (sketches)", bool(shutil.which("node")) and bool(shutil.which("npm")), "REQUIRED for sketches",
                 _hint("winget install OpenJS.NodeJS", "brew install node", "sudo apt install nodejs npm")))
    rows.append(("Manim (premium concept clips)", bool(shutil.which("manim")), "for `anim --engine manim`",
                 "pip install manim   " + _hint("(pip wheels usually suffice)",
                 "(first: brew install py3cairo pango)", "(first: sudo apt install libcairo2-dev libpango1.0-dev)")))
    rows.append(("gifski (max-quality GIF, optional)", bool(shutil.which("gifski")), "optional",
                 "cargo install gifski  (or https://gif.ski)"))
    rows.append(("LaTeX (only if you use MathTex in Manim)", bool(shutil.which("latex") or shutil.which("pdflatex")), "optional",
                 _hint("install MiKTeX", "brew install --cask mactex-no-gui", "sudo apt install texlive")))
    rows.append(("sketches deps installed (node_modules)", os.path.isdir(os.path.join(ROOT, "node_modules")), "auto",
                 "npm install   (pipeline runs this for you)"))
    w = max(len(r[0]) for r in rows)
    for name, ok, need, fix in rows:
        mark = "✓" if ok else "✗"
        print(f"  [{mark}] {name.ljust(w)}  {'' if ok else '-> ' + fix}")
    missing_req = [r for r in rows if not r[1] and "REQUIRED" in r[2]]
    print("\n  Cowork can render: glyphs, sketches, matplotlib animations + GIFs.")
    print("  YOU must run on your machine: Manim clips (it cannot build inside Cowork).")
    print("  Status: " + ("all required tools present ✓" if not missing_req
                           else "%d required tool(s) missing - see ->" % len(missing_req)) + "\n")
    return 0 if not missing_req else 1

# ---------------- renderers ----------------
def glyphs(a):
    return run([PY, os.path.join(SRC, "glyphs", "render_glyphs.py")]).returncode

def _ensure_node_modules():
    if not os.path.isdir(os.path.join(ROOT, "node_modules")):
        if not shutil.which("npm"):
            print("  ! npm not found - install Node.js (see `doctor`)."); return False
        run(["npm", "install", "--silent"], cwd=ROOT)
    return True

def sketches(a):
    if not _ensure_node_modules():
        return 2
    rc = run(["node", os.path.join(SRC, "sketches", "render_sketches.js")]).returncode
    if rc == 0:
        rc = run([PY, os.path.join(SRC, "sketches", "bake_preview.py")]).returncode
    return rc

def anim(a):
    if a.engine == "manim":
        cmd = [PY, os.path.join(SRC, "animation", "render_manim.py"), a.scene, "-q", a.quality, "--file", a.file]
        if a.gif:
            cmd.append("--gif")
        if a.opengl:
            cmd.append("--opengl")
        return run(cmd).returncode
    # matplotlib engine: frames -> GIF
    frames_dir = os.path.join(OUT, "animation", a.concept, "frames")
    r = run([PY, os.path.join(SRC, "animation", "anim_matplotlib.py"), "--concept", a.concept,
             "--frames-dir", frames_dir, "--jobs", str(getattr(a, "jobs", 0))], capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        sys.stderr.write(r.stderr); return r.returncode
    out_gif = os.path.join(OUT, "animation", a.concept + ".gif")
    sys.path.insert(0, os.path.join(SRC, "animation"))
    import encode_gif
    encode_gif.encode(frames_dir, out_gif, fps=a.fps, width=a.width, gifski=a.gifski)
    print("[anim] %s -> %s" % (a.concept, out_gif))
    return 0

def gif(a):
    sys.path.insert(0, os.path.join(SRC, "animation"))
    import encode_gif
    encode_gif.encode(a.frames_dir, a.out_gif, fps=a.fps, width=a.width, gifski=a.gifski)
    print("[gif] -> %s" % a.out_gif); return 0

def manim_all(a):
    cmd = [PY, os.path.join(SRC, "animation", "render_parallel.py")] + list(a.scenes)
    cmd += ["--jobs", str(a.jobs), "--quality", a.quality]
    if a.opengl:
        cmd.append("--opengl")
    if a.gif:
        cmd.append("--gif")
    if getattr(a, "files", None):
        cmd += ["--files", *a.files]
    return run(cmd).returncode


def do_all(a):
    doctor()
    print("== glyphs =="); glyphs(a)
    print("== sketches =="); sketches(a)
    print("== animation (matplotlib clt -> gif) ==")
    class _N: engine="matplotlib"; concept="clt"; fps=18; width=720; gifski=False; jobs=0
    anim(_N())
    print("\nManim clips are not auto-run (need local Manim). See: python pipeline.py anim --engine manim --scene CLTScene")
    return 0

def main():
    ap = argparse.ArgumentParser(description="Graphics Pipeline", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("doctor")
    sub.add_parser("glyphs")
    sub.add_parser("sketches")
    pa = sub.add_parser("anim")
    pa.add_argument("--engine", choices=["matplotlib", "manim"], default="matplotlib")
    pa.add_argument("--concept", default="clt", choices=["clt", "pvalue"])
    pa.add_argument("--scene", default="CLTScene")
    pa.add_argument("--quality", default="h", choices=list("lmph"))
    pa.add_argument("--gif", action="store_true")
    pa.add_argument("--opengl", action="store_true", help="use the GPU (OpenGL) renderer")
    pa.add_argument("--file", default=os.path.join(SRC, "animation", "scenes_manim.py"))
    pa.add_argument("--jobs", type=int, default=0, help="parallel frame workers for matplotlib (0 = all cores)")
    pa.add_argument("--fps", type=int, default=18); pa.add_argument("--width", type=int, default=720)
    pa.add_argument("--gifski", action="store_true")
    pg = sub.add_parser("gif")
    pg.add_argument("frames_dir"); pg.add_argument("out_gif")
    pg.add_argument("--fps", type=int, default=18); pg.add_argument("--width", type=int, default=720)
    pg.add_argument("--gifski", action="store_true")
    pm = sub.add_parser("manim-all")
    pm.add_argument("scenes", nargs="*")
    pm.add_argument("--jobs", type=int, default=0)
    pm.add_argument("--quality", default="l", choices=list("lmph"))
    pm.add_argument("--opengl", action="store_true")
    pm.add_argument("--gif", action="store_true")
    pm.add_argument("--files", nargs="*", default=None)
    sub.add_parser("all")
    a = ap.parse_args()
    fn = {"doctor": doctor, "glyphs": glyphs, "sketches": sketches, "anim": anim, "gif": gif,
          "manim-all": manim_all, "all": do_all}.get(a.cmd)
    if not fn:
        ap.print_help(); return 0
    sys.exit(fn(a))

if __name__ == "__main__":
    main()
