"""Shared schedule helpers."""

from __future__ import annotations

import datetime as dt
import re


def natural_sort_key(value: str) -> tuple:
    """Sort like JS localeCompare with numeric: true (1, 2, 10 not 1, 10, 2)."""
    parts = re.split(r"(\d+)", value.casefold())
    key: list[tuple[int, int | str]] = []
    for part in parts:
        if not part:
            continue
        if part.isdigit():
            key.append((0, int(part)))
        else:
            key.append((1, part))
    return tuple(key)


def next_collection(dates: list[dt.date], today: dt.date) -> dt.date | None:
    for day in dates:
        if day >= today:
            return day
    return None


def days_until(target: dt.date | None, today: dt.date) -> int | None:
    if target is None:
        return None
    return (target - today).days