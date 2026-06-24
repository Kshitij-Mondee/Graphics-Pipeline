# Graphics Pipeline

A small, standalone, **code-rendered** graphics pipeline whose entire job is to produce
**animations, GIFs, glyphs and hand-drawn illustrations** for educational video — deterministically,
theme-able, and cheap to run at scale. No photorealism, no stock art, no generative-image models.

It mirrors RedTee's disciplines (code-rendered over generative · token-driven colours · deterministic ·
no clip-art) but does **not** depend on the RedTee repo — point it anywhere.

---

## Quick start

```bash
# 1. one-time setup
pip install -r requirements.txt        # Python renderers (glyphs + animations)
npm install                            # rough.js (sketches) — pipeline can also do this for you

# 2. ALWAYS run this first — it tells you what's installed and what you must add
python pipeline.py doctor

# 3. render
python pipeline.py glyphs              # token-SVG domain glyphs + theme previews
python pipeline.py sketches            # hand-drawn SVGs + theme previews
python pipeline.py anim --concept clt  # a concept animation -> outputs/animation/clt.gif
python pipeline.py all                 # everything that runs without Manim
```

On Windows you can use `run.bat doctor`; on macOS/Linux `./run.sh doctor`.

---

## What this produces (three renderers, one theme)

| Renderer | Command | Output | Engine |
|---|---|---|---|
| **Glyphs** | `pipeline.py glyphs` | `outputs/glyphs/glyph.*.svg` (+ `preview.gallery.<theme>.png`) | NumPy/SciPy → token SVG |
| **Animations / GIFs** | `pipeline.py anim --concept clt\|pvalue` | `outputs/animation/<concept>.gif` (+ frames) | matplotlib → frames → ffmpeg GIF |
| **Premium clips** | `pipeline.py anim --engine manim --scene <S>` | `media/…` (Manim's output) | **Manim (runs on your machine)** |
| **Sketches** | `pipeline.py sketches` | `outputs/sketches/sketch.*.svg` (+ previews) | rough.js (Node) → token SVG |

All colours come from **`config/theme.json`** (palettes: `dark`, `light`, `client_bold`). Change the
active palette or add your own and **every renderer reskins** — glyphs and sketches keep their colours
as CSS variables (`var(--gp-accent, …)`), so they also reskin live inside a browser/Remotion host.

---

## ⭐ What you need to do (and what Cowork can't)

Cowork (this assistant) **can** generate all the code and render glyphs, sketches, and matplotlib
animations/GIFs for you. There is exactly **one** thing it can't do — **run Manim** — because Manim
needs a system library (`pangocairo`) that can't be installed in the Cowork sandbox. That step is
yours, and it's easy. `python pipeline.py doctor` prints this same map for your machine.

| Step | Who | What to do |
|---|---|---|
| Generate/refine pipeline code | **Cowork** | Already done — in this folder. |
| Render glyphs / sketches / matplotlib GIFs | **Cowork or you** | `python pipeline.py glyphs` / `sketches` / `anim`. Proven outputs are already in `outputs/`. |
| Install Python deps | **You (once)** | `pip install -r requirements.txt` |
| Install **ffmpeg** (needed for GIFs) | **You (once)** | Windows `winget install Gyan.FFmpeg` · macOS `brew install ffmpeg` · Linux `sudo apt install ffmpeg` |
| Install **Node.js** (needed for sketches) | **You (once)** | Windows `winget install OpenJS.NodeJS` · macOS `brew install node` · Linux `sudo apt install nodejs npm` |
| Install + run **Manim** (premium clips) | **You** | See the next section. **This is the step Cowork cannot do.** |
| Pick concepts / tweak palette / commit assets | **You** | Edit `config/theme.json`, choose scenes, keep final renders. |

---

## Manim — the step that's yours

Manim is the premium engine for clips where motion *is* the teaching (area-under-curve, the Central
Limit Theorem, gradient descent). Two scenes are written and ready in
`src/animation/scenes_manim.py`: **`NormalAreaScene`** and **`CLTScene`**.

**Install (per OS):**

```bash
# Windows  (PowerShell)
winget install Gyan.FFmpeg
pip install manim                 # prebuilt wheels usually just work

# macOS
brew install ffmpeg py3cairo pango
pip install manim

# Linux (Debian/Ubuntu)
sudo apt install ffmpeg libcairo2-dev libpango1.0-dev
pip install manim
```

**Render:**

```bash
# validate fast first (low quality, opens the file):
manim -pql src/animation/scenes_manim.py NormalAreaScene
# final 1080p, or straight to GIF:
manim -qh  src/animation/scenes_manim.py CLTScene
manim -qh --format=gif src/animation/scenes_manim.py CLTScene
# or via the pipeline (it checks the install and guides you if missing):
python pipeline.py anim --engine manim --scene CLTScene --quality h
```

Notes: the scenes use `Text` (Pango), so **LaTeX is not required**. Manim's `MathTex`, `Tex`, `DecimalNumber`, `Integer` and `Axes(include_numbers=True)` all shell out to LaTeX and will fail with `WinError 2` if no LaTeX engine is installed - these scenes avoid them on purpose. Install MiKTeX only if you deliberately add LaTeX-based math. Always run `-ql` once to confirm a scene renders before `-qh`.
**If you don't want to install Manim at all**, the matplotlib path
(`pipeline.py anim --concept clt`) produces an equivalent CLT GIF with zero extra setup — that's the
one already rendered in `outputs/animation/clt.gif`.

---

## Parallel & GPU rendering

Use all your cores. **Manim**: render many scenes at once (`python pipeline.py manim-all --jobs 4`) -
one scene per core, since Manim can't parallelize a single scene's frames. **matplotlib animator**:
split one animation's frames across a pool (`python pipeline.py anim --concept clt --jobs 0`;
measured 1.67x on 2 cores, byte-identical output). GPU: add `--opengl`. Full guide with tuning,
determinism, and troubleshooting: **PARALLEL_RENDERING.md**.

