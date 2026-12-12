import calendar
import re
from datetime import timedelta

_EVERY_N_DAYS = re.compile(r"every ([1-9][0-9]*) days")


def next_due(due, rule):
    """The due date after `due` for a repeat `rule`: daily, weekly, monthly or 'every N days'.

    A monthly date past the end of a shorter month goes to that month's last day.
    Raises ValueError for any other rule, and for a date past the calendar's end.
    """
    try:
        if rule == "daily":
            return due + timedelta(days=1)
        if rule == "weekly":
            return due + timedelta(days=7)
        if rule == "monthly":
            year = due.year + due.month // 12
            month = due.month % 12 + 1
            day = min(due.day, calendar.monthrange(year, month)[1])
            return due.replace(year=year, month=month, day=day)
        match = isinstance(rule, str) and _EVERY_N_DAYS.fullmatch(rule)
        if match:
            return due + timedelta(days=int(match[1]))
    except OverflowError:
        raise ValueError(f"next due date out of range: {due}, {rule!r}") from None
    raise ValueError(f"unknown repeat rule: {rule!r}")
