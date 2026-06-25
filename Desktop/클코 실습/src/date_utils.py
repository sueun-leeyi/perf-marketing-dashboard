from datetime import date, datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))


def parse_yymmdd(value) -> date | None:
    if not value:
        return None
    try:
        s = str(value).strip()
        return datetime.strptime(s, "%y%m%d").date()
    except ValueError:
        return None


def today_kst() -> date:
    return datetime.now(KST).date()


def tomorrow_kst() -> date:
    return today_kst() + timedelta(days=1)
