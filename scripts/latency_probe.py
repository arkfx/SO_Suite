#!/usr/bin/env python3
"""Synthetic responsiveness probe for the process concurrency experiment."""

from __future__ import annotations

import argparse
import csv
import subprocess
import time
from datetime import datetime
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Measure synthetic command latency during a test.")
    parser.add_argument("--interval", type=float, default=1.0, help="Interval between samples in seconds.")
    parser.add_argument("--duration", type=float, required=True, help="Total duration in seconds.")
    parser.add_argument("--output", required=True, help="CSV output path.")
    parser.add_argument(
        "--command",
        nargs="+",
        default=["/bin/true"],
        help="Command to execute for each latency sample.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    end_time = time.monotonic() + args.duration
    next_sample = time.monotonic()

    with output.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["timestamp_iso", "elapsed_ms", "exit_code"])
        writer.writeheader()

        while time.monotonic() < end_time:
            timestamp = datetime.now().astimezone().isoformat(timespec="microseconds")
            start = time.perf_counter()
            try:
                completed = subprocess.run(
                    args.command,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                exit_code = completed.returncode
            except OSError:
                exit_code = 127
            elapsed_ms = (time.perf_counter() - start) * 1000.0

            writer.writerow(
                {
                    "timestamp_iso": timestamp,
                    "elapsed_ms": f"{elapsed_ms:.6f}",
                    "exit_code": exit_code,
                }
            )
            fh.flush()

            next_sample += args.interval
            sleep_for = next_sample - time.monotonic()
            if sleep_for > 0:
                time.sleep(sleep_for)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

