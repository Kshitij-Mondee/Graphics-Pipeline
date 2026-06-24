"""Four detailed concept animations (Manim). Run on your machine - Manim cannot
build inside Cowork. Colours load from config/theme.json. LaTeX-FREE: labels use
Text() (Pango); no MathTex/Tex/DecimalNumber/Integer or Axes(include_numbers=True).

Scenes:  BinarySearchScene · UnitCircleSineScene · PythagoreanScene · MonteCarloPiScene

  manim -pql src/animation/scenes_showcase.py BinarySearchScene
"""
import json, math, os
import numpy as np
from manim import (
    Scene, Circle, Arc, Dot, Line, DashedLine, Square, Polygon, Text, VGroup,
    ValueTracker, TracedPath, Create, Write, FadeIn, FadeOut, DrawBorderThenFill,
    Transform, Flash, LaggedStart, always_redraw, linear, UP, DOWN, LEFT, RIGHT, PI, TAU, BOLD,
)

_CFG = os.path.join(os.path.dirname(__file__), "..", "..", "config", "theme.json")
_T = json.load(open(_CFG)); P = _T["palettes"][_T.get("active", "dark")]
BG, INK, MUT, AC, AC2, AC3, LN, SURF = (P["bg"], P["ink"], P["muted"], P["accent"],
                                        P["accent2"], P["accent3"], P["line"], P["surface"])

def lbl(t, s=28, c=None, bold=False):
    return Text(t, font_size=s, color=c or INK, weight=(BOLD if bold else "NORMAL"))


# ======================================================================
class BinarySearchScene(Scene):
    """Find a value in a sorted array by halving the search range each step."""
    def construct(self):
        self.camera.background_color = BG
        title = lbl("Binary Search: find a value by halving the range", 30, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))
        vals = [3, 7, 11, 15, 17, 21, 23, 28, 34, 40, 47, 55]; target = 23
        boxes = VGroup()
        for v in vals:
            sq = Square(0.82, color=AC, stroke_width=2.5, fill_color=SURF, fill_opacity=1)
            boxes.add(VGroup(sq, lbl(str(v), 24, INK).move_to(sq.get_center())))
        boxes.arrange(RIGHT, buff=0.12).next_to(title, DOWN, buff=1.0)
        idxs = VGroup(*[lbl(str(i), 16, MUT).next_to(boxes[i], UP, buff=0.12) for i in range(len(vals))])
        tgt = lbl(f"target = {target}", 26, AC3, True).next_to(boxes, DOWN, buff=1.0)
        self.play(LaggedStart(*[FadeIn(b, shift=UP*0.1) for b in boxes], lag_ratio=0.05, run_time=1.2), FadeIn(idxs))
        self.play(FadeIn(tgt))
        status = lbl("searching...", 24, INK).next_to(tgt, DOWN, buff=0.4); self.add(status)

        def say(t, run=0.5):
            self.play(Transform(status, lbl(t, 24, INK).move_to(status)), run_time=run)

        lo, hi, found = 0, len(vals)-1, -1
        lo_m = lbl("^ lo", 20, AC).next_to(boxes[lo], DOWN, buff=0.15)
        hi_m = lbl("^ hi", 20, AC3).next_to(boxes[hi], DOWN, buff=0.15)
        self.play(FadeIn(lo_m), FadeIn(hi_m))
        while lo <= hi:
            mid = (lo + hi) // 2; box = boxes[mid][0]
            self.play(box.animate.set_stroke(AC2, width=6), run_time=0.4)
            mid_m = lbl("mid", 20, AC2).next_to(boxes[mid], UP, buff=0.5)
            self.play(FadeIn(mid_m, shift=DOWN*0.1), run_time=0.3)
            mv = vals[mid]
            if mv == target:
                say(f"arr[{mid}] = {mv} = target")
                self.play(Flash(boxes[mid], color=AC2, flash_radius=0.8),
                          boxes[mid][0].animate.set_fill(AC2, opacity=0.85))
                found = mid; self.play(FadeOut(mid_m, run_time=0.2)); break
            elif mv < target:
                say(f"arr[{mid}] = {mv} < {target}  ->  search right")
                dim = VGroup(*[boxes[j] for j in range(lo, mid+1)])
                self.play(dim.animate.set_opacity(0.22), box.animate.set_stroke(AC, width=2.5), FadeOut(mid_m, run_time=0.2))
                lo = mid + 1; self.play(lo_m.animate.next_to(boxes[lo], DOWN, buff=0.15))
            else:
                say(f"arr[{mid}] = {mv} > {target}  ->  search left")
                dim = VGroup(*[boxes[j] for j in range(mid, hi+1)])
                self.play(dim.animate.set_opacity(0.22), box.animate.set_stroke(AC, width=2.5), FadeOut(mid_m, run_time=0.2))
                hi = mid - 1; self.play(hi_m.animate.next_to(boxes[hi], DOWN, buff=0.15))
        say(f"found {target} at index {found}  -  only a handful of steps for n = {len(vals)}")
        self.wait(1.3)


