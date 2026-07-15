from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from enum import Enum


class ShiftType(str, Enum):
    MORNING = "morning"
    EVENING = "evening"
    NIGHT = "night"
    OFF = "off"
    IGNORE = "ignore"

    @classmethod
    def from_input(cls, value: str) -> ShiftType:
        normalized = value.strip().lower()
        aliases = {
            "m": cls.MORNING,
            "morning": cls.MORNING,
            "e": cls.EVENING,
            "evening": cls.EVENING,
            "n": cls.NIGHT,
            "night": cls.NIGHT,
            "off": cls.OFF,
            "-": cls.OFF,
            "ignr": cls.IGNORE,
            "ignore": cls.IGNORE,
            "": cls.OFF,
        }
        if normalized not in aliases:
            valid = ", ".join(
                sorted({"morning", "evening", "night", "off", "ignr", "m", "e", "n", "-"})
            )
            raise ValueError(f"Unknown shift '{value}'. Use one of: {valid}")
        return aliases[normalized]

    @property
    def creates_event(self) -> bool:
        return self is not ShiftType.IGNORE

    @property
    def label(self) -> str:
        return {
            ShiftType.MORNING: "Morning",
            ShiftType.EVENING: "Evening",
            ShiftType.NIGHT: "Night",
            ShiftType.OFF: "Off",
            ShiftType.IGNORE: "Ignore",
        }[self]


@dataclass(frozen=True)
class ShiftWindow:
    start: time
    end: time
    spans_next_day: bool = False

    def resolve(self, duty_date: date) -> tuple[datetime, datetime]:
        start_dt = datetime.combine(duty_date, self.start)
        end_day = duty_date + timedelta(days=1) if self.spans_next_day else duty_date
        end_dt = datetime.combine(end_day, self.end)
        return start_dt, end_dt


@dataclass(frozen=True)
class DutyEvent:
    shift: ShiftType
    duty_date: date
    start: datetime
    end: datetime
    summary: str
