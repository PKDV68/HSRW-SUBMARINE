"""Isurus series, episodes 2 and 3. Data from data.json / data2.json (exported from sim/engine.js)."""
import json
import re
import numpy as np
from pathlib import Path
import texpatch  # noqa: F401

HERE = Path(__file__).resolve().parent
from manim import *

D = json.load(open(f"{HERE}/data.json"))
E = json.load(open(f"{HERE}/data2.json"))
P, C, R = D["p"], D["c"], D["r"]
BLUE_, ORANGE_, AQUA_, GREY_ = ManimColor("#338ced"), ManimColor("#e76624"), ManimColor("#00a888"), ManimColor("#8a8a8a")
RED_ = ManimColor("#ff5a3c")
config.background_color = "#000000"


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


def episode_title(scene, ep, title, sub):
    e = Tex(rf"Episode {ep}", font_size=34, color=BLUE_)
    t = Tex(title, font_size=64)
    s = Tex(sub, font_size=30, color=GREY_)
    g = VGroup(e, t, s).arrange(DOWN, buff=0.35)
    scene.play(FadeIn(e, shift=DOWN * 0.2))
    scene.play(Write(t), run_time=1.5)
    scene.play(FadeIn(s))
    scene.wait(1.5)
    scene.play(FadeOut(g, shift=UP * 0.5))


