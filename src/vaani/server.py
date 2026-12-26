"""A small local web server. The browser does the listening and speaking."""
from __future__ import annotations

import json
import secrets
import threading
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files

from .agent import Agent, Reply
from .store import Store

MAX_BODY, MAX_CALLS = 8_192, 500


class Calls:
    """Open calls, oldest dropped first."""

    def __init__(self, store: Store) -> None:
        self.store, self.lock = store, threading.Lock()
        self.open: OrderedDict[str, tuple[Agent, threading.Lock]] = OrderedDict()

    def start(self) -> tuple[str, Reply]:
        call, agent = secrets.token_urlsafe(16), Agent(self.store)
        with self.lock:
            self.open[call] = (agent, threading.Lock())
            while len(self.open) > MAX_CALLS:
                self.open.popitem(last=False)
        return call, agent.greet()

    def turn(self, call: str, text: str, heard: float) -> Reply | None:
        with self.lock:
            entry = self.open.get(call)
            if entry:
                self.open.move_to_end(call)
        if entry is None:
            return None
        with entry[1]:
            return entry[0].turn(text, heard)


def make_server(store: Store, port: int = 8080, host: str = "127.0.0.1") -> ThreadingHTTPServer:
    calls = Calls(store)
    page = files("vaani").joinpath("web/index.html").read_bytes()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, kind: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, data: dict) -> None:
            self._send(status, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

        def do_GET(self) -> None:
            if self.path == "/":
                self._send(200, page, "text/html; charset=utf-8")
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self) -> None:
            try:
                size = int(self.headers.get("Content-Length") or 0)
                if not 0 <= size <= MAX_BODY:
                    return self._json(413, {"error": "too large"})
                data = json.loads(self.rfile.read(size) or b"{}")
                if not isinstance(data, dict):
                    raise ValueError
                call = str(data.get("call", ""))
                if self.path == "/api/start":
                    call, reply = calls.start()
                elif self.path == "/api/turn":
                    reply = calls.turn(call, str(data.get("text", ""))[:500], float(data.get("heard", 1.0)))
                    if reply is None:
                        return self._json(404, {"error": "this call has ended"})
                else:
                    return self._json(404, {"error": "not found"})
            except (ValueError, TypeError):
                return self._json(400, {"error": "bad request"})
            self._json(200, {"call": call, "text": reply.text, "language": reply.language, "done": reply.done, "handoff": reply.handoff})

        def log_message(self, *args) -> None:
            pass  # callers' words do not belong in a server log

    return ThreadingHTTPServer((host, port), Handler)
