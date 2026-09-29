"""Heurísticas construtivas para o TSP da Aula 6."""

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
    """Calcula o custo de um ciclo, incluindo o retorno da última cidade à primeira."""
    return sum(
        distancias[origem, destino]
        for origem, destino in zip(rota, rota[1:] + rota[:1])
    )


def vizinho_mais_proximo(
    cidades: list[int],
    distancias: dict[tuple[int, int], int],
    origem: int,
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
    cidades: list[int],
    distancias: dict[tuple[int, int], int],
) -> ResultadoRota:
    """Executa o vizinho mais próximo partindo de todas as cidades e guarda a melhor rota."""
    inicio = time.perf_counter()
    melhor = min(
        (vizinho_mais_proximo(cidades, distancias, origem) for origem in cidades),
        key=lambda resultado: (resultado.custo, resultado.rota),
    )
    return ResultadoRota(melhor.rota, melhor.custo, time.perf_counter() - inicio)


def construcao_aleatoria(
    cidades: list[int],
    distancias: dict[tuple[int, int], int],
    seed: int,
) -> ResultadoRota:
    """Gera uma permutação aleatória das cidades e a interpreta como ciclo TSP."""
    inicio = time.perf_counter()
    rota = random.Random(seed).sample(cidades, len(cidades))
    return ResultadoRota(rota, custo_rota(rota, distancias), time.perf_counter() - inicio)


def gap_percentual(custo: float, otimo: float) -> float:
    """Calcula o desvio percentual do custo em relação ao ótimo conhecido."""
    return 100 * (custo - otimo) / otimo


def executar_instancia(nome: str, pasta_instancias: Path, seeds: list[int]) -> tuple[dict[str, object], dict[str, object]]:
    """Executa as três heurísticas e devolve métricas e rotas para uma instância."""
    cidades, distancias = ler_instancia(pasta_instancias / f"{nome}.tsp")
    otimo = INSTANCIAS[nome]["otimo"]

    nn_cidade_1 = vizinho_mais_proximo(cidades, distancias, origem=1)
    nn_multistart = vizinho_mais_proximo_multistart(cidades, distancias)
    aleatorias = [construcao_aleatoria(cidades, distancias, seed) for seed in seeds]
    melhor_aleatoria = min(aleatorias, key=lambda resultado: (resultado.custo, resultado.rota))
    custos_aleatorios = [resultado.custo for resultado in aleatorias]
    tempos_aleatorios = [resultado.tempo_s for resultado in aleatorias]

    metricas: dict[str, object] = {
        "instancia": nome,
        "n": len(cidades),
        "otimo_conhecido": otimo,
        "nn_cidade_1_custo": nn_cidade_1.custo,
        "nn_cidade_1_gap_percentual": gap_percentual(nn_cidade_1.custo, otimo),
        "nn_cidade_1_tempo_s": nn_cidade_1.tempo_s,
        "nn_multistart_custo": nn_multistart.custo,
        "nn_multistart_gap_percentual": gap_percentual(nn_multistart.custo, otimo),
        "nn_multistart_tempo_s": nn_multistart.tempo_s,
        "aleatoria_execucoes": len(seeds),
        "aleatoria_custo_medio": statistics.mean(custos_aleatorios),
        "aleatoria_desvio_padrao": statistics.stdev(custos_aleatorios),
        "aleatoria_melhor_custo": melhor_aleatoria.custo,
        "aleatoria_melhor_gap_percentual": gap_percentual(melhor_aleatoria.custo, otimo),
        "aleatoria_tempo_total_s": sum(tempos_aleatorios),
        "aleatoria_tempo_medio_ms": 1000 * statistics.mean(tempos_aleatorios),
    }
    rotas = {
        "nn_cidade_1": asdict(nn_cidade_1),
        "nn_multistart": asdict(nn_multistart),
        "aleatoria_melhor": asdict(melhor_aleatoria),
        "seeds_aleatorias": seeds,
    }
    return metricas, rotas


def salvar_csv(resultados: list[dict[str, object]], destino: Path) -> None:
    """Salva a tabela completa de métricas em CSV."""
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=resultados[0].keys())
        escritor.writeheader()
        escritor.writerows(resultados)


def main() -> None:
    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument(
        "--instancias-dir",
        type=Path,
        default=PASTA_INSTANCIAS_PADRAO,
        help="pasta que contém os arquivos .tsp",
    )
    argumentos.add_argument(
        "--seeds",
        type=int,
        default=30,
        help="quantidade de execuções aleatórias por instância (padrão: 30)",
    )
    opcoes = argumentos.parse_args()
    if opcoes.seeds < 2:
        raise ValueError("Use pelo menos duas seeds para calcular o desvio-padrão.")

    seeds = list(range(1, opcoes.seeds + 1))
    resultados = []
    rotas = {}
    for nome in INSTANCIAS:
        print(f"Executando heurísticas para {nome}...")
        metricas, rotas_instancia = executar_instancia(nome, opcoes.instancias_dir, seeds)
        resultados.append(metricas)
        rotas[nome] = rotas_instancia
        print(metricas)

    salvar_csv(resultados, PASTA / "resultados_heuristicas.csv")
    (PASTA / "rotas_heuristicas.json").write_text(
        json.dumps(rotas, indent=2),
        encoding="utf-8",
    )
    print("Resultados salvos em resultados_heuristicas.csv e rotas_heuristicas.json")


if __name__ == "__main__":
    main()
