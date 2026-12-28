"""Episode 4 of 8: propeller thrust. The blade formula and momentum theory describe the same propeller from two sides."""
from common import *

A = data("data9")
CR, B = A["cruise"], A["boll"]
BL = X["blade"]
ID = np.array(A["ideal"])                      # D, eta_ideal, CT
MC, MB = np.array(A["match"]["cruise"]), np.array(A["match"]["boll"])   # cadence, pilot W, propeller W


def cross(M):
    d = M[:, 1] - M[:, 2]
    for i in range(1, len(M)):
        if d[i - 1] > 0 >= d[i]:
            f = d[i - 1] / (d[i - 1] - d[i])
            return M[i - 1, 0] + f * (M[i, 0] - M[i - 1, 0]), M[i - 1, 2] + f * (M[i, 2] - M[i - 1, 2])
    return None

class E4Title(Scene):
    def construct(self):
        episode_title(self, 4, r"how the pilot's legs become newtons")


class E4Blade(Scene):
    """The slide's formula, built from one blade strip. Lift counts as thrust here: the small tilt of the flow is left out."""
    def construct(self):
        chapter(self, "Part 1", r"Every blade is a small wing")
        c, Rr = np.array([-4.3, 0.1, 0]), 2.0
        ang = ValueTracker(90)

        def blade(a0):
            t = np.linspace(0.12, 1, 24)
            wd = 0.42 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.8) ** 0.6 + 0.02
            pts = [[r_ * Rr, w_ / 2, 0] for r_, w_ in zip(t, wd)] + [[r_ * Rr, -w_ / 2, 0] for r_, w_ in zip(t[::-1], wd[::-1])]
            return Polygon(*[np.array(p) for p in pts], color=WHITE, stroke_width=2, fill_color="#5a3a22", fill_opacity=1).rotate(a0, about_point=ORIGIN)

        def prop():
            a = ang.get_value() * DEGREES
            return VGroup(*[blade(a + k * TAU / 3) for k in range(3)], Circle(radius=0.2, color=WHITE, stroke_width=2, fill_color=GREY_, fill_opacity=1)).shift(c)
        pr = always_redraw(prop)
        self.play(FadeIn(pr)); self.play(ang.animate.set_value(-150), run_time=2.0, rate_func=smooth); ang.set_value(90)
        rm = 0.7 * Rr
        strip = Rectangle(width=0.5, height=0.16, stroke_width=0, fill_color=YELLOW, fill_opacity=0.9).move_to(c + UP * rm)
        rl = DoubleArrow(c + LEFT * 0.55, c + LEFT * 0.55 + UP * rm, buff=0, color=GREY_, stroke_width=2, tip_length=0.14)
        rt = MathTex(r"r", font_size=30, color=GREY_).next_to(rl, LEFT, buff=0.08)
        spin = Arrow(c + UP * rm + RIGHT * 0.3, c + UP * rm + RIGHT * 1.6, buff=0, color=AQUA_, stroke_width=5)
        sl = MathTex(r"\Omega r", font_size=32, color=AQUA_).next_to(spin, UP, buff=0.08)
        self.play(FadeIn(strip), FadeIn(rl, rt)); self.play(GrowArrow(spin), FadeIn(sl))
        x0 = 2.5
        e1 = MathTex(r"dT = \tfrac12\,\rho_w C_L", r"\left(", r"u^2", r"+", r"(\Omega r)^2", r"\right)", r"c\,dr", font_size=38).move_to([x0, 2.35, 0])
        e1[2].set_color(BLUE_); e1[4].set_color(AQUA_)
        w1 = note(r"the strip meets two flows: the sub's own speed $u$ and the spin $\Omega r$", 27)
        w1.move_to([x0, 1.72, 0]).shift(LEFT * max(0, w1.get_right()[0] - 6.85))
        self.play(Write(e1)); self.play(FadeIn(w1)); self.wait(1.6)
        e2 = MathTex(r"\frac1{R_p}\int_0^{R_p} (\Omega r)^2 dr", r"=", r"\frac{(\Omega R_p)^2}{3}", r"=", r"\frac{v_\text{tip}^2}{3}", font_size=36).move_to([x0, 0.75, 0])
        e2[4].set_color(AQUA_)
        w2 = note(r"on average a blade only feels a third of $v_\text{tip}^2$: that is where the sixth comes from", 27)
        w2.move_to([x0, -0.02, 0]).shift(LEFT * max(0, w2.get_right()[0] - 6.85))
        self.play(Write(e2)); self.play(FadeIn(w2)); self.wait(1.6)
        e3 = MathTex(r"T = \Big(", r"\tfrac12 u^2", r"+", r"\tfrac16 v_\text{tip}^2", r"\Big)\,\rho_w C_L S_b", font_size=46).move_to([x0, -0.95, 0])
        e3[1].set_color(BLUE_); e3[3].set_color(AQUA_)
        box = SurroundingRectangle(e3, color=YELLOW, buff=0.15)
        self.play(Write(e3), Create(box)); self.wait(1.8)
        b, s = BL["cruise"], BL["boll"]
        sc = 9.0 / (b["half"] + b["sixth"]); y = -2.35
        r1 = Rectangle(width=b["half"] * sc, height=0.36, stroke_width=0, fill_color=BLUE_, fill_opacity=1).move_to([-5.6 + b["half"] * sc / 2, y, 0])
        r2 = Rectangle(width=b["sixth"] * sc, height=0.36, stroke_width=0, fill_color=AQUA_, fill_opacity=1).move_to([-5.6 + b["half"] * sc + b["sixth"] * sc / 2, y, 0])
        l2 = Tex(rf"spin {100 * b['share']:.0f}\,\%", font_size=28, color=BLACK).move_to(r2)
        l1 = Tex(rf"$u$: {100 - 100 * b['share']:.0f}\,\%", font_size=28, color=BLUE_).next_to(r1, UP, buff=0.1)
        l3 = Tex(rf"at cruise the tips run at {b['vtip']:.1f} m/s", font_size=28, color=AQUA_).next_to(r2, UP, buff=0.1)
        self.play(FadeOut(pr, strip, rl, rt, spin, sl), run_time=0.6)
        self.play(GrowFromEdge(r1, LEFT), FadeIn(l1)); self.play(GrowFromEdge(r2, LEFT), FadeIn(l2, l3))
        q1 = one(rf"solved for $C_L$: {b['CL']:.2f} at cruise, {s['CL']:.2f} standing still, so the blades work {s['CL'] / b['CL']:.1f} times harder at bollard pull", 30, YELLOW).move_to([0, -3.02, 0])
        q2 = note(rf"$S_b = {BL['Sb'] * 1e4:.0f}$ cm$^2$ of blade, from the B3-50 propeller series our model uses; the tilt of the flow is left out", 27).move_to([0, -3.52, 0])
        self.play(FadeIn(q1)); self.play(FadeIn(q2)); self.wait(3.4)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4Disk(Scene):
    def construct(self):
        chapter(self, "Part 2", r"The same propeller, seen as a water pump")
        eq = MathTex(r"\eta_\text{ideal}", r"=", r"\frac{2}{1+\sqrt{1+C_T}}", font_size=46).to_edge(UP, buff=0.9).shift(RIGHT * 1.6)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        n1 = note(r"a bigger disk moves more water slower: less wasted in the wake", 26).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0.15, 0.5, 0.05], y_range=[0.5, 1.0, 0.1], x_length=6.4, y_length=3.4,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 22,
                               "decimal_number_config": {"num_decimal_places": 2}},
                  ).shift(LEFT * 2.6 + DOWN * 1.1)
        xl = Tex(r"propeller diameter $D$ (m)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"$\eta_\text{ideal}$", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl, yl))
        cur = VMobject(color=ORANGE_, stroke_width=5)
        cur.set_points_as_corners([ax.c2p(r[0], r[1]) for r in ID])
        self.play(Create(cur), run_time=1.6)
        e = float(np.interp(A["Dp"], ID[:, 0], ID[:, 1]))
        dot = Dot(ax.c2p(A["Dp"], e), color=YELLOW, radius=0.09)
        vl = DashedLine(ax.c2p(A["Dp"], 0.5), ax.c2p(A["Dp"], e), color=YELLOW, stroke_width=3)
        self.play(Create(vl), FadeIn(dot))
        g = VGroup(Tex(rf"Isurus: $D = {A['Dp'] * 100:.0f}$ cm, cruise thrust {CR['Tgross']:.0f} N", font_size=29, color=YELLOW),
                   Tex(rf"load $C_T = {CR['CT']:.2f}$, so $\eta_\text{{ideal}} = {CR['etaIdeal']:.2f}$", font_size=29),
                   Tex(rf"the real propeller reaches $\eta_0 = {CR['eta0']:.2f}$", font_size=29, color=ORANGE_),
                   Tex(r"the gap is blade friction and swirl", font_size=27, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        g.move_to([3.3, -0.3, 0]).align_to([0.8, 0, 0], LEFT)
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.9); self.wait(0.6)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4Static(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Standing still is the hardest case")
        eq = MathTex(r"P_\text{ideal}", r"=", r"\frac{T^{3/2}}{\sqrt{2\rho A}}", font_size=46).to_edge(UP, buff=0.9).shift(RIGHT * 1.6)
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


class E4Cadence(Scene):
    def construct(self):
        chapter(self, "Part 4", r"Where the legs meet the propeller")
        n1 = note(r"the pilot peaks at one cadence; the propeller wants more as it spins faster", 26).to_edge(UP, buff=1.5)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0, 120, 20], y_range=[0, 400, 100], x_length=6.8, y_length=3.4,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 22,
                               "decimal_number_config": {"num_decimal_places": 0}}).shift(LEFT * 2.6 + DOWN * 1.2)
        xl = Tex(r"cadence (rpm)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"W", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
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
        k1 = Tex(r"pilot (through the drivetrain)", font_size=28, color=YELLOW).move_to([4.2, 1.2, 0])
        k2 = Tex(r"propeller absorbs", font_size=28, color=ORANGE_).next_to(k1, DOWN, aligned_edge=LEFT, buff=0.15)
        self.play(FadeIn(k1, k2))
        # gear table
        hdr = Tex(r"gear ratio: cadence, cruise speed, 200 m", font_size=27, color=GREY_).move_to([4.2, -0.2, 0])
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, g in enumerate(A["gears"]):
            col = YELLOW if g["gear"] == A["gear"] else WHITE
            rows.add(Tex(rf"{g['gear']}: {g['cad']:.0f} rpm, {g['v']:.2f} m/s, {g['spr']:.0f} s", font_size=27, color=col).move_to([4.2, -0.75 - 0.42 * i, 0]))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.4), run_time=2.4)
        best = min(A["gears"], key=lambda g: g["spr"])
        bt = Tex(rf"{best['gear']}:1, our estimate, is the best of these", font_size=27, color=YELLOW).next_to(rows, DOWN, buff=0.25)
        self.play(FadeIn(bt))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E4Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(ORANGE_, r"Every blade is a small wing: thrust comes from the tip speed"),
                 (BLUE_, rf"Bollard: {B['Tnet']:.0f} N net, but at only {B['FM']:.2f} of the ideal"),
                 (YELLOW, rf"Pilot and propeller meet near {cross(MC)[0]:.0f} rpm at cruise, {cross(MB)[0]:.0f} rpm standing"),
                 (AQUA_, r"The gear ratio shifts that meeting point: 8:1 suits this pilot")])
