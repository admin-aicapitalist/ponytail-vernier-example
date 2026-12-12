import contextlib
import json
import socket
import threading
import urllib.error
import urllib.request

import pytest

from todo import server


@pytest.fixture
def base(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_DB", str(tmp_path / "t.db"))
    with serve() as url:
        yield url


@contextlib.contextmanager
def serve():
    srv = server.make_server(0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()
    srv.server_close()


def call(method, url, body=None):
    data = body if isinstance(body, bytes) else None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return r.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        return e.code, None


def test_create_and_list(base):
    code, todo = call("POST", base + "/todos", {"title": "a"})
    assert code == 201 and todo["done"] is False and "id" in todo
    assert call("GET", base + "/todos") == (200, [todo])


@pytest.mark.parametrize("body", [{}, {"title": ""}, {"title": "  "}, {"title": 5}, []])
def test_bad_title(base, body):
    assert call("POST", base + "/todos", body)[0] == 400


def test_done(base):
    _, todo = call("POST", base + "/todos", {"title": "a"})
    code, done = call("POST", f"{base}/todos/{todo['id']}/done")
    assert code == 200 and done["done"] is True
    assert call("GET", base + "/todos")[1][0]["done"] is True


def test_delete(base):
    _, todo = call("POST", base + "/todos", {"title": "a"})
    assert call("DELETE", f"{base}/todos/{todo['id']}")[0] == 204
    assert call("GET", base + "/todos") == (200, [])


def test_unknown_id(base):
    assert call("POST", base + "/todos/99/done")[0] == 404
    assert call("DELETE", base + "/todos/99")[0] == 404


@pytest.mark.parametrize("body", [b"not json", b""])
def test_bad_json(base, body):
    assert call("POST", base + "/todos", body)[0] == 400


def test_unknown_route_and_huge_id(base):
    assert call("GET", base + "/nope")[0] == 404
    assert call("DELETE", f"{base}/todos/{'9' * 5000}")[0] == 404
    assert call("POST", f"{base}/todos/{'9' * 5000}/done")[0] == 404


def test_negative_content_length_and_deep_json(base):
    port = int(base.rsplit(":", 1)[1])
    for n in (-1, 99999999999):
        with socket.create_connection(("127.0.0.1", port), timeout=5) as c:
            c.sendall(b"POST /todos HTTP/1.0\r\nContent-Length: %d\r\n\r\n" % n)
            assert c.recv(100).startswith(b"HTTP/1.0 400")
    assert call("POST", base + "/todos", b"[" * 100000)[0] == 400


def test_due_date(base):
    code, todo = call("POST", base + "/todos", {"title": "a", "due": "2026-12-31"})
    assert code == 201 and todo["due"] == "2026-12-31"


@pytest.mark.parametrize("due", ["tomorrow", "2026-13-01", "2026-02-30", "20261231", 5, None, ""])
def test_bad_due(base, due):
    assert call("POST", base + "/todos", {"title": "a", "due": due})[0] == 400


def test_overdue_filter(base, monkeypatch):
    from datetime import date

    monkeypatch.setattr(server, "today", lambda: date(2026, 6, 15))
    ids = {}
    for name, due in [("past", "2026-06-14"), ("today", "2026-06-15"), ("none", None)]:
        body = {"title": name} if due is None else {"title": name, "due": due}
        ids[name] = call("POST", base + "/todos", body)[1]["id"]
    done = call("POST", base + "/todos", {"title": "done", "due": "2026-01-01"})[1]["id"]
    call("POST", base + f"/todos/{done}/done")
    code, got = call("GET", base + "/todos?overdue=true")
    assert code == 200 and [t["id"] for t in got] == [ids["past"]]
    assert len(call("GET", base + "/todos")[1]) == 4


@pytest.mark.parametrize("v", ["True", "1", "yes", ""])
def test_bad_overdue(base, v):
    assert call("GET", base + f"/todos?overdue={v}")[0] == 400


def test_todos_survive_restart(base):
    _, todo = call("POST", base + "/todos", {"title": "a", "due": "2026-12-31"})
    with serve() as again:
        assert call("GET", again + "/todos") == (200, [todo])


def test_lone_surrogate_title_rejected(base):
    assert call("POST", base + "/todos", b'{"title": "a\\ud800"}')[0] == 400


def test_edit_title(base):
    _, todo = call("POST", base + "/todos", {"title": "a", "due": "2026-12-31"})
    code, edited = call("PATCH", f"{base}/todos/{todo['id']}", {"title": "b"})
    assert (code, edited) == (200, {**todo, "title": "b"})
    assert call("GET", base + "/todos") == (200, [edited])


def test_edit_title_errors(base):
    _, todo = call("POST", base + "/todos", {"title": "a"})
    assert call("PATCH", base + "/todos/99", {"title": "b"})[0] == 404
    assert call("PATCH", base + "/todos/99", {})[0] == 400  # a bad body is 400 even for an unknown id
    for body in [{}, {"title": ""}, {"title": " "}, {"title": 5}, [], b"nope", b'{"title": "\\ud800"}']:
        assert call("PATCH", f"{base}/todos/{todo['id']}", body)[0] == 400
    assert call("GET", base + "/todos")[1][0]["title"] == "a"


def test_stats(base, monkeypatch):
    from datetime import date

    monkeypatch.setattr(server, "today", lambda: date(2026, 6, 15))
    assert call("GET", base + "/stats") == (200, {"total": 0, "done": 0, "open": 0, "overdue": 0})
    for due in ["2026-06-14", "2026-06-15", None]:
        call("POST", base + "/todos", {"title": "a", **({"due": due} if due else {})})
    done = call("POST", base + "/todos", {"title": "d", "due": "2026-01-01"})[1]["id"]
    call("POST", base + f"/todos/{done}/done")
    assert call("GET", base + "/stats") == (200, {"total": 4, "done": 1, "open": 3, "overdue": 1})
