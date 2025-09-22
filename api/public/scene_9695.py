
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
        title = Text("Newton's First Law of Motion", color=YELLOW)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)
        
        # Law statement
        law = Text("An object at rest stays at rest and an object in motion\nstays in motion at constant velocity unless acted upon by an unbalanced force.", font_size=24)
        law.next_to(title, DOWN, buff=0.5)
        self.play(Write(law))
        self.wait(2)
        
        # Create static ball
        ball1 = Circle(radius=0.5, color=BLUE, fill_opacity=1)
        ball1.shift(LEFT*3)
        static_label = Text("At Rest", font_size=20)
        static_label.next_to(ball1, DOWN)
        
        # Create moving ball with velocity arrow
        ball2 = Circle(radius=0.5, color=RED, fill_opacity=1)
        ball2.shift(RIGHT*3)
        velocity_arrow = Arrow(start=ball2.get_right(), end=ball2.get_right()+RIGHT*2, color=YELLOW)
        velocity_label = Text("Constant Velocity", font_size=20)
        velocity_label.next_to(ball2, DOWN)
        
        self.play(Create(ball1), Write(static_label))
        self.play(Create(ball2), Create(velocity_arrow), Write(velocity_label))
        self.wait(2)
        
        # Show external force
        force_arrow = Arrow(start=ball2.get_left(), end=ball2.get_left()+LEFT*2, color=RED)
        force_label = Text("External Force", font_size=20, color=RED)
        force_label.next_to(force_arrow, UP)
        
        self.play(Create(force_arrow), Write(force_label))
        self.wait(2)
        
        # Show change in motion
        new_velocity_arrow = Arrow(start=ball2.get_right(), end=ball2.get_right()+RIGHT*3, color=GREEN)
        new_velocity_label = Text("Changed Velocity", font_size=20, color=GREEN)
        new_velocity_label.next_to(ball2, DOWN)
        
        self.play(Transform(velocity_arrow, new_velocity_arrow), 
                  Transform(velocity_label, new_velocity_label),
                  run_time=2)
        self.wait(2)
        
        # Summary text
        summary = Text("This is also called the Law of Inertia", font_size=24, color=YELLOW)
        summary.to_edge(DOWN)
        self.play(Write(summary))
        self.wait(2)
        
        self.wait(1)
