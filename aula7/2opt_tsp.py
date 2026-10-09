"""Busca local 2-opt para as heurísticas construtivas do TSP da Aula 7."""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import time
from dataclasses import asdict, dataclass
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PASTA_INSTANCIAS_PADRAO = PASTA.parent / "instancias"
INSTANCIAS = {
    "berlin52": {"n": 52, "otimo": 7542},
    "kroA100": {"n": 100, "otimo": 21282},
    "ch150": {"n": 150, "otimo": 6528},
    "kroA200": {"n": 200, "otimo": 29368},
}


@dataclass
class ResultadoRota:
    rota: list[int]
    custo: int
    tempo_s: float


@dataclass
class Resultado2Opt:
    rota: list[int]
    custo: int
    inversoes: int
    tempo_s: float


def ler_instancia(arquivo: str | Path) -> tuple[list[int], dict[tuple[int, int], int]]:
    """Lê uma instância EUC_2D da TSPLIB e calcula distâncias arredondadas."""
    coordenadas: dict[int, tuple[float, float]] = {}
    em_coordenadas = False
    for linha in Path(arquivo).read_text(encoding="utf-8").splitlines():
        texto = linha.strip()
        if texto == "NODE_COORD_SECTION":
            em_coordenadas = True
            continue
        if texto == "EOF":
            break
        if em_coordenadas and texto:
            indice, x, y = texto.split()[:3]
            coordenadas[int(indice)] = (float(x), float(y))

    if not coordenadas:
        raise ValueError(f"Nenhuma coordenada encontrada em {arquivo}.")
    cidades = sorted(coordenadas)
    distancias = {
        (i, j): 0 if i == j else int(math.floor(math.dist(coordenadas[i], coordenadas[j]) + 0.5))
        for i in cidades
        for j in cidades
    }
    return cidades, distancias


def custo_rota(rota: list[int], distancias: dict[tuple[int, int], int]) -> int:
    """Calcula o custo de um ciclo, incluindo o retorno à cidade inicial."""
    return sum(distancias[i, j] for i, j in zip(rota, rota[1:] + rota[:1]))


def vizinho_mais_proximo(
    cidades: list[int], distancias: dict[tuple[int, int], int], origem: int
) -> ResultadoRota:
    """Constrói uma rota escolhendo sempre a cidade não visitada mais próxima."""
    inicio = time.perf_counter()
    nao_visitadas = set(cidades)
    nao_visitadas.remove(origem)
    rota = [origem]
    atual = origem
    while nao_visitadas:
        proxima = min(nao_visitadas, key=lambda cidade: (distancias[atual, cidade], cidade))
        rota.append(proxima)
        nao_visitadas.remove(proxima)
        atual = proxima
    return ResultadoRota(rota, custo_rota(rota, distancias), time.perf_counter() - inicio)


def vizinho_mais_proximo_multistart(
    cidades: list[int], distancias: dict[tuple[int, int], int]
) -> ResultadoRota:
    """Executa o vizinho mais próximo a partir de todas as cidades."""
    inicio = time.perf_counter()
    melhor = min(
        (vizinho_mais_proximo(cidades, distancias, origem) for origem in cidades),
        key=lambda resultado: (resultado.custo, resultado.rota),
    )
    return ResultadoRota(melhor.rota, melhor.custo, time.perf_counter() - inicio)


def construcao_aleatoria(
    cidades: list[int], distancias: dict[tuple[int, int], int], seed: int
) -> ResultadoRota:
    """Gera uma permutação aleatória de cidades e a interpreta como ciclo TSP."""
    inicio = time.perf_counter()
    rota = random.Random(seed).sample(cidades, len(cidades))
    return ResultadoRota(rota, custo_rota(rota, distancias), time.perf_counter() - inicio)


def busca_local_2opt(
    distancias: dict[tuple[int, int], int], rota_inicial: list[int]
) -> Resultado2Opt:
    """Aplica 2-opt primeira-aprimorante, reiniciando após cada inversão."""
    inicio = time.perf_counter()
    rota = rota_inicial.copy()
    n = len(rota)
    custo = custo_rota(rota, distancias)
    inversoes = 0

    while True:
        melhorou = False
        # Cada par (i, j) remove (rota[i], rota[i+1]) e (rota[j], rota[j+1]).
        # Inverter rota[i+1:j+1] equivale ao movimento 2-opt solicitado.
        for tamanho in range(2, n - 1):
            for i in range(0, n - tamanho):
                j = i + tamanho
                a, b = rota[i], rota[i + 1]
                c, d = rota[j], rota[(j + 1) % n]
                delta = distancias[a, c] + distancias[b, d] - distancias[a, b] - distancias[c, d]
                if delta < 0:
                    rota[i + 1 : j + 1] = reversed(rota[i + 1 : j + 1])
                    custo += delta
                    inversoes += 1
                    melhorou = True
                    break
            if melhorou:
                break
        if not melhorou:
            break

    custo_recalculado = custo_rota(rota, distancias)
    if custo != custo_recalculado:
        raise AssertionError(f"Custo incremental {custo} difere do custo recalculado {custo_recalculado}.")
    return Resultado2Opt(rota, custo, inversoes, time.perf_counter() - inicio)


def gap_percentual(custo: float, otimo: float) -> float:
    """Calcula o GAP percentual contra o ótimo conhecido."""
    return 100 * (custo - otimo) / otimo


def melhoria_percentual(custo_inicial: float, custo_final: float) -> float:
    """Calcula a redução relativa de custo produzida pela busca local."""
    return 100 * (custo_inicial - custo_final) / custo_inicial


