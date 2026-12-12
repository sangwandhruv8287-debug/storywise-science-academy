from manim import *

# Keyless, deterministic proof-of-pipeline animation.
# Silent visual preview only; not the finished lesson.
config.pixel_width = 854
config.pixel_height = 480
config.frame_rate = 15

NAVY = "#10243A"
CYAN = "#55C8D8"
GOLD = "#F5C451"
MUD = "#9A7048"
WHITE = "#F4F7FB"
GREEN = "#67C587"


class MixturesPreview(Scene):
    def construct(self):
        self.camera.background_color = NAVY
        title = Text("WHY CAN'T EVERY MIXTURE BE SEPARATED THE SAME WAY?",
                     font_size=27, color=WHITE, weight=BOLD)
        title.to_edge(UP, buff=0.35)
        subtitle = Text("Storywise Science Academy • Chemistry pilot",
                        font_size=17, color=CYAN)
        subtitle.next_to(title, DOWN, buff=0.18)
        self.play(Write(title), FadeIn(subtitle))
        self.wait(1)

        samples = [
            ("Muddy water", MUD, "suspension"),
            ("Salt water", CYAN, "solution"),
            ("Milk", WHITE, "colloid"),
            ("Ink", "#7B61A8", "dye mixture"),
        ]
        beakers = VGroup()
        for label, liquid, kind in samples:
            glass = RoundedRectangle(width=1.25, height=1.65, corner_radius=0.12,
                                     stroke_color=WHITE, stroke_width=2)
            fill = Rectangle(width=1.08, height=0.78, stroke_width=0,
                             fill_color=liquid, fill_opacity=0.78)
            fill.move_to(glass.get_center() + DOWN * 0.32)
            fill.align_to(glass, DOWN).shift(UP * 0.13)
            if kind == "suspension":
                specks = VGroup(*[
                    Dot(fill.get_center() + RIGHT * x + UP * y, radius=0.035,
                        color="#493522")
                    for x, y in [(-0.3, 0.1), (-0.1, -0.1), (0.2, 0.15),
                                 (0.35, -0.18), (0.0, 0.22), (-0.35, -0.2)]
                ])
                liquid_group = VGroup(fill, specks)
            else:
                liquid_group = fill
            glass_group = VGroup(glass, liquid_group)
            caption = Text(label, font_size=16, color=WHITE)
            caption.next_to(glass_group, DOWN, buff=0.18)
            beakers.add(VGroup(glass_group, caption))
        beakers.arrange(RIGHT, buff=0.55).move_to(ORIGIN + DOWN * 0.25)
        self.play(LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in beakers],
                              lag_ratio=0.18))
        question = Text("One filter for all four?", font_size=25, color=GOLD)
        question.to_edge(DOWN, buff=0.35)
        self.play(Write(question))
        self.wait(2)
        self.play(FadeOut(beakers), FadeOut(question), FadeOut(title),
                  FadeOut(subtitle))

        heading = Text("1. FILTRATION", font_size=30, color=GOLD, weight=BOLD)
        heading.to_edge(UP, buff=0.35)
        note = Text("Insoluble solid particles can be trapped by filter paper.",
                    font_size=20, color=WHITE)
        note.next_to(heading, DOWN, buff=0.25)
        funnel = Polygon(LEFT * 1.0 + UP * 0.8, RIGHT * 1.0 + UP * 0.8,
                         RIGHT * 0.22 + DOWN * 0.35, LEFT * 0.22 + DOWN * 0.35,
                         color=WHITE, stroke_width=3)
        paper = Line(LEFT * 0.83 + UP * 0.62, RIGHT * 0.83 + UP * 0.62,
                     color=GOLD, stroke_width=4)
        stem = Line(DOWN * 0.35, DOWN * 1.05, color=WHITE, stroke_width=5)
        beaker = VGroup(
            Line(LEFT * 0.62 + DOWN * 1.0, RIGHT * 0.62 + DOWN * 1.0, color=WHITE),
            Line(LEFT * 0.62 + DOWN * 1.0, LEFT * 0.48 + DOWN * 0.05, color=WHITE),
            Line(RIGHT * 0.62 + DOWN * 1.0, RIGHT * 0.48 + DOWN * 0.05, color=WHITE),
        ).shift(DOWN * 1.35)
        trapped = VGroup(*[
            Dot(LEFT * 0.45 + UP * 0.74 + RIGHT * i * 0.18,
                radius=0.055, color=MUD) for i in range(6)
        ])
        clean_drop = Dot(DOWN * 0.82, radius=0.07, color=CYAN)
        diagram = VGroup(funnel, paper, stem, beaker, trapped, clean_drop)
        diagram.shift(UP * 0.1)
        self.play(FadeIn(heading), FadeIn(note))
        self.play(Create(funnel), Create(paper), Create(stem), Create(beaker))
        self.play(FadeIn(trapped), FadeIn(clean_drop))
        result = Text("Residue stays • liquid passes through",
                      font_size=21, color=GREEN)
        result.to_edge(DOWN, buff=0.35)
        self.play(Write(result))
        self.wait(2)
        self.play(FadeOut(VGroup(heading, note, diagram, result)))

        heading2 = Text("2. SALT WATER", font_size=30, color=GOLD, weight=BOLD)
        heading2.to_edge(UP, buff=0.35)
        salt_note = Text("Dissolved particles pass through ordinary filter paper.",
                         font_size=21, color=WHITE)
        salt_note.next_to(heading2, DOWN, buff=0.25)
        water = RoundedRectangle(width=4.2, height=1.5, corner_radius=0.18,
                                 color=CYAN, fill_color=CYAN, fill_opacity=0.16)
        positions = [(-1.5, .35), (-.9, -.3), (-.25, .25), (.45, -.25),
                     (1.2, .32), (1.55, -.25), (-1.25, -.15), (.1, .0)]
        ions = VGroup(*[
            Dot(water.get_center() + RIGHT * x + UP * y, radius=0.07,
                color=GOLD if i % 2 == 0 else CYAN)
            for i, (x, y) in enumerate(positions)
        ])
        model = VGroup(water, ions).move_to(ORIGIN + DOWN * 0.1)
        legend = Text("Simplified particle model", font_size=16, color=CYAN)
        legend.next_to(model, DOWN, buff=0.25)
        conclusion = Text("Choose a method based on the mixture AND your goal.",
                          font_size=22, color=GREEN)
        conclusion.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(heading2), FadeIn(salt_note))
        self.play(Create(water), LaggedStart(*[FadeIn(p) for p in ions],
                                             lag_ratio=0.08))
        self.play(FadeIn(legend))
        self.play(Write(conclusion))
        self.wait(3)
        self.play(FadeOut(VGroup(heading2, salt_note, model, legend, conclusion)))

        end = Text("STORYWISE SCIENCE ACADEMY", font_size=30,
                   color=CYAN, weight=BOLD)
        tagline = Text("Curiosity • Clear models • Sound science",
                       font_size=20, color=WHITE)
        tagline.next_to(end, DOWN, buff=0.3)
        self.play(FadeIn(end, scale=0.9), FadeIn(tagline))
        self.wait(2)
