"""Concept teaching animations (Manim). Run on your machine - Manim cannot build
inside Cowork. Colours load from config/theme.json. LaTeX-FREE on purpose:
labels use Text() (Pango). Do NOT add MathTex/Tex/DecimalNumber/Integer or
Axes(include_numbers=True) without installing LaTeX.

    manim -pql src/animation/scenes_concepts.py NeuralNetScene
    manim -pql src/animation/scenes_concepts.py LLMScene
    manim -pql src/animation/scenes_concepts.py PacketRoutingScene
"""
import json, math, os
import numpy as np
from manim import (
    Scene, Circle, Dot, Line, Arrow, CurvedArrow, Rectangle, RoundedRectangle, Square,
    Text, VGroup, Create, Write, FadeIn, FadeOut, GrowFromCenter, GrowFromEdge, GrowArrow,
    Transform, ReplacementTransform, Indicate, Flash, MoveAlongPath, AnimationGroup, LaggedStart,
    smooth, linear, there_and_back, UP, DOWN, LEFT, RIGHT, UL, UR, DL, DR, ORIGIN, BOLD,
)

_CFG = os.path.join(os.path.dirname(__file__), "..", "..", "config", "theme.json")
_T = json.load(open(_CFG)); P = _T["palettes"][_T.get("active", "dark")]
BG, INK, MUT, AC, AC2, AC3, LN, SURF = (P["bg"], P["ink"], P["muted"], P["accent"],
                                        P["accent2"], P["accent3"], P["line"], P["surface"])

def label(txt, size=28, color=None, bold=False):
    return Text(txt, font_size=size, color=color or INK, weight=(BOLD if bold else "NORMAL"))


# ======================================================================
class NeuralNetScene(Scene):
    """A neural network 'thinks': a pulse of activation flows layer by layer,
    then we zoom in on what one neuron actually computes."""
    def construct(self):
        self.camera.background_color = BG
        title = label("How a neural network makes a decision", 32, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))

        sizes = [3, 4, 4, 2]
        xs = np.linspace(-5.0, 5.0, len(sizes))
        layers = []
        for li, n in enumerate(sizes):
            ys = np.linspace(1.7, -1.7, n) if n > 1 else [0.0]
            col = VGroup(*[Circle(radius=0.30, color=AC, stroke_width=3,
                                  fill_color=SURF, fill_opacity=1).move_to([xs[li], y, -0.3])
                           for y in ys])
            layers.append(col)
        net = VGroup(*layers).shift(DOWN*0.3)

        edges = []  # (line, src_idx, dst_idx)
        edge_group = VGroup()
        for a, b in zip(layers, layers[1:]):
            for s in a:
                for d in b:
                    ln = Line(s.get_center(), d.get_center(), color=LN, stroke_width=1.4, stroke_opacity=0.5)
                    edges.append((ln, a, b)); edge_group.add(ln)

        self.play(Create(edge_group, run_time=1.2),
                  LaggedStart(*[GrowFromCenter(n) for L in layers for n in L], lag_ratio=0.03, run_time=1.2))
        self.play(LaggedStart(*[Indicate(n, color=AC2, scale_factor=1.25) for n in layers[0]],
                              lag_ratio=0.15, run_time=0.8))

        # forward pass: pulses travel along edges, next layer lights up
        for a, b in zip(layers, layers[1:]):
            pulses = VGroup()
            anims = []
            for s in a:
                for d in b:
                    p = Dot(radius=0.07, color=AC2).move_to(s.get_center())
                    pulses.add(p)
                    anims.append(MoveAlongPath(p, Line(s.get_center(), d.get_center())))
            self.add(pulses)
            self.play(*anims, run_time=0.9, rate_func=smooth)
            self.play(LaggedStart(*[Indicate(n, color=AC2, scale_factor=1.25) for n in b],
                                  lag_ratio=0.1, run_time=0.6), FadeOut(pulses, run_time=0.4))

        # output verdict
        out = layers[-1]
        v1 = label("cat  0.92", 24, AC2, True).next_to(out[0], RIGHT, buff=0.3)
        v2 = label("dog  0.08", 22, MUT).next_to(out[1], RIGHT, buff=0.3)
        self.play(out[0].animate.set_fill(AC2, opacity=0.85), FadeIn(v1), FadeIn(v2))
        self.play(Flash(out[0], color=AC2, flash_radius=0.6))

        # zoom on one neuron's computation
        focus = layers[1][1]
        ring = Circle(radius=0.42, color=AC3, stroke_width=4).move_to(focus.get_center())
        eq = label("one neuron:  sum(weight x input) + bias  ->  activation", 22, INK).to_edge(DOWN, buff=0.6)
        panel = RoundedRectangle(corner_radius=0.18, width=eq.width+0.8, height=eq.height+0.55, color=AC3,
                                 fill_color=SURF, fill_opacity=0.96).move_to(eq)
        self.play(Create(ring), FadeIn(panel, shift=UP*0.2))
        self.play(Write(eq))
        self.wait(1.4)


