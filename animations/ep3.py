"""Episode 3 of 8: viscous drag."""
from common import *

A = data("data8")
V0, D0 = A["vSus"], A["d"]
CUR = np.array(A["curves"])          # v, hull, allowance, hub, holes+fins, total

class E3Title(Scene):
    def construct(self):
        episode_title(self, 3, r"what the water takes, and which part of it we can trust")


class E3Skin(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Water sticks to the skin")
        eq = MathTex(r"D", r"=", r"\tfrac12\,\rho_w", r"C_D", r"S_w", r"u^2", font_size=48).move_to([1.4, 2.6, 0])
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        b1 = SurroundingRectangle(eq[4], color=AQUA_, buff=0.08)
        t1 = Tex(rf"$S_w = {C['Sw']:.1f}$ m$^2$: every bit of wet skin", font_size=30, color=AQUA_).next_to(eq, DOWN, buff=0.3)
        self.play(Create(b1), FadeIn(t1)); self.wait(1.2)
        b2 = SurroundingRectangle(eq[3], color=ORANGE_, buff=0.08)
        t2 = Tex(r"$C_D$ starts with friction, and friction depends on size and speed", font_size=30, color=ORANGE_).move_to(t1)
        self.play(ReplacementTransform(b1, b2), FadeOut(t1), FadeIn(t2))
        cf = MathTex(r"C_f = \frac{0.075}{(\log_{10} Re - 2)^2}", r"\qquad Re = \frac{uL}{\nu}", font_size=38).move_to([-3.35, 0.75, 0])
        lab = note(r"ITTC-1957 friction line, used for ships", 28).next_to(cf, DOWN, buff=0.2)
        self.play(Write(cf), FadeIn(lab))
        ax = Axes(x_range=[5, 8, 1], y_range=[0, 0.008, 0.002], x_length=4.4, y_length=2.6,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22},
                  y_axis_config={"decimal_number_config": {"num_decimal_places": 3}}).move_to([3.6, -0.3, 0])
        ax.add_coordinates()
        xl = MathTex(r"\log_{10} Re", font_size=28, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = MathTex(r"C_f", font_size=28, color=GREY_).next_to(ax.y_axis, UP, buff=0.1)
        curve = ax.plot_line_graph([q[0] for q in D["cf"]], [q[1] for q in D["cf"]], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        self.play(Create(ax), FadeIn(xl, yl)); self.play(Create(curve), run_time=1.3)
        lre = np.log10(D["ReSus"]); cfv = 0.075 / (lre - 2) ** 2
        dot = Dot(ax.c2p(lre, cfv), color=WHITE, radius=0.08)
        dl = VGroup(Tex(rf"Isurus at {R['vSus']:.2f} m/s", font_size=27), Tex(rf"$C_f = {cfv:.4f}$", font_size=27)).arrange(DOWN, aligned_edge=LEFT, buff=0.08).move_to(ax.c2p(7.0, 0.0066))
        self.play(FadeIn(dot, scale=2), FadeIn(dl)); self.wait(1.2)
        ff = VGroup(Tex(rf"$\times\ {C['ffHull']:.2f}$ for the shape of the hull (Hoerner)", font_size=29),
                    Tex(rf"smooth hull: $C_D = {cfv * C['ffHull']:.4f}$", font_size=31, color=ORANGE_),
                    Tex(rf"whole flooded sub: $C_D = {R['drag']['total'] / (0.5 * C['rho'] * R['vSus'] ** 2 * C['Sw']):.3f}$ in our model", font_size=31, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([-3.2, -1.55, 0])
        for f_ in ff:
            self.play(FadeIn(f_, shift=RIGHT * 0.15), run_time=0.8); self.wait(0.7)
        n = note(r"the skin explains only a third: holes, hub, fins and the water sloshing inside make the rest", 28).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3Speed(Scene):
    def construct(self):
        chapter(self, "Part 2", r"Drag grows almost with speed squared")
        eq = MathTex(r"D", r"\propto", rf"u^{{{A['exponent']:.2f}}}", font_size=46).to_edge(UP, buff=1.0).shift(RIGHT * 1.6)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        n1 = note(rf"doubling the speed multiplies the drag by about ${2 ** A['exponent']:.1f}$ (local slope at cruise)", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0, 2.4, 0.4], y_range=[0, 150, 50], x_length=7.2, y_length=3.6,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 24,
                               "decimal_number_config": {"num_decimal_places": 0}},
                  x_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 2.2 + DOWN * 0.9)
        xl = Tex(r"speed $u$ (m/s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"N", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        self.play(Create(ax), FadeIn(xl, yl))
        def line(col, color, w=4):
            m = VMobject(color=color, stroke_width=w)
            m.set_points_as_corners([ax.c2p(r[0], r[col] if col != 9 else r[3] + r[4]) for r in CUR])
            return m
        rest = VMobject(color=GREY_, stroke_width=4)
        rest.set_points_as_corners([ax.c2p(r[0], r[3] + r[4]) for r in CUR])
        series = [(line(5, WHITE, 5), r"total", WHITE, CUR[-1, 5]), (line(2, YELLOW), r"flooded-hull allowance", YELLOW, CUR[-1, 2]),
                  (line(1, ORANGE_), r"hull friction and form", ORANGE_, CUR[-1, 1]), (rest, r"hub, holes, fins", GREY_, CUR[-1, 3] + CUR[-1, 4])]
        for m, name, col, yend in series:
            lab = Tex(name, font_size=27, color=col).next_to(ax.c2p(2.4, yend), RIGHT, buff=0.15)
            self.play(Create(m), FadeIn(lab), run_time=1.3)
        vl = DashedLine(ax.c2p(V0, 0), ax.c2p(V0, D0["total"]), color=YELLOW, stroke_width=3)
        dot = Dot(ax.c2p(V0, D0["total"]), color=WHITE, radius=0.09)
        rd = Tex(rf"cruise {V0:.2f} m/s: $D = {D0['total']:.1f}$ N", font_size=30, color=YELLOW).next_to(ax.c2p(V0, D0["total"]), UL, buff=0.1).shift(LEFT * 0.15)
        self.play(Create(vl), FadeIn(dot), FadeIn(rd))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3Power(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Speed costs power")
        eq = MathTex(r"P_\text{drag}", r"=", r"D\,u", font_size=46).to_edge(UP, buff=1.0).shift(RIGHT * 1.6)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        n1 = note(r"the power that actually pushes the sub against the water", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))
        Pmax = float(np.max(CUR[:, 5] * CUR[:, 0]))
        ax = Axes(x_range=[0, 2.4, 0.4], y_range=[0, 400, 100], x_length=6.6, y_length=3.7,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 24,
                               "decimal_number_config": {"num_decimal_places": 0}},
                  x_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 2.85 + DOWN * 0.9)
        xl = Tex(r"speed $u$ (m/s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"W", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12)
        curve = VMobject(color=BLUE_, stroke_width=5)
        curve.set_points_as_corners([ax.c2p(r[0], r[5] * r[0]) for r in CUR])
        self.play(Create(ax), FadeIn(xl, yl)); self.play(Create(curve), run_time=1.6)
        v1, p0 = V0, A["Pdrag"]
        v2 = 1.1 * V0; p1 = A["P10"] * p0
        d0, d1 = Dot(ax.c2p(v1, p0), color=YELLOW, radius=0.09), Dot(ax.c2p(v2, p1), color=ORANGE_, radius=0.09)
        h0 = DashedLine(ax.c2p(0, p0), ax.c2p(v1, p0), color=YELLOW, stroke_width=2)
        h1 = DashedLine(ax.c2p(0, p1), ax.c2p(v2, p1), color=ORANGE_, stroke_width=2)
        self.play(FadeIn(d0), Create(h0)); self.play(FadeIn(d1), Create(h1))
        g = VGroup(Tex(rf"cruise: $D u = {p0:.0f}$ W", font_size=30, color=YELLOW),
                   Tex(rf"$10\,\%$ faster: ${p1:.0f}$ W ($+{(A['P10'] - 1) * 100:.0f}\,\%$)", font_size=30, color=ORANGE_),
                   Tex(rf"pilot: {A['Ppilot']:.0f} W; {p0:.0f} W ({100 * p0 / A['Ppilot']:.0f}\,\%) fights drag", font_size=28),
                   Tex(r"the drivetrain and the propeller take the rest", font_size=27, color=GREY_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        g.move_to([3.6, 0.2, 0]); g.align_to([1.25, 0, 0], LEFT)
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.9); self.wait(0.7)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3Guess(Scene):
    def construct(self):
        chapter(self, "Part 4", r"The part we cannot trust")
        tot = D0["total"]
        rest = tot - D0["hull"] - D0["allow"]
        parts = [(D0["hull"], ORANGE_, r"hull friction and form", rf"{100 * D0['hull'] / tot:.0f}\,\% (textbook formulas)"),
                 (D0["allow"], YELLOW, r"flooded-hull allowance", rf"{100 * D0['allow'] / tot:.0f}\,\% (a guess, $\Delta C_d = {A['p']['dCd']:.2f}$)"),
                 (rest, GREY_, r"hub, holes, fins", rf"{100 * rest / tot:.0f}\,\%")]
        sc, x = 11.0 / tot, -5.5
        head = Tex(rf"drag at cruise, {tot:.1f} N", font_size=30).move_to([0, 2.45, 0])
        self.play(FadeIn(head))
        segs = VGroup()
        for v, col, _, _ in parts:
            r = Rectangle(width=v * sc, height=0.5, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x + v * sc / 2, 1.8, 0]); x += v * sc; segs.add(r)
        self.play(LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.4), run_time=2)
        tags = VGroup(*[VGroup(Tex(t1, font_size=27, color=c), Tex(t2, font_size=27, color=GREY_)).arrange(DOWN, buff=0.06).next_to(seg, DOWN, buff=0.15)
                        for seg, (_, c, t1, t2) in zip(segs, parts)])
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tags], lag_ratio=0.3))
        cols = [-3.8, -0.8, 2.4]
        hdr = VGroup(MathTex(r"\Delta C_d", font_size=32, color=GREY_).move_to([cols[0], -0.3, 0]),
                     Tex(r"cruise speed", font_size=28, color=GREY_).move_to([cols[1], -0.3, 0]),
                     Tex(r"200 m", font_size=28, color=GREY_).move_to([cols[2], -0.3, 0]))
        self.play(FadeIn(hdr))
        rows = VGroup()
        for i, d in enumerate(A["sweep"]):
            y = -0.85 - 0.45 * i
            model = abs(d["dCd"] - A["p"]["dCd"]) < 1e-9
            col = YELLOW if model else WHITE
            rows.add(VGroup(Tex(rf"{d['dCd']:.2f}" + (r"\ (model)" if model else ""), font_size=30, color=col).move_to([cols[0], y, 0]),
                            Tex(rf"{d['v']:.2f} m/s", font_size=30, color=col).move_to([cols[1], y, 0]),
                            Tex(rf"{d['spr']:.0f} s", font_size=30, color=col).move_to([cols[2], y, 0])))
        self.play(LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.5), run_time=3)
        n = note(r"one guessed number moves the 200 m by almost a minute: measure it", 27).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


