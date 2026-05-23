#!/usr/bin/env python3
"""Parse vmstat logs into normalized CSV samples."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


DEFAULT_HEADERS = [
    "r",
    "b",
    "swpd",
    "free",
    "buff",
    "cache",
    "si",
    "so",
    "bi",
    "bo",
    "in",
    "cs",
    "us",
    "sy",
    "id",
    "wa",
    "st",
]

OUTPUT_FIELDS = [
    "sample_index",
    "r",
    "b",
    "swpd",
    "free",
    "buff",
    "cache",
    "si",
    "so",
    "bi",
    "bo",
    "in",
    "cs",
    "us",
    "sy",
    "id",
    "wa",
    "st",
    "cpu_used_percent",
    "cpu_user_percent",
    "cpu_system_percent",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse vmstat output.")
    parser.add_argument("--input", required=True, help="vmstat raw log.")
    parser.add_argument("--output", required=True, help="Processed CSV path.")
    parser.add_argument(
        "--keep-first",
        action="store_true",
        help="Keep the first data row instead of dropping the boot-average sample.",
    )
    return parser.parse_args()


def is_number(value: str) -> bool:
    try:
        float(value)
        return True
    except ValueError:
        return False


def to_number(value: str | int | float | None) -> float:
    if value in (None, ""):
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def parse_vmstat(path: Path, keep_first: bool = False) -> list[dict[str, float]]:
    header: list[str] | None = None
    rows: list[dict[str, float]] = []

    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.startswith("procs") or stripped.startswith("Linux"):
                continue

            parts = stripped.split()
            if len(parts) >= 2 and parts[0] == "r" and parts[1] == "b":
                header = parts
                continue

            if not parts or not is_number(parts[0]):
                continue

            if header is None:
                header = DEFAULT_HEADERS[: len(parts)]

            values = dict(zip(header, parts[: len(header)]))
            row = {field: to_number(values.get(field)) for field in DEFAULT_HEADERS}
            rows.append(row)

    if rows and not keep_first:
        rows = rows[1:]

    return rows


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = parse_vmstat(input_path, keep_first=args.keep_first)

    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        for index, row in enumerate(rows, start=1):
            idle = to_number(row.get("id"))
            output_row = {"sample_index": index}
            for field in DEFAULT_HEADERS:
                output_row[field] = row.get(field, 0.0)
            output_row["cpu_used_percent"] = 100.0 - idle
            output_row["cpu_user_percent"] = row.get("us", 0.0)
            output_row["cpu_system_percent"] = row.get("sy", 0.0)
            writer.writerow(output_row)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

