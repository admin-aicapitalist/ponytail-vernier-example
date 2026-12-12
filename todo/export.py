import re


def _escape(text):
    # Newlines would end the list item, so they become spaces. "-" and "." stay: mid-line they are inert, and dates keep their form.
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", " ".join(text.split()))


def to_markdown(todos):
    lines = []
    for t in todos:
        due = f" (due {_escape(str(t['due']))})" if t.get("due") else ""
        lines.append(f"- [{'x' if t['done'] else ' '}] {_escape(t['title'])}{due}")
    return "\n".join(lines)
