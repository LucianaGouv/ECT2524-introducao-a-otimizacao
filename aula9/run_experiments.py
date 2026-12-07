#!/usr/bin/env python3
"""Executa as 80 réplicas e registra métricas, curvas e máquina."""
import csv
import platform
import statistics
from pathlib import Path

from tsp import METHODS, load_instance, solve, warm_up

ROOT = Path(__file__).resolve().parent
OPT = {"berlin52": 7542, "kroA100": 21282, "ch150": 6528, "kroA200": 29368}
SEEDS = range(1, 11)
SA_BUDGET = dict(zip(OPT, (2_000_000, 5_000_000, 10_000_000, 20_000_000)))


def main():
    output = ROOT
    rows, summary = [], []
    warm_up()
    for name, optimum in OPT.items():
        _, distances = load_instance(ROOT.parent / "instancias" / f"{name}.tsp")
        for method in METHODS:
            budget = 2000 if method == "ils" else SA_BUDGET[name]
            costs, times = [], []
            for seed in SEEDS:
                cost, elapsed, tour, history = solve(distances, method, seed, budget)
                elapsed = round(elapsed, 6)
                rows.append((name, method, seed, cost, elapsed, tour))
                costs.append(cost)
                times.append(elapsed)
                if seed == 1:
                    with (output / f"curva_{name}_{method}.csv").open("w", newline="") as target:
                        writer = csv.writer(target)
                        writer.writerow(["iter", "best"])
                        writer.writerows(history)
            best, mean = min(costs), statistics.mean(costs)
            summary.append(dict(
                instancia=name, algoritmo=method, otimo=optimum, melhor=best,
                media=round(mean, 1), pior=max(costs),
                desvio_padrao=round(statistics.stdev(costs), 1),
                gap_melhor_pct=round(100 * (best-optimum) / optimum, 2),
                gap_medio_pct=round(100 * (mean-optimum) / optimum, 2),
                acertos_otimo=costs.count(optimum),
                tempo_medio_s=round(statistics.mean(times), 3),
            ))
            print(name, method, best, flush=True)
    with (output / "resultados.csv").open("w", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(["instancia", "algoritmo", "semente", "custo", "tempo_s", "tour"])
        writer.writerows(rows)
    with (output / "resumo.csv").open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=summary[0].keys())
        writer.writeheader()
        writer.writerows(summary)

    cpu = next(line.split(":", 1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines()
               if line.startswith("model name"))
    memory = int(Path("/proc/meminfo").read_text().splitlines()[0].split()[1]) / 1024**2
    os_name = platform.freedesktop_os_release()["PRETTY_NAME"]
    machine = f"{cpu}, {memory:.1f} GiB de RAM visível, {os_name} ({platform.release()})"
    (output / "maquina.txt").write_text(machine + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
