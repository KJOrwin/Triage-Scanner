"""List upcoming events from exported iCalendar (.ics) files."""

import argparse
import sys
from datetime import date, datetime, time, timezone
from itertools import islice
from pathlib import Path

import recurring_ical_events
from icalendar import Calendar
from icalendar.cal import Component


def _event_start_time(event: Component) -> datetime:
    start_property = event.get("DTSTART")
    if start_property is None:
        return datetime.max.replace(tzinfo=timezone.utc)

    start = start_property.dt
    if isinstance(start, datetime):
        if start.tzinfo is None:
            return start.replace(tzinfo=timezone.utc)
        return start.astimezone(timezone.utc)

    if isinstance(start, date):
        return datetime.combine(start, time.min, tzinfo=timezone.utc)

    return datetime.max.replace(tzinfo=timezone.utc)


def list_upcoming_events(
    calendar_paths: list[Path], max_results: int
) -> list[Component]:
    """Return the earliest upcoming event occurrences across calendars."""
    events = []
    now = datetime.now(timezone.utc)
    for calendar_path in calendar_paths:
        calendar = Calendar.from_ical(calendar_path.read_bytes())
        events.extend(
            islice(
                recurring_ical_events.of(calendar).after(now),
                max_results,
            )
        )
    return sorted(events, key=_event_start_time)[:max_results]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Show upcoming events from exported .ics files."
    )
    parser.add_argument(
        "calendar_files",
        type=Path,
        nargs="+",
        help="one or more exported iCalendar (.ics) files",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=10,
        help="number of events to show (1-2500; default: 10)",
    )
    args = parser.parse_args()

    if not 1 <= args.max_results <= 2500:
        parser.error("--max-results must be between 1 and 2500")

    try:
        events = list_upcoming_events(args.calendar_files, args.max_results)
    except FileNotFoundError as error:
        print(f"Calendar file not found: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Could not read calendar file: {error}", file=sys.stderr)
        return 1

    if not events:
        print("No upcoming events found.")
        return 0

    for event in events:
        start_property = event.get("DTSTART")
        start = start_property.dt if start_property else None
        start_time = start.isoformat() if start else "Unknown start"
        title = str(event.get("SUMMARY", "(No title)"))
        print(f"{start_time}  {title}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
