import pytest
from todo.ics import to_ics


def unfold(s):
    return s.replace("\r\n ", "").split("\r\n")


def test_basic_todo():
    out = to_ics([{"id": 1, "title": "Buy milk", "done": False, "due": "2026-12-24"},
                  {"id": 2, "title": "Pay rent", "done": True}])
    assert out.startswith("BEGIN:VCALENDAR\r\n") and out.endswith("END:VCALENDAR\r\n")
    assert "\n" not in out.replace("\r\n", "")
    lines = unfold(out)
    assert lines.count("BEGIN:VTODO") == 2
    assert "UID:1" in lines and "SUMMARY:Buy milk" in lines
    assert "DUE;VALUE=DATE:20261224" in lines
    assert lines.count("STATUS:COMPLETED") == 1
    assert sum(l.startswith("DUE") for l in lines) == 1


def test_escape():
    lines = unfold(to_ics([{"id": 1, "title": "a,b;c\\d\ne", "done": False}]))
    assert "SUMMARY:a\\,b\\;c\\\\d\\ne" in lines


def test_fold_at_75_octets():
    out = to_ics([{"id": 1, "title": "é" * 100, "done": False}])
    assert all(len(l.encode()) <= 75 for l in out.split("\r\n"))
    assert "SUMMARY:" + "é" * 100 in unfold(out)


def test_bad_due_raises():
    with pytest.raises(ValueError):
        to_ics([{"id": 1, "title": "x", "done": False, "due": "2026-12-24T10:00:00"}])


def test_empty_list_gives_empty_string():
    assert to_ics([]) == ""
