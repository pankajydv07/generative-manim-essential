#!/usr/bin/env python3
"""
Test Enhanced Video Rendering Logging
Tests the video rendering with detailed logging to debug timeout issues
"""

import requests
import json
import time

def test_enhanced_logging():
    print("🧪 Testing Enhanced Video Rendering Logging")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:8080"
    
    # Test with a simple animation that should complete quickly
    simple_code = """from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        # Simple circle animation
        circle = Circle(color=BLUE)
        self.play(Create(circle))
        self.wait(1)"""
    
    print(f"📤 Sending request to: {base_url}/api/render-video")
    print(f"📝 Code to render:")
    print("─" * 40)
    print(simple_code)
    print("─" * 40)
    print()
    
    start_time = time.time()
    
    try:
        response = requests.post(f"{base_url}/api/render-video", json={
            "code": simple_code,
            "aspect_ratio": "16:9"
        }, timeout=120)  # 2 minute timeout
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️ Request completed in: {duration:.2f} seconds")
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Success!")
            print(f"📝 Response: {json.dumps(data, indent=2)}")
            
            if "video_url" in data:
                print(f"🎬 Video URL: {data['video_url']}")
                print("\n🎉 Check the server logs above for detailed Manim compilation process!")
        else:
            print("❌ Error!")
            print(f"📝 Response: {response.text}")
            
    except requests.exceptions.Timeout:
        duration = time.time() - start_time
        print(f"⏰ Request timed out after {duration:.2f} seconds")
        print("🔍 Check server logs for details about where it got stuck")
    except Exception as e:
        duration = time.time() - start_time
        print(f"💥 Error after {duration:.2f} seconds: {e}")

if __name__ == "__main__":
    print("🚀 Make sure the server is running with: python run_production.py")
    print("📋 This test will show detailed logs in the server terminal")
    print()
    input("Press Enter when server is ready...")
    test_enhanced_logging()