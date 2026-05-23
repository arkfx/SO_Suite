#!/usr/bin/env python3
"""Parse stress-ng --metrics-brief output."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


FIELDS = [
    "processes",
    "rep",
    "stressor",
    "bogo_ops",
    "real_time_s",
    "user_time_s",
    "system_time_s",
    "bogo_ops_per_second_real_time",
    "bogo_ops_per_second_user_system_time",
]

FILENAME_RE = re.compile(r"p(?P<processes>\d+)_r(?P<rep>\d+)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse stress-ng metrics.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--processes", type=int)
    parser.add_argument("--rep", type=int)
    return parser.parse_args()


def numeric(value: str) -> bool:
    try:
        float(value)
        return True
    except ValueError:
        return False


def infer_from_name(path: Path) -> tuple[int | None, int | None]:
    match = FILENAME_RE.search(path.name)
    if not match:
        return None, None
    return int(match.group("processes")), int(match.group("rep"))


def metric_payload(line: str) -> str | None:
    if "metrc:" not in line and "metrics:" not in line:
        return None
    if "]" in line:
        return line.split("]", 1)[1].strip()
    marker = "metrc:" if "metrc:" in line else "metrics:"
    return line.split(marker, 1)[1].strip()


def parse_stress_ng(path: Path, processes: int | None, rep: int | None) -> list[dict[str, str | int | float]]:
    rows: list[dict[str, str | int | float]] = []
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            payload = metric_payload(line)
            if payload is None:
                continue
            parts = payload.split()
            if len(parts) < 6:
                continue
            if parts[0].lower() in {"stressor", "(secs)"}:
                continue
            if not numeric(parts[1]):
                continue

            rows.append(
                {
                    "processes": processes if processes is not None else "",
                    "rep": rep if rep is not None else "",
                    "stressor": parts[0],
                    "bogo_ops": float(parts[1]),
                    "real_time_s": float(parts[2]),
                    "user_time_s": float(parts[3]),
                    "system_time_s": float(parts[4]),
                    "bogo_ops_per_second_real_time": float(parts[5]),
                    "bogo_ops_per_second_user_system_time": float(parts[6]) if len(parts) > 6 and numeric(parts[6]) else "",
                }
            )
    return rows


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    inferred_processes, inferred_rep = infer_from_name(input_path)
    processes = args.processes if args.processes is not None else inferred_processes
    rep = args.rep if args.rep is not None else inferred_rep
    rows = parse_stress_ng(input_path, processes, rep)

    with output_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

