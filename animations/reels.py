"""Vertical (9:16) cuts for Instagram Reels / YouTube Shorts: one idea per episode, about 20 s, readable on a phone with the
sound off. Same data files as the episodes; no new numbers. Render: python -m manim --resolution 1080,1920 --frame_rate 30 reels.py R6Foam"""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import BLUE_, ORANGE_, AQUA_, GREY_, RED_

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
    foot = VGroup(Tex(rf"ISURUS  Episode {ep}", font_size=36, color=BLUE_), Tex(r"hsrwsubmarine.de", font_size=32, color=GREY_)).arrange(DOWN, buff=0.15).move_to([0, -6.0, 0])
    scene.add(foot)
    scene.play(Write(t), run_time=1.4)
    return t


def line(text, size=44, color=WHITE):
    return Tex(text, font_size=size, color=color)


class R6Foam(Scene):
    def construct(self):
        lift = (RHO_W - RHO_F) / 1000 * G      # N per litre of foam
        frame(self, 6, r"One litre of foam", r"lifts " + rf"{lift:.0f} N")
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


class R7Added(Scene):
    def construct(self):
        a1, a2 = D7["mA1"], D7["mA2"]
        frame(self, 7, rf"{a2 / a1:.0f}$\times$ more water", r"moves sideways")
        base_y, sc = -3.8, 6.8 / a2
        for x, v, col, lab in [(-1.6, a1, BLUE_, "forward"), (1.6, a2, ORANGE_, "sideways")]:
            bar = Rectangle(width=2.0, height=v * sc, stroke_width=0, fill_color=col, fill_opacity=1).move_to([x, base_y + v * sc / 2, 0])
            val = line(rf"{v:.0f} kg", 46, col).next_to(bar, UP, buff=0.2)
            nm = line(lab, 40).next_to(bar, DOWN, buff=0.25)
            self.play(GrowFromEdge(bar, DOWN), FadeIn(val), FadeIn(nm), run_time=1.4); self.wait(0.6)
        n = line(r"added mass of the hull alone, ideal flow", 32, GREY_).move_to([0, -4.9, 0])
        self.play(FadeIn(n)); self.wait(3)


class R8Drag(Scene):
    def construct(self):
        d = D8["d"]; tot = d["total"]
        frame(self, 8, rf"{100 * d['allow'] / tot:.0f}\,\% of our drag", r"is a guess")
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


class R9Thrust(Scene):
    def construct(self):
        B = D9["boll"]
        frame(self, 9, rf"{B['Tnet']:.0f} N of pull", rf"from {B['Pshaft']:.0f} W")
        sc = 6.6 / B["Pshaft"]
        for i, (p, col, lab) in enumerate([(B["Pideal"], BLUE_, "ideal propeller"), (B["Pshaft"], ORANGE_, "real propeller")]):
            y = 1.2 - 2.4 * i
            t = line(rf"{lab}: {p:.0f} W", 42, col).move_to([0, y + 0.6, 0])
            r = Rectangle(width=p * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-3.3 + p * sc / 2, y - 0.2, 0])
            self.play(FadeIn(t), GrowFromEdge(r, LEFT), run_time=1.2); self.wait(0.6)
        fm = line(rf"figure of merit {B['FM']:.2f}", 46, YELLOW).move_to([0, -3.4, 0])
        self.play(FadeIn(fm)); self.wait(3)


