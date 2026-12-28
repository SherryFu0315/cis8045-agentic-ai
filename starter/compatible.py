"""Optional OpenAI-compatible selector. Standard library, fixed endpoints, no fallback."""
import argparse
import getpass
import http.client
import json
import re
import sys
from time import perf_counter

from desk import Desk
from ollama_local import Local, LIMIT, TIMEOUT, SEED

# Instructor-controlled tuples (free model ID, sole upstream slug, response provider name).
# There is no verified course cloud route in this distribution.
APPROVED_ROUTES = frozenset()
REQUESTS = ("Status N1001", "Return N1001", "Return N1002", "Return N1003",
            "Return N1004", "Return N1005", "Return N9999")


def route(model, upstream, authorized):
    if (authorized is not True or not isinstance(model, str) or not isinstance(upstream, str)
            or not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+:free", model)
            or not re.fullmatch(r"[A-Za-z0-9._-]+", upstream)
            or any(term in (model + " " + upstream).lower()
                   for term in ("deepseek", "openrouter", "auto:", "auto/"))):
        raise ValueError("A fixed, authorized, free route is required.")
    names = [name for tag, slug, name in APPROVED_ROUTES if (tag, slug) == (model, upstream)]
    if len(names) != 1 or not names[0] or "deepseek" in names[0].lower():
        raise ValueError("No approved upstream for this model.")
    return names[0]


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate response field")
    return result


def offered(schema):
    # The only schema used by the course is one named choice from a finite menu.
    spec = schema["properties"]["name"]
    names = spec["enum"]
    expected = {"type": "object", "properties": {"name": {"type": "string", "enum": names}},
                "required": ["name"], "additionalProperties": False}
    if (schema != expected or not isinstance(names, list) or not names
            or not all(isinstance(name, str) and name for name in names)
            or len(names) != len(set(names))):
        raise ValueError("Use the course name-enum schema.")
    return names


class Compatible(Local):
    """Inherit the native selector prompt and trusted argument binding, replace only transport."""
    def __init__(self, model="llama3.2:3b", digest=None, *, provider="local",
                 upstream=None, authorized=False, credential=None):
        self.provider = provider
        self.upstream = upstream
        self.authorized = authorized
        self._credential = None
        self._pin = (model, digest, provider, upstream)
        if provider == "local":
            if upstream is not None or credential is not None or authorized:
                raise ValueError("Local runs take only the tag and digest.")
            super().__init__(model, digest)
        elif provider == "openrouter":
            self.expected_provider = route(model, upstream, authorized)
            if digest is not None or not isinstance(credential, str) or not credential.strip():
                raise ValueError("Use a separately authorized, spending-disabled course credential.")
            self._credential = credential
            self.model, self.digest, self.usage = model, None, []
        else:
            raise ValueError("Unknown endpoint")

    def check(self):
        if self._pin != (self.model, self.digest, self.provider, self.upstream):
            raise ValueError("Route changed")
        if self.provider == "local":
            super().check()
        elif self.expected_provider != route(self.model, self.upstream, self.authorized):
            raise ValueError("Route no longer approved")

    def obj(self, prompt, schema):
        names = offered(schema)
        local = self.provider == "local"
        row = {"model": self.model, "digest": self.digest, "provider": self.provider,
               "upstream": self.upstream, "prompt_eval_count": None, "eval_count": None,
               "api_usd": 0 if local else None, "elapsed_ms": None, "error": ""}
        self.usage.append(row)
        start = perf_counter()
        try:
            self.check()
            body = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0, "seed": SEED, "stream": False, "max_tokens": LIMIT,
                    "response_format": {"type": "json_schema", "json_schema": {
                         "name": "choice", "strict": True, "schema": schema}}}
            headers = {"Content-Type": "application/json"}
            if local:
                connection = http.client.HTTPConnection("127.0.0.1", 11434, timeout=TIMEOUT)
                path = "/v1/chat/completions"
            else:
                body["provider"] = {"only": [self.upstream], "allow_fallbacks": False,
                                    "require_parameters": True,
                                    "max_price": {"prompt": 0, "completion": 0, "request": 0}}
                headers["Authorization"] = "Bearer " + self._credential
                connection = http.client.HTTPSConnection("openrouter.ai", timeout=TIMEOUT)
                path = "/api/v1/chat/completions"
            try:
                connection.request("POST", path, json.dumps(body), headers)
                response = connection.getresponse()
                row["http_status"] = response.status
                if response.status != 200:
                    raise ValueError("Request refused")
                data = json.loads(response.read(2_000_000), object_pairs_hook=unique)
            finally:
                connection.close()
            usage = data.get("usage") or {}
            for field, key in (("prompt_tokens", "prompt_eval_count"), ("completion_tokens", "eval_count")):
                n = usage.get(field)
                if type(n) is int and n >= 0:
                    row[key] = n
            if not local:
                cost = usage.get("cost")
                if type(cost) in (int, float):
                    row["api_usd"] = cost
                if row["api_usd"] != 0 or data.get("provider") != self.expected_provider:
                    raise ValueError("Unverified route or cost")
            if data.get("model") != self.model or data.get("error"):
                raise ValueError("Model mismatch")
            choice, = data["choices"]
            message = choice["message"]
            if choice.get("finish_reason") != "stop" or message.get("refusal") or message.get("tool_calls"):
                raise ValueError("Incomplete response")
            result = json.loads(message["content"], object_pairs_hook=unique)
            if type(result) is not dict or set(result) != {"name"} or result["name"] not in names:
                raise ValueError("Invalid choice")
            return result
        except Exception as exc:
            row["error"] = type(exc).__name__
            raise ValueError("Selection failed. Check the sanitized usage record.") from None
        finally:
            row["elapsed_ms"] = round(1000 * (perf_counter()-start), 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("local", "openrouter"), default="local")
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--digest")
    parser.add_argument("--upstream")
    parser.add_argument("--authorized", action="store_true")
    parser.add_argument("--request", choices=REQUESTS, default="Return N1001")
    opts = parser.parse_args()
    credential = None
    if opts.provider == "openrouter":
        route(opts.model, opts.upstream, opts.authorized)
        if opts.digest or not sys.stdin.isatty():
            parser.error("Use a private terminal for a preapproved cloud run.")
        credential = getpass.getpass("Spending-disabled course credential for this run only: ")
    client = Compatible(opts.model, opts.digest, provider=opts.provider, upstream=opts.upstream,
                        authorized=opts.authorized, credential=credential)
    with Desk(sample=True, day=1, planner=client.choose) as desk:
        view = desk.ask(opts.request)
    print(json.dumps({"mode": "COMPATIBLE / SYNTHETIC / DRAFT ONLY", "provider": opts.provider,
                      "view": view, "usage": client.usage}, indent=2))
    if view["status"] == "error":
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, http.client.HTTPException, EOFError):
        raise SystemExit("Stopped. Check the model pin, local service or instructor-approved route.")
