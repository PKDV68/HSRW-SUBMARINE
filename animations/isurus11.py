"""Isurus series, episode 11: the pool tests. Numbers from data11.json (export11.js): the simulator is run again with each guessed
number at both ends of its range, so the episode shows which event can measure which guess, and in which order."""
import json
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, one, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_
from isurus2 import takeaways

config.background_color = "#000000"
D = json.load(open(f"{HERE}/data11.json"))
G, B0 = D["guess"], D["base"]
RREQ = json.load(open(f"{HERE}/data5.json"))["Rreq"]   # slalom turning radius the course needs
# guess -> (symbol, plain words, colour); event -> (key in data11, name)
GUESS = {"prop": (r"q_p", r"propeller quality", BLUE_), "dCd": (r"\Delta C_d", r"flooded-hull drag", YELLOW),
         "f": (r"f", r"flood water carried along", ORANGE_), "gain": (r"g_t", r"help from the hull in a turn", AQUA_)}
EVENTS = [("boll", "Bollard pull"), ("t200", "200 m"), ("t50", "50 m"), ("R", "Slalom turn")]


def rng(k):
    return rf"{G[k]['lo']:g} to {G[k]['hi']:g}"


class E11S0Title(Scene):
    def construct(self):
        episode_title(self, 11, r"Race day is a measurement", r"four numbers we guessed, and how to catch them one by one")


