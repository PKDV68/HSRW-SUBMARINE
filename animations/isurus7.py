"""Isurus series, episode 7: added mass. Every number comes from data7.json / data.json (exported from sim/engine.js by
export7.js): Lamb's coefficients for a prolate spheroid, the masses, the 50 m time and the turning radius."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_
from isurus2 import takeaways

config.background_color = "#000000"
A = json.load(open(f"{HERE}/data7.json"))
R_REQ = json.load(open(f"{HERE}/data.json"))["r"]["Rreq"]       # turning radius the slalom asks for, m
RV = A["rho"] * A["Venv"]                                         # kg, the mass of water the hull displaces


class E7S0Title(Scene):
    def construct(self):
        episode_title(self, 7, r"Added mass", r"the water you have to push along")


class E7S1Water(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Pushing the hull pushes the water")
        eq = MathTex(r"E_\text{water} = \tfrac12\, m_a\, v^2", r"\qquad m_a = k\,\rho V", font_size=42).to_edge(UP, buff=1.0)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        n1 = note(r"the water around the hull must speed up too, so it acts like extra mass", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        hw, hh = 4.8, 4.8 * A["ba"]                               # true slenderness of the hull, side view
        cx = -2.7
        panels = []
        for yc, k, name in ((0.75, A["k1"], "surge"), (-1.75, A["k2"], "sway")):
            s = (1 + k) ** (1 / 3)                                # same volume of water, scaled equally in every direction
            hull = Ellipse(width=hw, height=hh, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).move_to([cx, yc, 0])
            cloud = DashedVMobject(Ellipse(width=hw * s, height=hh * s, color=AQUA_, stroke_width=3).move_to([cx, yc, 0]), num_dashes=70)
            panels.append((hull, cloud, name, k, yc, s))
        for hull, cloud, name, k, yc, s in panels:
            self.play(FadeIn(hull), run_time=0.8)
            self.play(Create(cloud), run_time=1.5)
        rows = [
            (panels[0], r"pushed along its length (surge)", rf"$k_1 = {A['k1']:.3f}$", rf"$m_a = {A['k1']:.3f} \cdot {RV:.0f} = {A['mA1']:.0f}$ kg"),
            (panels[1], r"pushed sideways (sway)", rf"$k_2 = {A['k2']:.3f}$", rf"$m_a = {A['k2']:.3f} \cdot {RV:.0f} = {A['mA2']:.0f}$ kg")]
        for (pn, t1, t2, t3) in rows:
            g = VGroup(Tex(t1, font_size=30), Tex(t2, font_size=32, color=BLUE_), Tex(t3, font_size=32, color=AQUA_)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            g.move_to([4.3, pn[4], 0]); g.align_to([1.6, 0, 0], LEFT)
            self.play(FadeIn(g, shift=LEFT * 0.2))
            self.wait(1.2)
        nn = note(rf"dashed: the water that moves along, drawn as the same volume, scaled equally ($\rho V = {RV:.0f}$ kg is the hull's own displacement)", 26).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(nn))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S2Lamb(Scene):
    def construct(self):
        chapter(self, "Part 2", r"How much: Lamb's coefficients")
        ax = Axes(x_range=[0, 1, 0.2], y_range=[0, 1, 0.2], x_length=7.0, y_length=3.9,
                  axis_config={"include_numbers": True, "font_size": 24, "color": GREY_, "include_tip": False, "decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 2.5 + UP * 0.05)
        xl = Tex(r"$b/a$ (hull width over length)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.15)
        yl = Tex(r"$k$", font_size=30, color=GREY_).next_to(ax.get_corner(UL), LEFT, buff=0.15)
        self.play(Create(ax), FadeIn(xl, yl))
        L = np.array(A["lamb"])
        def curve(col, color):
            m = VMobject(color=color, stroke_width=5)
            m.set_points_as_corners([ax.c2p(r[0], r[col]) for r in L])
            return m
        c2, c1 = curve(2, ORANGE_), curve(1, BLUE_)
        def at(col, x):
            return ax.c2p(x, float(np.interp(x, L[:, 0], L[:, col])))
        l2 = MathTex(r"k_2\ \text{sway}", color=ORANGE_, font_size=32).move_to(at(2, 0.50) + UP * 0.4)
        l1 = MathTex(r"k_1\ \text{surge}", color=BLUE_, font_size=32).move_to(at(1, 0.62) + DOWN * 0.4)
        self.play(Create(c2), FadeIn(l2), run_time=1.8)
        self.play(Create(c1), FadeIn(l1), run_time=1.8)
        x = A["ba"]
        vline = DashedLine(ax.c2p(x, 0), ax.c2p(x, 1), color=YELLOW, stroke_width=3)
        d1, d2 = Dot(at(1, x), color=BLUE_, radius=0.1), Dot(at(2, x), color=ORANGE_, radius=0.1)
        self.play(Create(vline), FadeIn(d1, d2))
        g = VGroup(Tex(rf"Isurus: $b/a = {x:.2f}$", font_size=32, color=YELLOW),
                   Tex(rf"$k_2 = {A['k2']:.3f}$: {A['mA2']:.0f} kg sideways", font_size=30, color=ORANGE_),
                   Tex(rf"$k_1 = {A['k1']:.3f}$: {A['mA1']:.0f} kg forward", font_size=30, color=BLUE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        g.move_to([4.0, 1.2, 0]); g.align_to([1.7, 0, 0], LEFT)
        self.play(FadeIn(g))
        n = VGroup(Tex(r"slender body: sideways moves almost as much water as the hull is", font_size=27, color=GREY_),
                   Tex(r"forward moves almost none; a sphere ($b/a = 1$) is $0.5$ both ways", font_size=27, color=GREY_)).arrange(DOWN, buff=0.12).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S3Cost(Scene):
    def construct(self):
        chapter(self, "Part 3", r"What it costs")
        sc = 0.0085                                                # screen units per kg
        x0 = -6.0
        def bar(y, parts, title, total):
            segs, x = VGroup(), x0
            lab = Tex(title, font_size=28, color=GREY_).move_to([x0, y + 0.5, 0]).align_to([x0, 0, 0], LEFT)
            for m, col in parts:
                r = Rectangle(width=m * sc, height=0.45, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x + m * sc / 2, y, 0])
                segs.add(r); x += m * sc
            tt = Tex(rf"{total:.0f} kg", font_size=32).next_to(segs, RIGHT, buff=0.2)
            return lab, segs, tt
        b1 = bar(1.9, [(A["mDry"], GREY_), (A["mInt"], AQUA_), (A["mA1"], BLUE_)], r"forward (surge)", A["mLong"])
        b2 = bar(0.7, [(A["mDry"], GREY_), (A["mInt"], AQUA_), (A["mA2"], BLUE_)], r"sideways (sway)", A["mLat"])
        for lab, segs, tt in (b1, b2):
            self.play(FadeIn(lab)); self.play(LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.4), run_time=1.6); self.play(FadeIn(tt))
        # label the pieces directly (under the wider bar); the colours are the same in the bar above
        names = [(r"sub and pilot", GREY_), (r"flood water, $f = 0.9$", AQUA_), (r"added mass", BLUE_)]
        tags = VGroup()
        for seg, (t_, col) in zip(b2[1], names):
            tg = Tex(t_, font_size=27, color=col).next_to(seg, DOWN, buff=0.18)
            tags.add(tg)
        # the grey piece is narrow: its tag goes on a second row, joined by a short leader line
        tags[0].shift(DOWN * 0.5).align_to(b2[1][0], LEFT)
        lead = Line(b2[1][0].get_bottom() + DOWN * 0.04, [b2[1][0].get_center()[0], tags[0].get_top()[1] + 0.04, 0], color=GREY_, stroke_width=1.5)
        self.play(FadeIn(tags, shift=UP * 0.1), Create(lead))
        t = A["t50"]
        res = VGroup(
            Tex(rf"50 m start: \textbf{{{t['full']:.1f} s}}", font_size=32),
            Tex(rf"without the added mass {t['noAdded']:.1f} s ($-{t['full'] - t['noAdded']:.2f}$ s)", font_size=30, color=BLUE_),
            Tex(rf"without the flood water {t['noFlood']:.1f} s ($-{t['full'] - t['noFlood']:.1f}$ s)", font_size=30, color=AQUA_),
            Tex(rf"tightest turn: $R_\text{{min}} = {A['Rmin']:.1f}$ m, and without the added mass {A['RminNoAdded']:.1f} m", font_size=30, color=ORANGE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        res.move_to([0, -1.75, 0]); res.align_to([-6.0, 0, 0], LEFT)
        for r in res:
            self.play(FadeIn(r, shift=UP * 0.1), run_time=0.9); self.wait(0.9)
        n = VGroup(note(r"forward: the flood water costs about 10 times the added mass", 26), note(r"sideways: the added mass doubles the turning radius", 26)).arrange(DOWN, buff=0.1).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S4Unknown(Scene):
    def construct(self):
        chapter(self, "Part 4", r"The real unknown")
        q = Tex(r"how much of the flood water really moves with the sub? ($f$)", font_size=34).move_to([0, 2.3, 0])
        self.play(FadeIn(q))
        cols = [-3.6, -0.6, 2.6]
        hdr = VGroup(MathTex(r"f", font_size=34, color=GREY_).move_to([cols[0], 1.4, 0]),
                     Tex(r"50 m start", font_size=30, color=GREY_).move_to([cols[1], 1.4, 0]),
                     MathTex(r"R_\text{min}", font_size=34, color=GREY_).move_to([cols[2], 1.4, 0]))
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, d in enumerate(A["f"]):
            y = 0.7 - 0.6 * i
            ok = d["Rmin"] <= R_REQ
            model = abs(d["f"] - A["entrain"]) < 1e-6
            r = VGroup(Tex(rf"{d['f']:.1f}" + (r"\ (model)" if model else ""), font_size=32).move_to([cols[0], y, 0]),
                       Tex(rf"{d['t50']:.1f} s", font_size=32).move_to([cols[1], y, 0]),
                       Tex(rf"{d['Rmin']:.1f} m", font_size=32, color=(AQUA_ if ok else RED_)).move_to([cols[2], y, 0]),
                       Tex(r"fits" if ok else r"too big", font_size=27, color=(AQUA_ if ok else RED_)).move_to([cols[2] + 1.6, y, 0]))
            rows.add(r)
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.5), run_time=3)
        nn = Tex(rf"the slalom asks for $R \leq {R_REQ:.1f}$ m (Episode 5): green fits, red does not", font_size=30, color=YELLOW).move_to([0, -2.0, 0])
        self.play(FadeIn(nn)); self.wait(1.5)
        n2 = Tex(r"a number we guessed decides the slalom, so measure it:", font_size=30).move_to([0, -2.8, 0])
        n3 = note(r"one timed 50 m run and one turning circle in the pool, then fit $f$", 27).move_to([0, -3.4, 0])
        self.play(FadeIn(n2)); self.play(FadeIn(n3)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        items = [(BLUE_, r"Pushing the hull pushes water: extra mass $k\rho V$"),
                 (ORANGE_, rf"Sideways $k_2 = {A['k2']:.2f}$ is about {A['k2'] / A['k1']:.0f} times forward $k_1 = {A['k1']:.2f}$"),
                 (AQUA_, r"Going forward, the flood water costs far more"),
                 (YELLOW, r"Measure $f$: it decides the 50 m and the slalom")]
        takeaways(self, items)
