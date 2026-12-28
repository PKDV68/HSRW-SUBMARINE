"""Episode 5 of 8: moments on the rudder."""
from common import *

F = data("data5")
A = data("data7")

class E5Title(Scene):
    def construct(self):
        episode_title(self, 5, r"how a small fin turns half a tonne")


class E5Rudder(Scene):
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
        self.play(d.animate.set_value(F["delta"]), run_time=1.2)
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
            MathTex(r"a = \frac{2\pi A}{2+\sqrt{A^2+4}},\quad A = \frac{2b}{c} = " + f"{F['ARe']:.1f}", font_size=34),
            MathTex(r"N = L\,x_r", font_size=36, color=YELLOW),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).to_edge(RIGHT, buff=0.9).shift(UP * 1.4)
        for e in eqs:
            self.play(Write(e), run_time=1.0)
        hint = note(r"the hull acts as an end plate, so each fin works like one twice as tall ($A = 2b/c$)", 28).to_edge(DOWN, buff=1.9)
        self.play(FadeIn(hint))
        vals = MathTex(rf"\delta = {F['delta']}^\circ:\quad a = {F['a']:.2f}\ /\text{{rad}},\ L = {F['Lr']:.0f}\ \text{{N}},\ N = {F['Lr']:.0f}\cdot{F['xr']:.2f} = {F['Nr']:.0f}\ \text{{N\,m}}",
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
            r = Line(tail, tail + 0.7 * np.array([np.cos(a - F["delta"] * DEGREES), np.sin(a - F["delta"] * DEGREES), 0]), color=ORANGE_, stroke_width=9)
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
            one(rf"$m_\text{{eff}} = {F['mTurn']:.0f}$ kg: the sub still moves nose-first, so the forward mass counts (next part)", 28, GREY_),
            one(r"$g_t$: side force on the whole sub over the rudder lift; 2 is our guess, 1 means no help", 28, GREY_),
            one(rf"$R = {F['Rmin']:.1f}$ m with $g_t = 2$, or {F['Rmin1']:.1f} m with $g_t = 1$; the slalom asks for {F['Rreq']:.1f} m", 32, YELLOW),
        )
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18).to_edge(DOWN, buff=0.62).to_edge(LEFT, buff=0.6)
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.7); self.wait(0.6)
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5Mass(Scene):
    """Which added mass counts in a turn? The momentum lies along the hull, and turning only changes its direction."""
    def construct(self):
        chapter(self, "Part 2", r"A trap: which mass counts in a turn?")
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


