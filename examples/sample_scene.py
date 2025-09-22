"""
Sample Manim Scene

This file contains a sample Manim scene that demonstrates various
animation capabilities. You can use this as a reference for creating
your own animations or test it directly with the API.
"""

from manim import *
import numpy as np

class GenScene(Scene):
    """
    A comprehensive scene showcasing various Manim features.
    
    This scene demonstrates:
    - Text animations
    - Geometric transformations
    - Mathematical equations
    - Color transitions
    - Grouping and positioning
    """
    
    def construct(self):
        # Title sequence
        self.show_title()
        
        # Geometric transformations
        self.geometric_demo()
        
        # Mathematical concepts
        self.math_demo()
        
        # Final message
        self.finale()
    
    def show_title(self):
        """Show the opening title"""
        title = Text("Generative Manim Demo", font_size=48, color=YELLOW)
        subtitle = Text("Powered by AI", font_size=32, color=GRAY)
        subtitle.next_to(title, DOWN)
        
        self.play(Write(title))
        self.play(FadeIn(subtitle))
        self.wait(1)
        
        # Move title to top
        self.play(
            title.animate.scale(0.7).to_edge(UP),
            FadeOut(subtitle)
        )
    
    def geometric_demo(self):
        """Demonstrate geometric shape transformations"""
        
        # Create shapes
        circle = Circle(radius=1.5, color=BLUE, fill_opacity=0.5)
        square = Square(side_length=3, color=RED, fill_opacity=0.5)
        triangle = Triangle(color=GREEN, fill_opacity=0.5).scale(2)
        
        # Shape sequence
        self.play(Create(circle))
        self.wait(0.5)
        
        self.play(Transform(circle, square))
        self.wait(0.5)
        
        self.play(Transform(circle, triangle))
        self.wait(0.5)
        
        # Clear the screen
        self.play(FadeOut(circle))
    
    def math_demo(self):
        """Demonstrate mathematical concepts"""
        
        # Create coordinate system
        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[-2, 2, 1],
            tips=False,
            axis_config={"color": GRAY}
        )
        
        # Create sine wave
        sine_wave = axes.plot(lambda x: np.sin(2*x), color=PURPLE)
        sine_label = MathTex("f(x) = \\sin(2x)", color=PURPLE)
        sine_label.to_edge(UP).shift(DOWN)
        
        # Animations
        self.play(Create(axes))
        self.play(Write(sine_label))
        self.play(Create(sine_wave), run_time=2)
        self.wait(1)
        
        # Transform to cosine
        cosine_wave = axes.plot(lambda x: np.cos(2*x), color=ORANGE)
        cosine_label = MathTex("f(x) = \\cos(2x)", color=ORANGE)
        cosine_label.to_edge(UP).shift(DOWN)
        
        self.play(
            Transform(sine_wave, cosine_wave),
            Transform(sine_label, cosine_label)
        )
        self.wait(1)
        
        # Clear
        self.play(FadeOut(axes), FadeOut(sine_wave), FadeOut(sine_label))
    
    def finale(self):
        """Show final message"""
        
        # Create final message with animation
        message = Text("Create Amazing Animations", font_size=36, color=WHITE)
        subtext = Text("with Generative Manim!", font_size=28, color=BLUE)
        subtext.next_to(message, DOWN)
        
        # Sparkle effect (simple circles)
        sparkles = VGroup()
        for _ in range(20):
            sparkle = Circle(
                radius=0.05, 
                color=YELLOW, 
                fill_opacity=1
            ).move_to([
                np.random.uniform(-6, 6),
                np.random.uniform(-3, 3),
                0
            ])
            sparkles.add(sparkle)
        
        # Final animations
        self.play(Write(message))
        self.play(Write(subtext))
        self.play(FadeIn(sparkles))
        
        # Sparkle animation
        self.play(*[
            sparkle.animate.scale(2).set_opacity(0) 
            for sparkle in sparkles
        ], run_time=2)
        
        self.wait(2)

# Alternative simpler scenes for testing

class SimpleScene(Scene):
    """A very simple scene for quick testing"""
    
    def construct(self):
        text = Text("Hello, Manim!", font_size=48)
        circle = Circle(radius=2, color=BLUE)
        
        self.play(Write(text))
        self.play(text.animate.to_edge(UP))
        self.play(Create(circle))
        self.play(circle.animate.set_color(RED))
        self.wait(1)

class CircleToSquare(Scene):
    """Basic transformation scene"""
    
    def construct(self):
        circle = Circle(color=BLUE)
        square = Square(color=RED)
        
        self.play(Create(circle))
        self.wait(1)
        self.play(Transform(circle, square))
        self.wait(1)

class MathScene(Scene):
    """Mathematical equation scene"""
    
    def construct(self):
        equation = MathTex(
            "E = mc^2",
            font_size=72
        )
        
        explanation = Text(
            "Einstein's Mass-Energy Equivalence",
            font_size=36
        ).to_edge(UP)
        
        self.play(Write(explanation))
        self.play(Write(equation))
        self.wait(2)

# If running this file directly with Manim
if __name__ == "__main__":
    print("Sample Manim scenes defined:")
    print("- GenScene: Comprehensive demo")
    print("- SimpleScene: Quick test")
    print("- CircleToSquare: Basic transformation")
    print("- MathScene: Mathematical equation")
    print()
    print("To render with Manim directly:")
    print("manim sample_scene.py GenScene --format=mp4")