# Generative Manim - Essential Version

This is a streamlined version of the Generative Manim project containing only the essential files needed to run the core video generation workflow.

## 🚀 What This Project Does

**Generative Manim** uses Large Language Models (GPT-4o, Claude) to generate mathematical animations with Manim. Users provide text prompts, and the system:


1. **Generates Manim Code**: Uses LLMs to create Python code for animations
2. **Renders Videos**: Executes the Manim code to generate MP4 videos
3. **Serves Content**: Provides API endpoints for the entire workflow

## 📁 Project Structure

```
generative-manim-essential/
├── api/                      # Flask API server
│   ├── __init__.py          # Flask app initialization
│   ├── routes/              # API endpoints
│   │   ├── __init__.py
│   │   ├── code_generation.py    # LLM code generation
│   │   └── video_rendering.py    # Manim video rendering
│   └── public/              # Generated videos storage
├── client/                  # Python client library
│   ├── __init__.py
│   ├── client.py           # Main client class
│   └── videos.py           # Video operations
├── examples/               # Usage examples
│   ├── generate_video.py   # Complete workflow example
│   ├── direct_render.py    # Direct rendering example
│   ├── sample_scene.py     # Sample Manim scene
│   └── test_validation.py  # Validation and error handling tests
├── requirements.txt        # Python dependencies
├── run.py                 # Server entry point
└── README.md             # This file
```

## 🔧 Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set environment variables**:
```bash
# For OpenAI (GPT models)
export OPENAI_API_KEY="your_openai_api_key"

# For Qwen (via Nebius)
export NEBIUS_API_KEY="your_nebius_api_key"

# Optional: Use local storage (default: true)
export USE_LOCAL_STORAGE="true"
export BASE_URL="http://127.0.0.1:8080"
```

## 🚀 Usage

### 1. Start the API Server
```bash
python run.py
```
The server will start on `http://127.0.0.1:8080`

### 2. Generate Videos Using the Client
```python
from client.client import GenerativeManimClient

# Initialize client
client = GenerativeManimClient(base_url="http://127.0.0.1:8080")

# Generate video from text prompt
result = client.generate_video_from_prompt(
    prompt="Create an animation of a circle transforming into a square",
    model="Qwen/Qwen3-Coder-480B-A35B-Instruct"  # or "gpt-4o" or "claude-3-5-sonnet-20240620"
)

print(f"Video URL: {result['video_url']}")
```

### 3. Direct Code Rendering
```python
# Render Manim code directly
manim_code = '''
from manim import *

class GenScene(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        square = Square(color=RED)
        self.play(Create(circle))
        self.play(Transform(circle, square))
        self.wait(1)
'''

result = client.render_video(
    code=manim_code,
    file_class="GenScene",
    aspect_ratio="16:9"
)

print(f"Video URL: {result['video_url']}")
```

## 🔍 Validation & Error Handling

The system includes comprehensive validation and error handling:

### **Code Validation**
- **Syntax checking** before rendering
- **LaTeX/KaTeX error** detection and suggestions
- **Import validation** for required dependencies
- **Manim structure** verification (Scene class, construct method)
- **Security checks** (prevents infinite loops, unsafe operations)

### **Error Categories**
- `latex_error`: LaTeX/mathematical typesetting issues
- `syntax_error`: Python syntax problems
- `import_error`: Missing imports or dependencies
- `manim_error`: Manim-specific animation issues
- `video_processing_error`: FFmpeg or video generation problems

### **Error Response Format**
```json
{
  "error": "Detailed error message",
  "error_type": "latex_error",
  "suggestions": [
    "Check LaTeX syntax in MathTex() objects",
    "Use raw strings: r'\\frac{1}{2}'"
  ]
}
```

## 🎯 API Endpoints

### POST `/v1/code/generation`
Generate Manim code from text prompt
- **Body**: `{"prompt": "your prompt", "model": "gpt-4o"}`
- **Returns**: `{"code": "generated_manim_code"}`

### POST `/v1/video/rendering`
Render video from Manim code
- **Body**: `{"code": "manim_code", "file_class": "GenScene", "aspect_ratio": "16:9"}`
- **Returns**: `{"video_url": "path_to_video.mp4"}`

## 🎨 Supported Models

- **Qwen3-Coder-480B-A35B-Instruct**: Advanced coding model via Nebius (default)
- **GPT-4o**: Latest OpenAI model
- **GPT-3.5-turbo**: OpenAI GPT-3.5
- **Claude-3-5-sonnet**: Anthropic Claude 3.5
- **Claude-3-sonnet**: Anthropic Claude 3

## 🎬 Aspect Ratios

- **16:9**: Landscape (3840x2160, frame_width=14.22)
- **9:16**: Portrait (1080x1920, frame_width=8.0)
- **1:1**: Square (1080x1080, frame_width=8.0)

### 4. Test Validation Features
```python
# Test error handling and validation
python examples/test_validation.py
```

## 📝 Example Prompts

- "Create a visualization of the Pythagorean theorem"
- "Animate a bouncing ball with physics"
- "Show the transformation of a sine wave"
- "Create a 3D plot of a mathematical function"
- "Animate sorting algorithms"

## 🔍 Troubleshooting

1. **Manim not found**: Install with `pip install manim`
2. **FFmpeg issues**: Install FFmpeg system-wide
3. **API key errors**: Verify environment variables are set
4. **Port conflicts**: Change port in `run.py`

## 📄 License

This project is part of the original Generative Manim repository by Marcelo (360macky).