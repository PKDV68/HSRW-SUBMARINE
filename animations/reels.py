"""Vertical (9:16) cuts for Instagram Reels / YouTube Shorts: one idea per episode, about 20 s, readable on a phone with the
sound off. Same data files as the episodes; no new numbers. Render: python -m manim --resolution 1080,1920 --frame_rate 30 reels.py R1Foam"""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from common import BLUE_, ORANGE_, AQUA_, GREY_, RED_, X, label

config.background_color = "#000000"
config.frame_height = 16.0 * 8 / 9 * 1.0   # 14.22 units tall
config.frame_width = 8.0
config.pixel_width, config.pixel_height = 1080, 1920
D7, D8, D9 = [json.load(open(f"{HERE}/data{n}.json")) for n in (7, 8, 9)]
D1 = json.load(open(f"{HERE}/data.json"))
L6 = json.load(open(f"{HERE}/ledger6.json"))
D2, D5 = json.load(open(f"{HERE}/data2.json")), json.load(open(f"{HERE}/data5.json"))
RHO_F, RHO_W = 80.0, 998.0
G = 9.81


def frame(scene, ep, hook, hook2=None):
    """Top hook (2 lines max) and a fixed footer with the episode and the site."""
    t = VGroup(*[Tex(l, font_size=64) for l in ([hook] + ([hook2] if hook2 else []))]).arrange(DOWN, buff=0.18).move_to([0, 5.1, 0])
    foot = VGroup(Tex(rf"ISURUS  {label(ep)}", font_size=36, color=BLUE_), Tex(r"hsrwsubmarine.de", font_size=32, color=GREY_)).arrange(DOWN, buff=0.15).move_to([0, -6.0, 0])
    scene.add(foot)
    scene.play(Write(t), run_time=1.4)
    return t


def line(text, size=44, color=WHITE):
    return Tex(text, font_size=size, color=color)


class R1Foam(Scene):
    def construct(self):
        lift = (RHO_W - RHO_F) / 1000 * G      # N per litre of foam
        frame(self, 1, r"One litre of foam", r"lifts " + rf"{lift:.0f} N")
        start, internals = L6["ledger"]["net"], L6["internals_N"]
        now = start + internals
        L = (L6["target_N"] - now) / lift
        rows = [(rf"ledger: ${start:+.1f}$ N", WHITE), (rf"internals: ${internals:+.0f}$ N", ORANGE_), (rf"now: ${now:+.0f}$ N, it sinks", RED_),
                (rf"target: ${L6['target_N']:+d}$ N", AQUA_), (rf"foam needed: {L:.1f} L", YELLOW)]
        g = VGroup(*[line(t, 48, c) for t, c in rows]).arrange(DOWN, buff=0.55).move_to([0, 0.3, 0])
        for it in g:
            self.play(FadeIn(it, shift=UP * 0.2), run_time=0.8); self.wait(0.9)
        n = line(r"ledger is an estimate: we confirm it in the pool", 34, GREY_).move_to([0, -4.3, 0])
        self.play(FadeIn(n)); self.wait(3)


class R2Added(Scene):
    def construct(self):
        a1, a2 = D7["mA1"], D7["mA2"]
        frame(self, 2, rf"{a2 / a1:.0f}$\times$ more water", r"moves sideways")
        base_y, sc = -3.8, 6.8 / a2
        for x, v, col, lab in [(-1.6, a1, BLUE_, "forward"), (1.6, a2, ORANGE_, "sideways")]:
            bar = Rectangle(width=2.0, height=v * sc, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x, base_y + v * sc / 2, 0])
            val = line(rf"{v:.0f} kg", 46, col).next_to(bar, UP, buff=0.2)
            nm = line(lab, 40).next_to(bar, DOWN, buff=0.25)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(val), FadeIn(nm), run_time=1.4); self.wait(0.6)
        n = line(r"added mass of the hull alone, ideal flow", 32, GREY_).move_to([0, -4.9, 0])
        self.play(FadeIn(n)); self.wait(3)


