import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

VERSION = os.environ.get("APP_VERSION", "dev")

class Handler(BaseHTTPRequestHandler):
	def do_GET(self):
		if self.path == "/health":
			body = json.dumps({"status": "ok", "service": "health-svc", "version": VERSION}).encode()
			self.send_response(200)
			self.send_header("Content-Type", "application/json")
			self.send_header("Content-Length", str(len(body)))
			self.end_headers()
			self.wfile.write(body)
		else:
			self.send_response(404)
			self.end_headers()

if __name__ == "__main__":
	host = os.environ.get("APP_HOST", "127.0.0.1")
	port = int(os.environ.get("APP_PORT", "8080"))
	HTTPServer((host, port), Handler).serve_forever()
