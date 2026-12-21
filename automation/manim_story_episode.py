"""Character-led 2D storyboard prototype for The Great Mixture Mystery.

This is deliberately a lightweight original geometric character treatment, not
finished 3D character animation. Each scene is held to the matching dialogue
track so the bilingual versions share a consistent timeline.
"""
import os,wave
from pathlib import Path
from manim import *
config.pixel_width=1280
config.pixel_height=720
config.frame_rate=24
NAVY="#10243A"; WHITE="#F4F7FB"; GOLD="#F5C451"; CYAN="#55C8D8"; GREEN="#67C587"; PURPLE="#9B83D5"; MUD="#9A7048"

def duration(p):
    with wave.open(str(p),"rb") as w: return w.getnframes()/w.getframerate()
def txt(s,size=28,color=WHITE,bold=False):
    return Text(s,font_size=size,color=color,weight=BOLD if bold else NORMAL)
def character(name,color,pose="normal"):
    head=Circle(radius=.34,stroke_color=color,stroke_width=4,fill_color=color,fill_opacity=.18)
    eyes=VGroup(Dot(LEFT*.12+UP*.05,radius=.035,color=WHITE),Dot(RIGHT*.12+UP*.05,radius=.035,color=WHITE))
    mouth=Arc(radius=.11,start_angle=PI+0.3,angle=PI-.6,color=WHITE).shift(DOWN*.13)
    body=RoundedRectangle(width=.62,height=.88,corner_radius=.14,stroke_color=color,stroke_width=4).next_to(head,DOWN,buff=.06)
    arms=VGroup(Line(body.get_left()+RIGHT*.04,body.get_left()+LEFT*.25+DOWN*.12,color=color,stroke_width=5),Line(body.get_right()+LEFT*.04,body.get_right()+RIGHT*.25+DOWN*.12,color=color,stroke_width=5))
    figure=VGroup(head,eyes,mouth,body,arms)
    label=txt(name,19,color,True).next_to(figure,DOWN,buff=.1)
    return VGroup(figure,label)
def jars():
    items=VGroup()
    for col,name in [(MUD,"Muddy water"),(CYAN,"Salt water"),(WHITE,"Milk"),(PURPLE,"Ink")]:
        glass=RoundedRectangle(width=1.05,height=1.45,corner_radius=.12,color=WHITE)
        liquid=Rectangle(width=.87,height=.62,stroke_width=0,fill_color=col,fill_opacity=.65).move_to(glass.get_center()+DOWN*.28)
        items.add(VGroup(glass,liquid,txt(name,16).next_to(glass,DOWN,buff=.1)))
    return items.arrange(RIGHT,buff=.42)
