"""Episode 1 of 8: gravity and buoyancy. Parts and positions from ledger6.json (Fusion model and trim ledger, sources inside)."""
from common import *

RHO_W = 998.0            # kg/m^3, fresh water (mass-properties doc)
RHO_FOAM = 80.0          # kg/m^3, the ledger's foam placeholder
FUSION_ROWS = [tuple(r) for r in L6["fusion_rows"]]
FUSION_TOTAL = L6["fusion_total"]
FUSION_OTHER = FUSION_TOTAL - sum(v for _, v in FUSION_ROWS)   # the other 13 parts (table rounding included)
LED = L6["ledger"]
INTERNALS_N = L6["internals_N"]   # review estimate: Fusion internals (net about 6.6 kg sinking)
FOAM_L = L6["foam_L"]             # litres, review estimate to reach the target
PARTS = L6["parts"]                # name, volume (L), mass (kg), distance from the nose tip (cm)

class E1Title(Scene):
    def construct(self):
        episode_title(self, 1, r"what floats, what sinks, and where the forces act")


class E1Parts(Scene):
    def construct(self):
        chapter(self, "Part 1", r"A flooded sub: only the solid parts count")
        eq = MathTex(r"F_\text{net}", r"=", r"g\sum_i\left(\rho_w V_i - m_i\right)", font_size=44).to_edge(UP, buff=1.0).shift(RIGHT * 1.6)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        n1 = note(r"the water inside cancels: only each part's own volume $V_i$ and mass $m_i$ count", 27).next_to(eq, DOWN, buff=0.15)
        self.play(FadeIn(n1))

        # waterfall: every part pushes the running total towards "floats" (right, +) or "sinks" (left, -), the same signs as the formula
        rows = sorted([(n, -v) for n, v in FUSION_ROWS + [("13 other parts", FUSION_OTHER)]], key=lambda r: -r[1])
        steps, c = [], 0.0
        for name, v in rows:
            steps.append((name, v, c, c + v)); c += v
        lo = min(0.0, *[min(s[2], s[3]) for s in steps]); hi = max(0.0, *[max(s[2], s[3]) for s in steps])
        sc = 7.2 / (hi - lo)
        X = lambda k: -1.9 + (k - lo) * sc
        y0, dy, h = 0.75, 0.40, 0.28
        zero = Line([X(0), y0 + 0.3, 0], [X(0), y0 - dy * len(steps) - 0.46, 0], color=GREY_, stroke_width=2)
        floats = Tex(r"floats $\rightarrow$", font_size=27, color=BLUE_).next_to([X(0), y0 + 0.42, 0], RIGHT, buff=0.15)
        sinks = Tex(r"$\leftarrow$ sinks", font_size=27, color=ORANGE_).next_to([X(0), y0 + 0.42, 0], LEFT, buff=0.15)
        unit = Tex(r"net lift in water, kg", font_size=27, color=GREY_).next_to(floats, RIGHT, buff=0.9)
        self.play(Create(zero), FadeIn(floats, sinks, unit))

        groups, links = [], []
        for i, (name, v, c0, c1) in enumerate(steps):
            yy = y0 - dy * i
            col = BLUE_ if v > 0 else ORANGE_
            lab = Tex(name, font_size=27).move_to([-6.5, yy, 0], aligned_edge=LEFT)
            bar = Rectangle(width=abs(v) * sc, height=h, stroke_width=0, fill_color=col, fill_opacity=1)
            bar.move_to([(X(c0) + X(c1)) / 2, yy, 0])
            val = Tex(f"${v:+.2f}$", font_size=27, color=col)
            val.next_to(bar, LEFT if v < 0 else RIGHT, buff=0.12)
            groups.append(AnimationGroup(FadeIn(lab, shift=RIGHT * 0.2), GrowFromEdge(bar, RIGHT if v < 0 else LEFT), FadeIn(val)))
            if i:   # dotted link from the previous bar's end to this bar's start
                links.append(DashedLine([X(c0), yy + dy - h / 2, 0], [X(c0), yy + h / 2, 0], color=GREY_, stroke_width=1.5, dash_length=0.06))
        self.play(LaggedStart(*groups, lag_ratio=0.3), LaggedStart(*[FadeIn(l) for l in links], lag_ratio=0.3, run_time=3.4), run_time=5)

        # the total: from zero to where the running sum ended
        yt = y0 - dy * len(steps) - 0.28
        tbar = Rectangle(width=abs(c) * sc, height=h + 0.06, stroke_width=0, fill_color=YELLOW, fill_opacity=1).move_to([(X(0) + X(c)) / 2, yt, 0])
        tl = Tex(rf"total, {L6['n_parts']} modelled parts", font_size=27, color=YELLOW).move_to([-6.5, yt, 0], aligned_edge=LEFT)
        tv = Tex(rf"${-FUSION_TOTAL:+.2f}$ kg: it sinks", font_size=30, color=YELLOW).next_to(tbar, RIGHT, buff=0.2)
        tlink = DashedLine([X(c), y0 - dy * (len(steps) - 1) - h / 2, 0], [X(c), yt + h / 2, 0], color=GREY_, stroke_width=1.5, dash_length=0.06)
        self.play(FadeIn(tlink), FadeIn(tl, shift=RIGHT * 0.2), GrowFromEdge(tbar, RIGHT), run_time=1.2)
        self.play(FadeIn(tv, shift=RIGHT * 0.2))
        n2 = note(r"not in yet: air cylinders, Seabike drive unit, pilot (Fusion model, 2 Dec)", 27).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n2))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E1Slices(Scene):
    """The slide's integral: weight and buoyancy added up slice by slice from nose to tail."""
    def construct(self):
        chapter(self, "Part 2", r"Slice by slice")
        eq = MathTex(r"m\,a_z", r"=", r"B - mg", r"=", r"\rho_w g\int a_b(x)\,dx", r"-", r"g\int \rho_s(x)\,a_s(x)\,dx", font_size=38).move_to([1.2, 2.75, 0])
        eq[4].set_color(BLUE_); eq[6].set_color(ORANGE_)
        self.play(Write(eq), run_time=1.8)
        Xc = lambda cm: -5.6 + 11.0 * cm / 280.0
        yh, w, h = 1.15, Xc(260) - Xc(0), 1.5
        hull = Ellipse(width=w, height=h, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).move_to([(Xc(0) + Xc(260)) / 2, yh, 0])
        half = lambda cm: h / 2 * np.sqrt(max(0.0, 1 - ((cm - 130) / 130) ** 2))
        cuts = VGroup(*[Line([Xc(c), yh - half(c), 0], [Xc(c), yh + half(c), 0], color=GREY_, stroke_width=1.5) for c in range(20, 260, 20)])
        self.play(FadeIn(hull)); self.play(LaggedStart(*[Create(c) for c in cuts], lag_ratio=0.05), run_time=1.0)
        s = Rectangle(width=Xc(100) - Xc(80), height=2 * half(90), stroke_width=0, fill_color=YELLOW, fill_opacity=0.55).move_to([Xc(90), yh, 0])
        dx = MathTex(r"dx", font_size=30, color=YELLOW).next_to(s, DOWN, buff=0.12).shift(LEFT * 0.45)
        up = Arrow([Xc(90), yh + 0.1, 0], [Xc(90), yh + 1.15, 0], buff=0, color=BLUE_, stroke_width=5)
        dn = Arrow([Xc(90), yh - 0.1, 0], [Xc(90), yh - 1.15, 0], buff=0, color=ORANGE_, stroke_width=5)
        lu = Tex(r"water pushed aside: $a_b$", font_size=27, color=BLUE_).next_to(up.get_end(), RIGHT, buff=0.15).shift(DOWN * 0.08)
        ld = Tex(r"solid parts: $a_s$, density $\rho_s$", font_size=27, color=ORANGE_).next_to(dn.get_end(), RIGHT, buff=0.15).shift(UP * 0.08)
        self.play(FadeIn(s, dx)); self.play(GrowArrow(up), FadeIn(lu)); self.play(GrowArrow(dn), FadeIn(ld)); self.wait(1.6)
        self.play(FadeOut(s, dx, up, dn, lu, ld))

        # net lift of every 20 cm slice: each part at its own centre, the hull skin spread over the length
        n = 14
        net = np.zeros(n)
        skin = np.array([half(20 * i + 10) if i < 13 else 0.0 for i in range(n)]); skin /= skin.sum()
        for name, v, m, x in PARTS:
            k = RHO_W / 1000 * v - m
            net += k * skin if name == "Hull laminate" else 0
            if name != "Hull laminate":
                net[int(x // 20)] += k
        run = np.cumsum(net)
        y0, sc = -1.75, 0.55
        axis = Line([Xc(0), y0, 0], [Xc(280), y0, 0], color=GREY_, stroke_width=2)
        nose = Tex(r"nose", font_size=27, color=GREY_).next_to(axis.get_start(), LEFT, buff=0.12)
        tail = Tex(r"tail", font_size=27, color=GREY_).next_to(axis.get_end(), RIGHT, buff=0.12)
        cap = Tex(r"net lift of each slice (kg): up floats, down sinks", font_size=27, color=GREY_).move_to([-2.35, y0 + 1.45, 0])
        bars = VGroup(*[Rectangle(width=0.52, height=max(0.02, abs(v) * sc), stroke_width=0, fill_color=BLUE_ if v > 0 else ORANGE_, fill_opacity=1).move_to([Xc(20 * i + 10), y0 + v * sc / 2, 0]) for i, v in enumerate(net)])
        self.play(Create(axis), FadeIn(nose, tail, cap))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN if v > 0 else UP) for b, v in zip(bars, net)], lag_ratio=0.12), run_time=2.2)
        pts = [[Xc(0), y0, 0]] + [[Xc(20 * i + 20), y0 + r_ * sc, 0] for i, r_ in enumerate(run)]
        line = VMobject(color=YELLOW, stroke_width=5).set_points_as_corners(pts)
        rl = Tex(r"running sum", font_size=28, color=YELLOW).move_to([Xc(150), y0 + 0.85, 0])
        self.play(Create(line), FadeIn(rl), run_time=2.4)
        tot = Tex(rf"at the tail: ${run[-1]:+.1f}$ kg, the same total as in Part 1", font_size=30, color=YELLOW).move_to([0.6, -3.42, 0])
        self.play(FadeIn(tot)); self.wait(1.8)
        # the same slices, weighted by their place, give G and B; and what one kilogram does
        V_ = sum(p[1] for p in PARTS); M_ = sum(p[2] for p in PARTS)
        xg, xb = sum(p[2] * p[3] for p in PARTS) / M_, sum(p[1] * p[3] for p in PARTS) / V_
        gb = one(rf"weighted by their place $x$, the same slices give $G$ at {xg:.0f} cm and $B$ at {xb:.0f} cm from the nose", 29).move_to([0, -3.42, 0])
        self.play(FadeOut(tot), FadeIn(gb)); self.wait(2.4)
        sk = X["sink"]
        k1 = one(rf"and the left side: 1 kg too heavy, $a_z = 9.81\ \text{{N}} / {sk['m']:.0f}\ \text{{kg}} = {sk['a']:.2f}$ m/s$^2$, about {sk['z10']:.1f} m deeper after 10 s (no drag)", 29, AQUA_).move_to([0, -3.42, 0])
        self.play(FadeOut(gb), FadeIn(k1)); self.wait(3.2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E1Foam(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Foam trims the rest")
        lift = (RHO_W - RHO_FOAM) / 1000.0
        eq = MathTex(r"1\ \text{L of foam}", r"\Rightarrow", rf"(998 - {RHO_FOAM:.0f})\ \text{{g}} = {lift:.2f}\ \text{{kg}} = {lift*G0:.1f}\ \text{{N of lift}}", font_size=38).to_edge(UP, buff=1.25)
        eq[2].set_color(BLUE_)
        self.play(Write(eq))
        n0 = note(r"foam density $80\ \text{kg/m}^3$ is the ledger's placeholder", 27).next_to(eq, DOWN, buff=0.2)
        self.play(FadeIn(n0))
        lo, hi, sc, y = -50.0, 40.0, 10.4 / 90.0, -0.6
        X = lambda n: -5.2 + (n - lo) * sc
        axis = Line([X(lo), y, 0], [X(hi), y, 0], color=GREY_, stroke_width=3)
        ticks = VGroup(*[Line([X(t), y - 0.08, 0], [X(t), y + 0.08, 0], color=GREY_) for t in range(-40, 41, 10)])
        tl = VGroup(*[Tex(str(t), font_size=27, color=GREY_).next_to([X(t), y, 0], DOWN, buff=0.15) for t in (-40, -20, 0, 20, 40)])
        un = Tex(r"net buoyancy (N), positive floats", font_size=27, color=GREY_).next_to(axis, DOWN, buff=0.75)
        band = Rectangle(width=(LED["hi"] - LED["lo"]) * sc, height=0.7, stroke_width=0, fill_color=AQUA_, fill_opacity=0.45).move_to([X((LED["lo"] + LED["hi"]) / 2), y + 0.4, 0])
        bl = Tex(rf"target: ${LED['lo']:+d}$ to ${LED['hi']:+d}$ N", font_size=27, color=AQUA_).move_to([X(14), y - 0.95, 0])
        un.move_to([-0.2, y - 1.5, 0])
        self.play(Create(axis), FadeIn(ticks, tl, un), FadeIn(band, bl))
        val = ValueTracker(LED["net"])
        dot = always_redraw(lambda: Dot([X(val.get_value()), y, 0], color=YELLOW, radius=0.12))
        vl = always_redraw(lambda: MathTex(rf"{val.get_value():+.0f}\ \text{{N}}", font_size=36, color=YELLOW).move_to([X(val.get_value()), y + 0.95, 0]))
        self.play(FadeIn(dot), FadeIn(vl))
        s = Tex(rf"ledger v4 today: ${LED['net']:+.1f}$ N, too buoyant", font_size=32).move_to([0, -2.6, 0])
        self.play(FadeIn(s)); self.wait(1.5)
        s2 = Tex(rf"add the internals ($\approx {L6['internals_kg']}$ kg, an estimate): they weigh more than they displace", font_size=30, color=ORANGE_).move_to(s)
        self.play(Transform(s, s2), val.animate.set_value(LED["net"] + INTERNALS_N), run_time=3)
        self.wait(1)
        s3 = Tex(rf"now {FOAM_L:.1f} L more foam (estimate) brings it back: $\approx +{L6['target_N']}$ N", font_size=30, color=AQUA_).move_to(s)
        self.play(Transform(s, s3), val.animate.set_value(12.0), run_time=3)
        n1 = note(r"every part added moves this number, so the ledger is only as good as its inputs", 27).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(n1)); self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E1Tilt(Scene):
    def construct(self):
        chapter(self, "Part 4", r"A millimetre matters")
        # ---- pitch: side view, then zoom in on the gap between G and B
        hull = Ellipse(width=8.0, height=1.9, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1).move_to([-2.3, 0.4, 0])
        c = hull.get_center()
        Gd = Dot(c + RIGHT * 0.04, color=ORANGE_, radius=0.07)
        Bd = Dot(c + LEFT * 0.04, color=BLUE_, radius=0.07)
        self.play(FadeIn(hull))
        self.play(FadeIn(Gd, Bd))
        ring = Circle(radius=0.3, color=YELLOW, stroke_width=2).move_to(c)
        self.play(Create(ring))
        # zoomed copy of the ring (gap drawn larger, said on screen)
        inset = Circle(radius=1.55, color=YELLOW, stroke_width=2, fill_color="#0d2a52", fill_opacity=1).move_to([4.2, 0.4, 0])
        z1 = Line(ring.get_right() + UP * 0.2, inset.point_at_angle(2.55), color=YELLOW, stroke_width=1.5)
        z2 = Line(ring.get_right() + DOWN * 0.2, inset.point_at_angle(-2.55), color=YELLOW, stroke_width=1.5)
        ic = inset.get_center()
        gB, gG = ic + LEFT * 0.5, ic + RIGHT * 0.5
        iG = Dot(gG, color=ORANGE_, radius=0.1); iB = Dot(gB, color=BLUE_, radius=0.1)
        arrG = Arrow(gG, gG + DOWN * 0.9, buff=0, color=ORANGE_, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        arrB = Arrow(gB, gB + UP * 0.9, buff=0, color=BLUE_, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        gl = MathTex("G", color=ORANGE_, font_size=34).next_to(iG, UP, buff=0.12).shift(RIGHT * 0.15)
        bl = MathTex("B", color=BLUE_, font_size=34).next_to(iB, DOWN, buff=0.12).shift(LEFT * 0.15)
        self.play(Create(z1), Create(z2), FadeIn(inset, scale=0.6), run_time=1.0)
        self.play(FadeIn(iG, iB, gl, bl), GrowArrow(arrG), GrowArrow(arrB))
        zn = note(r"zoomed in: the gap is drawn much larger", 27).next_to(inset, DOWN, buff=0.25)
        self.play(FadeIn(zn))
        t1 = VGroup(Tex(r"along the hull (pitch)", font_size=32),
                    VGroup(Tex(rf"$X_G = {L6['XG']}$ mm", font_size=30, color=ORANGE_), Tex(rf"$X_B = {L6['XB']}$ mm", font_size=30, color=BLUE_)).arrange(RIGHT, buff=0.8),
                    Tex(rf"only {L6['XG'] - L6['XB']:.1f} mm apart: is that level?", font_size=30, color=AQUA_)).arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([-2.3, -2.2, 0])
        self.play(FadeIn(t1))
        self.wait(2)
        # not quite: the sub tips until G hangs straight below B, and B is only BG above G
        tilt = float(np.degrees(np.arctan2(L6["XG"] - L6["XB"], LED["bg_full"])))
        t2 = VGroup(MathTex(rf"\tan\theta = \frac{{{L6['XG'] - L6['XB']:.1f}\ \text{{mm}}}}{{\overline{{BG}} = {LED['bg_full']}\ \text{{mm}}}}\ \Rightarrow\ \theta = {tilt:.1f}^\circ", font_size=36, color=YELLOW),
                    Tex(r"it tips until $G$ hangs under $B$: a millimetre matters", font_size=30)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(t1)
        self.play(FadeOut(t1), FadeIn(t2))
        self.play(Rotate(VGroup(hull, Gd, Bd), -tilt * DEGREES, about_point=c), run_time=1.8)
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E1Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        takeaways(self, [(BLUE_, r"Flooded: only each part's own volume and mass count"),
                 (ORANGE_, r"Add it up slice by slice: the sum says float or sink, and where"),
                 (AQUA_, r"Foam is the trim knob: about 9 N of lift per litre"),
                 (YELLOW, r"Keep $G$ straight below $B$: a millimetre tips the sub by degrees")])
