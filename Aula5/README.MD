# Aula 5 - TSP: MTZ e Fluxo Multi-Produto

## Arquivos

- `tsp_mtz.mod`: formulação Miller-Tucker-Zemlin.
- `tsp_mcf.mod`: formulação de fluxo de mercadorias multi-produto.
- `resolver_tsp.py`: leitor TSPLIB, execução das oito combinações e geração de `resultados.csv`.
- `relatorio.md`: tabela de resultados e roteiro da análise.

## Preparação no notebook

Execute esta célula antes de importar ou executar `resolver_tsp.py`. Ela instala o pacote Python, habilita a licença acadêmica e disponibiliza o HiGHS, solver usado por padrão no script.

```python
%pip install -q amplpy

from amplpy import ampl_notebook

ampl_notebook(
	modules=["highs", "gurobi", "xpress", "cplex"],
	license_uuid="499a8852-4e10-4d0b-a0b7-e45ad6f0c1b2",
)
```

Para uma execução apenas com HiGHS, que evita baixar módulos comerciais, use `modules=["highs"]`. O script ativa a mesma licença diretamente e pressupõe que o solver selecionado já esteja instalado.

## Execução

Em um notebook, execute:

```python
%run resolver_tsp.py
```

Em um terminal com ambiente Python não gerenciado pelo sistema, execute:

```bash
python3 -m pip install amplpy
python3 resolver_tsp.py --tempo 1800 --saida resultados_1800s.csv
```

Esse é o comando da execução oficial da atividade: aplica o limite de 1800 segundos a cada combinação e grava os resultados em `resultados_1800s.csv`.

Para uma repetição curta, com 120 segundos por combinação e arquivo separado, execute:

```bash
python3 resolver_tsp.py --tempo 120 --saida resultados_120s.csv
```

Essa bateria curta serve apenas para diagnóstico e teste da coleta de métricas; ela não substitui a execução oficial de 1800 segundos.

O script baixa as quatro instâncias na pasta `instancias/`, usa uma thread por execução e fixa o limite padrão do solver em 1800 segundos. O CSV é atualizado ao final de cada combinação, inclusive quando o HiGHS atinge o limite de tempo.
Registre execuções MCF interrompidas por memória como impraticáveis no relatório.

## Métricas coletadas

Cada linha do CSV corresponde a uma combinação de instância e formulação.

- `LB` (lower bound): limitante inferior para o custo da melhor rota. Em um	problema de minimização, vale $LB \leq z^*$, em que $z^*$ é o ótimo.
- `UB` (upper bound): custo da melhor rota viável encontrada pelo solver. Vale $z^* \leq UB$; fica vazio se o solver ainda não encontrou uma rota viável.
- `GAP (%)`: diferença relativa entre LB e UB. GAP igual a `0` comprova que a solução encontrada é ótima.
- `tempo_s`: tempo, em segundos, gasto pelo solver naquela combinação. O tempo de criação do modelo MCF pode ocorrer antes dessa contagem.
- `status`: `solved` indica otimalidade comprovada; `limit` indica que o limite	de tempo foi atingido; `impraticavel` indica que a execução foi interrompida por memória ou outro erro antes de uma resolução útil.
- `observacao`: mensagem de erro ou sintoma registrado quando uma execução é classificada como impraticável.

## Ambiente de execução local usado

Galaxy Book4 Ultra, Core i7 e 32 GB de RAM física. As execuções foram feitas no WSL2, configurado com 16 GB de memória disponível; esse é o limite relevante para o consumo de memória das formulações MCF.


