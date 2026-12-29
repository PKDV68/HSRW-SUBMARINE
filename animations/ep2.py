"""Episode 2 of 8: added mass and inertia. Lamb's coefficients, including the one for a hull that rotates (k')."""
from common import *

A = data("data7")
Q = X["rot"]
RV = A["rho"] * A["Venv"]           # kg, the mass of water the hull displaces

class E2Title(Scene):
    def construct(self):
        episode_title(self, 2, r"the water you have to push along, and swing around")


class E2Water(Scene):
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


class E2Lamb(Scene):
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
                    Tex(rf"{el['m'][1]:.0f} kg moving sideways, {el['m'][2]:.0f} kg moving up or down", font_size=30, color=YELLOW)).arrange(DOWN, buff=0.14).to_edge(DOWN, buff=0.3)
        self.play(FadeOut(n), FadeIn(n2))
        self.wait(4)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E2Rotate(Scene):
    """The third curve of the chart: the water also has to be swung round when the hull rotates end over end."""
    def construct(self):
        chapter(self, "Part 3", r"Turning swings water too")
        eq = MathTex(r"N = \left(I_\text{sub} + I_\text{water}\right)\dot r", r"\qquad I_\text{water} = k'\, I_{\rho V}", font_size=40).to_edge(UP, buff=1.0).shift(RIGHT * 1.5)
        self.play(Write(eq))
        c = np.array([-3.7, 0.35, 0]); th = ValueTracker(0)
        hw = 2.15

        def sub():
            return Ellipse(width=2 * hw, height=2 * hw * A["ba"], color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).rotate(th.get_value() * DEGREES, about_point=ORIGIN).shift(c)

        def push():   # water shoved aside: more towards the ends, opposite at nose and tail, none at the middle
            a = th.get_value() * DEGREES; t, nrm = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); g = VGroup()
            for z in (0.9, 0.65, 0.4):
                for s in (1, -1):
                    o = c + s * z * hw * t + s * nrm * (hw * A["ba"] * np.sqrt(1 - z * z) + 0.08)
                    g.add(Arrow(o, o + s * nrm * (0.95 * z), buff=0, color=AQUA_, stroke_width=4, max_tip_length_to_length_ratio=0.3))
            return g
        body, wat = always_redraw(sub), always_redraw(push)
        self.play(FadeIn(body)); self.play(FadeIn(wat))
        self.play(th.animate.set_value(28), run_time=2.0)
        n1 = VGroup(Tex(r"nose and tail shove water aside,", font_size=28, color=AQUA_), Tex(r"the middle hardly moves any", font_size=28, color=GREY_)).arrange(DOWN, buff=0.1).move_to([-3.7, -2.35, 0])
        self.play(FadeIn(n1))
        ax = Axes(x_range=[0, 1, 0.2], y_range=[0, 1, 0.2], x_length=4.9, y_length=3.3,
                  axis_config={"include_numbers": True, "font_size": 22, "color": GREY_, "include_tip": False, "decimal_number_config": {"num_decimal_places": 1}}).move_to([3.4, 0.2, 0])
        xl = Tex(r"$b/a$ (hull width over length)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12)
        L = np.array(A["lamb"])
        line = lambda pts, col, w: VMobject(color=col, stroke_width=w).set_points_as_corners([ax.c2p(x, y) for x, y in pts])
        old = VGroup(line(L[:, [0, 2]], ORANGE_, 3), line(L[:, [0, 1]], BLUE_, 3)).set_stroke(opacity=0.55)
        lo = VGroup(MathTex(r"k_2", font_size=30, color=ORANGE_).move_to(ax.c2p(0.62, 0.74)), MathTex(r"k_1", font_size=30, color=BLUE_).move_to(ax.c2p(0.86, 0.30)))
        self.play(Create(ax), FadeIn(xl), FadeIn(old, lo))
        kc = line(Q["curve"], YELLOW, 6)
        kl = MathTex(r"k'\ \text{rotation}", font_size=32, color=YELLOW).move_to(ax.c2p(0.2, 0.3))
        self.play(Create(kc), FadeIn(kl), run_time=1.8)
        d = Dot(ax.c2p(A["ba"], Q["k"]), color=WHITE, radius=0.09)
        dl = MathTex(rf"k' = {Q['k']:.2f}", font_size=30).next_to(d, RIGHT, buff=0.15)
        self.play(FadeIn(d, scale=2), FadeIn(dl))
        sp = note(r"a sphere ($b/a = 1$) can spin without moving any water: $k' = 0$", 28).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(sp)); self.wait(2.2)
        self.play(FadeOut(sp, n1))
        r1 = one(rf"{Q['Ib']:.0f} kg\,m$^2$ of sub, pilot and flood water (spread evenly, an assumption) + {Q['Iw']:.0f} kg\,m$^2$ of water outside", 29).move_to([0, -2.42, 0])
        r2 = one(rf"full rudder at cruise ({Q['N']:.0f} N\,m): the first 10$^\circ$ take {Q['t10']:.1f} s, without the water outside {Q['t10dry']:.1f} s", 30, YELLOW).move_to([0, -2.95, 0])
        r3 = note(r"drag left out; our oval hull swings more water in yaw and less in pitch than this round one", 27).move_to([0, -3.48, 0])
        for r_ in (r1, r2, r3):
            self.play(FadeIn(r_, shift=UP * 0.1), run_time=0.8); self.wait(1.2)
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E2Cost(Scene):
    def construct(self):
        chapter(self, "Part 4", r"What it costs")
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


class E2Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(BLUE_, r"Pushing the hull pushes water: extra mass $k\rho V$"),
                 (ORANGE_, rf"Sideways $k_2 = {A['k2']:.2f}$ is about {A['k2'] / A['k1']:.0f} times forward $k_1 = {A['k1']:.2f}$"),
                 (YELLOW, rf"Turning swings water too ($k' = {Q['k']:.2f}$), so the sub answers late"),
                 (AQUA_, r"Going forward, the flood water inside costs far more")])
