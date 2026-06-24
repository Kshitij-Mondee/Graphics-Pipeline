"""Manim scenes for the Graphics Pipeline. Run these on your machine (Manim
cannot build in the Cowork sandbox - it needs system pangocairo). Colours load
from config/theme.json so scenes match every other renderer.

Validate fast, then render final:
    manim -pql src/animation/scenes_manim.py NormalAreaScene      # quick preview
    manim -qh  src/animation/scenes_manim.py CLTScene             # 1080p final
Add --format=gif to get a GIF directly.

NO LaTeX REQUIRED: every label uses Text() (Pango). IMPORTANT - do NOT use
MathTex(), Tex(), DecimalNumber(), Integer() or Axes(include_numbers=True):
they all shell out to a LaTeX engine and will fail if LaTeX isn't installed.
If you want LaTeX-quality math, install MiKTeX (Windows) / TeX Live first.
"""
import json, math, os
import numpy as np
from manim import (Scene, Axes, Text, ValueTracker, VGroup, Rectangle,
                   always_redraw, Create, FadeIn, Transform, LaggedStart, GrowFromEdge,
                   linear, UP, DOWN)

_CFG = os.path.join(os.path.dirname(__file__), "..", "..", "config", "theme.json")
_T = json.load(open(_CFG)); P = _T["palettes"][_T.get("active", "dark")]


class NormalAreaScene(Scene):
    """Sweep a shaded area under the standard Normal curve; read off probability.
    LaTeX-free: the live probability is a Text() updater (not DecimalNumber).
    Layout: title pinned top, plot pushed to the bottom, readout stacked under the
    title (both centered) so nothing can overlap regardless of text width."""
    def construct(self):
        self.camera.background_color = P["bg"]
        title = Text("Area under the curve = probability", color=P["ink"], font_size=30).to_edge(UP, buff=0.35)
        ax = Axes(x_range=[-4, 4, 1], y_range=[0, 0.5, 0.1], x_length=11, y_length=4.6,
                  axis_config={"color": P["muted"], "stroke_width": 2, "include_tip": False})
        ax.to_edge(DOWN, buff=0.55)
        graph = ax.plot(lambda x: math.exp(-x*x/2)/math.sqrt(2*math.pi),
                        x_range=[-4, 4], color=P["accent"], stroke_width=5)
        self.play(FadeIn(title)); self.play(Create(ax)); self.play(Create(graph))
        t = ValueTracker(-4.0)
        area = always_redraw(lambda: ax.get_area(graph, x_range=(-4, t.get_value()),
                                                 color=P["accent2"], opacity=0.55))

        def readout():
            z = t.get_value(); p = 0.5 * (1 + math.erf(z / math.sqrt(2)))
            return Text(f"P(Z < {z:.2f}) = {p:.3f}", color=P["accent2"], font_size=30).next_to(title, DOWN, buff=0.3)
        label = always_redraw(readout)
        self.add(area, label)
        self.play(t.animate.set_value(1.645), run_time=4.5, rate_func=linear)
        self.wait(1.2)


class CLTScene(Scene):
    """Means of samples from a clearly non-normal population pile up into a bell.
    LaTeX-free: only Text() + shapes; Axes has no numeric labels."""
    def construct(self):
        self.camera.background_color = P["bg"]
        rng = np.random.default_rng(7)
        pop = np.clip(np.concatenate([rng.normal(3, 0.7, 40000), rng.normal(7.2, 0.9, 30000)]), 0, 10)
        N = 30
        means = np.array([rng.choice(pop, N, replace=False).mean() for _ in range(400)])
        mu, se = pop.mean(), pop.std()/math.sqrt(N)
        title = Text("Central Limit Theorem", color=P["ink"], font_size=34).to_edge(UP, buff=0.35)
        ax = Axes(x_range=[mu-4*se, mu+4*se, se], y_range=[0, 0.62, 0.2], x_length=11, y_length=4.6,
                  axis_config={"color": P["muted"], "stroke_width": 2, "include_tip": False})
        ax.to_edge(DOWN, buff=0.7)
        edges = np.linspace(mu-4*se, mu+4*se, 26); ctr = (edges[:-1]+edges[1:])/2

        def bars_for(k):
            h, _ = np.histogram(means[:k], bins=edges, density=True)
            grp = VGroup()
            for c, hi in zip(ctr, h):
                if hi <= 0:
                    continue
                bot, top = ax.c2p(c, 0), ax.c2p(c, hi)
                w = abs(ax.c2p(edges[1], 0)[0] - ax.c2p(edges[0], 0)[0]) * 0.92
                r = Rectangle(width=w, height=abs(top[1]-bot[1]), stroke_width=1,
                              stroke_color=P["bg"], fill_color=P["accent"], fill_opacity=0.85)
                r.move_to((bot+top)/2)
                grp.add(r)
            return grp

        curve = ax.plot(lambda x: math.exp(-((x-mu)**2)/(2*se*se))/(se*math.sqrt(2*math.pi)),
                        x_range=[mu-4*se, mu+4*se], color=P["accent2"], stroke_width=5)
        self.play(FadeIn(title)); self.play(Create(ax))
        bars = bars_for(20)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05, run_time=2))
        for k in (60, 160, 400):
            self.play(Transform(bars, bars_for(k)), run_time=1.6)
        self.play(Create(curve)); self.wait(1.2)
