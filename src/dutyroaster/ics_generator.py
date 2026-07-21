from __future__ import annotations

from datetime import datetime, time, timedelta, timezone
from uuid import uuid4

from dutyroaster.models import DutyEvent

EVENING_REMINDER_TIME = time(21, 0)


def generate_ics(events: list[DutyEvent], calendar_name: str, tzid: str) -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//DutyRoaster//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{escape_ics_text(calendar_name)}",
        _timezone_block(tzid),
    ]

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for event in events:
        lines.extend(_event_block(event, tzid, stamp))

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def _timezone_block(tzid: str) -> str:
    if tzid != "Asia/Kathmandu":
        return "\r\n".join(
            [
                "BEGIN:VTIMEZONE",
                f"TZID:{tzid}",
                "END:VTIMEZONE",
            ]
        )

    return "\r\n".join(
        [
            "BEGIN:VTIMEZONE",
            "TZID:Asia/Kathmandu",
            "X-LIC-LOCATION:Asia/Kathmandu",
            "BEGIN:STANDARD",
            "TZOFFSETFROM:+0545",
            "TZOFFSETTO:+0545",
            "TZNAME:NPT",
            "DTSTART:19700101T000000",
            "END:STANDARD",
            "END:VTIMEZONE",
        ]
    )


def _event_block(event: DutyEvent, tzid: str, stamp: str) -> list[str]:
    uid = f"{event.duty_date.isoformat()}-{event.shift.value}-{uuid4()}@dutyroaster"
    lines = [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART;TZID={tzid}:{format_local_datetime(event.start)}",
        f"DTEND;TZID={tzid}:{format_local_datetime(event.end)}",
        f"SUMMARY:{escape_ics_text(event.summary)}",
    ]
    lines.extend(_alarm_blocks(event))
    lines.append("END:VEVENT")
    return lines


def _evening_before_reminder(event: DutyEvent) -> datetime:
    previous_day = event.duty_date - timedelta(days=1)
    return datetime.combine(previous_day, EVENING_REMINDER_TIME)


def _format_relative_trigger(before: datetime, event_start: datetime) -> str:
    delta = event_start - before
    total_minutes = int(delta.total_seconds()) // 60
    hours, minutes = divmod(total_minutes, 60)
    parts: list[str] = []
    if hours:
        parts.append(f"{hours}H")
    if minutes:
        parts.append(f"{minutes}M")
    if not parts:
        parts.append("0M")
    return "-PT" + "".join(parts)


def _alarm_blocks(event: DutyEvent) -> list[str]:
    evening_description = escape_ics_text(
        f"Reminder: [TOMORROW'S DUTY] {event.summary}"
    )
    hour_before_description = escape_ics_text(f"Reminder: {event.summary}")
    evening_before = _evening_before_reminder(event)
    evening_trigger = _format_relative_trigger(evening_before, event.start)
    return [
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"TRIGGER:{evening_trigger}",
        f"DESCRIPTION:{evening_description}",
        "END:VALARM",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        "TRIGGER:-PT1H",
        f"DESCRIPTION:{hour_before_description}",
        "END:VALARM",
    ]


def format_local_datetime(value: datetime) -> str:
    return value.strftime("%Y%m%dT%H%M%S")


def escape_ics_text(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )
