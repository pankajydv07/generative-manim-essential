"""
Video operations client for Generative Manim API
"""

from typing import Dict, Any, Optional

class VideoClient:
    """
    Handle video-related operations with the Generative Manim API.
    """
    
    def __init__(self, client):
        """
        Initialize video client.
        
        Args:
            client: The main GenerativeManimClient instance
        """
        self.client = client

    def create(
        self, 
        code: str, 
        file_class: str = "GenScene",
        aspect_ratio: str = "16:9",
        stream: bool = False,
        user_id: Optional[str] = None,
        project_name: Optional[str] = None,
        iteration: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a video by rendering Manim code.

        Args:
            code (str): The Manim Python code to render
            file_class (str): The Manim scene class name (default: GenScene)
            aspect_ratio (str): Video aspect ratio (16:9, 1:1, 9:16)
            stream (bool): Whether to stream the rendering progress
            user_id (str, optional): User identifier for tracking
            project_name (str, optional): Project name for organization
            iteration (str, optional): Iteration number for versioning

        Returns:
            Dict[str, Any]: The API response containing the video URL

        Raises:
            Exception: If video creation fails
        """
        payload = {
            "code": code,
            "file_class": file_class,
            "aspect_ratio": aspect_ratio,
            "stream": stream
        }
        
        # Add optional parameters if provided
        if user_id:
            payload["user_id"] = user_id
        if project_name:
            payload["project_name"] = project_name
        if iteration:
            payload["iteration"] = iteration

        try:
            response = self.client.session.post(
                f"{self.client.base_url}/v1/video/rendering",
                json=payload,
                timeout=self.client.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                raise Exception(f"Video creation error: {result['error']}")
            
            return result
            
        except Exception as e:
            raise Exception(f"Failed to create video: {str(e)}")

    def generate_from_prompt(
        self,
        prompt: str,
        model: str = "Qwen/Qwen3-Coder-480B-A35B-Instruct",
        aspect_ratio: str = "16:9",
        file_class: str = "GenScene"
    ) -> Dict[str, Any]:
        """
        Generate a video from a text prompt using AI.

        Args:
            prompt (str): The text prompt describing the animation to create
            model (str): The AI model to use (gpt-4o, claude-3-5-sonnet-20240620, etc.)
            aspect_ratio (str): Video aspect ratio (16:9, 1:1, 9:16)
            file_class (str): The Manim scene class name

        Returns:
            Dict[str, Any]: The complete result with generated code and video URL

        Raises:
            Exception: If generation fails
        """
        return self.client.generate_video_from_prompt(
            prompt=prompt,
            model=model,
            aspect_ratio=aspect_ratio,
            file_class=file_class
        )

    def health_check(self) -> Dict[str, Any]:
        """
        Check the health of the video rendering service.

        Returns:
            Dict[str, Any]: Health status of the video rendering service
        """
        try:
            response = self.client.session.get(
                f"{self.client.base_url}/v1/video/rendering/health",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}