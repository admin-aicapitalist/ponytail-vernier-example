import json
import socket
import threading
import urllib.error
import urllib.request

import pytest

from todo import server


@pytest.fixture
def base():
    server.TODOS.clear()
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
