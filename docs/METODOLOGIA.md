# Metodologia

Esta suíte implementa uma avaliação experimental de desempenho baseada na abordagem de Raj Jain. O experimento é organizado como um teste de um fator: a quantidade de processos simultâneos CPU-bound. Os níveis padrão são 1, 2, 4, 8, 16 e 32 processos.

As métricas foram escolhidas com apoio do método USE de Brendan Gregg:

- Utilização: CPU usada, CPU em modo usuário/kernel, memória livre.
- Saturação: fila de execução, load average, context switches, swap in/out.
- Erros ou efeitos anômalos: uso relevante de swap, coletas incompletas e falhas de ferramentas.

Cada cenário é repetido por padrão três vezes. A ordem dos cenários alterna entre repetições para reduzir viés de aquecimento, cache, throttling térmico e interferência de processos em segundo plano.

O `stress-ng` é usado como gerador padronizado de carga CPU-bound. Seus valores de bogo ops são tratados apenas como throughput comparativo interno entre cenários executados no mesmo ambiente.

## Configuração padrão

```text
Duração por cenário: 60 segundos
Repetições: 3
Intervalo de coleta: 1 segundo
Cooldown: 15 segundos
Cenários: 1, 2, 4, 8, 16, 32 processos
Método CPU: matrixprod, com fallback para matrix
```

## Limitações metodológicas

- A carga é sintética, não uma aplicação real.
- Os resultados dependem do ambiente.
- VMs e WSL2 podem ter interferência do host.
- Frequência dinâmica, temperatura e processos de fundo podem afetar as medições.
- A latência medida por `/bin/true` é sintética e comparativa.