# ======================================================================
class LLMScene(Scene):
    """An LLM predicts the next token from a probability distribution, appends it,
    and repeats - the autoregressive loop, made visible."""
    def construct(self):
        self.camera.background_color = BG
        title = label("How an LLM writes: predict the next token, repeat", 30, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))

        def token_box(word, w=1.15, fill=SURF, stroke=AC, tcol=INK):
            box = RoundedRectangle(corner_radius=0.12, width=w, height=0.7, color=stroke,
                                   stroke_width=2.5, fill_color=fill, fill_opacity=1)
            return VGroup(box, label(word, 24, tcol).move_to(box.get_center()))

        words = ["The", "cat", "sat", "on", "the"]
        toks = VGroup(*[token_box(w) for w in words]).arrange(RIGHT, buff=0.22).next_to(title, DOWN, buff=0.7)
        self.play(LaggedStart(*[FadeIn(t, shift=UP*0.15) for t in toks], lag_ratio=0.12, run_time=1.2))

        model = RoundedRectangle(corner_radius=0.2, width=4.6, height=1.0, color=AC2,
                                 fill_color=SURF, fill_opacity=1).next_to(toks, DOWN, buff=0.55)
        mlabel = label("Transformer (LLM)", 26, AC2, True).move_to(model.get_center())
        feed = Arrow(toks.get_bottom(), model.get_top(), buff=0.12, color=MUT, stroke_width=4)
        self.play(GrowArrow(feed), Create(model), Write(mlabel))

        # attention motif: last token attends to earlier ones
        last = toks[-1]
        att = VGroup(*[Line(last.get_top(), toks[i].get_top(), color=AC3,
                            stroke_width=1+3*wt, stroke_opacity=0.25+0.5*wt)
                       for i, wt in zip(range(len(toks)-1), [0.15, 0.5, 0.2, 0.8])])
        self.play(LaggedStart(*[Create(a) for a in att], lag_ratio=0.1, run_time=1.0))
        self.play(FadeOut(att, run_time=0.5))

        # probability distribution over next token
        cands = [("mat", 0.61), ("floor", 0.18), ("rug", 0.10), ("couch", 0.07), ("hat", 0.04)]
        rows = VGroup(); bars = []
        y0, x_anchor = -0.7, -2.2
        for i, (w, p) in enumerate(cands):
            y = y0 - i*0.62
            nm = label(w, 22, INK).move_to([x_anchor-1.5, y, 0])
            bw = p*6.2
            bar = Rectangle(width=bw, height=0.4, color=AC, fill_color=AC,
                            fill_opacity=0.9, stroke_width=0).move_to([x_anchor+bw/2, y, 0])
            pr = label(f"{p:.2f}", 20, MUT).move_to([x_anchor+bw+0.55, y, 0])
            rows.add(nm, bar, pr); bars.append((bar, pr))
        cap = label("probability of the next token", 22, MUT).move_to([x_anchor-0.2, y0+0.55, 0])
        self.play(FadeIn(cap))
        self.play(LaggedStart(*[GrowFromEdge(b, LEFT) for b, _ in bars], lag_ratio=0.12, run_time=1.4),
                  LaggedStart(*[FadeIn(pr) for _, pr in bars], lag_ratio=0.12, run_time=1.4),
                  *[FadeIn(rows[i*3]) for i in range(len(cands))])

        win_bar = bars[0][0]
        self.play(Indicate(win_bar, color=AC2, scale_factor=1.05),
                  win_bar.animate.set_fill(AC2, opacity=1.0))
        chosen = token_box("mat", fill=SURF, stroke=AC2, tcol=AC2).move_to(win_bar.get_center())
        self.play(FadeIn(chosen))
        self.play(chosen.animate.next_to(toks, RIGHT, buff=0.22))
        toks.add(chosen)  # chosen token is now part of the sequence

        loop = CurvedArrow(model.get_left()+LEFT*0.1, toks.get_left()+UP*0.1, angle=-2.2, color=AC3)
        self.play(Create(loop), Indicate(toks[-1], color=AC2))
        self.play(FadeIn(label("...and repeat, one token at a time", 24, AC3).to_edge(DOWN, buff=0.5)))
        self.wait(1.3)


