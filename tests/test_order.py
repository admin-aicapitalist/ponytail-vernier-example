from datetime import date

from todo.order import next_up

TODAY = date(2026, 6, 15)


def ids(todos):
    return [t["id"] for t in next_up(todos, TODAY)]


def t(id, due=None, done=False):
    d = {"id": id, "title": f"t{id}", "done": done}
    if due:
        d["due"] = due
    return d


def test_groups_and_order():
    todos = [
        t(1),
        t(2, "2026-06-20"),
        t(3, "2026-06-10"),
        t(4, "2026-06-15"),
        t(5, "2026-06-01"),
        t(6, "2026-06-01", done=True),
    ]
    # overdue (earlier first), due today/later, no due, done
    assert ids(todos) == [5, 3, 4, 2, 1, 6]


def test_ties_by_id_and_done_by_id():
    todos = [t(3, "2026-06-20"), t(2, "2026-06-20"), t(9, done=True), t(8, "2026-01-01", done=True)]
    assert ids(todos) == [2, 3, 8, 9]


def test_empty_and_input_untouched():
    assert next_up([], TODAY) == []
    todos = [t(2), t(1)]
    next_up(todos, TODAY)
    assert [x["id"] for x in todos] == [2, 1]
