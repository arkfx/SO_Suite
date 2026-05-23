#!/usr/bin/env python3
"""Best-effort parser for pidstat logs.

pidstat changes column sets depending on flags and version. This parser keeps a
normalized subset and preserves the raw line for auditability.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


FIELDS = [
    "timestamp",
    "metric_group",
    "uid",
    "pid",
    "command",
    "cpu_percent",
    "mem_percent",
    "cswch_per_s",
    "nvcswch_per_s",
    "raw",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Parse pidstat output when available.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    return parser.parse_args()


def split_timestamp(parts: list[str]) -> tuple[str, int]:
    if not parts:
        return "", 0
    if parts[0] == "Average:":
        return "Average", 1
    if len(parts) > 1 and parts[1] in {"AM", "PM"}:
        return f"{parts[0]} {parts[1]}", 2
    return parts[0], 1


def group_for_header(header: list[str]) -> str:
    if "%CPU" in header:
        return "cpu"
    if "%MEM" in header:
        return "memory"
    if "cswch/s" in header or "nvcswch/s" in header:
        return "context_switches"
    if "kB_rd/s" in header or "kB_wr/s" in header:
        return "io"
    return "unknown"


def parse_pidstat(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    header: list[str] | None = None
    metric_group = "unknown"

    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            stripped = line.strip()
            if not stripped or stripped.startswith("Linux"):
                continue

            parts = stripped.split()
            timestamp, start = split_timestamp(parts)
            data = parts[start:]
            if not data:
                continue

            if "UID" in data and "PID" in data:
                header = data
                metric_group = group_for_header(header)
                continue

            if header is None or len(data) < 2:
                continue

            mapped = dict(zip(header, data))
            command = mapped.get("Command", "")
            if "Command" in header:
                command_index = header.index("Command")
                if len(data) > command_index:
                    command = " ".join(data[command_index:])

            rows.append(
                {
                    "timestamp": timestamp,
                    "metric_group": metric_group,
                    "uid": mapped.get("UID", ""),
                    "pid": mapped.get("PID", ""),
                    "command": command,
                    "cpu_percent": mapped.get("%CPU", ""),
                    "mem_percent": mapped.get("%MEM", ""),
                    "cswch_per_s": mapped.get("cswch/s", ""),
                    "nvcswch_per_s": mapped.get("nvcswch/s", ""),
                    "raw": stripped,
                }
            )

    return rows


def main() -> int:
    args = parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = parse_pidstat(Path(args.input))

    with output.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

