#!/usr/bin/env python3
"""Build consolidated CSVs and summary statistics for a suite run."""

from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Iterable


SUMMARY_FIELDS = [
    "processes",
    "repetitions",
    "cpu_used_mean",
    "cpu_used_median",
    "cpu_used_std",
    "cpu_used_p95",
    "mem_free_mean_mb",
    "run_queue_mean",
    "run_queue_p95",
    "context_switches_mean",
    "context_switches_p95",
    "swap_in_mean",
    "swap_out_mean",
    "latency_mean_ms",
    "latency_median_ms",
    "latency_p95_ms",
    "loadavg_mean",
    "bogo_ops_per_second_mean",
    "bogo_ops_per_second_std",
]

VMSTAT_ALL_FIELDS = [
    "processes",
    "rep",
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

LATENCY_ALL_FIELDS = ["processes", "rep", "timestamp_iso", "elapsed_ms", "exit_code"]

FILENAME_RE = re.compile(r"p(?P<processes>\d+)_r(?P<rep>\d+)")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize processed suite results.")
    parser.add_argument("--results", required=True, help="Run directory, e.g. results/<run_id>.")
    return parser.parse_args()


def infer_from_name(path: Path) -> tuple[int, int] | None:
    match = FILENAME_RE.search(path.name)
    if not match:
        return None
    return int(match.group("processes")), int(match.group("rep"))


def to_float(value: object) -> float | None:
    try:
        if value in ("", None):
            return None
        parsed = float(value)
        if math.isnan(parsed):
            return None
        return parsed
    except (TypeError, ValueError):
        return None


def loadavg_value(row: dict[str, str]) -> float | None:
    value = to_float(row.get("load1"))
    if value is not None:
        return value

    # Some date implementations honor a locale decimal comma for nanoseconds in
    # --iso-8601=ns, which shifts CSV columns. In that case the real load1 value
    # lands in the load5 column of the DictReader row.
    shifted_value = to_float(row.get("load5"))
    if shifted_value is not None:
        return shifted_value
    return None


def clean_values(values: Iterable[object]) -> list[float]:
    return [value for item in values if (value := to_float(item)) is not None]


def mean(values: Iterable[object]) -> float | None:
    items = clean_values(values)
    return statistics.mean(items) if items else None


def median(values: Iterable[object]) -> float | None:
    items = clean_values(values)
    return statistics.median(items) if items else None


def stdev(values: Iterable[object]) -> float | None:
    items = clean_values(values)
    if not items:
        return None
    if len(items) == 1:
        return 0.0
    return statistics.stdev(items)


def percentile(values: Iterable[object], pct: float) -> float | None:
    items = sorted(clean_values(values))
    if not items:
        return None
    if len(items) == 1:
        return items[0]
    rank = (len(items) - 1) * pct / 100.0
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return items[int(rank)]
    lower = items[low] * (high - rank)
    upper = items[high] * (rank - low)
    return lower + upper


def fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.6f}"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8", errors="replace") as fh:
        return list(csv.DictReader(fh))


