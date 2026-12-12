from datetime import date

import pytest

from todo.repeat import next_due


def test_daily_and_weekly():
    assert next_due(date(2026, 3, 5), "daily") == date(2026, 3, 6)
    assert next_due(date(2026, 3, 5), "weekly") == date(2026, 3, 12)


def test_every_n_days():
    assert next_due(date(2026, 3, 5), "every 3 days") == date(2026, 3, 8)


def test_monthly_keeps_the_day():
    assert next_due(date(2026, 1, 15), "monthly") == date(2026, 2, 15)


def test_monthly_rolls_over_the_year():
    assert next_due(date(2026, 12, 15), "monthly") == date(2027, 1, 15)


def test_monthly_on_31st_goes_to_last_day_of_shorter_month():
    assert next_due(date(2026, 1, 31), "monthly") == date(2026, 2, 28)
    assert next_due(date(2028, 1, 31), "monthly") == date(2028, 2, 29)
    assert next_due(date(2026, 3, 31), "monthly") == date(2026, 4, 30)


def test_monthly_from_shortened_day_stays_on_that_day():
    assert next_due(date(2026, 2, 28), "monthly") == date(2026, 3, 28)


@pytest.mark.parametrize(
    "rule",
    ["", "fortnightly", "Daily", "every 0 days", "every 007 days", "every -1 days", "every 2 weeks", "every 2 day",
     "every 99999999999 days", None, 3],
)
def test_bad_rule_raises(rule):
    with pytest.raises(ValueError):
        next_due(date(2026, 3, 5), rule)


def test_date_past_calendar_end_raises():
    with pytest.raises(ValueError):
        next_due(date(9999, 12, 31), "daily")