class GreatMixtureMystery(Scene):
 def construct(self):
    self.camera.background_color=NAVY
    lang=os.environ.get("STORYWISE_LANG","en")
    base=Path("build/narration")/lang
    durations=[duration(base/f"scene-{i:02d}.wav") for i in range(1,9)]
    names=["Dhruv","Diya","Professor Meera","SciBot"]
    colors=[GOLD,CYAN,GREEN,PURPLE]
    cast=VGroup(*[character(n,c) for n,c in zip(names,colors)]).arrange(RIGHT,buff=.75).scale(.82).to_edge(DOWN,buff=.55)
    titles_en=["THE GREAT MIXTURE MYSTERY","THE MUDDY WATER TEST","THE SALT WATER TWIST","TWO GOALS, TWO METHODS","THE MILK LIGHT MYSTERY","THE SECRET COLOURS","YOU ARE THE SCIENCE FAIR CAPTAIN","THE REAL SUPERPOWER"]
    titles_hi=["मिश्रणों का बड़ा रहस्य","मिट्टी वाले पानी की जाँच","नमक वाले पानी का ट्विस्ट","दो लक्ष्य, दो तरीके","दूध और रोशनी का रहस्य","स्याही के छिपे रंग","अब तुम हो साइंस फ़ेयर कप्तान","असली सुपरपावर"]
    titles=titles_hi if lang=="hi" else titles_en
    for i,hold in enumerate(durations):
        title=txt(titles[i],34,GOLD,True).to_edge(UP,buff=.45)
        if i==0:
            prop=jars().scale(.8).move_to(UP*.55)
            action=txt("ONE FILTER. FOUR MIXTURES. CAN IT WORK?",23,CYAN,True).next_to(prop,DOWN,buff=.25)
        elif i==1:
            prop=VGroup(Polygon(LEFT*1.1+UP*.65,RIGHT*1.1+UP*.65,RIGHT*.22+DOWN*.45,LEFT*.22+DOWN*.45,color=WHITE),Line(DOWN*.45,DOWN*1.4,color=WHITE),Circle(radius=.65,color=CYAN).shift(DOWN*1.8),*([Dot(LEFT*.5+UP*.3,radius=.06,color=MUD),Dot(RIGHT*.4+UP*.4,radius=.06,color=MUD)]))
            action=txt("INSOLUBLE PARTICLES → FILTRATION",24,CYAN,True).next_to(prop,DOWN,buff=.15)
        elif i==2:
            vessel=RoundedRectangle(width=4.5,height=1.65,corner_radius=.2,color=CYAN,fill_color=CYAN,fill_opacity=.12)
            dots=VGroup(*[Dot(vessel.get_center()+RIGHT*x+UP*y,radius=.065,color=GOLD if k%2 else CYAN) for k,(x,y) in enumerate([(-1.7,.3),(-1.1,-.3),(-.4,.2),(.3,-.25),(1,.25),(1.7,-.2)])])
            prop=VGroup(vessel,dots); action=txt("DISSOLVED SALT PASSES THROUGH THE FILTER",23,GOLD,True).next_to(prop,DOWN,buff=.2)
        elif i==3:
            a=VGroup(Circle(radius=.48,color=WHITE),Arrow(UP*.5,UP*1.2,color=GOLD),txt("EVAPORATION",20,GOLD,True)).arrange(DOWN,buff=.12).shift(LEFT*1.8)
            b=VGroup(Circle(radius=.48,color=WHITE),Rectangle(width=1.2,height=.25,color=CYAN),txt("DISTILLATION",20,CYAN,True)).arrange(DOWN,buff=.12).shift(RIGHT*1.8)
            prop=VGroup(a,b); action=txt("WHAT DO YOU WANT TO RECOVER?",24,WHITE,True).to_edge(UP,buff=1.35)
        elif i==4:
            glass=RoundedRectangle(width=2.4,height=1.5,corner_radius=.18,color=WHITE,fill_color=WHITE,fill_opacity=.12)
            beam=Arrow(LEFT*3,LEFT*1.3,color=GOLD,stroke_width=6)
            rays=VGroup(*[Line(LEFT*1.3+UP*y,LEFT*.5+UP*(y+.25),color=GOLD,stroke_width=3) for y in [-.3,0,.3]])
            prop=VGroup(glass,beam,rays); action=txt("COLLOIDAL PARTICLES SCATTER LIGHT",24,CYAN,True).next_to(prop,DOWN,buff=.2)
        elif i==5:
            strip=Rectangle(width=.7,height=2.4,color=WHITE,fill_color=WHITE,fill_opacity=.12)
            bands=VGroup(*[Rectangle(width=.48,height=.16,stroke_width=0,fill_color=c).move_to(UP*y) for c,y in [(PURPLE,.65),(CYAN,.15),(GOLD,-.35)]])
            prop=VGroup(strip,bands); action=txt("PAPER CHROMATOGRAPHY",24,GOLD,True).next_to(prop,DOWN,buff=.2)
        elif i==6:
            prop=VGroup(*[RoundedRectangle(width=1.65,height=1.05,corner_radius=.12,color=c) for c in [CYAN,GOLD,GREEN,PURPLE]]).arrange(RIGHT,buff=.25)
            action=txt("PAUSE • THINK • CHOOSE • REVEAL",25,GOLD,True).next_to(prop,DOWN,buff=.2)
        else:
            prop=txt("WHAT IS MIXED?   WHAT DO WE WANT BACK?",28,CYAN,True)
            action=txt("THE RIGHT QUESTION IS THE REAL SUPERPOWER",23,GOLD,True).next_to(prop,DOWN,buff=.25)
        prop.move_to(UP*.55)
        if i==3: action.next_to(prop,DOWN,buff=.2)
        group=VGroup(title,prop,action,cast)
        self.play(FadeIn(title),FadeIn(prop),FadeIn(action),FadeIn(cast),run_time=.6)
        self.wait(max(.1,hold-.6))
        self.play(FadeOut(group),run_time=.2)
