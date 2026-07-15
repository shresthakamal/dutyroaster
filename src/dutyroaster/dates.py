from __future__ import annotations

from datetime import date

from nepali_datetime import date as nepali_date


def format_english_date(value: date) -> str:
    return value.strftime("%d %b %Y")


def format_nepali_date(value: date) -> str:
    bs = nepali_date.from_datetime_date(value)
    return bs.strftime("%d %B %Y")


def weekday_name(value: date) -> str:
    return value.strftime("%A")
