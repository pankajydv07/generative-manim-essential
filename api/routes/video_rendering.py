"""
Video Rendering API Route

This module handles rendering Manim code into video files.
"""

from flask import Blueprint, jsonify, request, Response
import subprocess
import os
import re
import json
import sys
import traceback
import shutil
import uuid
import time

video_rendering_bp = Blueprint("video_rendering", __name__)

# Configuration
USE_LOCAL_STORAGE = os.getenv("USE_LOCAL_STORAGE", "true") == "true"
BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8080")

def optimize_animations(code: str) -> str:
    """
    Optimize Manim code to prevent timeout issues with slow animations.
    
    Args:
        code: The original Manim code
    
    Returns:
        str: Optimized code with faster animations
    """
    import re
    
    print("🔧 Starting animation optimization...")
    
    # 1. Replace Write animations on long text with FadeIn (much faster)
    def replace_write_with_fadein(match):
        text_content = match.group(1)
        # Extract the actual text content to measure length
        text_match = re.search(r'["\']([^"\']*)["\']', text_content)
        if text_match:
            actual_text = text_match.group(1)
            if len(actual_text) > 30:
                print(f"⚡ Replacing Write() with FadeIn() for long text: '{actual_text[:30]}...'")
                return f"FadeIn({text_content}, run_time=0.8)"
        return match.group(0)  # Keep original for short text
    
    # Pattern to match Write(Text(...)) or Write(MathTex(...))
    write_pattern = r'Write\((Text\([^)]+\)|MathTex\([^)]+\))\)'
    optimized_code = re.sub(write_pattern, replace_write_with_fadein, code)
    
    # 2. Add run_time to animations that don't have it
    def add_runtime_to_slow_animations(match):
        animation_call = match.group(0)
        if "run_time" not in animation_call:
            # Add run_time=1.0 for faster execution
            animation_name = match.group(1)
            content = match.group(2)
            print(f"⚡ Adding run_time to {animation_name} animation")
            return f"{animation_name}({content}, run_time=1.0)"
        return animation_call
    
    # Apply to common slow animations
    slow_animations = ["Write", "Transform", "ReplacementTransform", "DrawBorderThenFill"]
    for anim in slow_animations:
        pattern = fr'({anim})\(([^)]+)\)(?![^(]*run_time)'
        optimized_code = re.sub(pattern, add_runtime_to_slow_animations, optimized_code)
    
    # 3. Reduce excessive wait times
    def optimize_wait_times(match):
        wait_time = float(match.group(1))
        if wait_time > 2.0:
            print(f"⚡ Reducing wait time from {wait_time}s to 2.0s")
            return "self.wait(2.0)"
        return match.group(0)
    
    optimized_code = re.sub(r'self\.wait\((\d+(?:\.\d+)?)\)', optimize_wait_times, optimized_code)
    
    # 4. Replace complex multi-line Write animations with multiple FadeIn calls
    def replace_multiline_write(match):
        full_match = match.group(0)
        text_content = match.group(1)
        if '\\n' in text_content or '\n' in text_content:
            print("⚡ Replacing multi-line Write() with FadeIn() for better performance")
            return full_match.replace("Write(", "FadeIn(").replace(")", ", run_time=1.0)")
        return full_match
    
    multiline_pattern = r'Write\((Text\([^)]*[\n\\][^)]*\))\)'
    optimized_code = re.sub(multiline_pattern, replace_multiline_write, optimized_code)
    
    # 5. Optimize mathematical expressions by adding run_time
    math_pattern = r'Write\((MathTex\([^)]+\))\)'
    def optimize_math_write(match):
        print("⚡ Optimizing MathTex Write() animation")
        return f"FadeIn({match.group(1)}, run_time=1.0)"
    
    optimized_code = re.sub(math_pattern, optimize_math_write, optimized_code)
    
    print("✅ Animation optimization completed")
    return optimized_code