class E11S1Guesses(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Four numbers we guessed")
        cols = [-6.2, -4.4, 2.3, 4.4]
        hdr = VGroup(*[Tex(t, font_size=27, color=GREY_).move_to([0, 2.1, 0]).align_to([x, 0, 0], LEFT) for t, x in zip(("", "what it says", "model", "could be"), cols) if t])
        self.play(FadeIn(hdr))
        eps = {"prop": "Episode 9", "dCd": "Episode 8", "f": "Episode 7", "gain": "Episode 5"}
        for i, (k, (sym, words, col)) in enumerate(GUESS.items()):
            y = 1.3 - 0.95 * i
            r = VGroup(MathTex(sym, font_size=44, color=col).move_to([0, y, 0]).align_to([cols[0], 0, 0], LEFT),
                       Tex(rf"{words} ({eps[k]})", font_size=31).move_to([0, y, 0]).align_to([cols[1], 0, 0], LEFT),
                       Tex(rf"{G[k]['model']:g}", font_size=34, color=col).move_to([0, y, 0]).align_to([cols[2], 0, 0], LEFT),
                       Tex(rng(k), font_size=31, color=GREY_).move_to([0, y, 0]).align_to([cols[3], 0, 0], LEFT))
            self.play(FadeIn(r, shift=RIGHT * 0.15), run_time=0.9); self.wait(0.8)
        n = note(r"no textbook gives these for our hull: only the water can", 29, WHITE).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S2Matrix(Scene):
    """Which guess moves which event? The table is a staircase, so the guesses can be solved one at a time."""
    def construct(self):
        chapter(self, "Part 2", r"Which guess moves which event?")
        x0, y0, cw, ch = -2.1, 1.2, 2.25, 0.84
        ks = list(GUESS)
        heads = VGroup()
        for j, k in enumerate(ks):
            sym, _, col = GUESS[k]
            heads.add(MathTex(sym, font_size=40, color=col).move_to([x0 + cw * j, y0 + 0.72, 0]))
        names = VGroup(*[Tex(nm, font_size=32).move_to([0, y0 - ch * i, 0]).align_to([-6.4, 0, 0], LEFT) for i, (_, nm) in enumerate(EVENTS)])
        self.play(FadeIn(heads), FadeIn(names))
        cells = {}
        for i, (ev, _) in enumerate(EVENTS):
            anims = []
            for j, k in enumerate(ks):
                v = G[k]["swing"][ev]
                on = v >= 1.0
                box = Rectangle(width=cw - 0.12, height=ch - 0.12, stroke_width=1.5, stroke_color=GREY_ if not on else GUESS[k][2],
                                fill_color=GUESS[k][2], fill_opacity=0.0 if not on else 0.15 + 0.55 * min(1, v / 45)).move_to([x0 + cw * j, y0 - ch * i, 0])
                box.set_stroke(opacity=0.35 if not on else 1)
                t = Tex(rf"{v:.0f}\,\%" if on else r"0", font_size=32, color=WHITE if on else GREY_).move_to(box)
                cells[(i, j)] = VGroup(box, t)
                anims.append(FadeIn(cells[(i, j)], scale=0.9))
            self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=1.1)
        cap = lambda t, c=GREY_, fs=29: one(t, fs, c).to_edge(DOWN, buff=0.85)
        n = cap(r"how far the result moves when one guess runs over its whole range")
        self.play(FadeIn(n)); self.wait(3)
        steps = [(0, r"only the propeller moves the bollard pull: start there"), (1, r"with the propeller known, the 200 m leaves only the drag"),
                 (2, r"with thrust and drag known, the 50 m start gives the flood water"), (3, r"and with the mass known, a turning circle gives $g_t$")]
        for i, text in steps:
            box, t = cells[(i, i)]
            k = ks[i]
            m = cap(text, GUESS[k][2], 32)
            new = SurroundingRectangle(cells[(i, i)], color=WHITE, buff=0.02, stroke_width=5)
            self.play(Create(new), FadeOut(n), run_time=0.7)
            self.play(FadeIn(m), run_time=0.5)
            n = m
            self.wait(2.0)
            # this guess is now measured: its whole column stops being an unknown
            known = Tex(r"known", font_size=27, color=GUESS[k][2]).next_to(heads[i], UP, buff=0.1)
            dim = [cells[(r, i)] for r in range(len(EVENTS)) if G[k]["swing"][EVENTS[r][0]] >= 1.0 and r != i]
            self.play(FadeIn(known, shift=DOWN * 0.1), *[c[0].animate.set_fill(opacity=0.04).set_stroke(opacity=0.35) for c in dim],
                      *[c[1].animate.set_opacity(0.25) for c in dim], run_time=0.8)
        last = cap(r"a staircase: four unknowns, solved one at a time", YELLOW, 34)
        self.play(FadeOut(n), FadeIn(last)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S3Ranges(Scene):
    def construct(self):
        chapter(self, "Part 3", r"What each measurement decides")
        g = G
        rows = [("Bollard pull", BLUE_, "prop", "boll", "N", 0), ("200 m", YELLOW, "dCd", "t200", "s", 0), ("50 m", ORANGE_, "f", "t50", "s", 1), ("Tightest turn", AQUA_, "gain", "R", "m", 1)]
        X0, W = -1.2, 5.6
        for i, (nm, col, k, ev, u, d) in enumerate(rows):
            y = 1.75 - 1.1 * i
            a, z, b = sorted((g[k]["a"][ev], g[k]["z"][ev])) + [B0[ev]]
            lo, hi = 0.0, max(z, RREQ if ev == "R" else z) * 1.08
            sx = lambda v: X0 + W * (v - lo) / (hi - lo)
            axis = Line([X0, y, 0], [X0 + W, y, 0], color=GREY_, stroke_width=2).set_stroke(opacity=0.5)
            bar = Line([sx(a), y, 0], [sx(z), y, 0], color=col, stroke_width=14)
            dot = Dot([sx(b), y, 0], color=WHITE, radius=0.09)
            lab = Tex(nm, font_size=33, color=col).move_to([0, y, 0]).align_to([-6.3, 0, 0], LEFT)
            val = Tex(rf"{a:.{d}f} to {z:.{d}f} {u}", font_size=30, color=col).move_to([0, y, 0]).align_to([X0 + W + 0.25, 0, 0], LEFT)
            self.play(FadeIn(lab), Create(axis), GrowFromCenter(bar), FadeIn(dot), FadeIn(val), run_time=1.0)
            if ev == "R":
                tick = Line([sx(RREQ), y - 0.28, 0], [sx(RREQ), y + 0.28, 0], color=WHITE, stroke_width=3)
                tl = Tex(rf"slalom needs {RREQ:.1f} m or less", font_size=27).next_to(tick, DOWN, buff=0.08)
                self.play(Create(tick), FadeIn(tl))
            self.wait(0.8)
        n = note(r"bar: each guess over its range; dot: the model today", 28).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(n)); self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S4Plan(Scene):
    def construct(self):
        chapter(self, "Part 4", r"Measure, then put it back in the simulator")
        steps = [(r"1", r"measure the pilot on a bike first: power has to be known, not guessed"),
                 (r"2", r"follow the staircase: bollard pull, 200 m, 50 m, turning circle"),
                 (r"3", r"after each test, fit one number, keep it, and predict the next test"),
                 (r"4", r"if the prediction misses, the model is wrong, not only the number")]
        g = VGroup(*[VGroup(Tex(n, font_size=40, color=YELLOW), Tex(t, font_size=30)).arrange(RIGHT, buff=0.35) for n, t in steps]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        g.move_to([0, 0.3, 0])
        for it in g:
            self.play(FadeIn(it, shift=RIGHT * 0.2), run_time=0.9); self.wait(0.9)
        n = note(r"the added-mass prediction is even a prize at the trials: the Bishop award", 27).move_to([0, -2.6, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S5Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"The series in one line")
        items = [(BLUE_, r"Four guesses: propeller, drag, flood water, help in a turn"),
                 (YELLOW, rf"Drag is the big one: {G['dCd']['a']['t200']:.0f} s to {G['dCd']['z']['t200']:.0f} s on the 200 m"),
                 (AQUA_, r"Test in the right order and each event gives one number"),
                 (ORANGE_, r"Then the simulator stops guessing, and we can trust its advice")]
        takeaways(self, items)
