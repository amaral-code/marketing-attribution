"""Os 5 modelos de atribuição. Cada um devolve a receita atribuída a cada canal, na ordem de CANAIS."""
from itertools import combinations
from math import factorial

import duckdb
import numpy as np
import pandas as pd

from atribuicao.dados import CANAIS, RAIZ

K = len(CANAIS)
INICIO, CONVERSAO, NULO = K, K + 1, K + 2


def regras(toques: pd.DataFrame, vendas: pd.DataFrame) -> pd.DataFrame:
    """Primeiro toque, último toque e linear em SQL (DuckDB)."""
    con = duckdb.connect()
    con.register("toques", toques)
    con.register("vendas", vendas)
    r = con.execute((RAIZ / "sql" / "regras.sql").read_text(encoding="utf-8")).df().set_index("canal")
    return r.reindex(range(K), fill_value=0.0)


def transicoes(toques: pd.DataFrame, comprou: np.ndarray) -> np.ndarray:
    """Contagem de transições: início -> canais -> conversão ou nulo (com repetições do mesmo canal)."""
    lead, canal, ordem = toques.lead.to_numpy(), toques.canal.to_numpy(), toques.ordem.to_numpy()
    m = np.zeros((K + 3, K + 3))
    np.add.at(m, (np.full((ordem == 0).sum(), INICIO), canal[ordem == 0]), 1)
    mesmo = lead[1:] == lead[:-1]
    np.add.at(m, (canal[:-1][mesmo], canal[1:][mesmo]), 1)
    ultimo = np.append(~mesmo, True)
    np.add.at(m, (canal[ultimo], np.where(comprou[lead[ultimo]], CONVERSAO, NULO)), 1)
    return m


def chance_de_converter(contagem: np.ndarray, sem: int | None = None) -> float:
    """Probabilidade de chegar à conversão partindo do início; `sem` manda para o nulo tudo o que entraria no canal."""
    soma = contagem.sum(axis=1, keepdims=True)
    p = np.divide(contagem, soma, out=np.zeros_like(contagem), where=soma > 0)
    p[soma[:, 0] == 0, NULO] = 1.0
    if sem is not None:
        p[:, NULO] += p[:, sem]
        p[:, sem] = 0.0
    transitorios = list(range(K + 1))
    q = p[np.ix_(transitorios, transitorios)]
    x = np.linalg.solve(np.eye(K + 1) - q, p[transitorios, CONVERSAO])
    return float(x[INICIO])


def markov(toques: pd.DataFrame, vendas: pd.DataFrame) -> np.ndarray:
    comprou = np.zeros(int(toques.lead.max()) + 1, dtype=bool)  # indexado pelo id do lead
    comprou[vendas.lead[vendas.comprou].to_numpy()] = True
    m = transicoes(toques, comprou)
    base = chance_de_converter(m)
    remocao = np.array([1 - chance_de_converter(m, sem=c) / base for c in range(K)])
    return remocao / remocao.sum() * vendas.valor.sum()


def shapley(toques: pd.DataFrame, vendas: pd.DataFrame) -> np.ndarray:
    """v(S) = receita das jornadas vendidas cujos canais estão todos em S."""
    mascara = toques.groupby("lead").canal.agg(lambda c: int(np.bitwise_or.reduce(1 << np.unique(c))))
    vendidas = vendas.set_index("lead").loc[mascara.index]
    exata = np.zeros(1 << K)
    np.add.at(exata, mascara.to_numpy(), vendidas.valor.to_numpy())
    v = exata.copy()
    for i in range(K):  # soma sobre subconjuntos
        for s in range(1 << K):
            if s >> i & 1:
                v[s] += v[s ^ (1 << i)]
    phi = np.zeros(K)
    for i in range(K):
        resto = [c for c in range(K) if c != i]
        for tam in range(K):
            peso = factorial(tam) * factorial(K - tam - 1) / factorial(K)
            for comb in combinations(resto, tam):
                s = sum(1 << c for c in comb)
                phi[i] += peso * (v[s | 1 << i] - v[s])
    return phi


def todos(toques: pd.DataFrame, vendas: pd.DataFrame) -> pd.DataFrame:
    r = regras(toques, vendas)
    r["markov"] = markov(toques, vendas)
    r["shapley"] = shapley(toques, vendas)
    r.index = CANAIS
    return r
