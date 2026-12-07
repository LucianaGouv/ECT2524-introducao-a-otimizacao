#!/usr/bin/env python3
"""Gera o relatório e os gráficos a partir dos CSVs dos experimentos."""
import csv
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MAQUINA = Path("maquina.txt").read_text(encoding="utf-8").strip()
S = list(csv.DictReader(open("resumo.csv")))
insts = list(dict.fromkeys(r["instancia"] for r in S))

# ---- gráficos refeitos para legibilidade (2x2) a partir dos CSVs ----
OPT = {"berlin52": 7542, "kroA100": 21282, "ch150": 6528, "kroA200": 29368}
RES = list(csv.DictReader(open("resultados.csv")))
def grid(figsize):
    fig, axs = plt.subplots(2, 2, figsize=figsize); return fig, axs.flatten()
fig, axs = grid((11, 7))
for ax, i in zip(axs, insts):
    for a, col in (("ils", "#1f77b4"), ("sa", "#d95f02")):
        rr = list(csv.reader(open(f"curva_{i}_{a}.csv")))[1:]
        mx = int(rr[-1][0])
        ax.plot([int(r[0]) / mx for r in rr], [max(100 * (int(r[1]) - OPT[i]) / OPT[i], 1e-3) for r in rr], color=col, label=a.upper(), lw=2)
    ax.set_yscale("log"); ax.set_title(i); ax.set_xlabel("fração do orçamento de iterações"); ax.set_ylabel("gap do melhor custo (%)"); ax.legend()
fig.suptitle("Convergência (semente 1; gap 0 plotado em 0,001%)"); plt.tight_layout(); plt.savefig("convergencia.png", dpi=160); plt.close()
fig, axs = grid((11, 7))
for ax, i in zip(axs, insts):
    ax.boxplot([[100 * (int(r["custo"]) - OPT[i]) / OPT[i] for r in RES if r["instancia"] == i and r["algoritmo"] == a] for a in ("ils", "sa")], tick_labels=["ILS", "SA"])
    ax.set_title(i); ax.set_ylabel("gap final (%) — 10 réplicas")
fig.suptitle("Distribuição do gap final por réplica"); plt.tight_layout(); plt.savefig("boxplot.png", dpi=160); plt.close()
fig, axs = grid((10, 8))
for ax, i in zip(axs, insts):
    pts, sec = [], False
    for ln in open(f"../instancias/{i}.tsp"):
        if ln.startswith("NODE_COORD_SECTION"): sec = True; continue
        if ln.startswith("EOF"): break
        if sec: p = ln.split(); pts.append((float(p[1]), float(p[2])))
    b = min((r for r in RES if r["instancia"] == i), key=lambda r: int(r["custo"]))
    t = [int(v) - 1 for v in b["tour"].split()]; t.append(t[0])
    ax.plot([pts[k][0] for k in t], [pts[k][1] for k in t], "-o", ms=3, lw=1, color="#1f77b4")
    ax.set_title(f"{i}: custo {b['custo']} ({b['algoritmo'].upper()})"); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
plt.tight_layout(); plt.savefig("melhor_tour.png", dpi=160); plt.close()

def row(i, a): return next(r for r in S if r["instancia"] == i and r["algoritmo"] == a)

def table():
    h = "| Instância | Algoritmo | Ótimo | Melhor | Média | Pior | DP | Gap best (%) | Gap médio (%) | Ótimos atingidos | Tempo médio (s) |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
    for r in S:
        h += f"| {r['instancia']} | {r['algoritmo'].upper()} | {r['otimo']} | {r['melhor']} | {r['media']} | {r['pior']} | {r['desvio_padrao']} | {r['gap_melhor_pct']} | {r['gap_medio_pct']} | {r['acertos_otimo']}/10 | {r['tempo_medio_s']} |\n"
    return h

obs = ""
for i in insts:
    a, b = row(i, "ils"), row(i, "sa")
    obs += (f"- **{i}**: ILS obteve gap médio de {a['gap_medio_pct']}% (melhor {a['melhor']}) e SA {b['gap_medio_pct']}% (melhor {b['melhor']}); "
            f"o ILS atingiu o ótimo em {a['acertos_otimo']}/10 réplicas e o SA em {b['acertos_otimo']}/10.\n")

obs += "- **Custo computacional**: com os orçamentos adotados, o SA gasta menos tempo de CPU que o ILS em todas as instâncias (ex.: " + f"kroA200 {row('kroA200','sa')['tempo_medio_s']} s contra {row('kroA200','ils')['tempo_medio_s']} s"+"), portanto a comparação é por orçamento de iterações, não por tempo igual.\n"
rel = f"""# Metaheurísticas para o Problema do Caixeiro Viajante (TSPLIB)

**Disciplina:** Unidade 2 — Projeto Final (UFRN)
**Integrantes:** Rafael Goulart M. Guimarãe, Vanessa Freitas de Sousa e Luciana Gouveia Machado
**Instâncias avaliadas:** {', '.join(insts)}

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
- Máquina dos experimentos: {MAQUINA}.
- Métricas: melhor, média, pior, desvio padrão, gap, nº de réplicas que atingem o ótimo, tempo de CPU.
- Todo tour retornado é recalculado e validado pelo programa antes da saída.

## 4. Resultados

O gap best usa o menor custo entre as dez réplicas. O gap médio usa a média dos custos finais. O desvio padrão é amostral. Os tempos medem CPU durante a busca, incluindo a rota inicial e o refinamento. O carregamento da instância e o aquecimento do Numba ocorrem antes da medição.

{table()}
![Convergência](convergencia.png)

![Distribuição dos custos finais](boxplot.png)

![Melhor tour](melhor_tour.png)

## 5. Discussão
{obs}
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
"""
Path("relatorio.md").write_text(rel, encoding="utf-8")

