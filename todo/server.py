import json
import re
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
from urllib.parse import parse_qs, urlsplit

TODOS = {}
_lock = Lock()
_next_id = 1


def today():
    return date.today()  # a function so tests can pin the date


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body=None):
        data = b"" if body is None else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/todos":
            return self._send(404, {"error": "not found"})
        with _lock:
            todos = list(TODOS.values())
        overdue = parse_qs(url.query, keep_blank_values=True).get("overdue", ["false"])[-1]
        if overdue not in ("true", "false"):
            return self._send(400, {"error": "overdue must be true or false"})
        if overdue == "true":
            now = today().isoformat()
            todos = [t for t in todos if not t["done"] and t.get("due", now) < now]
        self._send(200, todos)

    def do_POST(self):
        global _next_id
        if self.path == "/todos":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if not 0 <= n <= 1_000_000:
                    raise ValueError
                body = json.loads(self.rfile.read(n))
                title = body["title"]
            except (ValueError, KeyError, TypeError, RecursionError):
                return self._send(400, {"error": "title required"})
            if not isinstance(title, str) or not title.strip():
                return self._send(400, {"error": "title required"})
            due = body.get("due")
            if "due" in body:
                try:
                    if not (isinstance(due, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", due)):
                        raise ValueError
                    date.fromisoformat(due)
                except ValueError:
                    return self._send(400, {"error": "due must be an ISO date"})
            with _lock:
                todo = {"id": _next_id, "title": title, "done": False}
                if due:
                    todo["due"] = due
                TODOS[_next_id] = todo
                _next_id += 1
            return self._send(201, todo)
        m = re.fullmatch(r"/todos/([0-9]{1,18})/done", self.path)
        if not m:
            return self._send(404, {"error": "not found"})
        with _lock:
            todo = TODOS.get(int(m[1]))
            if todo:
                todo["done"] = True
        self._send(200, todo) if todo else self._send(404, {"error": "not found"})

    def do_DELETE(self):
        m = re.fullmatch(r"/todos/([0-9]{1,18})", self.path)
        with _lock:
            todo = TODOS.pop(int(m[1]), None) if m else None
        self._send(204) if todo else self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def make_server(port=8000):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
