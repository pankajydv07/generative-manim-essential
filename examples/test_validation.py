"""
Code Validation and Error Handling Test

This example demonstrates the enhanced error handling and validation
features in the Generative Manim Essential system.
"""

import sys
import os

# Add the parent directory to Python path to import client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.client import GenerativeManimClient

def test_validation_features():
    """Test various validation and error handling scenarios"""
    
    print("🔍 Testing Code Validation and Error Handling")
    print("=" * 60)
    
    client = GenerativeManimClient(base_url="http://127.0.0.1:8080")
    
    # Test scenarios with different types of errors
    test_cases = [
        {
            "name": "Valid Code",
            "code": """
from manim import *

class GenScene(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        self.play(Create(circle))
        self.wait(1)
""",
            "should_pass": True
        },
        {
            "name": "Missing Import",
            "code": """
class GenScene(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        self.play(Create(circle))
""",
            "should_pass": False
        },
        {
            "name": "Syntax Error",
            "code": """
from manim import *

class GenScene(Scene):
    def construct(self)
        circle = Circle(color=BLUE)
        self.play(Create(circle))
""",
            "should_pass": False
        },
        {
            "name": "LaTeX Error Simulation",
            "code": """
from manim import *

class GenScene(Scene):
    def construct(self):
        # This will cause LaTeX issues
        formula = MathTex("\\frac{}{}")  # Empty fraction
        self.play(Write(formula))
""",
            "should_pass": False
        },
        {
            "name": "Infinite Loop",
            "code": """
from manim import *

class GenScene(Scene):
    def construct(self):
        while True:
            circle = Circle()
            self.play(Create(circle))
""",
            "should_pass": False
        },
        {
            "name": "Missing Scene Class",
            "code": """
from manim import *

class WrongName(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        self.play(Create(circle))
""",
            "should_pass": False
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: {test_case['name']}")
        print("-" * 40)
        
        try:
            result = client.render_video(
                code=test_case["code"],
                file_class="GenScene",
                aspect_ratio="16:9"
            )
            
            if test_case["should_pass"]:
                print(f"✅ Passed as expected: {result.get('message', 'Success')}")
                if 'video_url' in result:
                    print(f"🎬 Video URL: {result['video_url']}")
            else:
                print(f"⚠️  Unexpected success - this should have failed")
                
        except Exception as e:
            error_msg = str(e)
            
            if not test_case["should_pass"]:
                print(f"✅ Failed as expected: {error_msg}")
                
                # Check if error includes validation details
                if "validation_error" in error_msg:
                    print("📋 Validation caught the error before rendering")
                elif "latex" in error_msg.lower():
                    print("📋 LaTeX error detected")
                elif "syntax" in error_msg.lower():
                    print("📋 Syntax error detected")
                else:
                    print("📋 General error detected")
            else:
                print(f"❌ Unexpected failure: {error_msg}")

def test_code_generation_with_validation():
    """Test code generation with validation warnings"""
    
    print("\n\n🤖 Testing AI Code Generation with Validation")
    print("=" * 60)
    
    client = GenerativeManimClient()
    
    test_prompts = [
        "Create a simple circle that changes color",
        "Show a mathematical equation with fractions",
        "Create an animation with invalid LaTeX syntax",
        "Make a bouncing ball animation"
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n🎯 Test {i}: '{prompt}'")
        print("-" * 40)
        
        try:
            # Generate code only (not rendering)
            code = client.generate_code(prompt, model="gpt-4o")
            
            print(f"✅ Code generated successfully")
            print(f"📄 Code length: {len(code)} characters")
            
            # Try to render it
            result = client.render_video(code, aspect_ratio="16:9")
            
            if 'video_url' in result:
                print(f"🎬 Video rendered: {result['video_url']}")
            
            if 'validation_warning' in result:
                print(f"⚠️  Validation warnings: {result['validation_warning']}")
            
            if 'suggestions' in result:
                print(f"💡 Suggestions:")
                for suggestion in result['suggestions']:
                    print(f"   - {suggestion}")
                    
        except Exception as e:
            print(f"❌ Error: {str(e)}")

def test_error_suggestions():
    """Test the error suggestion system"""
    
    print("\n\n💡 Testing Error Suggestion System")
    print("=" * 60)
    
    # This would normally be called internally, but we can demonstrate
    # the suggestion system with example errors
    
    error_examples = [
        ("latex_error", "LaTeX Error: Undefined control sequence \\frac{}{}"),
        ("syntax_error", "SyntaxError: invalid syntax"),
        ("import_error", "ModuleNotFoundError: No module named 'numpy'"),
        ("manim_error", "AttributeError: 'Scene' object has no attribute 'add_sound'"),
        ("video_processing_error", "ffmpeg: command not found")
    ]
    
    # Import the suggestion function (this is normally internal)
    sys.path.append("api/routes")
    try:
        from video_rendering import get_error_suggestions
        
        for error_type, error_msg in error_examples:
            print(f"\n🔍 Error Type: {error_type}")
            print(f"📋 Error: {error_msg}")
            
            suggestions = get_error_suggestions(error_type, error_msg)
            print("💡 Suggestions:")
            for suggestion in suggestions:
                print(f"   - {suggestion}")
                
    except ImportError:
        print("⚠️  Could not import suggestion functions - make sure server is set up")

if __name__ == "__main__":
    print("🧪 Generative Manim - Validation and Error Handling Tests")
    print("=" * 80)
    
    # Check if server is running
    client = GenerativeManimClient()
    health = client.health_check()
    
    if health.get("status") != "healthy":
        print("❌ Server is not running. Start it first with: python run.py")
        print("💡 Or run: python start.py")
        sys.exit(1)
    
    print("✅ Server is healthy - running tests...\n")
    
    # Run all tests
    test_validation_features()
    test_code_generation_with_validation()
    test_error_suggestions()
    
    print("\n" + "=" * 80)
    print("🎉 All tests completed!")
    print("💡 Check the output above to see how different errors are handled")
    print("📚 This demonstrates the enhanced validation and error handling features")