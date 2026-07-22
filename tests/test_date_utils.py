from datetime import date

from meetiq.date_utils import parse_relative_date


def test_parse_tomorrow():
    assert parse_relative_date("tomorrow", date(2026, 7, 22)) == date(2026, 7, 23)


def test_parse_next_friday():
    assert parse_relative_date("next Friday", date(2026, 7, 22)) == date(2026, 7, 31)


def test_parse_iso_date():
    assert parse_relative_date("2026-08-15", date(2026, 7, 22)) == date(2026, 8, 15)
