"""Find availability in exported iCalendar (.ics) files."""

from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Optional, Union

import recurring_ical_events
from icalendar import Calendar
from icalendar.cal import Component

AVAILABILITY_SEARCH_DAYS = 365
AVAILABILITY_START = time(7)
AVAILABILITY_END = time(23)


def _as_utc(value: Union[date, datetime]) -> datetime:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    return datetime.combine(value, time.min, tzinfo=timezone.utc)


def _event_start_time(event: Component) -> datetime:
    start_property = event.get("DTSTART")
    if start_property is None:
        return datetime.max.replace(tzinfo=timezone.utc)

    return _as_utc(start_property.dt)


def _event_end_time(event: Component) -> datetime:
    start_property = event.get("DTSTART")
    if start_property is None:
        return datetime.max.replace(tzinfo=timezone.utc)

    start = _as_utc(start_property.dt)
    end_property = event.get("DTEND")
    if end_property is not None:
        return _as_utc(end_property.dt)

    duration_property = event.get("DURATION")
    if duration_property is not None:
        return start + duration_property.dt

    if isinstance(start_property.dt, date) and not isinstance(
        start_property.dt, datetime
    ):
        return start + timedelta(days=1)
    return start


def find_next_availability(
    calendar_paths: list[Path], required_duration: timedelta
) -> Optional[datetime]:
    """Return the next start of a free interval within the search window."""
    now = datetime.now(timezone.utc)
    search_end = now + timedelta(days=AVAILABILITY_SEARCH_DAYS)
    if required_duration > search_end - now:
        return None
    occupied_intervals = []

    for calendar_path in calendar_paths:
        calendar = Calendar.from_ical(calendar_path.read_bytes())
        occurrences = recurring_ical_events.of(calendar).between(now, search_end)
        for event in occurrences:
            start = _event_start_time(event)
            end = _event_end_time(event)
            if start < search_end and end > now and end > start:
                occupied_intervals.append((start, end))

    occupied_intervals.sort()
    local_today = now.astimezone().date()
    last_day = search_end.astimezone().date()
    for day_offset in range((last_day - local_today).days + 1):
        day = local_today + timedelta(days=day_offset)
        window_start = datetime.combine(day, AVAILABILITY_START).astimezone(
            timezone.utc
        )
        window_end = min(
            datetime.combine(day, AVAILABILITY_END).astimezone(timezone.utc),
            search_end,
        )
        cursor = max(now, window_start)
        if cursor >= window_end:
            continue

        for start, end in occupied_intervals:
            if end <= cursor:
                continue
            if start >= window_end:
                break
            if start > cursor and start - cursor >= required_duration:
                return cursor
            cursor = max(cursor, end)
            if cursor >= window_end:
                break

        if cursor <= window_end - required_duration:
            return cursor
    return None
