# Resumo dos Resultados

## Ambiente

- Run ID: `2026-05-23_16-39-31`
- Sistema operacional: Ubuntu 24.04.4 LTS
- Kernel: Linux-5.15.167.4-microsoft-standard-WSL2-x86_64-with-glibc2.39
- CPU lógica/vCPUs: 16
- Memória total aproximada: 15914 MB

## Configuração dos Testes

- Duração por cenário: 60 s
- Repetições: 1
- Cooldown: 15 s
- Método CPU solicitado: `matrixprod`
- Cenários: [1, 2, 4, 8, 16, 32]

## Tabela Consolidada

| processes | repetitions | cpu_used_mean | run_queue_mean | context_switches_mean | latency_p95_ms | bogo_ops_per_second_mean |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 6.050000 | 1.016667 | 677.683333 | 0.830579 | 1326.530000 |
| 2 | 1 | 12.950000 | 2.116667 | 622.066667 | 0.751633 | 2363.450000 |
| 4 | 1 | 25.000000 | 4.166667 | 729.366667 | 0.771029 | 4795.360000 |
| 8 | 1 | 49.983333 | 8.250000 | 964.166667 | 1.214494 | 9684.420000 |
| 16 | 1 | 99.916667 | 16.100000 | 1497.150000 | 23.899392 | 8200.380000 |
| 32 | 1 | 99.950000 | 32.150000 | 3327.733333 | 20.813545 | 8054.410000 |

## Gráficos Gerados

- `figures/cpu_vs_processes.png`
- `figures/memory_vs_processes.png`
- `figures/run_queue_vs_processes.png`
- `figures/context_switches_vs_processes.png`
- `figures/latency_vs_processes.png`
- `figures/throughput_vs_processes.png`

## Observações Técnicas

- Maior CPU média observada no cenário com 32 processo(s): 99.950000%.
- Maior fila média de execução no cenário com 32 processo(s): 32.150000.
- Maior latência p95 sintética no cenário com 16 processo(s): 23.899392 ms.
- O `stress-ng` foi usado como gerador padronizado de carga CPU-bound, não como benchmark absoluto.
- A latência representa uma tarefa sintética simples e deve ser interpretada comparativamente.

## Limitações

- A carga é sintética e não representa necessariamente uma aplicação real.
- Os resultados são específicos do ambiente executado.
- Processos de fundo, temperatura, frequência dinâmica de CPU e virtualização podem interferir.
- Se houver swap in/out relevante, a degradação pode envolver pressão de memória além da concorrência de CPU.
