
from manim import *
from math import *

# Set configuration for aspect ratio
config.frame_size = (3840, 2160)
config.frame_width = 14.22

from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        # Title
        title = Text("Newton's Third Law of Motion", color=YELLOW).to_edge(UP)
        self.play(Write(title))
        self.wait(1)
        
        # Law statement
        law = Text("For every action, there is an equal and opposite reaction", color=BLUE).next_to(title, DOWN, buff=0.5)
        self.play(Write(law))
        self.wait(2)
        
        # Create two boxes representing objects
        box1 = Square(side_length=1, color=RED).shift(LEFT*3)
        box2 = Square(side_length=1, color=GREEN).shift(RIGHT*3)
        
        # Labels for boxes
        label1 = Text("Object A", color=RED).next_to(box1, UP)
        label2 = Text("Object B", color=GREEN).next_to(box2, UP)
        
        self.play(Create(box1), Create(box2))
        self.play(Write(label1), Write(label2))
        self.wait(1)
        
        # Action force arrow
        action_arrow = Arrow(start=box1.get_right(), end=box2.get_left(), color=YELLOW, buff=0.1)
        action_label = Text("Action Force (F)", color=YELLOW).next_to(action_arrow, UP, buff=0.1)
        
        self.play(Create(action_arrow))
        self.play(Write(action_label))
        self.wait(1)
        
        # Reaction force arrow
        reaction_arrow = Arrow(start=box2.get_left(), end=box1.get_right(), color=ORANGE, buff=0.1)
        reaction_label = Text("Reaction Force (-F)", color=ORANGE).next_to(reaction_arrow, DOWN, buff=0.1)
        
        self.play(Create(reaction_arrow))
        self.play(Write(reaction_label))
        self.wait(2)
        
        # Example text
        example = Text("Example: Walking", color=PURPLE).to_edge(DOWN, buff=1.5)
        self.play(Write(example))
        self.wait(1)
        
        # Person walking
        person = StickMan().shift(DOWN*2)
        ground = Line(start=LEFT*4, end=RIGHT*4, color=GREY).next_to(person, DOWN, buff=0.1)
        
        self.play(Create(person), Create(ground))
        self.wait(1)
        
        # Forces when walking
        foot_force = Arrow(start=person.get_bottom(), end=ground.get_top()+LEFT*0.5, color=BLUE)
        ground_reaction = Arrow(start=ground.get_top()+LEFT*0.5, end=person.get_bottom(), color=RED)
        
        foot_label = Text("Foot pushes\nbackward", color=BLUE).next_to(foot_force, LEFT, buff=0.2)
        reaction_label = Text("Ground pushes\nforward", color=RED).next_to(ground_reaction, RIGHT, buff=0.2)
        
        self.play(Create(foot_force), Write(foot_label))
        self.play(Create(ground_reaction), Write(reaction_label))
        self.wait(2)
        
        # Summary
        summary = Text("Key Points:\n• Forces always come in pairs\n• Same magnitude, opposite direction\n• Act on different objects", 
                      color=LIGHT_PINK).scale(0.7)
        summary.to_corner(DR)
        self.play(Write(summary))
        self.wait(3)

# Simple stick figure class
class StickMan(VGroup):
    def __init__(self):
        super().__init__()
        head = Circle(radius=0.2, color=WHITE)
        body = Line(start=head.get_bottom(), end=head.get_bottom()+DOWN*0.8, color=WHITE)
        left_arm = Line(start=head.get_bottom()+DOWN*0.3+LEFT*0.3, end=head.get_bottom()+DOWN*0.3+RIGHT*0.3, color=WHITE)
        right_arm = Line(start=head.get_bottom()+DOWN*0.5+LEFT*0.4, end=head.get_bottom()+DOWN*0.5+RIGHT*0.4, color=WHITE)
        left_leg = Line(start=body.get_end(), end=body.get_end()+DOWN*0.6+LEFT*0.3, color=WHITE)
        right_leg = Line(start=body.get_end(), end=body.get_end()+DOWN*0.6+RIGHT*0.3, color=WHITE)
        
        self.add(head, body, left_arm, right_arm, left_leg, right_leg)
