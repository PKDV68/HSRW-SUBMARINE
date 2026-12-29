"""Episode 8 of 8: coupling: roll, rudders and hydroplanes act on each other."""
from common import *

S5 = data("data5")
RL = E["roll"]
MG = RL["m"] * RL["g"]
BGM = L6["ledger"]["bg_full"] / 1000  # metres: BG from the trim ledger v4 (about 20 mm)


BG_X = 4   # B-G gap on screen: this many times larger than the hull scale (6 units per metre)


def section(bg_px=6 * BGM * BG_X):
    """front view of the hull: ellipse W x H, with G and B marks (BG exaggerated on screen)"""
    hull = Ellipse(width=RL["W"] * 6, height=RL["H"] * 6, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    keel = Line(hull.get_bottom() + UP * 0.15, hull.get_bottom() + DOWN * 0.25, color=GREY_, stroke_width=4)
    hatch = Arc(radius=0.55, start_angle=PI * 0.25, angle=PI * 0.5, color=AQUA_, stroke_width=5).move_to(hull.get_top() + DOWN * 0.1)
    G = Dot(ORIGIN, color=ORANGE_, radius=0.08)
    B = Dot(UP * bg_px, color=BLUE_, radius=0.08)
    return VGroup(hull, keel, hatch, G, B)

class E8Title(Scene):
    def construct(self):
        episode_title(self, 8, r"nothing on a submarine happens alone")


class E8Righting(Scene):
    def construct(self):
        chapter(self, "Part 1", r"What keeps it upright")
        sec = section().shift(LEFT * 3.2 + DOWN * 0.3)
        self.play(FadeIn(sec, scale=0.9))
        G, B = sec[3], sec[4]
        gl = MathTex("G", color=ORANGE_, font_size=36).next_to(G, RIGHT, buff=0.15)  # B left, G right: labels don't touch
        bl = MathTex("B", color=BLUE_, font_size=36).next_to(B, LEFT, buff=0.15)
        self.play(FadeIn(gl, bl))
        txt = VGroup(Tex(r"$G$: centre of gravity (where the weight acts)", font_size=30, color=ORANGE_),
                     Tex(r"$B$: centre of buoyancy (where the lift acts)", font_size=30, color=BLUE_),
                     Tex(r"$\overline{BG} \approx 20$ mm on Isurus (trim ledger, Dec 2026)", font_size=30)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).to_edge(RIGHT, buff=0.6).shift(UP * 1.5)
        self.play(LaggedStart(*[FadeIn(t) for t in txt], lag_ratio=0.4))
        ex = note(rf"(gap drawn {BG_X}$\times$ larger)", 28).to_corner(DL, buff=0.4)
        self.play(FadeIn(ex))
        self.wait(1)
        self.play(FadeOut(gl, bl))
        phi = ValueTracker(0)
        sec.add_updater(lambda m: None)
        piv = G.get_center()
        sec_ref = sec.copy()

        def rolled():
            m = sec_ref.copy().rotate(phi.get_value() * DEGREES, about_point=piv)
            return m
        live = always_redraw(rolled)
        self.remove(sec)
        self.add(live)
        Wv = always_redraw(lambda: Arrow(piv, piv + DOWN * 0.95, buff=0, color=ORANGE_, stroke_width=5))
        Bv = always_redraw(lambda: Arrow(rolled()[4].get_center(), rolled()[4].get_center() + UP * 0.95, buff=0, color=BLUE_, stroke_width=5))
        wl = always_redraw(lambda: MathTex("mg", color=ORANGE_, font_size=32).next_to(Wv, RIGHT, buff=0.1))
        blb = always_redraw(lambda: MathTex("mg", color=BLUE_, font_size=32).next_to(Bv, RIGHT, buff=0.1))
        self.play(GrowArrow(Wv), GrowArrow(Bv), FadeIn(wl, blb))
        self.play(phi.animate.set_value(30), run_time=2)
        def gz():   # the lever arm between the two force lines: extend both lines below the hull and mark the gap
            if abs(phi.get_value()) <= 3:
                return VectorizedPoint(piv)
            xb, yb = rolled()[4].get_x(), piv[1] - 1.85
            return VGroup(DashedLine([piv[0], piv[1] - 1.0, 0], [piv[0], yb - 0.1, 0], color=ORANGE_, stroke_width=2, dash_length=0.06),
                          DashedLine([xb, rolled()[4].get_y(), 0], [xb, yb - 0.1, 0], color=BLUE_, stroke_width=2, dash_length=0.06),
                          Line([piv[0], yb, 0], [xb, yb, 0], color=YELLOW, stroke_width=6))
        arm = always_redraw(gz)
        armlab = always_redraw(lambda: MathTex(r"\overline{GZ} = \overline{BG}\,\sin\varphi", font_size=30, color=YELLOW).move_to([piv[0], piv[1] - 2.25, 0]) if abs(phi.get_value()) > 3 else VectorizedPoint(piv))
        self.play(FadeIn(arm), FadeIn(armlab))
        eq = MathTex(r"M_\text{right}", r"=", r"mg\,\overline{BG}\,\sin\varphi", font_size=46).next_to(txt, DOWN, buff=0.7)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        mx = MathTex(rf"M_\text{{right,max}} = {RL['m']}\cdot 9.81\cdot {BGM:.4f} = {MG*BGM:.1f}\ \text{{N\,m}}", font_size=36).next_to(eq, DOWN, buff=0.4)
        self.play(Write(mx))
        self.play(phi.animate.set_value(0), run_time=1.5)
        small = Tex(rf"{MG*BGM:.0f} N\,m is like {MG*BGM/9.81:.1f} kg hanging on a 1 m arm", font_size=30, color=YELLOW).to_edge(DOWN, buff=0.45).shift(RIGHT * 2.6)
        self.play(FadeIn(small))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8Torque(Scene):
    def construct(self):
        chapter(self, "Part 2", r"The propeller twists the hull")
        eq = MathTex(r"Q", r"=", r"\frac{P_\text{shaft}}{2\pi n}", font_size=50).to_edge(UP, buff=1.3).shift(RIGHT * 2.5)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        sub_note = Tex(r"the prop pushes the water round one way,\\the water pushes the sub round the other way", font_size=28, color=GREY_).next_to(eq, DOWN, buff=0.3)
        self.play(FadeIn(sub_note))
        sec = section().shift(LEFT * 3.4 + DOWN * 0.6)
        self.play(FadeIn(sec))
        piv = sec[3].get_center()
        ref = sec.copy()
        phi = ValueTracker(0)
        live = always_redraw(lambda: ref.copy().rotate(phi.get_value() * DEGREES, about_point=piv))
        self.remove(sec); self.add(live)
        torque = always_redraw(lambda: Arc(radius=2.4, start_angle=PI * 0.62, angle=PI * 0.5, color=ORANGE_, stroke_width=6).move_arc_center_to(piv).add_tip(tip_length=0.25))
        self.play(Create(torque))
        # direct labels (never colour alone): torque arrow, G, B and the hatch, all tracking the rolling hull
        qlab = MathTex("Q", color=ORANGE_, font_size=40).move_to(piv + 2.8 * np.array([np.cos(PI * 0.87), np.sin(PI * 0.87), 0]))
        def hdir():   # unit vector from the pivot to the hatch: G and B labels turn with the hull, away from the hatch label
            c = live[2].get_center(); d = c - piv
            return d / np.linalg.norm(d)
        glab = always_redraw(lambda: MathTex("G", color=ORANGE_, font_size=32).next_to(live[3], np.array([hdir()[1], -hdir()[0], 0]), buff=0.12))
        blab = always_redraw(lambda: MathTex("B", color=BLUE_, font_size=32).next_to(live[4], np.array([-hdir()[1], hdir()[0], 0]), buff=0.12))

        def hatch_lab():
            c = live[2].get_center()
            d = (c - piv) / np.linalg.norm(c - piv)
            return Tex("hatch", font_size=27, color=AQUA_).move_to(c - d * 0.5)  # inside the hull, clear of the Q arrow
        hlab = always_redraw(hatch_lab)
        self.play(FadeIn(qlab, glab, blab, hlab))
        tab = VGroup(
            Tex(rf"cruise, 180 W: $Q = {RL['Qcruise']:.1f}$ N\,m", font_size=32),
            Tex(rf"bollard, 350 W: $Q = {RL['Qboll']:.1f}$ N\,m", font_size=32),
            Tex(rf"hull can resist at most {MG*BGM:.1f} N\,m", font_size=32, color=BLUE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(sub_note, DOWN, buff=0.5)
        self.play(FadeIn(tab[0]), FadeIn(tab[1]))
        self.play(FadeIn(tab[2]))
        eqb = MathTex(r"mg\,\overline{BG}\,\sin\varphi = Q", r"\ \Rightarrow\ ", r"\varphi = \arcsin\frac{Q}{mg\,\overline{BG}}", font_size=40).next_to(tab, DOWN, buff=0.5)
        self.play(Write(eqb))
        ph_c = np.degrees(np.arcsin(RL["Qcruise"] / (MG * BGM)))
        ph_b = np.degrees(np.arcsin(RL["Qboll"] / (MG * BGM)))
        ang = always_redraw(lambda: MathTex(rf"\varphi = {phi.get_value():.0f}^\circ", font_size=44, color=YELLOW).next_to(live, DOWN, buff=0.4))
        self.add(ang)
        self.play(phi.animate.set_value(ph_c), run_time=3, rate_func=smooth)
        cl = Tex(rf"cruise: heels {ph_c:.0f}$^\circ$", font_size=34, color=YELLOW).next_to(eqb, DOWN, buff=0.35)
        self.play(FadeIn(cl))
        self.wait(1.5)
        bl = Tex(rf"bollard: heels {ph_b:.0f}$^\circ$\\with $\overline{{BG}}$ of 5 mm it would roll over", font_size=30, color=RED_).next_to(eqb, DOWN, buff=0.35)
        self.play(Transform(cl, bl))
        self.play(phi.animate.set_value(ph_b), run_time=3, rate_func=smooth)
        self.wait(1.5)
        self.play(phi.animate.set_value(0), run_time=1.5)
        cav = note(r"first-order: ignores the pilot bracing and fin roll control\\at speed; at bollard pull the fins do nothing", 28).to_corner(DR, buff=0.3)
        self.play(FadeOut(cl), FadeIn(cav))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8Need(Scene):
    def construct(self):
        chapter(self, "Part 3", r"How much $\overline{BG}$ do we need?")
        ax = Axes(x_range=[0, 40, 10], y_range=[0, 90, 30], x_length=6.2, y_length=3.5,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(LEFT, buff=0.9).shift(UP * 0.05)
        ax.add_coordinates()
        xl = MathTex(r"\overline{BG}\ \text{(mm)}", font_size=28, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = Tex(r"heel angle $\varphi$ ($^\circ$)", font_size=27, color=GREY_).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        self.play(Create(ax), FadeIn(xl, yl))

        def heel(Q, bg):
            r = Q / (MG * bg / 1000)
            return np.degrees(np.arcsin(r)) if r < 1 else 90
        for Q, col, lab in ((RL["Qboll"], ORANGE_, "bollard, 350 W"), (RL["Qcruise"], BLUE_, "cruise, 180 W")):
            xs = np.linspace(1, 40, 200)
            g = ax.plot_line_graph(xs, [heel(Q, x) for x in xs], add_vertex_dots=False, line_color=col, stroke_width=3)
            self.play(Create(g), run_time=1.3)
            t = Tex(lab, font_size=28, color=col).next_to(ax.c2p(40, 90 if Q == RL["Qboll"] else 78), LEFT, buff=0)
            self.play(FadeIn(t))
        ten = DashedLine(ax.c2p(0, 10), ax.c2p(40, 10), color=GREY_)
        tl = Tex(r"10$^\circ$", font_size=28, color=GREY_).next_to(ax.c2p(40, 10), RIGHT, buff=0.1)
        self.play(Create(ten), FadeIn(tl))
        bg = ValueTracker(20)
        dc = always_redraw(lambda: Dot(ax.c2p(bg.get_value(), heel(RL["Qcruise"], bg.get_value())), color=WHITE))
        db = always_redraw(lambda: Dot(ax.c2p(bg.get_value(), heel(RL["Qboll"], bg.get_value())), color=WHITE))
        vl = always_redraw(lambda: DashedLine(ax.c2p(bg.get_value(), 0), ax.c2p(bg.get_value(), 68), color=WHITE, stroke_width=1.5))  # stops below the curve labels
        self.play(FadeIn(dc, db, vl))
        # section on the right showing the bollard heel live
        sec = section().scale(0.75).move_to([4.2, 0.6, 0])
        piv = sec[3].get_center()

        def live_sec():
            s = section(6 * bg.get_value() / 1000 * BG_X).scale(0.75).move_to([4.2, 0.6, 0])
            p = s[3].get_center()
            return s.rotate(heel(RL["Qboll"], bg.get_value()) * DEGREES * (1 if heel(RL["Qboll"], bg.get_value()) < 90 else 1.6), about_point=p)
        ls = always_redraw(live_sec)
        cap = always_redraw(lambda: Tex(rf"bollard pull at $\overline{{BG}} = {bg.get_value():.0f}$ mm", font_size=28).next_to([4.2, -1.4, 0], DOWN, buff=0))
        self.play(FadeIn(ls), FadeIn(cap))
        self.play(bg.animate.set_value(5), run_time=2.5, rate_func=smooth)
        self.play(bg.animate.set_value(33), run_time=4, rate_func=smooth)
        req_b = RL["Qboll"] / (MG * np.sin(np.radians(10))) * 1000
        req_c = RL["Qcruise"] / (MG * np.sin(np.radians(10))) * 1000
        res = VGroup(Tex(rf"$\le 10^\circ$ at cruise: $\overline{{BG}} \ge {req_c:.0f}$ mm", font_size=30, color=BLUE_),
                     Tex(rf"$\le 10^\circ$ at bollard pull: $\overline{{BG}} \ge {req_b:.0f}$ mm", font_size=30, color=ORANGE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(DR, buff=0.5).shift(UP * 0.2)
        self.play(FadeIn(res, shift=UP * 0.2))
        self.wait(2)
        how = VGroup(Tex(r"How: foam as high as possible, lead low on the keel,", font_size=30, color=YELLOW),
                     Tex(r"heavy cylinders low. Then check it in Isurus Trim and the pool.", font_size=30, color=YELLOW)).arrange(DOWN, buff=0.1).to_edge(DOWN, buff=0.15)
        self.play(FadeOut(res), run_time=0.6)  # sequential: the two blocks share the bottom of the frame
        self.play(FadeIn(how))
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8Rudder(Scene):
    def construct(self):
        chapter(self, "Part 4", r"A heeled rudder is a hydroplane")
        phi = ValueTracker(0)
        c0 = np.array([-3.4, 0.3, 0])

        def front():
            hull = Ellipse(width=0.50 * 4.4, height=0.67 * 4.4, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).move_to(c0)
            rt = Line(c0 + UP * 1.47, c0 + UP * 2.3, color=ORANGE_, stroke_width=9)
            rb = Line(c0 + DOWN * 1.47, c0 + DOWN * 2.3, color=ORANGE_, stroke_width=9)
            return VGroup(hull, rt, rb).rotate(-phi.get_value() * DEGREES, about_point=c0)

        sec = always_redraw(front)
        self.play(FadeIn(sec))
        cap0 = note(r"seen from behind: two rudders, one up, one down", 28).next_to(c0 + DOWN * 2.4, DOWN, buff=0.2)
        self.play(FadeIn(cap0))
        F = S5["Lr"]                                             # both rudders at full deflection, from episode 5
        sc = 2.2 / F

        def forces():
            p = phi.get_value() * DEGREES
            o = c0 + np.array([np.sin(p), np.cos(p), 0]) * 1.85  # on the upper rudder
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
        note1 = note(rf"both rudders at {S5['delta']}$^\circ$, at cruise (Episode 5)", 28).next_to(eqs[0], DOWN, buff=0.15).align_to(eqs[0], LEFT)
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
        kg[1].add_updater(lambda m: m.set_value(F * np.sin(phi.get_value() * DEGREES) / G0))
        self.play(FadeIn(rows))
        case = lambda t, c: Tex(t, font_size=29, color=c).next_to(rows, DOWN, buff=0.4).align_to(rows, LEFT)
        self.play(phi.animate.set_value(S5["phiOld"]), run_time=2.5)
        t1 = case(r"if $\overline{BG}$ were 5 mm (our first estimate)", RED_)
        self.play(FadeIn(t1))
        self.wait(2)
        self.play(phi.animate.set_value(S5["phi"]), FadeOut(t1), run_time=2)
        t2 = case(rf"trim ledger today: $\overline{{BG}} = {S5['BG'] * 1000:.0f}$ mm", YELLOW)
        self.play(FadeIn(t2))
        self.wait(2)
        self.play(phi.animate.set_value(S5["phiFix"]), FadeOut(t2), run_time=1.5)
        t3 = case(r"target from Part 3: $\overline{BG} = 33$ mm", AQUA_)
        self.play(FadeIn(t3))
        self.wait(1.5)
        msg = note(r"one turn pushes the sub up, the next one down: the planes must cancel it every time", 30, WHITE).to_edge(DOWN, buff=0.45).to_edge(LEFT, buff=0.6)
        self.play(FadeOut(cap0), FadeIn(msg))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E8Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(ORANGE_, r"Pedalling harder twists the hull: thrust and roll belong together"),
                 (BLUE_, rf"$\overline{{BG}}$ of 20 mm holds, 33 mm keeps it below 10$^\circ$"),
                 (RED_, r"A heeled rudder pushes the sub up or down in every turn"),
                 (AQUA_, r"So keep it upright: foam high, lead and cylinders low")])
