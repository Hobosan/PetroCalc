"""Local browser interface. No accounts, tracking or outgoing requests."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from . import hydrostatic, reynolds, mud_properties, convert, pressure_profile, UNITS

WEB = Path(__file__).parent / "web"
ROUTES = {"hydrostatic": hydrostatic, "reynolds": reynolds, "mud": mud_properties,
          "convert": convert, "profile": pressure_profile}

class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def json(self, status, value):
        self.send(status, json.dumps(value, allow_nan=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        if self.path == "/api/units":
            return self.json(200, {category: list(units) for category, units in UNITS.items()})
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                 "/style.css": ("style.css", "text/css")}
        if self.path in files:
            file, mime = files[self.path]
            return self.send(200, (WEB/file).read_bytes(), mime+"; charset=utf-8")
        self.json(404, {"error": "Not found"})

    def do_POST(self):
        route = self.path.removeprefix("/api/")
        if not self.path.startswith("/api/") or route not in ROUTES:
            return self.json(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 8192:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
            result = ROUTES[route](**data)
            self.json(200, result)
        except (ValueError, TypeError, OverflowError) as exc:
            self.json(400, {"error": str(exc)})

def serve(port=8000):
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"PetroCalc dashboard: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nDashboard stopped.")
