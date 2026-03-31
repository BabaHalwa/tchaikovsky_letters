from __future__ import annotations

import calendar
import re
from dataclasses import dataclass, field


MONTHS = {name.lower(): index for index, name in enumerate(calendar.month_name) if name}


@dataclass(slots=True)
class NormalizedDate:
    date_display: str | None
    date_sort_start: str | None
    date_sort_end: str | None
    year: int | None
    month: int | None
    day: int | None
    old_style_date: str | None
    new_style_date: str | None
    warnings: list[str] = field(default_factory=list)


def normalize_date(raw_value: str | None) -> NormalizedDate:
    if not raw_value:
        return NormalizedDate(None, None, None, None, None, None, None, None, ["missing date"])
    value = re.sub(r"\s+", " ", raw_value).strip()
    lowered = value.lower()
    if "unknown" in lowered:
        year = _extract_year(value)
        return NormalizedDate(value, None, None, year, None, None, None, None, [])
    if "/" in value:
        old_style, new_style = [part.strip() for part in value.split("/", 1)]
        parsed = _parse_partial_date(new_style)
        warnings = []
        if not parsed:
            parsed = _parse_partial_date(old_style)
            warnings.append("date parsed from old-style component")
        if parsed:
            start, end, year, month, day = parsed
            return NormalizedDate(value, start, end, year, month, day, old_style, new_style, warnings)
        return NormalizedDate(value, None, None, _extract_year(value), None, None, old_style, new_style, ["unparsed slash date"])
    parsed = _parse_partial_date(value)
    if parsed:
        start, end, year, month, day = parsed
        return NormalizedDate(value, start, end, year, month, day, None, None, [])
    return NormalizedDate(value, None, None, _extract_year(value), None, None, None, None, ["unparsed date"])


def _parse_partial_date(value: str) -> tuple[str, str, int | None, int | None, int | None] | None:
    cleaned = value.strip()
    cleaned = re.sub(r"^(around|late|early|mid|between)\s+", "", cleaned, flags=re.IGNORECASE)
    exact = re.fullmatch(r"(?P<day>\d{1,2}) (?P<month>[A-Za-z]+) (?P<year>\d{4})", cleaned)
    if exact:
        year = int(exact.group("year"))
        month = MONTHS.get(exact.group("month").lower())
        day = int(exact.group("day"))
        if month:
            iso = f"{year:04d}-{month:02d}-{day:02d}"
            return iso, iso, year, month, day
    month_year = re.fullmatch(r"(?P<month>[A-Za-z]+) (?P<year>\d{4})", cleaned)
    if month_year:
        year = int(month_year.group("year"))
        month = MONTHS.get(month_year.group("month").lower())
        if month:
            end_day = calendar.monthrange(year, month)[1]
            return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{end_day:02d}", year, month, None
    year_only = re.fullmatch(r"(?P<year>\d{4})s?", cleaned)
    if year_only:
        year = int(year_only.group("year"))
        return f"{year:04d}-01-01", f"{year:04d}-12-31", year, None, None
    summer = re.fullmatch(r"summer (?P<year>\d{4})", cleaned, flags=re.IGNORECASE)
    if summer:
        year = int(summer.group("year"))
        return f"{year:04d}-06-01", f"{year:04d}-08-31", year, None, None
    year = _extract_year(cleaned)
    if year is not None:
        return f"{year:04d}-01-01", f"{year:04d}-12-31", year, None, None
    return None


def _extract_year(value: str) -> int | None:
    match = re.search(r"(18\d{2}|19\d{2})", value)
    return int(match.group(1)) if match else None
