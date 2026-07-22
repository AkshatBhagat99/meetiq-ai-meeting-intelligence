from __future__ import annotations

import re
from datetime import date, datetime, timedelta

WEEKDAYS = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def next_weekday(reference: date, target_weekday: int, force_next_week: bool = False) -> date:
    days_ahead = (target_weekday - reference.weekday()) % 7
    if days_ahead == 0 or force_next_week:
        days_ahead += 7
    return reference + timedelta(days=days_ahead)


def parse_relative_date(text: str, reference_date: date | datetime) -> date | None:
    """Parse common meeting deadline phrases without external services.

    Supported examples: today, tomorrow, Friday, next Friday, in 3 days,
    end of week, end of month, July 30, 2026-07-30, 07/30/2026.
    """
    if isinstance(reference_date, datetime):
        reference_date = reference_date.date()
    value = text.strip().lower()

    if "today" in value:
        return reference_date
    if "tomorrow" in value:
        return reference_date + timedelta(days=1)

    match = re.search(r"in\s+(\d+)\s+days?", value)
    if match:
        return reference_date + timedelta(days=int(match.group(1)))

    if "end of week" in value or "eow" in value:
        return reference_date + timedelta(days=(4 - reference_date.weekday()) % 7)

    if "end of month" in value or "eom" in value:
        next_month = (reference_date.replace(day=28) + timedelta(days=4)).replace(day=1)
        return next_month - timedelta(days=1)

    for weekday_name, weekday_number in WEEKDAYS.items():
        if weekday_name in value:
            return next_weekday(reference_date, weekday_number, "next " + weekday_name in value)

    formats = [
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%m/%d/%y",
        "%B %d, %Y",
        "%B %d",
        "%b %d, %Y",
        "%b %d",
    ]
    cleaned = re.sub(r"^(by|before|on)\s+", "", value).strip().rstrip(".")
    for fmt in formats:
        try:
            parsed = datetime.strptime(cleaned, fmt).date()
            if "%Y" not in fmt and "%y" not in fmt:
                parsed = parsed.replace(year=reference_date.year)
                if parsed < reference_date - timedelta(days=30):
                    parsed = parsed.replace(year=reference_date.year + 1)
            return parsed
        except ValueError:
            continue
    return None


def humanize_deadline(target: date, reference: date) -> str:
    delta = (target - reference).days
    if delta == 0:
        return "today"
    if delta == 1:
        return "tomorrow"
    if delta <= 6:
        return target.strftime("%A")
    if delta <= 13:
        return "next " + target.strftime("%A")
    return target.strftime("%B %d, %Y")
