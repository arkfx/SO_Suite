# Especificação da Suíte de Testes — Tema 2 de Sistemas Operacionais

**Tema:** Impacto da quantidade de processos simultâneos no desempenho do sistema  
**Objetivo do repositório:** implementar uma suíte de testes reprodutível para gerar, coletar, processar e visualizar evidências experimentais sobre como diferentes quantidades de processos simultâneos afetam CPU, memória, saturação e responsividade de um sistema Linux.

> Este documento foi escrito para servir como especificação técnica para implementação via Codex e posterior publicação em GitHub.

---

## 1. Contexto do trabalho

O trabalho da disciplina pede um estudo sobre o impacto da quantidade de processos simultâneos no desempenho do sistema operacional. A atividade prática exige executar cargas simultâneas e observar o comportamento do sistema em diferentes níveis de concorrência. As evidências esperadas incluem uso de CPU, memória, tempo de resposta e análise comparativa.

A primeira versão do trabalho recebeu críticas relacionadas à falta de rigor técnico. Portanto, esta suíte deve ser construída como um experimento controlado de avaliação de desempenho, com metodologia explícita, variáveis definidas, métricas justificadas, repetições, coleta automatizada e geração de resultados comparáveis.

---

## 2. Base metodológica

A suíte deve ser implementada com base em duas referências principais:

1. **Raj Jain — avaliação de desempenho de sistemas computacionais**  
   Usar como base para estruturar o experimento: definição de objetivo, fatores experimentais, níveis do fator, carga de trabalho, métricas, repetições, tratamento de dados e análise comparativa.

2. **Brendan Gregg — Método USE**  
   Usar como base para justificar a seleção das métricas de recursos computacionais. O método USE analisa recursos a partir de três dimensões:
   - **Utilization / Utilização**
   - **Saturation / Saturação**
   - **Errors / Erros**

Neste trabalho, a metodologia deve ser apresentada como:

> Avaliação experimental de desempenho baseada na abordagem de Raj Jain, com seleção e interpretação de métricas orientadas pelo método USE de Brendan Gregg.

---

## 3. Pergunta experimental

A suíte deve permitir responder à seguinte pergunta:

> Como o aumento da quantidade de processos simultâneos afeta a utilização da CPU, o consumo de memória, a saturação do sistema e a responsividade percebida em um ambiente Linux controlado?

---

## 4. Hipótese do experimento

A suíte deve ajudar a verificar a seguinte hipótese:

> À medida que a quantidade de processos simultâneos aumenta, o uso de CPU tende a crescer até atingir saturação. Após a quantidade de processos ultrapassar a capacidade paralela da CPU, o sistema passa a apresentar maior fila de execução, mais trocas de contexto, maior load average e piora na responsividade. O consumo de memória também tende a crescer conforme o número de processos ativos aumenta.

---

## 5. Escopo da suíte

A suíte deve:

- Gerar carga CPU-bound controlada usando `stress-ng`.
- Executar cenários com diferentes quantidades de processos simultâneos.
- Repetir cada cenário um número configurável de vezes.
- Coletar métricas com ferramentas de linha de comando.
- Registrar metadados do ambiente.
- Salvar logs brutos.
- Processar logs para CSVs consolidados.
- Calcular médias, medianas, desvio padrão e percentis.
- Gerar gráficos prontos para serem usados no relatório.
- Gerar um resumo em Markdown com os principais resultados.
- Ser executável em Linux, preferencialmente Ubuntu ou Debian.

A suíte não deve:

- Depender de interface gráfica.
- Exigir execução como root para rodar os testes.
- Usar stress test destrutivo ou agressivo por padrão.
- Alterar configurações permanentes do sistema.
- Instalar dependências automaticamente sem confirmação explícita.
- Usar resultados inventados ou fixos.

---

## 6. Ambiente recomendado

O ambiente recomendado é uma máquina virtual Linux, pois permite maior controle sobre CPU, RAM e interferências externas.

Configuração sugerida:

```text
Sistema operacional: Ubuntu Server ou Ubuntu Desktop LTS
vCPUs: 4
RAM: 4 GB ou 8 GB
Disco: 20 GB ou mais
Interface gráfica: opcional
Rede: não obrigatória após instalação das dependências
```

