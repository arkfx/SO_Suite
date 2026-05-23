#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROCESSES=""
REP=""
DURATION=60
INTERVAL=1
CPU_METHOD="matrixprod"
OUTPUT=""
DRY_RUN=0

usage() {
  cat <<'EOF'
Uso:
  bash scripts/run_scenario.sh --processes 8 --rep 2 --duration 60 --cpu-method matrixprod --output results/<run_id>

Opções:
  --processes N       Quantidade de stressors CPU-bound.
  --rep N             Número da repetição.
  --duration N        Duração em segundos.
  --interval N        Intervalo de coleta em segundos.
  --cpu-method NAME   Método CPU do stress-ng.
  --output DIR        Pasta da execução.
  --dry-run           Mostra os comandos sem executar carga.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --processes) PROCESSES="$2"; shift 2 ;;
    --rep) REP="$2"; shift 2 ;;
    --duration) DURATION="$2"; shift 2 ;;
    --interval) INTERVAL="$2"; shift 2 ;;
    --cpu-method) CPU_METHOD="$2"; shift 2 ;;
    --output) OUTPUT="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --help|-h) usage; exit 0 ;;
    *) echo "[ERRO] Argumento desconhecido: $1" >&2; usage; exit 1 ;;
  esac
done

if [ -z "$PROCESSES" ] || [ -z "$REP" ] || [ -z "$OUTPUT" ]; then
  echo "[ERRO] Informe --processes, --rep e --output." >&2
  usage
  exit 1
fi

RAW_DIR="$OUTPUT/raw"
mkdir -p "$RAW_DIR"
PREFIX="$(printf 'p%02d_r%02d' "$PROCESSES" "$REP")"

VMSTAT_LOG="$RAW_DIR/${PREFIX}_vmstat.txt"
PIDSTAT_LOG="$RAW_DIR/${PREFIX}_pidstat.txt"
STRESS_LOG="$RAW_DIR/${PREFIX}_stress_ng.txt"
TIME_LOG="$RAW_DIR/${PREFIX}_time.txt"
LATENCY_CSV="$RAW_DIR/${PREFIX}_latency.csv"
LOADAVG_CSV="$RAW_DIR/${PREFIX}_loadavg.csv"
FREE_BEFORE="$RAW_DIR/${PREFIX}_free_before.txt"
FREE_AFTER="$RAW_DIR/${PREFIX}_free_after.txt"
SCENARIO_META="$RAW_DIR/${PREFIX}_metadata.json"

if [ "$DRY_RUN" -eq 1 ]; then
  echo "[DRY-RUN] free -m > $FREE_BEFORE"
  echo "[DRY-RUN] vmstat $INTERVAL $((DURATION + 2)) > $VMSTAT_LOG &"
  echo "[DRY-RUN] pidstat -urdw $INTERVAL $((DURATION + 1)) > $PIDSTAT_LOG &"
  echo "[DRY-RUN] python3 $SCRIPT_DIR/latency_probe.py --interval $INTERVAL --duration $DURATION --output $LATENCY_CSV &"
  echo "[DRY-RUN] /usr/bin/time -v -o $TIME_LOG stress-ng --cpu $PROCESSES --cpu-method $CPU_METHOD --timeout ${DURATION}s --metrics-brief > $STRESS_LOG 2>&1"
  exit 0
fi

free -m > "$FREE_BEFORE" 2>&1 || true

VMSTAT_PID=""
PIDSTAT_PID=""
LATENCY_PID=""
LOADAVG_PID=""

cleanup() {
  for pid in "$VMSTAT_PID" "$PIDSTAT_PID" "$LATENCY_PID" "$LOADAVG_PID"; do
    if [ -n "$pid" ] && kill -0 "$pid" >/dev/null 2>&1; then
      kill "$pid" >/dev/null 2>&1 || true
    fi
  done
}
trap cleanup EXIT INT TERM

vmstat "$INTERVAL" "$((DURATION + 2))" > "$VMSTAT_LOG" 2>&1 &
VMSTAT_PID=$!

if command -v pidstat >/dev/null 2>&1; then
  pidstat -urdw "$INTERVAL" "$((DURATION + 1))" > "$PIDSTAT_LOG" 2>&1 &
  PIDSTAT_PID=$!
else
  echo "pidstat não disponível nesta execução." > "$PIDSTAT_LOG"
fi

python3 "$SCRIPT_DIR/latency_probe.py" --interval "$INTERVAL" --duration "$DURATION" --output "$LATENCY_CSV" &
LATENCY_PID=$!

(
  echo "timestamp_iso,load1,load5,load15,runnable,total,last_pid"
  end=$((SECONDS + DURATION))
  while [ "$SECONDS" -lt "$end" ]; do
    ts="$(date +%Y-%m-%dT%H:%M:%S%z)"
    awk -v ts="$ts" '{
      split($4, a, "/");
      print ts "," $1 "," $2 "," $3 "," a[1] "," a[2] "," $5
    }' /proc/loadavg
    sleep "$INTERVAL"
  done
) > "$LOADAVG_CSV" 2>&1 &
LOADAVG_PID=$!

echo "[INFO] Cenário ${PROCESSES} processo(s), repetição ${REP}."

set +e
/usr/bin/time -v -o "$TIME_LOG" \
  stress-ng --cpu "$PROCESSES" --cpu-method "$CPU_METHOD" --timeout "${DURATION}s" --metrics-brief \
  > "$STRESS_LOG" 2>&1
status=$?
set -e

EFFECTIVE_CPU_METHOD="$CPU_METHOD"
if [ "$status" -ne 0 ] && [ "$CPU_METHOD" != "matrix" ]; then
  echo "[ALERTA] stress-ng falhou com método '$CPU_METHOD'. Tentando fallback 'matrix'." | tee -a "$STRESS_LOG" >&2
  EFFECTIVE_CPU_METHOD="matrix"
  set +e
  /usr/bin/time -v -o "$TIME_LOG" \
    stress-ng --cpu "$PROCESSES" --cpu-method "$EFFECTIVE_CPU_METHOD" --timeout "${DURATION}s" --metrics-brief \
    >> "$STRESS_LOG" 2>&1
  status=$?
  set -e
fi

wait "$LATENCY_PID" 2>/dev/null || true
cleanup
wait "$VMSTAT_PID" 2>/dev/null || true
if [ -n "$PIDSTAT_PID" ]; then
  wait "$PIDSTAT_PID" 2>/dev/null || true
fi
wait "$LOADAVG_PID" 2>/dev/null || true

free -m > "$FREE_AFTER" 2>&1 || true

python3 - "$SCENARIO_META" "$PROCESSES" "$REP" "$DURATION" "$INTERVAL" "$CPU_METHOD" "$EFFECTIVE_CPU_METHOD" "$status" <<'PY'
import json
import sys
from datetime import datetime

path, processes, rep, duration, interval, requested, effective, status = sys.argv[1:9]
data = {
    "processes": int(processes),
    "rep": int(rep),
    "duration_seconds": int(float(duration)),
    "interval_seconds": float(interval),
    "requested_cpu_method": requested,
    "effective_cpu_method": effective,
    "stress_ng_exit_code": int(status),
    "finished_at": datetime.now().astimezone().isoformat(timespec="seconds"),
}
with open(path, "w", encoding="utf-8") as fh:
    json.dump(data, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
PY

if [ "$status" -ne 0 ]; then
  echo "[ERRO] stress-ng retornou código $status no cenário $PREFIX." >&2
  exit "$status"
fi

echo "[OK] Cenário $PREFIX concluído."