def validate_manim_code(code: str, file_class: str = "GenScene") -> tuple[bool, str]:
    """
    Validate Manim code for common issues before rendering.
    
    Args:
        code: The Manim code to validate
        file_class: The expected scene class name
    
    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        # Check for required imports
        if "from manim import *" not in code:
            return False, "Missing required import: 'from manim import *'"
        
        # Check for scene class
        if f"class {file_class}(Scene):" not in code:
            return False, f"Missing scene class: 'class {file_class}(Scene):'"
        
        # Check for construct method
        if "def construct(self):" not in code:
            return False, "Missing construct method: 'def construct(self):'"
        
        # Check for basic syntax errors using AST
        import ast
        try:
            ast.parse(code)
        except SyntaxError as e:
            return False, f"Syntax error in code: {str(e)}"
        except Exception as e:
            return False, f"Code parsing error: {str(e)}"
        
        # Check for potentially problematic patterns
        problematic_patterns = [
            ("while True:", "Infinite loop detected"),
            ("import subprocess", "Subprocess import not allowed"),
            ("import os", "OS import not allowed for security"),
            ("exec(", "Exec function not allowed"),
            ("eval(", "Eval function not allowed"),
            ("__import__", "Dynamic imports not allowed"),
            ("open(", "File operations not allowed")
        ]
        
        for pattern, message in problematic_patterns:
            if pattern in code:
                return False, message
        
        # Check for common LaTeX/Math issues
        latex_issues = [
            ("\\frac{}{}", "Empty fraction detected"),
            ("$$", "Double dollar signs - use single $ or MathTex"),
            ("\\begin{}", "Empty LaTeX environment"),
            ("\\end{}", "Mismatched LaTeX environment")
        ]
        
        for pattern, message in latex_issues:
            if pattern in code:
                return False, f"LaTeX issue: {message}"
        
        # Warn about common mistakes (non-blocking)
        warnings = []
        if "self.play()" in code:
            warnings.append("Empty self.play() call detected")
        if "self.wait()" not in code and "self.play(" in code:
            warnings.append("Consider adding self.wait() for better timing")
        
        return True, ""
        
    except Exception as e:
        return False, f"Validation error: {str(e)}"

def get_error_suggestions(error_type: str, full_error: str) -> list:
    """
    Provide helpful suggestions based on error type and content.
    
    Args:
        error_type: The categorized error type
        full_error: The full error message
    
    Returns:
        list: List of helpful suggestions
    """
    suggestions = []
    
    if error_type == "latex_error":
        suggestions.extend([
            "Check LaTeX syntax in MathTex() or Tex() objects",
            "Ensure proper escaping of backslashes (use raw strings: r'\\frac{1}{2}')",
            "Verify all LaTeX environments are properly closed",
            "Use single $ for inline math, not $$",
            "Consider using MathTex instead of Tex for mathematical expressions"
        ])
        if "frac" in full_error:
            suggestions.append("Check fraction syntax: MathTex(r'\\frac{numerator}{denominator}')")
        if "begin" in full_error or "end" in full_error:
            suggestions.append("Ensure LaTeX environments have matching \\begin{} and \\end{}")
    
    elif error_type == "syntax_error":
        suggestions.extend([
            "Check for missing colons (:) after function definitions",
            "Verify proper indentation (use 4 spaces)",
            "Ensure all parentheses and brackets are properly closed",
            "Check for missing commas in function calls"
        ])
    
    elif error_type == "import_error":
        suggestions.extend([
            "Ensure 'from manim import *' is at the top of your code",
            "Check if you're using the correct Manim version",
            "Verify all imported modules are available"
        ])
    
    elif error_type == "manim_error":
        suggestions.extend([
            "Ensure your class extends Scene: 'class GenScene(Scene):'",
            "Check that construct method is properly defined",
            "Verify all Manim objects are created correctly",
            "Make sure self.play() calls have valid animations"
        ])
        if "Scene" in full_error:
            suggestions.append("Class name must match the file_class parameter (default: 'GenScene')")
    
    elif error_type == "video_processing_error":
        suggestions.extend([
            "Check if FFmpeg is properly installed",
            "Verify sufficient disk space for video output",
            "Ensure proper file permissions"
        ])
    
    else:
        suggestions.extend([
            "Check the code for basic Python syntax errors",
            "Verify all required imports are present",
            "Ensure proper Manim scene structure"
        ])
    
    return suggestions

def get_frame_config(aspect_ratio):
    """
    Get frame configuration based on aspect ratio.
    
    Returns:
        tuple: (frame_size, frame_width) configuration for Manim
    """
    if aspect_ratio == "16:9":
        return (3840, 2160), 14.22
    elif aspect_ratio == "9:16":
        return (1080, 1920), 8.0
    elif aspect_ratio == "1:1":
        return (1080, 1080), 8.0
    else:
        # Default to 16:9
        return (3840, 2160), 14.22

def move_to_public_folder(file_path: str, video_storage_file_name: str, base_url: str = None) -> str:
    """
    Move the generated video to the public folder and return the URL.
    
    Args:
        file_path: Path to the generated video file
        video_storage_file_name: Name for the stored video file
        base_url: Base URL for the video (optional)
    
    Returns:
        str: URL to access the video
    """
    # Get the public folder path relative to the routes directory
    routes_dir = os.path.dirname(__file__)
    api_dir = os.path.dirname(routes_dir)
    public_folder = os.path.join(api_dir, "public")
    
    # Ensure public folder exists
    os.makedirs(public_folder, exist_ok=True)

    # Create new filename with timestamp to avoid conflicts
    timestamp = int(time.time())
    new_file_name = f"{video_storage_file_name}-{timestamp}.mp4"
    new_file_path = os.path.join(public_folder, new_file_name)

    # Move the file
    shutil.move(file_path, new_file_path)
    print(f"Video moved to: {new_file_path}")

    # Generate URL
    url_base = base_url if base_url else BASE_URL
    video_url = f"{url_base.rstrip('/')}/public/{new_file_name}"
    return video_url

@video_rendering_bp.route("/v1/video/rendering", methods=["POST"])
@video_rendering_bp.route("/render-video", methods=["POST"])  # Simple alias for web interface
def render_video():
    """
    Render a video from Manim code.
    
    Expected JSON body:
    {
        "code": "Manim Python code to render",
        "file_class": "GenScene" (optional, defaults to GenScene),
        "aspect_ratio": "16:9" (optional, can be 16:9, 9:16, 1:1),
        "stream": false (optional, whether to stream progress),
        "user_id": "optional user identifier",
        "project_name": "optional project name",
        "iteration": "optional iteration number"
    }
    
    Returns:
    {
        "message": "Video generation completed",
        "video_url": "URL to the generated video"
    }
    """
    request_start_time = time.time()
    request_id = str(uuid.uuid4())[:8]
    
    print(f"\n🚀 ====== VIDEO RENDER REQUEST START ======")
    print(f"🆔 Request ID: {request_id}")
    print(f"⏰ Start time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Client IP: {request.remote_addr}")
    
    try:
        # Extract request data
        body = request.json
        if not body:
            print(f"❌ [{request_id}] No JSON body provided")
            return jsonify({"error": "No JSON body provided"}), 400
            
        code = body.get("code")
        file_class = body.get("file_class", "GenScene")
        aspect_ratio = body.get("aspect_ratio", "16:9")
        stream = body.get("stream", False)
        
        # Optional identifiers
        user_id = body.get("user_id", str(uuid.uuid4())[:8])
        project_name = body.get("project_name", "scene")
        iteration = body.get("iteration", "1")

        print(f"📋 [{request_id}] Request parameters:")
        print(f"   📝 Code length: {len(code) if code else 0} characters")
        print(f"   🎭 File class: {file_class}")
        print(f"   📐 Aspect ratio: {aspect_ratio}")
        print(f"   🔄 Stream mode: {stream}")
        print(f"   👤 User ID: {user_id}")

        if not code:
            print(f"❌ [{request_id}] No code provided")
            return jsonify({"error": "No code provided"}), 400

        print(f"🔍 [{request_id}] Validating Manim code...")

        # Validate the code before processing
        is_valid, validation_error = validate_manim_code(code, file_class)
        if not is_valid:
            print(f"❌ [{request_id}] Code validation failed: {validation_error}")
            return jsonify({
                "error": f"Code validation failed: {validation_error}",
                "type": "validation_error"
            }), 400

        # Generate unique identifiers
        video_storage_file_name = f"video-{user_id}-{project_name}-{iteration}"
        
        # Determine frame configuration
        frame_size, frame_width = get_frame_config(aspect_ratio)

        # Optimize animations to prevent timeout issues
        print(f"🚀 [${request_id}] Optimizing animations for better performance...")
        optimized_code = optimize_animations(code)
        print(f"⚡ [${request_id}] Animation optimization completed")

        # Modify the code to include Manim configuration
        modified_code = f"""