Também é possível rodar em WSL2, mas o relatório deve deixar claro que o WSL2 compartilha recursos com o Windows e pode sofrer interferências do host.

---

## 7. Ferramentas usadas

A suíte deve usar preferencialmente as seguintes ferramentas:

| Ferramenta | Função |
|---|---|
| `stress-ng` | Gerador padronizado de carga CPU-bound |
| `vmstat` | Coleta de CPU, memória, swap, fila de execução e context switches |
| `pidstat` | Coleta opcional por processo, CPU, memória e trocas de contexto |
| `/usr/bin/time -v` | Coleta de tempo, memória máxima residente e estatísticas do processo |
| `top` ou `htop` | Evidência visual complementar, não fonte principal dos dados |
| `lscpu` | Registro da CPU e quantidade de núcleos/vCPUs |
| `free` | Registro de memória antes/depois dos testes |
| `uname` | Registro do kernel e sistema operacional |
| `uptime` ou `/proc/loadavg` | Registro de load average |
| Python 3 | Processamento dos logs, cálculo estatístico e geração de gráficos |
| Bash | Orquestração dos testes |

Observação importante: o `stress-ng` deve ser usado como **gerador de carga padronizada**, não como benchmark absoluto. O próprio manual da ferramenta alerta que ela mede throughput, mas não foi projetada para ser uma suíte de benchmark precisa. Essa observação deve aparecer no relatório para demonstrar rigor técnico.

---

## 8. Variáveis do experimento

### 8.1 Variável independente

A variável independente é:

```text
Quantidade de processos simultâneos/stressors CPU-bound
```

### 8.2 Níveis do fator

Cenários obrigatórios:

```text
1, 2, 4, 8, 16, 32 processos
```

Cenário opcional, se a máquina suportar:

```text
64 processos
```

Justificativa:

> Os níveis foram escolhidos em progressão geométrica para observar o comportamento do sistema desde baixa concorrência até cenários de sobrecarga. Em uma máquina com 4 vCPUs, por exemplo, os cenários 1 e 2 ficam abaixo da capacidade paralela, o cenário 4 se aproxima do número de vCPUs, e os cenários 8, 16 e 32 representam disputa crescente pela CPU.

### 8.3 Variáveis dependentes

A suíte deve medir:

| Métrica | Tipo | Interpretação |
|---|---|---|
| Uso de CPU (%) | Utilização | Quanto da CPU está ocupada |
| CPU user time (`us`) | Utilização | Tempo em código de usuário |
| CPU system time (`sy`) | Utilização | Tempo em código do kernel |
| CPU idle (`id`) | Utilização inversa | Tempo ocioso da CPU |
| Fila de execução (`r`) | Saturação | Processos executando ou esperando CPU |
| Load average | Saturação | Carga média do sistema |
| Context switches (`cs`) | Sobrecarga/saturação | Alternância entre processos |
| Memória livre/disponível | Utilização | Pressão sobre RAM |
| Swap usada (`swpd`) | Saturação de memória | Uso de memória virtual |
| Swap in/out (`si`, `so`) | Saturação de memória | Atividade de troca com disco |
| Latência de resposta | Responsividade | Tempo para executar uma tarefa pequena durante a carga |
| Throughput do `stress-ng` | Resultado auxiliar | Operações por segundo da carga sintética |

### 8.4 Variáveis controladas

A suíte deve manter constantes:

- Sistema operacional.
- Configuração da VM.
- Quantidade de vCPUs.
- Quantidade de RAM.
- Método de carga do `stress-ng`.
- Duração dos testes.
- Intervalo de amostragem.
- Número de repetições.
- Pasta de saída.
- Ferramentas de coleta.
- Configuração de energia, sempre que possível.

---

## 9. Configuração padrão dos testes

A configuração padrão deve ser:

```text
Duração por cenário: 60 segundos
Repetições por cenário: 3
Intervalo de coleta: 1 segundo
Cooldown entre testes: 15 segundos
Cenários: 1, 2, 4, 8, 16, 32 processos
Método CPU do stress-ng: matrixprod ou matrix
```

Justificativa:

