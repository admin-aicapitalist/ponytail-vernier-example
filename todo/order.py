from datetime import date


def next_up(todos, today):
    """Sort todos: open first (overdue, due later, no due date; earlier due, then id), done last."""

    def key(t):
        if t["done"]:
            return (1, 0, date.max, t["id"])
        due = t.get("due")
        if due is None:
            return (0, 2, date.max, t["id"])
        d = date.fromisoformat(due)
        return (0, 0 if d < today else 1, d, t["id"])

    return sorted(todos, key=key)
