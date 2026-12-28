"""Isurus series trailer: what the series is about and which episode covers which topic of the classic submarine-physics list."""
from pathlib import Path
import texpatch  # noqa: F401

from manim import *
from isurus2 import chapter, note, BLUE_, ORANGE_, AQUA_, GREY_

config.background_color = "#000000"

TOPICS = [("gravity and buoyancy", "6", BLUE_), ("added mass and inertia", "7", ORANGE_), ("viscous drag", "8", YELLOW),
          ("propeller thrust", "9", AQUA_), ("moments on the rudder", "5", BLUE_), ("moments on the hydroplanes", "5", BLUE_),
          ("lift on the hull", "5", BLUE_), ("coupling", "3, 5", ORANGE_)]
EPS = ["How the simulator works", "Three design decisions", "Why the sub wants to roll", "The tow point", "Steering and depth",
       "Weight and buoyancy", "Added mass", "Viscous drag", "Propeller thrust", "The five events", "Race day is a measurement"]


class T0Title(Scene):
    def construct(self):
        a = Tex(r"ISURUS", font_size=40, color=BLUE_)
        b = Tex(r"The maths of a human-powered submarine", font_size=56)
        c = Tex(r"eleven short episodes, every number from our open simulator", font_size=30, color=GREY_)
        g = VGroup(a, b, c).arrange(DOWN, buff=0.4)
        self.play(FadeIn(a, shift=DOWN * 0.2)); self.play(Write(b), run_time=1.6); self.play(FadeIn(c)); self.wait(2)
        self.play(FadeOut(g))


class T1Topics(Scene):
    def construct(self):
        chapter(self, "The classic list", r"Eight things a submarine must obey")
        rows = VGroup()
        for k, (t, e, c) in enumerate(TOPICS):
            y = 1.9 - 0.62 * k
            a = Tex(t, font_size=34).move_to([0, y, 0]).align_to([-5.2, 0, 0], LEFT)
            b = Tex(rf"Episode {e}", font_size=30, color=c).move_to([0, y, 0]).align_to([1.6, 0, 0], LEFT)
            rows.add(VGroup(a, b))
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.7)
        self.wait(1)
        n = note(r"each one gets its own episode: the formula, the number for Isurus, and what is still a guess", 28).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class T2Plan(Scene):
    def construct(self):
        chapter(self, "The series", r"Eleven episodes")
        cells = VGroup()
        for i, t in enumerate(EPS):
            x0, y = (-5.8 if i < 6 else 0.4), 1.6 - 0.65 * (i % 6)
            n_ = Tex(rf"{i + 1}", font_size=36, color=BLUE_).move_to([x0 + 0.3, y, 0])
            n_.align_to([x0 + 0.65, 0, 0], RIGHT)
            tt = Tex(t, font_size=30).move_to([0, y, 0]).align_to([x0 + 0.95, 0, 0], LEFT)
            cells.add(VGroup(n_, tt))
        left, right = cells[:6], cells[6:]
        for c in list(left) + list(right):
            self.play(FadeIn(c, shift=UP * 0.15), run_time=0.5)
        self.wait(1.5)
        n = note(r"built by the HSRW Submarine Team for the Ship Tank Trials 2027 at Haslar", 28).to_edge(DOWN, buff=0.4)
        self.play(FadeIn(n)); self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class T3End(Scene):
    def construct(self):
        a = Tex(r"Simple, right?", font_size=60)
        b = Tex(r"Start with Episode 1, and find the simulator at hsrwsubmarine.de", font_size=32, color=GREY_)
        g = VGroup(a, b).arrange(DOWN, buff=0.5)
        self.play(Write(a), run_time=1.4); self.play(FadeIn(b)); self.wait(3)
        self.play(FadeOut(g))