- **60 segundos** dá tempo suficiente para coletar várias amostras por cenário.
- **3 repetições** permitem calcular média e desvio padrão.
- **1 segundo de intervalo** oferece granularidade adequada sem gerar volume absurdo de dados.
- **Cooldown de 15 segundos** reduz efeitos de aquecimento, resíduos de carga e interferência entre execuções.
- **Progressão geométrica dos cenários** facilita observar escalabilidade e saturação.

---

## 10. Ordem de execução dos cenários

Para reduzir viés causado por aquecimento, cache, throttling térmico ou processos em segundo plano, a suíte deve alternar a ordem dos cenários entre repetições.

Exemplo:

```text
Repetição 1: 1, 2, 4, 8, 16, 32
Repetição 2: 32, 16, 8, 4, 2, 1
Repetição 3: 1, 2, 4, 8, 16, 32
```

A ordem deve ser registrada em um arquivo `manifest.json`.

---

## 11. Arquitetura esperada do repositório

O repositório deve seguir esta estrutura:

```text
so-tema2-processos/
├── README.md
├── LICENSE
├── Makefile
├── .gitignore
├── config/
│   ├── suite_config.example.env
│   └── scenarios.example.txt
├── docs/
│   ├── ESPECIFICACAO_SUITE_TESTES.md
│   ├── METODOLOGIA.md
│   ├── DICIONARIO_METRICAS.md
│   └── REFERENCIAS.md
├── scripts/
│   ├── install_dependencies.sh
│   ├── check_dependencies.sh
│   ├── collect_environment.sh
│   ├── run_suite.sh
│   ├── run_scenario.sh
│   ├── latency_probe.py
│   ├── parse_vmstat.py
│   ├── parse_pidstat.py
│   ├── parse_stress_ng.py
│   ├── summarize_results.py
│   ├── plot_results.py
│   ├── generate_markdown_report.py
│   └── validate_results.py
├── results/
│   ├── .gitkeep
│   └── README.md
├── report_assets/
│   ├── .gitkeep
│   └── README.md
└── examples/
    ├── sample_summary.csv
    └── sample_manifest.json
```

---

## 12. Contrato dos scripts

### 12.1 `scripts/check_dependencies.sh`

Função:

- Verificar se as dependências estão instaladas.
- Não instalar nada automaticamente.
- Retornar erro amigável se algo estiver faltando.

Deve verificar:

```text
bash
python3
stress-ng
vmstat
pidstat
/usr/bin/time
lscpu
free
uname
awk
sed
grep
```

Saída esperada:

```text
[OK] stress-ng encontrado
[OK] vmstat encontrado
[ERRO] pidstat não encontrado. Instale com: sudo apt install sysstat
```

---

### 12.2 `scripts/install_dependencies.sh`

Função:

- Instalar dependências em sistemas Debian/Ubuntu.
- Pedir confirmação antes de executar `sudo apt install`.

Comando esperado:

```bash
sudo apt update
sudo apt install -y stress-ng sysstat procps python3 python3-pip
python3 -m pip install --user pandas matplotlib
```

Este script deve ser opcional.

---

### 12.3 `scripts/collect_environment.sh`

Função:

- Coletar informações do ambiente antes da execução dos testes.
- Salvar tudo em `results/<run_id>/environment/`.

Arquivos esperados:

```text
environment/lscpu.txt
environment/free_before.txt
environment/uname.txt
environment/os_release.txt
environment/stress_ng_version.txt
environment/vmstat_version.txt
environment/pidstat_version.txt
environment/nproc.txt
environment/loadavg_before.txt
environment/metadata.json
```

`metadata.json` deve conter:

```json
{
  "run_id": "2026-05-23_18-40-00",
  "hostname": "vm-so-testes",
  "kernel": "Linux ...",
  "os": "Ubuntu ...",
  "cpu_count": 4,
  "memory_total_mb": 4096,
  "suite_version": "0.1.0",
  "started_at": "2026-05-23T18:40:00-03:00"
}
```

---

### 12.4 `scripts/run_suite.sh`

Função:

- Orquestrar a suíte inteira.
- Criar `run_id`.
- Coletar ambiente.
- Executar todos os cenários e repetições.
- Chamar parsers.
- Gerar CSV consolidado.
- Gerar gráficos.
- Gerar relatório Markdown resumido.

