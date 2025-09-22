#!/usr/bin/env python3
"""
Production Server Runner
Runs the Flask app with better configuration for handling long requests
"""

import os
from api import create_app
from werkzeug.serving import WSGIRequestHandler
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

# Increase request timeout for long video rendering
class CustomRequestHandler(WSGIRequestHandler):
    def __init__(self, *args, **kwargs):
        self.timeout = 600  # 10 minutes timeout
        super().__init__(*args, **kwargs)

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    host = os.environ.get("HOST", "127.0.0.1")
    
    print(f"🚀 Starting Generative Manim API server (Production Mode)...")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print(f"🔧 Debug mode: OFF (for stability)")
    print(f"⏰ Request timeout: 10 minutes")
    print(f"📁 Videos will be saved in: api/public/")
    print(f"🌐 Web interface: http://{host}:{port}")
    
    app.run(
        debug=False,  # Disable debug mode for stability
        host=host, 
        port=port,
        threaded=True,  # Enable threading for concurrent requests
        request_handler=CustomRequestHandler  # Use custom handler with longer timeout
    )