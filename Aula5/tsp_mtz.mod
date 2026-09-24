set CIDADES ordered;
set ARCOS := {i in CIDADES, j in CIDADES: i <> j};

param d {CIDADES, CIDADES} >= 0;

var x {ARCOS} binary;
var u {i in CIDADES diff {first(CIDADES)}} integer >= 1 <= card(CIDADES) - 1;

minimize Distancia_Total:
    sum {(i, j) in ARCOS} d[i, j] * x[i, j];

subject to Uma_Chegada {j in CIDADES}:
    sum {i in CIDADES: i <> j} x[i, j] = 1;

subject to Uma_Saida {i in CIDADES}:
    sum {j in CIDADES: j <> i} x[i, j] = 1;

subject to Elimina_Subrotas_MTZ {
    i in CIDADES diff {first(CIDADES)},
    j in CIDADES diff {first(CIDADES)}: i <> j
}:
    u[i] - u[j] + (card(CIDADES) - 1) * x[i, j] <= card(CIDADES) - 2;
