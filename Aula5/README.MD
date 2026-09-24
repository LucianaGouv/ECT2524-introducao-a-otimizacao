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
python3 resolver_tsp.py
```

O script baixa as quatro instâncias na pasta `instancias/`, usa uma thread por execução e fixa o limite do solver em 1800 segundos. Registre execuções MCF interrompidas por memória como impraticáveis no relatório.

## Ambiente de execução local usado:

Galaxy Book4 Ultra, Core i7, 32 GB de RAM.


