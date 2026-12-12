from datetime import date

import pytest

from todo.dates import parse_due

TODAY = date(2026, 12, 12)  # a Saturday


@pytest.mark.parametrize("text,want", [
    ("2026-12-31", date(2026, 12, 31)),
    ("today", TODAY),
    ("Tomorrow", date(2026, 12, 13)),
    ("in 3 days", date(2026, 12, 15)),
    ("in 1 day", date(2026, 12, 13)),
    ("friday", date(2026, 12, 18)),
    ("saturday", date(2026, 12, 19)),  # not today
    ("sunday", date(2026, 12, 13)),
])
def test_parse_due(text, want):
    assert parse_due(text, TODAY) == want


@pytest.mark.parametrize("text", ["", "soon", "2026-13-01", "in days", "in -1 days", "in 99999 days", "next friday"])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_due(text, TODAY)
