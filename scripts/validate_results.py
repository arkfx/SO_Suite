#!/usr/bin/env python3
"""Validate a completed suite run."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate suite results.")
    parser.add_argument("--results", required=True, help="Run dir or results root.")
    return parser.parse_args()


def resolve_results_path(path: Path) -> Path:
    if (path / "manifest.json").exists():
        return path
    latest = path / "latest"
    if (latest / "manifest.json").exists():
        return latest
    candidates = [item for item in path.iterdir() if item.is_dir() and (item / "manifest.json").exists()] if path.exists() else []
    if candidates:
        return sorted(candidates)[-1]
    return path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def count_data_rows(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        return max(0, sum(1 for _ in fh) - 1)


def to_float(value: str | None) -> float | None:
    try:
        if value in ("", None):
            return None
        return float(value)
    except ValueError:
        return None


def main() -> int:
    args = parse_args()
    run_dir = resolve_results_path(Path(args.results))
    errors: list[str] = []
    warnings: list[str] = []

    manifest_path = run_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"[ERRO] manifest.json não encontrado em {run_dir}", file=sys.stderr)
        return 1

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    scenarios = [int(item) for item in manifest.get("scenarios", [])]
    repetitions = int(manifest.get("repetitions", 0))
    duration = int(manifest.get("duration_seconds", 0))

    summary_path = run_dir / "processed" / "summary.csv"
    if not summary_path.exists():
        errors.append("summary.csv não existe.")
        summary_rows: list[dict[str, str]] = []
    else:
        summary_rows = read_csv(summary_path)
        if not summary_rows:
            errors.append("summary.csv está vazio.")
        else:
            print("[OK] summary.csv existe e possui dados.")

    summary_scenarios = {int(float(row["processes"])) for row in summary_rows if row.get("processes")}
    for scenario in scenarios:
        if scenario not in summary_scenarios:
            errors.append(f"Cenário {scenario} não aparece em summary.csv.")

    for row in summary_rows:
        scenario = int(float(row.get("processes", "0") or 0))
        reps = int(float(row.get("repetitions", "0") or 0))
        if repetitions and reps != repetitions:
            errors.append(f"Cenário {scenario} possui {reps} repetição(ões), esperado {repetitions}.")

        cpu_mean = to_float(row.get("cpu_used_mean"))
        if cpu_mean is not None and not (0.0 <= cpu_mean <= 100.0):
            errors.append(f"CPU média fora de 0-100 no cenário {scenario}: {cpu_mean}.")

        swap_out = to_float(row.get("swap_out_mean"))
        if swap_out is not None and swap_out > 1.0:
            warnings.append(
                f"O cenário com {scenario} processo(s) apresentou swap_out médio elevado ({swap_out:.2f})."
            )

    expected_raw_suffixes = [
        "vmstat.txt",
        "stress_ng.txt",
        "time.txt",
        "latency.csv",
        "loadavg.csv",
        "free_before.txt",
        "free_after.txt",
    ]
    for scenario in scenarios:
        for rep in range(1, repetitions + 1):
            prefix = f"p{scenario:02d}_r{rep:02d}"
            for suffix in expected_raw_suffixes:
                path = run_dir / "raw" / f"{prefix}_{suffix}"
                if not path.exists():
                    errors.append(f"Arquivo bruto faltando: {path}")
                elif path.stat().st_size == 0:
                    errors.append(f"Arquivo bruto vazio: {path}")

            vmstat_csv = run_dir / "processed" / f"{prefix}_vmstat.csv"
            if vmstat_csv.exists():
                rows = count_data_rows(vmstat_csv)
                minimum = max(1, duration // 2) if duration else 1
                if rows < minimum:
                    warnings.append(
                        f"{vmstat_csv} tem {rows} amostra(s), abaixo do esperado para duração {duration}s."
                    )

    for csv_path in sorted((run_dir / "processed").glob("*.csv")):
        if csv_path.stat().st_size == 0:
            errors.append(f"CSV vazio: {csv_path}")

    latency_path = run_dir / "processed" / "all_latency_samples.csv"
    if latency_path.exists():
        for row in read_csv(latency_path):
            elapsed = to_float(row.get("elapsed_ms"))
            if elapsed is not None and elapsed < 0:
                errors.append("Latência negativa encontrada em all_latency_samples.csv.")
                break

    for warning in warnings:
        print(f"[ALERTA] {warning}")

    if errors:
        for error in errors:
            print(f"[ERRO] {error}", file=sys.stderr)
        return 1

    print(f"[OK] Validação concluída para {run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

