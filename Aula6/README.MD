    # Aula 6 - Heurísticas para o TSP

    Esta atividade implementa duas heurísticas construtivas para as quatro
    instâncias TSPLIB usadas na Aula 5: vizinho mais próximo e construção aleatória.

    ## Execução

    Na pasta `aula6`, execute:

    ```bash
    python3 heuristicas_tsp.py
    ```

    O script usa somente a biblioteca padrão do Python. Ele lê os arquivos `.tsp`
    da pasta `../instancias/`, executa 30 construções aleatórias por instância e
    gera:

    - `resultados_heuristicas.csv`: métricas da tabela do relatório;
    - `rotas_heuristicas.json`: rotas da cidade 1, multi-start e melhor aleatória.

    As 30 execuções aleatórias usam as seeds de 1 a 30, permitindo reproduzir os
    resultados. Para alterar a quantidade de repetições, use, por exemplo:

    ```bash
    python3 heuristicas_tsp.py --seeds 30
    ```

    ## Ambiente de execução

    - Computador: Galaxy Book4 Ultra com Intel Core Ultra 7 155H.
    - Processamento disponível no WSL2: 11 núcleos por socket e 22 CPUs lógicas.
    - Memória: 32 GB de RAM física; 15 GiB disponíveis ao WSL2 durante os testes.
    - Sistema operacional: WSL2 sobre Windows.
    - Linguagem: Python 3.12.3, usando somente a biblioteca padrão.
    - Execução: sequencial, com uma thread.

    Para comparação com a Aula 5, as formulações exatas usaram o HiGHS 1.15.1 com
    uma thread.

    ## Heurísticas

    - `vizinho_mais_proximo`: inicia na cidade 1 e visita a cidade não visitada
    mais próxima a cada passo.
    - `vizinho_mais_proximo_multistart`: executa a mesma regra a partir de todas as
    cidades e guarda a melhor rota.
    - `construcao_aleatoria`: cria uma permutação aleatória das cidades e fecha o
    ciclo retornando à origem.

    O GAP é calculado contra o ótimo conhecido da TSPLIB:

    $$
    \mathrm{GAP}(\%) = 100 \frac{\mathrm{Custo} - \mathrm{Ótimo}}{\mathrm{Ótimo}}.
    $$
