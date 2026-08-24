"""
SecGPT-Lite Web Server
提供前端页面 + API 代理
"""
from http.server import HTTPServer, SimpleHTTPRequestHandler
import os

PORT = 7860
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def log_message(self, format, *args):
        pass  # 静默日志

if __name__ == "__main__":
    print(f"SecGPT-Lite Web UI: http://localhost:{PORT}")
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()
