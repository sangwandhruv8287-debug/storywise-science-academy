"""Nine-scene, narration-timed Manim visual track for the mixtures pilot.

The workflow renders one language-specific timeline at a time. Scene durations are
read from the matching eSpeak WAVs, so the video track follows the narration.
"""
import os
import wave
from pathlib import Path
from manim import *

config.pixel_width = 854
config.pixel_height = 480
config.frame_rate = 15

NAVY = "#10243A"
CYAN = "#55C8D8"
GOLD = "#F5C451"
MUD = "#9A7048"
WHITE = "#F4F7FB"
GREEN = "#67C587"
PURPLE = "#9B83D5"


def audio_duration(path):
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()


def label(text, size=20, color=WHITE, bold=False):
    return Text(text, font_size=size, color=color,
                weight=BOLD if bold else NORMAL)


def beaker(color, caption, particles=False):
    glass = RoundedRectangle(width=1.05, height=1.45, corner_radius=0.1,
                             stroke_color=WHITE, stroke_width=2)
    liquid = Rectangle(width=0.88, height=0.62, stroke_width=0,
                       fill_color=color, fill_opacity=0.8)
    liquid.move_to(glass.get_center() + DOWN * 0.28)
    liquid.align_to(glass, DOWN).shift(UP * 0.12)
    items = [glass, liquid]
    if particles:
        for x, y in [(-.28,.12),(-.08,-.08),(.2,.16),(.3,-.16),(.02,.22)]:
            items.append(Dot(liquid.get_center()+RIGHT*x+UP*y,
                             radius=.035, color="#493522"))
    group = VGroup(*items)
    cap = label(caption, 15).next_to(group, DOWN, buff=.14)
    return VGroup(group, cap)


def slide(title, subtitle, art):
    h = label(title, 27, GOLD, True).to_edge(UP, buff=.3)
    s = label(subtitle, 16, WHITE).next_to(h, DOWN, buff=.15)
    art.move_to(DOWN * .65)
    return VGroup(h, s, art)


class MixturesPreview(Scene):
    def construct(self):
        self.camera.background_color = NAVY
        lang = os.environ.get("STORYWISE_LANG", "en")
        base = Path("build/narration") / lang
        durations = [audio_duration(base / f"scene-{i:02d}.wav") for i in range(1, 10)]
        # build_narration inserts 0.35 s between scene WAVs; preserve that hold
        durations = [d + (0.35 if i < 8 else 0.0) for i, d in enumerate(durations)]

        slides = []

        # 1 — Four familiar mixtures
        samples = VGroup(
            beaker(MUD, "Muddy water", True),
            beaker(CYAN, "Salt water"),
            beaker(WHITE, "Milk"),
            beaker(PURPLE, "Coloured ink"),
        ).arrange(RIGHT, buff=.42)
        slides.append(slide("ONE FILTER FOR EVERY MIXTURE?",
                            "Four mixtures — four different separation challenges", samples))

        # 2 — Filtration
        funnel = Polygon(LEFT*1.0+UP*.55, RIGHT*1.0+UP*.55,
                         RIGHT*.22+DOWN*.42, LEFT*.22+DOWN*.42,
                         color=WHITE, stroke_width=3)
        paper = Line(LEFT*.82+UP*.42, RIGHT*.82+UP*.42, color=GOLD, stroke_width=5)
        stem = Line(DOWN*.42, DOWN*1.0, color=WHITE, stroke_width=5)
        residue = VGroup(*[Dot(LEFT*.42+UP*.48+RIGHT*i*.16, radius=.055, color=MUD)
                           for i in range(6)])
        drop = Dot(DOWN*1.18, radius=.08, color=CYAN)
        jar = VGroup(
            Line(LEFT*.62+DOWN*1.75, RIGHT*.62+DOWN*1.75, color=WHITE, stroke_width=3),
            Line(LEFT*.62+DOWN*1.75, LEFT*.5+DOWN*.95, color=WHITE, stroke_width=3),
            Line(RIGHT*.62+DOWN*1.75, RIGHT*.5+DOWN*.95, color=WHITE, stroke_width=3))
        filt = VGroup(funnel, paper, stem, residue, drop, jar)
        slides.append(slide("FILTRATION", "Insoluble solid particles are trapped; liquid passes through", filt))

        # 3 — Dissolved salt passes through
        tank = RoundedRectangle(width=4.8, height=1.55, corner_radius=.16,
                                 color=CYAN, fill_color=CYAN, fill_opacity=.12)
        ions = VGroup(*[Dot(tank.get_center()+RIGHT*x+UP*y, radius=.075,
                            color=GOLD if i%2==0 else CYAN)
                        for i,(x,y) in enumerate([(-1.8,.35),(-1.2,-.3),(-.6,.2),
                        (0,-.32),(.65,.3),(1.3,-.2),(1.8,.25),(.1,.38)])])
        model = VGroup(tank, ions)
        model.add(label("Dissolved particles travel with the water", 17, CYAN).next_to(tank, DOWN, buff=.22))
        slides.append(slide("SALT WATER IS A SOLUTION", "Ordinary filter paper does not remove dissolved salt", model))

        # 4 — Evaporation and distillation
        left_flask = Circle(radius=.48, color=WHITE).shift(LEFT*1.55+DOWN*.2)
        left_neck = Rectangle(width=.25, height=.55, color=WHITE).next_to(left_flask, UP, buff=-.05)
        left_vapour = Arrow(left_flask.get_top()+UP*.35, left_flask.get_top()+UP*1.05, color=CYAN)
        left_txt = label("Evaporation\nrecover the solid", 16).next_to(left_flask, DOWN, buff=.55)
        right_flask = Circle(radius=.43, color=WHITE).shift(RIGHT*1.45+DOWN*.2)
        condenser = Rectangle(width=1.45, height=.3, color=CYAN).rotate(-.2).next_to(right_flask, RIGHT, buff=.05)
        receiver = RoundedRectangle(width=.5, height=.65, corner_radius=.08, color=WHITE).next_to(condenser, RIGHT, buff=.1)
        right_txt = label("Distillation\nrecover the solvent", 16).next_to(right_flask, DOWN, buff=.55)
        heat = label("HEAT", 13, GOLD).next_to(left_flask, DOWN, buff=.05)
        apparatus = VGroup(left_flask,left_neck,left_vapour,left_txt,right_flask,condenser,receiver,right_txt,heat)
        slides.append(slide("WHAT DO WE WANT TO RECOVER?", "Evaporation leaves the solid; distillation also collects the solvent", apparatus))

        # 5 — Colloid and Tyndall effect
        milk = RoundedRectangle(width=2.5, height=1.45, corner_radius=.15,
                                 color=WHITE, fill_color=WHITE, fill_opacity=.12)
        droplets = VGroup(*[Dot(milk.get_center()+RIGHT*x+UP*y, radius=.07, color=WHITE)
                            for x,y in [(-.8,.3),(-.3,-.2),(.2,.35),(.7,-.25),(.85,.25),(-.75,-.35)]])
        beam = Arrow(LEFT*3.1, LEFT*1.4, color=GOLD, stroke_width=5)
        scatter = VGroup(*[Line(LEFT*1.35+UP*y, LEFT*.65+UP*(y+.22), color=GOLD, stroke_width=2)
                           for y in [-.35,0,.35]])
        colloid = VGroup(milk,droplets,beam,scatter,
                         label("Milk: an emulsion-type colloid",17).next_to(milk, DOWN, buff=.22))
        slides.append(slide("MILK AND THE TYNDALL EFFECT", "Colloidal particles scatter light — they do not simply dissolve", colloid))

        # 6 — Chromatography
        strip = Rectangle(width=.62, height=2.0, color=WHITE, fill_color=WHITE, fill_opacity=.12)
        baseline = Line(LEFT*.5+DOWN*.58, RIGHT*.5+DOWN*.58, color=GOLD, stroke_width=3)
        spot = Dot(DOWN*.48, radius=.09, color=PURPLE).move_to(strip.get_center()+DOWN*.58)
        bands = VGroup(
            Rectangle(width=.42,height=.18,stroke_width=0,fill_color=PURPLE,fill_opacity=1).move_to(strip.get_center()+UP*.15),
            Rectangle(width=.42,height=.18,stroke_width=0,fill_color=CYAN,fill_opacity=1).move_to(strip.get_center()+UP*.55),
            Rectangle(width=.42,height=.18,stroke_width=0,fill_color=GOLD,fill_opacity=1).move_to(strip.get_center()+UP*.88))
        front = DashedLine(LEFT*.55+UP*1.1, RIGHT*.55+UP*1.1, color=GREEN)
        chrom = VGroup(strip,baseline,spot,bands,front,
                       label("Solvent front",15,GREEN).next_to(front, RIGHT, buff=.15),
                       label("Separated dye bands",16).next_to(strip, RIGHT, buff=.85))
        slides.append(slide("PAPER CHROMATOGRAPHY", "A solvent carries dyes at different rates; not every ink separates visibly", chrom))

        # 7 — Select method by mixture and goal
        cards = VGroup(
            label("INSOLUBLE SOLID  →  FILTRATION",17,CYAN,True),
            label("DISSOLVED SOLID  →  EVAPORATION",17,GOLD,True),
            label("RECOVER SOLVENT  →  DISTILLATION",17,GREEN,True),
            label("DYES  →  CHROMATOGRAPHY",17,PURPLE,True),
        ).arrange(DOWN, aligned_edge=LEFT, buff=.22)
        slides.append(slide("CHOOSE THE METHOD", "Ask what is mixed — and what you want to separate", cards))

        # 8 — Learner challenge
        challenge = VGroup(
            label("You have salt water.",23,WHITE,True),
            label("A  Get only the salt",20,GOLD),
            label("B  Get the salt AND the water",20,CYAN),
            label("Pause and decide before the answer.",17,GREEN),
        ).arrange(DOWN, buff=.25)
        slides.append(slide("YOUR TURN!", "Which method matches each goal?", challenge))

        # 9 — Recap
        recap = VGroup(
            label("FILTER  •  EVAPORATE  •  DISTIL  •  SEPARATE DYES",19,GOLD,True),
            label("The mixture and your goal determine the method.",20,WHITE),
            label("What is in the mixture — and what do we want back?",17,CYAN),
        ).arrange(DOWN, buff=.3)
        slides.append(slide("THE BIG IDEA", "One method cannot separate every mixture", recap))

        previous = None
        for index, (content, duration) in enumerate(zip(slides, durations)):
            if previous is not None:
                self.remove(previous)
            self.play(FadeIn(content), run_time=.25)
            hold = max(0.1, duration - .25)
            self.wait(hold)
            previous = content