# =============================================================== EPISODE 2
class E2S0Title(Scene):
    def construct(self):
        episode_title(self, 2, r"Three design decisions", r"what the simulator says we should change on Isurus")
        eq = MathTex(r"m_\text{eff}", r"\,\frac{dv}{dt}", r"=", r"T", r"-", r"R", font_size=80)
        eq[0].set_color(AQUA_); eq[3].set_color(BLUE_); eq[5].set_color(ORANGE_)
        self.play(Write(eq))
        items = VGroup(
            Tex(r"1.\ \ propeller pitch \quad$\to T$", font_size=36),
            Tex(r"2.\ \ tail hub \quad$\to R$", font_size=36),
            Tex(r"3.\ \ rudder size \quad$\to$ slalom", font_size=36)).arrange(DOWN, aligned_edge=LEFT, buff=0.3).next_to(eq, DOWN, buff=0.8)
        items[0][0][-1].set_color(BLUE_); items[1][0][-1].set_color(ORANGE_)
        self.play(LaggedStart(*[FadeIn(i, shift=RIGHT * 0.3) for i in items], lag_ratio=0.4))
        self.wait(2)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E2S1Pitch(Scene):
    def construct(self):
        chapter(self, "Decision 1", r"Propeller pitch")
        pit = E["pitch"]
        pds = [q["pd"] for q in pit]

        # propeller blade sketch: pitch = how far it would screw forward per turn
        ax = Axes(x_range=[0, 2.4, 0.5], y_range=[0, 160, 50], x_length=6.4, y_length=4.0,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(LEFT, buff=0.8).shift(DOWN * 0.45)
        ax.add_coordinates()
        xl = Tex(r"speed (m/s)", font_size=27, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = Tex(r"N", font_size=27, color=GREY_).next_to(ax.y_axis, UP, buff=0.1)
        self.play(Create(ax), FadeIn(xl, yl))
        pd = ValueTracker(1.0)

        def row(x):
            i = min(range(len(pds)), key=lambda k: abs(pds[k] - x))
            return pit[i]

        def blend(key):
            x = pd.get_value()
            j = max(0, min(len(pds) - 2, int((x - pds[0]) / 0.05)))
            a, b = pit[j], pit[j + 1]
            f = max(0, min(1, (x - a["pd"]) / (b["pd"] - a["pd"])))
            return [(qa["v"], qa[key] + (qb[key] - qa[key]) * f) for qa, qb in zip(a["curves"], b["curves"])]

        def scal(key):
            x = pd.get_value()
            return lerp_list([(q["pd"], q[key]) for q in pit], key, x)

        drag = ax.plot_line_graph([q["v"] for q in pit[0]["curves"]], [q["drag"] for q in pit[0]["curves"]], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        tp = always_redraw(lambda: ax.plot_line_graph([v for v, _ in blend("tPeak")], [t for _, t in blend("tPeak")], add_vertex_dots=False, line_color=BLUE_, stroke_width=3))
        ts = always_redraw(lambda: ax.plot_line_graph([v for v, _ in blend("tSus")], [t for _, t in blend("tSus")], add_vertex_dots=False, line_color=AQUA_, stroke_width=3))
        dot = always_redraw(lambda: Dot(ax.c2p(scal("v"), np.interp(scal("v"), [q["v"] for q in pit[0]["curves"]], [q["drag"] for q in pit[0]["curves"]])), color=WHITE))
        self.play(Create(drag), run_time=0.8)
        self.play(FadeIn(tp), FadeIn(ts), FadeIn(dot))
        # direct labels that ride on the line ends as the pitch changes
        ymax = ax.y_range[1]
        dend = pit[0]["curves"][-1]
        leg = VGroup(always_redraw(lambda: Tex(r"$T$, 350 W", color=BLUE_, font_size=27).next_to(ax.c2p(*blend("tPeak")[-1]), RIGHT, buff=0.12)),
                     always_redraw(lambda: Tex(r"$T$, 180 W", color=AQUA_, font_size=27).next_to(ax.c2p(*blend("tSus")[-1]), RIGHT, buff=0.12)),
                     Tex(r"$R$, drag", color=ORANGE_, font_size=27).next_to(ax.c2p(dend["v"], min(ymax, dend["drag"])), RIGHT, buff=0.12))
        self.play(FadeIn(leg))

        # live readouts
        def readout(label, key, unit, d):
            lab = Tex(label, font_size=30, color=GREY_)
            num = DecimalNumber(scal(key), num_decimal_places=d, font_size=44)
            num.add_updater(lambda m: m.set_value(scal(key)))
            u = Tex(unit, font_size=30, color=GREY_)
            return VGroup(lab, num, u)
        r_pd = VGroup(MathTex(r"P/D", font_size=44), DecimalNumber(1.0, num_decimal_places=2, font_size=56, color=YELLOW))
        r_pd[1].add_updater(lambda m: m.set_value(pd.get_value()))
        r_pd.arrange(RIGHT, buff=0.3)
        rows = VGroup(readout(r"cadence", "cad", r"rpm", 0), readout(r"bollard pull", "boll", r"N", 0), readout(r"200 m time", "spr", r"s", 1), readout(r"50 m time", "acc", r"s", 1))
        panel = VGroup(r_pd, *rows)
        lw = max(rw[0].width for rw in rows)
        for rw in rows:  # numbers in one column, units on the baseline
            rw[1].next_to(rw[0], RIGHT, buff=0.3 + lw - rw[0].width); glue(rw[2], rw[1], 0.15)
        panel.arrange(DOWN, aligned_edge=LEFT, buff=0.42).to_edge(RIGHT, buff=0.9).shift(DOWN * 0.3)
        for rw in rows:  # keep units glued when numbers change width
            rw[2].add_updater(lambda m, rw=rw: glue(m, rw[1], 0.15))
        self.play(FadeIn(panel))
        self.wait(0.5)
        self.play(pd.animate.set_value(0.6), run_time=3, rate_func=smooth)
        self.wait(0.6)
        self.play(pd.animate.set_value(1.6), run_time=5, rate_func=smooth)
        self.wait(0.6)
        self.play(pd.animate.set_value(1.0), run_time=2.5, rate_func=smooth)
        self.wait(0.5)

        # verdict: plot the events against pitch
        self.play(*[FadeOut(m) for m in (tp, ts, dot, drag, ax, xl, yl, leg)], panel.animate.to_edge(RIGHT, buff=0.9))
        ax2 = Axes(x_range=[0.6, 1.6, 0.2], y_range=[-8, 2, 2], x_length=6.4, y_length=3.2,
                   axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(LEFT, buff=0.8).shift(UP * 0.35)
        ax2.y_axis.add_numbers(x_values=[-8, -6, -4, -2, 2], font_size=22)
        # x tick labels on a baseline at the bottom: the y = 0 axis runs through the curves, so labels there get crossed
        xb = VGroup(Line(ax2.c2p(0.6, -8), ax2.c2p(1.6, -8), color=GREY_, stroke_width=2))
        for xv in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6):
            xb.add(Line(ax2.c2p(xv, -8), ax2.c2p(xv, -8) + DOWN * 0.07, color=GREY_, stroke_width=2),
                   MathTex(f"{xv:.1f}", font_size=22).move_to(ax2.c2p(xv, -8) + DOWN * 0.25))
        b0 = [q for q in pit if abs(q["pd"] - 1.0) < 1e-6][0]
        better = lambda q, k, up: (q[k] / b0[k] - 1) * 100 if up else (b0[k] / q[k] - 1) * 100
        l1 = ax2.plot_line_graph(pds, [better(q, "boll", 1) for q in pit], add_vertex_dots=False, line_color=BLUE_, stroke_width=3)
        l2 = ax2.plot_line_graph(pds, [better(q, "spr", 0) for q in pit], add_vertex_dots=False, line_color=ORANGE_, stroke_width=3)
        yl2 = Tex(r"\% better than $P/D = 1$", font_size=27, color=GREY_).next_to(ax2, UP, buff=0.1).align_to(ax2, LEFT)
        xl2 = MathTex(r"P/D", font_size=28, color=GREY_).next_to(xb, DOWN, buff=0.1).align_to(ax2, RIGHT)
        self.play(Create(ax2), FadeIn(yl2, xl2, xb))
        self.play(Create(l1), Create(l2), run_time=1.5)
        lab1 = Tex(r"bollard pull", color=BLUE_, font_size=28).next_to(ax2.c2p(1.45, -4.5), RIGHT, buff=0.1)
        lab2 = Tex(r"200 m time", color=ORANGE_, font_size=28).next_to(ax2.c2p(0.66, -5.0), RIGHT, buff=0.15)
        self.play(FadeIn(lab1, lab2))
        band = Rectangle(width=ax2.c2p(1.6, 0)[0] - ax2.c2p(0.6, 0)[0], height=ax2.c2p(0, 1.0)[1] - ax2.c2p(0, -1.0)[1], fill_color=WHITE, fill_opacity=0.06, stroke_width=0).move_to(ax2.c2p(1.1, 0))
        self.play(FadeIn(band))
        bo = [q for q in pit if abs(q["pd"] - 0.9) < 1e-6][0]; ra = [q for q in pit if abs(q["pd"] - 1.15) < 1e-6][0]
        mk = VGroup(Dot(ax2.c2p(0.9, better(bo, "boll", 1)), color=WHITE), Dot(ax2.c2p(1.15, better(ra, "spr", 0)), color=WHITE))
        self.play(FadeIn(mk, scale=2))
        v = VGroup(Tex(rf"Best bollard prop $P/D\approx0.9$, best race prop $\approx1.15$: only 1--2\,\% apart.", font_size=32),
                   Tex(r"The pilot's cadence absorbs it: 77 rpm at 0.6, 40 rpm at 1.6.", font_size=28, color=GREY_),
                   Tex(r"Pitch and gearing do the same job: keep the legs near 60 rpm. We are at 56.", font_size=28, color=YELLOW)).arrange(DOWN, buff=0.15).to_edge(DOWN, buff=0.3)
        self.play(FadeOut(panel), FadeIn(v, shift=UP * 0.2))
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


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


class E2S2Tail(Scene):
    def construct(self):
        chapter(self, "Decision 2", r"Tail hub")
        sub = sub_img(7.0, [-1.3, 1.2, 0])
        hub = sub[0].get_right()
        hat = tophat().scale(0.8); hat.shift(hub + RIGHT * 0.02 - hat[0].get_left())
        self.play(FadeIn(sub, shift=RIGHT * 0.5), run_time=1.2)
        self.bring_to_back(sub)
        self.play(FadeIn(hat))
        hl = Tex(r"top-hat tow bearing (D47): needed for bollard pull", font_size=28, color=GREY_).move_to([0.6, 2.95, 0])
        self.play(FadeIn(hl))
        # wake swirl behind the hat
        swirl = VGroup(*[Arc(radius=0.12 + 0.05 * i, start_angle=0, angle=PI * 1.4, color=ORANGE_, stroke_width=2).move_to(hat.get_right() + RIGHT * (0.35 + 0.28 * i) + UP * 0.05 * (-1) ** i) for i in range(4)])
        self.play(LaggedStart(*[Create(s) for s in swirl], lag_ratio=0.2), run_time=1.2)
        e1 = MathTex(r"R_\text{hub} = \tfrac12 \rho v^2 \,(C_dA)_\text{hub}", font_size=42).shift(DOWN * 0.4)
        self.play(Write(e1))
        th, co = E["hub"]["tophat"], E["hub"]["cone"]
        q = 0.5 * C["rho"] * th["v"] ** 2
        vals = VGroup(MathTex(r"(C_dA)_\text{hub} = 0.0045\ \text{m}^2", font_size=36), MathTex(rf"\Rightarrow\ R_\text{{hub}} = {th['drag']['hub']:.1f}\ \text{{N}}", font_size=36, color=ORANGE_)).arrange(RIGHT, buff=0.4).next_to(e1, DOWN, buff=0.4)
        self.play(FadeIn(vals))
        self.wait(1.5)
        cn = cone().scale(0.8); cn.shift(hub + RIGHT * 0.02 - cn[0].get_left())
        hl2 = Tex(r"for racing: swap in a faired tail cone (same ball-lock pin)", font_size=28, color=YELLOW).move_to(hl)
        vals2 = VGroup(MathTex(r"(C_dA)_\text{hub} = 0.0006\ \text{m}^2", font_size=36), MathTex(rf"\Rightarrow\ R_\text{{hub}} = {0.5*C['rho']*co['v']**2*0.0006:.1f}\ \text{{N}}", font_size=36, color=AQUA_)).arrange(RIGHT, buff=0.4).move_to(vals)
        self.play(Transform(hat, cn), FadeOut(swirl), Transform(hl, hl2), Transform(vals, vals2), run_time=1.5)
        self.wait(0.6)
        # result bars
        res = VGroup(
            Tex(rf"cruise speed: {th['v']:.2f} $\to$ {co['v']:.2f} m/s", font_size=34),
            Tex(rf"200 m: {th['spr']:.1f} $\to$ {co['spr']:.1f} s \quad (${co['spr']-th['spr']:.1f}$ s)", font_size=40, color=AQUA_),
            Tex(rf"50 m: {th['acc']:.1f} $\to$ {co['acc']:.1f} s", font_size=34)).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.5)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in res], lag_ratio=0.3))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E2S3Rudders(Scene):
    def construct(self):
        chapter(self, "Decision 3", r"Rudder size")
        rud = E["rud"]
        s, n = P["poleGap"], P["poles"]
        sx = 11.0 / ((n - 1) * s + s); x0 = -5.5 + sx * s / 2; ex = 6.5; y0 = 1.9
        poles = VGroup(*[Dot([x0 + sx * s * i, y0, 0], color=WHITE, radius=0.07) for i in range(n)])
        self.play(LaggedStart(*[FadeIn(p, scale=2) for p in poles], lag_ratio=0.05))
        span = ValueTracker(0.10)
        get = lambda key: lerp_list([(q["span"], q[key]) for q in rud], key, span.get_value())
        at = lambda sp, key: lerp_list([(q["span"], q[key]) for q in rud], key, sp)
        A_req = rud[0]["A"]
        req = DashedVMobject(ParametricFunction(lambda x: np.array([x0 + sx * x, y0 + ex * sx * A_req * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2], color=GREY_, stroke_width=2), num_dashes=120)
        # the path drawn is the cautious case: the hull adds nothing to the rudders (g_t = 1)
        path = always_redraw(lambda: ParametricFunction(lambda x: np.array([x0 + sx * x, y0 + ex * sx * get("Ause1") * np.cos(np.pi * x / s), 0]), t_range=[-s / 2, (n - 1) * s + s / 2],
                                                         color=BLUE_ if get("clear1") >= P["poleClear"] - 1e-3 else YELLOW, stroke_width=3))
        self.play(Create(req), run_time=1.2)
        self.play(FadeIn(path))
        rl = Tex(r"needed path (0.5 m clearance)", font_size=27, color=GREY_).next_to(poles, UP, buff=0.55).align_to(poles, LEFT)
        self.play(FadeIn(rl))

        eq = MathTex(r"R_\text{min} = \frac{2\,m_\text{eff}}{\rho\, g_t\, n_r\, S\, C_L}", r"\qquad S = \text{span}\times\text{chord}", font_size=40).shift(UP * 0.15)
        self.play(Write(eq))
        cap = lambda t, c=GREY_, fs=28: Tex(t, font_size=fs, color=c).next_to(eq, DOWN, buff=0.22).set_x(0)
        ok = cap(r"$g_t$ is a guess: how much the hull helps its rudders. So check both ends.")
        self.play(FadeIn(ok))
        self.wait(1.2)
        # rudder drawing that grows
        chord = 0.20
        rudder = always_redraw(lambda: Rectangle(width=chord * 5, height=span.get_value() * 5, fill_color=ORANGE_, fill_opacity=1, stroke_color=WHITE, stroke_width=2).move_to([-5.2, -2.75, 0], aligned_edge=DOWN))
        base = Line([-5.9, -2.75, 0], [-4.5, -2.75, 0], color=GREY_)  # low enough that the 24 cm rudder doesn't reach the caption
        rlab = always_redraw(lambda: Tex(rf"{span.get_value()*100:.0f} $\times$ 20 cm", font_size=28).next_to(base, DOWN, buff=0.15))
        self.play(Create(base), FadeIn(rudder), FadeIn(rlab))

        def ro(label, fn, d, unit, col=WHITE):
            lab = Tex(label, font_size=29, color=GREY_)
            num = DecimalNumber(fn(), num_decimal_places=d, font_size=38, color=col)
            num.add_updater(lambda m: m.set_value(fn()))
            u = Tex(unit, font_size=28, color=GREY_)
            return VGroup(lab, num, u)
        rows = VGroup(ro(r"turn radius needed", lambda: rud[0]["Rreq"], 1, r"m"),
                      ro(r"possible if the hull helps ($g_t = 2$)", lambda: get("Rmin"), 1, r"m", BLUE_),
                      ro(r"possible if it adds nothing ($g_t = 1$)", lambda: get("Rmin1"), 1, r"m", YELLOW),
                      ro(r"pole clearance in that cautious case", lambda: max(0, get("clear1")), 2, r"m", YELLOW),
                      ro(r"200 m time", lambda: get("spr"), 1, r"s"))
        for rw in rows:
            rw[1].next_to(rw[0], RIGHT, buff=0.3); glue(rw[2], rw[1])
            rw[2].add_updater(lambda m, rw=rw: glue(m, rw[1]))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to([1.2, -2.2, 0])
        col = max(rw[0].get_right()[0] for rw in rows) + 0.3  # numbers in one column, left-aligned
        for rw in rows:
            rw[1].align_to([col, 0, 0], LEFT)
            glue(rw[2], rw[1])
        self.play(FadeIn(rows))
        self.wait(0.6)
        self.play(span.animate.set_value(0.15), run_time=2.5, rate_func=smooth)
        self.play(Transform(ok, cap(rf"today, 15 cm: fine if the hull helps, only {at(0.15, 'clear1'):.2f} m of clearance if it does not", YELLOW)))
        self.wait(2.5)
        new = cap(r"17 cm: the full 0.5 m, even if the hull adds nothing", BLUE_)
        self.play(FadeOut(ok), span.animate.set_value(0.17), run_time=1.5, rate_func=smooth); self.play(FadeIn(new)); ok = new
        self.wait(2)
        new = cap(r"bigger still: no gain in the slalom, only extra drag on the 200 m")
        self.play(FadeOut(ok), span.animate.set_value(0.24), run_time=2); self.play(FadeIn(new)); ok = new
        self.wait(1.8)
        self.play(FadeOut(ok), span.animate.set_value(0.17), run_time=1.5)
        self.play(FadeIn(cap(rf"Pick $\approx$17\,cm $\times$ 20\,cm: {at(0.17, 'spr') - at(0.15, 'spr'):.1f} s slower on the 200 m, safe either way.", YELLOW, 32)))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E2S4Summary(Scene):
    def construct(self):
        h = Tex(r"What to change", font_size=56).to_edge(UP, buff=0.8)
        th, co = E["hub"]["tophat"], E["hub"]["cone"]
        rows = VGroup(
            Tex(rf"\textbf{{Tail cone for racing}} \quad ${co['spr']-th['spr']:.1f}$ s on the 200 m", font_size=36, color=AQUA_),
            Tex(r"\textbf{Rudders} $\approx$ 17 $\times$ 20 cm \quad clear the poles even if the hull adds nothing", font_size=36, color=BLUE_),
            Tex(r"\textbf{Keep} the pitch and the 8:1 gear \quad 56 rpm is close to the best cadence", font_size=36),
            Tex(r"\textbf{Calibrate}: one timed run, one bollard test, one turning circle", font_size=36, color=YELLOW)).arrange(DOWN, aligned_edge=LEFT, buff=0.7).next_to(h, DOWN, buff=0.9)
        self.play(Write(h))
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.3), run_time=0.8)
            self.wait(0.4)
        self.wait(2.5)
        nx = Tex(r"Next: why the sub wants to roll", font_size=34, color=GREY_).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(nx))
        self.wait(1.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


# =============================================================== EPISODE 3
RL = E["roll"]
MG = RL["m"] * RL["g"]
BGM = 0.0202  # metres: BG from the trim ledger v4 (about 20 mm)


BG_X = 4   # B-G gap on screen: this many times larger than the hull scale (6 units per metre)


def section(bg_px=6 * BGM * BG_X):
    """front view of the hull: ellipse W x H, with G and B marks (BG exaggerated on screen)"""
    hull = Ellipse(width=RL["W"] * 6, height=RL["H"] * 6, color=WHITE, stroke_width=3, fill_color="#0d2a52", fill_opacity=1)
    keel = Line(hull.get_bottom() + UP * 0.15, hull.get_bottom() + DOWN * 0.25, color=GREY_, stroke_width=4)
    hatch = Arc(radius=0.55, start_angle=PI * 0.25, angle=PI * 0.5, color=AQUA_, stroke_width=5).move_to(hull.get_top() + DOWN * 0.1)
    G = Dot(ORIGIN, color=ORANGE_, radius=0.08)
    B = Dot(UP * bg_px, color=BLUE_, radius=0.08)
    return VGroup(hull, keel, hatch, G, B)


class E3S0Title(Scene):
    def construct(self):
        episode_title(self, 3, r"Why the sub wants to roll", r"stability, and the torque the pilot puts into the hull")


class E3S1Righting(Scene):
    def construct(self):
        chapter(self, "Part 1", r"The righting moment")
        sec = section().shift(LEFT * 3.2 + DOWN * 0.3)
        self.play(FadeIn(sec, scale=0.9))
        G, B = sec[3], sec[4]
        gl = MathTex("G", color=ORANGE_, font_size=36).next_to(G, RIGHT, buff=0.15)  # B left, G right: labels don't touch
        bl = MathTex("B", color=BLUE_, font_size=36).next_to(B, LEFT, buff=0.15)
        self.play(FadeIn(gl, bl))
        txt = VGroup(Tex(r"$G$: centre of gravity (where the weight acts)", font_size=30, color=ORANGE_),
                     Tex(r"$B$: centre of buoyancy (where the lift acts)", font_size=30, color=BLUE_),
                     Tex(r"$\overline{BG} \approx 20$ mm on Isurus (trim ledger, Dec 2026)", font_size=30)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).to_edge(RIGHT, buff=0.6).shift(UP * 1.5)
        self.play(LaggedStart(*[FadeIn(t) for t in txt], lag_ratio=0.4))
        ex = note(rf"(gap drawn {BG_X}$\times$ larger)", 28).to_corner(DL, buff=0.4)
        self.play(FadeIn(ex))
        self.wait(1)
        self.play(FadeOut(gl, bl))
        phi = ValueTracker(0)
        sec.add_updater(lambda m: None)
        piv = G.get_center()
        sec_ref = sec.copy()

        def rolled():
            m = sec_ref.copy().rotate(phi.get_value() * DEGREES, about_point=piv)
            return m
        live = always_redraw(rolled)
        self.remove(sec)
        self.add(live)
        Wv = always_redraw(lambda: Arrow(piv, piv + DOWN * 0.95, buff=0, color=ORANGE_, stroke_width=5))
        Bv = always_redraw(lambda: Arrow(rolled()[4].get_center(), rolled()[4].get_center() + UP * 0.95, buff=0, color=BLUE_, stroke_width=5))
        wl = always_redraw(lambda: MathTex("mg", color=ORANGE_, font_size=32).next_to(Wv, RIGHT, buff=0.1))
        blb = always_redraw(lambda: MathTex("mg", color=BLUE_, font_size=32).next_to(Bv, RIGHT, buff=0.1))
        self.play(GrowArrow(Wv), GrowArrow(Bv), FadeIn(wl, blb))
        self.play(phi.animate.set_value(30), run_time=2)
        def gz():   # the lever arm between the two force lines: extend both lines below the hull and mark the gap
            if abs(phi.get_value()) <= 3:
                return VectorizedPoint(piv)
            xb, yb = rolled()[4].get_x(), piv[1] - 1.85
            return VGroup(DashedLine([piv[0], piv[1] - 1.0, 0], [piv[0], yb - 0.1, 0], color=ORANGE_, stroke_width=2, dash_length=0.06),
                          DashedLine([xb, rolled()[4].get_y(), 0], [xb, yb - 0.1, 0], color=BLUE_, stroke_width=2, dash_length=0.06),
                          Line([piv[0], yb, 0], [xb, yb, 0], color=YELLOW, stroke_width=6))
        arm = always_redraw(gz)
        armlab = always_redraw(lambda: MathTex(r"\overline{GZ} = \overline{BG}\,\sin\varphi", font_size=30, color=YELLOW).move_to([piv[0], piv[1] - 2.25, 0]) if abs(phi.get_value()) > 3 else VectorizedPoint(piv))
        self.play(FadeIn(arm), FadeIn(armlab))
        eq = MathTex(r"M_\text{right}", r"=", r"mg\,\overline{BG}\,\sin\varphi", font_size=46).next_to(txt, DOWN, buff=0.7)
        eq[0].set_color(BLUE_)
        self.play(Write(eq))
        mx = MathTex(rf"M_\text{{right,max}} = {RL['m']}\cdot 9.81\cdot {BGM:.4f} = {MG*BGM:.1f}\ \text{{N\,m}}", font_size=36).next_to(eq, DOWN, buff=0.4)
        self.play(Write(mx))
        self.play(phi.animate.set_value(-20), run_time=2, rate_func=there_and_back_with_pause)
        self.play(phi.animate.set_value(0), run_time=1.5)
        small = Tex(rf"{MG*BGM:.0f} N\,m is like {MG*BGM/9.81:.1f} kg hanging on a 1 m arm", font_size=30, color=YELLOW).to_edge(DOWN, buff=0.45).shift(RIGHT * 2.6)
        self.play(FadeIn(small))
        self.wait(2.5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3S2Torque(Scene):
    def construct(self):
        chapter(self, "Part 2", r"The propeller twists the hull")
        eq = MathTex(r"Q", r"=", r"\frac{P_\text{shaft}}{2\pi n}", font_size=50).to_edge(UP, buff=1.3).shift(RIGHT * 2.5)
        eq[0].set_color(ORANGE_)
        self.play(Write(eq))
        sub_note = Tex(r"the prop pushes the water round one way,\\the water pushes the sub round the other way", font_size=28, color=GREY_).next_to(eq, DOWN, buff=0.3)
        self.play(FadeIn(sub_note))
        sec = section().shift(LEFT * 3.4 + DOWN * 0.6)
        self.play(FadeIn(sec))
        piv = sec[3].get_center()
        ref = sec.copy()
        phi = ValueTracker(0)
        live = always_redraw(lambda: ref.copy().rotate(phi.get_value() * DEGREES, about_point=piv))
        self.remove(sec); self.add(live)
        torque = always_redraw(lambda: Arc(radius=2.4, start_angle=PI * 0.62, angle=PI * 0.5, color=ORANGE_, stroke_width=6).move_arc_center_to(piv).add_tip(tip_length=0.25))
        self.play(Create(torque))
        # direct labels (never colour alone): torque arrow, G, B and the hatch, all tracking the rolling hull
        qlab = MathTex("Q", color=ORANGE_, font_size=40).move_to(piv + 2.8 * np.array([np.cos(PI * 0.87), np.sin(PI * 0.87), 0]))
        def hdir():   # unit vector from the pivot to the hatch: G and B labels turn with the hull, away from the hatch label
            c = live[2].get_center(); d = c - piv
            return d / np.linalg.norm(d)
        glab = always_redraw(lambda: MathTex("G", color=ORANGE_, font_size=32).next_to(live[3], np.array([hdir()[1], -hdir()[0], 0]), buff=0.12))
        blab = always_redraw(lambda: MathTex("B", color=BLUE_, font_size=32).next_to(live[4], np.array([-hdir()[1], hdir()[0], 0]), buff=0.12))

        def hatch_lab():
            c = live[2].get_center()
            d = (c - piv) / np.linalg.norm(c - piv)
            return Tex("hatch", font_size=27, color=AQUA_).move_to(c - d * 0.5)  # inside the hull, clear of the Q arrow
        hlab = always_redraw(hatch_lab)
        self.play(FadeIn(qlab, glab, blab, hlab))
        tab = VGroup(
            Tex(rf"cruise, 180 W: $Q = {RL['Qcruise']:.1f}$ N\,m", font_size=32),
            Tex(rf"bollard, 350 W: $Q = {RL['Qboll']:.1f}$ N\,m", font_size=32),
            Tex(rf"hull can resist at most {MG*BGM:.1f} N\,m", font_size=32, color=BLUE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(sub_note, DOWN, buff=0.5)
        self.play(FadeIn(tab[0]), FadeIn(tab[1]))
        self.play(FadeIn(tab[2]))
        eqb = MathTex(r"mg\,\overline{BG}\,\sin\varphi = Q", r"\ \Rightarrow\ ", r"\varphi = \arcsin\frac{Q}{mg\,\overline{BG}}", font_size=40).next_to(tab, DOWN, buff=0.5)
        self.play(Write(eqb))
        ph_c = np.degrees(np.arcsin(RL["Qcruise"] / (MG * BGM)))
        ph_b = np.degrees(np.arcsin(RL["Qboll"] / (MG * BGM)))
        ang = always_redraw(lambda: MathTex(rf"\varphi = {phi.get_value():.0f}^\circ", font_size=44, color=YELLOW).next_to(live, DOWN, buff=0.4))
        self.add(ang)
        self.play(phi.animate.set_value(ph_c), run_time=3, rate_func=smooth)
        cl = Tex(rf"cruise: heels {ph_c:.0f}$^\circ$", font_size=34, color=YELLOW).next_to(eqb, DOWN, buff=0.35)
        self.play(FadeIn(cl))
        self.wait(1.5)
        bl = Tex(rf"bollard: heels {ph_b:.0f}$^\circ$\\with $\overline{{BG}}$ of 5 mm it would roll over", font_size=30, color=RED_).next_to(eqb, DOWN, buff=0.35)
        self.play(Transform(cl, bl))
        self.play(phi.animate.set_value(ph_b), run_time=3, rate_func=smooth)
        self.wait(1.5)
        self.play(phi.animate.set_value(0), run_time=1.5)
        cav = note(r"first-order: ignores the pilot bracing and fin roll control\\at speed; at bollard pull the fins do nothing", 28).to_corner(DR, buff=0.3)
        self.play(FadeOut(cl), FadeIn(cav))
        self.wait(3)
        self.play(*[FadeOut(m) for m in self.mobjects])


class E3S3Fix(Scene):
    def construct(self):
        chapter(self, "Part 3", r"How much $\overline{BG}$ do we need?")
        ax = Axes(x_range=[0, 40, 10], y_range=[0, 90, 30], x_length=6.2, y_length=3.5,
                  axis_config={"color": GREY_, "include_tip": False, "font_size": 22}).to_edge(LEFT, buff=0.9).shift(UP * 0.05)
        ax.add_coordinates()
        xl = MathTex(r"\overline{BG}\ \text{(mm)}", font_size=28, color=GREY_).next_to(ax.x_axis, DOWN, buff=0.35).align_to(ax, RIGHT)
        yl = Tex(r"heel angle $\varphi$ ($^\circ$)", font_size=27, color=GREY_).next_to(ax, UP, buff=0.1).align_to(ax, LEFT)
        self.play(Create(ax), FadeIn(xl, yl))

        def heel(Q, bg):
            r = Q / (MG * bg / 1000)
            return np.degrees(np.arcsin(r)) if r < 1 else 90
        for Q, col, lab in ((RL["Qboll"], ORANGE_, "bollard, 350 W"), (RL["Qcruise"], BLUE_, "cruise, 180 W")):
            xs = np.linspace(1, 40, 200)
            g = ax.plot_line_graph(xs, [heel(Q, x) for x in xs], add_vertex_dots=False, line_color=col, stroke_width=3)
            self.play(Create(g), run_time=1.3)
            t = Tex(lab, font_size=28, color=col).next_to(ax.c2p(40, 90 if Q == RL["Qboll"] else 78), LEFT, buff=0)
            self.play(FadeIn(t))
        ten = DashedLine(ax.c2p(0, 10), ax.c2p(40, 10), color=GREY_)
        tl = Tex(r"10$^\circ$", font_size=28, color=GREY_).next_to(ax.c2p(40, 10), RIGHT, buff=0.1)
        self.play(Create(ten), FadeIn(tl))
        bg = ValueTracker(20)
        dc = always_redraw(lambda: Dot(ax.c2p(bg.get_value(), heel(RL["Qcruise"], bg.get_value())), color=WHITE))
        db = always_redraw(lambda: Dot(ax.c2p(bg.get_value(), heel(RL["Qboll"], bg.get_value())), color=WHITE))
        vl = always_redraw(lambda: DashedLine(ax.c2p(bg.get_value(), 0), ax.c2p(bg.get_value(), 68), color=WHITE, stroke_width=1.5))  # stops below the curve labels
        self.play(FadeIn(dc, db, vl))
        # section on the right showing the bollard heel live
        sec = section().scale(0.75).move_to([4.2, 0.6, 0])
        piv = sec[3].get_center()

        def live_sec():
            s = section(6 * bg.get_value() / 1000 * BG_X).scale(0.75).move_to([4.2, 0.6, 0])
            p = s[3].get_center()
            return s.rotate(heel(RL["Qboll"], bg.get_value()) * DEGREES * (1 if heel(RL["Qboll"], bg.get_value()) < 90 else 1.6), about_point=p)
        ls = always_redraw(live_sec)
        cap = always_redraw(lambda: Tex(rf"bollard pull at $\overline{{BG}} = {bg.get_value():.0f}$ mm", font_size=28).next_to([4.2, -1.4, 0], DOWN, buff=0))
        self.play(FadeIn(ls), FadeIn(cap))
        self.play(bg.animate.set_value(5), run_time=2.5, rate_func=smooth)
        self.play(bg.animate.set_value(33), run_time=4, rate_func=smooth)
        req_b = RL["Qboll"] / (MG * np.sin(np.radians(10))) * 1000
        req_c = RL["Qcruise"] / (MG * np.sin(np.radians(10))) * 1000
        res = VGroup(Tex(rf"$\le 10^\circ$ at cruise: $\overline{{BG}} \ge {req_c:.0f}$ mm", font_size=30, color=BLUE_),
                     Tex(rf"$\le 10^\circ$ at bollard pull: $\overline{{BG}} \ge {req_b:.0f}$ mm", font_size=30, color=ORANGE_)).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(DR, buff=0.5).shift(UP * 0.2)
        self.play(FadeIn(res, shift=UP * 0.2))
        self.wait(2)
        how = VGroup(Tex(r"How: foam as high as possible, lead low on the keel,", font_size=30, color=YELLOW),
                     Tex(r"heavy cylinders low. Then check it in Isurus Trim and the pool.", font_size=30, color=YELLOW)).arrange(DOWN, buff=0.1).to_edge(DOWN, buff=0.15)
        self.play(FadeOut(res), run_time=0.6)  # sequential: the two blocks share the bottom of the frame
        self.play(FadeIn(how))
        self.wait(3.5)
        self.play(*[FadeOut(m) for m in self.mobjects])
        end = VGroup(Tex(r"Isurus series", font_size=30, color=GREY_), Tex(r"\texttt{hsrwsubmarine.de/sim}", font_size=54, color=BLUE_), Tex(r"\texttt{hsrwsubmarine.de/trim}", font_size=40, color=AQUA_)).arrange(DOWN, buff=0.35)
        self.play(FadeIn(end[0]), Write(end[1]), FadeIn(end[2]))
        nx = VGroup(Tex(r"Next: the tow point", font_size=34, color=GREY_), Tex(r"Created by Pablo De Villota for the HSRW Submarine Team", font_size=26, color=GREY_)).arrange(DOWN, buff=0.25).to_edge(DOWN, buff=0.5)
        self.play(FadeIn(nx))
        self.wait(2.5)
        self.play(FadeOut(end), FadeOut(nx))
