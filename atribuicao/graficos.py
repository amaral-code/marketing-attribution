"""python -m atribuicao.graficos: gráficos do README e CSV longo para o painel (Tableau / Power BI)."""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from atribuicao.dados import CANAIS, RAIZ

RES, IMG = RAIZ / "resultados", RAIZ / "imagens"
TEXTO, TEXTO2, GRADE = "#191919", "#666666", "#eeeeee"
MODELOS = ["primeiro_toque", "ultimo_toque", "linear", "markov", "shapley"]
NOME = {"primeiro_toque": "primeiro toque", "ultimo_toque": "último toque", "linear": "linear", "markov": "Markov",
        "shapley": "Shapley", "verdade": "verdade (efeito de remoção)"}
NOME_CANAL = {"email": "e-mail", "evento": "evento", "google_ads": "Google\nAds", "indicacao": "indicação",
              "linkedin_ads": "LinkedIn\nAds", "organico": "orgânico", "webinar": "webinar"}


def _ler(nome):
    return json.loads((RES / f"{nome}.json").read_text(encoding="utf-8"))


def _eixo(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#cccccc")
    ax.tick_params(colors=TEXTO2)
    ax.set_axisbelow(True)


def ganho():
    cen = {"base": ("com a armadilha do Google Ads", "#257de0"), "sem_armadilha": ("sem a armadilha", "#f47230")}
    fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
    _eixo(ax)
    ax.grid(axis="x", color=GRADE)
    y = np.arange(len(MODELOS))[::-1]
    for k, (nome, (rotulo, cor)) in enumerate(cen.items()):
        r = _ler(nome)
        for i, m in enumerate(MODELOS):
            v = 100 * r[m]["fracao_do_melhor"]["media"]
            ax.barh(y[i] + (0.2 if k == 0 else -0.2), v, height=0.36, color=cor, label=rotulo if i == 0 else None)
            ax.text(v + 1, y[i] + (0.2 if k == 0 else -0.2), f"{v:.0f}%", va="center", color=TEXTO, fontsize=8)
    ax.set_yticks(y, [NOME[m] for m in MODELOS], color=TEXTO)
    ax.set_xlim(0, 110)
    ax.set_ylim(-0.6, len(MODELOS) + 0.2)
    ax.set_xlabel("ganho de receita ao seguir o modelo, em % do melhor possível (média de 50 repetições)", color=TEXTO2, fontsize=9)
    ax.set_title("Último toque e Markov mandam dinheiro para o Google Ads", color=TEXTO, loc="left", fontsize=12)
    ax.legend(frameon=False, labelcolor=TEXTO, loc="upper left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8)
    fig.tight_layout()
    fig.savefig(IMG / "1-ganho.png")


def participacao():
    r = _ler("base")
    linhas = [*MODELOS, "verdade"]
    m = np.array([[100 * r[x]["participacao"][c] for c in CANAIS] for x in linhas])
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    azul = LinearSegmentedColormap.from_list("azul", ["#f4f8fd", "#257de0", "#0b3c78"])
    ax.imshow(m, cmap=azul, vmin=0, vmax=45, aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, f"{m[i, j]:.0f}%", ha="center", va="center", fontsize=9, color="white" if m[i, j] > 25 else TEXTO)
    ax.set_xticks(range(len(CANAIS)), [NOME_CANAL[c] for c in CANAIS], color=TEXTO)
    ax.set_yticks(range(len(linhas)), [NOME[x] for x in linhas], color=TEXTO)
    ax.axhline(len(MODELOS) - 0.5, color="white", linewidth=3)
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_title("Parte da receita dada a cada canal (média de 50 repetições)", color=TEXTO, loc="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(IMG / "2-participacao.png")


def movimento():
    r = _ler("base")
    linhas = [*MODELOS, "verdade"]
    m = np.array([[r[x]["movimento_r"][c] / 1000 for c in CANAIS] for x in linhas])
    fig, ax = plt.subplots(figsize=(8, 3.8), dpi=150)
    div = LinearSegmentedColormap.from_list("div", ["#c2410c", "#f7f7f7", "#257de0"])
    ax.imshow(m, cmap=div, norm=TwoSlopeNorm(0, -300, 300), aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            ax.text(j, i, f"{m[i, j]:+.0f}" if abs(m[i, j]) >= 0.5 else "0", ha="center", va="center", fontsize=9,
                    color="white" if abs(m[i, j]) > 180 else TEXTO)
    ax.set_xticks(range(len(CANAIS)), [NOME_CANAL[c] for c in CANAIS], color=TEXTO)
    ax.set_yticks(range(len(linhas)), [NOME[x] for x in linhas], color=TEXTO)
    ax.axhline(len(MODELOS) - 0.5, color="white", linewidth=3)
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_title("Para onde vão os 20% do orçamento (R$ mil, média)", color=TEXTO, loc="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(IMG / "3-movimento.png")


def painel():
    """Uma linha por cenário, repetição, modelo e canal: a fonte do painel."""
    partes = []
    for cen in ("base", "sem_armadilha", "so_convertidas"):
        d = pd.read_csv(RES / f"{cen}_rodadas.csv")
        for c in CANAIS:
            partes.append(pd.DataFrame({"cenario": cen, "semente": d.semente, "modelo": d.modelo, "canal": c,
                                        "participacao": d[f"part_{c}"], "movimento_r": d[f"mov_{c}"],
                                        "ganho_receita": d.ganho, "ganho_melhor": d.melhor, "erro_pp": d.erro_pp}))
    (RAIZ / "painel").mkdir(exist_ok=True)
    pd.concat(partes).to_csv(RAIZ / "painel" / "atribuicao.csv", index=False)


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    ganho()
    participacao()
    movimento()
    painel()
