"""Minimal HTTP server exposing GET /jobs backed by jobfeed.feed.search."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"


def _parse_bool(value, default=True):
    if value is None:
        return default
    v = value.strip().lower()
    if v in {"false", "0", "no", "off"}:
        return False
    if v in {"true", "1", "yes", "on"}:
        return True
    return default


class JobsHandler(BaseHTTPRequestHandler):
    """Serve cleaned job feed search results as JSON."""

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path in {"/", "/health"}:
            self._send_json(
                200,
                {
                    "status": "ok",
                    "usage": "/jobs?city=Pune&q=analyst&fresher_only=true",
                },
            )
            return

        if parsed.path != "/jobs":
            self._send_json(404, {"error": "Not found"})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        q = params.get("q", [None])[0]
        fresher_only = _parse_bool(params.get("fresher_only", [None])[0], default=True)

        jobs = load(DATA_PATH)
        results = search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
        self._send_json(200, results)

    def log_message(self, format, *args):
        """Suppress default stderr access logs during tests unless needed."""
        return


def create_server(host="0.0.0.0", port=8000):
    return ThreadingHTTPServer((host, port), JobsHandler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    server = create_server(port=port)
    print(f"Serving job feed on http://localhost:{port}/jobs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
