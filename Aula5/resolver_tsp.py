"""Resolve as formulações MTZ e MCF do TSP para as instâncias da atividade."""

from __future__ import annotations

import argparse
import csv
import gzip
import math
import re
import time
import urllib.request
from pathlib import Path

from amplpy import AMPL
from amplpy.modules import activate

PASTA = Path(__file__).resolve().parent
PASTA_INSTANCIAS = PASTA / "instancias"
LIMITE_TEMPO = 1800
SOLVER = "highs"  # Troque para "gurobi" caso tenha uma licença disponível.
LICENCA_AMPL = "499a8852-4e10-4d0b-a0b7-e45ad6f0c1b2"

INSTANCIAS = {
    "berlin52": {"n": 52, "otimo": 7542},
    "kroA100": {"n": 100, "otimo": 21282},
    "ch150": {"n": 150, "otimo": 6528},
    "kroA200": {"n": 200, "otimo": 29368},
}
FORMULACOES = {"MTZ": "tsp_mtz.mod", "MCF": "tsp_mcf.mod"}


def baixar_instancia(nome: str) -> Path:
    """Baixa uma instância TSPLIB apenas quando ela ainda não estiver no cache."""
    PASTA_INSTANCIAS.mkdir(exist_ok=True)
    destino = PASTA_INSTANCIAS / f"{nome}.tsp"
    if destino.exists():
        return destino

    url = f"https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/{nome}.tsp.gz"
    with urllib.request.urlopen(url, timeout=60) as resposta:
        conteudo = gzip.decompress(resposta.read())
    destino.write_bytes(conteudo)
    return destino


def ler_instancia(arquivo: str | Path) -> tuple[list[int], dict[tuple[int, int], int]]:
    """Lê uma instância EUC_2D e devolve cidades e distâncias TSPLIB arredondadas."""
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


def configurar_ampl() -> AMPL:
    """Ativa a licença acadêmica e configura o solver já instalado."""
    activate(LICENCA_AMPL)
    ampl = AMPL()
    ampl.set_option("solver", SOLVER)
    if SOLVER == "highs":
        ampl.set_option(
            "highs_options",
            f"threads=1 time_limit={LIMITE_TEMPO} outlev=1",
        )
    elif SOLVER == "gurobi":
        ampl.set_option("gurobi_options", f"threads=1 timelimit={LIMITE_TEMPO}")
    else:
        raise ValueError("SOLVER deve ser 'highs' ou 'gurobi'.")
    return ampl


def extrair_metricas(saida: str, ub: float | None) -> tuple[float | None, float | None, float | None]:
    """Extrai LB, UB e GAP do log dos solvers HiGHS ou Gurobi quando disponíveis."""
    texto = saida.replace(",", "")
    padroes = [
        r"Best objective\s+([-+0-9.eE]+),\s*best bound\s+([-+0-9.eE]+),\s*gap\s+([-+0-9.eE]+)%",
        r"Primal bound\s+([-+0-9.eE]+).*?Dual bound\s+([-+0-9.eE]+).*?Gap\s+([-+0-9.eE]+)%",
    ]
    for padrao in padroes:
        achado = re.search(padrao, texto, flags=re.DOTALL | re.IGNORECASE)
        if achado:
            ub_log, lb, gap_percentual = map(float, achado.groups())
            return lb, ub_log, gap_percentual / 100

    def numero_finito(nome: str) -> float | None:
        achado = re.search(rf"{nome}\s+([-+0-9.eE]+|inf)", texto, flags=re.IGNORECASE)
        if achado is None or achado.group(1).lower() == "inf":
            return None
        return float(achado.group(1))

    lb_highs = numero_finito("Dual bound")
    ub_highs = numero_finito("Primal bound")
    gap_highs = numero_finito("Gap")
    if lb_highs is not None or ub_highs is not None or gap_highs is not None:
        return lb_highs, ub_highs, gap_highs

    if "optimal" in texto.lower() and ub is not None:
        return ub, ub, 0.0
    return None, ub, None


def resolver(nome: str, formulacao: str) -> dict[str, object]:
    """Monta e resolve uma combinação instância/formulação."""
    cidades, distancias = ler_instancia(baixar_instancia(nome))
    ampl = configurar_ampl()
    ampl.read(str(PASTA / FORMULACOES[formulacao]))
    ampl.get_set("CIDADES").set_values(cidades)
    ampl.get_parameter("d").set_values(distancias)

    inicio = time.perf_counter()
    try:
        log = ampl.get_output("solve;")
        tempo = time.perf_counter() - inicio
        status = ampl.get_value("solve_result")
        objetivo = float(ampl.get_objective("Distancia_Total").value())
        lb, ub, gap = extrair_metricas(log, objetivo)
        return {
            "instancia": nome, "n": len(cidades), "formulacao": formulacao,
            "solver": SOLVER, "status": status, "lb": lb, "ub": ub,
            "gap_percentual": None if gap is None else 100 * gap,
            "tempo_s": tempo, "observacao": "",
        }
    except (MemoryError, RuntimeError, OSError) as erro:
        return {
            "instancia": nome, "n": len(cidades), "formulacao": formulacao,
            "solver": SOLVER, "status": "impraticavel", "lb": None, "ub": None,
            "gap_percentual": None, "tempo_s": time.perf_counter() - inicio,
            "observacao": f"{type(erro).__name__}: {erro}",
        }
    finally:
        ampl.close()


def salvar_resultados(resultados: list[dict[str, object]], destino: Path) -> None:
    """Atualiza o CSV após cada execução concluída."""
    with destino.open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=resultados[0].keys())
        escritor.writeheader()
        escritor.writerows(resultados)


def main() -> None:
    global LIMITE_TEMPO

    argumentos = argparse.ArgumentParser(description=__doc__)
    argumentos.add_argument(
        "--tempo",
        type=int,
        default=LIMITE_TEMPO,
        help="limite de tempo do solver, em segundos (padrão: 1800)",
    )
    argumentos.add_argument(
        "--saida",
        default="resultados.csv",
        help="nome do arquivo CSV de resultados (padrão: resultados.csv)",
    )
    opcoes = argumentos.parse_args()
    LIMITE_TEMPO = opcoes.tempo
    destino = PASTA / opcoes.saida

    resultados = []
    for nome in INSTANCIAS:
        for formulacao in FORMULACOES:
            print(f"Resolvendo {nome} com {formulacao}...")
            resultado = resolver(nome, formulacao)
            resultados.append(resultado)
            print(resultado)
            salvar_resultados(resultados, destino)

    print(f"Resultados salvos em {destino}")


if __name__ == "__main__":
    main()
