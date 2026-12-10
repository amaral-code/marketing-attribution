"""python -m atribuicao.experimento: 50 repetições em 3 cenários; grava resultados/."""
import json
import time

import numpy as np
import pandas as pd

from atribuicao import dados as D
from atribuicao import modelos as M
from atribuicao import orcamento as O

RES = D.RAIZ / "resultados"
CENARIOS = {
    "base": {"armadilha": True, "so_convertidas": False},
    "sem_armadilha": {"armadilha": False, "so_convertidas": False},
    "so_convertidas": {"armadilha": True, "so_convertidas": True},
}


def uma_rodada(semente: int, armadilha: bool = True, so_convertidas: bool = False) -> list[dict]:
    j = D.montar(semente, armadilha)
    v = D.vender(j, semente)
    toques = j.toques
    if so_convertidas:  # o CRM só guardou a jornada de quem comprou
        toques = toques[v.comprou.to_numpy()[toques.lead.to_numpy()]]
        v = v[v.comprou]
    r = M.todos(toques, v)
    total = r["linear"].sum()
    r["verdade"] = D.verdade(j) * total
    recomendado = {m: O.realocar(r[m].to_numpy()) for m in r.columns}
    _, melhor = O.melhor_possivel(j, list(recomendado.values()))
    linhas = []
    for m in r.columns:
        participacao = r[m].to_numpy() / total
        orc = recomendado[m]
        linhas.append({
            "semente": semente, "modelo": m,
            "erro_pp": float(100 * np.abs(participacao - r["verdade"].to_numpy() / total).mean()),
            "ganho": O.ganho(j, orc), "melhor": melhor,
            **{f"part_{c}": float(p) for c, p in zip(D.CANAIS, participacao, strict=True)},
            **{f"mov_{c}": float(x) for c, x in zip(D.CANAIS, orc - D.custos(), strict=True)},
        })
    return linhas


def resumir(df: pd.DataFrame) -> dict:
    def ic(x):
        return {"media": round(float(x.mean()), 4), "ic95": [round(float(q), 4) for q in np.percentile(x, [2.5, 97.5])]}

    out = {}
    for m, g in df.groupby("modelo", sort=False):
        out[m] = {"erro_pp": ic(g.erro_pp), "ganho": ic(g.ganho), "fracao_do_melhor": ic(g.ganho / g.melhor),
                  "participacao": {c: round(float(g[f"part_{c}"].mean()), 4) for c in D.CANAIS},
                  "movimento_r": {c: round(float(g[f"mov_{c}"].mean())) for c in D.CANAIS}}
    out["melhor_possivel"] = ic(df.groupby("semente").melhor.first())
    return out


def rodar(nome: str, sementes, **kw) -> dict:
    t = time.time()
    df = pd.DataFrame([linha for s in sementes for linha in uma_rodada(s, **kw)])
    RES.mkdir(exist_ok=True)
    df.to_csv(RES / f"{nome}_rodadas.csv", index=False)
    r = resumir(df) | {"repeticoes": len(sementes), "segundos": round(time.time() - t, 1)}
    (RES / f"{nome}.json").write_text(json.dumps(r, indent=2, ensure_ascii=False), encoding="utf-8")
    return r


if __name__ == "__main__":
    for nome, kw in CENARIOS.items():
        r = rodar(nome, range(50), **kw)
        modelos = {m: x for m, x in r.items() if isinstance(x, dict) and "erro_pp" in x}
        print(nome, r["segundos"], "s", {m: (x["ganho"]["media"], x["erro_pp"]["media"]) for m, x in modelos.items()})
