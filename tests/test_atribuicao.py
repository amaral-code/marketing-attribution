import numpy as np
import pandas as pd
import pytest

from atribuicao import dados as D
from atribuicao import modelos as M
from atribuicao import orcamento as O


def _exemplo():
    """Jornadas: A -> venda (R$ 10), B -> nada, A B -> venda (R$ 20). A = canal 0, B = canal 1."""
    toques = pd.DataFrame({"lead": [0, 1, 2, 2], "ordem": [0, 0, 0, 1], "canal": [0, 1, 0, 1]})
    vendas = pd.DataFrame({"lead": [0, 1, 2], "comprou": [True, False, True], "valor": [10.0, 0.0, 20.0]})
    return toques, vendas


def test_markov_confere_com_a_conta_feita_a_mao():
    toques, vendas = _exemplo()
    m = M.transicoes(toques, vendas.comprou.to_numpy())
    assert M.chance_de_converter(m) == pytest.approx(2 / 3)
    assert M.chance_de_converter(m, sem=0) == pytest.approx(1 / 6)  # remoção de A: 75%
    assert M.chance_de_converter(m, sem=1) == pytest.approx(1 / 3)  # remoção de B: 50%
    assert M.markov(toques, vendas)[:2] == pytest.approx([18.0, 12.0])  # 0,75 e 0,50 -> 60% e 40% de R$ 30


def test_markov_confere_com_passeio_aleatorio():
    j = D.montar(0)
    v = D.vender(j, 0)
    m = M.transicoes(j.toques, v.comprou.to_numpy())
    p = m / m.sum(axis=1, keepdims=True).clip(min=1)
    rng = np.random.default_rng(0)
    chegou, n = 0, 20_000
    for _ in range(n):
        s = M.INICIO
        while s not in (M.CONVERSAO, M.NULO):
            s = rng.choice(len(p), p=p[s])
        chegou += s == M.CONVERSAO
    assert chegou / n == pytest.approx(M.chance_de_converter(m), abs=0.006)


def test_shapley_confere_com_a_conta_feita_a_mao_e_soma_o_total():
    toques, vendas = _exemplo()
    phi = M.shapley(toques, vendas)
    assert phi[:2] == pytest.approx([20.0, 10.0])  # v(A)=10, v(B)=0, v(AB)=30
    assert phi.sum() == pytest.approx(30.0)


def test_regras_em_sql_somam_a_receita_e_primeiro_toque_e_a_origem():
    j = D.montar(1)
    v = D.vender(j, 1)
    r = M.regras(j.toques, v)
    assert r.sum().to_numpy() == pytest.approx([v.valor.sum()] * 3)
    origem = pd.Series(v.valor.to_numpy()).groupby(j.origem.argmax(axis=1)).sum()
    assert r["primeiro_toque"].to_numpy() == pytest.approx(origem.reindex(range(len(D.CANAIS)), fill_value=0).to_numpy())


def test_jornadas_calibradas_e_verdade_coerente():
    j = D.montar(2)
    primeiro = j.toques[j.toques.ordem == 0].canal.to_numpy()
    assert (primeiro == j.origem.argmax(axis=1)).all()
    assert j.receita_esperada() / D.valores_de_venda().mean() / len(j.base) == pytest.approx(D.TAXA_ALVO, abs=1e-6)
    assert D.verdade(j).sum() == pytest.approx(1.0)
    assert (D.verdade(j) > 0).all()


def test_armadilha_poe_o_google_ads_no_fim_de_quem_pediu_demo():
    j = D.montar(3)
    demo = D.leads().requested_demo.to_numpy() == 1
    ultimo = j.toques.groupby("lead").canal.last().to_numpy()
    google = D.CANAIS.index("google_ads")
    com_demo, sem_demo = (ultimo[demo] == google).mean(), (ultimo[~demo] == google).mean()
    assert com_demo > 0.7 and com_demo > 3 * sem_demo  # medido: 77% contra 18%


def test_realocacao_respeita_os_limites():
    custo = D.custos()
    for receita in (custo[::-1].copy(), np.arange(1, 8.0), np.ones(7)):
        novo = O.realocar(receita)
        assert novo.sum() == pytest.approx(custo.sum())
        assert np.clip(custo - novo, 0, None).sum() == pytest.approx(D.REALOCAR * custo.sum())
        assert (novo >= 0.5 * custo - 1e-6).all() and (novo <= 2 * custo + 1e-6).all()


def test_orcamento_atual_nao_ganha_nada():
    j = D.montar(4)
    assert O.ganho(j, D.custos()) == pytest.approx(0.0)
