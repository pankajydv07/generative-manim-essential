"""
Generative Manim Client

A Python client library for interacting with the Generative Manim API.
"""

import requests
import time
from typing import Dict, Any, Optional
from .videos import VideoClient

class GenerativeManimClient:
    """
    Main client for interacting with the Generative Manim API.
    
    This client provides methods to generate videos from text prompts
    and render Manim code directly.
    """
    
    def __init__(self, base_url: str = "http://127.0.0.1:8080", timeout: int = 300):
        """
        Initialize the Generative Manim client.
        
        Args:
            base_url (str): The base URL of the Generative Manim API server
            timeout (int): Timeout in seconds for API requests
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        
        # Initialize sub-clients
        self.videos = VideoClient(self)
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check if the API server is healthy and responsive.
        
        Returns:
            Dict[str, Any]: Health status information
        """
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def generate_code(self, prompt: str, model: str = "Qwen/Qwen3-Coder-480B-A35B-Instruct") -> str:
        """
        Generate Manim code from a text prompt.
        
        Args:
            prompt (str): Description of the animation to create
            model (str): AI model to use (gpt-4o, claude-3-5-sonnet-20240620, etc.)
        
        Returns:
            str: Generated Manim Python code
        
        Raises:
            Exception: If code generation fails
        """
        try:
            response = self.session.post(
                f"{self.base_url}/v1/code/generation",
                json={"prompt": prompt, "model": model},
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Code generation error: {result['error']}")
            
            return result.get("code", "")
            
        except requests.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")
    
    def render_video(
        self, 
        code: str, 
        file_class: str = "GenScene",
        aspect_ratio: str = "16:9",
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Render a video from Manim code.
        
        Args:
            code (str): Manim Python code to render
            file_class (str): Manim scene class name (default: GenScene)
            aspect_ratio (str): Video aspect ratio (16:9, 9:16, 1:1)
            stream (bool): Whether to stream rendering progress
        
        Returns:
            Dict[str, Any]: Rendering result with video URL
        
        Raises:
            Exception: If video rendering fails
        """
        try:
            response = self.session.post(
                f"{self.base_url}/v1/video/rendering",
                json={
                    "code": code,
                    "file_class": file_class,
                    "aspect_ratio": aspect_ratio,
                    "stream": stream
                },
                timeout=self.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Video rendering error: {result['error']}")
            
            return result
            
        except requests.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")
    
    def generate_video_from_prompt(
        self,
        prompt: str,
        model: str = "Qwen/Qwen3-Coder-480B-A35B-Instruct",
        aspect_ratio: str = "16:9",
        file_class: str = "GenScene"
    ) -> Dict[str, Any]:
        """
        Complete workflow: Generate code from prompt and render video.
        
        Args:
            prompt (str): Description of the animation to create
            model (str): AI model to use for code generation
            aspect_ratio (str): Video aspect ratio (16:9, 9:16, 1:1)
            file_class (str): Manim scene class name
        
        Returns:
            Dict[str, Any]: Complete result with generated code and video URL
        
        Raises:
            Exception: If any step fails
        """
        try:
            print(f"🤖 Generating code from prompt...")
            
            # Step 1: Generate code
            generated_code = self.generate_code(prompt, model)
            
            if not generated_code:
                raise Exception("No code was generated from the prompt")
            
            print(f"✅ Code generated successfully")
            print(f"🎬 Rendering video...")
            
            # Step 2: Render video
            result = self.render_video(
                code=generated_code,
                file_class=file_class,
                aspect_ratio=aspect_ratio
            )
            
            # Combine results
            return {
                "generated_code": generated_code,
                "video_url": result.get("video_url"),
                "message": result.get("message", "Video generation completed"),
                "model_used": model,
                "aspect_ratio": aspect_ratio
            }
            
        except Exception as e:
            raise Exception(f"Video generation workflow failed: {str(e)}")
    
    def get_service_info(self) -> Dict[str, Any]:
        """
        Get information about the API service and its capabilities.
        
        Returns:
            Dict[str, Any]: Service information
        """
        try:
            response = self.session.get(f"{self.base_url}/", timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": f"Failed to get service info: {str(e)}"}