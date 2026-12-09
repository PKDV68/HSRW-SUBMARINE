"""Isurus series, episode 11: the pool tests. Numbers from data7.json, data8.json and data9.json: each pentathlon event
measures one of the guessed model numbers, and the model's own sweep shows how much that number moves the result."""
import json
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from isurus2 import chapter, note, episode_title, BLUE_, ORANGE_, AQUA_, GREY_, RED_

config.background_color = "#000000"
D7, D8, D9 = [json.load(open(f"{HERE}/data{n}.json")) for n in (7, 8, 9)]
RREQ = json.load(open(f"{HERE}/data5.json"))["Rreq"]   # slalom turning radius the course needs
F, SW = D7["f"], D8["sweep"]


class E11S0Title(Scene):
    def construct(self):
        episode_title(self, 11, r"Race day is a measurement", r"four events, four numbers we guessed")


class E11S1Map(Scene):
    def construct(self):
        chapter(self, "Part 1", r"Each event measures one guess")
        rows = [("Bollard pull", rf"thrust and the propeller ($\eta$, figure of merit)", BLUE_),
                ("50 m acceleration", r"added mass: the entrainment factor $f$", ORANGE_),
                ("Slalom", r"added mass again, through the turning radius", AQUA_),
                ("200 m sustained", r"the flooded-hull drag allowance $\Delta C_d$", YELLOW)]
        for i, (ev, what, col) in enumerate(rows):
            y = 1.7 - 1.0 * i
            a = Tex(ev, font_size=36, color=col).move_to([-4.6, y, 0]).align_to([-6.3, 0, 0], LEFT)
            ar = Arrow([-2.3, y, 0], [-1.5, y, 0], buff=0, color=GREY_, stroke_width=3, max_tip_length_to_length_ratio=0.35)
            b = Tex(what, font_size=31).move_to([-1.3, y, 0]).align_to([-1.3, 0, 0], LEFT)
            self.play(FadeIn(a), GrowArrow(ar), FadeIn(b), run_time=0.9); self.wait(0.5)
        n = note(r"the Ship Tank Trials pentathlon is also our measurement campaign", 28).move_to([0, -2.6, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S2Ranges(Scene):
    def construct(self):
        chapter(self, "Part 2", r"How much the guess moves the result")
        cols = [-5.2, -1.4, 2.6]
        hdr = VGroup(Tex(r"event", font_size=27, color=GREY_).move_to([cols[0], 1.9, 0]),
                     Tex(r"the guess, over its range", font_size=27, color=GREY_).move_to([cols[1], 1.9, 0]),
                     Tex(r"what the model predicts", font_size=27, color=GREY_).move_to([cols[2] + 0.9, 1.9, 0]))
        self.play(FadeIn(hdr))
        r1, r2 = SW[0], SW[-1]
        rows = [("200 m", rf"$\Delta C_d$: {r1['dCd']:.2f} to {r2['dCd']:.2f}", rf"{r1['spr']:.0f} s to {r2['spr']:.0f} s", YELLOW),
                ("50 m", rf"$f$: {F[0]['f']:.1f} to {F[-1]['f']:.1f}", rf"{F[0]['t50']:.1f} s to {F[-1]['t50']:.1f} s", ORANGE_),
                ("Slalom", rf"$f$: {F[0]['f']:.1f} to {F[-1]['f']:.1f}", rf"$R_\mathrm{{min}}$ {F[0]['Rmin']:.1f} m to {F[-1]['Rmin']:.1f} m", AQUA_),
                ("Bollard", rf"model: {D9['boll']['Tnet']:.0f} N net", r"the gauge reading replaces it", BLUE_)]
        for i, (ev, g, p, col) in enumerate(rows):
            y = 1.1 - 0.85 * i
            line = VGroup(Tex(ev, font_size=32, color=col).move_to([cols[0], y, 0]).align_to([cols[0] - 0.7, 0, 0], LEFT),
                          Tex(g, font_size=30).move_to([cols[1], y, 0]), Tex(p, font_size=30, color=col).move_to([cols[2] + 0.9, y, 0]))
            self.play(FadeIn(line, shift=UP * 0.1), run_time=0.9); self.wait(0.6)
        n = note(rf"the slalom needs a turning radius of {RREQ:.1f} m or less: only the lower $f$ values pass", 27).move_to([0, -2.6, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S3Plan(Scene):
    def construct(self):
        chapter(self, "Part 3", r"Measure, then put it back in the simulator")
        steps = [(r"1", r"run the event once, log the result and the water temperature"),
                 (r"2", r"change one model number until the simulator gives the same result"),
                 (r"3", r"keep that number, and predict the next event with it"),
                 (r"4", r"if the prediction misses, the model is wrong, not only the number")]
        g = VGroup(*[VGroup(Tex(n, font_size=40, color=YELLOW), Tex(t, font_size=30)).arrange(RIGHT, buff=0.35) for n, t in steps]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        g.move_to([0, 0.3, 0])
        for it in g:
            self.play(FadeIn(it, shift=RIGHT * 0.2), run_time=0.9); self.wait(0.9)
        n = note(r"the added-mass prediction is even a prize at the trials: the Bishop award", 27).move_to([0, -2.6, 0])
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E11S4Summary(Scene):
    def construct(self):
        chapter(self, "Summary", r"The series in one line")
        items = [(YELLOW, rf"Drag allowance: {SW[0]['spr']:.0f} s to {SW[-1]['spr']:.0f} s on the 200 m, until we measure it"),
                 (ORANGE_, rf"Added mass: {F[0]['t50']:.1f} s to {F[-1]['t50']:.1f} s on the 50 m, until we measure it"),
                 (BLUE_, rf"Bollard pull: {D9['boll']['Tnet']:.0f} N predicted, one gauge reading to check it"),
                 (AQUA_, r"Every episode ended with a number to measure: now we have the list")]
        g = VGroup(*[VGroup(Dot(color=c, radius=0.07), Tex(t, font_size=30)).arrange(RIGHT, buff=0.3) for c, t in items]).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        for it in g:
            self.play(FadeIn(it, shift=RIGHT * 0.2), run_time=0.8); self.wait(0.8)
        self.wait(1.5)
        end = Tex(r"Simple, right?", font_size=44, color=GREY_).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(end)); self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])