## Theming

`config/theme.json` is the single source of truth:

```json
{ "active": "dark",
  "palettes": { "dark": { "accent": "#5b9cff", "...": "..." }, "light": { "...": "..." } } }
```

Set `"active"` to any palette and re-render. Glyphs/sketches emit `var(--gp-accent, <hex>)`, so you can
also override the tokens from the host page/Remotion to reskin without re-rendering.

---

## Determinism

No renderer uses unseeded randomness; matplotlib/Manim "random" data is seeded
(`np.random.default_rng(7)`), and rough.js shapes use fixed `seed`s. Identical inputs → identical
output. Treat animation clips/GIFs as **render-once, version-pinned committed assets** (like audio
beds); the live, in-gate assets are the coded SVGs.

---

## Extending

- **New glyph:** add a builder to `src/glyphs/glyph_lib.py`, register it in `GLYPHS`, document it in
  `catalog.json`. Use `@token@` colour markers only.
- **New animation concept:** add a function to `CONCEPTS` in `src/animation/anim_matplotlib.py`
  (or a new `Scene` in `scenes_manim.py`).
- **New sketch:** add a motif to `MOTIFS` in `src/sketches/sketch_lib.js` (fixed `seed` = deterministic).

## Layout

```
Graphics_Pipeline/
  pipeline.py          run.bat / run.sh        # entry points
  config/theme.json    requirements.txt  package.json
  src/common/          # theme loader + SVG helpers (shared)
  src/glyphs/          # glyph_lib.py, render_glyphs.py, catalog.json
  src/animation/       # scenes_manim.py, anim_matplotlib.py, encode_gif.py, render_manim.py
  src/sketches/        # sketch_lib.js, render_sketches.js, bake_preview.py
  jobs/EXAMPLES.md     # copy-paste recipes
  outputs/             # rendered assets land here
```
