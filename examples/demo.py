#!/usr/bin/env python3
"""Serve a local fixture in the CDP browser and print its accessibility text."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cloak

HTML = b"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>cloak-use local demo</title></head>
<body><main><h1>Hello from cloak-use</h1><p>This page is served locally for the demo.</p>
<a href="https://example.com">Example link</a><button type="button">Demo button</button></main></body></html>"""


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(HTML)))
        self.end_headers()
        self.wfile.write(HTML)

    def log_message(self, *_args):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/"
    try:
        cloak.attach(new_url=url)
        page = cloak.read_page(include="all", max_nodes=100)
        print(json.dumps(page, ensure_ascii=False, indent=2))
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
