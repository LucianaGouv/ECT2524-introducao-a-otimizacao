# Aula 7 - Busca Local 2-opt para o TSP

Esta pasta contém uma implementação autocontida da tarefa da Aula 7. Ela usa as
quatro instâncias TSPLIB da pasta `../instancias/` e aplica busca local 2-opt às
três soluções construtivas da Aula 6: vizinho mais próximo iniciado na cidade 1,
vizinho mais próximo multi-start e construção aleatória. O objetivo é medir a
melhora da rota inicial e comparar as rotas finais com os ótimos conhecidos.

## Execução

Com Python 3 instalado, a partir desta pasta execute:

```bash
python3 2opt_tsp.py
```

Ou, a partir da pasta raiz do projeto:

```bash
python3 aula7/2opt_tsp.py
```

Não é necessário instalar pacotes: o código usa Python 3 e sua biblioteca
padrão. Por padrão, são usadas as seeds inteiras de 1 a 30, iguais para cada
instância. Isso torna as 30 rotas aleatórias reproduzíveis. Para definir outra
quantidade de seeds, passe `--seeds`; são necessárias pelo menos duas para
calcular o desvio-padrão:

```bash
python3 2opt_tsp.py --seeds 30
```

O script processa cada instância sequencialmente, com uma thread, e cria três
arquivos:

- `resultados_2opt.csv`: tabela principal, com 12 linhas;
- `resultados_aleatoria_2opt.csv`: médias, desvios-padrão e melhores custos
	antes e depois do 2-opt para as 30 rotas aleatórias de cada instância;
- `rotas_2opt.json`: rotas iniciais e finais, número de inversões, tempos e
	resultados individuais das execuções aleatórias.

## Como funciona o 2-opt

Uma rota TSP é um ciclo: depois da última cidade, o percurso volta à primeira.
Um movimento 2-opt escolhe duas arestas não adjacentes, $(a,b)$ e $(c,d)$,
remove essas arestas, adiciona $(a,c)$ e $(b,d)$ e inverte o trecho entre $b$ e
$c$. A variação no custo é calculada apenas com as quatro arestas:

$$
\Delta = d_{ac} + d_{bd} - d_{ab} - d_{cd}.
$$

Como a matriz EUC_2D é simétrica, as arestas internas do trecho invertido mantêm
o mesmo custo; por isso não é necessário recalcular a rota inteira para testar
um vizinho. Se $\Delta < 0$, o movimento melhora a rota.

A implementação usa primeira aprimorante com reinício: percorre os tamanhos de
trecho em ordem crescente, aplica a primeira inversão que reduz o custo e
reinicia a busca pelo menor tamanho. Termina quando examina a vizinhança sem
encontrar movimento melhor. O resultado é um ótimo local para a vizinhança
2-opt, não uma garantia de ótimo global. O custo final mantido pelas variações
$\Delta$ é conferido por um recálculo completo antes de ser retornado.

## Métricas

- `GAP inicial` e `GAP após 2-opt`: distância percentual entre o custo da rota e
	o ótimo publicado da TSPLIB, calculada por $100(Custo-Ótimo)/Ótimo$.
- `Melhoria`: redução percentual do custo, calculada por
	$100(Custo inicial-Custo final)/Custo inicial$.
- `Inversões feitas` e `Tempo do 2-opt`: registram a contagem de movimentos e o
	tempo gasto somente na busca local, sem incluir a construção da rota inicial.
- Na linha aleatória da tabela principal, os campos numéricos são médias das
	30 execuções. A tabela auxiliar mostra também desvio-padrão e melhor rota
	antes/depois da busca.
