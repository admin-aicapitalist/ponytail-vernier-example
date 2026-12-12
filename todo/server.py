import json
import os
import re
import sqlite3
from contextlib import closing, contextmanager
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


@contextmanager
def _db():
    # a connection per call (not shared across threads); commits on success, always closes
    with closing(sqlite3.connect(os.environ.get("TODO_DB", "todo.db"))) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, due TEXT)")
        yield db


def _todo(row):
    t = {"id": row["id"], "title": row["title"], "done": bool(row["done"])}
    if row["due"]:
        t["due"] = row["due"]
    return t


# no due date (NULL) is never overdue; shared by /stats and ?overdue=true
OVERDUE = "done = 0 AND due < ?"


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

    def _title_body(self):
        """Parsed JSON body with a valid "title", else sends 400 and returns None."""
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if not 0 <= n <= 1_000_000:
                raise ValueError
            body = json.loads(self.rfile.read(n))
            title = body["title"]
            if not isinstance(title, str) or not title.strip():
                raise ValueError
            title.encode()  # a lone surrogate (JSON "\ud800") cannot be stored
        except (ValueError, KeyError, TypeError, RecursionError):  # UnicodeEncodeError is a ValueError
            return self._send(400, {"error": "title required"})
        return body

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/stats":
            with _db() as db:
                total, done, overdue = db.execute(
                    f"SELECT COUNT(*), COALESCE(SUM(done), 0), COALESCE(SUM({OVERDUE}), 0) FROM todos",
                    (today().isoformat(),)).fetchone()
            return self._send(200, {"total": total, "done": done, "open": total - done, "overdue": overdue})
        if url.path != "/todos":
            return self._send(404, {"error": "not found"})
        overdue = parse_qs(url.query, keep_blank_values=True).get("overdue", ["false"])[-1]
        if overdue not in ("true", "false"):
            return self._send(400, {"error": "overdue must be true or false"})
        where, args = (f"WHERE {OVERDUE}", (today().isoformat(),)) if overdue == "true" else ("", ())
        with _db() as db:
            todos = [_todo(r) for r in db.execute(f"SELECT * FROM todos {where} ORDER BY id", args)]
        self._send(200, todos)

    def do_POST(self):
        if self.path == "/todos":
            body = self._title_body()
            if not body:
                return
            title = body["title"]
            due = body.get("due")
            if "due" in body:
                try:
                    if not (isinstance(due, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", due)):
                        raise ValueError
                    date.fromisoformat(due)
                except ValueError:
                    return self._send(400, {"error": "due must be an ISO date"})
            with _db() as db:
                cur = db.execute("INSERT INTO todos (title, due) VALUES (?, ?)", (title, due or None))
                todo = _todo(db.execute("SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)).fetchone())
            return self._send(201, todo)
        m = re.fullmatch(r"/todos/([0-9]{1,18})/done", self.path)
        if not m:
            return self._send(404, {"error": "not found"})
        with _db() as db:
            db.execute("UPDATE todos SET done = 1 WHERE id = ?", (int(m[1]),))
            row = db.execute("SELECT * FROM todos WHERE id = ?", (int(m[1]),)).fetchone()
        todo = _todo(row) if row else None
        self._send(200, todo) if todo else self._send(404, {"error": "not found"})

    def do_PATCH(self):
        m = re.fullmatch(r"/todos/([0-9]{1,18})", self.path)
        if not m:
            return self._send(404, {"error": "not found"})
        body = self._title_body()
        if not body:
            return
        with _db() as db:
            db.execute("UPDATE todos SET title = ? WHERE id = ?", (body["title"], int(m[1])))
            row = db.execute("SELECT * FROM todos WHERE id = ?", (int(m[1]),)).fetchone()
        self._send(200, _todo(row)) if row else self._send(404, {"error": "not found"})

    def do_DELETE(self):
        m = re.fullmatch(r"/todos/([0-9]{1,18})", self.path)
        if m:
            with _db() as db:
                deleted = db.execute("DELETE FROM todos WHERE id = ?", (int(m[1]),)).rowcount
        self._send(204) if m and deleted else self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def make_server(port=8000):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