Interface esperada:

```bash
./scripts/run_suite.sh \
  --duration 60 \
  --repetitions 3 \
  --scenarios "1 2 4 8 16 32" \
  --cooldown 15 \
  --cpu-method matrixprod \
  --output results
```

Também deve aceitar:

```bash
./scripts/run_suite.sh --dry-run
./scripts/run_suite.sh --help
```

Comportamento do `--dry-run`:

- Mostrar os comandos que seriam executados.
- Não executar `stress-ng`.
- Não criar logs pesados.

---

### 12.5 `scripts/run_scenario.sh`

Função:

- Executar um cenário individual.
- Receber quantidade de processos, repetição e pasta de saída.
- Iniciar coletores em paralelo.
- Rodar `stress-ng`.
- Encerrar coletores corretamente.
- Salvar logs brutos.

Interface esperada:

```bash
./scripts/run_scenario.sh \
  --processes 8 \
  --rep 2 \
  --duration 60 \
  --cpu-method matrixprod \
  --output results/2026-05-23_18-40-00
```

Arquivos brutos esperados:

```text
raw/p08_r02_vmstat.txt
raw/p08_r02_pidstat.txt
raw/p08_r02_stress_ng.txt
raw/p08_r02_time.txt
raw/p08_r02_latency.csv
raw/p08_r02_loadavg.csv
raw/p08_r02_free_before.txt
raw/p08_r02_free_after.txt
```

Comando-base para carga:

```bash
/usr/bin/time -v stress-ng \
  --cpu "$N" \
  --cpu-method "$CPU_METHOD" \
  --timeout "${DURATION}s" \
  --metrics-brief
```

Observação: se `matrixprod` não estiver disponível na versão instalada do `stress-ng`, o script deve fazer fallback para `matrix` ou outro método CPU-bound documentado.

---

### 12.6 `scripts/latency_probe.py`

Função:

- Medir responsividade durante a execução da carga.
- A cada segundo, executar uma tarefa mínima e medir o tempo de resposta.

Tarefa mínima recomendada:

```bash
/bin/true
```

CSV esperado:

```csv
timestamp_iso,elapsed_ms,exit_code
2026-05-23T18:40:01.123456-03:00,1.42,0
2026-05-23T18:40:02.124111-03:00,2.01,0
```

Interface esperada:

```bash
python3 scripts/latency_probe.py \
  --interval 1 \
  --duration 60 \
  --output results/.../raw/p08_r02_latency.csv
```

Importante:

- A latência do `/bin/true` não representa toda a experiência do usuário.
- Ela deve ser tratada como uma métrica sintética e padronizada de responsividade do sistema.
- A interpretação deve ser comparativa entre cenários, não absoluta.

---

### 12.7 `scripts/parse_vmstat.py`

Função:

- Ler logs do `vmstat`.
- Ignorar a primeira linha de dados quando ela representar média desde o boot.
- Gerar CSV normalizado.

Entrada:

```text
raw/p08_r02_vmstat.txt
```

Saída:

```text
processed/p08_r02_vmstat.csv
```

Colunas esperadas:

```csv
sample_index,r,b,swpd,free,buff,cache,si,so,bi,bo,in,cs,us,sy,id,wa,st,cpu_used_percent
```

Regra:

```text
cpu_used_percent = 100 - id
```

Também salvar:

```text
cpu_user_percent = us
cpu_system_percent = sy
```

---

### 12.8 `scripts/parse_pidstat.py`

Função:

- Ler logs do `pidstat`, se disponíveis.
- Extrair uso de CPU por processo e context switches por processo, quando possível.

A suíte deve funcionar mesmo se `pidstat` não estiver disponível, mas deve registrar essa limitação.

---

### 12.9 `scripts/parse_stress_ng.py`

Função:

- Extrair métricas do `stress-ng`.
- Capturar pelo menos:
  - bogo ops
  - bogo ops/s real time
  - bogo ops/s user time
  - run time
  - user time
  - system time

Saída esperada:

```csv
processes,rep,stressor,bogo_ops,real_time_s,user_time_s,system_time_s,bogo_ops_per_second_real_time
```

Observação metodológica:

