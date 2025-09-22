"""
Test case for long Write animations that previously caused timeouts
"""
import requests
import time

def test_long_write_animations():
    """Test the new animation optimization for long Write animations"""
    
    print("🧪 Testing Long Write Animation Optimization")
    print("=" * 60)
    print("📋 This test uses the exact animation patterns that caused timeouts")
    print("⚡ The optimization should replace Write() with FadeIn() for long text")
    
    # Test case: Newton's law with long text (similar to what got stuck)
    test_code = '''from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        # This long title should be optimized from Write to FadeIn
        title = Text("Newton's Third Law of Motion - A Comprehensive Study of Action and Reaction Forces", font_size=36)
        title.to_edge(UP)
        self.play(Write(title))  # This should be optimized to FadeIn
        self.wait(1)
        
        # This very long explanation should also be optimized
        explanation = Text("For every action, there is an equal and opposite reaction. This fundamental principle governs all interactions between objects in the universe and forms the basis of rocket propulsion, walking, and countless other phenomena we observe daily.", font_size=24)
        explanation.next_to(title, DOWN, buff=0.5)
        self.play(Write(explanation))  # This should be optimized to FadeIn
        self.wait(2)
        
        # Short text should remain as Write
        short_text = Text("F = ma")
        short_text.next_to(explanation, DOWN, buff=1)
        self.play(Write(short_text))  # This should stay as Write (short text)
        self.wait(1)'''
    
    print("📝 Test Code:")
    print("─" * 40)
    print(test_code[:200] + "..." if len(test_code) > 200 else test_code)
    print("─" * 40)
    
    # Send request
    url = "http://127.0.0.1:8080/api/render-video"
    data = {
        "code": test_code,
        "file_class": "GenScene",
        "aspect_ratio": "16:9",
        "user_id": "test_optimization"
    }
    
    print(f"📤 Sending request to: {url}")
    start_time = time.time()
    
    try:
        response = requests.post(url, json=data, timeout=300)  # 5 minute timeout
        end_time = time.time()
        
        print(f"⏱️ Request completed in: {end_time - start_time:.2f} seconds")
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(f"📝 Response: {result}")
            
            if "video_url" in result:
                print(f"🎬 Video URL: {result['video_url']}")
            
            # Check if it completed in reasonable time (should be much faster now)
            if end_time - start_time < 60:  # Less than 1 minute
                print("🚀 OPTIMIZATION SUCCESS: Animation completed quickly!")
            else:
                print(f"⚠️ Still slow: {end_time - start_time:.2f}s (but completed)")
                
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"📝 Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print("❌ REQUEST TIMEOUT: The optimization didn't prevent the timeout")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    print("🎉 Check the server logs for optimization details!")

if __name__ == "__main__":
    print("🚀 Make sure the server is running with: python run_production.py")
    print("📋 This test will show animation optimization in the server logs")
    print()
    input("Press Enter when server is ready...")
    test_long_write_animations()