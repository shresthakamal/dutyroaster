from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from dutyroaster.models import DutyEvent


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
    return [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART;TZID={tzid}:{format_local_datetime(event.start)}",
        f"DTEND;TZID={tzid}:{format_local_datetime(event.end)}",
        f"SUMMARY:{escape_ics_text(event.summary)}",
        "END:VEVENT",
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
