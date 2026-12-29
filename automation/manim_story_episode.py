""""Animated 2D character-led chemistry episode prototype.

Original recurring cast, expressive silhouettes, scene-specific motion graphics,
animated experiment props and dialogue-synchronised pacing. This remains a
2D production upgrade; it is not represented as finished 3D animation.
"""
import math
import os
import wave
from pathlib import Path
from manim import *

config.pixel_width = 1280
config.pixel_height = 720
config.frame_rate = 24

NAVY = "#10243A"
WHITE = "#F4F7FB"
GOLD = "#F5C451"
CYAN = "#55C8D8"
GREEN = "#67C587"
PURPLE = "#9B83D5"
MUD = "#9A7048"
SKIN = "#F2C6A0"


def duration(path):
    with wave.open(str(path), "rb") as audio:
        return audio.getnframes() / audio.getframerate()


def label(text, size=26, color=WHITE, bold=False):
    return Text(text, font_size=size, color=color, weight=BOLD if bold else NORMAL)


def character(name, accent, role):
    """A small original character rig with distinct costume/silhouette details."""
    head = Circle(radius=0.34, stroke_color=SKIN, stroke_width=2,
                  fill_color=SKIN, fill_opacity=1)
    hair = VGroup()
    if role == "Dhruv":
        hair = VGroup(Arc(radius=.35, start_angle=.05, angle=PI-.1,
                          color="#24364B", stroke_width=11).shift(UP*.06),
                      Polygon(LEFT*.28+UP*.18, LEFT*.12+UP*.42,
                              RIGHT*.02+UP*.28, color="#24364B",
                              fill_color="#24364B", fill_opacity=1))
    elif role == "Diya":
        hair = VGroup(Arc(radius=.39, start_angle=.05, angle=PI-.1,
                          color="#26334A", stroke_width=12).shift(UP*.02),
                      Circle(radius=.09, color=GOLD, fill_opacity=1).move_to(LEFT*.34+UP*.02))
    elif role == "Professor Meera":
        hair = VGroup(Arc(radius=.38, start_angle=.05, angle=PI-.1,
                          color="#39465B", stroke_width=13).shift(UP*.02),
                      Line(LEFT*.28+UP*.1, RIGHT*.28+UP*.1, color="#39465B", stroke_width=5))
    else:
        head = RoundedRectangle(width=.7, height=.62, corner_radius=.16,
                                stroke_color=accent, stroke_width=3,
                                fill_color="#263D56", fill_opacity=1)
        hair = VGroup(Triangle(color=PURPLE, fill_opacity=1).scale(.12).move_to(UP*.42),
                      Line(UP*.31, UP*.52, color=PURPLE, stroke_width=3))
    eyes = VGroup(Dot(LEFT*.12+UP*.05, radius=.035, color="#182638"),
                  Dot(RIGHT*.12+UP*.05, radius=.035, color="#182638"))
    mouth = Arc(radius=.105, start_angle=PI+0.2, angle=PI-.4,
                color="#7A3F3A", stroke_width=2).shift(DOWN*.13)
    face = VGroup(head, hair, eyes, mouth)
    if role == "Professor Meera":
        glasses = VGroup(Circle(radius=.105, color="#34495E", stroke_width=2).shift(LEFT*.12+UP*.05),
                         Circle(radius=.105, color="#34495E", stroke_width=2).shift(RIGHT*.12+UP*.05),
                         Line(LEFT*.015+UP*.05, RIGHT*.015+UP*.05, color="#34495E", stroke_width=2))
        face.add(glasses)
    if role == "SciBot":
        bot_eyes = VGroup(Dot(LEFT*.13+UP*.05, radius=.045, color=CYAN),
                          Dot(RIGHT*.13+UP*.05, radius=.045, color=CYAN))
        face.add(bot_eyes)
    body = RoundedRectangle(width=.68, height=.82, corner_radius=.16,
                            stroke_color=accent, stroke_width=3,
                            fill_color=accent, fill_opacity=.95).next_to(face, DOWN, buff=.04)
    badge = Circle(radius=.075, color=GOLD, fill_opacity=1).move_to(body.get_center()+UP*.12)
    arms = VGroup(
        Line(body.get_left()+RIGHT*.03, body.get_left()+LEFT*.24+DOWN*.22,
             color=accent, stroke_width=6),
        Line(body.get_right()+LEFT*.03, body.get_right()+RIGHT*.24+DOWN*.22,
             color=accent, stroke_width=6))
    legs = VGroup(
        Line(body.get_bottom()+LEFT*.16, body.get_bottom()+LEFT*.16+DOWN*.25,
             color=WHITE, stroke_width=5),
        Line(body.get_bottom()+RIGHT*.16, body.get_bottom()+RIGHT*.16+DOWN*.25,
             color=WHITE, stroke_width=5))
    rig = VGroup(face, body, badge, arms, legs)
    name_tag = label(name, 17, accent, True).next_to(rig, DOWN, buff=.28)
    return VGroup(rig, name_tag)


