"""
Test script for the complete video generation pipeline
Tests both code generation and video rendering with optimizations
"""

import requests
import json
import time

def test_code_generation():
    """Test the code generation API"""
    print("🧪 Testing Code Generation API")
    print("=" * 50)
    
    # Test with a prompt that would normally generate problematic Write() animations
    test_prompt = "Create an animation explaining Newton's laws of motion with detailed text explanations"
    
    payload = {
        "prompt": test_prompt,
        "model": "qwen-plus"
    }
    
    response = requests.post(
        "http://127.0.0.1:8080/api/generate-code",
        json=payload,
        timeout=30
    )
    
    if response.status_code == 200:
        generated_code = response.json().get("code", "")
        print("✅ Code generation successful!")
        print(f"📊 Generated code length: {len(generated_code)} characters")
        
        # Check for optimized patterns
        if "FadeIn(" in generated_code:
            print("✅ Code contains optimized FadeIn() animations")
        if "run_time=" in generated_code:
            print("✅ Code contains run_time parameters for faster animations")
        
        print("\n📝 Generated Code Preview:")
        print("-" * 40)
        print(generated_code[:500] + "..." if len(generated_code) > 500 else generated_code)
        print("-" * 40)
        
        return generated_code
    else:
        print(f"❌ Code generation failed: {response.status_code}")
        print(f"Error: {response.text}")
        return None

def test_video_rendering(code):
    """Test the video rendering API with enhanced optimizations"""
    print("\n🎬 Testing Video Rendering API")
    print("=" * 50)
    
    if not code:
        print("❌ No code to test - skipping video rendering")
        return
    
    payload = {
        "code": code,
        "file_class": "GenScene",
        "aspect_ratio": "16:9",
        "user_id": "test-user",
        "project_name": "optimization-test"
    }
    
    print("📤 Sending video rendering request...")
    start_time = time.time()
    
    try:
        response = requests.post(
            "http://127.0.0.1:8080/api/render-video",
            json=payload,
            timeout=300  # 5 minute timeout
        )
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        print(f"⏱️  Total rendering time: {elapsed:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Video rendering successful!")
            print(f"🎥 Video URL: {result.get('video_url', 'N/A')}")
            
            # Check if rendering was fast (should be under 2 minutes with optimizations)
            if elapsed < 120:
                print("🚀 Excellent! Rendering completed in under 2 minutes")
            elif elapsed < 180:
                print("⚡ Good! Rendering completed in under 3 minutes")
            else:
                print("⚠️  Rendering took longer than expected")
                
        else:
            print(f"❌ Video rendering failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Video rendering timed out after 5 minutes")
    except Exception as e:
        print(f"❌ Video rendering error: {str(e)}")

def test_problematic_code():
    """Test with intentionally problematic code to verify optimizations work"""
    print("\n🔥 Testing Problematic Code Optimization")
    print("=" * 50)
    
    # Code with known problematic patterns
    problematic_code = '''
from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        # This would normally cause timeouts
        long_text = Text("This is a very long text that would normally cause timeout issues when using Write animation because it takes too long to render each character sequentially", font_size=24)
        self.play(Write(long_text))  # This should be optimized to FadeIn
        self.wait(5)  # This should be reduced
        
        # Another problematic pattern
        math_formula = MathTex(r"\\sum_{i=1}^{n} \\frac{d^2f}{dx^2} = \\int_{-\\infty}^{\\infty} e^{-x^2} dx")
        self.play(Write(math_formula))  # This should be optimized
        self.wait(10)  # This should be reduced
'''
    
    print("📝 Testing with intentionally problematic code...")
    print("🔧 Optimizations should:")
    print("   - Replace Write() with FadeIn() for long text")
    print("   - Add run_time parameters")
    print("   - Reduce excessive wait times")
    
    payload = {
        "code": problematic_code,
        "file_class": "GenScene",
        "aspect_ratio": "16:9",
        "user_id": "test-problematic",
        "project_name": "optimization-test"
    }
    
    try:
        response = requests.post(
            "http://127.0.0.1:8080/api/render-video",
            json=payload,
            timeout=180  # 3 minute timeout
        )
        
        if response.status_code == 200:
            print("✅ Problematic code successfully optimized and rendered!")
        else:
            print(f"❌ Optimization failed: {response.status_code}")
            print(f"Error: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ Even with optimizations, rendering timed out")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def main():
    """Run all tests"""
    print("🚀 Starting Complete Video Generation Pipeline Test")
    print("🌐 Server should be running on http://127.0.0.1:8080")
    print("⏰ Starting tests at", time.strftime("%H:%M:%S"))
    print("\n")
    
    # Test 1: Code Generation
    generated_code = test_code_generation()
    
    # Test 2: Video Rendering with generated code
    if generated_code:
        test_video_rendering(generated_code)
    
    # Test 3: Problematic code optimization
    test_problematic_code()
    
    print("\n🎉 All tests completed!")
    print("⏰ Tests finished at", time.strftime("%H:%M:%S"))

if __name__ == "__main__":
    main()