# Resumo dos Resultados

## Ambiente

- Run ID: `2026-05-23_16-14-15`
- Sistema operacional: Ubuntu 24.04.4 LTS
- Kernel: Linux-5.15.167.4-microsoft-standard-WSL2-x86_64-with-glibc2.39
- CPU lógica/vCPUs: 16
- Memória total aproximada: 15914 MB

## Configuração dos Testes

- Duração por cenário: 60 s
- Repetições: 3
- Cooldown: 15 s
- Método CPU solicitado: `matrixprod`
- Cenários: [1, 2, 4, 8, 16, 32]

## Tabela Consolidada

| processes | repetitions | cpu_used_mean | run_queue_mean | context_switches_mean | latency_p95_ms | bogo_ops_per_second_mean |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 6.066667 | 1.083333 | 683.077778 | 0.783277 | 1296.616667 |
| 2 | 3 | 12.977778 | 2.100000 | 642.527778 | 0.805484 | 2500.360000 |
| 4 | 3 | 25.000000 | 4.088889 | 731.344444 | 0.824578 | 4710.110000 |
| 8 | 3 | 49.988889 | 8.105556 | 959.333333 | 0.945292 | 9185.756667 |
| 16 | 3 | 99.911111 | 16.127778 | 1465.050000 | 25.163374 | 7983.836667 |
| 32 | 3 | 99.944444 | 32.155556 | 3315.516667 | 27.772283 | 8424.183333 |

## Gráficos Gerados

- `figures/cpu_vs_processes.png`
- `figures/memory_vs_processes.png`
- `figures/run_queue_vs_processes.png`
- `figures/context_switches_vs_processes.png`
- `figures/latency_vs_processes.png`
- `figures/throughput_vs_processes.png`

## Observações Técnicas

- Maior CPU média observada no cenário com 32 processo(s): 99.944444%.
- Maior fila média de execução no cenário com 32 processo(s): 32.155556.
- Maior latência p95 sintética no cenário com 32 processo(s): 27.772283 ms.
- O `stress-ng` foi usado como gerador padronizado de carga CPU-bound, não como benchmark absoluto.
- A latência representa uma tarefa sintética simples e deve ser interpretada comparativamente.

## Limitações

- A carga é sintética e não representa necessariamente uma aplicação real.
- Os resultados são específicos do ambiente executado.
- Processos de fundo, temperatura, frequência dinâmica de CPU e virtualização podem interferir.
- Se houver swap in/out relevante, a degradação pode envolver pressão de memória além da concorrência de CPU.
