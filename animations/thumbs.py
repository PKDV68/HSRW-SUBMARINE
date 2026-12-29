"""YouTube-style thumbnails (1280x720), one per episode. Render with -s to save the last frame."""
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *
from common import label, X, D, data

from common import BLUE_, ORANGE_, AQUA_, GREY_, RED_
config.background_color = "#000000"



K7, K8, K9 = data("data7"), data("data8"), data("data9")


def base(scene, ep, title, img="render", img_w=8.8, img_y=-1.35):
    pic = ImageMobject(f"{HERE}/img/{img}.png").scale_to_fit_width(img_w).move_to([2.6, img_y, 0])
    tag = Tex(rf"\textbf{{ISURUS}} \quad {label(ep)}", font_size=40, color=BLUE_).to_corner(UL, buff=0.55)
    # title lines left-aligned (Tex centres multi-line text)
    t = VGroup(*[Tex(line, font_size=92) for line in title.split("\n")]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    t.next_to(tag, DOWN, buff=0.35, aligned_edge=LEFT)
    scene.add(pic, tag, t)
    return t


def sub_line(big, text):
    return Tex(text, font_size=44, color=GREY_).next_to(big, DOWN, buff=0.2, aligned_edge=LEFT)


class Thumb0(Scene):
    """Trailer."""
    def construct(self):
        pic = ImageMobject(f"{HERE}/img/render.png").scale_to_fit_width(8.8).move_to([2.6, -2.4, 0])
        tag = Tex(r"\textbf{ISURUS} \quad trailer", font_size=40, color=BLUE_).to_corner(UL, buff=0.55)
        t = VGroup(Tex(r"The maths of a", font_size=92), Tex(r"human-powered submarine", font_size=92)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        t.next_to(tag, DOWN, buff=0.35, aligned_edge=LEFT)
        big = Tex(r"8 topics", font_size=130, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(pic, tag, t, big, sub_line(big, r"one short episode each"))


class Thumb1(Scene):
    def construct(self):
        t = base(self, 1, 'Gravity and\nbuoyancy', img_y=-2.4)
        big = Tex(r"9 N", font_size=150, color=AQUA_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"of lift from one litre of foam"))


class Thumb2(Scene):
    def construct(self):
        t = base(self, 2, 'Added mass\nand inertia', img_y=-2.4)
        big = Tex(r"%.0f$\times$" % (K7["k2"] / K7["k1"]), font_size=150, color=BLUE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"more water moved sideways than forward"))


class Thumb3(Scene):
    def construct(self):
        t = base(self, 3, 'Viscous drag', img_y=-2.4)
        big = Tex(r"%.0f\,\%%" % (100 * K8["d"]["allow"] / K8["d"]["total"]), font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"of our drag is still a guess"))


class Thumb4(Scene):
    def construct(self):
        t = base(self, 4, 'Propeller\nthrust', img_y=-2.4)
        big = Tex(r"%.0f N" % K9["boll"]["Tnet"], font_size=150, color=BLUE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"of pull, standing still"))


class Thumb5(Scene):
    def construct(self):
        t = base(self, 5, 'Moments on\nthe rudder', img_y=-2.4)
        big = Tex(r"%.0f to %.0f m" % (D["c"]["Rmin"], D["g1"]["Rmin"]), font_size=150, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"tightest turn, at any speed (model)"))


class Thumb6(Scene):
    def construct(self):
        t = base(self, 6, 'Moments on the\nhydroplanes', img_y=-2.4)
        big = Tex(r"1$^\circ \to$ %.0f$^\circ$" % X["plane"]["pitch1"], font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"one degree of plane tilts the sub"))


class Thumb7(Scene):
    def construct(self):
        t = base(self, 7, 'Lift on\nthe hull', img_y=-2.4)
        big = Tex(r"%.0f$\times$" % X["lift"]["real"], font_size=150, color=AQUA_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"harder than the fins, it turns itself away"))


class Thumb8(Scene):
    def construct(self):
        t = base(self, 8, 'Coupling', img_y=-2.4)
        big = Tex(r"16$^\circ$", font_size=150, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"of heel at full pull (model)"))


class Thumb9(Scene):
    def construct(self):
        t = base(self, 9, 'The tow point', img_y=-2.4)
        big = Tex(r"1 kN", font_size=150, color=ORANGE_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"snatch load, every part checked"))


class Thumb10(Scene):
    def construct(self):
        t = base(self, 10, 'The five\nevents', img_y=-2.4)
        big = Tex(r"%d s" % round(D["r"]["spr"]), font_size=150, color=YELLOW).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"predicted 200 m, before the first pool test"))


class Thumb11(Scene):
    def construct(self):
        t = base(self, 11, 'Race day is\na measurement', img_y=-2.4)
        big = Tex(r"4 guesses", font_size=130, color=AQUA_).next_to(t, DOWN, buff=0.35, aligned_edge=LEFT)
        self.add(big, sub_line(big, r"solved one test at a time"))
