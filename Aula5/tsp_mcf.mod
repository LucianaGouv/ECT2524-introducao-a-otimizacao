set CIDADES ordered;
set ARCOS := {i in CIDADES, j in CIDADES: i <> j};
set PRODUTOS := CIDADES diff {first(CIDADES)};

param d {CIDADES, CIDADES} >= 0;

var x {ARCOS} binary;
var f {ARCOS, PRODUTOS} >= 0;

minimize Distancia_Total:
    sum {(i, j) in ARCOS} d[i, j] * x[i, j];

subject to Uma_Chegada {j in CIDADES}:
    sum {i in CIDADES: i <> j} x[i, j] = 1;

subject to Uma_Saida {i in CIDADES}:
    sum {j in CIDADES: j <> i} x[i, j] = 1;

subject to Origem_Emite {k in PRODUTOS}:
    sum {j in CIDADES: j <> first(CIDADES)} f[first(CIDADES), j, k]
    - sum {j in CIDADES: j <> first(CIDADES)} f[j, first(CIDADES), k] = 1;

subject to Destino_Absorve {k in PRODUTOS}:
    sum {j in CIDADES: j <> k} f[k, j, k]
    - sum {j in CIDADES: j <> k} f[j, k, k] = -1;

subject to Conservacao_Fluxo {i in CIDADES diff {first(CIDADES)}, k in PRODUTOS: i <> k}:
    sum {j in CIDADES: j <> i} f[i, j, k]
    - sum {j in CIDADES: j <> i} f[j, i, k] = 0;

subject to Acoplamento {(i, j) in ARCOS, k in PRODUTOS}:
    f[i, j, k] <= x[i, j];
