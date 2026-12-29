"""Series trailer: the eight lines of the list, each with one number for Isurus."""
from common import *

K7, K8, K9, F5 = data("data7"), data("data8"), data("data9"), data("data5")
HOOKS = [(r"one litre of foam lifts 9 N", BLUE_),
         (rf"sideways it drags {K7['k2'] / K7['k1']:.0f} times more water along", ORANGE_),
         (rf"{100 * K8['d']['allow'] / K8['d']['total']:.0f}\,\% of our drag is still a guess", YELLOW),
         (rf"{K9['boll']['Tnet']:.0f} N of pull from two legs", AQUA_),
         (r"the tightest turn is the same at any speed", BLUE_),
         (rf"1$^\circ$ of plane tilts the sub {X['plane']['pitch1']:.0f}$^\circ$", ORANGE_),
         (r"the hull wants to turn sideways", YELLOW),
         (r"pedal harder, and it rolls", AQUA_)]


# seconds each line stays alone on screen: the length of its voice clip plus a short breath (see narration.json)
PACE = [3.25, 3.45, 2.95, 2.75, 3.15, 3.55, 2.75, 2.25]


class T0Title(Scene):
    def construct(self):
        g = VGroup(Tex(r"ISURUS", font_size=40, color=BLUE_), Tex(r"The maths of a human-powered submarine", font_size=56),
                   Tex(r"eight short episodes, one for each line of the list", font_size=30, color=GREY_)).arrange(DOWN, buff=0.4)
        self.play(FadeIn(g[0], shift=DOWN * 0.2)); self.play(Write(g[1]), run_time=1.6); self.play(FadeIn(g[2])); self.wait(2)
        self.play(FadeOut(g))


class T1Topics(Scene):
    def construct(self):
        chapter(self, "The list", r"Physics of submarining")
        for k, (t, (h, c)) in enumerate(zip(TOPICS, HOOKS)):
            y = 2.05 - 0.62 * k
            sq = RoundedRectangle(width=0.48, height=0.48, corner_radius=0.1, stroke_width=0, fill_color=c, fill_opacity=1).move_to([-6.0, y, 0])
            n = Tex(str(k + 1), font_size=30, color=BLACK).move_to(sq)
            a = Tex(t, font_size=33).move_to([0, y, 0]).align_to([-5.5, 0, 0], LEFT)
            b = Tex(h, font_size=30, color=c).move_to([0, y, 0]).align_to([0.6, 0, 0], LEFT)
            self.play(FadeIn(sq, n, a), run_time=0.5); self.play(FadeIn(b, shift=LEFT * 0.15), run_time=0.6); self.wait(PACE[k] - 1.1)
        self.wait(0.8)
        self.play(FadeIn(note(r"built by the HSRW Submarine Team for the Ship Tank Trials 2027 at Haslar", 28).to_edge(DOWN, buff=0.4))); self.wait(5)
        self.play(*[FadeOut(m) for m in self.mobjects])


class T3End(Scene):
    def construct(self):
        g = VGroup(Tex(r"Simple, right?", font_size=60), Tex(r"Start with gravity and buoyancy", font_size=32, color=GREY_)).arrange(DOWN, buff=0.5)
        self.play(Write(g[0]), run_time=1.4); self.play(FadeIn(g[1])); self.wait(2.5)
        self.play(FadeOut(g))
