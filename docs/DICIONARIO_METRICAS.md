# Dicionário de Métricas

| Campo | Origem | Significado | Relação com USE |
|---|---|---|---|
| `cpu_used_percent` | `vmstat` | Percentual estimado de CPU não ociosa | Utilização |
| `us` | `vmstat` | CPU em modo usuário | Utilização |
| `sy` | `vmstat` | CPU em modo kernel | Utilização |
| `id` | `vmstat` | CPU ociosa | Utilização inversa |
| `r` | `vmstat` | Processos executáveis ou esperando CPU | Saturação |
| `cs` | `vmstat` | Context switches por segundo | Saturação/sobrecarga |
| `swpd` | `vmstat` | Quantidade de swap usada | Saturação de memória |
| `si` | `vmstat` | Swap in por segundo | Saturação de memória |
| `so` | `vmstat` | Swap out por segundo | Saturação de memória |
| `elapsed_ms` | `latency_probe.py` | Latência da tarefa sintética | Responsividade |
| `bogo_ops_per_second` | `stress-ng` | Throughput sintético da carga | Resultado auxiliar |

