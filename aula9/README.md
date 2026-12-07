# Aula 9 - Projeto Final da Unidade 2

Esta pasta implementa ILS e Simulated Annealing para o Problema do Caixeiro Viajante. O código usa as quatro instâncias TSPLIB compartilhadas em `../instancias/`.

## Execução

Com Python 3.10+ em Linux ou WSL, a partir desta pasta:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_experiments.py
.venv/bin/python gerar_relatorio.py
```

O primeiro script executa 10 réplicas por instância e método, com as sementes fixas de 1 a 10. Ele grava `resultados.csv`, `resumo.csv`, as curvas da primeira semente e os dados da máquina. O segundo usa esses arquivos para gerar os gráficos e o [relatório](relatorio.md).

Para testar uma execução:

```bash
.venv/bin/python tsp.py ../instancias/berlin52.tsp ils 1 2000
```

Os argumentos são a instância, o algoritmo (`ils` ou `sa`), a semente e o número de iterações.
