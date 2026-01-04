"""
Wallpaper Service - A lightweight Windows companion app
Sets desktop wallpaper from image URLs requested by the website.
"""

import ctypes
import os
import sys
import tempfile
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.request
import ssl

# Windows API constants
SPI_SETDESKWALLPAPER = 0x0014
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02

# Configuration
PORT = 5050
ALLOWED_ORIGINS = ['http://localhost', 'http://127.0.0.1', 'https://localhost']


def set_wallpaper(image_path: str) -> bool:
    """Set Windows desktop wallpaper using SystemParametersInfo."""
    result = ctypes.windll.user32.SystemParametersInfoW(
        SPI_SETDESKWALLPAPER, 
        0, 
        image_path, 
        SPIF_UPDATEINIFILE | SPIF_SENDCHANGE
    )
    return bool(result)


def download_image(url: str) -> str:
    """Download image to temp folder, return local path."""
    # Create SSL context that doesn't verify (for local dev)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    # Determine file extension from URL
    ext = '.jpg'
    for e in ['.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp']:
        if e in url.lower():
            ext = e
            break
    
    # Download to temp file
    temp_path = os.path.join(tempfile.gettempdir(), f'wallpaper{ext}')
    
    req = urllib.request.Request(url, headers={'User-Agent': 'WallpaperService/1.0'})
    with urllib.request.urlopen(req, context=ctx) as response:
        with open(temp_path, 'wb') as f:
            f.write(response.read())
    
    return temp_path


class WallpaperHandler(BaseHTTPRequestHandler):
    """HTTP request handler for wallpaper service."""
    
    def _send_cors_headers(self):
        """Add CORS headers to allow cross-origin requests."""
        origin = self.headers.get('Origin', '')
        if any(origin.startswith(allowed) for allowed in ALLOWED_ORIGINS):
            self.send_header('Access-Control-Allow-Origin', origin)
        else:
            self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
    
    def _send_json(self, data: dict, status: int = 200):
        """Send JSON response."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        """Handle preflight CORS requests."""
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        """Health check endpoint."""
        if self.path == '/health':
            self._send_json({'status': 'running', 'service': 'WallpaperService'})
        else:
            self._send_json({'error': 'Not found'}, 404)
    
    def do_POST(self):
        """Handle wallpaper set request."""
        if self.path != '/set-wallpaper':
            self._send_json({'error': 'Not found'}, 404)
            return
        
        try:
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            data = json.loads(body)
            
            image_url = data.get('image_url')
            if not image_url:
                self._send_json({'error': 'image_url is required'}, 400)
                return
            
            # Download and set wallpaper
            print(f'Setting wallpaper from: {image_url}')
            local_path = download_image(image_url)
            
            if set_wallpaper(local_path):
                self._send_json({'success': True, 'message': 'Wallpaper set successfully'})
            else:
                self._send_json({'error': 'Failed to set wallpaper'}, 500)
                
        except json.JSONDecodeError:
            self._send_json({'error': 'Invalid JSON'}, 400)
        except Exception as e:
            print(f'Error: {e}')
            self._send_json({'error': str(e)}, 500)
    
    def log_message(self, format, *args):
        """Custom log format."""
        print(f'[WallpaperService] {args[0]}')


def main():
    """Start the wallpaper service."""
    print(f'''
╔══════════════════════════════════════════════╗
║       Wallpaper Service v1.0                 ║
║══════════════════════════════════════════════║
║  Listening on: http://127.0.0.1:{PORT}          ║
║  Endpoint:     POST /set-wallpaper           ║
║  Health:       GET /health                   ║
╚══════════════════════════════════════════════╝
    ''')
    
    server = HTTPServer(('127.0.0.1', PORT), WallpaperHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down...')
        server.shutdown()


if __name__ == '__main__':
    main()
