import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


HOST = "127.0.0.1"
PORT = 8765
CHECKS = {"main_heading", "submit_button", "labelled_input"}
EXTENSION_ORIGIN = re.compile(r"chrome-extension://[a-p]{32}")
DEMO_PAGE = Path(__file__).with_name("demo.html").read_bytes()


class Bridge(ThreadingHTTPServer):
    snapshot = None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        pass

    def reply(self, status, value, content_type="application/json"):
        body = value if isinstance(value, bytes) else json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def trusted_host(self):
        return self.headers.get("Host") == f"{HOST}:{self.server.server_port}"

    def do_GET(self):
        if not self.trusted_host():
            return self.reply(403, {"error": "Use the loopback address."})
        if self.path == "/demo":
            return self.reply(200, DEMO_PAGE, "text/html; charset=utf-8")
        if self.path == "/health":
            return self.reply(200, {"ready": True, "captured": self.server.snapshot is not None})
        if self.path == "/snapshot":
            return self.reply(200, {"snapshot": self.server.snapshot})
        return self.reply(404, {"error": "Route not found."})

    def do_POST(self):
        if self.path != "/snapshot":
            return self.reply(404, {"error": "Route not found."})
        origin = self.headers.get("Origin", "")
        if not self.trusted_host() or not EXTENSION_ORIGIN.fullmatch(origin):
            return self.reply(403, {"error": "Capture requires the local Chrome extension."})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 512 or self.headers.get_content_type() != "application/json":
                return self.reply(400, {"error": "Expected a small JSON snapshot."})
            self.connection.settimeout(3)
            checks = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError, OSError):
            return self.reply(400, {"error": "Invalid JSON snapshot."})
        if not isinstance(checks, dict) or set(checks) != CHECKS or any(
            not isinstance(value, bool) for value in checks.values()
        ):
            return self.reply(400, {"error": "Expected the three fixture checks."})
        self.server.snapshot = checks
        return self.reply(200, {"snapshot": checks})


if __name__ == "__main__":
    with Bridge((HOST, PORT), Handler) as server:
        print(f"Konnect Local demo: http://{HOST}:{PORT}/demo", flush=True)
        server.serve_forever()
