"""Small local MCP stdio client + server. JSON-RPC 2.0, one line per message."""
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading

from retail import Retail, TOOLS

PROTOCOL = "2025-06-18"


def serve():
    source = Retail()
    initialized = ready = False
    try:
        for line in sys.stdin:
            req_id = None
            try:
                obj = json.loads(line)
                if not isinstance(obj, dict) or obj.get("jsonrpc") != "2.0":
                    raise ValueError("Invalid request")
                req_id = obj.get("id")
                method = obj.get("method")
                params = obj.get("params", {})
                if method == "initialize":
                    initialized = True
                    result = {"protocolVersion": PROTOCOL, "capabilities": {"tools": {}},
                              "serverInfo": {"name": "northline-sample", "version": "1.0"}}
                elif method == "notifications/initialized" and initialized:
                    ready = True
                    continue
                elif method == "ping":
                    result = {}
                elif ready and method == "tools/list":
                    result = {"tools": TOOLS}
                elif ready and method == "tools/call" and isinstance(params, dict):
                    result = {"isError": False}
                    try:
                        data = source.call(params.get("name"), params.get("arguments", {}))
                        result["isError"] = "error" in data
                    except (TypeError, ValueError):
                        data = {"error": "Unknown tool or invalid arguments"}
                        result["isError"] = True
                    result["content"] = [{"type": "text", "text": json.dumps(data)}]
                else:
                    raise ValueError("Unavailable method")
                reply = {"jsonrpc": "2.0", "id": req_id, "result": result}
            except (json.JSONDecodeError, ValueError, TypeError):
                reply = {"jsonrpc": "2.0", "id": req_id,
                         "error": {"code": -32600, "message": "Invalid or unavailable request"}}
            if req_id is not None:
                print(json.dumps(reply), flush=True)
    finally:
        source.close()


class Client:
    """Owns one local child. No shell and no external service."""
    def __init__(self):
        self.proc = subprocess.Popen(
            [sys.executable, "-B", "-S", str(Path(__file__).resolve()), "--sample-stdio"],
            text=True, encoding="utf-8", bufsize=1, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            env={"PYTHONUTF8": "1"})
        self.responses = queue.Queue()
        self.reader = threading.Thread(target=self._pump, daemon=True)
        self.reader.start()
        self.sequence = 0
        try:
            result = self.request("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                "clientInfo": {"name": "northline-desk", "version": "1.0"}})
            if result["protocolVersion"] != PROTOCOL or "tools" not in result["capabilities"]:
                raise ValueError("Server did not confirm the supported protocol and capabilities.")
            self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            self.tools = self.request("tools/list", {})["tools"]
            if self.tools != TOOLS:
                raise ValueError("The discovered tools differ from the classroom contract.")
        except Exception:
            self.close()
            raise

    def _pump(self):
        for line in self.proc.stdout:
            self.responses.put(line)
        self.responses.put(None)

    def send(self, obj):
        self.proc.stdin.write(json.dumps(obj) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params):
        self.sequence += 1
        self.send({"jsonrpc": "2.0", "id": self.sequence, "method": method, "params": params})
        try:
            line = self.responses.get(timeout=4)
        except queue.Empty as exc:
            raise TimeoutError("Local tool timed out") from exc
        reply = json.loads(line or "{}")
        if reply.get("id") != self.sequence or reply.get("jsonrpc") != "2.0" or "result" not in reply:
            raise ValueError("Unexpected tool-server response")
        return reply["result"]

    def call(self, name, args):
        result = self.request("tools/call", {"name": name, "arguments": args})
        return json.loads(result["content"][0]["text"])

    def close(self):
        try:
            self.proc.stdin.close()
        except BrokenPipeError:
            pass
        try:
            self.proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.reader.join(timeout=1)
        self.proc.stdout.close()


if __name__ == "__main__":
    if sys.argv[1:] != ["--sample-stdio"]:
        sys.exit("Local classroom server. Use --sample-stdio.")
    serve()
