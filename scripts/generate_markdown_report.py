#!/usr/bin/env python3
"""Generate a Markdown summary for a completed run."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


FIGURES = [
    "cpu_vs_processes.png",
    "memory_vs_processes.png",
    "run_queue_vs_processes.png",
    "context_switches_vs_processes.png",
    "latency_vs_processes.png",
    "throughput_vs_processes.png",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate RESUMO_RESULTADOS.md.")
    parser.add_argument("--results", required=True, help="Run directory.")
    return parser.parse_args()


def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_summary(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def markdown_table(rows: list[dict[str, str]], columns: list[str]) -> str:
    if not rows:
        return "Nenhum dado consolidado disponível.\n"
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    body = []
    for row in rows:
        body.append("| " + " | ".join(row.get(column, "") for column in columns) + " |")
    return "\n".join([header, separator, *body]) + "\n"


def top_observations(rows: list[dict[str, str]]) -> list[str]:
    observations: list[str] = []
    if not rows:
        return ["Os dados consolidados ainda não estão disponíveis para interpretação."]

    def as_float(row: dict[str, str], field: str) -> float:
        try:
            return float(row.get(field, "") or 0.0)
        except ValueError:
            return 0.0

    cpu_row = max(rows, key=lambda row: as_float(row, "cpu_used_mean"))
    queue_row = max(rows, key=lambda row: as_float(row, "run_queue_mean"))
    latency_row = max(rows, key=lambda row: as_float(row, "latency_p95_ms"))

    observations.append(
        f"Maior CPU média observada no cenário com {cpu_row.get('processes')} processo(s): {cpu_row.get('cpu_used_mean')}%."
    )
    observations.append(
        f"Maior fila média de execução no cenário com {queue_row.get('processes')} processo(s): {queue_row.get('run_queue_mean')}."
    )
    observations.append(
        f"Maior latência p95 sintética no cenário com {latency_row.get('processes')} processo(s): {latency_row.get('latency_p95_ms')} ms."
    )
    return observations


def main() -> int:
    args = parse_args()
    run_dir = Path(args.results)
    manifest = load_json(run_dir / "manifest.json")
    metadata = load_json(run_dir / "environment" / "metadata.json")
    summary_rows = load_summary(run_dir / "processed" / "summary.csv")

    table_columns = [
        "processes",
        "repetitions",
        "cpu_used_mean",
        "run_queue_mean",
        "context_switches_mean",
        "latency_p95_ms",
        "bogo_ops_per_second_mean",
    ]

    lines: list[str] = []
    lines.append("# Resumo dos Resultados\n")

    lines.append("## Ambiente\n")
    lines.append(f"- Run ID: `{manifest.get('run_id', run_dir.name)}`")
    lines.append(f"- Sistema operacional: {metadata.get('os', 'não informado')}")
    lines.append(f"- Kernel: {metadata.get('kernel', 'não informado')}")
    lines.append(f"- CPU lógica/vCPUs: {metadata.get('cpu_count', 'não informado')}")
    lines.append(f"- Memória total aproximada: {metadata.get('memory_total_mb', 'não informado')} MB\n")

    lines.append("## Configuração dos Testes\n")
    lines.append(f"- Duração por cenário: {manifest.get('duration_seconds', 'não informado')} s")
    lines.append(f"- Repetições: {manifest.get('repetitions', 'não informado')}")
    lines.append(f"- Cooldown: {manifest.get('cooldown_seconds', 'não informado')} s")
    lines.append(f"- Método CPU solicitado: `{manifest.get('cpu_method', 'não informado')}`")
    lines.append(f"- Cenários: {manifest.get('scenarios', [])}\n")

    lines.append("## Tabela Consolidada\n")
    lines.append(markdown_table(summary_rows, table_columns))

    lines.append("## Gráficos Gerados\n")
    for figure in FIGURES:
        if (run_dir / "figures" / figure).exists():
            lines.append(f"- `figures/{figure}`")
    lines.append("")

    lines.append("## Observações Técnicas\n")
    for observation in top_observations(summary_rows):
        lines.append(f"- {observation}")
    lines.append("- O `stress-ng` foi usado como gerador padronizado de carga CPU-bound, não como benchmark absoluto.")
    lines.append("- A latência representa uma tarefa sintética simples e deve ser interpretada comparativamente.\n")

    lines.append("## Limitações\n")
    lines.append("- A carga é sintética e não representa necessariamente uma aplicação real.")
    lines.append("- Os resultados são específicos do ambiente executado.")
    lines.append("- Processos de fundo, temperatura, frequência dinâmica de CPU e virtualização podem interferir.")
    lines.append("- Se houver swap in/out relevante, a degradação pode envolver pressão de memória além da concorrência de CPU.\n")

    output = run_dir / "RESUMO_RESULTADOS.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] Resumo Markdown gerado em {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

