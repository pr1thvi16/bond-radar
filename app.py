"""python app.py, then open http://127.0.0.1:8001"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from analyzer import analyze

ROOT = Path(__file__).parent
LIMIT = 100_000


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        files = {"/": ("static/index.html", "text/html"), "/sample": ("samples/offer.txt", "text/plain")}
        if self.path not in files:
            return self.send(404, b"{}")
        name, kind = files[self.path]
        self.send(200, (ROOT / name).read_bytes(), kind)

    def do_POST(self):
        if self.path != "/analyze":
            return self.send(404, b"{}")
        # Requiring JSON stops other websites from silently posting to this local server.
        if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send(415, b'{"error":"Send JSON."}')
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= LIMIT:
                raise ValueError
            text = json.loads(self.rfile.read(size))["text"].strip()
            if not text:
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.send(400, b'{"error":"Paste the letter text (under 100,000 characters)."}')
        self.send(200, json.dumps(analyze(text)).encode())


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8001"))
    print(f"Open http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
