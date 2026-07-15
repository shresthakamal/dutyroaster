from __future__ import annotations

import calendar
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from dutyroaster.dates import format_english_date, format_nepali_date, weekday_name
from dutyroaster.models import DutyEvent, ShiftType
from dutyroaster.shifts import SHIFT_WINDOWS


@dataclass(frozen=True)
class MonthSchedule:
    year: int
    month: int
    timezone: str
    assignments: dict[int, ShiftType]

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> MonthSchedule:
        year = int(payload["year"])
        month = int(payload["month"])
        timezone = str(payload.get("timezone", "Asia/Kathmandu"))

        if "schedule" in payload:
            assignments = _parse_schedule_payload(payload["schedule"], year, month)
        elif "days" in payload:
            assignments = _parse_days_list(payload["days"], year, month)
        else:
            raise ValueError("Schedule file must include either 'schedule' or 'days'.")

        return cls(year=year, month=month, timezone=timezone, assignments=assignments)

    @classmethod
    def from_file(cls, path: Path) -> MonthSchedule:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return cls.from_dict(payload)

    def build_events(self) -> list[DutyEvent]:
        events: list[DutyEvent] = []
        for day, shift in sorted(self.assignments.items()):
            if not shift.creates_event:
                continue

            duty_date = date_from_parts(self.year, self.month, day)
            window = SHIFT_WINDOWS[shift]
            start, end = window.resolve(duty_date)
            summary = build_event_summary(shift, duty_date)
            events.append(
                DutyEvent(
                    shift=shift,
                    duty_date=duty_date,
                    start=start,
                    end=end,
                    summary=summary,
                )
            )
        return events


def date_from_parts(year: int, month: int, day: int) -> date:
    return date(year, month, day)


def build_event_summary(shift: ShiftType, duty_date: date) -> str:
    if shift is ShiftType.OFF:
        return "[OFF] [No Duty]"

    return (
        f"[{shift.label}]-[{weekday_name(duty_date)}]-"
        f"[{format_nepali_date(duty_date)}]-[{format_english_date(duty_date)}]"
    )


def _parse_schedule_payload(raw: Any, year: int, month: int) -> dict[int, ShiftType]:
    if isinstance(raw, list):
        return _parse_days_list(raw, year, month)

    if not isinstance(raw, dict):
        raise ValueError("'schedule' must be a list or an object keyed by day number.")

    days_in_month = calendar.monthrange(year, month)[1]
    assignments: dict[int, ShiftType] = {}

    for key, value in raw.items():
        day = int(key)
        if day < 1 or day > days_in_month:
            raise ValueError(f"Day {day} is outside {year}-{month:02d} (1-{days_in_month}).")
        assignments[day] = ShiftType.from_input(str(value))

    return assignments


def _parse_days_list(raw: Any, year: int, month: int) -> dict[int, ShiftType]:
    if not isinstance(raw, list):
        raise ValueError("'days' must be a list of shift values in day order.")

    days_in_month = calendar.monthrange(year, month)[1]
    if len(raw) > days_in_month:
        raise ValueError(
            f"Too many entries for {year}-{month:02d}: got {len(raw)}, max {days_in_month}."
        )

    assignments: dict[int, ShiftType] = {}
    for index, value in enumerate(raw, start=1):
        assignments[index] = ShiftType.from_input(str(value))
    return assignments