def jars():
    group = VGroup()
    for color, name in [(MUD, "Muddy water"), (CYAN, "Salt water"),
                        (WHITE, "Milk"), (PURPLE, "Ink")]:
        glass = RoundedRectangle(width=.95, height=1.32, corner_radius=.12,
                                 color=WHITE, stroke_width=3)
        liquid = Rectangle(width=.77, height=.55, stroke_width=0,
                           fill_color=color, fill_opacity=.72).move_to(glass.get_center()+DOWN*.25)
        group.add(VGroup(glass, liquid, label(name, 14).next_to(glass, DOWN, buff=.08)))
    return group.arrange(RIGHT, buff=.35)


def talking_bubble(text, color=CYAN):
    bubble = RoundedRectangle(width=5.5, height=.68, corner_radius=.18,
                              color=color, fill_color="#19344C", fill_opacity=1)
    words = label(text, 19, WHITE, True).move_to(bubble.get_center())
    return VGroup(bubble, words)


class GreatMixtureMystery(Scene):
    def construct(self):
        self.camera.background_color = NAVY
        lang = os.environ.get("STORYWISE_LANG", "en")
        base = Path("build/narration") / lang
        durations = [duration(base / f"scene-{i:02d}.wav") for i in range(1, 9)]
        names = ["Dhruv", "Diya", "Professor Meera", "SciBot"]
        colors = [GOLD, CYAN, GREEN, PURPLE]
        cast = VGroup(*[character(n, c, n) for n, c in zip(names, colors)])
        cast.arrange(RIGHT, buff=.65).scale(.78).to_edge(DOWN, buff=.5)

        titles_en = ["THE GREAT MIXTURE MYSTERY", "THE MUDDY WATER TEST",
                     "THE SALT WATER TWIST", "TWO GOALS, TWO METHODS",
                     "THE MILK LIGHT MYSTERY", "THE SECRET COLOURS",
                     "YOU ARE THE SCIENCE FAIR CAPTAIN", "THE REAL SUPERPOWER"]
        titles_hi = ["मिश्रणों का बड़ा रहस्य", "मिट्टी वाले पानी की जाँच",
                     "नमक वाले पानी का ट्विस्ट", "दो लक्ष्य, दो तरीके",
                     "दूध और रोशनी का रहस्य", "स्याही के छिपे रंग",
                     "अब तुम हो साइंस फ़ेयर कप्तान", "असली सुपरपावर"]
        titles = titles_hi if lang == "hi" else titles_en

        for index, hold in enumerate(durations):
            title = label(titles[index], 32, GOLD, True).to_edge(UP, buff=.35)
            if index == 0:
                prop = jars().scale(.78).move_to(UP*.65)
                action = talking_bubble("ONE FILTER. FOUR MIXTURES. CAN IT WORK?")
                action.next_to(prop, DOWN, buff=.22)
            elif index == 1:
                funnel = Polygon(LEFT*1.05+UP*.65, RIGHT*1.05+UP*.65,
                                 RIGHT*.2+DOWN*.45, LEFT*.2+DOWN*.45,
                                 color=WHITE, fill_color=WHITE, fill_opacity=.12)
                neck = Line(DOWN*.45, DOWN*1.1, color=WHITE, stroke_width=5)
                filter = Line(LEFT*.5+UP*.2, RIGHT*.5+UP*.2, color=CYAN, stroke_width=5)
                drops = VGroup(*[Dot(UP*y, radius=.07, color=MUD) for y in [.45,.1,-.2]])
                prop = VGroup(funnel, neck, filter, drops)
                action = talking_bubble("INSOLUBLE PARTICLES → FILTRATION")
                action.next_to(prop, DOWN, buff=.12)
            elif index == 2:
                vessel = RoundedRectangle(width=4.5, height=1.55, corner_radius=.2,
                                          color=CYAN, fill_color=CYAN, fill_opacity=.1)
                particles = VGroup(*[Dot(RIGHT*x+UP*y, radius=.07,
                                         color=GOLD if k%2 else CYAN)
                                     for k,(x,y) in enumerate([(-1.7,.3),(-1.1,-.3),
                                     (-.4,.2),(.3,-.25),(1,.25),(1.7,-.2)])])
                prop = VGroup(vessel, particles)
                action = talking_bubble("DISSOLVED SALT PASSES THROUGH THE FILTER", GOLD)
                action.next_to(prop, DOWN, buff=.2)
            elif index == 3:
                a = VGroup(Circle(radius=.48, color=WHITE),
                           Arrow(UP*.5, UP*1.15, color=GOLD),
                           label("EVAPORATION", 19, GOLD, True)).arrange(DOWN, buff=.1).shift(LEFT*1.7)
                b = VGroup(Circle(radius=.48, color=WHITE),
                           Arc(radius=.55, start_angle=0, angle=PI, color=CYAN),
                           label("DISTILLATION", 19, CYAN, True)).arrange(DOWN, buff=.1).shift(RIGHT*1.7)
                prop = VGroup(a,b)
                action = talking_bubble("WHAT DO YOU WANT TO RECOVER?")
                action.next_to(prop, DOWN, buff=.1)
            elif index == 4:
                glass = RoundedRectangle(width=2.4, height=1.45, corner_radius=.18,
                                         color=WHITE, fill_color=WHITE, fill_opacity=.1)
                beam = Arrow(LEFT*3, LEFT*1.3, color=GOLD, stroke_width=6)
                rays = VGroup(*[Line(LEFT*1.3+UP*y, LEFT*.45+UP*(y+.23),
                                     color=GOLD, stroke_width=3) for y in [-.3,0,.3]])
                prop = VGroup(glass, beam, rays)
                action = talking_bubble("COLLOIDAL PARTICLES SCATTER LIGHT")
                action.next_to(prop, DOWN, buff=.2)
            elif index == 5:
                strip = Rectangle(width=.7, height=2.2, color=WHITE,
                                  fill_color=WHITE, fill_opacity=.12)
                bands = VGroup(*[Rectangle(width=.48,height=.15,stroke_width=0,
                                           fill_color=c).move_to(UP*y)
                                 for c,y in [(PURPLE,.65),(CYAN,.15),(GOLD,-.35)]])
                solvent = Line(DOWN*1.0+LEFT*.32, DOWN*1.0+RIGHT*.32,
                               color=CYAN, stroke_width=4)
                prop = VGroup(strip,bands,solvent)
                action = talking_bubble("PAPER CHROMATOGRAPHY")
                action.next_to(prop, DOWN, buff=.15)
            elif index == 6:
                cards = VGroup(*[RoundedRectangle(width=1.45,height=.9,corner_radius=.12,
                                                  color=c,fill_color=c,fill_opacity=.15)
                                 for c in [CYAN,GOLD,GREEN,PURPLE]]).arrange(RIGHT,buff=.22)
                prop = cards
                action = talking_bubble("PAUSE • THINK • CHOOSE • REVEAL", GOLD)
                action.next_to(prop, DOWN, buff=.25)
            else:
                prop = label("WHAT IS MIXED?   WHAT DO WE WANT BACK?", 26, CYAN, True)
                action = talking_bubble("THE RIGHT QUESTION IS THE REAL SUPERPOWER", GOLD)
                action.next_to(prop, DOWN, buff=.35)

            prop.move_to(UP*.68)
            if index == 0:
                action.next_to(prop, DOWN, buff=.22)
            scene_group = VGroup(title, prop, action, cast)
            self.play(FadeIn(title, shift=DOWN*.15), run_time=.45)
            self.play(GrowFromCenter(prop), FadeIn(cast, shift=UP*.18), run_time=.65)
            self.play(FadeIn(action, shift=UP*.08), run_time=.35)

            # Keep each animated scene aligned to its narration WAV duration.
            # The intro takes 1.45s and the outro takes 0.22s. Each reaction
            # cycle takes 0.44s; distribute the remaining time evenly without
            # subtracting the reaction time twice or clipping long pauses.
            remaining = max(0.0, hold - 1.45 - 0.22)
            cycles = max(1, math.ceil(remaining / 4.0))
            wait_per_cycle = max(0.0, remaining / cycles - 0.44)
            for cycle in range(cycles):
                speaker = cast[cycle % len(cast)]
                self.play(speaker.animate.shift(UP*.10), run_time=.22)
                self.play(speaker.animate.shift(DOWN*.10), run_time=.22)
                self.wait(wait_per_cycle)
            self.play(FadeOut(scene_group, shift=DOWN*.08), run_time=.22)
