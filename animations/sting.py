"""Shared 3D opening sting for the Isurus series: the hull orbits, then the series title."""
import numpy as np
import texpatch  # noqa: F401
from manim import *
from common import TOPICS, BONUS

BLUE_, ORANGE_, AQUA_, GREY_ = ManimColor("#338ced"), ManimColor("#e76624"), ManimColor("#00a888"), ManimColor("#8a8a8a")
HULL = ManimColor("#123e7a")
config.background_color = "#000000"

L, W, H = 2.6, 0.50, 0.67   # ISURUS hull (m); drawn at 1 m = 1.9 units
K = 1.9


def hull():
    a, b, c = L / 2 * K, W / 2 * K, H / 2 * K
    def f(u, v):  # u along the hull, v around it; slightly fuller nose than tail
        x = a * np.cos(u)
        r = np.sin(u) * (1 + 0.08 * np.cos(u))
        return np.array([x, b * r * np.cos(v), c * r * np.sin(v)])
    s = Surface(f, u_range=[0.02, PI - 0.02], v_range=[0, TAU], resolution=(28, 36), fill_color=HULL, fill_opacity=1,
                checkerboard_colors=[HULL, ManimColor("#164a8f")], stroke_color=ManimColor("#2a5fae"), stroke_width=0.3)
    return s


def fin(angle):
    a = L / 2 * K
    # root follows the hull surface near the tail, tips at ~0.33 m from the axis (CAD: +-132/165 mm fins on a tapered tail)
    def r_at(x):
        u = np.arccos(np.clip(x / a, -1, 1)); return (H if abs(np.cos(angle)) > 0.5 else W) / 2 * K * np.sin(u) * (1 + 0.08 * np.cos(u))   # top and bottom fins sit on the tall side
    x0, x1, t0, t1 = 0.74 * a, 0.93 * a, 0.86 * a, 0.97 * a
    pts = [[x0, 0, r_at(x0) - 0.02], [x1, 0, r_at(x1) - 0.02], [t1, 0, 0.66], [t0, 0, 0.66]]
    poly = Polygon(*[np.array(p) for p in pts], fill_color=ORANGE_, fill_opacity=1, stroke_color=WHITE, stroke_width=1.2)
    return poly.rotate(angle, axis=RIGHT, about_point=ORIGIN)


def prop():
    x = L / 2 * K + 0.08
    hub = Dot3D(point=[x, 0, 0], radius=0.06, color=GREY_)
    blades = VGroup(*[Polygon([x, 0, 0.03], [x + 0.05, 0.09, 0.3], [x, 0.0, 0.34], [x - 0.05, -0.09, 0.3],
                              fill_color=ORANGE_, fill_opacity=1, stroke_width=1, stroke_color=WHITE).rotate(k * TAU / 3, axis=RIGHT, about_point=ORIGIN) for k in range(3)])
    return VGroup(hub, blades)


class Sting(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=70 * DEGREES, theta=-115 * DEGREES, zoom=1.45)
        sub = VGroup(hull(), *[fin(a) for a in (0, PI / 2, PI, 3 * PI / 2)], prop())
        sub.shift(OUT * 0.35)
        self.play(FadeIn(sub), run_time=1.2)
        self.begin_ambient_camera_rotation(rate=0.55)
        pr = sub[-1]
        pr.add_updater(lambda m, dt: m.rotate(dt * 4, axis=RIGHT, about_point=m[0].get_center()))
        self.wait(3.2)
        title = Tex(r"\textbf{ISURUS}", font_size=96)
        sub_t = Tex(r"the maths of a human-powered submarine", font_size=34, color=GREY_)
        g = VGroup(title, sub_t).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.45)
        team = Tex(r"HSRW Submarine Team", font_size=28, color=BLUE_).to_edge(UP, buff=0.5)
        self.add_fixed_in_frame_mobjects(g, team)
        g.set_opacity(0); team.set_opacity(0)
        self.play(g.animate.set_opacity(1), team.animate.set_opacity(1), run_time=1.2)
        self.wait(1.6)
        self.stop_ambient_camera_rotation()
        pr.clear_updaters()
        self.play(FadeOut(sub), FadeOut(g), FadeOut(team), run_time=0.9)


class EndCard(Scene):
    def construct(self):
        g = VGroup(Tex(r"ISURUS series", font_size=34, color=GREY_),
                   Tex(r"\texttt{hsrwsubmarine.de/sim}", font_size=56, color=BLUE_),
                   Tex(r"\texttt{hsrwsubmarine.de/trim}", font_size=40, color=AQUA_),
                   Tex(r"HSRW Submarine Team $\cdot$ STT 2027, Haslar", font_size=28, color=GREY_),
                   Tex(r"Created by Pablo De Villota for the HSRW Submarine Team", font_size=26, color=GREY_)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(g[0]), Write(g[1]), run_time=1.2)
        self.play(FadeIn(g[2]), FadeIn(g[3]), FadeIn(g[4]))
        self.wait(2.5)
        self.play(FadeOut(g))


# End cards: End1 ... End7 point to the next line of the list, End8 leads to the bonus videos
class _EndNext(EndCard):
    ep = 0

    def construct(self):
        if self.ep < 8:
            top, big = rf"Next, {self.ep + 1} of 8", TOPICS[self.ep]
        elif self.ep == 8:
            top, big = r"That was the whole list", r"Next: three bonus videos"
        elif self.ep < 11:
            top, big = rf"Next, bonus {self.ep + 1}", BONUS[self.ep - 8]
        else:
            top, big = r"That was the last one", r"See you at the pool"
        nx = VGroup(Tex(top, font_size=30, color=GREY_), Tex(big, font_size=60)).arrange(DOWN, buff=0.3)
        self.play(FadeIn(nx[0], shift=DOWN * 0.15), Write(nx[1]), run_time=1.2)
        self.wait(1.6)
        self.play(FadeOut(nx, shift=UP * 0.4), run_time=0.6)
        super().construct()


for _n in range(1, 12):
    globals()[f"End{_n}"] = type(f"End{_n}", (_EndNext,), {"ep": _n, "__module__": __name__})