def write_csv(path: Path, fields: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    args = parse_args()
    run_dir = Path(args.results)
    processed_dir = run_dir / "processed"
    raw_dir = run_dir / "raw"
    processed_dir.mkdir(parents=True, exist_ok=True)

    all_samples: list[dict[str, object]] = []
    all_latency: list[dict[str, object]] = []
    all_stress: list[dict[str, object]] = []
    loadavg_by_process: dict[int, list[float]] = defaultdict(list)
    reps_by_process: dict[int, set[int]] = defaultdict(set)

    for path in sorted(processed_dir.glob("*_vmstat.csv")):
        inferred = infer_from_name(path)
        if inferred is None:
            continue
        processes, rep = inferred
        reps_by_process[processes].add(rep)
        for row in read_csv(path):
            out = {"processes": processes, "rep": rep}
            out.update(row)
            all_samples.append(out)

    for path in sorted(raw_dir.glob("*_latency.csv")):
        inferred = infer_from_name(path)
        if inferred is None:
            continue
        processes, rep = inferred
        reps_by_process[processes].add(rep)
        for row in read_csv(path):
            out = {"processes": processes, "rep": rep}
            out.update(row)
            all_latency.append(out)

    for path in sorted(raw_dir.glob("*_loadavg.csv")):
        inferred = infer_from_name(path)
        if inferred is None:
            continue
        processes, rep = inferred
        reps_by_process[processes].add(rep)
        for row in read_csv(path):
            value = loadavg_value(row)
            if value is not None:
                loadavg_by_process[processes].append(value)

    for path in sorted(processed_dir.glob("*_stress_ng.csv")):
        for row in read_csv(path):
            process_value = to_float(row.get("processes"))
            rep_value = to_float(row.get("rep"))
            if process_value is not None and rep_value is not None:
                reps_by_process[int(process_value)].add(int(rep_value))
            all_stress.append(row)

    write_csv(processed_dir / "all_samples.csv", VMSTAT_ALL_FIELDS, all_samples)
    write_csv(processed_dir / "all_latency_samples.csv", LATENCY_ALL_FIELDS, all_latency)
    stress_fields = [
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
    write_csv(processed_dir / "all_stress_ng_metrics.csv", stress_fields, all_stress)

    samples_by_process: dict[int, list[dict[str, object]]] = defaultdict(list)
    for row in all_samples:
        samples_by_process[int(row["processes"])].append(row)

    latency_by_process: dict[int, list[dict[str, object]]] = defaultdict(list)
    for row in all_latency:
        latency_by_process[int(row["processes"])].append(row)

    stress_by_process: dict[int, list[dict[str, object]]] = defaultdict(list)
    for row in all_stress:
        process_value = to_float(row.get("processes"))
        if process_value is not None:
            stress_by_process[int(process_value)].append(row)

    all_processes = sorted(set(samples_by_process) | set(latency_by_process) | set(stress_by_process) | set(loadavg_by_process) | set(reps_by_process))
    summary_rows: list[dict[str, object]] = []

    for processes in all_processes:
        vm_rows = samples_by_process.get(processes, [])
        latency_rows = latency_by_process.get(processes, [])
        stress_rows = stress_by_process.get(processes, [])

        cpu_values = [row.get("cpu_used_percent") for row in vm_rows]
        free_mb = [(value / 1024.0) for row in vm_rows if (value := to_float(row.get("free"))) is not None]
        run_queue = [row.get("r") for row in vm_rows]
        context_switches = [row.get("cs") for row in vm_rows]
        swap_in = [row.get("si") for row in vm_rows]
        swap_out = [row.get("so") for row in vm_rows]
        latency_values = [row.get("elapsed_ms") for row in latency_rows]
        throughput = [row.get("bogo_ops_per_second_real_time") for row in stress_rows]

        summary_rows.append(
            {
                "processes": processes,
                "repetitions": len(reps_by_process.get(processes, set())),
                "cpu_used_mean": fmt(mean(cpu_values)),
                "cpu_used_median": fmt(median(cpu_values)),
                "cpu_used_std": fmt(stdev(cpu_values)),
                "cpu_used_p95": fmt(percentile(cpu_values, 95)),
                "mem_free_mean_mb": fmt(mean(free_mb)),
                "run_queue_mean": fmt(mean(run_queue)),
                "run_queue_p95": fmt(percentile(run_queue, 95)),
                "context_switches_mean": fmt(mean(context_switches)),
                "context_switches_p95": fmt(percentile(context_switches, 95)),
                "swap_in_mean": fmt(mean(swap_in)),
                "swap_out_mean": fmt(mean(swap_out)),
                "latency_mean_ms": fmt(mean(latency_values)),
                "latency_median_ms": fmt(median(latency_values)),
                "latency_p95_ms": fmt(percentile(latency_values, 95)),
                "loadavg_mean": fmt(mean(loadavg_by_process.get(processes, []))),
                "bogo_ops_per_second_mean": fmt(mean(throughput)),
                "bogo_ops_per_second_std": fmt(stdev(throughput)),
            }
        )

    write_csv(processed_dir / "summary.csv", SUMMARY_FIELDS, summary_rows)
    print(f"[OK] Summary gerado em {processed_dir / 'summary.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