class R3Drag(Scene):
    def construct(self):
        d = D8["d"]; tot = d["total"]
        frame(self, 3, rf"{100 * d['allow'] / tot:.0f}\,\% of our drag", r"is a guess")
        parts = [(d["hull"], ORANGE_, "hull: textbook"), (d["allow"], YELLOW, "allowance: a guess"), (tot - d["hull"] - d["allow"], GREY_, "hub, holes, fins")]
        H, y0 = 7.0, -3.5
        for v, col, lab in parts:
            h = v / tot * H
            r = Rectangle(width=2.2, height=h, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-1.8, y0 + h / 2, 0]); y0 += h
            t = line(lab, 34, col).next_to(r, RIGHT, buff=0.3)
            self.play(GrowFromEdge(r, DOWN), FadeIn(t), run_time=1.0); self.wait(0.4)
        k = D8["per001"]; per = k["spr"] / k["N"]
        e = line(rf"1 N of drag = {per:.1f} s on the 200 m", 40, YELLOW).move_to([0, -4.6, 0])
        self.play(FadeIn(e)); self.wait(3)


class R4Thrust(Scene):
    def construct(self):
        B = D9["boll"]
        frame(self, 4, rf"{B['Tnet']:.0f} N of pull", rf"from {B['Pshaft']:.0f} W")
        sc = 6.6 / B["Pshaft"]
        for i, (p, col, lab) in enumerate([(B["Pideal"], BLUE_, "ideal propeller"), (B["Pshaft"], ORANGE_, "real propeller")]):
            y = 1.2 - 2.4 * i
            t = line(rf"{lab}: {p:.0f} W", 42, col).move_to([0, y + 0.6, 0])
            r = Rectangle(width=p * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-3.3 + p * sc / 2, y - 0.2, 0])
            self.play(FadeIn(t), GrowFromEdge(r, LEFT), run_time=1.2); self.wait(0.6)
        fm = line(rf"figure of merit {B['FM']:.2f}", 46, YELLOW).move_to([0, -3.4, 0])
        self.play(FadeIn(fm)); self.wait(3)


class R5Turn(Scene):
    """The sub turns on the same circle at two speeds."""
    def construct(self):
        frame(self, 5, r"Slower does not", r"turn tighter")
        R, c = 2.6, np.array([0, 0.4, 0])
        self.play(Create(DashedVMobject(Circle(radius=R, color=GREY_, stroke_width=3).move_to(c), num_dashes=60)))
        a = ValueTracker(0)

        def sub(f, col):
            t = PI / 2 + f * a.get_value(); p = c + R * np.array([np.cos(t), np.sin(t), 0])
            return Ellipse(width=1.3, height=0.36, color=WHITE, stroke_width=3, fill_color=col, fill_opacity=1).rotate(t + PI / 2).move_to(p)
        self.play(FadeIn(always_redraw(lambda: sub(1, ORANGE_))), FadeIn(always_redraw(lambda: sub(0.5, BLUE_))))
        m = VGroup(line(r"tightest turn (model)", 38, GREY_), line(rf"{D5['Rmin']:.0f} to {D5['Rmin1']:.0f} m", 64, YELLOW)).arrange(DOWN, buff=0.2).move_to(c)
        self.play(FadeIn(m), a.animate.set_value(3.2 * PI), run_time=5, rate_func=linear)
        n = VGroup(line(r"twice the speed: the fins push four times harder,", 38), line(r"and four times the push is needed", 38)).arrange(DOWN, buff=0.15).move_to([0, -3.6, 0])
        self.play(FadeIn(n)); self.wait(3)


