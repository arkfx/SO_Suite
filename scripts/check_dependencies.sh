#!/usr/bin/env bash
set -u

missing=0

ok() {
  printf '[OK] %s\n' "$1"
}

err() {
  printf '[ERRO] %s\n' "$1" >&2
  missing=1
}

warn() {
  printf '[ALERTA] %s\n' "$1" >&2
}

check_cmd() {
  local cmd="$1"
  local hint="$2"
  if command -v "$cmd" >/dev/null 2>&1; then
    ok "$cmd encontrado"
  else
    err "$cmd não encontrado. Instale com: $hint"
  fi
}

check_cmd bash "sudo apt install bash"
check_cmd python3 "sudo apt install python3"
check_cmd stress-ng "sudo apt install stress-ng"
check_cmd vmstat "sudo apt install procps"
check_cmd lscpu "sudo apt install util-linux"
check_cmd free "sudo apt install procps"
check_cmd uname "sudo apt install coreutils"
check_cmd awk "sudo apt install gawk"
check_cmd sed "sudo apt install sed"
check_cmd grep "sudo apt install grep"

if [ -x /usr/bin/time ]; then
  ok "/usr/bin/time encontrado"
else
  err "/usr/bin/time não encontrado. Instale com: sudo apt install time"
fi

if command -v pidstat >/dev/null 2>&1; then
  ok "pidstat encontrado"
else
  warn "pidstat não encontrado. Instale com: sudo apt install sysstat. A suíte continuará sem métricas por processo."
fi

if python3 - <<'PY' >/dev/null 2>&1
import matplotlib
PY
then
  ok "matplotlib encontrado"
else
  err "matplotlib não encontrado. Instale com: python3 -m pip install --user matplotlib"
fi

if [ "$missing" -ne 0 ]; then
  printf '\nCorrija as dependências obrigatórias antes de executar a suíte completa.\n' >&2
  exit 1
fi

printf '\nDependências obrigatórias disponíveis.\n'

