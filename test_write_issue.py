from manim import *

class SimpleTest(Scene):
    def construct(self):
        # Test with simple shape first
        circle = Circle(color=BLUE)
        self.play(Create(circle))
        self.wait(0.5)
        
        # Test with very short text
        short_text = Text("Test")
        self.play(Write(short_text))
        self.wait(0.5)
        
        # Remove and test medium text
        self.play(FadeOut(short_text))
        medium_text = Text("Medium length text")
        self.play(Write(medium_text))
        self.wait(0.5)