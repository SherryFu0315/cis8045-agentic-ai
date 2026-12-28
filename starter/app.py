"""A loopback teaching sandbox. Each browser profile gets a separate in-memory desk."""
import argparse
from http.cookies import SimpleCookie, CookieError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import threading

from desk import Desk, sample_policy

PAGE = Path(__file__).with_name("index.html")
MAX_SESSIONS = 12


class Lab(ThreadingHTTPServer):
    def __init__(self, port, day, transport, planner):
        self.planner = planner
        self.day, self.transport = day, transport
        self.sessions = {}
        self.guard = threading.RLock()
        super().__init__(("127.0.0.1", port), Handler)

    def new(self):
        return Desk(sample=True, planner=self.planner, day=self.day, transport=self.transport)

    def server_close(self):
        super().server_close()
        with self.guard:
            for d in self.sessions.values():
                d.close()
            self.sessions.clear()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def send(self, obj, code=200, sid=None):
        html = isinstance(obj, bytes)
        body = obj if html else json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; connect-src 'self'; "
                         "style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; "
                         "frame-ancestors 'none'; form-action 'none'")
        if sid:
            self.send_header("Set-Cookie", "northline=" + sid + "; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (self.headers.get("Host") == host
                and self.headers.get("Origin", "http://"+host) == "http://"+host
                and self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin"))

    def sid(self):
        jar = SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie", ""))
        except CookieError:
            return None
        return jar["northline"].value if "northline" in jar else None

    def do_GET(self):
        if not self.allowed():
            return self.send({"error": "Open the local URL directly."}, 403)
        if self.path not in ("/", "/api/state"):
            return self.send({"error": "Unknown route."}, 404)
        lab, sid = self.server, self.sid()
        with lab.guard:
            if self.path == "/":
                if sid not in lab.sessions:
                    if len(lab.sessions) >= MAX_SESSIONS:
                        return self.send({"error": "Session limit reached. Restart this classroom app."}, 503)
                    sid = secrets.token_hex(24)
                    lab.sessions[sid] = lab.new()
                return self.send(PAGE.read_bytes(), sid=sid)
            if sid not in lab.sessions:
                return self.send({"error": "Reload the desk to start a session."}, 403)
            desk = lab.sessions[sid]
            return self.send({**desk.snapshot(), "ledger": desk.ledger(), "tools": desk.tools})

    def do_POST(self):
        if not self.allowed():
            return self.send({"error": "Open the local URL directly."}, 403)
        if self.headers.get_content_type() != "application/json" or "Transfer-Encoding" in self.headers:
            return self.send({"error": "Use a small JSON object."}, 415)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 2048:
                raise ValueError()
            data = json.loads(self.rfile.read(size).decode("utf-8"))
            if type(data) is not dict:
                raise ValueError()
        except (ValueError, RecursionError):
            return self.send({"error": "Use a JSON object up to 2 KB."}, 400)
        lab, sid = self.server, self.sid()
        with lab.guard:
            if sid not in lab.sessions:
                return self.send({"error": "Reload the desk to start a session."}, 403)
            desk = lab.sessions[sid]
            try:
                if self.path == "/api/ask" and set(data) <= {"request", "method", "preview"} and "request" in data:
                    result = desk.ask(**data)
                elif (self.path == "/api/review" and {"decision", "proposal_id"} <= set(data)
                      <= {"decision", "proposal_id", "method"}):
                    result = desk.review(**data)
                elif self.path == "/api/reset" and not data:
                    lab.sessions[sid] = lab.new()
                    desk.close()
                    desk = lab.sessions[sid]
                    result = desk.snapshot()
                else:
                    return self.send({"error": "Unknown path or fields."}, 400)
            except ValueError as exc:
                return self.send({"error": str(exc)}, 409)
            return self.send({**result, "ledger": desk.ledger(), "tools": desk.tools})


def server_for(day=2, transport="local", port=0, planner=sample_policy):
    return Lab(port, day, transport, planner)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", required=True, action="store_true")
    parser.add_argument("--day", type=int, choices=[1, 2], default=2)
    parser.add_argument("--mcp", action="store_true")
    parser.add_argument("--trained", action="store_true", help="Local classifier, synthetic / no LLM")
    parser.add_argument("--port", type=int, default=8045)
    args = parser.parse_args()
    planner = sample_policy
    if args.trained:
        from trained import choose
        planner = choose
    with server_for(args.day, "mcp" if args.mcp else "local", args.port, planner) as server:
        mode = "Local classifier, synthetic / no LLM" if args.trained else "Scripted sample"
        print(f"Northline Desk · {mode} · http://127.0.0.1:{server.server_port}/ · Ctrl+C to stop", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
