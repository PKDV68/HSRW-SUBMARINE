"""Isurus performance simulator: the maths, animated (Manim CE 0.19).
Every number and curve comes from data.json, exported from sim/engine.js."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *

D = json.load(open(f"{HERE}/data.json"))
P, C, R = D["p"], D["c"], D["r"]

BLUE_ = ManimColor("#338ced")   # thrust
ORANGE_ = ManimColor("#e76624")  # resistance
AQUA_ = ManimColor("#00a888")   # mass / water
GREY_ = ManimColor("#8a8a8a")
config.background_color = "#000000"


def chapter(scene, num, title):
    n = Tex(rf"Chapter {num}", font_size=50, color=GREY_)
    t = Tex(title, font_size=58)
    g = VGroup(n, t).arrange(DOWN, buff=0.3)
    scene.play(FadeIn(n, shift=UP * 0.2), Write(t), run_time=1.2)
    scene.wait(0.6)
    scene.play(g.animate.scale(0.55).to_corner(UL, buff=0.35), run_time=0.8)
    return g


def note(text, size=31):
    return Tex(text, font_size=size, color=GREY_)


def fmt(x, d=1):
    return f"{x:.{d}f}"


# ---------------------------------------------------------------- 0
class S0Intro(Scene):
    def construct(self):
        t = Tex(r"How the \textbf{Isurus} simulator works", font_size=60)
        s = Tex(r"HSRW Submarine Team \quad$\cdot$\quad STT 2027", font_size=32, color=GREY_).next_to(t, DOWN)
        self.play(Write(t), run_time=1.5)
        self.play(FadeIn(s, shift=UP * 0.2))
        self.wait(1)
        self.play(FadeOut(VGroup(t, s), shift=UP * 0.5))

        img = ImageMobject(f"{HERE}/img/render.png").scale_to_fit_width(10.5).shift(UP * 0.4)
        self.play(FadeIn(img, shift=LEFT * 0.6), run_time=1.5)
        ya = img.get_bottom()[1] - 0.2
        Ta = Arrow([img.get_left()[0] + 0.3, ya, 0], [img.get_left()[0] + 2.6, ya, 0], buff=0, color=BLUE_, stroke_width=7)
        Ra = Arrow([img.get_right()[0] - 0.3, ya, 0], [img.get_right()[0] - 2.6, ya, 0], buff=0, color=ORANGE_, stroke_width=7)
        Tl = Tex(r"thrust $T$", color=BLUE_, font_size=36).next_to(Ta, DOWN, buff=0.15)
        Rl = Tex(r"resistance $R$", color=ORANGE_, font_size=36).next_to(Ra, DOWN, buff=0.15)
        Ml = Tex(r"mass $m_\text{eff}$", color=AQUA_, font_size=36).next_to(img, UP, buff=0.1)
        self.play(GrowArrow(Ta), FadeIn(Tl))
        self.play(GrowArrow(Ra), FadeIn(Rl))
        self.play(FadeIn(Ml))
        self.wait(1.2)
        self.play(FadeOut(Group(img, Ta, Ra, Tl, Rl, Ml), shift=UP * 0.4), run_time=0.9)

        eq = MathTex(r"m_\text{eff}", r"\,\frac{dv}{dt}", r"=", r"T(v,t)", r"-", r"R(v)", font_size=96)
        eq[0].set_color(AQUA_); eq[3].set_color(BLUE_); eq[5].set_color(ORANGE_)
        self.play(Write(eq), run_time=2)
        self.wait(0.5)
        b0 = Brace(eq[0], DOWN, color=AQUA_); l0 = Tex(r"mass to\\accelerate", font_size=30, color=AQUA_).next_to(b0, DOWN)
        b3 = Brace(eq[3], DOWN, color=BLUE_); l3 = Tex(r"thrust from\\pilot + propeller", font_size=30, color=BLUE_).next_to(b3, DOWN)
        b5 = Brace(eq[5], DOWN, color=ORANGE_); l5 = Tex(r"resistance of\\the sub", font_size=30, color=ORANGE_).next_to(b5, DOWN)
        for b, l in ((b0, l0), (b3, l3), (b5, l5)):
            self.play(GrowFromCenter(b), FadeIn(l, shift=UP * 0.2), run_time=0.8)
            self.wait(0.4)
        self.wait(1)
        n = note(r"Newton's second law along the path, integrated with RK4 every $\Delta t = 0.1$ s").to_edge(DOWN, buff=0.6)
        self.play(FadeIn(n))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 1
class S1Resistance(Scene):
    def construct(self):
        chapter(self, "1", r"Resistance $R(v)$")
        eq = MathTex(r"R", r"=", r"\tfrac12\rho v^2", r"\Big[\,", r"S_w C_f (1+k)", r"+", r"\textstyle\sum_\text{fins} 2S\,C_f(1{+}k)",
                     r"+", r"C_{d}A_\text{holes}", r"+", r"(C_dA)_\text{hub}", r"+", r"\Delta C_d\,A_f", r"\Big]", font_size=37)
        eq[0].set_color(ORANGE_)
        eq.shift(UP * 2.2)
        self.play(Write(eq), run_time=2.5)
        self.wait(1)

        # friction line
        box = SurroundingRectangle(eq[4], color=ORANGE_, buff=0.08)
        self.play(Create(box))
        cf = MathTex(r"C_f = \frac{0.075}{(\log_{10} Re - 2)^2}", r"\qquad Re = \frac{vL}{\nu}", font_size=42).next_to(eq, DOWN, buff=0.5).to_edge(LEFT, buff=0.8)
        lab = note(r"ITTC-1957 friction line", 29).next_to(cf, DOWN, aligned_edge=LEFT)
        self.play(Write(cf), FadeIn(lab))
        ax = Axes(x_range=[5, 8, 1], y_range=[0, 0.008, 0.002], x_length=4.4, y_length=2.6,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22},
                  y_axis_config={"decimal_number_config": {"num_decimal_places": 3}}).to_corner(DR, buff=0.5).shift(UP * 0.45 + LEFT * 0.2)
        ax.add_coordinates()
        xl = MathTex(r"\log_{10} Re", font_size=28, color=GREY_).next_to(ax.x_axis, UP, buff=0.12).align_to(ax, RIGHT)
        yl = MathTex(r"C_f", font_size=28, color=GREY_).next_to(ax.y_axis, UP, buff=0.1)
        curve = ax.plot_line_graph([q[0] for q in D["cf"]], [q[1] for q in D["cf"]], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        self.play(Create(ax), FadeIn(xl, yl))
        self.play(Create(curve), run_time=1.5)
        lre = np.log10(D["ReSus"]); cfv = 0.075 / (lre - 2) ** 2
        dot = Dot(ax.c2p(lre, cfv), color=WHITE, radius=0.07)
        dl = Tex(rf"Isurus at {fmt(R['vSus'],2)} m/s\\$Re={D['ReSus']/1e6:.2f}\cdot10^6$, $C_f={cfv:.4f}$", font_size=27).next_to(ax.c2p(6.3, 0.0062), RIGHT, buff=0)
        if dl.get_right()[0] > config.frame_x_radius - 0.3:  # keep the readout inside the frame
            dl.shift(LEFT * (dl.get_right()[0] - config.frame_x_radius + 0.3))
        self.play(FadeIn(dot, scale=2), FadeIn(dl))
        self.wait(1.5)

        ff = MathTex(r"1+k = 1 + 1.5\left(\tfrac{D}{L}\right)^{1.5} + 7\left(\tfrac{D}{L}\right)^{3}", rf"= {C['ffHull']:.3f}", font_size=34).next_to(lab, DOWN, buff=0.5, aligned_edge=LEFT)
        fl = note(r"Hoerner form factor, body of revolution, $D=\sqrt{WH}$", 29).next_to(ff, DOWN, aligned_edge=LEFT)
        self.play(Write(ff), FadeIn(fl))
        self.wait(2)
        self.play(*[FadeOut(m) for m in (cf, lab, ax, xl, yl, curve, dot, dl, ff, fl, box)])

        # breakdown at cruise
        d = R["drag"]
        items = [("Hull friction + form", d["hull"]), ("Flooded-hull allowance", d["allow"]), ("Top-hat tail hub", d["hub"]), ("Flood holes", d["holes"]), ("Fins", d["fins"])]
        head = Tex(rf"At cruise, {fmt(R['vSus'],2)} m/s: $R = {fmt(d['total'])}$ N", font_size=38).next_to(eq, DOWN, buff=0.6)
        self.play(Write(head))
        rows = VGroup()
        mx = max(v for _, v in items)
        for i, (name, v) in enumerate(items):
            t = Tex(name, font_size=30).set_x(-3.3, ).align_to(LEFT * 6.3, LEFT)
            bar = Rectangle(width=max(0.05, 4.8 * v / mx), height=0.32, fill_color=ORANGE_, fill_opacity=1, stroke_width=0)
            val = Tex(rf"{fmt(v)} N \; ({100*v/d['total']:.0f}\,\%)", font_size=28)
            row = VGroup(t, bar, val)
            rows.add(row)
        rows.arrange(DOWN, buff=0.28, aligned_edge=LEFT).next_to(head, DOWN, buff=0.5).to_edge(LEFT, buff=0.8)
        for row in rows:
            row[1].next_to(LEFT * 1.6 + UP * row[0].get_y(), RIGHT, buff=0).set_y(row[0].get_y())
            row[2].next_to(row[1], RIGHT, buff=0.2)
        for row in rows:
            self.play(FadeIn(row[0]), GrowFromEdge(row[1], LEFT), FadeIn(row[2]), run_time=0.6)
        hl = SurroundingRectangle(rows[1], color=YELLOW, buff=0.1)
        tip = note(r"Half the drag is the guess $\Delta C_d$: fit it with one timed pool run.", 28).to_edge(DOWN, buff=0.55)
        self.play(Create(hl), FadeIn(tip))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 2
class S2Mass(Scene):
    def construct(self):
        chapter(self, "2", r"A flooded sub is heavy")
        WS = 8.0
        sk = ImageMobject(f"{HERE}/img/sketch.png").scale_to_fit_width(WS).move_to(UP * 1.2 + RIGHT * 0.6)
        water = ImageMobject(f"{HERE}/img/sketch_water.png").scale_to_fit_width(WS).move_to(sk)
        hs = WS / 1600  # units per sketch pixel; hull spans x 95-1515, y 100-400 of 1600 x 629
        hull = Ellipse(width=1420 * hs, height=300 * hs).move_to(sk.get_center() + np.array([(805 - 800) * hs, (314.5 - 250) * hs, 0]))
        self.play(FadeIn(sk), run_time=1.5)
        lab = Tex(r"free-flooding: the water inside moves with the sub", font_size=32, color=AQUA_).next_to(hull, DOWN, buff=0.45)
        self.play(FadeIn(water), FadeIn(lab), run_time=2)
        self.bring_to_front(sk)
        out = Ellipse(width=hull.width + 0.9, height=hull.height + 0.55, color=AQUA_, stroke_width=2).move_to(hull)
        out.set_stroke(opacity=0.6)
        self.play(Create(DashedVMobject(out, num_dashes=60)))
        self.wait(1)

        eq = MathTex(r"m_\text{eff}", r"=", r"m_\text{dry}", r"+", r"f\,(\rho V_\text{env} - m_\text{dry})", r"+", r"k_1 \rho V_\text{env}", font_size=46).shift(DOWN * 1.0)
        eq[0].set_color(AQUA_)
        self.play(Write(eq), run_time=2)
        vals = [P["mDry"], C["mInt"], C["mA1"]]
        names = [r"sub + pilot", r"flood water ($f=0.9$)", r"added mass"]
        braces = VGroup()
        for part, v, nm in zip((eq[2], eq[4], eq[6]), vals, names):
            b = Brace(part, DOWN, color=GREY_)
            t = Tex(rf"{v:.0f} kg\\[-2pt]\footnotesize {nm}", font_size=28).next_to(b, DOWN, buff=0.1)
            braces.add(VGroup(b, t))
        for b in braces:
            self.play(GrowFromCenter(b[0]), FadeIn(b[1]), run_time=0.7)
        tot = MathTex(rf"m_\text{{eff}} = {C['mLong']:.0f}\ \text{{kg}}", font_size=56, color=AQUA_).to_edge(DOWN, buff=0.5)
        self.play(TransformFromCopy(eq[0], tot))
        self.wait(1.5)
        self.play(FadeOut(braces), FadeOut(tot), FadeOut(eq))

        k1 = MathTex(r"k_1 = \frac{\alpha_0}{2-\alpha_0},\quad \alpha_0 = \frac{2(1-e^2)}{e^3}\left(\tfrac12\ln\frac{1+e}{1-e} - e\right)", font_size=40).shift(DOWN * 0.8)
        k1n = note(rf"Lamb's added-mass coefficient for a prolate spheroid: $k_1 = {C['k1']:.3f}$ (surge), $k_2 = {C['k2']:.3f}$ (sway)", 28).next_to(k1, DOWN, buff=0.3)
        bis = Tex(r"Bishop prize: predict this added mass before the acceleration run", font_size=30, color=YELLOW).to_edge(DOWN, buff=0.5)
        self.play(Write(k1), FadeIn(k1n))
        self.play(FadeIn(bis, shift=UP * 0.2))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 3
class S3Propeller(Scene):
    def construct(self):
        chapter(self, "3", r"The propeller")
        eqs = MathTex(r"T = (1-t_d)\,K_T\,\rho n^2 D^4", r"\quad Q = K_Q\,\rho n^2 D^5", r"\quad J = \frac{v(1-w)}{nD}", font_size=40).to_edge(UP, buff=1.2)
        eqs[0].set_color(BLUE_)
        self.play(Write(eqs), run_time=2)
        lin = MathTex(r"K_T = K_{T0}\left(1-\tfrac{J}{J_0}\right)", r"\qquad K_Q = K_{Q0}\left(1-\tfrac{J}{1.12J_0}\right)", font_size=36).next_to(eqs, DOWN, buff=0.35)
        ln = note(r"linear fit to the Wageningen B3-50 series, scaled by pitch ratio $P/D$", 29).next_to(lin, DOWN, buff=0.15)
        self.play(Write(lin), FadeIn(ln))
        ax = Axes(x_range=[0, 1.2, 0.2], y_range=[0, 0.8, 0.2], x_length=7.5, y_length=3.4,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(DOWN, buff=0.7).shift(LEFT * 1.2)
        ax.add_coordinates()
        xl = MathTex("J", font_size=28, color=GREY_).next_to(ax.x_axis, RIGHT, buff=0.15)
        J = [q[0] for q in D["prop"]]
        kt = ax.plot_line_graph(J, [max(0, q[1]) for q in D["prop"]], add_vertex_dots=False, line_color=BLUE_, stroke_width=3)
        kq = ax.plot_line_graph(J, [max(0, q[2]) for q in D["prop"]], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        pe = [(q[0], q[3]) for q in D["prop"] if q[3] is not None and 0 <= q[3] <= 1]
        et = ax.plot_line_graph([a for a, _ in pe], [b for _, b in pe], add_vertex_dots=False, line_color=AQUA_, stroke_width=3)
        leg = VGroup(MathTex("K_T", color=BLUE_, font_size=30), MathTex("10K_Q", color=ORANGE_, font_size=30), MathTex(r"\eta_0 = \frac{J K_T}{2\pi K_Q}", color=AQUA_, font_size=30)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(ax, RIGHT, buff=0.5)
        td = Tex(rf"$t_d = {P['thrDed']:.2f}$: thrust lost\\to suction on the tail", font_size=27, color=GREY_).next_to(leg, DOWN, buff=0.3).align_to(leg, LEFT)
        if td.get_right()[0] > config.frame_x_radius - 0.3:
            td.shift(LEFT * (td.get_right()[0] - config.frame_x_radius + 0.3))
        self.play(Create(ax), FadeIn(xl))
        self.play(Create(kt), FadeIn(leg[0]), FadeIn(td), run_time=1)
        self.play(Create(kq), FadeIn(leg[1]), run_time=1)
        self.play(Create(et), FadeIn(leg[2]), run_time=1.2)
        Jop, eop = R["op"]["J"], R["op"]["eta0"]
        vl = DashedLine(ax.c2p(Jop, 0), ax.c2p(Jop, 0.8), color=WHITE, stroke_width=2)
        d = Dot(ax.c2p(Jop, eop), color=WHITE)
        dl = Tex(rf"cruise: $J={Jop:.2f}$, $\eta_0={eop:.2f}$", font_size=28).next_to(ax.c2p(Jop, 0.8), RIGHT, buff=0.12)
        self.play(Create(vl), FadeIn(d, scale=2), FadeIn(dl))
        self.wait(1)
        bl = Dot(ax.c2p(0, D["c"]["KT0"]), color=BLUE_, radius=0.09)
        blt = Tex(rf"$J=0$: bollard pull, {R['boll']:.0f} N", font_size=28, color=BLUE_).next_to(ax.c2p(0.02, 0.74), RIGHT, buff=0)
        arrow = Arrow(blt.get_bottom() + LEFT * 0.6, bl.get_center() + UP * 0.05, buff=0.1, color=BLUE_, stroke_width=3, max_tip_length_to_length_ratio=0.15)
        blt = VGroup(blt, arrow)
        self.play(FadeIn(bl, scale=2), FadeIn(blt))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 4
class S4Pilot(Scene):
    def construct(self):
        chapter(self, "4", r"The pilot")
        f1 = MathTex(r"P_\text{max}(t) = P_s + (P_p - P_s)\,e^{-t/\tau}", font_size=40).to_corner(UL, buff=0.6).shift(DOWN * 1.1)
        self.play(Write(f1))
        ax = Axes(x_range=[0, 60, 10], y_range=[0, 400, 100], x_length=5.6, y_length=2.3,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).next_to(f1, DOWN, buff=0.75).align_to(f1, LEFT).shift(RIGHT * 0.45)
        ax.add_coordinates()
        xl = Tex(r"time (s)", font_size=27, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = Tex(r"W", font_size=27, color=GREY_).next_to(ax.y_axis, UP, buff=0.1)
        fade = ax.plot_line_graph([q[0] for q in D["fade"]], [q[1] for q in D["fade"]], add_vertex_dots=False, line_color=BLUE_, stroke_width=3)
        self.play(Create(ax), FadeIn(xl, yl))
        self.play(Create(fade), run_time=2)
        lb = Tex(rf"{P['Ppeak']} W $\to$ {P['Psus']} W, $\tau = {P['tau']}$ s", font_size=28).next_to(ax, UP, buff=0.05).align_to(ax, RIGHT)
        self.play(FadeIn(lb))

        f2 = MathTex(r"P(c,t) = 4x(1-x)\,P_\text{max}(t),\quad x = \frac{c}{2c_\text{opt}}", font_size=38).to_corner(UR, buff=0.6).shift(DOWN * 1.1)
        self.play(Write(f2))
        ax2 = Axes(x_range=[0, 120, 20], y_range=[0, 1.1, 0.5], x_length=5.2, y_length=2.3,
                   axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).next_to(f2, DOWN, buff=0.45).align_to(f2, RIGHT)
        ax2.add_coordinates()
        xl2 = Tex(r"cadence (rpm)", font_size=27, color=GREY_).next_to(ax2.x_axis, DOWN, buff=0.35).align_to(ax2, RIGHT)
        cad = ax2.plot_line_graph([q[0] for q in D["cad"]], [q[1] for q in D["cad"]], add_vertex_dots=False, line_color=AQUA_, stroke_width=3)
        self.play(Create(ax2), FadeIn(xl2))
        self.play(Create(cad), run_time=1.5)
        c0 = R["op"]["cr"] * 60; x = c0 / 120
        d = Dot(ax2.c2p(c0, 4 * x * (1 - x)), color=WHITE)
        dt = Tex(rf"{c0:.0f} rpm at cruise", font_size=27).next_to(d, UP, buff=0.15)
        self.play(FadeIn(d, scale=2), FadeIn(dt))
        self.wait(1)
        bal = MathTex(r"\eta_d\,P(c,t)", r"=", r"2\pi n\,Q(n,v)", r"\qquad n = G\,c", font_size=44).to_edge(DOWN, buff=0.3)
        bal[0].set_color(BLUE_); bal[2].set_color(ORANGE_)
        bn = note(r"the cadence settles where the pilot's power meets what the propeller absorbs", 29).next_to(bal, UP, buff=0.12)
        self.play(Write(bal), FadeIn(bn))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 5
class S5Race(Scene):
    def construct(self):
        chapter(self, "5", r"Putting it together")
        ax = Axes(x_range=[0, 2.4, 0.5], y_range=[0, 160, 50], x_length=6.0, y_length=3.6,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(LEFT, buff=0.9).shift(DOWN * 0.3)
        ax.add_coordinates()
        xl = Tex(r"speed (m/s)", font_size=27, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = Tex(r"N", font_size=27, color=GREY_).next_to(ax.y_axis, UP, buff=0.1)
        cv = [q for q in D["curves"] if q["v"] <= 2.4]
        v = [q["v"] for q in cv]
        tp = ax.plot_line_graph(v, [q["tPeak"] for q in cv], add_vertex_dots=False, line_color=BLUE_, stroke_width=3)
        ts = ax.plot_line_graph(v, [q["tSus"] for q in cv], add_vertex_dots=False, line_color=AQUA_, stroke_width=3)
        rr = ax.plot_line_graph(v, [min(160, q["drag"]) for q in cv], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        self.play(Create(ax), FadeIn(xl, yl))
        self.play(Create(rr), run_time=1)
        self.play(Create(tp), Create(ts), run_time=1.2)
        # direct labels at the line ends (no legend to decode)
        vend = cv[-1]
        leg = VGroup(Tex(rf"$T$, {P['Ppeak']} W", color=BLUE_, font_size=28).next_to(ax.c2p(vend["v"], vend["tPeak"]), RIGHT, buff=0.12),
                     Tex(rf"$T$, {P['Psus']} W", color=AQUA_, font_size=28).next_to(ax.c2p(vend["v"], vend["tSus"]), RIGHT, buff=0.12),
                     Tex(r"$R$, drag", color=ORANGE_, font_size=28).next_to(ax.c2p(vend["v"], min(160, vend["drag"])), RIGHT, buff=0.12))
        self.play(FadeIn(leg))
        d = Dot(ax.c2p(R["vSus"], R["drag"]["total"]), color=WHITE)
        dt = MathTex(rf"T = R \Rightarrow v = {R['vSus']:.2f}\ \text{{m/s}}", font_size=30).next_to(ax.c2p(1.62, 25), RIGHT, buff=0)
        dt.add_background_rectangle(opacity=0.85, buff=0.08)
        self.play(FadeIn(d, scale=2), Write(dt))
        self.wait(1)

        # race on the right
        eq = MathTex(r"\frac{dv}{dt} = \frac{T - R}{m_\text{eff}}", font_size=44).move_to([4.0, 1.9, 0])
        self.play(Write(eq))
        tr = D["accTrace"]; T = R["acc"]
        track = Line(LEFT * 2.3, RIGHT * 2.3, color=GREY_).next_to(eq, DOWN, buff=1.1).set_x(4.0)
        ticks = VGroup(*[Line(UP * 0.1, DOWN * 0.1, color=GREY_).move_to(track.point_from_proportion(k / 5)) for k in range(6)])
        tl = VGroup(Tex("0 m", font_size=28, color=GREY_).next_to(track, DOWN, aligned_edge=LEFT), Tex("50 m", font_size=28, color=GREY_).next_to(track, DOWN, aligned_edge=RIGHT))
        self.play(Create(track), FadeIn(ticks, tl))
        t = ValueTracker(0)
        def state():
            tt = t.get_value()
            for a, b in zip(tr, tr[1:]):
                if b[0] >= tt:
                    f = (tt - a[0]) / max(1e-9, b[0] - a[0])
                    return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
            return tr[-1][1], tr[-1][2]
        sub = always_redraw(lambda: Ellipse(width=0.6, height=0.18, fill_color=BLUE_, fill_opacity=1, stroke_width=0).move_to(track.point_from_proportion(max(0, min(1, state()[0] / P["accDist"]))) + UP * 0.25))
        clock = always_redraw(lambda: MathTex(rf"t = {t.get_value():.1f}\ \text{{s}}\quad v = {state()[1]:.2f}\ \text{{m/s}}", font_size=34).next_to(track, DOWN, buff=0.8).set_x(4.0))
        self.add(sub, clock)
        self.play(t.animate.set_value(T), run_time=6, rate_func=linear)
        res = VGroup(Tex(rf"50 m: {R['acc']:.1f} s", font_size=36), Tex(rf"200 m: {R['spr']:.1f} s", font_size=36), Tex(rf"bollard pull: {R['boll']:.0f} N", font_size=36)).arrange(DOWN, aligned_edge=LEFT).next_to(clock, DOWN, buff=0.4)
        self.play(FadeIn(res, shift=UP * 0.2))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 6
class S6Slalom(Scene):
    def construct(self):
        chapter(self, "6", r"The slalom")
        s, A, n = P["poleGap"], R["A"], P["poles"]
        ex = 6.5  # lateral exaggeration
        sx = 11.0 / ((n - 1) * s + s)
        x0 = -5.5 + sx * s / 2
        poles = VGroup(*[Dot([x0 + sx * s * i, 1.7, 0], color=WHITE, radius=0.07) for i in range(n)])
        self.play(LaggedStart(*[FadeIn(p, scale=2) for p in poles], lag_ratio=0.06))
        path = ParametricFunction(lambda x: np.array([x0 + sx * x, 1.7 + ex * sx * A * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2], color=BLUE_, stroke_width=3)
        self.play(Create(path), run_time=3)
        eq = MathTex(r"y = A\cos\frac{\pi x}{s}", r"\qquad A = c + \tfrac{W}{2}", r"\qquad \kappa_\text{max} = A\left(\frac{\pi}{s}\right)^2", font_size=38).shift(UP * 0.1)
        self.play(Write(eq), run_time=2)
        rreq = MathTex(rf"R_\text{{needed}} = \frac{{1}}{{\kappa_\text{{max}}}} = {R['Rreq']:.1f}\ \text{{m}}", font_size=38).next_to(eq, DOWN, buff=0.45).shift(LEFT * 3)
        rmin = MathTex(r"R_\text{min} = \frac{2\,m_\text{eff}}{\rho\, g_t\, n_r\, S\, C_L}", rf"= {C['Rmin']:.1f}\ \text{{m}}", font_size=38).next_to(rreq, RIGHT, buff=0.8)
        G1 = D["g1"]   # the same slalom if the hull adds nothing to the rudders
        self.play(Write(rreq))
        self.play(Write(rmin))
        gt = note(r"$g_t$: how much the hull helps its rudders (2 is a guess, 1 is no help)", 28).next_to(VGroup(rreq, rmin), DOWN, buff=0.3).set_x(0)
        self.play(FadeIn(gt))
        v1 = Tex(rf"$g_t = 2$: {C['Rmin']:.1f} m $<$ {R['Rreq']:.1f} m, full {R['clear']:.2f} m clearance", font_size=30, color=BLUE_).next_to(gt, DOWN, buff=0.25)
        self.play(FadeIn(v1))
        self.wait(1.5)
        v2 = Tex(rf"$g_t = 1$: {G1['Rmin']:.1f} m $>$ {R['Rreq']:.1f} m, the path flattens to {G1['clear']:.2f} m clearance", font_size=30, color=YELLOW).next_to(v1, DOWN, buff=0.18)
        flat = ParametricFunction(lambda x: np.array([x0 + sx * x, 1.7 + ex * sx * G1["Ause"] * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2], color=YELLOW, stroke_width=3)
        self.play(Transform(path, flat), FadeIn(v2), run_time=1.5)
        self.wait(2)
        di = MathTex(r"D_i = \frac{F^2}{q\,\pi b^2},\quad F = m_\text{eff} v^2 \kappa", font_size=34).to_edge(DOWN, buff=0.35).shift(RIGHT * 1.2)
        din = note(r"turning costs induced drag:", 29).next_to(di, LEFT, buff=0.3)
        self.play(FadeOut(gt, v1, v2), run_time=0.6)
        fit = Tex(r"so the slalom hangs on one guess: measure a turning circle", font_size=32, color=YELLOW).move_to([0, -2.0, 0])
        self.play(FadeIn(fit))
        self.play(FadeIn(di), FadeIn(din))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


# ---------------------------------------------------------------- 7
class S7Air(Scene):
    def construct(self):
        chapter(self, "7", r"Air for every run")
        a = MathTex(r"\dot V_\text{air} = \left(\dot V_0 + k\,P\right)\left(1 + \frac{d}{10}\right)", font_size=48).shift(UP * 1.4)
        b = MathTex(r"V_\text{usable} = V_\text{cyl}\,(p_\text{fill} - p_\text{res})", rf"= 3 \times (200-50) = {R['air']['usable']:.0f}\ \text{{L}}", font_size=40).next_to(a, DOWN, buff=0.6)
        self.play(Write(a), run_time=1.5)
        self.play(Write(b), run_time=1.5)
        worst = max(R["air"]["perRun"])
        bar_bg = Rectangle(width=8, height=0.4, stroke_color=GREY_, stroke_width=1.5).next_to(b, DOWN, buff=0.9)
        bar = Rectangle(width=8 * worst / R["air"]["usable"], height=0.4, fill_color=AQUA_, fill_opacity=1, stroke_width=0).align_to(bar_bg, LEFT).set_y(bar_bg.get_y())
        bl = Tex(rf"worst run (200 m + 3 min wait): {worst:.0f} L, {100*worst/R['air']['usable']:.0f}\,\% of a fill", font_size=30).next_to(bar_bg, DOWN, buff=0.25)
        self.play(Create(bar_bg)); self.play(GrowFromEdge(bar, LEFT), FadeIn(bl))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])
        end = VGroup(Tex(r"Every formula is live at", font_size=40), Tex(r"\texttt{hsrwsubmarine.de/sim}", font_size=54, color=BLUE_),
                     Tex(r"Calibrate it with pool data and it gets better every test.", font_size=30, color=GREY_)).arrange(DOWN, buff=0.4)
        self.play(FadeIn(end[0]), Write(end[1]))
        self.play(FadeIn(end[2]))
        nx = VGroup(Tex(r"Next: three design decisions", font_size=34, color=GREY_), Tex(r"Created by Pablo De Villota for the HSRW Submarine Team", font_size=26, color=GREY_)).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(nx))
        self.wait(3)
        self.play(FadeOut(end), FadeOut(nx))
