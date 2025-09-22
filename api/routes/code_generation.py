"""
Code Generation API Route

This module handles generating Manim code from text prompts using LLMs.
"""

from flask import Blueprint, jsonify, request
import os

code_generation_bp = Blueprint('code_generation', __name__)

def validate_generated_code(code: str) -> tuple[bool, str]:
    """
    Validate generated Manim code for common issues.
    
    Args:
        code: The generated Manim code
    
    Returns:
        tuple: (is_valid, warning_message)
    """
    warnings = []
    
    # Check for required components
    if "from manim import *" not in code:
        warnings.append("Missing 'from manim import *' import")
    
    if "class GenScene(Scene):" not in code:
        warnings.append("Missing or incorrect scene class definition")
    
    if "def construct(self):" not in code:
        warnings.append("Missing construct method")
    
    # Check for basic syntax using AST
    try:
        import ast
        ast.parse(code)
    except SyntaxError as e:
        warnings.append(f"Syntax error: {str(e)}")
    
    # Check for potentially problematic patterns
    if "while True:" in code:
        warnings.append("Infinite loop detected")
    
    if code.count("self.play(") == 0:
        warnings.append("No animations found (no self.play() calls)")
    
    # Check for performance issues
    import re
    
    # Check for long Write animations
    write_patterns = re.findall(r'Write\(Text\(["\']([^"\']*)["\']', code)
    for text in write_patterns:
        if len(text) > 50:
            warnings.append(f"Very long Write() animation detected ('{text[:30]}...') - consider using FadeIn() instead")
    
    # Check for excessive wait times
    wait_patterns = re.findall(r'self\.wait\((\d+(?:\.\d+)?)\)', code)
    for wait_time in wait_patterns:
        if float(wait_time) > 3.0:
            warnings.append(f"Long wait time detected ({wait_time}s) - consider reducing for better engagement")
    
    # Check for potentially slow MathTex
    if "MathTex" in code and "Write(" in code:
        warnings.append("MathTex with Write() can be slow - consider using FadeIn() for better performance")
    
    # Check for common LaTeX issues
    if "\\frac{}{}" in code:
        warnings.append("Empty fraction in LaTeX")
    
    if "$$" in code:
        warnings.append("Use single $ or MathTex() instead of $$")
    
    return len(warnings) == 0, "; ".join(warnings) if warnings else ""

def get_code_improvement_suggestions(code: str) -> list:
    """
    Get suggestions for improving the generated code.
    
    Args:
        code: The generated code to analyze
    
    Returns:
        list: List of improvement suggestions
    """
    suggestions = []
    
    if "self.wait(" not in code and "self.play(" in code:
        suggestions.append("Consider adding self.wait() calls for better timing")
    
    if "color=" not in code:
        suggestions.append("Consider adding colors to make animations more visually appealing")
    
    if "Text(" in code or "MathTex(" in code:
        if "font_size=" not in code:
            suggestions.append("Consider specifying font_size for text elements")
    
    if code.count("self.play(") > 5:
        suggestions.append("Consider grouping some animations for better flow")
    
    if "Circle(" in code or "Square(" in code:
        if "fill_opacity=" not in code:
            suggestions.append("Consider adding fill_opacity for better visual effect")
    
    return suggestions

# System prompt for code generation
MANIM_SYSTEM_PROMPT = """
You are an expert assistant that knows about Manim. Manim is a mathematical animation engine used to create videos programmatically.

# Example Code Structure:
```python
from manim import *
from math import *

class GenScene(Scene):
    def construct(self):
        circle = Circle(color=BLUE)
        self.play(Create(circle))
        self.wait(1)
```

# Important Rules:
1. ALWAYS use "GenScene" as the class name - this is required for the system to work
2. ALWAYS use self.play() to animate objects
3. ALWAYS include self.wait() at appropriate points for timing
4. Import required modules: from manim import *, from math import *
5. Return ONLY the Python code, no explanations or markdown formatting
6. Do not include ```python code blocks or any text explanations
7. Make sure all animations are properly sequenced with self.play()
8. Use proper Manim objects (Circle, Square, Text, Line, etc.)
9. Use appropriate colors (BLUE, RED, GREEN, YELLOW, etc.)
10. End with self.wait(1) or appropriate timing

# PERFORMANCE OPTIMIZATION RULES:
11. For long text (>30 characters), use FadeIn() instead of Write() for better performance
12. Keep text concise and use multiple shorter Text objects instead of very long ones
13. Use run_time=0.5 or run_time=1.0 for faster animations
14. Avoid complex mathematical expressions that take too long to render
15. Prefer Create() over Write() for geometric shapes
16. Use self.wait(0.5) instead of long wait times to keep videos engaging

# Common Manim Objects:
- Circle(), Square(), Triangle(), Line(), Arrow()
- Text(), MathTex(), Tex()
- NumberPlane(), Axes()
- VGroup() for grouping objects

# Common Animations (PERFORMANCE OPTIMIZED):
- Create(), FadeIn(), DrawBorderThenFill() (FAST)
- Write() (ONLY for short text <30 chars)
- Transform(), ReplacementTransform()
- FadeOut()
- MoveToTarget(), Rotate()

# Example of GOOD performance:
class GenScene(Scene):
    def construct(self):
        title = Text("Short Title", font_size=36)
        self.play(FadeIn(title), run_time=0.5)
        self.wait(0.5)
"""

