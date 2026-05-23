# Suite de Testes - Tema 2 de Sistemas Operacionais

Este repositório implementa uma suíte reprodutível para estudar o impacto da quantidade de processos simultâneos no desempenho de um sistema Linux. O tema corresponde ao trabalho prático sobre execução concorrente de processos e seus efeitos em CPU, memória, saturação e responsividade.

A metodologia segue uma avaliação experimental de desempenho inspirada em Raj Jain, com seleção e interpretação de métricas orientadas pelo método USE de Brendan Gregg. O `stress-ng` é usado como gerador padronizado de carga CPU-bound, não como benchmark absoluto da máquina.

## O que a suíte mede

- Utilização de CPU por `vmstat`.
- CPU em modo usuário e kernel.
- Fila de execução e load average.
- Context switches.
- Memória livre, swap in e swap out.
- Latência sintética de resposta usando `/bin/true`.
- Throughput auxiliar reportado pelo `stress-ng`.

## Dependências

Em Ubuntu/Debian, as principais dependências são:

```bash
stress-ng
sysstat
procps
python3
python3-pip
matplotlib
```

Verifique o ambiente antes de executar:

```bash
make check
```

Se os arquivos vierem de um ZIP e não preservarem permissões de execução, o `make` ainda chama os scripts com `bash`/`python3`. Para uso direto com `./scripts/...`, aplique:

```bash
chmod +x scripts/*.sh scripts/*.py
```

Para instalar em Ubuntu/Debian:

```bash
make install
```

O script de instalação pede confirmação antes de usar `sudo apt`.

## Execução

Execução padrão:

```bash
make run
```

Execução manual equivalente:

```bash
bash scripts/run_suite.sh \
  --duration 60 \
  --repetitions 3 \
  --scenarios "1 2 4 8 16 32" \
  --cooldown 15 \
  --cpu-method matrixprod \
  --output results
```

Para conferir o que seria executado sem iniciar o `stress-ng`:

```bash
make dry-run
```

## Resultados

Cada execução cria uma pasta única:

```text
results/<run_id>/
├── manifest.json
├── environment/
├── raw/
├── processed/
├── figures/
└── RESUMO_RESULTADOS.md
```

O link `results/latest` aponta para a execução mais recente quando o sistema suporta links simbólicos.

Valide os resultados com:

```bash
make validate
```

## Interpretação

O aumento no número de processos deve ser interpretado comparando os cenários entre si, sempre no mesmo ambiente. Em uma VM com 4 vCPUs, por exemplo, 1 e 2 processos tendem a ficar abaixo da capacidade paralela, 4 processos se aproximam do limite de CPU, e 8, 16 e 32 processos tendem a mostrar disputa crescente por tempo de processador.

A latência coletada representa uma tarefa sintética simples. Ela ajuda a comparar responsividade entre cenários, mas não substitui uma medição completa de experiência de usuário.

## Limitações

- A carga é sintética e CPU-bound.
- Os resultados são específicos do ambiente testado.
- Máquinas virtuais e WSL2 podem sofrer interferência do host.
- Frequência dinâmica de CPU, temperatura e processos de fundo podem influenciar os dados.
- O `stress-ng` não deve ser usado aqui como benchmark absoluto.
- Se houver swap relevante, a análise deve considerar pressão de memória como fator de interferência.

## Estrutura

```text
config/         Configurações de exemplo.
docs/           Metodologia, dicionário de métricas e referências.
scripts/        Orquestração, coleta, processamento e validação.
results/        Saída das execuções.
report_assets/  Espaço para copiar gráficos ou tabelas finais do relatório.
examples/       Exemplos pequenos de manifesto e resumo.
```
