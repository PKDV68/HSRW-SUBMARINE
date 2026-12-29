"""Shared by all episodes: colours, captions, chapter headers, title card, summary list and the drawings used more than once.
Data comes from data*.json (exported from ../sim/engine.js) and ledger6.json (team documents)."""
import json
import re
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401
from manim import *

HERE = Path(__file__).resolve().parent
BLUE_, ORANGE_, AQUA_, GREY_ = ManimColor("#338ced"), ManimColor("#e76624"), ManimColor("#00a888"), ManimColor("#8a8a8a")
RED_ = ManimColor("#ff5a3c")
config.background_color = "#000000"
G0 = 9.81


def data(name):
    return json.load(open(HERE / f"{name}.json"))


D, E, X = data("data"), data("data2"), data("data12")   # simulator, design studies, parts added for the eight-episode series
P, C, R = D["p"], D["c"], D["r"]
L6 = data("ledger6")                                    # team documents (sources noted inside)

# The series follows Prof. Megill's list "Physics of Submarining", one episode per line, same order.
TOPICS = ["Gravity and buoyancy", "Added mass and inertia", "Viscous drag", "Propeller thrust",
          "Moments on the rudder", "Moments on the hydroplanes", "Lift on the hull", "Coupling"]
# Bonus videos after the list: useful for the team, but not a line on the slide.
BONUS = ["The tow point", "The five events", "Race day is a measurement"]


def label(ep):
    return rf"{ep} of {len(TOPICS)}" if ep <= len(TOPICS) else rf"Bonus {ep}"


def chapter(scene, num, title):
    n = Tex(rf"{num}", font_size=50, color=GREY_)  # 50 * 0.55 shrink = 27.5 pt, the series minimum
    t = Tex(title, font_size=58)
    g = VGroup(n, t).arrange(DOWN, buff=0.3)
    scene.play(FadeIn(n, shift=UP * 0.2), Write(t), run_time=1.2)
    scene.wait(0.6)
    scene.play(g.animate.scale(0.55).to_corner(UL, buff=0.35), run_time=0.8)
    return g


def one(text, size=30, color=WHITE, maxw=12.9):
    """A caption that stays on one line: LaTeX would wrap it at its own page width. Very long ones shrink to fit the frame."""
    if "\\\\" not in text:
        text = r"\mbox{" + text + "}"
    t = Tex(text, font_size=size, color=color)
    return t.scale(maxw / t.width) if t.width > maxw else t


def note(text, size=31, color=GREY_):
    return one(text, size, color)


def takeaways(scene, items, end_text=r"Simple, right?"):
    """Summary card list: numbered colour badges, the point being said is lit, earlier ones dim, then all together."""
    rows = VGroup()
    for i, (c, t) in enumerate(items, 1):
        sq = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.12, stroke_width=0, fill_color=c, fill_opacity=1)
        num = Tex(str(i), font_size=34, color=BLACK).move_to(sq)
        row = VGroup(VGroup(sq, num), one(t, 32)).arrange(RIGHT, buff=0.35)
        if row.width > 12.6:   # long lines shrink a little instead of running off the frame
            row.scale(12.6 / row.width)
        rows.add(row)
    rows.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to([0, 0.2, 0])
    prev = None
    for r in rows:
        anims = [FadeIn(r, shift=RIGHT * 0.25)]
        if prev is not None:
            anims.append(prev.animate.set_opacity(0.4))
        scene.play(*anims, run_time=0.8)
        scene.wait(0.8)
        prev = r
    scene.play(*[r.animate.set_opacity(1) for r in rows], run_time=0.6)
    scene.wait(1.5)
    end = Tex(end_text, font_size=44, color=GREY_).to_edge(DOWN, buff=0.9)
    scene.play(FadeIn(end))
    scene.wait(2)
    scene.play(*[FadeOut(m) for m in scene.mobjects])


_DESC = {}


def glue(u, num, buff=0.12):
    """Put a unit after a number on the same baseline (descenders like the p in rpm hang below it)."""
    if not getattr(u, "tex_string", "").strip():  # empty unit
        return u.next_to(num, RIGHT, buff=buff)
    fs = round(u.font_size)
    if fs not in _DESC:
        _DESC[fs] = Tex("p", font_size=fs).height - Tex("o", font_size=fs).height
    u.next_to(num, RIGHT, buff=buff, aligned_edge=DOWN)
    tex = u.tex_string if hasattr(u, "tex_string") else ""
    if re.search(r"[gjpqy]", re.sub(r"\\[a-zA-Z]+", "", tex)):
        u.shift(DOWN * _DESC[fs])
    return u