@code_generation_bp.route('/v1/code/generation', methods=['POST'])
@code_generation_bp.route('/generate-code', methods=['POST'])  # Simple alias for web interface
def generate_code():
    """
    Generate Manim code from a text prompt using AI models.
    
    Expected JSON body:
    {
        "prompt": "Description of the animation to create",
        "model": "gpt-4o" or "claude-3-5-sonnet-20240620" etc.
    }
    
    Returns:
    {
        "code": "Generated Manim Python code"
    }
    """
    try:
        body = request.json
        if not body:
            return jsonify({"error": "No JSON body provided"}), 400
            
        prompt = body.get("prompt", "")
        model = body.get("model", "Qwen/Qwen3-Coder-480B-A35B-Instruct")  # Changed default to Qwen
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400

        # Generate code based on the model type
        if model.startswith("claude-"):
            code = generate_with_claude(prompt, model)
        elif model.startswith("Qwen/") or "qwen" in model.lower():
            code = generate_with_qwen(prompt, model)
        else:
            code = generate_with_openai(prompt, model)

        # Validate generated code
        is_valid, validation_error = validate_generated_code(code)
        
        response = {"code": code}
        
        if not is_valid:
            response["validation_warning"] = validation_error
            response["suggestions"] = get_code_improvement_suggestions(code)
        
        return jsonify(response)

    except Exception as e:
        return jsonify({"error": f"Code generation failed: {str(e)}"}), 500


def generate_with_openai(prompt: str, model: str) -> str:
    """Generate code using OpenAI models (GPT-4o, GPT-3.5, etc.)"""
    try:
        from openai import OpenAI
        
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        client = OpenAI(api_key=api_key)
        
        messages = [
            {"role": "system", "content": MANIM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.2,
            max_tokens=1000
        )

        return response.choices[0].message.content.strip()

    except ImportError:
        raise Exception("OpenAI library not installed. Run: pip install openai")
    except Exception as e:
        raise Exception(f"OpenAI API error: {str(e)}")


def generate_with_claude(prompt: str, model: str) -> str:
    """Generate code using Anthropic Claude models"""
    try:
        import anthropic
        
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        
        client = anthropic.Anthropic(api_key=api_key)
        
        response = client.messages.create(
            model=model,
            max_tokens=1000,
            temperature=0.2,
            system=MANIM_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        # Extract text from Claude response
        return "".join(block.text for block in response.content).strip()

    except ImportError:
        raise Exception("Anthropic library not installed. Run: pip install anthropic")
    except Exception as e:
        raise Exception(f"Anthropic API error: {str(e)}")


def generate_with_qwen(prompt: str, model: str) -> str:
    """Generate code using Qwen models via Nebius API"""
    try:
        from openai import OpenAI
        
        # Use Nebius API endpoint for Qwen models
        base_url = "https://api.studio.nebius.com/v1/"
        api_key = os.getenv("NEBIUS_API_KEY")
        
        if not api_key:
            raise ValueError("NEBIUS_API_KEY environment variable not set")
        
        client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        
        # Use the correct Qwen model name
        qwen_model = "Qwen/Qwen3-Coder-480B-A35B-Instruct"
        
        messages = [
            {"role": "system", "content": MANIM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        response = client.chat.completions.create(
            model=qwen_model,
            messages=messages,
            temperature=0.2,
            max_tokens=1000
        )

        return response.choices[0].message.content.strip()

    except ImportError:
        raise Exception("OpenAI library not installed. Run: pip install openai")
    except Exception as e:
        raise Exception(f"Qwen API error: {str(e)}")


# Health check for this route
@code_generation_bp.route('/v1/code/generation/health', methods=['GET'])
def code_generation_health():
    """Health check for code generation service"""
    return jsonify({
        "service": "code_generation",
        "status": "healthy",
        "models_available": {
            "openai": bool(os.getenv("OPENAI_API_KEY")),
            "anthropic": bool(os.getenv("ANTHROPIC_API_KEY")),
            "qwen": bool(os.getenv("NEBIUS_API_KEY"))
        }
    })