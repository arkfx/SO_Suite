#!/usr/bin/env python3
"""Generate report-ready plots from summary.csv."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Plot suite summary metrics.")
    parser.add_argument("--input", required=True, help="processed/summary.csv")
    parser.add_argument("--output", required=True, help="Figures output directory.")
    return parser.parse_args()


def to_float(value: str | None) -> float | None:
    try:
        if value in ("", None):
            return None
        return float(value)
    except ValueError:
        return None


def read_summary(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def series(rows: list[dict[str, str]], field: str) -> list[float]:
    values: list[float] = []
    for row in rows:
        value = to_float(row.get(field))
        values.append(value if value is not None else 0.0)
    return values


def plot_line(
    rows: list[dict[str, str]],
    y_field: str,
    title: str,
    ylabel: str,
    output_dir: Path,
    filename: str,
    err_field: str | None = None,
) -> None:
    x = [int(float(row["processes"])) for row in rows]
    y = series(rows, y_field)
    yerr = series(rows, err_field) if err_field else None

    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=140)
    if yerr:
        ax.errorbar(x, y, yerr=yerr, marker="o", linewidth=2, capsize=4)
    else:
        ax.plot(x, y, marker="o", linewidth=2)
    ax.set_title(title)
    ax.set_xlabel("Quantidade de processos")
    ax.set_ylabel(ylabel)
    ax.set_xticks(x)
    ax.grid(True, alpha=0.35)
    fig.tight_layout()
    fig.savefig(output_dir / f"{filename}.png")
    fig.savefig(output_dir / f"{filename}.svg")
    plt.close(fig)


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = read_summary(input_path)
    rows = [row for row in rows if row.get("processes")]
    rows.sort(key=lambda row: int(float(row["processes"])))

    if not rows:
        print("[ALERTA] summary.csv vazio; nenhum gráfico gerado.")
        return 0

    plot_line(rows, "cpu_used_mean", "CPU usada por quantidade de processos", "CPU usada (%)", output_dir, "cpu_vs_processes", "cpu_used_std")
    plot_line(rows, "mem_free_mean_mb", "Memória livre por quantidade de processos", "Memória livre média (MB)", output_dir, "memory_vs_processes")
    plot_line(rows, "run_queue_mean", "Fila de execução por quantidade de processos", "Fila de execução média", output_dir, "run_queue_vs_processes")
    plot_line(rows, "context_switches_mean", "Context switches por quantidade de processos", "Context switches médios/s", output_dir, "context_switches_vs_processes")
    plot_line(rows, "latency_p95_ms", "Latência sintética por quantidade de processos", "Latência p95 (ms)", output_dir, "latency_vs_processes")
    plot_line(rows, "bogo_ops_per_second_mean", "Throughput stress-ng por quantidade de processos", "Bogo ops/s", output_dir, "throughput_vs_processes", "bogo_ops_per_second_std")

    print(f"[OK] Gráficos gerados em {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

