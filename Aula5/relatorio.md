# Aula 5 - TSP: MTZ x Fluxo Multi-Produto

## Execução

Instale as dependências com `python3 -m pip install --break-system-packages amplpy` e `python3 -m pip install --break-system-packages -i https://pypi.ampl.com --extra-index-url https://pypi.org/simple ampl_module_highs`, depois execute `python3 resolver_tsp.py`. A primeira
execução baixa e mantém em `instancias/` os quatro arquivos da TSPLIB. Cada execução do solver usa uma thread e tem limite de 1800 segundos; as MCF maiores podem precisar ser interrompidas por memória antes do solver iniciar.

## Resultados

Foram usadas uma thread, o solver HiGHS e limite de 1800 segundos por chamada do solver. A execução oficial grava resultados parciais em `resultados_1800s.csv` após cada combinação concluída. Esta tabela será completada com o registro da MCF de `kroA200`, cujo processo foi encerrado pelo
sistema antes de retornar métricas.

| Instância | n | Formulação | Solver | LB | UB | GAP (%) | Tempo (s) | Status |
|---|---:|---|---|---:|---:|---:|---:|---|
| berlin52 | 52 | MTZ | highs | 7542.00 | 7542.00 | 0.00 | 34.82 | solved |
| berlin52 | 52 | MCF | highs | 7542.00 | 7542.00 | 0.00 | 39.61 | solved |
| kroA100 | 100 | MTZ | highs | 20936.00 | 43515.00 | 51.89 | 1800.76 | limit |
| kroA100 | 100 | MCF | highs | 0.00 |  |  | 1805.29 | limit |
| ch150 | 150 | MTZ | highs | 6246.00 |  |  | 1800.97 | limit |
| ch150 | 150 | MCF | highs | 0.00 |  |  | 1821.26 | limit |
| kroA200 | 200 | MTZ | highs | 27204.00 |  |  | 1801.35 | limit |
| kroA200 | 200 | MCF | highs |  |  |  |  | impraticavel |

### Execuções impraticáveis

`kroA200` com MCF foi classificada como impraticável. Após a mensagem `Resolvendo kroA200 com MCF...`, o terminal exibiu `Terminated` e o processo Python foi encerrado pelo sistema antes de produzir uma linha no CSV. Com 16 GB disponíveis ao WSL2, esse comportamento é compatível com esgotamento de memória durante a montagem ou a resolução do modelo; por isso LB, UB, GAP e tempo não puderam ser medidos.

## Análise

Até agora, `berlin52` foi resolvida até a otimalidade pelas duas formulações. A MTZ levou 34.82 s e a MCF levou 39.61 s, ambas com LB = UB = 7542 e GAP de 0%. O UB coincide com o ótimo conhecido da TSPLIB para essa instância.

Em `kroA100`, ambas as formulações atingiram o limite de tempo. A MTZ encontrou uma rota viável de custo 43515, com LB de 20936 e GAP de 51.89%. A MCF terminou sem encontrar rota viável: o HiGHS registrou LB igual a 0, sem UB e sem GAP.
Esse LB é apenas o limitante inicial trivial, válido porque todos os custos são não negativos; o solver não avançou o suficiente para produzir um limitante mais informativo. Como não houve rota viável, não existe UB, e o GAP não pode ser calculado. Para 100 cidades, a MCF tem aproximadamente
$100 \times 99 \times 99 = 980100$ variáveis de fluxo, além das variáveis de rota, o que explica a dificuldade de gerar uma solução inteira dentro do limite.

Para `ch150` com MTZ, o solver também atingiu o limite de tempo sem encontrar uma rota viável. O LB de 6246 já está abaixo do ótimo conhecido (6528), mas sem UB não é possível calcular GAP nem avaliar a qualidade de uma solução inteira.

Em `ch150` com MCF, repetiu-se o comportamento observado em `kroA100`: o solver atingiu o limite sem rota viável, com LB trivial igual a 0 e sem UB/GAP.
Nesse caso, a formulação contém aproximadamente $150 \times 149 \times 149 = 3330150$ variáveis de fluxo, reforçando na prática o efeito do crescimento cúbico do modelo.

Em `kroA200` com MTZ, o limite foi atingido com LB de 27204, ainda abaixo do ótimo conhecido de 29368, mas sem rota viável e, portanto, sem UB ou GAP. Já a MCF de `kroA200` foi encerrada pelo sistema, o que a torna impraticável neste ambiente. Essa formulação exigiria aproximadamente $200 \times 199 \times 199 = 7920200$ variáveis de fluxo, além das variáveis de rota, explicando a pressão de memória observada.

O comportamento da MTZ confirma o aumento da dificuldade com o tamanho: GAP 0% em `berlin52`, GAP de 51.89% em `kroA100` e ausência de UB em `ch150` e `kroA200` dentro do mesmo limite de tempo. Isso é coerente com uma formulação de relaxação linear mais fraca, que pode exigir uma árvore de branch-and-bound maior. A MCF não permitiu observar, nessas configurações, um LB mais próximo do UB do que a MTZ: a partir de 100 cidades ela não encontrou rota viável, e em 200 cidades foi impraticável. Esse resultado não contradiz sua maior força teórica; mostra que o custo de montar e resolver o modelo pode impedir que esse
benefício apareça na prática.

Foi usado exclusivamente o HiGHS, com uma thread; não foi feita comparação com Gurobi. Para `berlin52`, o UB de 7542 coincidiu com o ótimo conhecido da TSPLIB. Nas demais instâncias, não houve prova de otimalidade. Na prática, é melhor escolher MTZ quando memória e tamanho do modelo forem restrições importantes; escolheria MCF para instâncias pequenas ou quando um limitante inferior mais forte justificar o maior custo computacional.
