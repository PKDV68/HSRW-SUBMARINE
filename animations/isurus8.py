"""Isurus series, episode 8: viscous drag. Every number comes from data8.json / data.json (exported from sim/engine.js by
export8.js): the drag components against speed, the power they cost, and how the guessed flooded-hull allowance moves
the cruise speed and the 200 m time."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_

config.background_color = "#000000"
A = json.load(open(f"{HERE}/data8.json"))
V0, D0 = A["vSus"], A["d"]
CUR = np.array(A["curves"])          # v, hull, allowance, hub, holes+fins, total


class E8S0Title(Scene):
    def construct(self):
        episode_title(self, 8, r"Viscous drag", r"what the water takes, and which part of it we can trust")


class E8S1Speed(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Drag grows almost with speed squared")
        eq = MathTex(r"R", r"\propto", rf"v^{{{A['exponent']:.2f}}}", font_size=46).to_edge(UP, buff=1.0)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        n1 = note(rf"doubling the speed multiplies the drag by about ${2 ** A['exponent']:.1f}$ (local slope at cruise)", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0, 2.4, 0.4], y_range=[0, 150, 50], x_length=7.2, y_length=3.6,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 24,
                               "decimal_number_config": {"num_decimal_places": 0}},
                  x_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 2.2 + DOWN * 0.9)
        xl = Tex(r"speed $v$ (m/s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"N", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl, yl))
        def line(col, color, w=4):
            m = VMobject(color=color, stroke_width=w)
            m.set_points_as_corners([ax.c2p(r[0], r[col] if col != 9 else r[3] + r[4]) for r in CUR])
            return m
        rest = VMobject(color=GREY_, stroke_width=4)
        rest.set_points_as_corners([ax.c2p(r[0], r[3] + r[4]) for r in CUR])
        series = [(line(5, WHITE, 5), r"total", WHITE, CUR[-1, 5]), (line(2, YELLOW), r"flooded-hull allowance", YELLOW, CUR[-1, 2]),
                  (line(1, ORANGE_), r"hull friction and form", ORANGE_, CUR[-1, 1]), (rest, r"hub, holes, fins", GREY_, CUR[-1, 3] + CUR[-1, 4])]
        for m, name, col, yend in series:
            lab = Tex(name, font_size=27, color=col).next_to(ax.c2p(2.4, yend), RIGHT, buff=0.15)
            self.play(Create(m), FadeIn(lab), run_time=1.3)
        vl = DashedLine(ax.c2p(V0, 0), ax.c2p(V0, D0["total"]), color=YELLOW, stroke_width=3)
        dot = Dot(ax.c2p(V0, D0["total"]), color=WHITE, radius=0.09)
        rd = Tex(rf"cruise {V0:.2f} m/s: $R = {D0['total']:.1f}$ N", font_size=30, color=YELLOW).next_to(ax.c2p(V0, D0["total"]), UL, buff=0.1).shift(LEFT * 0.15)
        self.play(Create(vl), FadeIn(dot), FadeIn(rd))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8S2Power(Scene):
    def construct(self):
        chapter(self, "Part 2", r"Speed costs power")
        eq = MathTex(r"P_\text{drag}", r"=", r"R\,v", font_size=46).to_edge(UP, buff=1.0)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        n1 = note(r"the power that actually pushes the sub against the water", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        Pmax = float(np.max(CUR[:, 5] * CUR[:, 0]))
        ax = Axes(x_range=[0, 2.4, 0.4], y_range=[0, 400, 100], x_length=6.6, y_length=3.7,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 24,
                               "decimal_number_config": {"num_decimal_places": 0}},
                  x_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 3.0 + DOWN * 0.9)
        xl = Tex(r"speed $v$ (m/s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"W", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        curve = VMobject(color=BLUE_, stroke_width=5)
        curve.set_points_as_corners([ax.c2p(r[0], r[5] * r[0]) for r in CUR])
        self.play(Create(ax), FadeIn(xl, yl)); self.play(Create(curve), run_time=1.6)
        v1, p0 = V0, A["Pdrag"]
        v2 = 1.1 * V0; p1 = A["P10"] * p0
        d0, d1 = Dot(ax.c2p(v1, p0), color=YELLOW, radius=0.09), Dot(ax.c2p(v2, p1), color=ORANGE_, radius=0.09)
        h0 = DashedLine(ax.c2p(0, p0), ax.c2p(v1, p0), color=YELLOW, stroke_width=2)
        h1 = DashedLine(ax.c2p(0, p1), ax.c2p(v2, p1), color=ORANGE_, stroke_width=2)
        self.play(FadeIn(d0), Create(h0)); self.play(FadeIn(d1), Create(h1))
        g = VGroup(Tex(rf"cruise: $R v = {p0:.0f}$ W", font_size=30, color=YELLOW),
                   Tex(rf"$10\,\%$ faster: ${p1:.0f}$ W ($+{(A['P10'] - 1) * 100:.0f}\,\%$)", font_size=30, color=ORANGE_),
                   Tex(rf"pilot: {A['Ppilot']:.0f} W; {p0:.0f} W ({100 * p0 / A['Ppilot']:.0f}\,\%) fights drag", font_size=28),
                   Tex(r"the drivetrain and the propeller take the rest", font_size=27, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        g.move_to([3.6, 0.2, 0]); g.align_to([0.7, 0, 0], LEFT)
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.9); self.wait(0.7)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8S3Guess(Scene):
    def construct(self):
        chapter(self, "Part 3", r"The part we cannot trust")
        tot = D0["total"]
        parts = [(D0["hull"], ORANGE_, rf"hull friction and form: {100 * D0['hull'] / tot:.0f}\,\% (textbook formulas)"),
                 (D0["allow"], YELLOW, rf"flooded-hull allowance: {100 * D0['allow'] / tot:.0f}\,\% (a guess, $\Delta C_d = {A['p']['dCd']:.2f}$)"),
                 (tot - D0["hull"] - D0["allow"], GREY_, rf"hub, holes, fins: {100 * (tot - D0['hull'] - D0['allow']) / tot:.0f}\,\%")]
        sc, x = 11.0 / tot, -5.5
        head = Tex(rf"drag at cruise, {tot:.1f} N", font_size=30).move_to([0, 2.45, 0])
        self.play(FadeIn(head))
        segs = VGroup()
        for v, col, _ in parts:
            r = Rectangle(width=v * sc, height=0.5, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x + v * sc / 2, 1.8, 0]); x += v * sc; segs.add(r)
        self.play(LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.4), run_time=2)
        leg = VGroup(*[VGroup(Dot(color=c, radius=0.07), Tex(t, font_size=27)).arrange(RIGHT, buff=0.15) for _, c, t in parts]).arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to([0, 0.75, 0])
        self.play(FadeIn(leg))
        cols = [-3.8, -0.8, 2.4]
        hdr = VGroup(MathTex(r"\Delta C_d", font_size=32, color=GREY_).move_to([cols[0], -0.3, 0]),
                     Tex(r"cruise speed", font_size=28, color=GREY_).move_to([cols[1], -0.3, 0]),
                     Tex(r"200 m", font_size=28, color=GREY_).move_to([cols[2], -0.3, 0]))
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, d in enumerate(A["sweep"]):
            y = -0.85 - 0.45 * i
            model = abs(d["dCd"] - A["p"]["dCd"]) < 1e-9
            col = YELLOW if model else WHITE
            rows.add(VGroup(Tex(rf"{d['dCd']:.2f}" + (r"\ (model)" if model else ""), font_size=30, color=col).move_to([cols[0], y, 0]),
                            Tex(rf"{d['v']:.2f} m/s", font_size=30, color=col).move_to([cols[1], y, 0]),
                            Tex(rf"{d['spr']:.0f} s", font_size=30, color=col).move_to([cols[2], y, 0])))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.5), run_time=3)
        n = note(r"one guessed number moves the 200 m by almost a minute: measure it", 27).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8S4Worth(Scene):
    def construct(self):
        chapter(self, "Part 4", r"What one newton is worth")
        k, cn = A["per001"], A["cone"]
        rows = [(YELLOW, rf"$0.01$ of $\Delta C_d$ is {k['N']:.1f} N at cruise", rf"{k['spr']:.1f} s on the 200 m", k["spr"]),
                (AQUA_, rf"tail cone instead of the top hat: {cn['hubN']:.1f} to {cn['hubNcone']:.1f} N", rf"{-cn['sprDelta']:.1f} s on the 200 m", -cn["sprDelta"])]
        sc = 0.9
        for i, (col, t1, t2, s) in enumerate(rows):
            y = 1.5 - 1.7 * i
            l1 = Tex(t1, font_size=32).move_to([0, y + 0.45, 0]); l1.align_to([-6.2, 0, 0], LEFT)
            bar = Rectangle(width=s * sc, height=0.4, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-6.2 + s * sc / 2, y - 0.15, 0])
            l2 = Tex(t2, font_size=30, color=col).next_to(bar, RIGHT, buff=0.2)
            self.play(FadeIn(l1)); self.play(GrowFromEdge(bar, LEFT), FadeIn(l2)); self.wait(0.8)
        per = k["spr"] / k["N"]
        r = Tex(rf"so every newton of drag we remove is worth about {per:.1f} s on the 200 m", font_size=32, color=YELLOW).move_to([0, -1.9, 0])
        self.play(FadeIn(r)); self.wait(1.5)
        n = note(r"the biggest newtons are in the part we guessed: measure it first", 27).move_to([0, -2.8, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8S5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        items = [(ORANGE_, rf"Drag grows like $v^{{{A['exponent']:.1f}}}$: power like $v^{{{A['exponent'] + 1:.1f}}}$"),
                 (BLUE_, rf"$10\,\%$ more speed needs about ${(A['P10'] - 1) * 100:.0f}\,\%$ more power"),
                 (YELLOW, rf"Half the drag is a guess ($\Delta C_d = {A['p']['dCd']:.2f}$): measure it"),
                 (AQUA_, rf"Every newton removed is worth about {k_per():.1f} s on the 200 m")]
        g = VGroup(*[VGroup(Dot(color=c, radius=0.07), Tex(t, font_size=32)).arrange(RIGHT, buff=0.3) for c, t in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for it in g:
            self.play(FadeIn(it, shift=RIGHT * 0.2), run_time=0.8); self.wait(0.8)
        self.wait(1.5)
        end = Tex(r"Simple, right?", font_size=44, color=GREY_).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(end)); self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


def k_per():
    return A["per001"]["spr"] / A["per001"]["N"]
