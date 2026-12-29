"""Episode 7 of 8: lift on the hull. Lift of the bare hull after NACA RM A51C14 (Hopkins, 1951), moments from Lamb's coefficients."""
from common import *

F = data("data5")
U = X["lift"]

class E7Title(Scene):
    def construct(self):
        episode_title(self, 7, r"a hull at an angle is a wing, and it wants to turn away")


class E7Lift(Scene):
    """Where the lift of a hull comes from: a push at the front, a push back at the tail, and a flow that leaves the hull before the tail."""
    def construct(self):
        chapter(self, "Part 1", r"A hull at an angle")
        eq = MathTex(r"L", r"=", r"\tfrac12\,\rho\,\alpha\, C_L A\, u^2", font_size=46).move_to([2.6, 2.75, 0])
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        w, a0 = 7.2, 10 * DEGREES
        c = np.array([-2.3, 0.35, 0]); h = w * U["ba"]
        t, nrm = np.array([np.cos(a0), np.sin(a0), 0]), np.array([-np.sin(a0), np.cos(a0), 0])
        hull = Ellipse(width=w, height=h, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
        flow = VGroup(*[Arrow([-6.95, y, 0], [-6.15, y, 0], buff=0, color=GREY_, stroke_width=3, max_tip_length_to_length_ratio=0.25) for y in (1.55, 0.95, 0.35)])
        hull.move_to(c); self.play(FadeIn(hull, flow)); self.play(Rotate(hull, a0, about_point=c), run_time=1.2)
        ref = DashedLine(c, c + LEFT * 3.6, color=GREY_, stroke_width=2)
        arc = Arc(radius=2.6, start_angle=PI, angle=a0, arc_center=c, color=YELLOW, stroke_width=4)
        al = MathTex(r"\alpha", font_size=34, color=YELLOW).next_to(arc, LEFT, buff=0.1)
        self.play(Create(ref), Create(arc), FadeIn(al))
        # local push ~ dS/dx = -2 z: nose half one way, tail half the other (z = -1 nose, +1 tail)
        def pushes(zmax):
            g = VGroup()
            for z in np.arange(-0.9, 0.96, 0.2):
                if z > zmax:
                    continue
                f = -z * 1.0
                o = c + z * w / 2 * t + np.sign(f) * -nrm * (h / 2 * np.sqrt(1 - z * z) + 0.05)
                g.add(Arrow(o, o - nrm * f, buff=0, color=BLUE_ if f > 0 else ORANGE_, stroke_width=4, max_tip_length_to_length_ratio=0.28))
            return g
        full = pushes(1.0)
        self.play(FadeOut(ref, arc, al)); self.play(LaggedStart(*[GrowArrow(x) for x in full], lag_ratio=0.1), run_time=1.6)
        n1 = Tex(r"perfect water: the nose half is pushed one way, the tail half the other", font_size=30).move_to([-0.4, -2.1, 0])
        n1b = Tex(r"total lift: zero", font_size=32, color=RED_).next_to(n1, DOWN, buff=0.2)
        self.play(FadeIn(n1)); self.play(FadeIn(n1b)); self.wait(2.2)
        z0 = 2 * U["x0"] - 1
        cutp = c + z0 * w / 2 * t; hc = h / 2 * np.sqrt(1 - z0 * z0)
        cut_ = DashedLine(cutp - nrm * (hc + 0.75), cutp + nrm * (hc + 0.75), color=YELLOW, stroke_width=3)
        wake = VGroup(*[Arc(radius=0.13 + 0.03 * i, start_angle=0.3 * i, angle=PI * 1.5, color=GREY_, stroke_width=3).move_to(cutp + t * (0.5 + 0.42 * i) + nrm * 0.18 * (-1) ** i) for i in range(4)])
        n2 = one(rf"real water leaves the hull at about {100 * U['x0']:.0f}\,\% of its length: the last push back is missing", 30, YELLOW).move_to([0, -2.1, 0])
        cl = Tex(r"flow leaves", font_size=27, color=YELLOW).next_to(cut_.get_start(), DOWN, buff=0.08)
        self.play(FadeOut(n1, n1b), Create(cut_), FadeIn(wake), FadeOut(full[-1]), FadeIn(n2), FadeIn(cl)); self.wait(2)
        big = Arrow(c, c - nrm * 1.6, buff=0, color=BLUE_, stroke_width=9)
        g = VGroup(Tex(r"at $\alpha = 10^\circ$, cruise:", font_size=30), Tex(rf"$L \approx {U['L10']:.0f}$ N", font_size=40, color=BLUE_),
                   Tex(rf"fins at the same angle: {U['finLdeg'] * 10:.0f} N", font_size=30, color=AQUA_), Tex(rf"with {U['areaRatio']:.0f} times less area", font_size=30, color=AQUA_)).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([4.75, 0.35, 0])
        self.play(FadeOut(VGroup(*full[:-1])), GrowArrow(big))
        for x in g:
            self.play(FadeIn(x, shift=LEFT * 0.15), run_time=0.7); self.wait(0.4)
        r1 = Tex(r"a poor wing, but a huge one: this push carries the sub round every turn", font_size=31).move_to([0, -2.75, 0])
        r2 = note(r"NACA method for bare round hulls (Hopkins, 1951), linear part only: an estimate", 27).move_to([0, -3.35, 0])
        self.play(FadeIn(r1)); self.play(FadeIn(r2)); self.wait(3.2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7Munk(Scene):
    def construct(self):
        chapter(self, "Part 2", r"The hull wants to turn sideways")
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
        k = note(rf"Munk moment: Lamb's added-mass coefficients again, $k_1 = {F['k1']:.2f}$, $k_2 = {F['k2']:.2f}$ (Episode 2)", 28).next_to(eqs, DOWN, buff=1.25).align_to(eqs, RIGHT)
        self.play(FadeIn(k))
        self.play(Write(eqs[1]))
        self.play(FadeOut(k))
        # per radian of angle of attack
        ax_top = -0.15
        scale = 5.0 / F["munk"]
        bars = VGroup()
        for i, (name, val, col) in enumerate([(r"hull, turns it away", F["munk"], ORANGE_), (r"fins, pull it back", F["finM"], AQUA_)]):
            y = ax_top - 0.75 * i
            b = Rectangle(width=val * scale, height=0.42, color=col, fill_color=col, fill_opacity=0.85, stroke_width=0).move_to([-5.9 + val * scale / 2, y, 0])
            lab = Tex(rf"{name}: {val:.0f} N\,m per rad", font_size=29).next_to(b, RIGHT, buff=0.2)
            bars.add(VGroup(b, lab))
        self.play(*[GrowFromEdge(b[0], LEFT) for b in bars], *[FadeIn(b[1]) for b in bars], run_time=1.2)
        verdict = VGroup(
            one(r"nose pushed one way, tail the other: the two pushes cancel, but they still twist", 30, BLUE_),
            Tex(rf"ideal-flow theory: the hull wins by about {F['munk'] / F['finM']:.0f} times: let go and it veers off", font_size=31, color=YELLOW),
            one(rf"real flow leaves the hull before the tail: about {U['real']:.0f} times with the method of Part 1", 28, GREY_),
            Tex(r"pool test: centre the rudder, let go, and watch whether the sub wanders", font_size=28, color=GREY_),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_edge(DOWN, buff=0.55).to_edge(LEFT, buff=0.8)
        for v in verdict[1:]:
            self.play(FadeIn(v, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(2)
        self.play(FadeIn(verdict[0], shift=RIGHT * 0.2))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7Flat(Scene):
    """Same theory with the real oval section: moving flat-on takes more water along than moving edge-on."""
    def construct(self):
        chapter(self, "Part 3", r"The wide side is the lively one")
        k = 3.0
        sec = lambda ang: Ellipse(width=U["W"] * k, height=U["H"] * k, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).rotate(ang)
        a = sec(0).move_to([-5.0, 1.0, 0]); b = sec(PI / 2).move_to([-5.0, -1.75, 0])
        la = VGroup(Tex(r"ours: standing tall", font_size=30), Tex(rf"{U['W'] * 100:.0f} cm wide, {U['H'] * 100:.0f} high", font_size=27, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        lb = VGroup(Tex(r"lying flat", font_size=30), Tex(rf"{U['H'] * 100:.0f} cm wide, {U['W'] * 100:.0f} high", font_size=27, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        la.next_to(a, UP, buff=0.12).align_to(a, LEFT); lb.next_to(b, UP, buff=0.12).align_to(a, LEFT)
        q = MathTex(r"M_\text{hull} = \tfrac12\rho u^2\cdot 2V\,(k_\text{side} - k_1)\,\alpha", font_size=36, color=ORANGE_).move_to([2.6, 2.75, 0])
        self.play(Write(q)); self.play(FadeIn(a, la)); self.play(FadeIn(b, lb))
        sc = 4.6 / max(U["yaw"], U["pitch"]); x0 = -1.6
        def bar(y, val, name, col):
            r = Rectangle(width=val * sc, height=0.42, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x0 + val * sc / 2, y, 0])
            t = Tex(rf"{val:.0f} N\,m per rad", font_size=28).next_to(r, RIGHT, buff=0.15)
            n = Tex(name, font_size=29, color=col).next_to(r, LEFT, buff=0.2)
            return VGroup(n, r, t)
        rows = [bar(1.6, U["yaw"], r"yaw", AQUA_), bar(0.95, U["pitch"], r"pitch", ORANGE_), bar(-1.2, U["pitch"], r"yaw", AQUA_), bar(-1.85, U["yaw"], r"pitch", ORANGE_)]
        for r_ in rows:
            self.play(FadeIn(r_[0]), GrowFromEdge(r_[1], LEFT), FadeIn(r_[2]), run_time=0.9)
        va = Tex(r"holds its depth better, but the steering is nervous", font_size=29, color=YELLOW).move_to([1.5, 0.3, 0])
        vb = Tex(r"steers calmly, but the depth is nervous", font_size=29, color=YELLOW).move_to([1.5, -2.5, 0])
        self.play(FadeIn(va)); self.wait(1); self.play(FadeIn(vb)); self.wait(1.4)
        n = one(rf"the oval makes {max(U['yaw'], U['pitch']) / min(U['yaw'], U['pitch']):.1f} times the twist across its wide side: worth knowing before the hatch is cut", 30).move_to([0, -3.1, 0])
        n2 = note(r"cruise speed, ideal flow: Lamb's coefficients for the real 50 $\times$ 67 cm section (Episode 2)", 27).move_to([0, -3.58, 0])
        self.play(FadeIn(n)); self.play(FadeIn(n2)); self.wait(3.2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7Straight(Scene):
    def construct(self):
        chapter(self, "Part 4", r"What would keep it straight?")
        e = MathTex(r"M_\text{fins} = M_\text{hull}", r"\quad\text{for a sub that holds its own course}", font_size=38).move_to([0.6, 2.4, 0])
        e[0].set_color(YELLOW)
        self.play(Write(e))
        k = 7.0; base = -1.45
        now, need = U["span"], U["spanNeutral"]
        ch = 0.20
        g1 = Line([-6.1, base, 0], [-1.2, base, 0], color=GREY_, stroke_width=4)
        f1 = Rectangle(width=ch * k, height=now * k, color=WHITE, stroke_width=2, fill_color=ORANGE_, fill_opacity=1).move_to([-5.0, base + now * k / 2, 0])
        f2 = Rectangle(width=ch * k, height=need * k, color=WHITE, stroke_width=2, fill_color=AQUA_, fill_opacity=1).move_to([-2.4, base + need * k / 2, 0])
        t1 = Tex(rf"today: {now * 100:.0f} cm", font_size=30, color=ORANGE_).next_to(f1, DOWN, buff=0.2)
        t2 = Tex(rf"needed: {need * 100:.0f} cm", font_size=30, color=AQUA_).next_to(f2, DOWN, buff=0.2)
        self.play(Create(g1), FadeIn(f1, t1)); f0 = f1.copy()
        self.play(ReplacementTransform(f0, f2), FadeIn(t2), run_time=1.5)
        pts = VGroup(Tex(r"going slower does not help:", font_size=31), Tex(r"both moments grow with $u^2$", font_size=31, color=GREY_),
                     Tex(r"fins that long cost drag and catch the poles", font_size=31, color=ORANGE_),
                     Tex(r"so the pilot is the missing fin:", font_size=31), Tex(r"small corrections, all the time", font_size=31, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.24).move_to([3.2, 0.1, 0])
        for x in pts:
            self.play(FadeIn(x, shift=LEFT * 0.15), run_time=0.7); self.wait(0.6)
        n = note(r"model, round hull, damping left out; pool test: centre the rudder, let go, and time how long it stays straight", 27).move_to([0, -3.1, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E7Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(BLUE_, rf"A hull at 10$^\circ$ makes about {U['L10']:.0f} N of lift, more than its fins"),
                 (ORANGE_, rf"But it also turns itself away, {U['real']:.0f} to {U['ideal']:.0f} times harder than the fins hold"),
                 (AQUA_, rf"The wide side is the lively one: {max(U['yaw'], U['pitch']) / min(U['yaw'], U['pitch']):.1f} times the twist"),
                 (YELLOW, r"So the pilot steers all the time; the pool shows how much")])
