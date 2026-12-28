"""Isurus series, episode 5: steering and depth. Rudder, hydroplanes, hull lift (Munk moment) and coupling.
Every number comes from data5.json, exported by export5.js from ../sim/engine.js."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import glue, chapter, note, one, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_

config.background_color = "#000000"
D = json.load(open(f"{HERE}/data5.json"))
G = 9.81


def hull_top(w=5.2, h=1.25):
    """top view: hull, rudders at the tail (as one blade, seen from above), centre of gravity"""
    hull = Ellipse(width=w, height=h, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    cg = VGroup(Circle(radius=0.11, color=WHITE, stroke_width=2), Dot(radius=0.04, color=WHITE)).move_to(LEFT * 0.25)
    return VGroup(hull, cg)


def rudder_at(hull, delta_deg, length=0.7):
    tail = hull.get_right() + LEFT * 0.05
    r = Line(tail, tail + RIGHT * length, color=ORANGE_, stroke_width=9)
    return r.rotate(-delta_deg * DEGREES, about_point=tail)


class E5S0Title(Scene):
    def construct(self):
        episode_title(self, 5, r"Steering and depth", r"the last four lines of the classic list: rudder, hydroplanes, hull lift, coupling")


class E5S1Rudder(Scene):
    def construct(self):
        chapter(self, "Part 1", r"The rudder turns the sub")
        sub = hull_top().move_to([-2.6, 1.3, 0])
        self.play(FadeIn(sub))
        hull, cg = sub
        cgl = MathTex(r"G", font_size=30, color=GREY_).next_to(cg, UP, buff=0.12)
        d = ValueTracker(0)
        rud = always_redraw(lambda: rudder_at(hull, d.get_value()))
        flow = VGroup(*[Arrow([-6.6, y, 0], [-5.6, y, 0], buff=0, color=GREY_, stroke_width=3, max_tip_length_to_length_ratio=0.25) for y in (0.8, 1.3, 1.8)])
        ul = MathTex(r"u", font_size=32, color=GREY_).next_to(flow, UP, buff=0.1)
        self.play(FadeIn(rud), FadeIn(cgl), FadeIn(flow), FadeIn(ul))
        self.play(d.animate.set_value(D["delta"]), run_time=1.2)
        tail = hull.get_right() + RIGHT * 0.25
        L = Arrow(tail + DOWN * 0.1, tail + UP * 1.1, buff=0, color=BLUE_, stroke_width=6)
        Ll = MathTex(r"L", font_size=34, color=BLUE_).next_to(L, RIGHT, buff=0.1)
        lev = DoubleArrow(cg.get_center() + DOWN * 0.95, [tail[0], cg.get_y() - 0.95, 0], buff=0, color=GREY_, stroke_width=2, tip_length=0.15)
        levl = MathTex(r"x_r", font_size=30, color=GREY_).next_to(lev, DOWN, buff=0.08)
        turn = CurvedArrow(cg.get_center() + RIGHT * 0.9 + DOWN * 0.2, cg.get_center() + LEFT * 0.2 + UP * 0.85, angle=PI / 2, color=YELLOW)
        self.play(GrowArrow(L), FadeIn(Ll), FadeIn(lev), FadeIn(levl))
        self.play(Create(turn))
        eqs = VGroup(
            MathTex(r"L = \tfrac12 \rho u^2\, n S\, C_L,\quad C_L = a\,\delta", font_size=36),
            MathTex(r"a = \frac{2\pi A}{2+\sqrt{A^2+4}},\quad A = \frac{2b}{c} = " + f"{D['ARe']:.1f}", font_size=34),
            MathTex(r"N = L\,x_r", font_size=36, color=YELLOW),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_edge(RIGHT, buff=0.9).shift(UP * 1.4)
        for e in eqs:
            self.play(Write(e), run_time=1.0)
        hint = note(r"the hull acts as an end plate, so each fin works like one twice as tall ($A = 2b/c$)", 28).to_edge(DOWN, buff=1.9)
        self.play(FadeIn(hint))
        vals = MathTex(rf"\delta = {D['delta']}^\circ:\quad a = {D['a']:.2f}\ /\text{{rad}},\ L = {D['Lr']:.0f}\ \text{{N}},\ N = {D['Lr']:.0f}\cdot{D['xr']:.2f} = {D['Nr']:.0f}\ \text{{N\,m}}",
                       font_size=32, color=BLUE_).next_to(hint, DOWN, buff=0.3)
        self.play(FadeIn(vals))
        self.wait(2.5)
        self.play(FadeOut(VGroup(hint, vals, eqs, turn, lev, levl)))
        # what really pushes the sub round: the rudder swings the tail OUT, the hull then meets the water at an angle and is pushed IN
        self.play(FadeOut(L, Ll, cgl, ul))
        th = ValueTracker(0.0)
        hw = 2.6
        c0 = cg.get_center()

        def turned():
            a = th.get_value() * DEGREES
            h = hull_top().move_to([-2.6, 1.3, 0]).rotate(a, about_point=c0)
            tail = c0 + (hw + 0.2) * np.array([np.cos(a), np.sin(a), 0])
            r = Line(tail, tail + 0.7 * np.array([np.cos(a - D["delta"] * DEGREES), np.sin(a - D["delta"] * DEGREES), 0]), color=ORANGE_, stroke_width=9)
            return VGroup(h, r)
        live = always_redraw(turned)
        rud.clear_updaters()
        self.remove(sub, hull, cg, rud); self.add(live)
        self.play(th.animate.set_value(12), run_time=1.4)
        tl = c0 + (hw + 0.45) * np.array([np.cos(12 * DEGREES), np.sin(12 * DEGREES), 0])
        fo = Arrow(tl, tl + UP * 0.75, buff=0, color=BLUE_, stroke_width=6)
        fol = Tex(r"rudder: tail out", font_size=28, color=BLUE_).next_to(fo, RIGHT, buff=0.12).shift(UP * 0.2)
        fi = Arrow(c0 + DOWN * 0.1, c0 + DOWN * 1.75, buff=0, color=AQUA_, stroke_width=8)
        fil = Tex(r"hull at an angle: pushed into the turn", font_size=28, color=AQUA_).next_to(fi.get_end(), DOWN, buff=0.1)
        self.play(GrowArrow(fo), FadeIn(fol))
        self.play(GrowArrow(fi), FadeIn(fil))
        self.wait(1.8)
        t1 = MathTex(r"m_\text{eff}\,", r"u^2", r"/R", r"=", r"g_t\,\tfrac12\rho", r"u^2", r"\,nS\,C_L", font_size=42)
        t2 = MathTex(r"R", r"=", r"\frac{2\,m_\text{eff}}{\rho\,g_t\,n\,S\,C_L}", font_size=46, color=YELLOW)
        g = VGroup(t1, t2).arrange(DOWN, buff=0.4).to_edge(RIGHT, buff=0.8).shift(UP * 0.35)
        self.play(Write(t1))
        cross = VGroup(*[Line(t1[i].get_corner(DL), t1[i].get_corner(UR), color=RED_, stroke_width=4) for i in (1, 5)])
        self.play(Create(cross))
        self.play(TransformMatchingTex(t1.copy(), t2))
        msg = note(r"$u^2$ cancels: same tightest turn at any speed", 30, WHITE).next_to(t2, DOWN, buff=0.35)
        msg.shift(LEFT * max(0, msg.get_right()[0] - 6.8))
        self.play(FadeIn(msg))
        rows = VGroup(
            one(rf"$m_\text{{eff}} = {D['mTurn']:.0f}$ kg: the sub still moves nose-first, so the forward added mass counts (Episode 7)", 28, GREY_),
            one(r"$g_t$: side force on the whole sub over the rudder lift; 2 is our guess, 1 means no help", 28, GREY_),
            one(rf"$R = {D['Rmin']:.1f}$ m with $g_t = 2$, or {D['Rmin1']:.1f} m with $g_t = 1$; the slalom asks for {D['Rreq']:.1f} m", 32, YELLOW),
        )
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18).to_edge(DOWN, buff=0.62).to_edge(LEFT, buff=0.6)
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.7); self.wait(0.6)
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5S2Planes(Scene):
    def construct(self):
        chapter(self, "Part 2", r"Hydroplanes hold the depth")
        eq = MathTex(r"\tfrac12\rho u^2\, nS\, a\,\delta", r"=", r"\Delta m\, g", font_size=40)
        eq2 = MathTex(r"\delta = \frac{2\,\Delta m\, g}{\rho\, u^2\, n S\, a}", font_size=42, color=YELLOW)
        top = VGroup(eq, eq2).arrange(RIGHT, buff=1.0).to_edge(UP, buff=1.25).shift(RIGHT * 0.6)
        self.play(Write(eq))
        cap = note(r"the same fins, turned flat, carry whatever the trim got wrong ($\Delta m$)", 28).next_to(top, DOWN, buff=0.3)
        self.play(FadeIn(cap))
        self.play(Write(eq2))
        ax = Axes(x_range=[0.3, 2.0, 0.5], y_range=[0, 40, 10], x_length=6.4, y_length=3.1, tips=False,
                  axis_config={"color": GREY_, "include_numbers": True, "font_size": 24, "decimal_number_config": {"num_decimal_places": 1}},
                  y_axis_config={"decimal_number_config": {"num_decimal_places": 0}}).to_corner(DL, buff=1.05).shift(RIGHT * 0.3)
        xl = MathTex(r"u\ \text{(m/s)}", font_size=28, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = MathTex(r"\delta\ (^\circ)", font_size=28, color=GREY_).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        self.play(Create(ax), FadeIn(xl), FadeIn(yl))
        stall = DashedLine(ax.c2p(0.3, D["dStall"]), ax.c2p(2.0, D["dStall"]), color=RED_, stroke_width=3)
        stl = Tex(rf"stall, {D['dStall']:.0f}$^\circ$", font_size=27, color=RED_).next_to(ax.c2p(2.0, D["dStall"]), UP, buff=0.1, aligned_edge=RIGHT).shift(LEFT * 0.1)
        self.play(Create(stall), FadeIn(stl))
        cols = {0.5: AQUA_, 1: BLUE_, 2: ORANGE_}
        for pl in D["planes"]:
            pts = [(u, d) for u, d in pl["pts"] if d <= 40]
            gr = ax.plot_line_graph([p[0] for p in pts], [p[1] for p in pts], add_vertex_dots=False, line_color=cols[pl["kg"]], stroke_width=3)
            kg = f"{pl['kg']:g}"
            at = min(pl["pts"], key=lambda p: abs(p[0] - 1.05))  # label sits on the curve at about 1 m/s
            lab = Tex(rf"{kg} kg", font_size=27, color=cols[pl["kg"]]).next_to(ax.c2p(*at), DL if pl["kg"] == 0.5 else UR, buff=0.04)
            self.play(Create(gr), FadeIn(lab), run_time=0.9)
        cru = DashedLine(ax.c2p(D["u"], 0), ax.c2p(D["u"], 40), color=GREY_, stroke_width=2)
        crl = Tex(r"cruise", font_size=27, color=GREY_).next_to(ax.c2p(D["u"], 40), UP, buff=0.08)
        self.play(Create(cru), FadeIn(crl))
        res = VGroup(
            Tex(rf"1 kg off trim, at cruise: {D['kg1']:.1f}$^\circ$", font_size=30),
            Tex(rf"1 kg stalls the planes below {D['vMin1']:.1f} m/s", font_size=30, color=RED_),
            Tex(r"so trim neutral before the start:", font_size=28, color=GREY_),
            Tex(r"off the line, only buoyancy holds depth", font_size=28, color=GREY_),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(ax, RIGHT, buff=0.8).shift(UP * 0.3)
        for r in res:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5S3Hull(Scene):
    def construct(self):
        chapter(self, "Part 3", r"The hull wants to turn sideways")
        al = ValueTracker(0)
        base = hull_top(4.6, 1.1)
        piv = base[1].get_center()
        sub = always_redraw(lambda: base.copy().move_to([-3.0, 1.3, 0]).rotate(al.get_value() * DEGREES, about_point=[-3.0 + piv[0], 1.3 + piv[1], 0]))
        flow = VGroup(*[Arrow([-6.95, y, 0], [-6.1, y, 0], buff=0, color=GREY_, stroke_width=3, max_tip_length_to_length_ratio=0.25) for y in (0.7, 1.3, 1.9)])
        self.play(FadeIn(sub), FadeIn(flow))
        self.play(al.animate.set_value(10), run_time=1.2)
        # angle of attack at the nose: hull axis against the flow
        pc = np.array([-3.0 + piv[0], 1.3 + piv[1], 0])
        ref = DashedLine(pc, pc + LEFT * 2.65, color=GREY_, stroke_width=2)
        arc = Arc(radius=2.4, start_angle=PI, angle=10 * DEGREES, arc_center=pc, color=YELLOW, stroke_width=3)
        alab = MathTex(r"\alpha", font_size=32, color=YELLOW).next_to(arc, DOWN, buff=0.1)
        # Munk moment turns the hull further broadside: tail swings up, nose down
        tail = pc + np.array([np.cos(10 * DEGREES), np.sin(10 * DEGREES), 0]) * 2.1
        mun = CurvedArrow(tail + DOWN * 0.05, tail + UP * 0.9 + LEFT * 0.35, angle=PI / 3, color=ORANGE_)
        self.play(Create(ref), Create(arc))
        self.play(FadeIn(alab), Create(mun))
        eqs = VGroup(
            MathTex(r"M_\text{hull} = \tfrac12\rho u^2 \cdot 2V\,(k_2 - k_1)\,\alpha", font_size=38, color=ORANGE_),
            MathTex(r"M_\text{fins} = \tfrac12\rho u^2\, nS\,a\, x_f\,\alpha", font_size=38, color=AQUA_),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.35).to_edge(RIGHT, buff=0.9).shift(UP * 1.1)
        self.play(Write(eqs[0]))
        k = note(rf"Munk moment: Lamb's added-mass coefficients again, $k_1 = {D['k1']:.2f}$, $k_2 = {D['k2']:.2f}$ (Episode 1)", 28).next_to(eqs, DOWN, buff=1.25).align_to(eqs, RIGHT)
        self.play(FadeIn(k))
        self.play(Write(eqs[1]))
        self.play(FadeOut(k))
        # per radian of angle of attack
        ax_top = -0.15
        scale = 5.0 / D["munk"]
        bars = VGroup()
        for i, (name, val, col) in enumerate([(r"hull, turns it away", D["munk"], ORANGE_), (r"fins, pull it back", D["finM"], AQUA_)]):
            y = ax_top - 0.75 * i
            b = Rectangle(width=val * scale, height=0.42, color=col, fill_color=col, fill_opacity=0.85, stroke_width=0).move_to([-5.9 + val * scale / 2, y, 0])
            lab = Tex(rf"{name}: {val:.0f} N\,m per rad", font_size=29).next_to(b, RIGHT, buff=0.2)
            bars.add(VGroup(b, lab))
        self.play(*[GrowFromEdge(b[0], LEFT) for b in bars], *[FadeIn(b[1]) for b in bars], run_time=1.2)
        verdict = VGroup(
            Tex(r"the same angle also pushes the hull sideways: that is the help $g_t$ in Part 1", font_size=30, color=BLUE_),
            Tex(rf"ideal-flow theory: the hull wins by about {D['munk'] / D['finM']:.0f} times: let go and it veers off", font_size=31, color=YELLOW),
            Tex(r"real flow separates at the tail and weakens this, so the truth is in between", font_size=28, color=GREY_),
            Tex(r"pool test: centre the rudder, let go, and watch whether the sub wanders", font_size=28, color=GREY_),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_edge(DOWN, buff=0.55).to_edge(LEFT, buff=0.8)
        for v in verdict[1:]:
            self.play(FadeIn(v, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(2)
        self.play(FadeIn(verdict[0], shift=RIGHT * 0.2))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5S4Coupling(Scene):
    def construct(self):
        chapter(self, "Part 4", r"Coupling: a heeled rudder is a hydroplane")
        phi = ValueTracker(0)
        c0 = np.array([-3.4, 0.3, 0])

        def front():
            hull = Ellipse(width=0.67 * 5, height=0.50 * 5, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).move_to(c0)
            rt = Line(c0 + UP * 1.25, c0 + UP * 2.2, color=ORANGE_, stroke_width=9)
            rb = Line(c0 + DOWN * 1.25, c0 + DOWN * 2.2, color=ORANGE_, stroke_width=9)
            return VGroup(hull, rt, rb).rotate(-phi.get_value() * DEGREES, about_point=c0)

        sec = always_redraw(front)
        self.play(FadeIn(sec))
        cap0 = note(r"seen from behind: two rudders, one up, one down", 28).next_to(c0 + DOWN * 2.4, DOWN, buff=0.2)
        self.play(FadeIn(cap0))
        F = D["Lr"]                                             # both rudders at full deflection, from Part 1
        sc = 2.2 / F

        def forces():
            p = phi.get_value() * DEGREES
            o = c0 + np.array([np.sin(p), np.cos(p), 0]) * 1.7  # on the upper rudder
            dvec = np.array([np.cos(p), -np.sin(p), 0])         # rudder force, square to the rudder
            main = Arrow(o, o + dvec * F * sc, buff=0, color=BLUE_, stroke_width=6, max_tip_length_to_length_ratio=0.12)
            h = DashedLine(o, o + RIGHT * F * sc * np.cos(p), color=GREY_, stroke_width=3)
            v = Arrow(o + RIGHT * F * sc * np.cos(p), o + dvec * F * sc, buff=0, color=RED_, stroke_width=5, max_tip_length_to_length_ratio=0.25) if phi.get_value() > 1 else VGroup()
            return VGroup(main, h, v)

        fv = always_redraw(forces)
        self.play(FadeIn(fv))
        eqs = VGroup(MathTex(r"F = \tfrac12\rho u^2\, nS\, C_L = " + f"{F:.0f}" + r"\ \text{N}", font_size=36, color=BLUE_),
                     MathTex(r"F_\text{vertical} = F\,\sin\varphi", font_size=36, color=RED_)).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        eqs.shift([0.2 - eqs.get_left()[0], 1.9 - eqs.get_center()[1], 0])
        self.play(Write(eqs[0]))
        note1 = note(rf"both rudders at {D['delta']}$^\circ$, at cruise (Part 1)", 28).next_to(eqs[0], DOWN, buff=0.15).align_to(eqs[0], LEFT)
        self.play(FadeIn(note1))
        self.play(FadeOut(note1), Write(eqs[1]))
        lab = VGroup(Tex(r"heel", font_size=31, color=GREY_), DecimalNumber(0, num_decimal_places=0, font_size=36), Tex(r"$^\circ$", font_size=36))
        fz = VGroup(Tex(r"pushes up or down", font_size=31, color=GREY_), DecimalNumber(0, num_decimal_places=0, font_size=36, color=RED_), Tex(r"N", font_size=36, color=RED_))
        kg = VGroup(Tex(r"same as a trim error of", font_size=31, color=GREY_), DecimalNumber(0, num_decimal_places=1, font_size=36, color=RED_), Tex(r"kg", font_size=36, color=RED_))
        rows = VGroup(lab, fz, kg)
        for r in rows:
            r.arrange(RIGHT, buff=0.25)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(eqs, DOWN, buff=0.7).align_to(eqs, LEFT)
        col = max(r[0].get_right()[0] for r in rows) + 0.3
        for r in rows:
            r[1].align_to([col, 0, 0], LEFT)
            if r is lab:
                r[2].add_updater(lambda m, r=r: m.next_to(r[1], RIGHT, buff=0.04, aligned_edge=UP))
            else:
                r[2].add_updater(lambda m, r=r: glue(m, r[1]))
        lab[1].add_updater(lambda m: m.set_value(phi.get_value()))
        fz[1].add_updater(lambda m: m.set_value(F * np.sin(phi.get_value() * DEGREES)))
        kg[1].add_updater(lambda m: m.set_value(F * np.sin(phi.get_value() * DEGREES) / G))
        self.play(FadeIn(rows))
        case = lambda t, c: Tex(t, font_size=29, color=c).next_to(rows, DOWN, buff=0.4).align_to(rows, LEFT)
        self.play(phi.animate.set_value(D["phiOld"]), run_time=2.5)
        t1 = case(r"if $\overline{BG}$ were 5 mm (our first estimate)", RED_)
        self.play(FadeIn(t1))
        self.wait(2)
        self.play(phi.animate.set_value(D["phi"]), FadeOut(t1), run_time=2)
        t2 = case(rf"trim ledger today: $\overline{{BG}} = {D['BG'] * 1000:.0f}$ mm", YELLOW)
        self.play(FadeIn(t2))
        self.wait(2)
        self.play(phi.animate.set_value(D["phiFix"]), FadeOut(t2), run_time=1.5)
        t3 = case(r"Episode 3 target: $\overline{BG} = 33$ mm", AQUA_)
        self.play(FadeIn(t3))
        self.wait(1.5)
        msg = note(r"one turn pushes the sub up, the next one down: the planes must cancel it every time", 30, WHITE).to_edge(DOWN, buff=0.45).to_edge(LEFT, buff=0.6)
        self.play(FadeOut(cap0), FadeIn(msg))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5S5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        items = VGroup(
            Tex(rf"Rudders: the tightest turn is set by fin size, not speed ({D['Rmin']:.0f} to {D['Rmin1']:.0f} m, measure it)", font_size=31),
            Tex(rf"Hydroplanes: 1 kg off trim needs {D['kg1']:.1f}$^\circ$, and stalls below {D['vMin1']:.1f} m/s", font_size=31),
            Tex(r"Hull: it wants to turn sideways; check in the pool whether the fins win", font_size=31),
            Tex(r"Coupling: roll turns the rudders into hydroplanes, so keep the sub upright", font_size=31),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.42).shift(DOWN * 0.1)
        dots = VGroup(*[Dot(radius=0.06, color=c).next_to(it, LEFT, buff=0.3) for it, c in zip(items, [BLUE_, AQUA_, ORANGE_, YELLOW])])
        for it, dt in zip(items, dots):
            self.play(FadeIn(dt), FadeIn(it, shift=RIGHT * 0.2), run_time=0.8)
        self.wait(2.5)
        self.play(FadeOut(VGroup(items, dots)))
        s = Tex(r"Simple, right?", font_size=60)
        self.play(Write(s))
        self.wait(1.5)
        self.play(FadeOut(s))
        self.play(*[FadeOut(m) for m in self.mobjects])
