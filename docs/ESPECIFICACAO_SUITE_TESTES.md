# Especificação da Suíte de Testes

Este documento resume a especificação implementada neste repositório. A versão completa recebida no enunciado local está em `ESPECIFICACAO_SUITE_TESTES_TEMA2.md`.

## Objetivo

Gerar, coletar, processar e visualizar evidências experimentais sobre como diferentes quantidades de processos simultâneos afetam CPU, memória, saturação e responsividade em um ambiente Linux controlado.

## Cenários

Os cenários padrão usam 1, 2, 4, 8, 16 e 32 processos CPU-bound. O usuário pode adicionar 64 processos se o ambiente suportar.

## Coleta

Durante cada cenário, a suíte executa:

- `stress-ng` para carga CPU-bound.
- `vmstat` para CPU, memória, swap, fila de execução e context switches.
- `pidstat`, quando disponível, para dados por processo.
- `/usr/bin/time -v` para estatísticas do processo de carga.
- `latency_probe.py` para responsividade sintética.
- Coleta periódica de `/proc/loadavg`.

## Saídas

Cada execução gera logs brutos, CSVs processados, `summary.csv`, gráficos e um resumo Markdown em `results/<run_id>/`.

