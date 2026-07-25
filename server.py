#!/usr/bin/env python3
"""Agent Arcade — tiny local server.

Serves the pixel dashboard and exposes the live event log as JSON.
Stdlib only. Same-origin, so no CORS needed.

    python3 server.py            # http://localhost:4173
    python3 server.py 5000       # custom port
"""
import http.server
import json
import os
import sys
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "events.jsonl")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4173


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            try:
                with open(os.path.join(HERE, "index.html"), "rb") as f:
                    self._send(200, f.read(), "text/html; charset=utf-8")
            except Exception:
                self._send(500, b"index.html missing", "text/plain")
        elif path == "/events":
            events = []
            try:
                with open(LOG) as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            try:
                                events.append(json.loads(line))
                            except Exception:
                                pass
            except FileNotFoundError:
                pass
            body = json.dumps(events[-200:]).encode()
            self._send(200, body, "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def log_message(self, *args):  # keep the terminal quiet
        pass


def main():
    url = f"http://localhost:{PORT}"
    print(f"\n  🕹  Agent Arcade running at {url}")
    print("  Watching Claude Code activity. Close this window to stop.\n")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    # Threaded so multiple viewers (your browser + others) never block each other.
    http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