class R6Tilt(Scene):
    def construct(self):
        H = X["plane"]
        frame(self, 6, r"1$^\circ$ of hydroplane", rf"tilts the sub {H['pitch1']:.0f}$^\circ$")
        c, th, de = np.array([0, 1.0, 0]), ValueTracker(0), ValueTracker(0)

        def sub():
            h = Ellipse(width=5.6, height=1.2, color=WHITE, stroke_width=4, fill_color="#0d2a52", fill_opacity=1)
            r = np.array([2.5, 0, 0])
            pl = Line(r + LEFT * 0.15, r + RIGHT * 0.75, color=ORANGE_, stroke_width=11).rotate(-de.get_value() * DEGREES, about_point=r)
            return VGroup(h, pl).rotate(th.get_value() * DEGREES, about_point=ORIGIN).shift(c)
        val = always_redraw(lambda: MathTex(rf"{th.get_value():.0f}^\circ", font_size=96, color=YELLOW).move_to([0, -1.6, 0]))
        self.play(FadeIn(always_redraw(sub))); self.add(val)
        t1 = line(r"planes 1$^\circ$, cruise speed", 42).move_to([0, -3.0, 0])
        self.play(FadeIn(t1), de.animate.set_value(1), th.animate.set_value(H["pitch1"]), run_time=2); self.wait(1.2)
        p2 = float(np.degrees(np.arcsin(2 * H["M1"] / H["K"])))
        t2 = line(r"planes 2$^\circ$", 42, ORANGE_).move_to(t1)
        self.play(FadeOut(t1), FadeIn(t2), de.animate.set_value(2), th.animate.set_value(p2), run_time=2); self.wait(1.2)
        n = VGroup(line(r"they sit at the tail: a long lever", 38), line(r"simple balance, to be checked in the pool", 32, GREY_)).arrange(DOWN, buff=0.2).move_to([0, -4.2, 0])
        self.play(FadeIn(n)); self.wait(3)


class R7Hull(Scene):
    def construct(self):
        frame(self, 7, rf"The hull out-turns", rf"the fins {X['lift']['real']:.0f}$\times$")
        sc = 6.4 / X["lift"]["Mreal"]
        for i, (nm, v, col) in enumerate([("hull turns it away", X["lift"]["Mreal"], ORANGE_), ("fins pull it back", D5["finM"], AQUA_)]):
            y = 1.4 - 2.6 * i
            a = line(nm, 44, col).move_to([0, y + 0.8, 0])
            r = Rectangle(width=v * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-3.2 + v * sc / 2, y, 0])
            b = line(rf"{v:.0f} N m per rad", 38).move_to([0, y - 0.8, 0])
            self.play(FadeIn(a), GrowFromEdge(r, LEFT), FadeIn(b), run_time=1.3); self.wait(0.8)
        n = line(r"model of the bare hull: the pilot must correct", 34, GREY_).move_to([0, -4.2, 0])
        self.play(FadeIn(n)); self.wait(3)


class R8Roll(Scene):
    """The hull heels live: cruise, bollard pull, and what 5 mm of BG would have meant."""
    def construct(self):
        rl, bg = D2["roll"], L6["ledger"]["bg_full"]
        mg = rl["m"] * rl["g"]
        heel = lambda q, b: float(np.degrees(np.arcsin(q / (mg * b / 1000))))
        frame(self, 8, r"The propeller", r"twists the hull")
        c, k = np.array([0, 1.2, 0]), 6.0
        phi = ValueTracker(0)

        def sub():
            h = Ellipse(width=rl["W"] * k, height=rl["H"] * k, color=WHITE, stroke_width=4, fill_color="#0d2a52", fill_opacity=1)
            hatch = Arc(radius=0.55, start_angle=PI * 0.25, angle=PI * 0.5, color=AQUA_, stroke_width=7).move_to(h.get_top() + DOWN * 0.1)
            keel = Line(h.get_bottom(), h.get_bottom() + DOWN * 0.35, color=GREY_, stroke_width=6)
            return VGroup(h, hatch, keel).rotate(phi.get_value() * DEGREES, about_point=ORIGIN).shift(c)
        tw = Arc(radius=2.55, start_angle=PI * 0.62, angle=PI * 0.5, arc_center=c, color=ORANGE_, stroke_width=7).add_tip(tip_length=0.3)
        ang = always_redraw(lambda: MathTex(rf"{phi.get_value():.0f}^\circ", font_size=96, color=YELLOW).move_to([0, -2.3, 0]))
        self.play(FadeIn(always_redraw(sub)), Create(tw)); self.add(ang)
        lab = line(rf"cruising: {rl['Qcruise']:.1f} N m of torque", 42).move_to([0, -3.4, 0])
        self.play(FadeIn(lab), phi.animate.set_value(heel(rl["Qcruise"], bg)), run_time=2); self.wait(1.4)
        l2 = line(rf"full power, standing still: {rl['Qboll']:.1f} N m", 42, ORANGE_).move_to(lab)
        self.play(FadeOut(lab), FadeIn(l2), phi.animate.set_value(heel(rl["Qboll"], bg)), run_time=2); self.wait(1.4)
        l3 = VGroup(line(r"what holds it up: $B$ sits only", 40), line(rf"{bg:.0f} mm above $G$ (estimate)", 40, YELLOW)).arrange(DOWN, buff=0.15).move_to([0, -3.7, 0])
        self.play(FadeOut(l2), FadeIn(l3)); self.wait(3)


