"""Parse UM Gdynia waste schedule CSV (export-csv)."""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field

from .helpers import natural_sort_key
from .const import (
    BUILDING_MULTI,
    BUILDING_SINGLE,
    CSV_COL_DISTRICT,
    CSV_COL_NUMBER,
    CSV_COL_STREET_PART1,
    CSV_COL_STREET_PART2,
    CSV_OFFSET_MULTI,
    CSV_OFFSET_SINGLE,
    CSV_START_ROW,
    SCHEDULED_FRACTIONS,
)


def col(row: list[str], idx: int) -> str:
    if idx >= len(row):
        return ""
    return row[idx].strip()


def street_select_label(row: list[str]) -> str:
    """Label used in selects (matches wyrzucamto.pl)."""
    p1 = col(row, CSV_COL_STREET_PART1)
    p2 = col(row, CSV_COL_STREET_PART2)
    return f"{p2}, {p1}" if p1 else p2


def street_display(row: list[str]) -> str:
    p1 = col(row, CSV_COL_STREET_PART1)
    p2 = col(row, CSV_COL_STREET_PART2)
    return f"{p1} {p2}".strip() if p1 else p2


def _parse_year(line0: str) -> int:
    parts = line0.split(";")
    for i, cell in enumerate(parts):
        if cell and "rok" in cell.lower():
            if i + 1 < len(parts):
                parsed = _maybe_int(parts[i + 1])
                if parsed is not None:
                    return parsed
    return dt.date.today().year


def _maybe_int(value: str) -> int | None:
    value = value.strip()
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _row_has_data(cols: list[str], offset: int) -> bool:
    for i in range(96):
        idx = offset + i
        if idx < len(cols) and cols[idx].strip():
            return True
    return False


@dataclass(slots=True)
class CsvScheduleIndex:
    """In-memory index of the public export CSV."""

    year: int
    lines: list[str]
    global_streets: dict[str, list[int]] = field(default_factory=dict)
    district_streets: dict[str, set[str]] = field(default_factory=dict)

    @classmethod
    def from_text(cls, text: str) -> CsvScheduleIndex:
        lines = [ln for ln in re.split(r"\r?\n", text) if ln.strip()]
        year = _parse_year(lines[0]) if lines else dt.date.today().year
        index = cls(year=year, lines=lines)
        index._build_maps()
        return index

    def _split_row(self, row_idx: int) -> list[str]:
        return self.lines[row_idx].split(";")

    def _build_maps(self) -> None:
        for row_idx in range(CSV_START_ROW, len(self.lines)):
            row = self._split_row(row_idx)
            label = street_select_label(row)
            if not label:
                continue
            self.global_streets.setdefault(label, []).append(row_idx)
            district = col(row, CSV_COL_DISTRICT)
            if district and district != '"':
                self.district_streets.setdefault(district, set()).add(label)

    @property
    def districts(self) -> list[str]:
        return sorted(self.district_streets.keys(), key=lambda s: s.casefold())

    def street_choices(self, district: str | None = None, prefix: str = "") -> list[str]:
        if district:
            names = sorted(
                self.district_streets.get(district, set()),
                key=lambda s: s.casefold(),
            )
        else:
            names = sorted(self.global_streets.keys(), key=lambda s: s.casefold())
        if prefix:
            low = prefix.casefold()
            names = [n for n in names if n.casefold().startswith(low)]
        return names

    def rows_for_street(self, street: str, district: str | None = None) -> list[int]:
        rows = list(self.global_streets.get(street, []))
        if district:
            rows = [
                idx
                for idx in rows
                if col(self._split_row(idx), CSV_COL_DISTRICT) == district
            ]
        return rows

    def numbers_for_street(
        self, street: str, district: str | None = None
    ) -> list[tuple[str, int]]:
        out: list[tuple[str, int]] = []
        for idx in self.rows_for_street(street, district):
            num = col(self._split_row(idx), CSV_COL_NUMBER)
            display = "(bez numeru)" if num == "0" else num
            out.append((display, idx))
        out.sort(
            key=lambda x: (x[0] == "(bez numeru)", natural_sort_key(x[0])),
        )
        return out

    def building_types_for_row(self, row_idx: int) -> list[str]:
        cols = self._split_row(row_idx)
        types: list[str] = []
        if _row_has_data(cols, CSV_OFFSET_MULTI):
            types.append(BUILDING_MULTI)
        if _row_has_data(cols, CSV_OFFSET_SINGLE):
            types.append(BUILDING_SINGLE)
        return types

    def fraction_dates(
        self, row_idx: int, building_type: str
    ) -> dict[str, list[dt.date]]:
        offset = CSV_OFFSET_MULTI if building_type == BUILDING_MULTI else CSV_OFFSET_SINGLE
        cols = self._split_row(row_idx)
        result: dict[str, list[dt.date]] = {key: [] for key, _, _ in SCHEDULED_FRACTIONS}

        for key, csv_index, _ in SCHEDULED_FRACTIONS:
            start = offset + csv_index * 12
            for month in range(12):
                if start + month >= len(cols):
                    break
                raw = cols[start + month].strip()
                if not raw:
                    continue
                for day_str in raw.split(","):
                    day = _maybe_int(day_str)
                    if day is None:
                        continue
                    try:
                        result[key].append(dt.date(self.year, month + 1, day))
                    except ValueError:
                        continue
            result[key].sort()
        return result