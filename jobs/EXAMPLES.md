# Copy-paste recipes

```bash
python pipeline.py doctor                                  # check environment first
python pipeline.py glyphs                                  # all domain glyphs (SVG + previews)
python pipeline.py sketches                                # rough.js hand-drawn SVGs + previews
python pipeline.py anim --concept clt                      # CLT animation -> outputs/animation/clt.gif
python pipeline.py anim --concept pvalue --fps 20          # p-value sweep -> pvalue.gif
python pipeline.py anim --concept clt --gifski             # use gifski for max-quality GIF (if installed)
python pipeline.py gif outputs/animation/clt/frames out.gif --width 900
python pipeline.py all                                     # everything renderable without Manim

# Manim (run on YOUR machine - see README "What you need to do"):
python pipeline.py anim --engine manim --scene NormalAreaScene --quality l   # quick preview
manim -qh --format=gif src/animation/scenes_manim.py CLTScene                # final GIF
```

## Concept teaching animations (Manim — run on your machine)

```bash
manim -pql src/animation/scenes_concepts.py NeuralNetScene       # neural-net forward pass
manim -pql src/animation/scenes_concepts.py LLMScene             # LLM next-token prediction loop
manim -pql src/animation/scenes_concepts.py PacketRoutingScene   # internet packet routing
# final 1080p or GIF:
manim -qh src/animation/scenes_concepts.py NeuralNetScene
manim -qh --format=gif src/animation/scenes_concepts.py LLMScene
```

## GPU (OpenGL) rendering — faster on a machine with a GPU
```bash
# direct:
manim -pql --renderer=opengl --write_to_movie src/animation/scenes_concepts.py NeuralNetScene
manim -qh  --renderer=opengl --write_to_movie --use_projection_stroke_shaders --use_projection_fill_shaders \
      src/animation/scenes_concepts.py PacketRoutingScene
# via the pipeline wrapper:
python pipeline.py anim --engine manim --file src/animation/scenes_concepts.py --scene LLMScene --opengl
```

## Parallel rendering (see PARALLEL_RENDERING.md)
```bash
python src/animation/render_parallel.py --list          # list all Manim scenes
python pipeline.py manim-all --jobs 4 --quality h        # all scenes, 4 at a time
python pipeline.py manim-all NeuralNetScene LLMScene --jobs 2 --opengl
python pipeline.py anim --concept clt --jobs 0           # frame-parallel (all cores)
```