- `bogo_ops/s` deve ser usado apenas como métrica comparativa interna entre cenários executados no mesmo ambiente.
- Não usar como benchmark absoluto da máquina.

---

### 12.10 `scripts/summarize_results.py`

Função:

- Consolidar todos os CSVs processados.
- Calcular estatísticas por cenário.

Saída principal:

```text
processed/summary.csv
```

Colunas esperadas:

```csv
processes,repetitions,cpu_used_mean,cpu_used_median,cpu_used_std,cpu_used_p95,mem_free_mean_mb,run_queue_mean,run_queue_p95,context_switches_mean,context_switches_p95,swap_in_mean,swap_out_mean,latency_mean_ms,latency_median_ms,latency_p95_ms,loadavg_mean,bogo_ops_per_second_mean,bogo_ops_per_second_std
```

Também gerar:

```text
processed/all_samples.csv
processed/all_latency_samples.csv
processed/all_stress_ng_metrics.csv
```

---

### 12.11 `scripts/plot_results.py`

Função:

- Gerar gráficos a partir de `processed/summary.csv`.
- Usar `matplotlib`.
- Salvar em PNG.

Gráficos obrigatórios:

```text
figures/cpu_vs_processes.png
figures/memory_vs_processes.png
figures/run_queue_vs_processes.png
figures/context_switches_vs_processes.png
figures/latency_vs_processes.png
figures/throughput_vs_processes.png
```

Características:

- Eixo X: quantidade de processos.
- Eixo Y: métrica correspondente.
- Usar barras de erro quando houver desvio padrão.
- Título claro.
- Nome dos eixos em português.
- Fonte legível.
- Salvar também em SVG, se possível.

---

### 12.12 `scripts/generate_markdown_report.py`

Função:

- Gerar um relatório resumido em Markdown com os principais achados.

Saída:

```text
results/<run_id>/RESUMO_RESULTADOS.md
```

O arquivo deve conter:

```text
# Resumo dos Resultados

## Ambiente

## Configuração dos Testes

## Tabela Consolidada

## Gráficos Gerados

## Observações Técnicas

## Limitações
```

Este arquivo não substitui o relatório acadêmico final, mas serve como base para escrever a seção de Resultados e Discussão.

---

### 12.13 `scripts/validate_results.py`

Função:

- Verificar se os resultados fazem sentido.
- Detectar arquivos faltando.
- Verificar se todos os cenários têm o número correto de repetições.
- Alertar se a coleta parece inválida.

Validações mínimas:

```text
- summary.csv existe.
- Todos os cenários configurados aparecem no summary.csv.
- Cada cenário possui N repetições.
- Nenhum CSV está vazio.
- CPU média está entre 0 e 100.
- Latências são positivas.
- Duração aproximada dos logs é compatível com a duração configurada.
- Se swap in/out for muito alto, registrar alerta metodológico.
```

Exemplo de alerta:

```text
[ALERTA] O cenário com 32 processos apresentou swap_out médio elevado. Isso pode indicar pressão de memória e deve ser discutido como limitação ou efeito secundário.
```

---

## 13. Formato do diretório de resultados

Cada execução completa deve criar uma pasta única:

```text
results/2026-05-23_18-40-00/
├── manifest.json
├── environment/
├── raw/
├── processed/
├── figures/
└── RESUMO_RESULTADOS.md
```

### 13.1 `manifest.json`

Deve conter:

```json
{
  "run_id": "2026-05-23_18-40-00",
  "duration_seconds": 60,
  "repetitions": 3,
  "cooldown_seconds": 15,
  "cpu_method": "matrixprod",
  "scenarios": [1, 2, 4, 8, 16, 32],
  "execution_order": {
    "1": [1, 2, 4, 8, 16, 32],
    "2": [32, 16, 8, 4, 2, 1],
    "3": [1, 2, 4, 8, 16, 32]
  },
  "methodology": {
    "performance_evaluation": "Raj Jain",
    "metrics_selection": "Brendan Gregg USE Method"
  }
}
```

---

## 14. Dicionário de métricas

Criar `docs/DICIONARIO_METRICAS.md` com esta tabela:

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

---

## 15. Interpretação esperada dos resultados

A suíte deve produzir dados que permitam discutir:

### 15.1 CPU

