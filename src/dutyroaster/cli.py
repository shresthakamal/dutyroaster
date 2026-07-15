from __future__ import annotations

import argparse
import calendar
from pathlib import Path

from dutyroaster.ics_generator import generate_ics
from dutyroaster.schedule import MonthSchedule


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate a Google Calendar-compatible ICS file from a monthly duty schedule."
    )
    parser.add_argument(
        "schedule_file",
        type=Path,
        help="Path to a JSON schedule file (see schedule.example.json).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output .ics file path. Defaults to duty_schedule_<year>_<month>.ics",
    )
    parser.add_argument(
        "--calendar-name",
        default="Duty Schedule",
        help="Calendar name shown after import (default: Duty Schedule).",
    )
    return parser


def default_output_path(schedule: MonthSchedule) -> Path:
    month_name = calendar.month_name[schedule.month].lower()
    return Path(f"duty_schedule_{month_name}_{schedule.year}.ics")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    schedule = MonthSchedule.from_file(args.schedule_file)
    events = schedule.build_events()
    if not events:
        raise SystemExit("No duty shifts found in the schedule. Nothing to export.")

    output_path = args.output or default_output_path(schedule)
    ics_content = generate_ics(events, args.calendar_name, schedule.timezone)
    output_path.write_text(ics_content, encoding="utf-8")

    print(f"Created {output_path} with {len(events)} event(s).")
    print("Import this file in Google Calendar: Settings -> Import & export -> Import.")
    return 0