class R10Guesses(Scene):
    def construct(self):
        frame(self, 11, r"Four events,", r"four guesses")
        F, SW = D7["f"], D8["sweep"]
        rows = [("200 m", rf"{SW[0]['spr']:.0f} to {SW[-1]['spr']:.0f} s", YELLOW), ("50 m", rf"{F[0]['t50']:.1f} to {F[-1]['t50']:.1f} s", ORANGE_),
                ("Slalom", rf"{F[0]['Rmin']:.1f} to {F[-1]['Rmin']:.1f} m radius", AQUA_), ("Bollard", rf"{D9['boll']['Tnet']:.0f} N to check", BLUE_)]
        for i, (ev, v, col) in enumerate(rows):
            y = 2.4 - 1.7 * i
            a = line(ev, 52, col).move_to([0, y + 0.4, 0]); b = line(v, 42).move_to([0, y - 0.35, 0])
            self.play(FadeIn(a), FadeIn(b), run_time=0.9); self.wait(0.6)
        n = line(r"what the model predicts, until we measure it", 32, GREY_).move_to([0, -4.5, 0])
        self.play(FadeIn(n)); self.wait(3)


class R2Cone(Scene):
    def construct(self):
        th, co = D2["hub"]["tophat"], D2["hub"]["cone"]
        frame(self, 2, rf"A tail cone saves {th['spr'] - co['spr']:.1f} s", r"on the 200 m")
        rows = [("top-hat hub", th["drag"]["hub"], th["spr"], ORANGE_), ("tail cone", co["drag"]["hub"], co["spr"], AQUA_)]
        sc = 5.0 / th["drag"]["hub"]
        for i, (nm, d, t, col) in enumerate(rows):
            y = 1.6 - 3.0 * i
            a = line(nm, 46, col).move_to([0, y + 0.9, 0])
            r = Rectangle(width=d * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-2.8 + d * sc / 2, y, 0])
            b = line(rf"hub drag {d:.1f} N, 200 m in {t:.0f} s", 38).move_to([0, y - 0.9, 0])
            self.play(FadeIn(a), GrowFromEdge(r, LEFT), FadeIn(b), run_time=1.3); self.wait(0.8)
        self.wait(3)


class R5Hull(Scene):
    def construct(self):
        frame(self, 5, rf"The hull out-turns", rf"the fins {D5['munk'] / D5['finM']:.0f}$\times$")
        sc = 6.4 / D5["munk"]
        for i, (nm, v, col) in enumerate([("hull turns it away", D5["munk"], ORANGE_), ("fins pull it back", D5["finM"], AQUA_)]):
            y = 1.4 - 2.6 * i
            a = line(nm, 44, col).move_to([0, y + 0.8, 0])
            r = Rectangle(width=v * sc, height=0.7, stroke_width=0, fill_color=col, fill_opacity=1).move_to([-3.2 + v * sc / 2, y, 0])
            b = line(rf"{v:.0f} N m per rad", 38).move_to([0, y - 0.8, 0])
            self.play(FadeIn(a), GrowFromEdge(r, LEFT), FadeIn(b), run_time=1.3); self.wait(0.8)
        n = line(r"ideal-flow theory: it drifts off course", 34, GREY_).move_to([0, -4.2, 0])
        self.play(FadeIn(n)); self.wait(3)


class R1Race(Scene):
    def construct(self):
        R = D1["r"]
        frame(self, 1, r"One simulator", r"predicts the whole race")
        rows = [("Bollard pull", rf"{R['boll']:.0f} N", BLUE_), ("50 m start", rf"{R['acc']:.1f} s", ORANGE_),
                ("Slalom", rf"{R['sl']:.0f} s", AQUA_), ("200 m", rf"{R['spr']:.0f} s", YELLOW)]
        for i, (nm, v, col) in enumerate(rows):
            y = 2.3 - 1.7 * i
            a = line(nm, 44).move_to([-1.1, y, 0]).align_to([-3.4, 0, 0], LEFT)
            b = line(v, 60, col).move_to([0, y, 0]).align_to([1.4, 0, 0], LEFT)
            self.play(FadeIn(a), FadeIn(b), run_time=0.9); self.wait(0.6)
        n = line(r"predictions of the model, to be checked in the pool", 32, GREY_).move_to([0, -4.5, 0])
        self.play(FadeIn(n)); self.wait(3)


class R4Hat(Scene):
    def construct(self):
        frame(self, 4, r"Sand in the bearings", r"turns the tow hat")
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
