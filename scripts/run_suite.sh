#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

DURATION="${SUITE_DURATION:-60}"
REPETITIONS="${SUITE_REPETITIONS:-3}"
SCENARIOS="${SUITE_SCENARIOS:-1 2 4 8 16 32}"
COOLDOWN="${SUITE_COOLDOWN:-15}"
CPU_METHOD="${SUITE_CPU_METHOD:-matrixprod}"
OUTPUT="${SUITE_OUTPUT:-results}"
INTERVAL="${SUITE_INTERVAL:-1}"
DRY_RUN=0

usage() {
  cat <<'EOF'
Uso:
  bash scripts/run_suite.sh [opções]

Opções:
  --duration N          Duração de cada cenário em segundos.
  --repetitions N       Número de repetições por cenário.
  --scenarios "LISTA"   Cenários separados por espaço. Ex.: "1 2 4 8 16 32".
  --cooldown N          Pausa entre cenários em segundos.
  --cpu-method NAME     Método CPU do stress-ng.
  --interval N          Intervalo de coleta em segundos.
  --output DIR          Pasta base para resultados.
  --dry-run             Mostra o plano sem executar stress-ng.
  --help                Exibe esta ajuda.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --duration) DURATION="$2"; shift 2 ;;
    --repetitions) REPETITIONS="$2"; shift 2 ;;
    --scenarios) SCENARIOS="$2"; shift 2 ;;
    --cooldown) COOLDOWN="$2"; shift 2 ;;
    --cpu-method) CPU_METHOD="$2"; shift 2 ;;
    --interval) INTERVAL="$2"; shift 2 ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --help|-h) usage; exit 0 ;;
    *) echo "[ERRO] Argumento desconhecido: $1" >&2; usage; exit 1 ;;
  esac
done

read -r -a SCENARIO_ARRAY <<< "$SCENARIOS"
if [ "${#SCENARIO_ARRAY[@]}" -eq 0 ]; then
  echo "[ERRO] Nenhum cenário informado." >&2
  exit 1
fi

print_plan() {
  echo "Configuração da suíte:"
  echo "  duração: ${DURATION}s"
  echo "  repetições: ${REPETITIONS}"
  echo "  cenários: ${SCENARIOS}"
  echo "  cooldown: ${COOLDOWN}s"
  echo "  método CPU: ${CPU_METHOD}"
  echo "  intervalo: ${INTERVAL}s"
  echo "  saída: ${OUTPUT}"
  echo
  for rep in $(seq 1 "$REPETITIONS"); do
    if [ $((rep % 2)) -eq 0 ]; then
      order=()
      for ((idx=${#SCENARIO_ARRAY[@]}-1; idx>=0; idx--)); do
        order+=("${SCENARIO_ARRAY[$idx]}")
      done
    else
      order=("${SCENARIO_ARRAY[@]}")
    fi
    echo "Repetição $rep: ${order[*]}"
    for processes in "${order[@]}"; do
      echo "  bash scripts/run_scenario.sh --processes $processes --rep $rep --duration $DURATION --interval $INTERVAL --cpu-method $CPU_METHOD --output ${OUTPUT}/<run_id>"
    done
  done
}

if [ "$DRY_RUN" -eq 1 ]; then
  print_plan
  exit 0
fi

bash "$SCRIPT_DIR/check_dependencies.sh"

RUN_ID="$(date +%Y-%m-%d_%H-%M-%S)"
RUN_DIR="$OUTPUT/$RUN_ID"
mkdir -p "$RUN_DIR/raw" "$RUN_DIR/processed" "$RUN_DIR/figures"

bash "$SCRIPT_DIR/collect_environment.sh" --run-id "$RUN_ID" --output "$OUTPUT"

python3 - "$RUN_DIR/manifest.json" "$RUN_ID" "$DURATION" "$REPETITIONS" "$COOLDOWN" "$CPU_METHOD" "$SCENARIOS" <<'PY'
import json
import sys
from datetime import datetime

path, run_id, duration, repetitions, cooldown, cpu_method, scenarios_raw = sys.argv[1:8]
scenarios = [int(item) for item in scenarios_raw.split()]
reps = int(repetitions)
execution_order = {}
for rep in range(1, reps + 1):
    order = list(reversed(scenarios)) if rep % 2 == 0 else list(scenarios)
    execution_order[str(rep)] = order

manifest = {
    "run_id": run_id,
    "duration_seconds": int(float(duration)),
    "repetitions": reps,
    "cooldown_seconds": int(float(cooldown)),
    "cpu_method": cpu_method,
    "scenarios": scenarios,
    "execution_order": execution_order,
    "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    "methodology": {
        "performance_evaluation": "Raj Jain",
        "metrics_selection": "Brendan Gregg USE Method",
    },
}
with open(path, "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
PY

echo "[OK] Manifesto criado em $RUN_DIR/manifest.json"

for rep in $(seq 1 "$REPETITIONS"); do
  if [ $((rep % 2)) -eq 0 ]; then
    order=()
    for ((idx=${#SCENARIO_ARRAY[@]}-1; idx>=0; idx--)); do
      order+=("${SCENARIO_ARRAY[$idx]}")
    done
  else
    order=("${SCENARIO_ARRAY[@]}")
  fi

  for processes in "${order[@]}"; do
    bash "$SCRIPT_DIR/run_scenario.sh" \
      --processes "$processes" \
      --rep "$rep" \
      --duration "$DURATION" \
      --interval "$INTERVAL" \
      --cpu-method "$CPU_METHOD" \
      --output "$RUN_DIR"

    echo "[INFO] Cooldown de ${COOLDOWN}s."
    sleep "$COOLDOWN"
  done
done

echo "[INFO] Processando logs brutos."
shopt -s nullglob
for file in "$RUN_DIR"/raw/*_vmstat.txt; do
  base="$(basename "$file" _vmstat.txt)"
  python3 "$SCRIPT_DIR/parse_vmstat.py" --input "$file" --output "$RUN_DIR/processed/${base}_vmstat.csv"
done

for file in "$RUN_DIR"/raw/*_pidstat.txt; do
  base="$(basename "$file" _pidstat.txt)"
  python3 "$SCRIPT_DIR/parse_pidstat.py" --input "$file" --output "$RUN_DIR/processed/${base}_pidstat.csv" || true
done

for file in "$RUN_DIR"/raw/*_stress_ng.txt; do
  base="$(basename "$file" _stress_ng.txt)"
  python3 "$SCRIPT_DIR/parse_stress_ng.py" --input "$file" --output "$RUN_DIR/processed/${base}_stress_ng.csv"
done
shopt -u nullglob

python3 "$SCRIPT_DIR/summarize_results.py" --results "$RUN_DIR"
python3 "$SCRIPT_DIR/plot_results.py" --input "$RUN_DIR/processed/summary.csv" --output "$RUN_DIR/figures"
python3 "$SCRIPT_DIR/generate_markdown_report.py" --results "$RUN_DIR"
python3 "$SCRIPT_DIR/validate_results.py" --results "$RUN_DIR"

if ln -sfn "$(basename "$RUN_DIR")" "$OUTPUT/latest" 2>/dev/null; then
  echo "[OK] Link latest atualizado: $OUTPUT/latest"
else
  echo "[ALERTA] Não foi possível criar link simbólico $OUTPUT/latest."
fi

echo "[OK] Suíte concluída em $RUN_DIR"
