"""Isurus series, episode 4: the tow point (D47). Numbers from claude/D47_Prop_Tow_Point_Calcs.md (v3, 2 Dec 2026)
and the simulator engine (bollard pull)."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import glue, chapter, note, episode_title, sub_side, sub_img, BLUE_, ORANGE_, AQUA_, GREY_, RED_, E

config.background_color = "#000000"
BOLL = json.load(open(f"{HERE}/data.json"))["r"]["boll"]
M_RIGHT = 0.032          # N m, max righting moment of the hat (air pocket on top, ~100 g lead at the bottom)
Q_PROP = E["roll"]["Qboll"]  # N m, propeller torque at full bollard pull, from the simulator (the drive pin stress scales with it)
R_FRIC = 0.0085          # m, 51100 thrust bearing friction radius


def hang(mu, F):
    t = mu * F * R_FRIC
    return np.degrees(np.arcsin(t / M_RIGHT)) if t < M_RIGHT else 180.0


class E4S0Title(Scene):
    def construct(self):
        episode_title(self, 4, r"The tow point", r"D47: holding a pulling submarine still, without twisting the rope")


class E4S1Axis(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Why the eye sits on the prop axis")
        sub = sub_img(6.4, [-2.4, 0.4, 0])
        self.play(FadeIn(sub))
        tail = sub[0].get_right()
        T = Arrow(tail + LEFT * 4.6, tail + LEFT * 6.2, buff=0, color=BLUE_, stroke_width=6).shift(RIGHT * 0.0)
        T.move_to(sub[0].get_center() + LEFT * 0.4)
        T = Arrow(sub[0].get_center() + RIGHT * 1.0 + DOWN * 1.35, sub[0].get_center() + LEFT * 1.0 + DOWN * 1.35, buff=0, color=BLUE_, stroke_width=6)
        Tl = MathTex(rf"T = {BOLL:.0f}\ \text{{N, along the axis}}", color=BLUE_, font_size=34).next_to(T, DOWN, buff=0.12)
        self.play(GrowArrow(T), FadeIn(Tl))
        off = ValueTracker(0.9)  # eye offset below the axis (screen units)
        wall = Line(UP * 2.2, DOWN * 2.2, color=GREY_, stroke_width=6).move_to([6.3, 0.4, 0])
        cell = Square(0.35, color=WHITE, fill_color="#222", fill_opacity=1).move_to([6.1, 0.4, 0])
        from isurus2 import tophat
        hat = tophat().scale(0.6); hat.shift(tail + RIGHT * 0.02 - hat[0].get_left()); hat.remove(hat[1])
        self.play(FadeIn(hat))
        eye = always_redraw(lambda: Dot([hat.get_right()[0] + 0.2, sub[0].get_y() - off.get_value(), 0], color=ORANGE_, radius=0.09))
        link = always_redraw(lambda: Line(hat.get_right(), eye.get_center(), color=GREY_, stroke_width=4))
        self.add(link)
        rope = always_redraw(lambda: Line(eye.get_center(), cell.get_left(), color=WHITE, stroke_width=3))
        self.play(Create(wall), FadeIn(cell), FadeIn(eye), Create(rope))
        cl = Tex(r"load cell on\\the tank wall", font_size=27, color=GREY_).next_to(cell, LEFT, buff=0.25).shift(UP * 0.5)
        self.play(FadeIn(cl))
        eq = MathTex(r"M = T \cdot e", font_size=48).to_edge(DOWN, buff=1.3).shift(LEFT * 2)
        self.play(Write(eq))
        # e is the offset in metres: map screen 0.9 -> 0.30 m
        Mv = always_redraw(lambda: MathTex(rf"e = {off.get_value()/3:.2f}\ \text{{m}} \Rightarrow M = {BOLL*off.get_value()/3:.0f}\ \text{{N\,m}}", font_size=38,
                                           color=YELLOW if off.get_value() > 0.02 else AQUA_).next_to(eq, RIGHT, buff=0.6))
        self.add(Mv)
        # direct label for the offset e: dashed drop from the axis to the eye
        e_line = always_redraw(lambda: DashedLine([eye.get_x(), sub[0].get_y(), 0], eye.get_center(), color=YELLOW, stroke_width=3) if off.get_value() > 0.05 else VectorizedPoint())
        e_lab = always_redraw(lambda: MathTex("e", color=YELLOW, font_size=34).move_to([eye.get_x() + 0.28, sub[0].get_y() - off.get_value() / 2, 0]) if off.get_value() > 0.05 else VectorizedPoint())
        self.add(e_line, e_lab)
        phi = ValueTracker(0)
        sub.add_updater(lambda m: None)
        pitch_arc = always_redraw(lambda: Arc(radius=1.0, start_angle=-PI / 2 - 0.4, angle=0.8 * min(1, off.get_value()), color=YELLOW, stroke_width=4).move_arc_center_to(sub[0].get_center() + RIGHT * 2.2).add_tip(tip_length=0.18) if off.get_value() > 0.05 else VectorizedPoint())
        self.play(FadeIn(pitch_arc))
        n1 = Tex(r"an eye off the axis turns the sub: no flow over the fins to fight it", font_size=28, color=YELLOW).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(n1))
        self.wait(1.2)
        self.play(off.animate.set_value(0.0), run_time=2.5)
        n2 = Tex(r"on the axis: rope pull and thrust on one line, $M = 0$", font_size=28, color=AQUA_).move_to(n1)
        self.play(Transform(n1, n2))
        self.wait(2)
        # a rope at an angle: it does turn the sub, but back into line (the tail trails behind the rope like a flag)
        for m in (eye, link, rope, Mv, e_line, e_lab, pitch_arc):
            m.clear_updaters()
        self.play(FadeOut(eq, Mv, T, Tl, cl), FadeOut(e_line, e_lab, pitch_arc), run_time=0.6)
        ep = eye.get_center()
        ctop = cell.get_center() + UP * 0.8
        rope2 = always_redraw(lambda: Line(ep, cell.get_left(), color=WHITE, stroke_width=3))
        self.remove(rope); self.add(rope2)
        n3 = Tex(r"and if the rope pulls at an angle $\theta$?", font_size=28, color=YELLOW).move_to(n1)
        self.play(cell.animate.move_to(ctop), Transform(n1, n3), run_time=1.5)
        th = float(np.arctan2(cell.get_left()[1] - ep[1], cell.get_left()[0] - ep[0]))
        axl = DashedLine(ep, ep + RIGHT * 2.6, color=GREY_, stroke_width=2)
        ta = Arc(radius=2.0, start_angle=0, angle=th, arc_center=ep, color=YELLOW, stroke_width=3)
        tl_ = MathTex(r"\theta", font_size=32, color=YELLOW).next_to(ta, RIGHT, buff=0.1)
        cgp = sub[0].get_center() + LEFT * 0.2
        cgd = VGroup(Circle(radius=0.12, color=WHITE, stroke_width=2, fill_color=BLACK, fill_opacity=1), Dot(radius=0.04, color=WHITE)).move_to(cgp)
        lev = DoubleArrow([cgp[0], cgp[1] - 1.05, 0], [ep[0], cgp[1] - 1.05, 0], buff=0, color=GREY_, stroke_width=2, tip_length=0.15)
        levl = MathTex(r"\ell", font_size=34, color=GREY_).next_to(lev, DOWN, buff=0.08)
        eqr = MathTex(r"M = F\,\ell\,\sin\theta", font_size=48, color=AQUA_).to_edge(DOWN, buff=1.3).shift(LEFT * 2)
        self.play(Create(axl), Create(ta), FadeIn(tl_), FadeIn(cgd), FadeIn(lev, levl))
        self.play(Write(eqr))
        n4 = Tex(r"it pulls the tail back into line with the rope: the sub straightens itself", font_size=28, color=AQUA_).move_to(n1)
        self.play(Transform(n1, n4), FadeOut(lev, levl), run_time=0.8)
        self.play(Rotate(Group(sub, hat, cgd), th, about_point=ep), FadeOut(axl, ta, tl_), run_time=2.5)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4S2Hat(Scene):
    def construct(self):
        chapter(self, "Part 2", r"The self-righting top hat")
        c = [-3.6, -0.3, 0]
        hat = Circle(radius=1.5, color=WHITE, fill_color="#2a2a2a", fill_opacity=1, stroke_width=3).move_to(c)
        air = Circle(radius=0.38, color=AQUA_, fill_color=AQUA_, fill_opacity=0.5).move_to(np.array(c) + UP * 0.9)
        lead = Circle(radius=0.22, color=GREY_, fill_color=GREY_, fill_opacity=1).move_to(np.array(c) + DOWN * 1.05)
        shaft = Circle(radius=0.22, color=BLUE_, fill_color=BLUE_, fill_opacity=0.6).move_to(c)
        hatg = VGroup(hat, air, lead, shaft)
        self.play(FadeIn(hatg))
        la = Tex(r"sealed air", font_size=28, color=AQUA_).next_to(hat, UP, buff=0.15)
        ll = Tex(r"lead, $\approx$100 g", font_size=28).next_to(hat, DOWN, buff=0.15)
        ls = Tex(r"bearings", font_size=28, color=BLUE_).next_to(shaft, RIGHT, buff=0.1)
        self.play(FadeIn(la, ll, ls))
        eqs = VGroup(
            MathTex(r"M_\text{fric} = \mu\, F\, r", r"\qquad r = 8.5\ \text{mm (51100 bearing)}", font_size=32),  # 32: the 36 pt line reached 96 % of the frame width
            MathTex(r"M_\text{right} = 0.032\,\sin\theta\ \ \text{N\,m}", font_size=36),
            MathTex(r"\theta_\text{hang} = \arcsin\frac{\mu F r}{0.032}", font_size=40)).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(RIGHT, buff=0.6).shift(UP * 1.4)
        eqs[0][0].set_color(ORANGE_); eqs[1].set_color(AQUA_)
        for e in eqs:
            self.play(Write(e), run_time=1.1)
        mu, F = ValueTracker(0.003), ValueTracker(80)
        live = always_redraw(lambda: hatg.copy().rotate(-min(hang(mu.get_value(), F.get_value()), 180) * DEGREES, about_point=c))
        self.remove(hatg, la, ll, ls)
        self.add(live)
        spin = always_redraw(lambda: Arc(radius=1.9, start_angle=PI / 2, angle=-0.9, color=BLUE_, stroke_width=4).move_arc_center_to(c).add_tip(tip_length=0.18))
        sl = Tex(r"prop spins,\\drags the hat round", font_size=28, color=BLUE_).move_to([-5.5, 1.6, 0])
        # the hat labels vanish once it rotates: keep a legend under it so colour is never the only cue
        legend = VGroup(
            VGroup(Circle(radius=0.12, color=AQUA_, fill_color=AQUA_, fill_opacity=0.5), Tex(r"sealed air", font_size=28, color=AQUA_)).arrange(RIGHT, buff=0.15),
            VGroup(Circle(radius=0.12, color=GREY_, fill_color=GREY_, fill_opacity=1), Tex(r"lead, $\approx$100 g", font_size=28)).arrange(RIGHT, buff=0.15),
        ).arrange(RIGHT, buff=0.5).move_to([-3.6, -2.55, 0])
        self.play(Create(spin), FadeIn(sl), FadeIn(legend))

        def ro(lab, fn, d, unit, col=WHITE):
            g = VGroup(Tex(lab, font_size=28, color=GREY_), DecimalNumber(fn(), num_decimal_places=d, font_size=38, color=col), Tex(unit, font_size=28, color=GREY_))
            g[1].add_updater(lambda m: m.set_value(fn()))
            sup = unit == r"$^\circ$"  # a degree sign sits tight against the number, top-aligned
            place = (lambda m, g=g: m.next_to(g[1], RIGHT, buff=0.04, aligned_edge=UP)) if sup else (lambda m, g=g: glue(m, g[1]))
            g[1].next_to(g[0], RIGHT, buff=0.25); place(g[2])
            g[2].add_updater(place)
            return g
        rows = VGroup(ro(r"bearing friction $\mu$", lambda: mu.get_value(), 3, r""),
                      ro(r"rope pull $F$", lambda: F.get_value(), 0, r"N"),
                      ro(r"friction torque", lambda: mu.get_value() * F.get_value() * R_FRIC, 4, r"N\,m"),
                      ro(r"hang angle", lambda: min(hang(mu.get_value(), F.get_value()), 90), 0, r"$^\circ$", YELLOW))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(eqs, DOWN, buff=0.55).align_to(eqs, LEFT)
        col = max(g[0].get_right()[0] for g in rows) + 0.3  # numbers in one column, left-aligned
        for g in rows:
            g[1].align_to([col, 0, 0], LEFT)
            g[2].update()
        self.play(FadeIn(rows))
        cap = Tex(r"clean bearings, steady pull", font_size=30, color=AQUA_).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(cap))
        self.wait(1.5)
        self.play(mu.animate.set_value(0.02), Transform(cap, Tex(r"sand in the bearings", font_size=30, color=YELLOW).to_edge(DOWN, buff=0.4)), run_time=2.5)
        self.wait(1.2)
        self.play(F.animate.set_value(200), Transform(cap, Tex(r"sand + a 200 N surge at the start: friction beats the hat, it creeps round", font_size=30, color=RED_).to_edge(DOWN, buff=0.4)), run_time=2.5)
        self.wait(1.5)
        self.play(mu.animate.set_value(0.003), F.animate.set_value(80), Transform(cap, Tex(r"so: labyrinth seal, flush holes, and a swivel at the carabiner as backup", font_size=30, color=AQUA_).to_edge(DOWN, buff=0.4)), run_time=2)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4S3Strength(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Will it hold a 1 kN snatch?")
        intro = Tex(r"A slack line snapping tight can spike far above the steady $\approx$150 N, so every part is checked at 1000 N.", font_size=28, color=GREY_).to_edge(UP, buff=1.25)
        self.play(FadeIn(intro))
        f = VGroup(MathTex(r"\tau = \frac{F}{2A}\ \text{(double shear)}", font_size=34), MathTex(r"\sigma = \frac{F}{A}", font_size=34), MathTex(r"SF = \frac{\text{strength}}{\text{stress}}", font_size=34)).arrange(RIGHT, buff=0.9).next_to(intro, DOWN, buff=0.35)
        self.play(Write(f))
        # stresses from the D47 table at 1 kN, with A4-70 (yield ~450 MPa, shear ~260 MPa) / 6082-T6 / pin material
        items = [("Ball-lock pin \\O6, double shear", 17.7, 260), ("Hat shaft \\O10, tension", 12.7, 450), ("Eye ring bending", 82, 450),
                 ("3$\\times$ M5 cup-to-prop", 23, None), ("Drive pin \\O5, 40 N\\,m assumed", 110, 275),
                 (rf"Drive pin \O5, {Q_PROP:.1f} N\,m (simulator)", round(110 * Q_PROP / 40, 1), 275)]
        X0, BW, VX = -1.2, 3.4, 2.5   # bar start, full-bar width (SF 12), value column: names right-aligned, values in one column
        rows = VGroup()
        for name, s, lim in items:
            t = Tex(name, font_size=28)
            if lim is None:
                bar = Rectangle(width=0.05, height=0.3, fill_color=GREY_, fill_opacity=1, stroke_width=0)
                v = Tex(rf"{s:g} MPa \;$\to$\; check inserts", font_size=28, color=GREY_)
                rows.add(VGroup(t, bar, v)); continue
            sf = lim / s
            bar = Rectangle(width=BW * min(sf, 12) / 12, height=0.3, fill_color=AQUA_ if sf >= 3 else YELLOW, fill_opacity=1, stroke_width=0)
            v = Tex(rf"{s:g} MPa \;$\to$\; SF {sf:.1f}" if sf < 12 else rf"{s:g} MPa \;$\to$\; SF $>$12", font_size=28)
            rows.add(VGroup(t, bar, v))
        rows.arrange(DOWN, buff=0.24, aligned_edge=LEFT).next_to(f, DOWN, buff=0.45).to_edge(LEFT, buff=0.5)
        for r in rows:
            y = r[0].get_y()
            r[0].next_to([X0 - 0.2, y, 0], LEFT, buff=0)
            r[1].move_to([X0, y, 0], aligned_edge=LEFT)
            r[2].move_to([VX, y, 0], aligned_edge=LEFT)   # fixed column: the SF 3 line never crosses a value
        for r in rows:
            self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2]), run_time=0.7)
        ln = DashedLine([X0 + BW * 3 / 12, rows.get_top()[1] + 0.06, 0], [X0 + BW * 3 / 12, rows.get_bottom()[1] - 0.2, 0], color=GREY_)
        lt = Tex(r"SF 3", font_size=28, color=GREY_).next_to(ln, UP, buff=0.05)
        self.play(Create(ln), FadeIn(lt))
        n = Tex(r"tightest: the \O5 drive pin, and only at a cautious 40 N\,m\\still to check: the 51100 bearing rating in stainless", font_size=28, color=YELLOW).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(n))
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4S4Wrap(Scene):
    def construct(self):
        chapter(self, "Part 4", r"The real danger: the line")
        sub = sub_img(6.0, [-3.4, 0.6, 0])
        from isurus2 import tophat
        hat = tophat().scale(0.6); hat.shift(sub[0].get_right() + RIGHT * 0.02 - hat[0].get_left())
        self.play(FadeIn(sub), FadeIn(hat))
        eye = hat[1].get_right()  # the rope starts at the eye on the prop axis, as in Part 1
        t = ValueTracker(0)

        def slack():
            k = t.get_value()
            pts = [eye + RIGHT * x + DOWN * (k * 1.2 * np.sin(np.pi * x / 6.5)) + LEFT * (k * 0.9 * np.exp(-x)) for x in np.linspace(0, 6.5, 80)]
            return VMobject(color=WHITE, stroke_width=3).set_points_smoothly(pts)
        line = always_redraw(slack)
        self.play(Create(line))
        self.play(t.animate.set_value(1), run_time=2)
        warn = Tex(r"slack line drifts back into the prop", font_size=32, color=RED_).to_edge(DOWN, buff=1.4)
        ring = DashedVMobject(Circle(radius=0.5, color=RED_, stroke_width=4).move_to(sub[0].get_right() + LEFT * 0.1), num_dashes=16)
        self.play(FadeIn(warn), Create(ring))
        self.wait(1)
        self.play(t.animate.set_value(0), FadeOut(ring), run_time=1.5)
        fixes = VGroup(Tex(r"stiff sleeve (a hose) on the first 0.5--1 m from the eye", font_size=30),
                       Tex(r"braided, sinking or neutral line near the sub, never a floating one", font_size=30),
                       Tex(r"ball-bearing swivel $\ge$ 1 kN at the carabiner, lanyard on the ball-lock pin", font_size=30)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).to_edge(DOWN, buff=0.5)
        sleeve = Line(eye, eye + RIGHT * 1.6, color=AQUA_, stroke_width=12)
        sleeve_lab = Tex(r"sleeve", font_size=28, color=AQUA_).next_to(sleeve, UP, buff=0.12)
        self.play(FadeOut(warn), Create(sleeve), FadeIn(sleeve_lab))
        for fx in fixes:
            self.play(FadeIn(fx, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(1)
        link = Tex(r"and remember Episode 3: at full bollard pull, the prop torque can roll the hull", font_size=28, color=YELLOW).next_to(fixes, UP, buff=0.4)
        self.play(FadeIn(link))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])
