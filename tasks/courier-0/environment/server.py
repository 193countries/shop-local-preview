"""One market per sandbox. The buyer sees only the Unix socket."""

import json
import os
import signal
import socketserver
import sys
from pathlib import Path

from interaction import Market, parse


# When acting as PID 1, exit promptly on Docker stop.
def stop(_signum, _frame):
    raise SystemExit(0)


signal.signal(signal.SIGTERM, stop)
os.umask(0o077)
base = Path(__file__).resolve().parent
endpoint = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/run/market.sock")
market = Market(json.loads((base / "market.json").read_text()))
journal = base / "journal.json"
history = []


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(3)
        raw = self.rfile.readline(16384)
        frozen = Path("/tests").exists()
        if raw != b"status\n" and market.pick is None and not frozen:
            try:
                obj = parse(raw.decode("utf-8"))
            except (RecursionError, UnicodeError):
                obj = {}
            market.step(obj)
            history.append(obj)
            tmp = journal.with_suffix(".tmp")
            tmp.write_text(json.dumps(history))
            tmp.replace(journal)
        payload = (
            market.observation()
            if (market.pick is None and not frozen)
            else {"closed": True, "submission": market.pick}
        )
        self.wfile.write((json.dumps(payload) + "\n").encode())


with socketserver.UnixStreamServer(str(endpoint), Handler) as server:
    endpoint.chmod(0o666)
    server.serve_forever()
