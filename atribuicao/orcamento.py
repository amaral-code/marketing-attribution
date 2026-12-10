"""Regra de realocação igual para todos os modelos, e a melhor realocação possível pela verdade."""
import numpy as np
from scipy.optimize import minimize

from atribuicao.dados import REALOCAR, Jornadas, custos, fator


def realocar(receita_atribuida: np.ndarray) -> np.ndarray:
    """Tira 20% do orçamento dos canais de pior retorno (no máximo metade de cada) e põe nos de melhor retorno,
    começando pelo melhor, cada um podendo no máximo dobrar (desvio 1 do protocolo)."""
    custo = custos()
    roi = np.asarray(receita_atribuida) / custo
    novo, sobra = custo.copy(), REALOCAR * custo.sum()
    ordem = np.argsort(roi)
    recebe = []
    for c in ordem[::-1]:
        if sobra <= 0:
            break
        recebe.append(c)
        sobra -= custo[c]
    tirar = REALOCAR * custo.sum()
    for c in ordem:
        if c in recebe or tirar <= 0:
            continue
        t = min(0.5 * custo[c], tirar)
        novo[c] -= t
        tirar -= t
    por = REALOCAR * custo.sum() - tirar
    for c in recebe:
        d = min(custo[c], por)
        novo[c] += d
        por -= d
    return novo


def ganho(j: Jornadas, orcamento: np.ndarray) -> float:
    """Variação da receita verdadeira esperada contra o orçamento atual."""
    return j.receita_esperada(fator(orcamento)) / j.receita_esperada() - 1


def melhor_possivel(j: Jornadas, candidatos: list[np.ndarray]) -> tuple[np.ndarray, float]:
    """Melhor realocação de até 20%, com no máximo metade tirada e o dobro posto em cada canal: SLSQP a partir de cada candidato."""
    custo = custos()
    total, k = REALOCAR * custo.sum(), len(custo)

    def orc(z):
        return custo - z[:k] + z[k:]

    limites = [(0, 0.5 * c) for c in custo] + [(0, c) for c in custo]
    restricoes = [{"type": "eq", "fun": lambda z: z[:k].sum() - z[k:].sum()}, {"type": "ineq", "fun": lambda z: total - z[:k].sum()}]
    melhor, valor = custo.copy(), 0.0
    for cand in candidatos:
        z0 = np.concatenate([np.clip(custo - cand, 0, None), np.clip(cand - custo, 0, None)])
        if (g := ganho(j, cand)) > valor:
            melhor, valor = cand, g
        r = minimize(lambda z: -ganho(j, orc(z)), z0, method="SLSQP", bounds=limites, constraints=restricoes, options={"maxiter": 300})
        if r.success and -r.fun > valor:
            melhor, valor = orc(r.x), -r.fun
    return melhor, valor