def linha_resultado(
    nome: str, heuristica: str, inicial: ResultadoRota, final: Resultado2Opt, otimo: int
) -> dict[str, object]:
    """Monta uma linha da tabela principal para uma única rota inicial."""
    return {
        "instancia": nome,
        "n": INSTANCIAS[nome]["n"],
        "otimo_conhecido": otimo,
        "heuristica": heuristica,
        "custo_inicial": inicial.custo,
        "gap_inicial_percentual": gap_percentual(inicial.custo, otimo),
        "custo_apos_2opt": final.custo,
        "gap_apos_2opt_percentual": gap_percentual(final.custo, otimo),
        "melhoria_percentual": melhoria_percentual(inicial.custo, final.custo),
        "inversoes_feitas": final.inversoes,
        "tempo_2opt_s": final.tempo_s,
    }


def executar_instancia(
    nome: str, pasta_instancias: Path, seeds: list[int]
) -> tuple[list[dict[str, object]], dict[str, object], dict[str, object]]:
    """Aplica o 2-opt às três heurísticas e devolve dados das duas tabelas."""
    cidades, distancias = ler_instancia(pasta_instancias / f"{nome}.tsp")
    otimo = INSTANCIAS[nome]["otimo"]
    nn_cidade_1 = vizinho_mais_proximo(cidades, distancias, origem=1)
    nn_multistart = vizinho_mais_proximo_multistart(cidades, distancias)
    aleatorias = [construcao_aleatoria(cidades, distancias, seed) for seed in seeds]

    nn_cidade_1_2opt = busca_local_2opt(distancias, nn_cidade_1.rota)
    nn_multistart_2opt = busca_local_2opt(distancias, nn_multistart.rota)
    aleatorias_2opt = [busca_local_2opt(distancias, resultado.rota) for resultado in aleatorias]

    linhas = [
        linha_resultado(nome, "NN cidade 1", nn_cidade_1, nn_cidade_1_2opt, otimo),
        linha_resultado(nome, "NN multi-start", nn_multistart, nn_multistart_2opt, otimo),
    ]
    linhas_aleatorias = [
        linha_resultado(nome, "Aleatoria", inicial, final, otimo)
        for inicial, final in zip(aleatorias, aleatorias_2opt)
    ]
    linhas.append(
        {
            campo: statistics.mean([linha[campo] for linha in linhas_aleatorias])
            if campo not in {"instancia", "n", "otimo_conhecido", "heuristica"}
            else (nome if campo == "instancia" else INSTANCIAS[nome]["n"] if campo == "n" else otimo if campo == "otimo_conhecido" else "Aleatoria (media de 30)")
            for campo in linhas_aleatorias[0]
        }
    )

    custos_antes = [resultado.custo for resultado in aleatorias]
    custos_depois = [resultado.custo for resultado in aleatorias_2opt]
    tabela_auxiliar = {
        "instancia": nome,
        "otimo_conhecido": otimo,
        "antes_custo_medio": statistics.mean(custos_antes),
        "antes_desvio_padrao": statistics.stdev(custos_antes),
        "antes_melhor_custo": min(custos_antes),
        "antes_melhor_gap_percentual": gap_percentual(min(custos_antes), otimo),
        "depois_custo_medio": statistics.mean(custos_depois),
        "depois_desvio_padrao": statistics.stdev(custos_depois),
        "depois_melhor_custo": min(custos_depois),
        "depois_melhor_gap_percentual": gap_percentual(min(custos_depois), otimo),
    }
    rotas = {
        "nn_cidade_1": {"inicial": asdict(nn_cidade_1), "apos_2opt": asdict(nn_cidade_1_2opt)},
        "nn_multistart": {"inicial": asdict(nn_multistart), "apos_2opt": asdict(nn_multistart_2opt)},
        "aleatoria": {"seeds": seeds, "linhas": linhas_aleatorias},
    }
    return linhas, tabela_auxiliar, rotas


def salvar_csv(linhas: list[dict[str, object]], destino: Path) -> None:
    """Salva uma lista de dicionários em CSV."""
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys())
        escritor.writeheader()
        escritor.writerows(linhas)


def main() -> None:
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument("--instancias-dir", type=Path, default=PASTA_INSTANCIAS_PADRAO)
    argumentos.add_argument("--seeds", type=int, default=30)
    opcoes = argumentos.parse_args()
    if opcoes.seeds < 2:
        raise ValueError("Use pelo menos duas seeds para calcular o desvio-padrão.")

    seeds = list(range(1, opcoes.seeds + 1))
    linhas_principais: list[dict[str, object]] = []
    linhas_auxiliares: list[dict[str, object]] = []
    rotas = {}
    for nome in INSTANCIAS:
        print(f"Aplicando 2-opt em {nome}...")
        principais, auxiliar, rotas_instancia = executar_instancia(nome, opcoes.instancias_dir, seeds)
        linhas_principais.extend(principais)
        linhas_auxiliares.append(auxiliar)
        rotas[nome] = rotas_instancia

    salvar_csv(linhas_principais, PASTA / "resultados_2opt.csv")
    salvar_csv(linhas_auxiliares, PASTA / "resultados_aleatoria_2opt.csv")
    (PASTA / "rotas_2opt.json").write_text(json.dumps(rotas, indent=2), encoding="utf-8")
    print("Resultados salvos em resultados_2opt.csv, resultados_aleatoria_2opt.csv e rotas_2opt.json")


if __name__ == "__main__":
    main()
