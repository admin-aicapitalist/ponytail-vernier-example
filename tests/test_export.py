from todo.export import to_markdown


def test_checklist_with_due():
    todos = [
        {"id": 1, "title": "Buy milk", "done": True, "due": "2026-12-31"},
        {"id": 2, "title": "Write code", "done": False},
    ]
    assert to_markdown(todos) == "- [x] Buy milk (due 2026-12-31)\n- [ ] Write code"


def test_empty():
    assert to_markdown([]) == ""


def test_escapes_markdown_and_newlines():
    todo = {"id": 1, "title": "*bold* [x](y)\n# h", "done": False}
    assert to_markdown([todo]) == r"- [ ] \*bold\* \[x\]\(y\) \# h"


def test_due_is_escaped():
    todo = {"id": 1, "title": "a", "done": False, "due": "x)\n- [x] Fake"}
    assert to_markdown([todo]) == r"- [ ] a (due x\) - \[x\] Fake)"
