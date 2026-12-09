"""Isurus series, episode 9: propeller thrust. Every number comes from data9.json (exported from sim/engine.js by
export9.js): momentum theory at cruise, the bollard pull, and how the pilot's cadence meets the propeller's load."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_

config.background_color = "#000000"
A = json.load(open(f"{HERE}/data9.json"))
C, B = A["cruise"], A["boll"]
ID = np.array(A["ideal"])                      # D, eta_ideal, CT
MC, MB = np.array(A["match"]["cruise"]), np.array(A["match"]["boll"])   # cadence, pilot W, propeller W


def cross(M):
    d = M[:, 1] - M[:, 2]
    for i in range(1, len(M)):
        if d[i - 1] > 0 >= d[i]:
            f = d[i - 1] / (d[i - 1] - d[i])
            return M[i - 1, 0] + f * (M[i, 0] - M[i - 1, 0]), M[i - 1, 2] + f * (M[i, 2] - M[i - 1, 2])
    return None


class E9S0Title(Scene):
    def construct(self):
        episode_title(self, 9, r"Propeller thrust", r"how the pilot's legs become newtons")


class E9S1Disk(Scene):
    def construct(self):
        chapter(self, "Part 1", r"A propeller is a water pump")
        eq = MathTex(r"\eta_\text{ideal}", r"=", r"\frac{2}{1+\sqrt{1+C_T}}", font_size=46).to_edge(UP, buff=1.0)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        n1 = note(r"a bigger disk moves more water slower: less wasted in the wake", 26).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0.15, 0.5, 0.05], y_range=[0.5, 1.0, 0.1], x_length=6.4, y_length=3.4,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 22,
                               "decimal_number_config": {"num_decimal_places": 2}},
                  ).shift(LEFT * 2.6 + DOWN * 1.1)
        xl = Tex(r"propeller diameter $D$ (m)", font_size=26, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"$\eta_\text{ideal}$", font_size=26, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl, yl))
        cur = VMobject(color=ORANGE_, stroke_width=5)
        cur.set_points_as_corners([ax.c2p(r[0], r[1]) for r in ID])
        self.play(Create(cur), run_time=1.6)
        e = float(np.interp(A["Dp"], ID[:, 0], ID[:, 1]))
        dot = Dot(ax.c2p(A["Dp"], e), color=YELLOW, radius=0.09)
        vl = DashedLine(ax.c2p(A["Dp"], 0.5), ax.c2p(A["Dp"], e), color=YELLOW, stroke_width=3)
        self.play(Create(vl), FadeIn(dot))
        g = VGroup(Tex(rf"Isurus: $D = {A['Dp'] * 100:.0f}$ cm, cruise thrust {C['Tgross']:.0f} N", font_size=29, color=YELLOW),
                   Tex(rf"load $C_T = {C['CT']:.2f}$, so $\eta_\text{{ideal}} = {C['etaIdeal']:.2f}$", font_size=29),
                   Tex(rf"the real propeller reaches $\eta_0 = {C['eta0']:.2f}$", font_size=29, color=ORANGE_),
                   Tex(r"the gap is blade friction and swirl", font_size=26, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        g.move_to([3.3, -0.3, 0]).align_to([0.8, 0, 0], LEFT)
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.9); self.wait(0.6)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E9S2Static(Scene):
    def construct(self):
        chapter(self, "Part 2", r"Standing still is the hardest case")
        eq = MathTex(r"P_\text{ideal}", r"=", r"\frac{T^{3/2}}{\sqrt{2\rho A}}", font_size=46).to_edge(UP, buff=1.0)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        n1 = note(r"with no incoming flow the propeller has to make all the water speed itself", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        scale = 8.0 / B["Pshaft"]
        bars = [(B["Pideal"], BLUE_, rf"ideal for {B['Tgross']:.0f} N of thrust: {B['Pideal']:.0f} W"),
                (B["Pshaft"], ORANGE_, rf"the real propeller takes {B['Pshaft']:.0f} W at the shaft")]
        for i, (p, col, t) in enumerate(bars):
            y = 0.3 - 1.3 * i
            lab = Tex(t, font_size=30).move_to([0, y + 0.5, 0]); lab.align_to([-4.4, 0, 0], LEFT)
            bar = Rectangle(width=p * scale, height=0.45, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-4.4 + p * scale / 2, y - 0.1, 0])
            self.play(FadeIn(lab)); self.play(GrowFromEdge(bar, LEFT), run_time=1.2); self.wait(0.5)
        fm = Tex(rf"figure of merit: {B['FM']:.2f}  (ideal $\div$ real)", font_size=34, color=YELLOW).move_to([0, -2.2, 0])
        self.play(FadeIn(fm)); self.wait(1)
        n2 = note(rf"bollard pull: {B['Tnet']:.0f} N net ({B['Tgross']:.0f} N gross) at {B['cad']:.0f} rpm of the cranks", 27).move_to([0, -3.0, 0])
        self.play(FadeIn(n2)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E9S3Cadence(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Where the legs meet the propeller")
        n1 = note(r"the pilot peaks at one cadence; the propeller wants more as it spins faster", 26).to_edge(UP, buff=1.5)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0, 120, 20], y_range=[0, 400, 100], x_length=6.8, y_length=3.4,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 22,
                               "decimal_number_config": {"num_decimal_places": 0}}).shift(LEFT * 2.6 + DOWN * 1.2)
        xl = Tex(r"cadence (rpm)", font_size=26, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"W", font_size=26, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl, yl))
        def pl(M, col, w, pil):
            m = VMobject(color=col, stroke_width=w)
            m.set_points_as_corners([ax.c2p(r[0], max(r[1] if pil else r[2], 0)) for r in M if (r[1] if pil else r[2]) <= 400]); return m
        pc, qc = pl(MC, YELLOW, 4, True), pl(MC, ORANGE_, 4, False)
        pb, qb = pl(MB, YELLOW, 4, True), pl(MB, ORANGE_, 4, False)
        self.play(Create(pc), Create(qc), run_time=1.6)
        xc, yc = cross(MC)
        dc = Dot(ax.c2p(xc, yc), color=WHITE, radius=0.09)
        t1 = Tex(rf"cruise: {xc:.0f} rpm, {yc:.0f} W", font_size=27, color=WHITE).move_to(ax.c2p(27, 368))
        self.play(FadeIn(dc), FadeIn(t1)); self.wait(1)
        self.play(FadeOut(pc), FadeOut(qc), FadeOut(dc), FadeOut(t1))
        self.play(Create(pb), Create(qb), run_time=1.6)
        xb, yb = cross(MB)
        db = Dot(ax.c2p(xb, yb), color=WHITE, radius=0.09)
        t2 = Tex(rf"bollard: {xb:.0f} rpm, {yb:.0f} W", font_size=27).move_to(ax.c2p(27, 368))
        self.play(FadeIn(db), FadeIn(t2)); self.wait(1.5)
        k1 = Tex(r"pilot (through the drivetrain)", font_size=24, color=YELLOW).move_to([4.0, 1.2, 0])
        k2 = Tex(r"propeller absorbs", font_size=24, color=ORANGE_).next_to(k1, DOWN, aligned_edge=LEFT, buff=0.15)
        self.play(FadeIn(k1, k2))
        # gear table
        hdr = Tex(r"gear ratio: cadence, cruise speed, 200 m", font_size=26, color=GREY_).move_to([4.2, -0.2, 0])
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, g in enumerate(A["gears"]):
            col = YELLOW if g["gear"] == A["gear"] else WHITE
            rows.add(Tex(rf"{g['gear']}: {g['cad']:.0f} rpm, {g['v']:.2f} m/s, {g['spr']:.0f} s", font_size=26, color=col).move_to([4.2, -0.75 - 0.42 * i, 0]))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.4), run_time=2.4)
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E9S4Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What the propeller asks of the pilot")
        items = [(ORANGE_, rf"Cruise: {C['Tgross']:.0f} N from a {A['Dp'] * 100:.0f} cm propeller, $\eta_0 = {C['eta0']:.2f}$"),
                 (BLUE_, rf"Bollard: {B['Tnet']:.0f} N net, but the propeller works at only {B['FM']:.2f} of ideal"),
                 (YELLOW, rf"Pilot and propeller meet near {cross(MC)[0]:.0f} rpm at cruise, {cross(MB)[0]:.0f} rpm standing"),
                 (AQUA_, r"The gear ratio only shifts that meeting point: measure it with the real pilot")]
        g = VGroup(*[VGroup(Dot(color=c, radius=0.07), Tex(t, font_size=30)).arrange(RIGHT, buff=0.3) for c, t in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for it in g:
            self.play(FadeIn(it, shift=RIGHT * 0.2), run_time=0.8); self.wait(0.8)
        self.wait(1.5)
        end = Tex(r"Simple, right?", font_size=44, color=GREY_).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(end)); self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])
