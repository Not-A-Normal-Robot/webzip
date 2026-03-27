#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import requests
import os

PORT = 8020

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):

        parsed = urlparse(self.path)

        # -------------------------
        # Serve index.html
        # -------------------------
        if parsed.path == "/" or parsed.path == "/index.html":

            try:
                with open(INDEX_PATH, "rb") as f:
                    content = f.read()

                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(content)

            except FileNotFoundError:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"index.html not found")

            return

        # -------------------------
        # Uncors proxy
        # -------------------------
        if parsed.path == "/uncors":

            query = parse_qs(parsed.query)
            target_url = query.get("url", [None])[0]

            if not target_url:
                self.send_response(400)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(b"Missing ?url= parameter")
                return

            try:

                resp = requests.get(target_url, stream=True)

                self.send_response(200)

                self.send_header(
                    "Content-Type",
                    resp.headers.get("Content-Type", "application/octet-stream")
                )

                self.send_header("Access-Control-Allow-Origin", "*")

                self.end_headers()

                for chunk in resp.iter_content(8192):
                    if chunk:
                        self.wfile.write(chunk)

            except Exception as e:

                self.send_response(500)
                self.send_header("Content-Type", "text/plain")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(f"Error: {e}".encode())

            return

        # -------------------------
        # 404
        # -------------------------
        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    print(f"Server running at http://127.0.0.1:{PORT}")

    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    server.serve_forever()