def lerp_list(rows, key, x):
    """interpolate row[key] at row-parameter x (rows sorted by their first field value)"""
    xs = [r[0] for r in rows]
    if x <= xs[0]: return rows[0][1]
    if x >= xs[-1]: return rows[-1][1]
    for (a, va), (b, vb) in zip(rows, rows[1:]):
        if a <= x <= b:
            f = (x - a) / (b - a)
            return va + (vb - va) * f


def episode_title(scene, ep, sub):
    """Title card: the topic, and where it sits on the list of eight."""
    bonus = ep > len(TOPICS)
    last = len(TOPICS) + (len(BONUS) if bonus else 0)
    e = Tex(label(ep) if bonus else rf"Physics of submarining, {label(ep)}", font_size=34, color=BLUE_)
    t = Tex((TOPICS + BONUS)[ep - 1], font_size=64)
    s = one(sub, 30, GREY_)
    g = VGroup(e, t, s).arrange(DOWN, buff=0.35).shift(UP * 0.9)
    marks = VGroup()
    for i in range(1, last + 1):
        on = i == ep
        sq = RoundedRectangle(width=0.62, height=0.62, corner_radius=0.12, stroke_width=0 if on else 2, stroke_color=GREY_, fill_color=BLUE_, fill_opacity=1 if on else 0)
        marks.add(VGroup(sq, Tex(str(i), font_size=34, color=BLACK if on else GREY_).move_to(sq)))
    marks.arrange(RIGHT, buff=0.28).move_to([0, -2.1, 0])
    scene.play(FadeIn(e, shift=DOWN * 0.2), FadeIn(marks))
    scene.play(Write(t), run_time=1.5)
    scene.play(FadeIn(s))
    scene.wait(1.5)
    scene.play(FadeOut(g, shift=UP * 0.5), FadeOut(marks))


# ---- drawings
def hull_top(w=5.2, h=1.25):
    """top view: hull, rudders at the tail (as one blade, seen from above), centre of gravity"""
    hull = Ellipse(width=w, height=h, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    cg = VGroup(Circle(radius=0.11, color=WHITE, stroke_width=2), Dot(radius=0.04, color=WHITE)).move_to(LEFT * 0.25)
    return VGroup(hull, cg)


def rudder_at(hull, delta_deg, length=0.7):
    tail = hull.get_right() + LEFT * 0.05
    r = Line(tail, tail + RIGHT * length, color=ORANGE_, stroke_width=9)
    return r.rotate(-delta_deg * DEGREES, about_point=tail)


def sub_img(width, center):
    """real Isurus render, nose left, prop right. Returns Group(axis_ref, image); axis_ref spans nose tip to prop hub."""
    img = ImageMobject(f"{HERE}/img/render_flip.png").scale_to_fit_width(width).move_to(center)
    cx, cy = img.get_center()[0], img.get_center()[1]
    ref = Line([cx - width / 2 + width * 0.015, cy, 0], [cx + width / 2 - width * 0.012, cy, 0], stroke_opacity=0)
    return Group(ref, img)


def tophat():
    return VGroup(RoundedRectangle(width=0.75, height=0.46, corner_radius=0.08, color=WHITE, fill_color=GREY_, fill_opacity=1, stroke_width=2).move_to([3.82, 0, 0]),
                  Circle(radius=0.11, color=ORANGE_, stroke_width=4).move_to([4.3, 0, 0]))


def cone():
    return VGroup(Polygon([3.45, 0.23, 0], [4.35, 0.02, 0], [4.35, -0.02, 0], [3.45, -0.23, 0], color=WHITE, fill_color=GREY_, fill_opacity=1, stroke_width=2),
                  VectorizedPoint([4.35, 0, 0]))


def sub_side(hub="tophat"):
    hull = Ellipse(width=6.0, height=1.3, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    nose = Arc(radius=0.66, start_angle=PI / 2, angle=PI, color=WHITE, stroke_width=0).move_to(hull.get_left() + RIGHT * 0.33)
    fin_t = Polygon([2.2, 0.5, 0], [2.75, 1.15, 0], [3.05, 1.15, 0], [2.85, 0.3, 0], color=WHITE, fill_color=ORANGE_, fill_opacity=1, stroke_width=2)
    fin_b = fin_t.copy().flip(RIGHT).shift(DOWN * 0)
    fin_b.move_to([fin_t.get_x(), -fin_t.get_y(), 0])
    shaft = Line([3.0, 0, 0], [3.35, 0, 0], color=GREY_, stroke_width=4)
    blades = VGroup(Ellipse(width=0.16, height=0.75, color=WHITE, fill_color=ORANGE_, fill_opacity=1, stroke_width=1.5).move_to([3.35, 0.37, 0]),
                    Ellipse(width=0.16, height=0.75, color=WHITE, fill_color=ORANGE_, fill_opacity=1, stroke_width=1.5).move_to([3.35, -0.37, 0]))
    return VGroup(hull, fin_t, fin_b, shaft, blades)
