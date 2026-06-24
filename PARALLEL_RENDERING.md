# Parallel rendering — a proper guide

Rendering is embarrassingly parallel, but **what** you parallelize depends on the engine.
There are two levels. Use Level 1 for Manim, Level 2 for the matplotlib animator.

| Level | What runs in parallel | Engine | Command | Verified here |
|---|---|---|---|---|
| **1. Across scenes** | many whole scenes at once, one process each | **Manim** | `python pipeline.py manim-all --jobs 4` | discovery ✓ (run on your machine) |
| **2. Across frames** | the frames of one animation, split over a pool | matplotlib animator | `python pipeline.py anim --concept clt --jobs 4` | **1.67× on 2 cores, byte-identical** ✓ |

> **Why two levels?** Manim (Community) does **not** parallelize the frames of a *single* scene — one
> scene = one core. So to use all your cores with Manim you run **several scenes at once**. The
> matplotlib animator is different: its frames are fully independent, so we split *one* animation's
> frames across a process pool.

---

## Level 1 — render many Manim scenes at once

`render_parallel.py` discovers every `Scene` in `scenes_manim.py` + `scenes_concepts.py` and runs
them N at a time.

```bash
# list what will be rendered
python src/animation/render_parallel.py --list

# render ALL scenes, 4 at a time, final quality
python pipeline.py manim-all --jobs 4 --quality h
#   (0 = use all cores)  python pipeline.py manim-all --jobs 0

# only specific scenes, as GIFs, on the GPU
python pipeline.py manim-all NeuralNetScene LLMScene --jobs 2 --gif --opengl

# or call the runner directly (same flags)
python src/animation/render_parallel.py --jobs 4 -q h
```

It prints per-scene status + timing and a summary like
`Done: 5/5 ok | wall 41s | serial would be ~150s | saved ~109s`.

**How many `--jobs`?** Start with your **physical** core count. Manim is also **RAM-hungry**
(complex scenes can use 1–3 GB each), so if you see swapping/OOM, lower `--jobs`. With `--opengl`,
keep `--jobs` small (2–3): all those processes share **one GPU** and will contend.

---

## Level 2 — render one animation's frames in parallel

The matplotlib animator (`anim_matplotlib.py`) renders independent frames, so `--jobs` splits them
across worker processes. Measured here on a 2-core sandbox:

```
serial   (--jobs 1):  10.8s
parallel (--jobs 2):   6.5s   -> 1.67x, and frames byte-identical to serial
```

```bash
python pipeline.py anim --concept clt --jobs 0     # 0 = all cores
python pipeline.py anim --concept pvalue --jobs 4
# direct (frames only, no GIF):
python src/animation/anim_matplotlib.py --concept clt --jobs 8 --frames-dir outputs/animation/clt/frames
```

Scaling is sublinear (each worker re-imports matplotlib and rebuilds the shared data, ~0.5–1s of
fixed cost), so the win grows with frame count and core count. The final GIF encode (ffmpeg) is a
single fast step afterward.

---

## Determinism (important)

Frames are keyed to their **index**, not to render order: the per-frame "current sample" uses
`np.random.default_rng(1000 + i)`, and all shared data is seeded. So **serial and parallel produce
byte-identical PNGs** — verified above (70/70 identical). You can parallelize freely without changing
a single pixel. (Manim/OpenGL output can still vary across GPUs — that's a renderer property, not a
parallelism one; see the GPU notes in the README.)

---

## The other big speed levers (often bigger than core count)

1. **Iterate at low quality.** `-ql` (480p15) is many times faster than `-qh` (1080p60). Only render
   `-qh` once you're happy. (Roughly: pixels × fps scale the work.)
2. **Caching.** Manim caches unchanged animations as partial movie files and reuses them — re-renders
   are fast. Don't pass `--disable_caching`.
3. **No LaTeX.** Our scenes avoid `MathTex/Tex/DecimalNumber` on purpose; LaTeX is the classic time
   sink (and a hard dependency). Keep it that way unless you need real math typesetting.
4. **GPU** (`--opengl`) for heavy/3D/many-mobject scenes — see the README's GPU section.

Stacking these: iterate `-ql` while editing → `manim-all --jobs <cores> -q h` for the final batch.

---

## Troubleshooting

- **Windows**: process pools use `spawn`, which re-imports the module — that's why the worker code is
  at module top level and runs under `if __name__ == "__main__"`. Always launch via the `python
  pipeline.py ...` entry point (not by pasting worker code into a REPL).
- **It got slower with more jobs**: you exceeded physical cores or hit RAM swapping (Manim) — lower
  `--jobs`. Hyperthreads rarely help CPU-bound rendering.
- **GPU contention**: don't run many `--opengl` jobs at once; one GPU, 2–3 jobs max.
- **Out of memory**: fewer jobs, or render scenes in smaller batches (pass explicit scene names).
- **Antivirus** on Windows can slow subprocess spawning; whitelist your project folder if startup is
  sluggish.
