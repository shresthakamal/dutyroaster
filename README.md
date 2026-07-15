# Duty Roaster

Generate Google Calendar-compatible `.ics` files from a monthly duty schedule. Define your shifts in a simple JSON file, run one command, and import the calendar into Google Calendar.

## Features

- Supports **Morning**, **Evening**, **Night**, **OFF**, and **IGNR** shift types
- Automatic **Nepali (Bikram Sambat)** and **English (Gregorian)** dates in event titles
- Partial month schedules supported (you do not need an entry for every day)
- Nepal timezone (`Asia/Kathmandu`) by default
- Import-ready `.ics` output for Google Calendar

## Requirements

- Python 3.12+
- [Poetry](https://python-poetry.org/) (recommended) or `pip`

## Installation

### Using Poetry (recommended)

```bash
git clone <repository-url>
cd dutyroaster
poetry install
```

### Using pip

```bash
cd dutyroaster
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

## Quick Start

1. Copy the example schedule and edit it with your duties:

```bash
cp schedule.example.json my_schedule.json
```

2. Generate the calendar file:

```bash
python main.py my_schedule.json
```

3. Import into Google Calendar:
   - Open [Google Calendar](https://calendar.google.com)
   - Go to **Settings** → **Import & export** → **Import**
   - Select the generated `.ics` file

## Schedule File Format

Create a JSON file with the month, year, timezone, and your duty assignments.

### Option 1: `days` list (recommended)

Each item in the list maps to a day of the month in order (day 1, day 2, day 3, …). You can provide fewer entries than days in the month if your roster only covers part of the month.

```json
{
  "year": 2026,
  "month": 7,
  "timezone": "Asia/Kathmandu",
  "days": [
    "M",
    "E",
    "N",
    "OFF",
    "M",
    "E"
  ]
}
```

The example above creates events for **July 1–6** only.

### Option 2: `schedule` object

Assign shifts to specific day numbers. Useful when you only need a few scattered days.

```json
{
  "year": 2026,
  "month": 7,
  "timezone": "Asia/Kathmandu",
  "schedule": {
    "1": "M",
    "5": "E",
    "12": "N",
    "20": "OFF"
  }
}
```

### Fields

| Field      | Required | Description                                      |
|------------|----------|--------------------------------------------------|
| `year`     | Yes      | Four-digit year (e.g. `2026`)                    |
| `month`    | Yes      | Month number (`1`–`12`)                          |
| `timezone` | No       | IANA timezone. Defaults to `Asia/Kathmandu`      |
| `days`     | Yes*     | Ordered list of shift codes, one per day         |
| `schedule` | Yes*     | Object mapping day numbers to shift codes          |

\* Provide either `days` or `schedule`, not both.

## Shift Codes

All shift values are **case-insensitive**.

| Code    | Aliases              | Creates event? | Description                          |
|---------|----------------------|----------------|--------------------------------------|
| `M`     | `morning`            | Yes            | Morning duty                         |
| `E`     | `evening`            | Yes            | Evening duty                         |
| `N`     | `night`              | Yes            | Night duty (spans into next day)     |
| `OFF`   | `off`, `-`           | Yes            | Day off — creates a "No Duty" marker |
| `IGNR`  | `ignr`, `ignore`     | No             | Skip this day entirely               |

## Shift Timings

All times use the timezone from your schedule file (default: `Asia/Kathmandu`).

| Shift   | Start  | End    | Notes                    |
|---------|--------|--------|--------------------------|
| Morning | 8:00 AM  | 3:00 PM  | Same day               |
| Evening | 1:00 PM  | 8:00 PM  | Same day               |
| Night   | 8:00 PM  | 8:00 AM  | Ends the following day |
| OFF     | 8:00 AM  | 9:00 AM  | Marker event           |

## Event Titles

### Duty shifts (Morning, Evening, Night)

```
[Evening]-[Wednesday]-[31 Asar 2083]-[15 Jul 2026]
```

Format: `[Shift]-[Day]-[Nepali date]-[English date]`

### OFF days

```
[OFF] [No Duty]
```

## CLI Usage

```bash
python main.py <schedule_file> [options]
```

### Options

| Option              | Description                                              |
|---------------------|----------------------------------------------------------|
| `-o`, `--output`    | Output file path. Default: `duty_schedule_<month>_<year>.ics` |
| `--calendar-name`   | Calendar name shown after import. Default: `Duty Schedule` |

### Examples

Generate with default output filename:

```bash
python main.py my_schedule.json
```

Specify output file and calendar name:

```bash
python main.py my_schedule.json -o my_duty.ics --calendar-name "My Duty Roster"
```

Using the installed script entry point (after `poetry install` or `pip install -e .`):

```bash
dutyroaster my_schedule.json -o my_duty.ics
```

## Example Output

Running:

```bash
python main.py schedule.example.json
```

Produces `duty_schedule_july_2026.ics` with events like:

| Day   | Shift   | Title                                                       | Time              |
|-------|---------|-------------------------------------------------------------|-------------------|
| Jul 1 | Morning | `[Morning]-[Wednesday]-[17 Asar 2083]-[01 Jul 2026]`       | 8:00 AM – 3:00 PM |
| Jul 2 | Evening | `[Evening]-[Thursday]-[18 Asar 2083]-[02 Jul 2026]`        | 1:00 PM – 8:00 PM |
| Jul 3 | Night   | `[Night]-[Friday]-[19 Asar 2083]-[03 Jul 2026]`            | 8:00 PM – 8:00 AM |
| Jul 4 | OFF     | `[OFF] [No Duty]`                                           | 8:00 AM – 9:00 AM |

## Running Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Project Structure

```
dutyroaster/
├── main.py                  # CLI entry point
├── schedule.example.json    # Example schedule file
├── pyproject.toml           # Project config and dependencies
├── src/dutyroaster/
│   ├── cli.py               # Command-line interface
│   ├── dates.py             # English and Nepali date formatting
│   ├── ics_generator.py     # ICS file generation
│   ├── models.py            # Shift types and data models
│   ├── schedule.py          # Schedule parsing and event building
│   └── shifts.py            # Shift time windows
└── tests/
    └── test_generator.py    # Unit tests
```

## Troubleshooting

**`Unknown shift` error**  
Check that every value in your schedule is a valid shift code (`M`, `E`, `N`, `OFF`, `IGNR`).

**`Too many entries for YYYY-MM` error**  
The `days` list has more items than days in the given month. Remove extra entries.

**`No duty shifts found in the schedule`**  
Every day is marked `IGNR`, or the schedule is empty. Add at least one non-`IGNR` entry.

**Events show wrong times in Google Calendar**  
Ensure `timezone` is set to `Asia/Kathmandu` (or your local IANA timezone).
