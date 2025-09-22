"""
Flask application factory for Generative Manim API
"""

from flask import Flask, send_from_directory, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import os

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__, static_folder="public", static_url_path="/public")

    # Load environment variables
    load_dotenv()

    # Import and register blueprints
    from .routes.video_rendering import video_rendering_bp
    from .routes.code_generation import code_generation_bp
    
    # Register blueprints with main v1 API routes
    app.register_blueprint(video_rendering_bp)
    app.register_blueprint(code_generation_bp)
    
    # Register same blueprints with /api prefix for web interface
    app.register_blueprint(video_rendering_bp, url_prefix='/api', name='video_api')
    app.register_blueprint(code_generation_bp, url_prefix='/api', name='code_api')

    # Enable CORS for all routes
    CORS(app)
    
    @app.route("/")
    def home():
        """Serve the web interface"""
        return send_file("public/index.html")
    
    @app.route("/api")
    def api_info():
        """API endpoint showing API status"""
        return jsonify({
            "service": "Generative Manim API",
            "status": "running",
            "version": "1.0.0-essential",
            "model": "Qwen/Qwen3-Coder-480B-A35B-Instruct",
            "provider": "Nebius",
            "endpoints": {
                "code_generation": "/v1/code/generation",
                "video_rendering": "/v1/video/rendering"
            }
        })
    
    @app.route("/health")
    def health_check():
        """Health check endpoint"""
        return jsonify({"status": "healthy", "service": "generative-manim"})
    
    # Serve video files
    @app.route('/api/videos/<path:filename>')
    def serve_videos(filename):
        """Serve video files from public directory"""
        return send_from_directory('public', filename)
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"error": "Endpoint not found"}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({"error": "Internal server error"}), 500

    return app