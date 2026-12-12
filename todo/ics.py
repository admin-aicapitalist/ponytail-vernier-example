import re
from datetime import date, datetime, timezone


def _escape(text):
    # Newlines would end the property, so they become the escaped \n.
    return re.sub(r"([\\,;])", r"\\\1", text.replace("\r\n", "\n").replace("\r", "\n")).replace("\n", "\\n")


def _fold(line):
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode())
        if size + n > 75:  # continuation lines start with a space, which counts too
            out.append(cur)
            cur, size = " ", 1
        cur += ch
        size += n
    return out + [cur]


def to_ics(todos):
    if not todos:  # RFC 5545 needs at least one component in a VCALENDAR
        return ""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//todo//ics export//EN"]
    for t in todos:
        lines += ["BEGIN:VTODO", f"UID:{_escape(str(t['id']))}", f"DTSTAMP:{stamp}", f"SUMMARY:{_escape(t['title'])}"]
        if t.get("due"):
            lines.append(f"DUE;VALUE=DATE:{date.fromisoformat(str(t['due'])).strftime('%Y%m%d')}")
        if t["done"]:
            lines.append("STATUS:COMPLETED")
        lines.append("END:VTODO")
    lines.append("END:VCALENDAR")
    return "".join(f"{part}\r\n" for line in lines for part in _fold(line))
