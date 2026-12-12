import re
from datetime import date, timedelta

_DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def parse_due(text: str, today: date) -> date:
    """Parse a due date written in words. `today` is passed in, never read from the clock."""
    t = text.strip().lower()
    if t == "today":
        return today
    if t == "tomorrow":
        return today + timedelta(days=1)
    if m := re.fullmatch(r"in (\d{1,4}) days?", t):
        return today + timedelta(days=int(m[1]))
    if t in _DAYS:
        # next one, never today: a 7-day jump when today is that weekday
        return today + timedelta(days=(_DAYS.index(t) - today.weekday() - 1) % 7 + 1)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", t):
        return date.fromisoformat(t)
    raise ValueError(f"cannot parse due date: {text!r}")
