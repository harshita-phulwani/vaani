from __future__ import annotations

import argparse
import sys

from .agent import Agent
from .server import make_server
from .store import Store


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="vaani", description="A multilingual voice agent for public services.")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("serve", help="open the voice agent in a browser")
    p.add_argument("--port", type=int, default=8080)
    p.add_argument("--db", default=":memory:", help="SQLite file for tickets")
    sub.add_parser("chat", help="talk to the agent in the terminal")
    args = parser.parse_args(argv)
    if args.command == "serve":
        try:
            server = make_server(Store(args.db), args.port)
        except OSError as exc:
            print(f"vaani: cannot use port {args.port}: {exc}", file=sys.stderr)
            return 2
        print(f"Open http://127.0.0.1:{args.port} (Ctrl+C to stop)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0
    agent = Agent(Store())
    print("vaani:", agent.greet().text)
    for line in sys.stdin:
        reply = agent.turn(line)
        print("vaani:", reply.text)
        if reply.handoff:
            print("  for the officer:", reply.handoff)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
