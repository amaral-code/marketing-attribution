"""Jornadas dos 8.000 leads, montadas a partir dos campos reais do gerador, com efeito plantado por canal (docs/premissas.md)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit

RAIZ = Path(__file__).resolve().parent.parent
CANAIS = ["email", "evento", "google_ads", "indicacao", "linkedin_ads", "organico", "webinar"]
BETA = np.array([0.15, 0.9, 0.05, 1.2, 0.20, 0.25, 0.8])  # na ordem de CANAIS
ELASTICIDADE = 0.7
TAXA_ALVO = 0.070
REALOCAR = 0.20


@lru_cache
def leads() -> pd.DataFrame:
    return pd.read_csv(RAIZ / "entrada" / "leads.csv")


@lru_cache
def valores_de_venda() -> np.ndarray:
    return pd.read_csv(RAIZ / "entrada" / "vendas.csv").valor.to_numpy()


@lru_cache
def custos() -> np.ndarray:
    c = pd.read_csv(RAIZ / "entrada" / "campaigns.csv")
    return c.groupby("channel").cost.sum().reindex(CANAIS).to_numpy()


def _logit_base(d: pd.DataFrame) -> np.ndarray:
    porte = d.company_size.map({"51-200": 0.3, "201-1000": 0.3, "1-10": -0.3}).fillna(0.0)
    cargo = d.seniority.isin(["diretor", "c-level"]) * 0.2
    return (1.0 * d.requested_demo + porte + cargo).to_numpy(dtype=float)


@dataclass
class Jornadas:
    toques: pd.DataFrame  # lead, ordem, canal (índice em CANAIS)
    origem: np.ndarray  # (n, 7) um 1 no canal de origem
    outros: np.ndarray  # (n, 7) toques fora a origem
    base: np.ndarray  # logit sem b0 e sem canais
    b0: float = 0.0

    def logit(self, fator=None) -> np.ndarray:
        f = np.ones(len(CANAIS)) if fator is None else np.asarray(fator, float)
        return self.b0 + self.base + np.log1p(self.origem + self.outros * f) @ BETA

    def receita_esperada(self, fator=None) -> float:
        """Receita esperada (R$) se o volume de cada canal for multiplicado por `fator`: leads de origem e toques."""
        f = np.ones(len(CANAIS)) if fator is None else np.asarray(fator, float)
        peso = self.origem @ f
        return float((peso * expit(self.logit(f))).sum() * valores_de_venda().mean())


def montar(semente: int, armadilha: bool = True) -> Jornadas:
    rng = np.random.default_rng(semente)
    d = leads()
    n = len(d)
    k = {c: i for i, c in enumerate(CANAIS)}
    demo = d.requested_demo.to_numpy()
    # (canal, quantos por lead, início e fim da posição na jornada, de 0 a 1)
    blocos = [
        ("email", d.email_opens.to_numpy(), 0.0, 1.0),
        ("organico", np.ceil(d.page_views.to_numpy() / 3).astype(int), 0.0, 1.0),
        ("webinar", d.attended_webinar.to_numpy(), 0.3, 0.7),
        ("linkedin_ads", rng.poisson(0.4, n), 0.0, 0.5),
        ("evento", rng.binomial(1, 0.08, n), 0.3, 0.7),
        ("google_ads", rng.poisson(0.5, n), 0.5, 1.0),
        ("google_ads", demo, 0.9 if armadilha else 0.0, 1.0),  # quem decidiu busca a marca
    ]
    lead_ids, tempos, canais = [np.arange(n)], [np.full(n, -1.0)], [d.channel.map(k).to_numpy()]
    outros = np.zeros((n, len(CANAIS)))
    for canal, qtd, ini, fim in blocos:
        idx = np.repeat(np.arange(n), qtd)
        lead_ids.append(idx)
        tempos.append(rng.uniform(ini, fim, len(idx)))
        canais.append(np.full(len(idx), k[canal]))
        outros[:, k[canal]] += qtd
    t = pd.DataFrame({"lead": np.concatenate(lead_ids), "t": np.concatenate(tempos), "canal": np.concatenate(canais)})
    t = t.sort_values(["lead", "t"], kind="stable").reset_index(drop=True)
    t["ordem"] = t.groupby("lead").cumcount()
    origem = np.zeros((n, len(CANAIS)))
    origem[np.arange(n), canais[0]] = 1.0
    j = Jornadas(t[["lead", "ordem", "canal"]], origem, outros, _logit_base(d))
    j.b0 = brentq(lambda b: expit(b + j.base + np.log1p(origem + outros) @ BETA).mean() - TAXA_ALVO, -15, 5)
    return j


def vender(j: Jornadas, semente: int) -> pd.DataFrame:
    """Sorteia quem comprou e o valor de cada venda (das 562 vendas reais)."""
    rng = np.random.default_rng(10_000 + semente)
    p = expit(j.logit())
    comprou = rng.random(len(p)) < p
    valor = np.where(comprou, rng.choice(valores_de_venda(), len(p)), 0.0)
    return pd.DataFrame({"lead": np.arange(len(p)), "comprou": comprou, "valor": valor})


def fator(orcamento_novo: np.ndarray) -> np.ndarray:
    return (np.asarray(orcamento_novo) / custos()) ** ELASTICIDADE


def verdade(j: Jornadas) -> np.ndarray:
    """Efeito de remoção verdadeiro de cada canal, normalizado para somar 1."""
    total = j.receita_esperada()
    efeito = np.array([total - j.receita_esperada(np.where(np.arange(len(CANAIS)) == i, 0.0, 1.0)) for i in range(len(CANAIS))])
    return efeito / efeito.sum()
