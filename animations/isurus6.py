"""Isurus series, episode 6: weight, buoyancy and where the forces act.
Numbers come from claude/ISURUS_Mass_Properties.md (Fusion, 2 Dec 2026), the buoyancy and trim ledger v4 and its review
(9 Dec 2026), and the simulator (propeller torque, via data2.json). Everything not in those sources is computed on screen
from them. The ledger still holds placeholders, so the episode says so."""
import numpy as np
import texpatch  # noqa: F401
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_, E
from isurus2 import takeaways

config.background_color = "#000000"
G0 = 9.81
RHO_W = 998.0            # kg/m^3, fresh water (mass-properties doc)
RHO_FOAM = 80.0          # kg/m^3, the ledger's foam placeholder

import json
from pathlib import Path
L6 = json.load(open(Path(__file__).resolve().parent / "ledger6.json"))   # hand-maintained ledger numbers (source noted inside)
FUSION_ROWS = [tuple(r) for r in L6["fusion_rows"]]
FUSION_TOTAL = L6["fusion_total"]
FUSION_OTHER = FUSION_TOTAL - sum(v for _, v in FUSION_ROWS)   # the other 13 parts (table rounding included)
LED = L6["ledger"]
INTERNALS_N = L6["internals_N"]   # review estimate: Fusion internals (net about 6.6 kg sinking)
FOAM_L = L6["foam_L"]             # litres, review estimate to reach the target
LAY = L6["layup"]
Q_CRUISE, Q_BOLL = E["roll"]["Qcruise"], E["roll"]["Qboll"]


def heel(q, bg):
    return float(np.degrees(np.arcsin(min(1.0, q / (LED["mass"] * G0 * bg)))))


class E6S0Title(Scene):
    def construct(self):
        episode_title(self, 6, r"Weight and buoyancy", r"what floats, what sinks, and where the forces act")


class E6S1Archimedes(Scene):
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


class E6S2Foam(Scene):
    def construct(self):
        chapter(self, "Part 2", r"Foam trims the rest")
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