def sub_img(width, center):
    """real Isurus render, nose left, prop right. Returns Group(axis_ref, image); axis_ref spans nose tip to prop hub."""
    img = ImageMobject(f"{HERE}/img/render_flip.png").scale_to_fit_width(width).move_to(center)
    cx, cy = img.get_center()[0], img.get_center()[1]
    ref = Line([cx - width / 2 + width * 0.015, cy, 0], [cx + width / 2 - width * 0.012, cy, 0], stroke_opacity=0)
    return Group(ref, img)


def tophat():
    return VGroup(RoundedRectangle(width=0.75, height=0.46, corner_radius=0.08, color=WHITE, fill_color=GREY_, fill_opacity=1, stroke_width=2).move_to([3.82, 0, 0]),
                  Circle(radius=0.11, color=ORANGE_, stroke_width=4).move_to([4.3, 0, 0]))


def cone():
    return VGroup(Polygon([3.45, 0.23, 0], [4.35, 0.02, 0], [4.35, -0.02, 0], [3.45, -0.23, 0], color=WHITE, fill_color=GREY_, fill_opacity=1, stroke_width=2),
                  VectorizedPoint([4.35, 0, 0]))


class E3Tail(Scene):
    def construct(self):
        chapter(self, "Part 5", r"Four seconds from one part")
        sub = sub_img(7.0, [-1.3, 1.2, 0])
        hub = sub[0].get_right()
        hat = tophat().scale(0.8); hat.shift(hub + RIGHT * 0.02 - hat[0].get_left())
        self.play(FadeIn(sub, shift=RIGHT * 0.5), run_time=1.2)
        self.bring_to_back(sub)
        self.play(FadeIn(hat))
        hl = Tex(r"top-hat tow bearing (D47): needed for bollard pull", font_size=28, color=GREY_).move_to([2.75, 2.95, 0])
        self.play(FadeIn(hl))
        # wake swirl behind the hat
        swirl = VGroup(*[Arc(radius=0.12 + 0.05 * i, start_angle=0, angle=PI * 1.4, color=ORANGE_, stroke_width=2).move_to(hat.get_right() + RIGHT * (0.35 + 0.28 * i) + UP * 0.05 * (-1) ** i) for i in range(4)])
        self.play(LaggedStart(*[Create(s) for s in swirl], lag_ratio=0.2), run_time=1.2)
        e1 = MathTex(r"D_\text{hub} = \tfrac12 \rho u^2 \,(C_dA)_\text{hub}", font_size=42).shift(DOWN * 0.4)
        self.play(Write(e1))
        th, co = E["hub"]["tophat"], E["hub"]["cone"]
        q = 0.5 * C["rho"] * th["v"] ** 2
        vals = VGroup(MathTex(r"(C_dA)_\text{hub} = 0.0045\ \text{m}^2", font_size=36), MathTex(rf"\Rightarrow\ D_\text{{hub}} = {th['drag']['hub']:.1f}\ \text{{N}}", font_size=36, color=ORANGE_)).arrange(RIGHT, buff=0.4).next_to(e1, DOWN, buff=0.4)
        self.play(FadeIn(vals))
        self.wait(1.5)
        cn = cone().scale(0.8); cn.shift(hub + RIGHT * 0.02 - cn[0].get_left())
        hl2 = Tex(r"for racing: swap in a faired tail cone (same ball-lock pin)", font_size=28, color=YELLOW).move_to(hl)
        vals2 = VGroup(MathTex(r"(C_dA)_\text{hub} = 0.0006\ \text{m}^2", font_size=36), MathTex(rf"\Rightarrow\ D_\text{{hub}} = {0.5*C['rho']*co['v']**2*0.0006:.1f}\ \text{{N}}", font_size=36, color=AQUA_)).arrange(RIGHT, buff=0.4).move_to(vals)
        self.play(Transform(hat, cn), FadeOut(swirl), Transform(hl, hl2), Transform(vals, vals2), run_time=1.5)
        self.wait(0.6)
        # result bars
        res = VGroup(
            Tex(rf"cruise speed: {th['v']:.2f} $\to$ {co['v']:.2f} m/s", font_size=34),
            Tex(rf"200 m: {th['spr']:.1f} $\to$ {co['spr']:.1f} s \quad (${co['spr']-th['spr']:.1f}$ s)", font_size=40, color=AQUA_),
            Tex(rf"50 m: {th['acc']:.1f} $\to$ {co['acc']:.1f} s", font_size=34)).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.5)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in res], lag_ratio=0.3))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(ORANGE_, rf"Drag grows like $u^{{{A['exponent']:.1f}}}$: power like $u^{{{A['exponent'] + 1:.1f}}}$"),
                 (BLUE_, rf"$10\,\%$ more speed needs about ${(A['P10'] - 1) * 100:.0f}\,\%$ more power"),
                 (YELLOW, rf"Half the drag is a guess ($\Delta C_d = {A['p']['dCd']:.2f}$): measure it"),
                 (AQUA_, rf"Race with a tail cone: {-A['cone']['sprDelta']:.0f} s on the 200 m")])
