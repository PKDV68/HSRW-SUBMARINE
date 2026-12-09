"""YouTube-style thumbnails (1280x720), one per episode. Render with -s to save the last frame."""
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *

BLUE_, ORANGE_, AQUA_, GREY_, RED_ = ManimColor("#338ced"), ManimColor("#e76624"), ManimColor("#00a888"), ManimColor("#8a8a8a"), ManimColor("#ff5a3c")
config.background_color = "#000000"


def base(scene, ep, title, img="render", img_w=8.8, img_y=-1.35):
    pic = ImageMobject(f"{HERE}/img/{img}.png").scale_to_fit_width(img_w).move_to([2.6, img_y, 0])
    tag = Tex(rf"\textbf{{ISURUS}} \quad Episode {ep}", font_size=40, color=BLUE_).to_corner(UL, buff=0.55)
    # title lines left-aligned (Tex centres multi-line text)
    t = VGroup(*[Tex(line, font_size=92) for line in title.split("\n")]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    t.next_to(tag, DOWN, buff=0.35, aligned_edge=LEFT)
    scene.add(pic, tag, t)
    return t


def sub_line(big, text):
    return Tex(text, font_size=44, color=GREY_).next_to(big, DOWN, buff=0.2, aligned_edge=LEFT)


class Thumb1(Scene):
    def construct(self):
        t = base(self, 1, "The maths of\na submarine")
        eq = MathTex(r"m_\text{eff}\,\dot v = T - R", font_size=88).next_to(t, DOWN, buff=0.45, aligned_edge=LEFT)
        eq[0][0:4].set_color(AQUA_); eq[0][-3].set_color(BLUE_); eq[0][-1].set_color(ORANGE_)
        self.add(eq)


class Thumb6(Scene):
    def construct(self):
        t = base(self, 6, "Weight and\nbuoyancy", img_y=-2.2)
        big = Tex(r"9 N", font_size=150, color=AQUA_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"of lift from one litre of foam"))


class Thumb7(Scene):
    def construct(self):
        t = base(self, 7, "Added mass", img_y=-2.2)
        big = Tex(r"13$\times$", font_size=150, color=BLUE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"more water moved sideways than forward"))


import json as _j
DATA1 = _j.load(open(__import__("pathlib").Path(__file__).resolve().parent / "data.json"))
DATA9 = _j.load(open(__import__("pathlib").Path(__file__).resolve().parent / "data9.json"))


class Thumb8(Scene):
    def construct(self):
        t = base(self, 8, "Viscous drag", img_y=-2.2)
        big = Tex(r"0.8 s", font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"per newton of drag on the 200 m"))


class Thumb9(Scene):
    def construct(self):
        t = base(self, 9, "Propeller\nthrust", img_y=-2.2)
        big = Tex(r"%d N" % round(DATA9["boll"]["Tnet"]), font_size=150, color=BLUE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"bollard pull from a standing start"))


class Thumb11(Scene):
    def construct(self):
        t = base(self, 11, "Race day is\na measurement", img_y=-2.2)
        big = Tex(r"4 guesses", font_size=130, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"and the four events that measure them"))


class Thumb10(Scene):
    def construct(self):
        t = base(self, 10, "The five\nevents", img_y=-2.2)
        big = Tex(r"%d s" % round(DATA1["r"]["spr"]), font_size=150, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"predicted 200 m, before the first pool test"))


class Thumb2(Scene):
    def construct(self):
        t = base(self, 2, "Three design\ndecisions", img_y=-2.2)
        big = Tex(r"$-4.0$ s", font_size=150, color=AQUA_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"on the 200 m, with a tail cone"))


class Thumb3(Scene):
    def construct(self):
        t = base(self, 3, "Why it wants\nto roll", img="sketch", img_w=7.2, img_y=-2.75)
        big = MathTex(r"\varphi = 35^\circ", font_size=130, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"heel at cruise, as trimmed now"))


class Thumb5(Scene):
    def construct(self):
        t = base(self, 5, "Steering\nand depth", img_y=-2.3)
        big = Tex(r"$5\times$", font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"the hull out-turns the fins (ideal flow)"))


class Thumb4(Scene):
    def construct(self):
        t = base(self, 4, r"The tow point")
        big = Tex(r"1 kN", font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"snatch load, every part checked"))