class E6S3Where(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Where the forces act")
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
        t1 = t2
        self.play(FadeOut(hull, Gd, Bd, ring, inset, z1, z2, iG, iB, gl, bl, arrG, arrB, zn, t1))

        # ---- roll: cross-section that really heels while the propeller torque pushes on it
        centre = np.array([-4.0, 0.0, 0.0])
        d = 0.5     # B above G (drawn much larger than the real BG)
        phi = ValueTracker(0.0)

        def hullgrp():
            a = np.radians(phi.get_value())
            body = Ellipse(width=2.8, height=2.4, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
            hatch = RoundedRectangle(width=0.7, height=0.18, corner_radius=0.05, stroke_width=0, fill_color=GREY_, fill_opacity=1).move_to([0, 1.2, 0])
            fin = Rectangle(width=0.08, height=0.4, stroke_width=0, fill_color=GREY_, fill_opacity=1).move_to([0, -1.4, 0])
            g = VGroup(body, hatch, fin).rotate(a, about_point=ORIGIN).shift(centre)
            return g

        hullr = always_redraw(hullgrp)
        Gd = Dot(centre, color=ORANGE_, radius=0.08)
        Bd = always_redraw(lambda: Dot(centre + d * np.array([-np.sin(np.radians(phi.get_value())), np.cos(np.radians(phi.get_value())), 0]), color=BLUE_, radius=0.08))
        wArr = Arrow(centre, centre + DOWN * 1.0, buff=0, color=ORANGE_, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        bArr = always_redraw(lambda: Arrow(Bd.get_center(), Bd.get_center() + UP * 1.0, buff=0, color=BLUE_, stroke_width=4, max_tip_length_to_length_ratio=0.3))
        gl = MathTex("G", color=ORANGE_, font_size=34).next_to(Gd, DOWN, buff=0.12).shift(RIGHT * 0.2)
        bl = always_redraw(lambda: MathTex("B", color=BLUE_, font_size=34).next_to(Bd, LEFT, buff=0.15))
        ex = note(r"(gap drawn larger)", 27).move_to(centre + DOWN * 2.15)
        self.play(FadeIn(hullr), FadeIn(Gd, Bd, gl, bl, ex), GrowArrow(wArr), GrowArrow(bArr))

        ttl = Tex(r"across the hull (roll): $\overline{BG}$", font_size=32)
        l1 = Tex(rf"full tanks: $\overline{{BG}} = {LED['bg_full']}$ mm, target {LED['bg_full_t']} mm", font_size=30, color=YELLOW)
        l2 = Tex(rf"main tank empty: ${LED['bg_emp']}$ mm, target {LED['bg_emp_t']} mm", font_size=30, color=YELLOW)
        both = VGroup(ttl, l1, l2).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([2.2, 2.0, 0])
        self.play(FadeIn(both[0])); self.play(FadeIn(l1)); self.play(FadeIn(l2))
        hc, hb = heel(Q_CRUISE, LED["bg_full"] / 1000), heel(Q_BOLL, LED["bg_full"] / 1000)
        eq = MathTex(r"\varphi = \arcsin\frac{Q}{mg\,\overline{BG}}", font_size=40).move_to([2.2, 0.35, 0])
        self.play(Write(eq))
        src = Tex(rf"propeller torque $Q$ from the simulator, $m = {LED['mass']}$ kg", font_size=27, color=GREY_).move_to([2.2, -0.55, 0])
        self.play(FadeIn(src))
        # the propeller twists the sub one way; the weight/buoyancy couple pushes back
        twist = CurvedArrow(centre + [1.9, 0.6, 0], centre + [1.9, -0.6, 0], angle=-TAU / 5, color=YELLOW, stroke_width=4)
        tq = MathTex("Q", color=YELLOW, font_size=34).next_to(twist, RIGHT, buff=0.12)
        read = always_redraw(lambda: Tex(rf"heel $\varphi = {abs(phi.get_value()):.0f}^\circ$", font_size=34).move_to([2.2, -1.45, 0], aligned_edge=LEFT).align_to(src, LEFT))
        self.play(FadeIn(twist, tq), FadeIn(read))
        c1 = Tex(r"cruise", font_size=30, color=AQUA_)
        self.play(phi.animate.set_value(-hc), run_time=2.2)
        c1.next_to(read, RIGHT, buff=0.5); self.play(FadeIn(c1)); self.wait(1.2)
        c2 = Tex(r"bollard pull", font_size=30, color=ORANGE_).move_to(c1, aligned_edge=LEFT)
        self.play(phi.animate.set_value(-hb), FadeOut(c1), FadeIn(c2), run_time=2.2)
        self.wait(1.5)
        n = note(r"with our first 5 mm estimate it would roll over (Episode 3): 20 mm holds, but it is still below target", 27).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E6S4Open(Scene):
    def construct(self):
        chapter(self, "Part 4", r"What is still open")
        n0 = Tex(r"two estimates of the hull layup disagree", font_size=36).move_to([0.5, 2.55, 0])
        self.play(FadeIn(n0))
        sc = 0.075
        ax_x = 0.0
        cad = LAY["cad_N"]; led = LAY["ledger_N"]
        a = Rectangle(width=cad * sc, height=0.55, stroke_width=0, fill_color=BLUE_, fill_opacity=1).move_to([ax_x + cad * sc / 2, 1.2, 0])
        b = Rectangle(width=led * sc, height=0.55, stroke_width=0, fill_color=ORANGE_, fill_opacity=1).move_to([ax_x - led * sc / 2, 0.2, 0])
        axis = Line([ax_x, 1.65, 0], [ax_x, -0.15, 0], color=GREY_, stroke_width=2)
        la = VGroup(Tex(rf"CAD: lifts ${cad:+d}$ N", font_size=32, color=BLUE_),
                    Tex(rf"(4 mm glass-cork-glass, {LAY['cad_kg']} kg)", font_size=27, color=GREY_)).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)
        la.next_to(a, UP, buff=0.15).align_to(a, LEFT)
        lb = VGroup(Tex(rf"ledger: pulls down ${led}$ N", font_size=32, color=ORANGE_),
                    Tex(rf"(heavier layup, {LAY['ledger_kg']} kg)", font_size=27, color=GREY_)).arrange(RIGHT, buff=0.25, aligned_edge=DOWN)
        lb.next_to(b, DOWN, buff=0.15).align_to(b, RIGHT)
        self.play(Create(axis), GrowFromEdge(a, LEFT), FadeIn(la, shift=RIGHT * 0.2))
        self.play(GrowFromEdge(b, RIGHT), FadeIn(lb, shift=LEFT * 0.2))
        gap = cad + led
        span = DoubleArrow([-led * sc, -1.0, 0], [cad * sc, -1.0, 0], buff=0, color=YELLOW, stroke_width=3, tip_length=0.18)
        spl = Tex(rf"$\approx {gap:.0f}$ N apart", font_size=34, color=YELLOW).next_to(span, DOWN, buff=0.12)
        self.play(GrowFromCenter(span), FadeIn(spl))
        # in foam: one litre of foam is about 9 N of lift
        per_l = (RHO_W - RHO_FOAM) / 1000.0 * G0
        n_l = int(round(gap / per_l))
        side = 0.42
        cubes = VGroup(*[Square(side_length=side, stroke_width=1.5, stroke_color=BLACK, fill_color=AQUA_, fill_opacity=0.9) for _ in range(n_l)]).arrange(RIGHT, buff=0.06)
        cubes.move_to([0, -2.5, 0])
        fl = Tex(rf"$\approx {n_l}$ L of foam", font_size=34, color=AQUA_).next_to(cubes, UP, buff=0.18)
        self.play(LaggedStart(*[FadeIn(q, shift=DOWN * 0.3) for q in cubes], lag_ratio=0.12), FadeIn(fl), run_time=2.2)
        self.wait(1.2)
        n1 = Tex(r"so: decide the layup, then swap every estimate for a weighed number", font_size=30).to_edge(DOWN, buff=0.75)
        n2 = note(r"real tank masses, Seabike drive unit, pilot position, one datum", 27).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n1)); self.play(FadeIn(n2)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E6S5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"What to do with it")
        items = [(BLUE_, r"Flooded: only each part's own volume and mass count"),
                 (AQUA_, r"Foam is the trim knob: about 9 N of lift per litre"),
                 (ORANGE_, r"Keep $G$ well below $B$, or the propeller heels the sub"),
                 (YELLOW, r"The ledger is only as good as its inputs: weigh the real parts")]
        takeaways(self, items)
