# Metaheurísticas para o Problema do Caixeiro Viajante (TSPLIB)

**Disciplina:** Unidade 2 — Projeto Final (UFRN)

**Integrantes:** Luciana Gouveia Machado, Vanessa Freitas de Sousa e Rafael Goulart M. Guimarães

**Instâncias avaliadas:** berlin52, kroA100, ch150, kroA200

## 1. Problema
O TSP modela a ordem de visitas em aplicações como roteirização de entregas e trajetos industriais. Dado um conjunto de n cidades com distâncias euclidianas arredondadas (EUC_2D da biblioteca TSPLIB de Reinelt), encontrar o ciclo hamiltoniano de menor custo. O problema é NP-difícil; as instâncias usadas têm ótimo conhecido, o que permite medir o gap (%) = 100 × (custo − ótimo) / ótimo. A rota é uma permutação das cidades, com retorno implícito à primeira.

## 2. Algoritmos
O [solver em Python](tsp.py) usa o gerador pseudoaleatório xorshift64* inicializado pela semente. O Numba acelera as rotinas de busca, e as matrizes e rotas são armazenadas em arrays NumPy.

**ILS (Iterated Local Search).** Solução inicial por vizinho mais próximo a partir de uma cidade sorteada. A busca local aplica melhorias 2-opt durante a varredura e reinicia após a primeira melhoria Or-opt (segmentos de 1 a 3 cidades, com inversão), até esgotar ambas as vizinhanças; perturbação *double-bridge*; critério de aceitação "melhor ou igual". Parâmetro: número de perturbações.

**SA (Simulated Annealing).** Solução inicial aleatória; vizinhança 2-opt (inversão de segmento); aceitação de Metropolis; temperatura inicial T0 = média dos deltas positivos entre 2.000 tentativas de amostragem 2-opt (pares inválidos são descartados). Na ausência de deltas positivos, usa 10% do custo médio das arestas da rota inicial; resfriamento geométrico até T = 0,05; ao final, uma busca local 2-opt/Or-opt sobre a melhor solução. Parâmetro: número de tentativas de movimento, incluindo propostas inválidas.

## 3. Protocolo experimental
- 10 réplicas por instância e algoritmo, sementes fixas 1 a 10 (reprodutível).
- Orçamentos: ILS = 2000 perturbações em todas as instâncias; SA = 2 milhões (berlin52), 5 milhões (kroA100), 10 milhões (ch150) e 20 milhões (kroA200) de movimentos.
- A parada por número fixo de tentativas evita que a velocidade da máquina determine o número de iterações. O ILS usa o mesmo número de perturbações em todas as instâncias. O orçamento do SA aumenta com o tamanho da instância para dar mais tempo de exploração a espaços de busca maiores.
- Máquina dos experimentos: Intel(R) Core(TM) Ultra 7 155H, 15.6 GiB de RAM visível, Ubuntu 24.04.3 LTS (6.6.87.2-microsoft-standard-WSL2).
- Métricas: melhor, média, pior, desvio padrão, gap, nº de réplicas que atingem o ótimo, tempo de CPU.
- Todo tour retornado é recalculado e validado pelo programa antes da saída.

## 4. Resultados

O gap best usa o menor custo entre as dez réplicas. O gap médio usa a média dos custos finais. O desvio padrão é amostral. Os tempos medem CPU durante a busca, incluindo a rota inicial e o refinamento. O carregamento da instância e o aquecimento do Numba ocorrem antes da medição.

| Instância | Algoritmo | Ótimo | Melhor | Média | Pior | DP | Gap best (%) | Gap médio (%) | Ótimos atingidos | Tempo médio (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| berlin52 | ILS | 7542 | 7542 | 7542 | 7542 | 0.0 | 0.0 | 0.0 | 10/10 | 0.123 |
| berlin52 | SA | 7542 | 7542 | 7565.3 | 7775 | 73.7 | 0.0 | 0.31 | 9/10 | 0.058 |
| kroA100 | ILS | 21282 | 21282 | 21282 | 21282 | 0.0 | 0.0 | 0.0 | 10/10 | 0.524 |
| kroA100 | SA | 21282 | 21282 | 21376 | 21577 | 96.6 | 0.0 | 0.44 | 1/10 | 0.149 |
| ch150 | ILS | 6528 | 6528 | 6530.1 | 6549 | 6.6 | 0.0 | 0.03 | 9/10 | 1.223 |
| ch150 | SA | 6528 | 6563 | 6585.9 | 6644 | 26.3 | 0.54 | 0.89 | 0/10 | 0.297 |
| kroA200 | ILS | 29368 | 29368 | 29370.8 | 29382 | 5.9 | 0.0 | 0.01 | 8/10 | 2.409 |
| kroA200 | SA | 29368 | 29542 | 29743.8 | 30235 | 205.3 | 0.59 | 1.28 | 0/10 | 0.602 |

![Convergência](convergencia.png)

![Distribuição dos custos finais](boxplot.png)

![Melhor tour](melhor_tour.png)

## 5. Discussão
- **berlin52**: ILS obteve gap médio de 0.0% (melhor 7542) e SA 0.31% (melhor 7542); o ILS atingiu o ótimo em 10/10 réplicas e o SA em 9/10.
- **kroA100**: ILS obteve gap médio de 0.0% (melhor 21282) e SA 0.44% (melhor 21282); o ILS atingiu o ótimo em 10/10 réplicas e o SA em 1/10.
- **ch150**: ILS obteve gap médio de 0.03% (melhor 6528) e SA 0.89% (melhor 6563); o ILS atingiu o ótimo em 9/10 réplicas e o SA em 0/10.
- **kroA200**: ILS obteve gap médio de 0.01% (melhor 29368) e SA 1.28% (melhor 29542); o ILS atingiu o ótimo em 8/10 réplicas e o SA em 0/10.
- **Custo computacional**: com os orçamentos adotados, o SA gasta menos tempo de CPU que o ILS em todas as instâncias (ex.: kroA200 0.602 s contra 2.409 s), portanto a comparação é por orçamento de iterações, não por tempo igual.

O ILS repetiu o ótimo em todas as sementes nas duas instâncias menores, mas variou nas duas maiores. O SA atingiu o ótimo em ambas as menores, porém em kroA100 apenas uma semente chegou a esse custo. Em kroA200, o SA também apresentou a maior dispersão entre sementes. O custo das varreduras de busca local foi a principal dificuldade de escala do ILS.

## 6. Limitações
- Parâmetros (T0, taxa de resfriamento, tipo de perturbação) não foram ajustados por busca sistemática.
- Orçamentos de iterações foram fixados a priori, não por tempo de relógio idêntico entre algoritmos.
- A busca local do ILS usa varredura completa O(n²) por passagem (sem listas de vizinhos), o que limita a escala.

## 7. Conclusão

A comparação reúne 80 rotas validadas. O ILS chegou ao ótimo conhecido nas quatro instâncias. O SA usou menos tempo de CPU nos orçamentos definidos e obteve gaps médios maiores nas quatro. A maior diferença ocorreu em kroA200, com gap médio de 0,01% para o ILS e 1,28% para o SA.

## 8. Reprodução
```
python3 -m pip install -r requirements.txt
python3 run_experiments.py
python3 gerar_relatorio.py
```