# ======================================================================
class PacketRoutingScene(Scene):
    """A message is split into packets, each routed independently across the
    network, then reassembled - packet switching, made visible."""
    def construct(self):
        self.camera.background_color = BG
        title = label("How the internet moves data: packets", 32, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))

        pos = {
            "you": np.array([-5.6, 0, 0]), "srv": np.array([5.6, 0, 0]),
            "R1": np.array([-2.6, 1.7, 0]), "R2": np.array([-2.6, -1.7, 0]),
            "R5": np.array([0, 0, 0]), "R3": np.array([2.6, 1.7, 0]), "R4": np.array([2.6, -1.7, 0]),
        }
        links = [("you","R1"),("you","R2"),("R1","R3"),("R2","R4"),("R1","R5"),
                 ("R2","R5"),("R5","R3"),("R5","R4"),("R3","srv"),("R4","srv"),("R1","R4")]
        link_g = VGroup(*[Line(pos[a], pos[b], color=LN, stroke_width=2, stroke_opacity=0.55) for a, b in links])

        def endpoint(text, p, col):
            r = RoundedRectangle(corner_radius=0.15, width=1.7, height=1.0, color=col,
                                 fill_color=SURF, fill_opacity=1).move_to(p)
            return VGroup(r, label(text, 24, col, True).move_to(p))
        you, srv = endpoint("You", pos["you"], AC), endpoint("Server", pos["srv"], AC2)
        routers = VGroup(*[VGroup(Circle(radius=0.34, color=MUT, stroke_width=3, fill_color=SURF, fill_opacity=1).move_to(pos[k]),
                                  label(k, 20, MUT).move_to(pos[k])) for k in ("R1","R2","R3","R4","R5")])

        self.play(Create(link_g, run_time=1.0), FadeIn(you), FadeIn(srv),
                  LaggedStart(*[GrowFromCenter(r) for r in routers], lag_ratio=0.08, run_time=1.0))

        # split message into 3 packets
        msg = label("HELLO", 30, AC3, True).next_to(you, UP, buff=0.4)
        self.play(Write(msg))
        cols = [AC, AC2, AC3]
        packets = VGroup()
        for i in range(3):
            sq = Square(side_length=0.42, color=cols[i], fill_color=cols[i], fill_opacity=0.9, stroke_width=0)
            packets.add(VGroup(sq, label(str(i+1), 18, BG, True).move_to(sq.get_center())).move_to(pos["you"]))
        self.play(ReplacementTransform(msg, packets), run_time=0.8)

        paths = [["you","R1","R3","srv"], ["you","R2","R4","srv"], ["you","R1","R5","R4","srv"]]
        maxlen = max(len(p) for p in paths)
        for hop in range(1, maxlen):
            anims = []
            for pk, route in zip(packets, paths):
                if hop < len(route):
                    anims.append(pk.animate.move_to(pos[route[hop]]))
            if anims:
                self.play(*anims, run_time=0.85, rate_func=smooth)

        # reassemble at the server
        self.play(packets.animate.arrange(RIGHT, buff=0.12).next_to(srv, UP, buff=0.45))
        done = VGroup(label("HELLO", 30, AC2, True), label("reassembled", 22, MUT))
        done.arrange(DOWN, buff=0.15).next_to(srv, UP, buff=0.4)
        self.play(ReplacementTransform(packets, done[0]), FadeIn(done[1]), Flash(srv, color=AC2, flash_radius=0.9))
        self.play(FadeIn(label("split -> routed independently -> reassembled", 24, AC3).to_edge(DOWN, buff=0.5)))
        self.wait(1.3)
