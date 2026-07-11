import http.server
import socketserver
import json
import os
import uuid

PORT = 8000

class MockAPIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="static", **kwargs)

    def do_POST(self):
        if self.path == '/proxies':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            # Generate mock response
            proxy_id = uuid.uuid4().hex[:8]
            api_key = uuid.uuid4().hex
            
            response = {
                "proxy_id": proxy_id,
                "proxy_url": f"http://localhost:{PORT}/p/{proxy_id}",
                "api_key": api_key
            }
            
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_error(404, "Not Found")

    def do_GET(self):
        if self.path.startswith('/proxies/') and self.path.endswith('/stats'):
            response = {
                "allowed": 1024,
                "blocked": 12
            }
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            super().do_GET()

with socketserver.TCPServer(("", PORT), MockAPIHandler) as httpd:
    print(f"Serving mock backend and frontend at port {PORT}")
    httpd.serve_forever()
