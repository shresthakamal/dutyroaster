from __future__ import annotations

from datetime import time

from dutyroaster.models import ShiftType, ShiftWindow

SHIFT_WINDOWS: dict[ShiftType, ShiftWindow] = {
    ShiftType.MORNING: ShiftWindow(start=time(8, 0), end=time(15, 0)),
    ShiftType.EVENING: ShiftWindow(start=time(13, 0), end=time(20, 0)),
    ShiftType.NIGHT: ShiftWindow(start=time(20, 0), end=time(8, 0), spans_next_day=True),
    ShiftType.OFF: ShiftWindow(start=time(8, 0), end=time(9, 0)),
}