class R9Hat(Scene):
    def construct(self):
        frame(self, 9, r"Sand in the bearings", r"turns the tow hat")
        M, r_ = 0.032, 0.0085     # max righting moment (N m) and bearing friction radius (m) from the D47 hand calcs
        cases = [("clean bearings, 80 N", 0.003, 80, AQUA_), ("gritty bearings, 80 N", 0.02, 80, YELLOW), ("gritty, 200 N surge", 0.02, 200, RED_)]
        for i, (nm, mu, F, col) in enumerate(cases):
            y = 2.0 - 2.1 * i
            x = mu * F * r_ / M
            a = line(nm, 42, col).move_to([0, y + 0.55, 0])
            res = rf"hat hangs {np.degrees(np.arcsin(x)):.0f}$^\circ$" if x < 0.9 else r"marginal: it may creep round"
            b = line(res, 50).move_to([0, y - 0.25, 0])
            self.play(FadeIn(a), FadeIn(b), run_time=1.0); self.wait(0.8)
        n = line(r"so: labyrinth seal, flush holes, a swivel as backup", 32, GREY_).move_to([0, -4.5, 0])
        self.play(FadeIn(n)); self.wait(3)


class R10Props(Scene):
    def construct(self):
        P = D2["pitch"]
        cur = next(q for q in P if abs(q["pd"] - 1.0) < 1e-9)
        bb, bs = max(P, key=lambda q: q["boll"]), min(P, key=lambda q: q["spr"])
        gn, gs = bb["boll"] - cur["boll"], cur["spr"] - bs["spr"]
        frame(self, 10, r"Swap the propeller", r"for each event?")
        rows = [("best for bollard pull", rf"pitch {bb['pd']:.2f}: {bb['boll']:.1f} N", BLUE_), ("best for the 200 m", rf"pitch {bs['pd']:.2f}: {bs['spr']:.1f} s", ORANGE_),
                ("what we have", rf"pitch {cur['pd']:.2f}: {cur['boll']:.1f} N, {cur['spr']:.1f} s", YELLOW)]
        for i, (a, b, col) in enumerate(rows):
            y = 2.2 - 2.0 * i
            self.play(FadeIn(line(a, 42, col).move_to([0, y + 0.45, 0])), FadeIn(line(b, 42).move_to([0, y - 0.25, 0])), run_time=1.0); self.wait(0.7)
        v = line(rf"a swap gains {gn:.1f} N and {gs:.1f} s: not worth it", 38, GREY_).move_to([0, -3.2, 0])
        self.play(FadeIn(v)); self.wait(3)


class R11Guesses(Scene):
    def construct(self):
        frame(self, 11, r"Four guesses,", r"solved one at a time")
        g = json.load(open(f"{HERE}/data11.json"))["guess"]
        rows = [("1. Bollard pull", "gives the propeller", rf"{g['prop']['a']['boll']:.0f} to {g['prop']['z']['boll']:.0f} N", BLUE_),
                ("2. The 200 m", "gives the drag", rf"{g['dCd']['a']['t200']:.0f} to {g['dCd']['z']['t200']:.0f} s", YELLOW),
                ("3. The 50 m", "gives the flood water", rf"{g['f']['a']['t50']:.1f} to {g['f']['z']['t50']:.1f} s", ORANGE_),
                ("4. A turning circle", "gives the help of the hull", rf"{g['gain']['z']['R']:.0f} to {g['gain']['a']['R']:.0f} m", AQUA_)]
        for i, (ev, what, v, col) in enumerate(rows):
            y = 2.7 - 1.75 * i
            a = line(ev, 50, col).move_to([0, y + 0.45, 0]); b = line(rf"{what}: {v}", 38).move_to([0, y - 0.25, 0])
            self.play(FadeIn(a), FadeIn(b), run_time=0.9); self.wait(1.0)
        n = line(r"what the model predicts, until we measure it", 32, GREY_).move_to([0, -4.5, 0])
        self.play(FadeIn(n)); self.wait(3)
