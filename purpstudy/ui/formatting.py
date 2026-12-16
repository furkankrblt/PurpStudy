from datetime import date, timedelta

from PySide6.QtCore import QLocale

from purpstudy.i18n import tr


def number(value: float) -> str:
    return QLocale().toString(int(round(value)))


def initial(text: str) -> str:
    return QLocale().toUpper(text[:1]) if text else ""


def relative_date(day: date, today: date) -> str:
    if day == today:
        return tr("dates.today")
    if day == today - timedelta(days=1):
        return tr("dates.yesterday")
    month = tr("dates.months")[day.month - 1]
    if day.year == today.year:
        return tr("dates.day_month", day=day.day, month=month)
    return tr("dates.day_month_year", day=day.day, month=month, year=day.year)


def greeting(hour: int) -> str:
    if 5 <= hour < 12:
        return tr("greetings.morning")
    if 12 <= hour < 18:
        return tr("greetings.day")
    if 18 <= hour < 23:
        return tr("greetings.evening")
    return tr("greetings.night")


def daily_quote(day: date) -> str:
    quotes = tr("quotes")
    return quotes[day.toordinal() % len(quotes)]


def percent(ratio: float) -> str:
    return tr("statistics.percent", value=int(round(ratio * 100)))