class E5Size(Scene):
    def construct(self):
        chapter(self, "Part 3", r"How big should the rudders be?")
        rud = E["rud"]
        s, n = P["poleGap"], P["poles"]
        sx = 11.0 / ((n - 1) * s + s); x0 = -5.5 + sx * s / 2; ex = 6.5; y0 = 1.9
        poles = VGroup(*[Dot([x0 + sx * s * i, y0, 0], color=WHITE, radius=0.07) for i in range(n)])
        self.play(LaggedStart(*[FadeIn(p, scale=2) for p in poles], lag_ratio=0.05))
        span = ValueTracker(0.10)
        get = lambda key: lerp_list([(q["span"], q[key]) for q in rud], key, span.get_value())
        at = lambda sp, key: lerp_list([(q["span"], q[key]) for q in rud], key, sp)
        A_req = rud[0]["A"]
        req = DashedVMobject(ParametricFunction(lambda x: np.array([x0 + sx * x, y0 + ex * sx * A_req * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2], color=GREY_, stroke_width=2), num_dashes=120)
        # the path drawn is the cautious case: the hull adds nothing to the rudders (g_t = 1)
        path = always_redraw(lambda: ParametricFunction(lambda x: np.array([x0 + sx * x, y0 + ex * sx * get("Ause1") * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2],
                                                         color=BLUE_ if get("clear1") >= P["poleClear"] - 1e-3 else YELLOW, stroke_width=3))
        self.play(Create(req), run_time=1.2)
        self.play(FadeIn(path))
        rl = Tex(r"needed path (0.5 m clearance)", font_size=27, color=GREY_).next_to(poles, UP, buff=0.55).align_to(poles, LEFT)
        self.play(FadeIn(rl))

        eq = MathTex(r"R_\text{min} = \frac{2\,m_\text{eff}}{\rho\, g_t\, n_r\, S\, C_L}", r"\qquad S = \text{span}\times\text{chord}", font_size=40).shift(UP * 0.15)
        self.play(Write(eq))
        cap = lambda t, c=GREY_, fs=28: Tex(t, font_size=fs, color=c).next_to(eq, DOWN, buff=0.22).set_x(0)
        ok = cap(r"$g_t$ is a guess: how much the hull helps its rudders. So check both ends.")
        self.play(FadeIn(ok))
        self.wait(1.2)
        # rudder drawing that grows
        chord = 0.20
        rudder = always_redraw(lambda: Rectangle(width=chord * 5, height=span.get_value() * 5, fill_color=ORANGE_, fill_opacity=1, stroke_color=WHITE, stroke_width=2).move_to([-5.2, -2.75, 0], aligned_edge=DOWN))
        base = Line([-5.9, -2.75, 0], [-4.5, -2.75, 0], color=GREY_)  # low enough that the 24 cm rudder doesn't reach the caption
        rlab = always_redraw(lambda: Tex(rf"{span.get_value()*100:.0f} $\times$ 20 cm", font_size=28).next_to(base, DOWN, buff=0.15))
        self.play(Create(base), FadeIn(rudder), FadeIn(rlab))

        def ro(label, fn, d, unit, col=WHITE):
            lab = Tex(label, font_size=29, color=GREY_)
            num = DecimalNumber(fn(), num_decimal_places=d, font_size=38, color=col)
            num.add_updater(lambda m: m.set_value(fn()))
            u = Tex(unit, font_size=28, color=GREY_)
            return VGroup(lab, num, u)
        rows = VGroup(ro(r"turn radius needed", lambda: rud[0]["Rreq"], 1, r"m"),
                      ro(r"possible if the hull helps ($g_t = 2$)", lambda: get("Rmin"), 1, r"m", BLUE_),
                      ro(r"possible if it adds nothing ($g_t = 1$)", lambda: get("Rmin1"), 1, r"m", YELLOW),
                      ro(r"pole clearance in that cautious case", lambda: max(0, get("clear1")), 2, r"m", YELLOW),
                      ro(r"200 m time", lambda: get("spr"), 1, r"s"))
        for rw in rows:
            rw[1].next_to(rw[0], RIGHT, buff=0.3); glue(rw[2], rw[1])
            rw[2].add_updater(lambda m, rw=rw: glue(m, rw[1]))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([1.2, -2.2, 0])
        col = max(rw[0].get_right()[0] for rw in rows) + 0.3  # numbers in one column, left-aligned
        for rw in rows:
            rw[1].align_to([col, 0, 0], LEFT)
            glue(rw[2], rw[1])
        self.play(FadeIn(rows))
        self.wait(0.6)
        self.play(span.animate.set_value(0.15), run_time=2.5, rate_func=smooth)
        self.play(Transform(ok, cap(rf"today, 15 cm: fine if the hull helps, only {at(0.15, 'clear1'):.2f} m of clearance if it does not", YELLOW)))
        self.wait(2.5)
        new = cap(r"17 cm: the full 0.5 m, even if the hull adds nothing", BLUE_)
        self.play(FadeOut(ok), span.animate.set_value(0.17), run_time=1.5, rate_func=smooth); self.play(FadeIn(new)); ok = new
        self.wait(2)
        new = cap(r"bigger still: no gain in the slalom, only extra drag on the 200 m")
        self.play(FadeOut(ok), span.animate.set_value(0.24), run_time=2); self.play(FadeIn(new)); ok = new
        self.wait(1.8)
        self.play(FadeOut(ok), span.animate.set_value(0.17), run_time=1.5)
        self.play(FadeIn(cap(rf"Pick $\approx$17\,cm $\times$ 20\,cm: {at(0.17, 'spr') - at(0.15, 'spr'):.1f} s slower on the 200 m, safe either way.", YELLOW, 32)))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(BLUE_, r"The rudder swings the tail out; the angled hull is pushed into the turn"),
                 (ORANGE_, r"In a turn the forward mass counts, not the sideways one"),
                 (YELLOW, rf"The tightest turn does not depend on speed: {F['Rmin']:.0f} to {F['Rmin1']:.0f} m, measure it"),
                 (AQUA_, r"Rudders of 17 $\times$ 20 cm clear the slalom poles even in the cautious case")])