Espera-se que o uso de CPU aumente conforme o número de processos aumenta, até próximo da saturação.

Em uma VM com 4 vCPUs:

```text
1 processo  -> CPU parcialmente usada
2 processos -> maior uso, ainda com folga
4 processos -> uso próximo da capacidade paralela
8+ processos -> CPU saturada, processos disputando tempo
```

### 15.2 Fila de execução

A coluna `r` do `vmstat` deve crescer quando há mais processos prontos do que núcleos disponíveis.

Interpretação:

```text
r <= número de vCPUs   -> carga administrável
r > número de vCPUs    -> saturação de CPU
r muito maior que vCPUs -> sobrecarga clara
```

### 15.3 Context switches

O número de context switches tende a aumentar com mais processos, pois o escalonador precisa alternar entre mais tarefas.

A análise deve evitar afirmar que todo context switch é ruim. O ponto correto é:

> Context switches são necessários para multitarefa, mas seu aumento pode indicar maior sobrecarga de escalonamento quando o sistema está sob alta concorrência.

### 15.4 Memória

Como o teste principal é CPU-bound, a memória não deve ser o gargalo principal. Ainda assim, a suíte deve registrar memória livre, memória disponível e swap para garantir que a degradação observada seja causada principalmente por CPU e não por pressão de memória.

Se houver uso relevante de swap, o relatório deve apontar isso como fator de interferência.

### 15.5 Responsividade

A latência do probe deve aumentar em cenários mais saturados.

Interpretação correta:

> A métrica de latência representa uma tarefa sintética simples executada durante a carga. Ela serve como indicador comparativo da responsividade do sistema entre os cenários, não como medida absoluta da experiência do usuário.

### 15.6 Throughput

O throughput do `stress-ng` pode aumentar até certo ponto e depois estabilizar ou cair, dependendo do overhead de escalonamento.

Interpretação esperada:

> O aumento de processos pode melhorar a ocupação da CPU até o limite dos núcleos disponíveis. Após esse limite, novos processos aumentam a disputa por CPU, mas não necessariamente aumentam o throughput total.

---

## 16. Requisitos funcionais

A suíte deve cumprir os seguintes requisitos:

### RF01 — Verificação de dependências

Deve verificar dependências antes de executar qualquer teste.

### RF02 — Coleta de ambiente

Deve registrar informações do ambiente de execução.

### RF03 — Execução configurável

Deve permitir configurar:

```text
cenários
duração
repetições
cooldown
método CPU
pasta de saída
```

### RF04 — Execução reprodutível

Deve registrar a configuração usada em `manifest.json`.

### RF05 — Coleta paralela

Durante cada cenário, deve executar em paralelo:

```text
stress-ng
vmstat
pidstat, se disponível
latency_probe.py
coleta de load average
```

### RF06 — Logs brutos

Deve salvar todos os logs brutos sem sobrescrever execuções anteriores.

### RF07 — Processamento automático

Deve converter logs brutos para CSVs processados.

### RF08 — Consolidação

Deve gerar `summary.csv` com estatísticas por cenário.

### RF09 — Gráficos

Deve gerar gráficos prontos para relatório.

### RF10 — Validação

Deve detectar inconsistências e avisar o usuário.

### RF11 — Documentação

Deve ter README claro explicando como instalar, rodar e interpretar os resultados.

---

## 17. Requisitos não funcionais

### RNF01 — Reprodutibilidade

Qualquer pessoa com Linux e as dependências instaladas deve conseguir reproduzir os testes.

### RNF02 — Segurança operacional

A suíte deve evitar configurações agressivas por padrão. Não deve usar stressors de disco, memória extrema ou opções perigosas sem ação explícita do usuário.

### RNF03 — Clareza

Mensagens de terminal devem ser claras e indicar o que está acontecendo.

### RNF04 — Portabilidade

A suíte deve funcionar em Ubuntu/Debian. Compatibilidade com outras distribuições é desejável, mas não obrigatória.

### RNF05 — Baixa interferência

A própria suíte deve consumir o mínimo possível além da carga gerada.

### RNF06 — Separação entre bruto e processado

Logs brutos nunca devem ser modificados. Dados processados devem ficar em outra pasta.

---

## 18. Makefile esperado

