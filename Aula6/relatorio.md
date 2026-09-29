# Aula 6 - Heurísticas para o TSP

## Resultados

Os valores desta tabela são gerados por `heuristicas_tsp.py`, com 30 execuções
da construção aleatória por instância. O GAP é calculado em relação ao ótimo
conhecido da TSPLIB.

| Instância | n | Ótimo | NN cidade 1 custo | NN cidade 1 GAP (%) | NN cidade 1 tempo (s) | NN multi-start custo | NN multi-start GAP (%) | NN multi-start tempo (s) | Aleatória custo médio | Aleatória desvio padrão | Aleatória melhor custo | Aleatória melhor GAP (%) | Aleatória tempo total (s) | Aleatória tempo médio (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| berlin52 | 52 | 7542 | 8980 | 19.07 | 0.000290 | 8181 | 8.47 | 0.016828 | 29822.27 | 1866.20 | 25860 | 242.88 | 0.000902 | 0.0301 |
| kroA100 | 100 | 21282 | 27807 | 30.66 | 0.000843 | 24698 | 16.05 | 0.059267 | 168931.27 | 7334.87 | 155458 | 630.47 | 0.000785 | 0.0262 |
| ch150 | 150 | 6528 | 8191 | 25.47 | 0.003936 | 7113 | 8.96 | 0.244139 | 54010.70 | 1529.41 | 51078 | 682.44 | 0.001309 | 0.0436 |
| kroA200 | 200 | 29368 | 35859 | 22.10 | 0.002939 | 34543 | 17.62 | 0.510705 | 338205.03 | 12867.33 | 314985 | 972.54 | 0.001445 | 0.0482 |

## Ambiente computacional

Os testes foram executados em um Galaxy Book4 Ultra com processador Intel Core
Ultra 7 155H. O WSL2 reportou 11 núcleos por socket e 22 CPUs lógicas; foram
usadas execuções sequenciais de uma thread. A máquina possui 32 GB de RAM
física, e o WSL2 disponibilizou 15 GiB durante as execuções. O sistema
operacional foi WSL2 sobre Windows. A implementação usa Python 3.12.3 e somente
a biblioteca padrão.

Para comparação com a Aula 5, foi usado o solver HiGHS 1.15.1, também com uma
thread, nas formulações MTZ e MCF.

## Análise

O vizinho mais próximo produziu rotas viáveis em todas as instâncias, mas não
atingiu os ótimos conhecidos. Partindo apenas da cidade 1, os GAPs ficaram entre
19.07% e 30.66%. O multi-start reduziu o custo em todas as instâncias e baixou
os GAPs para a faixa de 8.47% a 17.62%. Em `kroA100`, por exemplo, o custo
multi-start foi 24698, melhor que o UB de 43515 encontrado pela MTZ em 1800 s
na Aula 5, embora ainda esteja 16.05% acima do ótimo conhecido. Nas demais
instâncias maiores, os modelos exatos não encontraram UB no mesmo limite de
tempo, enquanto as heurísticas sempre retornaram uma rota.

O custo extra do multi-start compensou: ele executou o vizinho mais próximo a
partir das $n$ cidades, mas ainda levou no máximo 0.511 s em `kroA200`. A maior
melhora ocorreu em `ch150`, cujo GAP caiu de 25.47% para 8.96%. Assim, para
essas instâncias, multiplicar o número de partidas foi uma forma barata de
melhorar substancialmente a qualidade da solução.

As 30 construções aleatórias tiveram custos muito maiores que os ótimos e que
as soluções de vizinho mais próximo. Mesmo a melhor rota aleatória teve GAPs de
242.88% a 972.54%, e os desvios-padrão, entre 1529.41 e 12867.33, confirmam que
a qualidade depende da permutação sorteada. Porém, a aleatoriedade isolada não
foi suficiente para aproximar as rotas do ótimo: os custos médios ficaram ainda
mais distantes do que as melhores execuções aleatórias.

Os tempos das heurísticas foram de microssegundos para uma execução de vizinho
mais próximo e de até 0.505 s para o multi-start; as 30 execuções aleatórias
somaram menos de 0.002 s por instância. Isso contrasta com os 34--40 s do
HiGHS em `berlin52` e com o limite de 1800 s nas instâncias maiores da Aula 5.
Na prática, heurísticas são adequadas quando se precisa de uma rota viável muito
rapidamente, aceitando abrir mão da garantia de otimalidade; métodos exatos são
preferíveis quando a qualidade comprovadamente ótima justifica o tempo e a
memória empregados.
