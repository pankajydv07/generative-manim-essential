"""
Direct Video Rendering Example

This example shows how to render videos directly from Manim code 
without using AI generation.
"""

import sys
import os

# Add the parent directory to Python path to import client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.client import GenerativeManimClient

def main():
    """Main function demonstrating direct video rendering"""
    
    # Initialize the client
    print("🚀 Initializing Generative Manim client...")
    client = GenerativeManimClient(base_url="http://127.0.0.1:8080")
    
    # Example 1: Simple circle transformation
    print("\n📹 Example 1: Circle to Square Transformation")
    
    manim_code_1 = """
from manim import *

class GenScene(Scene):
    def construct(self):
        # Create a blue circle
        circle = Circle(color=BLUE, radius=1.5)
        
        # Create a red square
        square = Square(color=RED, side_length=3)
        
        # Add title
        title = Text("Circle to Square", font_size=48)
        title.to_edge(UP)
        
        # Animation sequence
        self.play(Write(title))
        self.play(Create(circle))
        self.wait(1)
        self.play(Transform(circle, square))
        self.wait(2)
"""
    
    try:
        result = client.render_video(
            code=manim_code_1,
            file_class="GenScene",
            aspect_ratio="16:9"
        )
        
        print(f"✅ Video 1 rendered successfully!")
        print(f"🎬 URL: {result['video_url']}")
        
    except Exception as e:
        print(f"❌ Error rendering video 1: {str(e)}")
    
    # Example 2: Mathematical visualization
    print("\n📹 Example 2: Pythagorean Theorem Visualization")
    
    manim_code_2 = """
from manim import *
import numpy as np

class GenScene(Scene):
    def construct(self):
        # Create a right triangle
        triangle = Polygon(
            [-3, -2, 0], [2, -2, 0], [-3, 1, 0],
            color=WHITE, fill_opacity=0.3
        )
        
        # Create squares on each side
        square_a = Square(side_length=3, color=RED, fill_opacity=0.5)
        square_a.next_to(triangle, LEFT, buff=0)
        
        square_b = Square(side_length=5, color=GREEN, fill_opacity=0.5)
        square_b.next_to(triangle, DOWN, buff=0)
        
        square_c = Square(side_length=np.sqrt(34), color=BLUE, fill_opacity=0.5)
        square_c.move_to([1, 1.5, 0])
        
        # Labels
        label_a = Text("a²", font_size=36, color=RED)
        label_a.move_to(square_a.get_center())
        
        label_b = Text("b²", font_size=36, color=GREEN)
        label_b.move_to(square_b.get_center())
        
        label_c = Text("c²", font_size=36, color=BLUE)
        label_c.move_to(square_c.get_center())
        
        # Equation
        equation = MathTex("a^2 + b^2 = c^2", font_size=48)
        equation.to_edge(UP)
        
        # Animations
        self.play(Write(equation))
        self.play(Create(triangle))
        self.wait(1)
        
        self.play(FadeIn(square_a), Write(label_a))
        self.wait(0.5)
        self.play(FadeIn(square_b), Write(label_b))
        self.wait(0.5)
        self.play(FadeIn(square_c), Write(label_c))
        self.wait(2)
"""
    
    try:
        result = client.render_video(
            code=manim_code_2,
            file_class="GenScene",
            aspect_ratio="16:9"
        )
        
        print(f"✅ Video 2 rendered successfully!")
        print(f"🎬 URL: {result['video_url']}")
        
    except Exception as e:
        print(f"❌ Error rendering video 2: {str(e)}")
    
    # Example 3: Different aspect ratios
    print("\n📹 Example 3: Portrait Mode Animation")
    
    manim_code_3 = """
from manim import *

class GenScene(Scene):
    def construct(self):
        # Create animated text for portrait mode
        title = Text("Portrait Mode", font_size=48, color=YELLOW)
        title.to_edge(UP)
        
        # Create a spiral
        spiral = ParametricFunction(
            lambda t: np.array([
                0.5 * t * np.cos(t),
                0.5 * t * np.sin(t),
                0
            ]),
            t_range=[0, 4*PI],
            color=PURPLE
        )
        
        # Animation
        self.play(Write(title))
        self.play(Create(spiral), run_time=3)
        self.wait(1)
        self.play(spiral.animate.set_color(ORANGE), run_time=2)
        self.wait(1)
"""
    
    try:
        result = client.render_video(
            code=manim_code_3,
            file_class="GenScene",
            aspect_ratio="9:16"  # Portrait mode
        )
        
        print(f"✅ Video 3 (Portrait) rendered successfully!")
        print(f"🎬 URL: {result['video_url']}")
        
    except Exception as e:
        print(f"❌ Error rendering video 3: {str(e)}")

def test_different_aspect_ratios():
    """Test the same code with different aspect ratios"""
    
    client = GenerativeManimClient()
    
    simple_code = """
from manim import *

class GenScene(Scene):
    def construct(self):
        text = Text("Aspect Ratio Test", font_size=36)
        circle = Circle(radius=2, color=BLUE)
        
        self.play(Write(text))
        self.play(text.animate.to_edge(UP))
        self.play(Create(circle))
        self.play(circle.animate.set_color(RED))
        self.wait(1)
"""
    
    aspect_ratios = ["16:9", "9:16", "1:1"]
    
    for ratio in aspect_ratios:
        print(f"\n🎬 Testing aspect ratio: {ratio}")
        
        try:
            result = client.render_video(
                code=simple_code,
                aspect_ratio=ratio
            )
            print(f"✅ Success ({ratio}): {result['video_url']}")
            
        except Exception as e:
            print(f"❌ Failed ({ratio}): {str(e)}")

if __name__ == "__main__":
    print("🎬 Generative Manim - Direct Video Rendering Examples")
    print("=" * 60)
    
    # Run main examples
    main()
    
    # Uncomment to test different aspect ratios
    # test_different_aspect_ratios()