#!/usr/bin/env python3
import http.server
import socketserver
import webbrowser
import threading
import time
import os

PORT = 3000

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add CORS headers to allow cross-origin requests to the backend
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        
        # Prevent caching to ensure updates are loaded
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        
        super().end_headers()
    
    def do_GET(self):
        # Serve demo.html as the default page
        if self.path == '/':
            self.path = '/demo.html'
        return super().do_GET()

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open(f'http://localhost:{PORT}')

def main():
    # Change to the directory containing demo.html
    os.chdir('/Users/phani/Desktop/LLM')
    
    # Start the server
    with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
        print(f"🚀 Study Buddy Frontend Server starting...")
        print(f"📱 Server running at: http://localhost:{PORT}")
        print(f"🔗 Backend API at: http://localhost:8000")
        print(f"")
        print(f"✅ Opening your browser automatically...")
        print(f"📚 Your Study Buddy is ready to use!")
        print(f"")
        print(f"Press Ctrl+C to stop the server")
        
        # Open browser in a separate thread
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Start serving
        httpd.serve_forever()

if __name__ == "__main__":
    main() 