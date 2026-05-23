#!/usr/bin/env bash
set -euo pipefail

if ! command -v apt >/dev/null 2>&1; then
  echo "[ERRO] Este instalador foi pensado para Debian/Ubuntu com apt." >&2
  exit 1
fi

cat <<'EOF'
Este script irá executar:
  sudo apt update
  sudo apt install -y stress-ng sysstat procps python3 python3-pip time
  python3 -m pip install --user pandas matplotlib
EOF

read -r -p "Continuar? [s/N] " answer
case "$answer" in
  s|S|sim|SIM)
    ;;
  *)
    echo "Instalação cancelada."
    exit 0
    ;;
esac

sudo apt update
sudo apt install -y stress-ng sysstat procps python3 python3-pip time
python3 -m pip install --user pandas matplotlib

echo "[OK] Dependências instaladas."

