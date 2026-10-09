# Aula 7 - Busca Local 2-opt para o TSP

## Resultados

| Instância | n | Ótimo | Heurística | Custo inicial | GAP inicial (%) | Custo após 2-opt | GAP após 2-opt (%) | Melhoria (%) | Inversões feitas | Tempo do 2-opt (s) |
|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| berlin52 | 52 | 7542 | NN cidade 1 | 8980.00 | 19.07 | 8108.00 | 7.50 | 9.71 | 16.00 | 0.001237 |
| berlin52 | 52 | 7542 | NN multi-start | 8181.00 | 8.47 | 7669.00 | 1.68 | 6.26 | 10.00 | 0.001251 |
| berlin52 | 52 | 7542 | Aleatória (média de 30) | 29822.27 | 295.42 | 8343.50 | 10.63 | 71.91 | 180.43 | 0.007873 |
| kroA100 | 100 | 21282 | NN cidade 1 | 27807.00 | 30.66 | 23190.00 | 8.97 | 16.60 | 36.00 | 0.004352 |
| kroA100 | 100 | 21282 | NN multi-start | 24698.00 | 16.05 | 21733.00 | 2.12 | 12.01 | 24.00 | 0.004346 |
| kroA100 | 100 | 21282 | Aleatória (média de 30) | 168931.27 | 693.78 | 24253.53 | 13.96 | 85.62 | 454.27 | 0.051720 |
| ch150 | 150 | 6528 | NN cidade 1 | 8191.00 | 25.47 | 6977.00 | 6.88 | 14.82 | 42.00 | 0.020807 |
| ch150 | 150 | 6528 | NN multi-start | 7113.00 | 8.96 | 6781.00 | 3.88 | 4.67 | 22.00 | 0.015253 |
| ch150 | 150 | 6528 | Aleatória (média de 30) | 54010.70 | 727.37 | 7400.53 | 13.37 | 86.29 | 714.80 | 0.151894 |
| kroA200 | 200 | 29368 | NN cidade 1 | 35859.00 | 22.10 | 30583.00 | 4.14 | 14.71 | 81.00 | 0.065207 |
| kroA200 | 200 | 29368 | NN multi-start | 34543.00 | 17.62 | 31277.00 | 6.50 | 9.45 | 42.00 | 0.021895 |
| kroA200 | 200 | 29368 | Aleatória (média de 30) | 338205.03 | 1051.61 | 33159.13 | 12.91 | 90.18 | 1116.77 | 0.451831 |

## Tabela Auxiliar - Aleatória com 2-opt

| Instância | Ótimo | Antes média | Antes desvio padrão | Antes melhor | Antes GAP melhor (%) | Depois média | Depois desvio padrão | Depois melhor | Depois GAP melhor (%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| berlin52 | 7542 | 29822.27 | 1866.20 | 25860.00 | 242.88 | 8343.50 | 277.24 | 7860.00 | 4.22 |
| kroA100 | 21282 | 168931.27 | 7334.87 | 155458.00 | 630.47 | 24253.53 | 683.67 | 23083.00 | 8.46 |
| ch150 | 6528 | 54010.70 | 1529.41 | 51078.00 | 682.44 | 7400.53 | 202.93 | 7051.00 | 8.01 |
| kroA200 | 29368 | 338205.03 | 12867.33 | 314985.00 | 972.54 | 33159.13 | 768.99 | 31759.00 | 8.14 |

## Ambiente Computacional

Os testes foram executados em um Galaxy Book4 Ultra com processador Intel Core
Ultra 7 155H. O WSL2 reportou 11 núcleos por socket e 22 CPUs lógicas; foram
usadas execuções sequenciais de uma thread. A máquina possui 32 GB de RAM física
e o WSL2 disponibilizou 15 GiB durante as execuções. O sistema operacional foi
WSL2 sobre Windows. A implementação usa Python 3.12.3 e somente a biblioteca
padrão.

Para comparação com a Aula 5, foram usadas as formulações MTZ e MCF com o solver
HiGHS 1.15.1 e uma thread.

## Análise

O 2-opt reduziu o custo de todas as soluções iniciais. Nas rotas de vizinho mais
próximo partindo da cidade 1, a melhoria ficou entre 9.71% (`berlin52`) e
16.60% (`kroA100`), reduzindo os GAPs para valores entre 4.14% e 8.97%. Para o
multi-start, as melhorias foram de 4.67% (`ch150`) a 12.01% (`kroA100`), e os
GAPs finais ficaram entre 1.68% e 6.50%. A maior redução percentual foi nas
rotas aleatórias: a média do custo caiu entre 71.91% e 90.18%, embora o GAP
médio final ainda tenha ficado entre 10.63% e 13.96%. Assim, em melhoria
absoluta relativa, a aleatória foi mais beneficiada, pois começava muito pior.

O multi-start começou melhor que o vizinho mais próximo da cidade 1 em todas
as instâncias, mas essa vantagem não se manteve igual após a busca local. Em
`berlin52`, `kroA100` e `ch150`, o multi-start terminou com GAP menor: 1.68%,
2.12% e 3.88%, respectivamente. Em `kroA200`, o vizinho iniciado na cidade 1
terminou melhor (GAP 4.14%) que o multi-start (6.50%). Isso mostra que ainda
importa qual solução inicial é escolhida: a busca termina no ótimo local da
vizinhança 2-opt alcançado a partir daquela rota, e diferentes rotas podem
convergir para ótimos locais distintos.

As soluções finais não atingem necessariamente o ótimo global porque o critério
de parada verifica apenas se existe uma inversão 2-opt que reduza o custo. Um
ótimo local pode não ter vizinho melhor nessa vizinhança e, ainda assim, estar
longe do melhor ciclo possível; escapar pode exigir aceitar temporariamente uma
solução pior ou usar movimentos diferentes, como 3-opt. Isso aparece nos GAPs
finais não nulos. Ainda assim, para as rotas aleatórias, o melhor resultado
entre as 30 execuções após 2-opt ficou a 4.22%--8.46% do ótimo, ante GAPs de
242.88%--972.54% antes da melhoria.

O tempo cresceu com o tamanho da instância, mas permaneceu pequeno: o multi-start
levou de 0.0013 s em `berlin52` a 0.5107 s em `kroA200`. Para as 30 rotas
aleatórias, o tempo agregado de busca cresceu de 0.0079 s para 0.4518 s, enquanto
o número médio de inversões aumentou de 180.43 para 1116.77. Esse custo é baixo
frente à melhoria obtida e aos 34--40 s do HiGHS em `berlin52`, ou ao limite de
1800 s nas instâncias maiores da Aula 5. O 2-opt é, portanto, uma etapa prática
para refinar rapidamente uma rota, mas não substitui um método exato quando a
prova de otimalidade é requisito.
