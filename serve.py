"""Serve the add-on from this laptop for testing: python serve.py, then add
http://127.0.0.1:7000/manifest.json in Stremio (Add-ons > search box > paste URL)."""
import http.server
import os

PORT = 7000
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs"))


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()


print(f"Serving on http://127.0.0.1:{PORT}/manifest.json  (Ctrl+C to stop)")
http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