Criar um `Makefile` com os comandos:

```makefile
check:
	bash scripts/check_dependencies.sh

install:
	bash scripts/install_dependencies.sh

run:
	bash scripts/run_suite.sh --duration 60 --repetitions 3 --scenarios "1 2 4 8 16 32" --cooldown 15 --cpu-method matrixprod --output results

dry-run:
	bash scripts/run_suite.sh --dry-run

validate:
	python3 scripts/validate_results.py --results results

plots:
	python3 scripts/plot_results.py --input results/latest/processed/summary.csv --output results/latest/figures

clean:
	find results -mindepth 1 ! -name '.gitkeep' -exec rm -rf {} +
```

Opcionalmente, criar um symlink `results/latest` apontando para a última execução.

---

## 19. README esperado

O `README.md` do repositório deve explicar:

```text
- Tema do trabalho.
- Objetivo da suíte.
- Base metodológica.
- Dependências.
- Como instalar.
- Como executar.
- Como interpretar os resultados.
- Estrutura do repositório.
- Limitações.
```

Exemplo mínimo de uso:

```bash
make check
make install
make run
```

Ou manualmente:

```bash
./scripts/run_suite.sh \
  --duration 60 \
  --repetitions 3 \
  --scenarios "1 2 4 8 16 32" \
  --cooldown 15 \
  --cpu-method matrixprod \
  --output results
```

---

## 20. `.gitignore` esperado

O `.gitignore` deve evitar versionar resultados pesados por padrão:

```gitignore
__pycache__/
*.pyc
.env
.venv/
results/*
!results/.gitkeep
*.log
.DS_Store
```

Observação: se o grupo quiser publicar os resultados finais no GitHub, deve copiar apenas os arquivos selecionados para uma pasta como `report_assets/` ou remover temporariamente a regra dos resultados.

---

## 21. Critérios de aceite da implementação

A implementação será considerada pronta quando:

```text
[ ] make check funciona.
[ ] make run executa todos os cenários.
[ ] Uma pasta results/<run_id>/ é criada.
[ ] O manifest.json é gerado.
[ ] Os arquivos de ambiente são coletados.
[ ] Existem logs brutos para cada cenário e repetição.
[ ] Existem CSVs processados.
[ ] O arquivo summary.csv é gerado.
[ ] Pelo menos 5 gráficos são gerados.
[ ] O RESUMO_RESULTADOS.md é gerado.
[ ] validate_results.py não aponta erro crítico.
[ ] O README explica como reproduzir o experimento.
```

---

## 22. Sugestão de fluxo de uso real

### 22.1 Preparação

```bash
git clone <repo>
cd so-tema2-processos
make check
make install
```

### 22.2 Execução completa

```bash
make run
```

### 22.3 Validação

```bash
make validate
```

### 22.4 Conferir resultados

```bash
ls results/latest
cat results/latest/RESUMO_RESULTADOS.md
```

### 22.5 Usar no relatório

Copiar para o relatório:

```text
processed/summary.csv
figures/cpu_vs_processes.png
figures/run_queue_vs_processes.png
figures/latency_vs_processes.png
figures/context_switches_vs_processes.png
figures/throughput_vs_processes.png
```

---

## 23. Cuidados metodológicos

A implementação deve reforçar estes pontos:

1. **Prints não são dados principais.**  
   Prints de `htop` e `top` são evidências visuais complementares.

2. **Dados principais vêm de logs.**  
   A análise quantitativa deve usar `vmstat`, `pidstat`, `stress-ng`, `/usr/bin/time` e o probe de latência.

3. **Cada cenário deve ser repetido.**  
   Uma única execução pode ser afetada por ruído do sistema.

4. **O ambiente deve ser registrado.**  
   Sem registrar CPU, RAM, kernel e versão das ferramentas, o experimento perde reprodutibilidade.

5. **O `stress-ng` não deve ser vendido como benchmark absoluto.**  
   Ele é gerador padronizado de carga. Os resultados são comparativos dentro do mesmo ambiente.

6. **Cenários com swap devem ser analisados com cuidado.**  
   Se a swap aparecer, a degradação pode não ser apenas por concorrência de CPU.

