from datetime import date
from src.date_utils import parse_yymmdd, today_kst, tomorrow_kst


def test_parse_yymmdd_normal():
    assert parse_yymmdd("260625") == date(2026, 6, 25)


def test_parse_yymmdd_with_spaces():
    assert parse_yymmdd("  260625  ") == date(2026, 6, 25)


def test_parse_yymmdd_invalid_returns_none():
    assert parse_yymmdd("") is None
    assert parse_yymmdd(None) is None
    assert parse_yymmdd("abcdef") is None


def test_today_kst_returns_date():
    result = today_kst()
    assert isinstance(result, date)


def test_tomorrow_kst_is_one_day_after_today():
    assert tomorrow_kst() == today_kst().__class__(
        today_kst().year, today_kst().month, today_kst().day
    ).__class__.fromordinal(today_kst().toordinal() + 1)