from manim import *
from math import *

# Set configuration for aspect ratio
config.frame_size = {frame_size}
config.frame_width = {frame_width}

{optimized_code}
"""

        # Create unique filename for the Python script
        script_name = f"scene_{os.urandom(2).hex()}.py"
        
        # Get paths
        routes_dir = os.path.dirname(__file__)
        api_dir = os.path.dirname(routes_dir)
        public_dir = os.path.join(api_dir, "public")
        os.makedirs(public_dir, exist_ok=True)
        
        script_path = os.path.join(public_dir, script_name)

        # Write the code to file
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(modified_code)
        
        print(f"Script written to: {script_path}")

        def render_video_generator():
            """Generator function for video rendering with progress tracking"""
            try:
                print(f"🎬 Starting video rendering process...")
                print(f"📁 Script path: {script_path}")
                print(f"🎯 File class: {file_class}")
                print(f"📂 Public directory: {public_dir}")
                
                # Manim command - Use INFO level for detailed logging
                command_list = [
                    "manim",
                    script_path,
                    file_class,
                    "--format=mp4",
                    "--media_dir",
                    public_dir,
                    "--custom_folders",
                    "-v", "INFO"  # Changed from WARNING to INFO for more details
                ]

                print(f"🔧 Running command: {' '.join(command_list)}")
                print(f"⏰ Starting Manim process at {time.strftime('%H:%M:%S')}")

                # Start the Manim process
                process = subprocess.Popen(
                    command_list,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    cwd=public_dir,
                    text=True,
                    bufsize=1
                )
                
                print(f"🔄 Process started with PID: {process.pid}")

                current_animation = -1
                current_percentage = 0
                error_output = []
                in_error = False
                start_time = time.time()
                last_progress_time = start_time
                last_animation_progress = start_time
                stuck_animation_threshold = 60  # 1 minute without progress = stuck (reduced from 2 minutes)

                print(f"📊 Monitoring Manim output...")

                # Monitor the process output
                while True:
                    output = process.stdout.readline()
                    error = process.stderr.readline()

                    if output == "" and error == "" and process.poll() is not None:
                        break

                    # Track elapsed time and log every 30 seconds
                    current_time = time.time()
                    elapsed = current_time - start_time
                    time_since_last_progress = current_time - last_animation_progress
                    
                    # Check for stuck animations
                    if time_since_last_progress > stuck_animation_threshold:
                        print(f"⚠️ STUCK ANIMATION DETECTED! No progress for {time_since_last_progress:.1f}s")
                        print(f"🛑 Terminating stuck Manim process (PID: {process.pid})")
                        process.terminate()
                        yield f"❌ ERROR: Animation appears to be stuck. Process terminated after {time_since_last_progress:.1f}s without progress."
                        return

                    if current_time - last_progress_time > 30:  # Log every 30 seconds
                        print(f"⏱️ Rendering in progress... Elapsed: {elapsed:.1f}s (Last progress: {time_since_last_progress:.1f}s ago)")
                        last_progress_time = current_time

                    if output:
                        output_line = output.strip()
                        print(f"🟢 STDOUT [{elapsed:.1f}s]: {output_line}")
                        
                        # Look for specific Manim progress indicators
                        if "Animation" in output_line:
                            print(f"🎭 Animation progress: {output_line}")
                            last_animation_progress = current_time  # Reset stuck timer
                        elif "Writing" in output_line:
                            print(f"💾 Writing output: {output_line}")
                            last_animation_progress = current_time  # Reset stuck timer
                        elif "Using" in output_line and "renderer" in output_line:
                            print(f"🔧 Renderer info: {output_line}")
                        elif "Scene" in output_line:
                            print(f"🎬 Scene info: {output_line}")
                            last_animation_progress = current_time  # Reset stuck timer
                        
                    if error:
                        error_line = error.strip()
                        print(f"🔴 STDERR [{elapsed:.1f}s]: {error_line}")
                        error_output.append(error_line)
                        
                        # Track Manim rendering progress from stderr
                        if "%" in error_line and any(word in error_line.lower() for word in ["render", "animation", "frame"]):
                            print(f"📈 Progress indicator: {error_line}")
                            last_animation_progress = current_time  # Reset stuck timer
                        elif "INFO" in error_line:
                            print(f"ℹ️  Manim info: {error_line}")
                            if any(progress_word in error_line.lower() for progress_word in ["animation", "rendering", "writing"]):
                                last_animation_progress = current_time  # Reset stuck timer
                        elif "DEBUG" in error_line:
                            print(f"🐛 Manim debug: {error_line}")
                        
                        # Check for critical errors and common Manim issues
                        if any(err_pattern in error for err_pattern in [
                            "is not in the script",
                            "NameError",
                            "SyntaxError", 
                            "IndentationError",
                            "ImportError",
                            "ModuleNotFoundError",
                            "AttributeError",
                            "TypeError"
                        ]):
                            print(f"💥 Critical error detected: {error_line}")
                            in_error = True
                            continue

                        # Check for LaTeX/KaTeX compilation errors
                        if any(latex_err in error for latex_err in [
                            "LaTeX Error",
                            "LaTeX compilation failed",
                            "Missing $ inserted",
                            "Undefined control sequence",
                            "Package amsmath Error",
                            "Math formula deleted",
                            "LaTeX Warning",
                            "! LaTeX Error",
                            "! Undefined control sequence",
                            "! Missing $ inserted"
                        ]):
                            in_error = True
                            # Add specific LaTeX error handling
                            error_output.append("LaTeX/Math Error detected")
                            continue

                        # Check for FFmpeg/video processing errors
                        if any(ffmpeg_err in error for ffmpeg_err in [
                            "ffmpeg",
                            "No such file or directory",
                            "Permission denied",
                            "codec not found",
                            "Invalid data found"
                        ]):
                            in_error = True
                            error_output.append("Video processing error detected")
                            continue

                        # Check for Manim-specific errors
                        if any(manim_err in error for manim_err in [
                            "ManimError",
                            "Scene not found",
                            "Animation error",
                            "Mobject error",
                            "Camera error",
                            "CONFIG error"
                        ]):
                            in_error = True
                            error_output.append("Manim animation error detected")
                            continue

                        # Check for traceback start
                        if "Traceback (most recent call last)" in error:
                            in_error = True
                            continue

                        # If we're in an error state, accumulate error message
                        if in_error:
                            if error.strip() == "":
                                in_error = False
                                full_error = "\n".join(error_output)
                                
                                # Categorize the error type
                                error_type = "unknown_error"
                                if any(latex_term in full_error.lower() for latex_term in ["latex", "math", "formula", "tex"]):
                                    error_type = "latex_error"
                                elif any(syntax_term in full_error for syntax_term in ["SyntaxError", "IndentationError"]):
                                    error_type = "syntax_error"
                                elif any(import_term in full_error for import_term in ["ImportError", "ModuleNotFoundError"]):
                                    error_type = "import_error"
                                elif any(manim_term in full_error for manim_term in ["Scene", "Animation", "Mobject"]):
                                    error_type = "manim_error"
                                elif "ffmpeg" in full_error.lower():
                                    error_type = "video_processing_error"
                                
                                error_response = {
                                    "error": full_error,
                                    "error_type": error_type,
                                    "suggestions": get_error_suggestions(error_type, full_error)
                                }
                                
                                if stream:
                                    yield f'{json.dumps(error_response)}\n'
                                else:
                                    yield error_response
                                return

                        # Track animation progress
                        animation_match = re.search(r"Animation (\d+):", error)
                        if animation_match:
                            new_animation = int(animation_match.group(1))
                            if new_animation != current_animation:
                                current_animation = new_animation
                                current_percentage = 0
                                if stream:
                                    yield f'{{"animationIndex": {current_animation}, "percentage": 0}}\n'

                        # Track percentage progress
                        percentage_match = re.search(r"(\d+)%", error)
                        if percentage_match:
                            new_percentage = int(percentage_match.group(1))
                            if new_percentage != current_percentage:
                                current_percentage = new_percentage
                                if stream:
                                    yield f'{{"animationIndex": {current_animation}, "percentage": {current_percentage}}}\n'

                # Check if process completed successfully
                total_time = time.time() - start_time
                print(f"⏰ Manim process completed in {total_time:.2f} seconds")
                print(f"🔍 Process return code: {process.returncode}")
                
                if process.returncode == 0:
                    print(f"✅ Manim process completed successfully!")
                    print(f"🔍 Looking for generated video file...")
                    
                    # Look for the generated video file
                    video_filename = f"{file_class}.mp4"
                    video_file_path = os.path.join(public_dir, video_filename)
                    
                    print(f"🎯 Expected video file: {video_file_path}")
                    
                    # Search for video file in subdirectories if not found in main directory
                    if not os.path.exists(video_file_path):
                        print(f"🔍 Video not found in main directory, searching subdirectories...")
                        found_videos = []
                        for root, dirs, files in os.walk(public_dir):
                            print(f"📂 Searching in: {root}")
                            for file in files:
                                if file == video_filename:
                                    full_path = os.path.join(root, file)
                                    found_videos.append(full_path)
                                    print(f"🎬 Found video: {full_path}")
                                elif file.endswith('.mp4'):
                                    print(f"📹 Found other MP4: {os.path.join(root, file)}")
                        
                        if found_videos:
                            video_file_path = found_videos[0]  # Use the first found video
                            print(f"✅ Using video file: {video_file_path}")
                    else:
                        print(f"✅ Video file found at expected location!")

                    if os.path.exists(video_file_path):
                        file_size = os.path.getsize(video_file_path)
                        print(f"🎬 Video file confirmed: {video_file_path}")
                        print(f"📏 File size: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")
                        
                        # Move to public folder and get URL
                        base_url = request.host_url if request and hasattr(request, "host_url") else None
                        print(f"🔗 Generating video URL with base: {base_url}")
                        video_url = move_to_public_folder(video_file_path, video_storage_file_name, base_url)
                        
                        print(f"✅ Video successfully generated!")
                        print(f"🔗 Video URL: {video_url}")
                        print(f"⏱️ Total rendering time: {total_time:.2f} seconds")
                        
                        if stream:
                            yield f'{{"video_url": "{video_url}"}}\n'
                        else:
                            yield {
                                "message": "Video generation completed",
                                "video_url": video_url
                            }
                    else:
                        error_msg = f"❌ Video file not found after successful Manim execution!"
                        print(f"💥 {error_msg}")
                        print(f"🔍 Expected file: {video_filename}")
                        print(f"📂 Searched in: {public_dir}")
                        
                        # List all files in the directory for debugging
                        try:
                            all_files = []
                            for root, dirs, files in os.walk(public_dir):
                                for file in files:
                                    all_files.append(os.path.join(root, file))
                            print(f"📁 All files found in {public_dir}:")
                            for file in all_files:
                                print(f"   📄 {file}")
                        except Exception as e:
                            print(f"💥 Error listing files: {e}")
                        print(f"Error: {error_msg}")
                        print(f"Files in public directory: {os.listdir(public_dir)}")
                        
                        if stream:
                            yield f'{{"error": "{error_msg}"}}\n'
                        else:
                            yield {"error": error_msg}
                else:
                    # Process failed
                    print(f"💥 Manim process failed with return code: {process.returncode}")
                    print(f"⏱️ Process ran for: {total_time:.2f} seconds")
                    print(f"📋 Error output summary:")
                    
                    if error_output:
                        for i, error_line in enumerate(error_output[-10:], 1):  # Show last 10 error lines
                            print(f"   {i:2d}. {error_line}")
                    else:
                        print("   No error output captured")
                    
                    full_error = "\n".join(error_output) if error_output else f"Manim process failed with code {process.returncode} after {total_time:.2f}s"
                    
                    print(f"🔍 Full error details: {full_error[:500]}...")  # Truncate for readability
                    
                    if stream:
                        yield f'{{"error": {json.dumps(full_error)}}}\n'
                    else:
                        yield {"error": full_error}

            except Exception as e:
                error_msg = f"Unexpected error occurred: {str(e)}"
                print(f"💥 Exception in video rendering: {error_msg}")
                print(f"🔍 Exception type: {type(e).__name__}")
                traceback.print_exc()
                
                if stream:
                    yield f'{{"error": {json.dumps(error_msg)}}}\n'
                else:
                    yield {"error": error_msg}
                    
            finally:
                # Clean up temporary script file
                print(f"🧹 Cleaning up temporary files...")
                try:
                    if os.path.exists(script_path):
                        os.remove(script_path)
                        print(f"✅ Removed temporary script: {script_path}")
                    else:
                        print(f"⚠️ Script file not found for cleanup: {script_path}")
                except Exception as e:
                    print(f"💥 Error during cleanup: {e}")

        # Handle streaming vs non-streaming responses
        if stream:
            return Response(
                render_video_generator(),
                content_type="text/event-stream",
                status=200
            )
        else:
            # For non-streaming, collect all results
            video_url = None
            error_result = None
            
            print(f"🔄 [{request_id}] Processing video generation...")
            
            try:
                for result in render_video_generator():
                    if isinstance(result, dict):
                        if "video_url" in result:
                            video_url = result["video_url"]
                            print(f"✅ [{request_id}] Video generation successful!")
                        elif "error" in result:
                            error_result = result["error"]
                            print(f"❌ [{request_id}] Video generation error: {error_result}")
                            break

                total_request_time = time.time() - request_start_time
                
                if error_result:
                    print(f"🏁 [{request_id}] Request completed with ERROR in {total_request_time:.2f}s")
                    print(f"❌ ====== VIDEO RENDER REQUEST END (ERROR) ======\n")
                    return jsonify({"error": error_result}), 500
                elif video_url:
                    print(f"🏁 [{request_id}] Request completed SUCCESSFULLY in {total_request_time:.2f}s")
                    print(f"🔗 [{request_id}] Final video URL: {video_url}")
                    print(f"✅ ====== VIDEO RENDER REQUEST END (SUCCESS) ======\n")
                    return jsonify({
                        "message": "Video generation completed",
                        "video_url": video_url
                    }), 200
                else:
                    print(f"⚠️ [{request_id}] Request completed but no video URL generated")
                    print(f"❌ ====== VIDEO RENDER REQUEST END (NO URL) ======\n")
                    return jsonify({
                        "error": "Video generation completed but no URL was generated"
                    }), 500
                    
            except Exception as e:
                total_request_time = time.time() - request_start_time
                print(f"💥 [{request_id}] Processing exception after {total_request_time:.2f}s: {str(e)}")
                print(f"❌ ====== VIDEO RENDER REQUEST END (EXCEPTION) ======\n")
                return jsonify({"error": f"Processing error: {str(e)}"}), 500

    except Exception as e:
        total_request_time = time.time() - request_start_time
        print(f"💥 [{request_id}] Request exception after {total_request_time:.2f}s: {str(e)}")
        print(f"❌ ====== VIDEO RENDER REQUEST END (REQUEST ERROR) ======\n")
        return jsonify({"error": f"Request processing error: {str(e)}"}), 500

# Health check for this route
@video_rendering_bp.route('/v1/video/rendering/health', methods=['GET'])
def video_rendering_health():
    """Health check for video rendering service"""
    try:
        # Check if manim is available
        result = subprocess.run(['manim', '--version'], capture_output=True, text=True)
        manim_available = result.returncode == 0
        manim_version = result.stdout.strip() if manim_available else "Not found"
    except FileNotFoundError:
        manim_available = False
        manim_version = "Not installed"
    
    return jsonify({
        "service": "video_rendering",
        "status": "healthy",
        "manim_available": manim_available,
        "manim_version": manim_version,
        "storage_mode": "local" if USE_LOCAL_STORAGE else "azure"
    })