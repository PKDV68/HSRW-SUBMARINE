"""Episode 6 of 8: moments on the hydroplanes."""
from common import *

F = data("data5")
H = X["plane"]

class E6Title(Scene):
    def construct(self):
        episode_title(self, 6, r"how flat fins hold the depth, and why they tilt the sub")


class E6Force(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Flat fins carry the trim error")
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
        stall = DashedLine(ax.c2p(0.3, F["dStall"]), ax.c2p(2.0, F["dStall"]), color=RED_, stroke_width=3)
        stl = Tex(rf"stall, {F['dStall']:.0f}$^\circ$", font_size=27, color=RED_).next_to(ax.c2p(2.0, F["dStall"]), UP, buff=0.1, aligned_edge=RIGHT).shift(LEFT * 0.1)
        self.play(Create(stall), FadeIn(stl))
        cols = {0.5: AQUA_, 1: BLUE_, 2: ORANGE_}
        for pl in F["planes"]:
            pts = [(u, d) for u, d in pl["pts"] if d <= 40]
            gr = ax.plot_line_graph([p[0] for p in pts], [p[1] for p in pts], add_vertex_dots=False, line_color=cols[pl["kg"]], stroke_width=3)
            kg = f"{pl['kg']:g}"
            at = min(pl["pts"], key=lambda p: abs(p[0] - 1.05))  # label sits on the curve at about 1 m/s
            lab = Tex(rf"{kg} kg", font_size=27, color=cols[pl["kg"]]).next_to(ax.c2p(*at), DL if pl["kg"] == 0.5 else UR, buff=0.04)
            self.play(Create(gr), FadeIn(lab), run_time=0.9)
        cru = DashedLine(ax.c2p(F["u"], 0), ax.c2p(F["u"], 40), color=GREY_, stroke_width=2)
        crl = Tex(r"cruise", font_size=27, color=GREY_).next_to(ax.c2p(F["u"], 40), UP, buff=0.08)
        self.play(Create(cru), FadeIn(crl))
        res = VGroup(
            Tex(rf"1 kg off trim, at cruise: {F['kg1']:.1f}$^\circ$", font_size=30),
            Tex(rf"1 kg stalls the planes below {F['vMin1']:.1f} m/s", font_size=30, color=RED_),
            Tex(r"so trim neutral before the start:", font_size=28, color=GREY_),
            Tex(r"off the line, only buoyancy holds depth", font_size=28, color=GREY_),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(ax, RIGHT, buff=0.8).shift(UP * 0.3)
        for r in res:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


def side_view(theta=0.0, delta=0.0, c=(-3.2, 0.7, 0), w=5.0):
    """Hull from the side, nose left. theta > 0: nose down. delta: plane angle, trailing edge down lifts the tail."""
    c = np.array(c); h = w * 0.21
    hull = Ellipse(width=w, height=h, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    root = np.array([0.45 * w, 0, 0])
    plane = Line(root + LEFT * 0.12, root + RIGHT * 0.55, color=ORANGE_, stroke_width=9).rotate(-delta * DEGREES, about_point=root)
    return VGroup(hull, plane).rotate(theta * DEGREES, about_point=ORIGIN).shift(c)


class E6Moment(Scene):
    def construct(self):
        chapter(self, "Part 2", r"But they sit at the tail")
        th, de = ValueTracker(0), ValueTracker(0)
        c = np.array([-3.2, 0.7, 0])
        sub = always_redraw(lambda: side_view(th.get_value(), de.get_value(), c))
        g = Dot(c, color=WHITE, radius=0.06); gl = MathTex("G", font_size=30, color=GREY_).next_to(g, UL, buff=0.08)
        self.play(FadeIn(sub), FadeIn(g, gl))
        self.play(de.animate.set_value(12), run_time=0.8)

        def tail():
            a = th.get_value() * DEGREES
            return c + 2.4 * np.array([np.cos(a), np.sin(a), 0])
        lift = always_redraw(lambda: Arrow(tail() + UP * 0.08, tail() + UP * 1.35, buff=0, color=BLUE_, stroke_width=6))
        ll = always_redraw(lambda: MathTex("L", font_size=34, color=BLUE_).next_to(lift, RIGHT, buff=0.1))
        self.play(GrowArrow(lift), FadeIn(ll))
        lev = DoubleArrow(c + DOWN * 0.95, c + DOWN * 0.95 + RIGHT * 2.4, buff=0, color=GREY_, stroke_width=2, tip_length=0.15)
        levl = MathTex(rf"x_p = {H['xp']:.2f}\ \text{{m}}", font_size=30, color=GREY_).next_to(lev, DOWN, buff=0.08)
        self.play(FadeIn(lev, levl))
        x0 = 3.6
        e1 = MathTex(r"M = L\,x_p", font_size=44, color=YELLOW).move_to([x0, 2.2, 0])
        e2 = Tex(rf"1$^\circ$ of plane at cruise: $L = {H['F1']:.1f}$ N, $M = {H['M1']:.1f}$ N\,m", font_size=30).move_to([x0, 1.45, 0])
        self.play(Write(e1)); self.play(FadeIn(e2))
        self.play(FadeOut(lev, levl)); self.play(th.animate.set_value(15), run_time=1.8)
        n1 = Tex(r"tail up, nose down: the whole sub tilts", font_size=30, color=BLUE_).move_to([-3.2, -1.75, 0])
        self.play(FadeIn(n1)); self.wait(1)
        # weight and buoyancy pull it level again
        e3 = MathTex(r"M_\text{level} = mg\,\overline{BG}\,\sin\theta", font_size=40, color=AQUA_).move_to([x0, 0.6, 0])
        e4 = Tex(rf"at most {H['K']:.0f} N\,m, at any speed", font_size=30, color=AQUA_).next_to(e3, DOWN, buff=0.2)
        self.play(Write(e3)); self.play(FadeIn(e4)); self.wait(0.8)
        e5 = MathTex(r"\sin\theta = \frac{L\,x_p}{mg\,\overline{BG}}", rf"\ \Rightarrow\ \theta = {H['pitch1']:.0f}^\circ\ \text{{per degree of plane}}", font_size=34).move_to([x0, -1.05, 0])
        e5.shift(LEFT * max(0, e5.get_right()[0] - 6.8))
        self.play(Write(e5))
        t1 = np.degrees(np.arcsin(F["kg1"] * H["M1"] / H["K"]))
        n2 = one(rf"so the {F['kg1']:.1f}$^\circ$ of Part 1 first tilt the sub {t1:.0f}$^\circ$, and above {H['dMax']:.0f}$^\circ$ weight and buoyancy cannot hold it", 31, YELLOW).move_to([0, -2.6, 0])
        n3 = note(r"steady balance of these two moments only; what the hull itself adds comes in Episode 7", 27).move_to([0, -3.15, 0])
        self.play(FadeIn(n2)); self.play(FadeIn(n3)); self.wait(3.2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E6Speed(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Lazy when slow, nervous when fast")
        ax = Axes(x_range=[0, 2, 0.5], y_range=[0, 90, 30], x_length=6.6, y_length=3.9, tips=False,
                  axis_config={"color": GREY_, "include_numbers": True, "font_size": 24, "decimal_number_config": {"num_decimal_places": 1}},
                  y_axis_config={"decimal_number_config": {"num_decimal_places": 0}}).move_to([-2.9, -0.35, 0])
        xl = Tex(r"speed $u$ (m/s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"tilt $\theta$ ($^\circ$)", font_size=27, color=GREY_).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        self.play(Create(ax), FadeIn(xl, yl))
        cols = {2: BLUE_, 5: AQUA_, 10: ORANGE_}
        for q in H["curves"]:
            g = VMobject(color=cols[q["d"]], stroke_width=5).set_points_as_corners([ax.c2p(v, t) for v, t in q["pts"]])
            end = q["pts"][-1]
            lab = Tex(rf"{q['d']}$^\circ$ of plane", font_size=27, color=cols[q["d"]])
            lab.next_to(ax.c2p(*end), RIGHT, buff=0.12) if q["d"] == 2 else lab.next_to(ax.c2p(*end), UP, buff=0.1)
            self.play(Create(g), FadeIn(lab), run_time=1.2)
        cr = DashedLine(ax.c2p(H["u"], 0), ax.c2p(H["u"], 84), color=YELLOW, stroke_width=2)
        cl = Tex(r"cruise", font_size=27, color=YELLOW).next_to(ax.c2p(H["u"], 8), LEFT, buff=0.1)
        self.play(Create(cr), FadeIn(cl))
        ten = H["curves"][2]
        g = VGroup(Tex(r"the planes grow with $u^2$,", font_size=30), Tex(r"the pull back to level does not", font_size=30, color=AQUA_),
                   Tex(rf"at 0.5 m/s, 10$^\circ$ tilts only {ten['at05']:.0f}$^\circ$", font_size=30, color=ORANGE_),
                   Tex(rf"at {ten['uMax']:.1f} m/s, 10$^\circ$ stands it on its nose", font_size=30, color=RED_)).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to([4.2, 0.6, 0])
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.8); self.wait(0.6)
        n = VGroup(Tex(r"so: big movements off the line,", font_size=30, color=YELLOW), Tex(r"a degree or two at cruise", font_size=30, color=YELLOW)).arrange(DOWN, buff=0.1).move_to([4.2, -1.9, 0])
        n4 = note(r"the same simple balance as in Part 2, an estimate until the pool test", 27).move_to([0, -3.55, 0])
        self.play(FadeIn(n)); self.play(FadeIn(n4)); self.wait(3.0)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E6Place(Scene):
    def construct(self):
        chapter(self, "Part 4", r"One kilogram in the wrong place")
        th, de = ValueTracker(0), ValueTracker(0)
        c = np.array([-3.2, 0.9, 0])
        sub = always_redraw(lambda: side_view(th.get_value(), de.get_value(), c))
        self.play(FadeIn(sub))
        w = 5.0; px = -H["arm"] / 2.6 * w

        def pos():
            a = th.get_value() * DEGREES; return c + px * np.array([np.cos(a), np.sin(a), 0])
        kg = always_redraw(lambda: Square(side_length=0.3, stroke_width=0, fill_color=YELLOW, fill_opacity=1).move_to(pos()))
        kl = always_redraw(lambda: Tex(r"1 kg", font_size=28, color=YELLOW).next_to(kg, DOWN, buff=0.45))
        lev = DoubleArrow(c + UP * 0.85, c + UP * 0.85 + RIGHT * px, buff=0, color=GREY_, stroke_width=2, tip_length=0.13)
        ll = Tex(rf"{H['arm']:.1f} m", font_size=28, color=GREY_).next_to(lev, UP, buff=0.08)
        self.play(FadeIn(kg, kl), FadeIn(lev, ll))
        x0 = 3.7
        e1 = MathTex(r"\tan\theta = \frac{1\ \text{kg}\cdot x}{m\,\overline{BG}}", rf"= \frac{{{H['arm']:.1f}}}{{{H['m']}\cdot {H['BG']:.4f}}}", font_size=36).move_to([x0, 2.0, 0])
        self.play(Write(e1))
        self.play(FadeOut(lev, ll)); self.play(th.animate.set_value(H["tilt"]), run_time=1.8)
        t1 = Tex(rf"at rest: {H['tilt']:.0f}$^\circ$ nose down", font_size=34, color=YELLOW).move_to([x0, 1.0, 0])
        self.play(FadeIn(t1)); self.wait(1.4)
        n1 = Tex(r"moving, the planes can hold it level: tail pushed down", font_size=30, color=BLUE_).move_to([x0, 0.2, 0])
        n1.shift(LEFT * max(0, n1.get_right()[0] - 6.85))
        self.play(FadeIn(n1), de.animate.set_value(-10), run_time=0.8)
        self.play(th.animate.set_value(0), run_time=1.5)
        rows = VGroup(Tex(rf"cruise, {H['u']:.2f} m/s: {H['hold']:.1f}$^\circ$ of plane", font_size=31), Tex(rf"slow, 0.60 m/s: {H['holdSlow']:.0f}$^\circ$", font_size=31, color=ORANGE_),
                      Tex(r"standing still: nothing helps", font_size=31, color=RED_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([-3.2, -1.7, 0])
        for r_ in rows:
            self.play(FadeIn(r_, shift=RIGHT * 0.15), run_time=0.7); self.wait(0.5)
        s = VGroup(Tex(rf"and that push at the tail is {H['stray']:.1f} N down:", font_size=30), Tex(r"it now sinks as well, a little", font_size=30),
                   Tex(r"one lever, two jobs", font_size=32, color=YELLOW)).arrange(DOWN, buff=0.14).move_to([x0, -1.7, 0])
        self.play(FadeIn(s)); self.wait(1.6)
        n = note(r"so move the weight, not the planes: trim it level before the start", 29).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E6Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(BLUE_, rf"1 kg off trim needs {F['kg1']:.1f}$^\circ$ of plane at cruise, and stalls it below {F['vMin1']:.1f} m/s"),
                 (ORANGE_, r"The planes sit at the tail: they tilt the nose before they lift the sub"),
                 (YELLOW, rf"At cruise 1$^\circ$ of plane tilts the sub by about {H['pitch1']:.0f}$^\circ$: small hands"),
                 (AQUA_, rf"1 kg half a metre off tilts it {H['tilt']:.0f}$^\circ$ at rest: place the weight well")])