# ======================================================================
class UnitCircleSineScene(Scene):
    """A point goes around the unit circle; its height traces the sine wave."""
    def construct(self):
        self.camera.background_color = BG
        title = lbl("Where the sine wave comes from: the unit circle", 30, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))
        C = np.array([-4.2, -0.3, 0]); R = 1.6
        circle = Circle(radius=R, color=MUT, stroke_width=3).move_to(C)
        cax = VGroup(Line(C+LEFT*R*1.25, C+RIGHT*R*1.25, color=LN, stroke_width=1.5),
                     Line(C+DOWN*R*1.25, C+UP*R*1.25, color=LN, stroke_width=1.5))
        self.play(Create(cax), Create(circle))
        x0, x1, baseY = C[0]+R+0.8, 5.7, C[1]
        axis = Line([x0, baseY, 0], [x1, baseY, 0], color=LN, stroke_width=1.5)
        yax = Line([x0, baseY-R*1.25, 0], [x0, baseY+R*1.25, 0], color=LN, stroke_width=1.5)
        self.play(Create(axis), Create(yax))
        th = ValueTracker(0.0)
        pt = lambda: C + np.array([R*math.cos(th.get_value()), R*math.sin(th.get_value()), 0])
        xof = lambda a: x0 + (a/(2*TAU))*(x1-x0)
        syf = lambda: np.array([xof(th.get_value()), baseY + R*math.sin(th.get_value()), 0])
        radius = always_redraw(lambda: Line(C, pt(), color=AC, stroke_width=4))
        dot = always_redraw(lambda: Dot(pt(), color=AC2, radius=0.08))
        link = always_redraw(lambda: DashedLine(pt(), [xof(th.get_value()), pt()[1], 0], color=AC3, stroke_width=2, dash_length=0.12))
        sdot = always_redraw(lambda: Dot(syf(), color=AC2, radius=0.08))
        wave = TracedPath(syf, stroke_color=AC2, stroke_width=4)
        self.add(radius, dot, link, wave, sdot)
        self.play(th.animate.set_value(2*TAU), run_time=9, rate_func=linear)
        self.play(FadeIn(lbl("the height of the dot = sin(angle)", 24, AC3).to_edge(DOWN, buff=0.6)))
        self.wait(1.2)


