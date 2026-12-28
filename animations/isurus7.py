"""Isurus series, episode 7: added mass. Every number comes from data7.json / data.json (exported from sim/engine.js by
export7.js): Lamb's coefficients for a prolate spheroid, the masses, the 50 m time and the turning radius."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, one, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_
from isurus2 import takeaways

config.background_color = "#000000"
A = json.load(open(f"{HERE}/data7.json"))
G11 = json.load(open(f"{HERE}/data11.json"))["guess"]          # how far each guessed number moves each event
RV = A["rho"] * A["Venv"]                                         # kg, the mass of water the hull displaces


class E7S0Title(Scene):
    def construct(self):
        episode_title(self, 7, r"Added mass", r"the water you have to push along")


class E7S1Water(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Pushing the hull pushes the water")
        eq = MathTex(r"E_\text{water} = \tfrac12\, m_a\, v^2", r"\qquad m_a = k\,\rho V", font_size=42).to_edge(UP, buff=1.0).shift(RIGHT * 1.6)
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
        nn = note(rf"dashed: the water that moves along, drawn as extra volume all round\\($\rho V = {RV:.0f}$ kg is the water the hull displaces)", 27).to_edge(DOWN, buff=0.35)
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
        self.wait(2.5)
        # honest limit of the model: the real cross-section is an ellipse, not a circle
        el = A["ell"]
        n2 = VGroup(Tex(rf"this assumes a round hull; ours is {A['W'] * 100:.0f} $\times$ {A['H'] * 100:.0f} cm. Lamb's formula for an ellipsoid:", font_size=28, color=WHITE),
                    Tex(rf"{el['m'][1]:.0f} kg moving edge-on, {el['m'][2]:.0f} kg moving flat-on", font_size=30, color=YELLOW)).arrange(DOWN, buff=0.14).to_edge(DOWN, buff=0.3)
        self.play(FadeOut(n), FadeIn(n2))
        self.wait(4)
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
            Tex(rf"sideways: {A['mLat'] / A['mLong']:.1f} times the mass to get moving", font_size=30, color=ORANGE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        res.move_to([0, -1.75, 0]); res.align_to([-6.0, 0, 0], LEFT)
        for r in res:
            self.play(FadeIn(r, shift=UP * 0.1), run_time=0.9); self.wait(0.9)
        n = note(rf"on the 50 m, the flood water costs about {(t['full'] - t['noFlood']) / (t['full'] - t['noAdded']):.0f} times as much as the added mass", 28).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(n))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S4Turn(Scene):
    """Which added mass counts in a turn? The momentum lies along the hull, and turning only changes its direction."""
    def construct(self):
        chapter(self, "Part 4", r"A trap: which mass counts in a turn?")
        q = VGroup(Tex(rf"forward: {A['mLong']:.0f} kg", font_size=34, color=BLUE_), Tex(r"or", font_size=30, color=GREY_), Tex(rf"sideways: {A['mLat']:.0f} kg?", font_size=34, color=ORANGE_)).arrange(RIGHT, buff=0.4).move_to([2.9, 2.5, 0])
        self.play(FadeIn(q))
        # the sub on a circle, seen from above, nose along the path
        ctr, rad = np.array([-3.4, -2.6, 0]), 3.6
        arc = Arc(radius=rad, start_angle=25 * DEGREES, angle=130 * DEGREES, arc_center=ctr, color=GREY_, stroke_width=2)
        self.play(Create(DashedVMobject(arc, num_dashes=40)))
        ang = ValueTracker(132)

        def pos(a):
            return ctr + rad * np.array([np.cos(a), np.sin(a), 0])

        def tang(a):   # moving clockwise
            return np.array([np.sin(a), -np.cos(a), 0])

        def subm():
            a = ang.get_value() * DEGREES
            h = Ellipse(width=1.9, height=1.9 * A["ba"], color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
            return h.rotate(np.arctan2(tang(a)[1], tang(a)[0])).move_to(pos(a))
        body = always_redraw(subm)
        pv = always_redraw(lambda: Arrow(pos(ang.get_value() * DEGREES), pos(ang.get_value() * DEGREES) + 1.9 * tang(ang.get_value() * DEGREES), buff=0, color=BLUE_, stroke_width=6))
        self.play(FadeIn(body), FadeIn(pv))
        eq1 = MathTex(r"p = m_\text{forward}\, u", font_size=42, color=BLUE_).move_to([3.4, 1.6, 0])
        e1n = note(r"the sub moves nose-first, so its momentum lies along the hull", 27).next_to(eq1, DOWN, buff=0.15)
        e1n.shift(LEFT * max(0, e1n.get_right()[0] - 6.8))
        self.play(Write(eq1), FadeIn(e1n))
        a1 = 132 * DEGREES
        ghost = Arrow(pos(a1), pos(a1) + 1.9 * tang(a1), buff=0, color=BLUE_, stroke_width=3).set_opacity(0.45)
        self.add(ghost)
        self.play(ang.animate.set_value(80), run_time=3, rate_func=smooth)
        # momentum triangle: before, after, and the change between them
        o = np.array([2.4, -1.75, 0]); a2 = 80 * DEGREES
        pb = Arrow(o, o + 1.9 * tang(a1), buff=0, color=BLUE_, stroke_width=4).set_opacity(0.55)
        pa = Arrow(o, o + 1.9 * tang(a2), buff=0, color=BLUE_, stroke_width=6)
        dp = Arrow(o + 1.9 * tang(a1), o + 1.9 * tang(a2), buff=0, color=YELLOW, stroke_width=5)
        lb = Tex(r"before", font_size=27, color=GREY_).next_to(pb.get_end(), UP, buff=0.08)
        la = Tex(r"after", font_size=27, color=BLUE_).next_to(pa.get_center(), DOWN, buff=0.12)
        ld = MathTex(r"\Delta p", font_size=34, color=YELLOW).next_to(dp.get_center(), RIGHT, buff=0.15).shift(UP * 0.1)
        self.play(TransformFromCopy(ghost, pb), TransformFromCopy(pv, pa), FadeIn(lb, la))
        self.play(GrowArrow(dp), FadeIn(ld))
        n1 = Tex(r"same length, new direction: the force is sideways,\\but what it turns is the forward momentum", font_size=28).move_to([3.4, -2.95, 0])
        self.play(FadeIn(n1))
        self.wait(3)
        self.play(FadeOut(pb, pa, dp, lb, la, ld, n1))
        eq2 = MathTex(r"F = m_\text{forward}\,\frac{u^2}{R}", font_size=42, color=YELLOW).move_to([3.4, 0.05, 0])
        self.play(Write(eq2))
        res = VGroup(Tex(rf"with {A['mLong']:.0f} kg: tightest turn {A['Rmin']:.1f} m", font_size=30, color=BLUE_),
                     Tex(rf"with {A['mLat']:.0f} kg it would come out at {A['RminWrong']:.1f} m: wrong", font_size=30, color=RED_)).arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to([3.0, -3.0, 0])
        self.play(q[2].animate.set_opacity(0.3), q[1].animate.set_opacity(0.3))
        res.move_to([3.4, -1.5, 0])
        for r in res:
            self.play(FadeIn(r, shift=UP * 0.1)); self.wait(0.8)
        self.play(ang.animate.set_value(62), run_time=2)
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S5Unknown(Scene):
    def construct(self):
        chapter(self, "Part 5", r"The real unknown")
        q = Tex(r"how much of the flood water really moves with the sub? ($f$)", font_size=34).move_to([0, 2.3, 0])
        self.play(FadeIn(q))
        cols = [-3.6, 0, 3.4]
        hdr = VGroup(MathTex(r"f", font_size=34, color=GREY_).move_to([cols[0], 1.5, 0]),
                     Tex(r"mass to accelerate", font_size=30, color=GREY_).move_to([cols[1], 1.5, 0]),
                     Tex(r"50 m start", font_size=30, color=GREY_).move_to([cols[2], 1.5, 0]))
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, d in enumerate(A["f"]):
            y = 0.85 - 0.55 * i
            model = abs(d["f"] - A["entrain"]) < 1e-6
            col = YELLOW if model else WHITE
            rows.add(VGroup(Tex(rf"{d['f']:.1f}" + (r"\ (model)" if model else ""), font_size=32, color=col).move_to([cols[0], y, 0]),
                            Tex(rf"{d['mLong']:.0f} kg", font_size=32, color=col).move_to([cols[1], y, 0]),
                            Tex(rf"{d['t50']:.1f} s", font_size=32, color=col).move_to([cols[2], y, 0])))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.5), run_time=3)
        self.wait(1)
        a, z = G11["dCd"]["a"]["t50"], G11["dCd"]["z"]["t50"]
        nn = Tex(rf"$f$ moves the 50 m by {A['f'][-1]['t50'] - A['f'][0]['t50']:.1f} s, but the drag guess moves it by {z - a:.0f} s (Episode 8)", font_size=30, color=YELLOW).move_to([0, -1.75, 0])
        self.play(FadeIn(nn)); self.wait(2)
        n2 = Tex(r"so measure the drag first, then fit $f$ to a timed 50 m start", font_size=30).move_to([0, -2.5, 0])
        self.play(FadeIn(n2)); self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7S6Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        items = [(BLUE_, r"Pushing the hull pushes water: extra mass $k\rho V$"),
                 (ORANGE_, rf"Sideways $k_2 = {A['k2']:.2f}$ is about {A['k2'] / A['k1']:.0f} times forward $k_1 = {A['k1']:.2f}$"),
                 (AQUA_, r"Going forward, the flood water costs far more"),
                 (YELLOW, r"In a turn the forward mass counts, not the sideways one")]
        takeaways(self, items)
