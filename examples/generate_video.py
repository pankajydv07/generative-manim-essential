"""
Complete Video Generation Example

This example demonstrates the full workflow of generating a video from a text prompt
using the Generative Manim client.
"""

import sys
import os

# Add the parent directory to Python path to import client
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.client import GenerativeManimClient
import time

def main():
    """Main example function"""
    
    # Initialize the client
    print("🚀 Initializing Generative Manim client...")
    client = GenerativeManimClient(base_url="http://127.0.0.1:8080")
    
    # Check if the server is running
    print("🔍 Checking server health...")
    health = client.health_check()
    
    if health.get("status") != "healthy":
        print(f"❌ Server is not healthy: {health}")
        print("💡 Make sure to start the server first with: python run.py")
        return
    
    print("✅ Server is healthy!")
    
    # Define the prompt for generating a video
    prompt = """
    Create an animation that shows the concept of the Pythagorean theorem. 
    Start with a right triangle, then show squares on each side, 
    and demonstrate that a² + b² = c². 
    Use different colors for each square and include text labels.
    """
    
    print(f"\n🤖 Generating video from prompt:")
    print(f"'{prompt}'\n")
    
    try:
        # Generate video using Qwen 480B
        print("⏳ This may take a few minutes...")
        
        result = client.generate_video_from_prompt(
            prompt=prompt,
            model="Qwen/Qwen3-Coder-480B-A35B-Instruct",  # You can also try "gpt-4o" or "claude-3-5-sonnet-20240620"
            aspect_ratio="16:9"
        )
        
        # Print results
        print("\n✅ Success! Video generation completed.")
        print(f"🎬 Video URL: {result['video_url']}")
        print(f"🤖 Model used: {result['model_used']}")
        print(f"📐 Aspect ratio: {result['aspect_ratio']}")
        
        print(f"\n📝 Generated Manim Code:")
        print("=" * 50)
        print(result['generated_code'])
        print("=" * 50)
        
        print(f"\n💡 You can now:")
        print(f"   - Open the video URL in your browser: {result['video_url']}")
        print(f"   - Use the generated code in your own Manim projects")
        print(f"   - Modify the prompt and try again with different descriptions")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\n💡 Troubleshooting tips:")
        print("   - Make sure you have set your API keys (OPENAI_API_KEY or ANTHROPIC_API_KEY)")
        print("   - Verify that Manim is installed: pip install manim")
        print("   - Check that the server is running: python run.py")

def example_with_different_models():
    """Example showing different AI models"""
    
    client = GenerativeManimClient()
    
    prompts_and_models = [
        ("Create a simple bouncing ball animation", "gpt-4o"),
        ("Show a sine wave transforming into a cosine wave", "claude-3-5-sonnet-20240620"),
        ("Animate the concept of mathematical limits", "gpt-3.5-turbo")
    ]
    
    for prompt, model in prompts_and_models:
        print(f"\n🤖 Testing {model} with prompt: '{prompt}'")
        
        try:
            result = client.generate_video_from_prompt(
                prompt=prompt,
                model=model,
                aspect_ratio="16:9"
            )
            print(f"✅ Success with {model}: {result['video_url']}")
            
        except Exception as e:
            print(f"❌ Failed with {model}: {str(e)}")

if __name__ == "__main__":
    print("🎨 Generative Manim - Complete Video Generation Example")
    print("=" * 60)
    
    # Run the main example
    main()
    
    # Uncomment to test different models
    # example_with_different_models()