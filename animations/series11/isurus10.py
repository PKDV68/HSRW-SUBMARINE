"""Isurus series, episode 10: the five events. The five events of the Ship Tank Trials pentathlon as the simulator sees them.
Simulator numbers from data.json (run traces) and data2.json (pitch sweep); rules numbers from rules11.json (draft rulebook)."""
import json
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_
from isurus2 import takeaways

config.background_color = "#000000"
D1, D2 = json.load(open(f"{HERE}/data.json")), json.load(open(f"{HERE}/data2.json"))
RU = json.load(open(f"{HERE}/rules11.json"))
R = D1["r"]
ACC, SPR = np.array(D1["accTrace"]), np.array(D1["sprTrace"])      # t, x, v, P
PITCH = D2["pitch"]


class E10S0Title(Scene):
    def construct(self):
        episode_title(self, 10, r"The five events", r"one course, as the simulator sees them")


class E10S1Course(Scene):
    def construct(self):
        chapter(self, "Part 1", r"One course, five events")
        X = lambda m: -5.8 + 0.058 * m           # 0 to 200 m across the frame
        lane = Rectangle(width=0.058 * 200, height=0.9, stroke_color=GREY_, stroke_width=3).move_to([X(100), 0.6, 0])
        st, fi = Line([X(0), 0.15, 0], [X(0), 1.05, 0], color=WHITE, stroke_width=4), Line([X(200), 0.15, 0], [X(200), 1.05, 0], color=WHITE, stroke_width=4)
        self.play(Create(lane), Create(st), Create(fi))
        gap, npol = RU["pole_gap_m"], RU["poles"]
        px = [50 + gap * k for k in range(npol)]         # one line along the middle of the tank, true spacing
        poles = VGroup(*[Dot([X(m), 0.6, 0], radius=0.07, color=ORANGE_) for m in px])
        self.play(FadeIn(poles, lag_ratio=0.1), run_time=1.2)
        weave = ParametricFunction(lambda m: np.array([X(m), 0.6 + 0.27 * np.cos(np.pi * (m - 50) / gap), 0]), t_range=[50 - gap / 2, px[-1] + gap / 2, 0.5], color=AQUA_, stroke_width=3)
        self.play(Create(weave), run_time=1.6)
        straight = Line([X(0), 0.27, 0], [X(200), 0.27, 0], color=YELLOW, stroke_width=3)
        def brace(a, b, y, label, col, size=28):
            ln = Line([X(a), y, 0], [X(b), y, 0], color=col, stroke_width=5)
            t = Tex(label, font_size=size, color=col).next_to(ln, DOWN, buff=0.12)
            return VGroup(ln, t)
        b1 = brace(0, 50, -0.55, r"50 m acceleration", ORANGE_)
        b2 = brace(50, px[-1], -1.45, rf"slalom, {npol} poles, {gap} m apart: weave through", AQUA_)
        b3 = brace(0, 200, -2.35, r"200 m sustained speed: straight down one side", YELLOW)
        for b in (b1, b2):
            self.play(FadeIn(b), run_time=0.8)
        self.play(FadeIn(b3), weave.animate.set_stroke(opacity=0.35), Create(straight), run_time=1.2)
        sf = Tex(r"first: safety (static test), and bollard pull on a measuring rig", font_size=28, color=BLUE_).move_to([0, 2.0, 0])
        self.play(FadeIn(sf)); self.wait(1)
        n = note(r"the course is always set up: each run, the team picks the event (draft rules, Sept 2026)", 27).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n)); self.wait(3)
        n2 = note(rf"{npol} poles {gap} m apart need {gap * (npol - 1)} m, the draft leaves {200 - 50 - RU['pole_end_m']} m: one number will still change", 27, YELLOW).move_to(n)
        self.play(FadeOut(n), FadeIn(n2)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E10S2Win(Scene):
    """How each event is won (draft handbook) and what it really tests."""
    def construct(self):
        chapter(self, "Part 2", r"Same sub, five different questions")
        rows = [("Safety", r"buoy, hatch and exit work in time", r"must be passed first", GREY_),
                ("Bollard pull", r"highest average peak thrust", r"propeller standing still (Episode 9)", BLUE_),
                ("50 m", r"highest average acceleration", r"mass and thrust (Episode 7)", ORANGE_),
                ("Slalom", r"fewest faults, then shortest time", r"turning radius (Episode 5)", AQUA_),
                ("200 m", r"fewest faults, then shortest time", r"drag (Episode 8)", YELLOW)]
        cols = [-6.4, -3.6, 1.9]
        hdr = VGroup(*[Tex(t, font_size=27, color=GREY_).move_to([0, 2.2, 0]).align_to([x, 0, 0], LEFT) for t, x in zip(("event", "you win with", "it tests"), cols)])
        self.play(FadeIn(hdr))
        for i, (ev, win, test, col) in enumerate(rows):
            y = 1.45 - 0.82 * i
            r = VGroup(*[Tex(t, font_size=fs, color=c).move_to([0, y, 0]).align_to([x, 0, 0], LEFT)
                         for t, fs, c, x in ((ev, 34, col, cols[0]), (win, 30, WHITE, cols[1]), (test, 28, col, cols[2]))])
            self.play(FadeIn(r, shift=RIGHT * 0.15), run_time=0.8); self.wait(0.7)
        n = note(r"from the draft contestant handbook, Rev 0.1", 27).to_edge(DOWN, buff=0.35)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E10S3Run(Scene):
    def construct(self):
        chapter(self, "Part 3", r"What a run looks like")
        ax = Axes(x_range=[0, 140, 20], y_range=[0, 2.4, 0.5], x_length=7.4, y_length=3.7,
                  axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 24,
                               "decimal_number_config": {"num_decimal_places": 0}},
                  y_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).shift(LEFT * 2.0 + DOWN * 0.5)
        xl = Tex(r"time (s)", font_size=27, color=GREY_).next_to(ax, DOWN, buff=0.12).align_to(ax, RIGHT)
        yl = Tex(r"speed (m/s)", font_size=27, color=GREY_).next_to(ax.get_corner(UL), UP, buff=0.12).shift(RIGHT * 0.5)
        self.play(Create(ax), FadeIn(xl, yl))
        def tr(T, col):
            m = VMobject(color=col, stroke_width=5)
            m.set_points_as_corners([ax.c2p(r[0], r[2]) for r in T]); return m
        ta, ts = tr(ACC, ORANGE_), tr(SPR, YELLOW)
        la = Tex(rf"50 m: {R['acc']:.1f} s", font_size=29, color=ORANGE_).next_to(ax.c2p(ACC[-1, 0], ACC[-1, 2]), UP, buff=0.38)
        ls = Tex(rf"200 m: {R['spr']:.0f} s", font_size=29, color=YELLOW).next_to(ax.c2p(SPR[-1, 0], SPR[-1, 2]), UP, buff=0.15).shift(LEFT * 0.4)
        self.play(Create(ts), run_time=2.2); self.play(FadeIn(ls))
        self.play(Create(ta), run_time=1.6); self.play(FadeIn(la))
        g = VGroup(Tex(rf"cruise {R['vSus']:.2f} m/s", font_size=29),
                   Tex(rf"200 m average {R['sprAvg']:.2f} m/s", font_size=29, color=YELLOW),
                   Tex(rf"slalom, {R['slLen']:.0f} m: {R['sl']:.0f} s", font_size=29, color=AQUA_),
                   Tex(rf"bollard: {R['boll']:.0f} N", font_size=29, color=BLUE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        g.move_to([3.4, 0.3, 0]).align_to([2.6, 0, 0], LEFT)
        for t in g:
            self.play(FadeIn(t, shift=LEFT * 0.15), run_time=0.8); self.wait(0.4)
        n = note(r"model prediction; its 200 m has a run-up, so it starts at speed", 27).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E10S4Points(Scene):
    def construct(self):
        chapter(self, "Part 4", r"A clean run beats a fast one")
        n1 = note(r"fastest time with the fewest faults: a clean run beats every run with faults", 28).move_to([0, 2.5, 0])
        self.play(FadeIn(n1))
        rows = VGroup()
        for i, (t, f) in enumerate(RU["faults"]):
            y = 1.6 - 0.5 * i
            rows.add(VGroup(Tex(t, font_size=30).move_to([0, y, 0]).align_to([-5.5, 0, 0], LEFT),
                            Tex(rf"{f} faults", font_size=30, color=(RED_ if f >= 8 else YELLOW)).move_to([0, y, 0]).align_to([1.2, 0, 0], LEFT)))
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.35), run_time=3)
        pts = ", ".join(str(p) for p in RU["points_four_days"])
        p = Tex(rf"the best run each day is ranked: {pts}, then 1 point", font_size=28, color=AQUA_).move_to([0, -1.9, 0])
        self.play(FadeIn(p)); self.wait(1)
        n2 = note(rf"{RU['run_hours']} h heats, dives of about {RU['dive_min']} min: only a few runs a day", 27).move_to([0, -2.8, 0])
        self.play(FadeIn(n2)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E10S5Props(Scene):
    def construct(self):
        chapter(self, "Part 5", r"One propeller or two?")
        n1 = note(r"the rules let us swap the propeller between trials: does it pay?", 28).move_to([0, 2.5, 0])
        self.play(FadeIn(n1))
        pd = [q["pd"] for q in PITCH]
        cur = next(q for q in PITCH if abs(q["pd"] - 1.0) < 1e-9)
        bb, bs = max(PITCH, key=lambda q: q["boll"]), min(PITCH, key=lambda q: q["spr"])
        def panel(x0, key, yr, step, name, col, best, unit):
            ax = Axes(x_range=[0.6, 1.6, 0.2], y_range=[yr[0], yr[1], step], x_length=4.6, y_length=2.6,
                      axis_config={"color": GREY_, "include_tip": False, "include_numbers": True, "font_size": 20,
                                   "decimal_number_config": {"num_decimal_places": 0}},
                      x_axis_config={"decimal_number_config": {"num_decimal_places": 1}}).move_to([x0, 0.2, 0])
            ttl = Tex(name, font_size=28, color=col).next_to(ax, UP, buff=0.2)
            xl = Tex(r"pitch / diameter", font_size=24, color=GREY_).next_to(ax, DOWN, buff=0.1)
            m = VMobject(color=col, stroke_width=5); m.set_points_as_corners([ax.c2p(q["pd"], q[key]) for q in PITCH])
            d1 = Dot(ax.c2p(cur["pd"], cur[key]), color=YELLOW, radius=0.09); d2 = Dot(ax.c2p(best["pd"], best[key]), color=AQUA_, radius=0.09)
            return VGroup(ax, ttl, xl), m, d1, d2
        a, m1, c1, e1 = panel(-3.2, "boll", (135, 155), 5, "bollard pull (N)", BLUE_, bb, "N")
        b, m2, c2, e2 = panel(3.2, "spr", (125, 135), 2, "200 m time (s)", ORANGE_, bs, "s")
        self.play(FadeIn(a), FadeIn(b)); self.play(Create(m1), Create(m2), run_time=1.6)
        self.play(FadeIn(c1), FadeIn(c2), FadeIn(e1), FadeIn(e2))
        k = VGroup(Tex(r"ours ($1.0$)", font_size=26, color=YELLOW), Tex(r"best for that event", font_size=26, color=AQUA_)).arrange(RIGHT, buff=0.8).move_to([0, -1.75, 0])
        self.play(FadeIn(k))
        gain_n, gain_s = bb["boll"] - cur["boll"], cur["spr"] - bs["spr"]
        r = Tex(rf"swapping gains at most {gain_n:.1f} N of pull and {gain_s:.1f} s on the 200 m", font_size=32, color=YELLOW).move_to([0, -2.5, 0])
        self.play(FadeIn(r)); self.wait(1)
        n = note(r"so one propeller is enough: the guesses matter far more", 27).move_to([0, -3.1, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E10S6Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"The five events")
        items = [(ORANGE_, rf"The model predicts {R['acc']:.1f} s (50 m), {R['sl']:.0f} s (slalom), {R['spr']:.0f} s (200 m), {R['boll']:.0f} N (bollard)"),
                 (RED_, r"A single touched pole costs more than a slow clean run"),
                 (AQUA_, r"One propeller covers every event: swapping gains almost nothing"),
                 (YELLOW, r"Every prediction here is a hypothesis for the pool to test")]
        takeaways(self, items)
