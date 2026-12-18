"""Print only quota fields from the local T3 Code server."""

import json
import math
import os
import sys
from datetime import datetime, timezone
from http.client import HTTPConnection
from pathlib import Path
from time import monotonic
from urllib.parse import urlencode


def read_config():
    from websockets.sync.client import connect

    path = Path(os.environ.get("T3_TOKEN_FILE", "~/.config/t3-limits/token")).expanduser()
    port = int(os.environ.get("T3_PORT", "3773"))
    host = f"localhost:{port}"
    http = HTTPConnection(host, timeout=10)
    try:
        http.request("POST", "/api/auth/websocket-ticket", b"{}", {
            "Authorization": "Bearer " + path.read_text().strip(),
            "Content-Type": "application/json",
        })
        response = http.getresponse()
        if response.status != 200:
            raise RuntimeError
        ticket = json.load(response)["ticket"]
    finally:
        http.close()

    query = urlencode(dict(wsTicket=ticket, orchestrationProtocol=2, clientSurface="cli"))
    with connect(f"ws://{host}/ws?{query}", proxy=None, max_size=16 << 20,
                 open_timeout=10, close_timeout=2) as socket:
        socket.send(json.dumps(dict(_tag="Request", id="1", tag="server.getConfig",
                                    payload={}, headers=[])))
        deadline = monotonic() + 10
        while monotonic() < deadline:
            message = json.loads(socket.recv(timeout=deadline - monotonic()))
            if message["_tag"] == "Ping":
                socket.send(json.dumps({"_tag": "Pong"}))
            elif message.get("requestId") == "1":
                if message["_tag"] == "Exit":
                    return message["exit"]["value"]
                if message["_tag"] == "Chunk":
                    return message["values"][0]
        raise TimeoutError


def timestamp(value):
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo:
                return parsed.astimezone(timezone.utc)
        except ValueError:
            pass
    return None


def report(config, now):
    for provider in config["providers"]:
        limits = provider.get("usageLimits") or {}
        windows = limits.get("windows") or []
        if not windows and not provider.get("enabled"):
            continue
        checked = timestamp(limits.get("checkedAt"))
        yield f"{provider['driver']} checked {checked or 'unknown'}"
        if not windows:
            yield "  unavailable"
        for window in windows:
            used = window.get("usedPercent")
            reset = timestamp(window.get("resetsAt"))
            left = "unknown"
            if reset and reset <= now:
                left = "expired reading"
            elif type(used) in (int, float) and 0 <= used <= 100:
                left = f"{math.floor(100 - used + 0.5)}% left"
            yield f"  {window['id']}  {left}  reset {reset or 'unknown'}"


if __name__ == "__main__":
    try:
        rows = list(report(read_config(), datetime.now(timezone.utc)))
        print("\n".join(rows) or "No provider limits available")
    except ImportError:
        sys.exit("Install websockets 15 or 16 in this Python environment.")
    except Exception:
        sys.exit("Limits unavailable. Check the local T3 server, port and session file.")