# ======================================================================
class PythagoreanScene(Scene):
    """Visual proof: the squares on the two legs add up to the square on the hypotenuse."""
    def construct(self):
        self.camera.background_color = BG
        title = lbl("Pythagoras:  the leg squares equal the hypotenuse square", 28, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))
        s = 0.5; A = np.array([-0.4, -1.0, 0]); b, a = 4, 3
        B = A + RIGHT*b*s; Cv = A + UP*a*s
        tri = Polygon(A, B, Cv, color=INK, stroke_width=3, fill_color=SURF, fill_opacity=0.65)
        cent = (A + B + Cv) / 3

        def square_on(p1, p2):
            d = p2 - p1; perp = np.array([-d[1], d[0], 0])
            if np.dot(perp, (p1+p2)/2 - cent) < 0:
                perp = -perp
            return Polygon(p1, p2, p2+perp, p1+perp)

        sq_b = square_on(A, B).set_fill(AC, opacity=0.32).set_stroke(AC, 3)
        sq_a = square_on(Cv, A).set_fill(AC, opacity=0.32).set_stroke(AC, 3)
        sq_c = square_on(B, Cv).set_fill(AC2, opacity=0.32).set_stroke(AC2, 3)
        self.play(DrawBorderThenFill(tri))
        la = lbl("a = 3", 20, MUT).next_to(Line(A, Cv).get_center(), LEFT, buff=0.2)
        lb = lbl("b = 4", 20, MUT).next_to(Line(A, B).get_center(), DOWN, buff=0.2)
        lc = lbl("c = 5", 20, AC2).next_to(Line(B, Cv).get_center(), RIGHT, buff=0.2)
        self.play(FadeIn(la), FadeIn(lb), FadeIn(lc))
        self.play(DrawBorderThenFill(sq_a)); self.play(DrawBorderThenFill(sq_b)); self.play(DrawBorderThenFill(sq_c))
        self.play(FadeIn(lbl("9", 26, AC, True).move_to(sq_a.get_center())),
                  FadeIn(lbl("16", 26, AC, True).move_to(sq_b.get_center())),
                  FadeIn(lbl("25", 26, AC2, True).move_to(sq_c.get_center())))
        eq = lbl("3² + 4² = 5²        9 + 16 = 25", 26, INK, True).to_edge(DOWN, buff=0.5)
        self.play(Write(eq)); self.play(Flash(sq_c, color=AC2, flash_radius=1.0))
        self.wait(1.3)


# ======================================================================
class MonteCarloPiScene(Scene):
    """Throw random darts at a square; the fraction inside the quarter-circle gives pi/4."""
    def construct(self):
        self.camera.background_color = BG
        title = lbl("Estimating pi by throwing darts (Monte Carlo)", 30, INK, True).to_edge(UP, buff=0.4)
        self.play(FadeIn(title))
        L = 4.4; corner = np.array([-3.0, -2.3, 0])
        sq = Square(L, color=MUT, stroke_width=3).move_to(corner + np.array([L/2, L/2, 0]))
        arc = Arc(radius=L, start_angle=0, angle=PI/2, arc_center=corner, color=AC, stroke_width=4)
        self.play(Create(sq), Create(arc))
        info = lbl("points: 0    inside: 0", 22, MUT).move_to([3.4, 0.8, 0])
        est = lbl("pi ~ ?", 34, AC2, True).move_to([3.4, -0.1, 0])
        self.add(info, est)
        rng = np.random.default_rng(7); TOTAL, batch = 480, 24
        pts = rng.random((TOTAL, 2)); inside = (pts[:, 0]**2 + pts[:, 1]**2) < 1.0
        dots = VGroup(); self.add(dots); cum = 0
        for bidx in range(0, TOTAL, batch):
            chunk, ins = pts[bidx:bidx+batch], inside[bidx:bidx+batch]
            ds = VGroup(*[Dot(corner + np.array([u*L, v*L, 0]), radius=0.045,
                              color=(AC2 if hit else MUT)) for (u, v), hit in zip(chunk, ins)])
            cum += int(ins.sum()); n = bidx + len(chunk); pi = 4*cum/n
            self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in ds], lag_ratio=0.01, run_time=0.45),
                      Transform(info, lbl(f"points: {n}    inside: {cum}", 22, MUT).move_to(info)),
                      Transform(est, lbl(f"pi ~ {pi:.3f}", 34, AC2, True).move_to(est)), run_time=0.55)
            dots.add(ds)
        self.play(FadeIn(lbl("true pi = 3.14159...", 22, AC3).move_to([3.4, -1.0, 0])))
        self.wait(1.3)