7. **A carga deve ser a mesma para todos os cenários.**  
   A única coisa que deve variar é a quantidade de processos.

---

## 24. Limitações que devem aparecer no relatório

A suíte deve gerar dados suficientes para o relatório mencionar limitações como:

- O experimento usa carga sintética CPU-bound, não uma aplicação real.
- Os resultados são específicos do ambiente testado.
- A VM pode introduzir overhead de virtualização.
- Temperatura, frequência dinâmica da CPU e processos de fundo podem interferir.
- O `stress-ng` não é benchmark absoluto.
- A latência medida é sintética e comparativa.

Essas limitações não enfraquecem o trabalho; pelo contrário, mostram maturidade técnica.

---

## 25. Trecho metodológico pronto para o relatório

Este trecho pode ser usado posteriormente no relatório acadêmico:

> A metodologia deste trabalho foi baseada em princípios de avaliação experimental de desempenho de sistemas computacionais, conforme a abordagem proposta por Raj Jain. O experimento foi definido como um teste de um fator, em que a variável independente é a quantidade de processos simultâneos e as variáveis dependentes são métricas de utilização, saturação e responsividade do sistema. Para a seleção e interpretação das métricas, foi utilizado o método USE de Brendan Gregg, que orienta a análise de recursos computacionais a partir de utilização, saturação e erros. A carga de trabalho foi gerada com a ferramenta stress-ng, utilizada como gerador padronizado de carga CPU-bound, e não como benchmark absoluto. Cada cenário foi repetido três vezes, mantendo constantes o ambiente, a duração do teste, o método de carga e as ferramentas de coleta.

---

## 26. Referências sugeridas

Usar no relatório acadêmico e na documentação do repositório:

```text
JAIN, Raj. The Art of Computer Systems Performance Analysis: Techniques for Experimental Design, Measurement, Simulation, and Modeling. New York: Wiley, 1991.

GREGG, Brendan. Systems Performance: Enterprise and the Cloud. 2. ed. Boston: Addison-Wesley, 2020.

GREGG, Brendan. The USE Method. Disponível em: https://www.brendangregg.com/usemethod.html. Acesso em: 23 maio 2026.

KING, Colin Ian. stress-ng manual page. Ubuntu Manpages. Disponível em: https://manpages.ubuntu.com/. Acesso em: 23 maio 2026.

MICHAEL KERRISK. vmstat(8) Linux manual page. man7.org. Disponível em: https://man7.org/linux/man-pages/man8/vmstat.8.html. Acesso em: 23 maio 2026.
```

---

## 27. Prompt curto para o Codex

Caso seja útil, este é um prompt direto para entregar ao Codex junto com este documento:

```text
Implemente a suíte de testes descrita em docs/ESPECIFICACAO_SUITE_TESTES.md.

Priorize primeiro:
1. Estrutura do repositório.
2. check_dependencies.sh.
3. collect_environment.sh.
4. run_suite.sh.
5. run_scenario.sh.
6. latency_probe.py.
7. parse_vmstat.py.
8. summarize_results.py.
9. plot_results.py.
10. README.md.

A suíte deve funcionar em Ubuntu/Debian, usar stress-ng como gerador de carga CPU-bound, coletar métricas com vmstat/pidstat/time, salvar logs brutos, gerar CSVs processados, summary.csv, gráficos e um resumo Markdown.

Não invente resultados. Não use dados fixos. Não dependa de interface gráfica. Não exija root para executar os testes. Inclua tratamento de erro e mensagens claras.
```

---

## 28. Observação final

Esta suíte deve produzir evidências compatíveis com o Tema 2 do trabalho: uso de CPU, memória, tempo de resposta e análise comparativa. O foco não é demonstrar que “mais processos sempre é pior”, mas sim mostrar que existe um limite prático de concorrência a partir do qual o sistema passa a apresentar saturação e perda de responsividade.

O resultado ideal do repositório é permitir que qualquer pessoa execute:

```bash
make run
```

E obtenha automaticamente:

```text
logs brutos
CSVs processados
tabela consolidada
gráficos
resumo em Markdown
informações do ambiente
```

A partir disso, o grupo consegue escrever o relatório com muito mais rigor técnico e menos cara de “abrimos o htop e torcemos pelo caos”.
