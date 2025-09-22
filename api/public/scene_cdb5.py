
from manim import *
from math import *

# Set configuration for aspect ratio
config.frame_size = (3840, 2160)
config.frame_width = 14.22

from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        # This long title should be optimized from Write to FadeIn
        title = Text("Newton's Third Law of Motion - A Comprehensive Study of Action and Reaction Forces", font_size=36)
        title.to_edge(UP)
        self.play(Write(title, run_time=1.0))  # This should be optimized to FadeIn
        self.wait(1)
        
        # This very long explanation should also be optimized
        explanation = Text("For every action, there is an equal and opposite reaction. This fundamental principle governs all interactions between objects in the universe and forms the basis of rocket propulsion, walking, and countless other phenomena we observe daily.", font_size=24)
        explanation.next_to(title, DOWN, buff=0.5)
        self.play(Write(explanation, run_time=1.0))  # This should be optimized to FadeIn
        self.wait(2)
        
        # Short text should remain as Write
        short_text = Text("F = ma")
        short_text.next_to(explanation, DOWN, buff=1)
        self.play(Write(short_text, run_time=1.0))  # This should stay as Write (short text)
        self.wait(1)
