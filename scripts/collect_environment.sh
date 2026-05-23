#!/usr/bin/env bash
set -euo pipefail

RUN_ID=""
OUTPUT="results"
SUITE_VERSION="0.1.0"

usage() {
  cat <<'EOF'
Uso:
  bash scripts/collect_environment.sh --run-id <id> --output results
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --run-id)
      RUN_ID="$2"; shift 2 ;;
    --output)
      OUTPUT="$2"; shift 2 ;;
    --help|-h)
      usage; exit 0 ;;
    *)
      echo "[ERRO] Argumento desconhecido: $1" >&2
      usage; exit 1 ;;
  esac
done

if [ -z "$RUN_ID" ]; then
  echo "[ERRO] Informe --run-id." >&2
  exit 1
fi

RUN_DIR="$OUTPUT/$RUN_ID"
ENV_DIR="$RUN_DIR/environment"
mkdir -p "$ENV_DIR"

(lscpu || true) > "$ENV_DIR/lscpu.txt" 2>&1
(free -m || true) > "$ENV_DIR/free_before.txt" 2>&1
(uname -a || true) > "$ENV_DIR/uname.txt" 2>&1
([ -r /etc/os-release ] && cat /etc/os-release || true) > "$ENV_DIR/os_release.txt" 2>&1
(stress-ng --version || true) > "$ENV_DIR/stress_ng_version.txt" 2>&1
(vmstat -V || true) > "$ENV_DIR/vmstat_version.txt" 2>&1
(pidstat -V || true) > "$ENV_DIR/pidstat_version.txt" 2>&1
(nproc || true) > "$ENV_DIR/nproc.txt" 2>&1
([ -r /proc/loadavg ] && cat /proc/loadavg || true) > "$ENV_DIR/loadavg_before.txt" 2>&1

python3 - "$ENV_DIR/metadata.json" "$RUN_ID" "$SUITE_VERSION" <<'PY'
import json
import os
import platform
import re
import socket
import subprocess
import sys
from datetime import datetime

output, run_id, suite_version = sys.argv[1:4]

def run_text(cmd):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""

def os_name():
    data = {}
    try:
        with open("/etc/os-release", encoding="utf-8") as fh:
            for line in fh:
                if "=" in line:
                    key, value = line.rstrip().split("=", 1)
                    data[key] = value.strip('"')
    except OSError:
        pass
    return data.get("PRETTY_NAME") or platform.platform()

def memory_total_mb():
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemTotal:"):
                    return round(int(re.findall(r"\d+", line)[0]) / 1024)
    except OSError:
        pass
    return None

metadata = {
    "run_id": run_id,
    "hostname": socket.gethostname(),
    "kernel": platform.platform(),
    "os": os_name(),
    "cpu_count": os.cpu_count(),
    "memory_total_mb": memory_total_mb(),
    "suite_version": suite_version,
    "started_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    "nproc": run_text(["nproc"]),
}

with open(output, "w", encoding="utf-8") as fh:
    json.dump(metadata, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
PY

echo "[OK] Ambiente coletado em $ENV_DIR"

