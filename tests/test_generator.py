import unittest
from datetime import date

from dutyroaster.ics_generator import generate_ics
from dutyroaster.models import ShiftType
from dutyroaster.schedule import MonthSchedule, build_event_summary


class GeneratorTests(unittest.TestCase):
    def test_build_event_summary_includes_shift_day_and_dates(self):
        duty_date = date(2026, 7, 15)
        summary = build_event_summary(ShiftType.MORNING, duty_date)

        self.assertEqual(
            summary,
            "[Morning]-[Wednesday]-[31 Asar 2083]-[15 Jul 2026]",
        )

    def test_off_event_summary_and_timing(self):
        duty_date = date(2026, 7, 4)
        summary = build_event_summary(ShiftType.OFF, duty_date)

        self.assertEqual(summary, "[OFF] [No Duty]")

        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["off"],
            }
        )
        event = schedule.build_events()[0]

        self.assertIs(event.shift, ShiftType.OFF)
        self.assertEqual(event.start.hour, 8)
        self.assertEqual(event.end.hour, 9)

    def test_month_schedule_from_days_list(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["morning", "off"] + ["evening"] * 29,
            }
        )
        events = schedule.build_events()

        self.assertEqual(len(events), 31)
        self.assertIs(events[0].shift, ShiftType.MORNING)
        self.assertEqual(events[0].start.hour, 8)
        self.assertEqual(events[0].end.hour, 15)
        self.assertIs(events[1].shift, ShiftType.OFF)

    def test_night_shift_spans_next_day(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["night"] + ["off"] * 30,
            }
        )
        event = schedule.build_events()[0]

        self.assertEqual(event.start.day, 1)
        self.assertEqual(event.end.day, 2)
        self.assertEqual(event.start.hour, 20)
        self.assertEqual(event.end.hour, 8)

    def test_partial_days_list_is_allowed(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["M", "E"],
            }
        )
        events = schedule.build_events()

        self.assertEqual(len(events), 2)
        self.assertIs(events[0].shift, ShiftType.MORNING)
        self.assertIs(events[1].shift, ShiftType.EVENING)
        self.assertEqual(events[0].duty_date.day, 1)
        self.assertEqual(events[1].duty_date.day, 2)

    def test_ignr_skips_event_creation(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["M", "IGNR", "E"],
            }
        )
        events = schedule.build_events()

        self.assertEqual(len(events), 2)
        self.assertEqual(events[0].duty_date.day, 1)
        self.assertEqual(events[1].duty_date.day, 3)

    def test_generate_ics_contains_event_block(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["morning"] + ["off"] * 30,
            }
        )
        events = schedule.build_events()
        ics = generate_ics(events, "Duty Schedule", "Asia/Kathmandu")

        self.assertIn("BEGIN:VCALENDAR", ics)
        self.assertIn("BEGIN:VEVENT", ics)
        self.assertIn(
            "SUMMARY:[Morning]-[Wednesday]-[17 Asar 2083]-[01 Jul 2026]",
            ics,
        )
        self.assertIn("SUMMARY:[OFF] [No Duty]", ics)
        self.assertIn("DTSTART;TZID=Asia/Kathmandu:20260701T080000", ics)
        self.assertIn("DTEND;TZID=Asia/Kathmandu:20260701T150000", ics)

    def test_generate_ics_includes_duty_reminders(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["morning", "off"],
            }
        )
        events = schedule.build_events()
        ics = generate_ics(events, "Duty Schedule", "Asia/Kathmandu")

        self.assertIn("BEGIN:VALARM", ics)
        self.assertIn("TRIGGER:-PT11H", ics)
        self.assertIn(
            "DESCRIPTION:Reminder: [TOMORROW'S DUTY] [Morning]-[Wednesday]-[17 Asar 2083]-[01 Jul 2026]",
            ics,
        )
        self.assertIn("TRIGGER:-PT1H", ics)

        off_block_start = ics.index("SUMMARY:[OFF] [No Duty]")
        off_block = ics[off_block_start : ics.index("END:VEVENT", off_block_start)]
        self.assertIn("BEGIN:VALARM", off_block)
        self.assertIn(
            "DESCRIPTION:Reminder: [TOMORROW'S DUTY] [OFF] [No Duty]",
            off_block,
        )
        self.assertIn("TRIGGER:-PT11H", off_block)
        self.assertIn("TRIGGER:-PT1H", off_block)

    def test_night_shift_evening_reminder_is_day_before_duty(self):
        schedule = MonthSchedule.from_dict(
            {
                "year": 2026,
                "month": 7,
                "days": ["night"],
            }
        )
        events = schedule.build_events()
        ics = generate_ics(events, "Duty Schedule", "Asia/Kathmandu")

        self.assertIn("TRIGGER:-PT23H", ics)


if __name__ == "__main__":
    unittest.main()
