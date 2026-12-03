"""Escada de modelos (fase F3 do plano v2).

Degraus:
    0  réguas (média sazonal, último mês, AR(1) + sazonal)       -> `validacao.reguas`
    1  o "modelo da EDA": AR(1) + mês do ano + IGP-M + dólar      -> `linear(blocos=("ar", "macro"))`
    2  degrau 1 + um bloco de cada vez (clima, safra, comb, seca)
    3  árvores no painel UF × mês                                 -> `arvores_painel`
    4  combinação: média simples dos aprovados                   -> `combinar`
    5  intervalo de 80 % por quantis de erro                      -> `validacao.intervalo`

Para as UFs, `regional` soma à previsão nacional uma previsão do desvio da UF.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from src.modelagem import validacao as v
from src.modelagem.base_alimentacao import (P, UFS, Base, desvio_regional, matriz_nacional, matriz_uf, nacional)

# Onde cada especificação começa a treinar e como trata a sazonalidade.
# Só IPCA: desde 2007-07, 12 dummies. Com outras fontes (que começam em 2014-2015): desde
# 2015-01, com 3 harmônicos no lugar das 12 dummies (menos parâmetros para uma amostra curta).
INICIO_HISTORIA, INICIO_FONTES = "2007-07", "2015-01"
HARMONICOS = 3


def linear(base: Base, y: pd.Series, blocos=("ar",), produto: str = "fim_mes", t0=v.T0, t1=v.T1,
           detalhar: bool = False):
    """Ridge sobre os blocos pedidos, com origem móvel.

    Só "ar" -> treina desde 2007-07 com 12 dummies (é a régua AR(1)). Com qualquer bloco
    externo -> desde 2015-01, com 3 harmônicos.
    """
    X = matriz_nacional(base, y, produto, blocos)
    so_ipca = set(blocos) <= {"ar"}
    return v.backtest(y, X, INICIO_HISTORIA if so_ipca else INICIO_FONTES, None if so_ipca else HARMONICOS,
                      t0=t0, t1=t1, detalhar=detalhar)


def combinar(*previsoes: pd.Series) -> pd.Series:
    """Média simples das previsões (só nos meses em que todas existem)."""
    return pd.concat(previsoes, axis=1).dropna().mean(axis=1)


# ============================================================================
# Painel UF × mês: régua por UF, camada regional e árvores
# ============================================================================
def reguas_uf(base: Base, t0=v.T0, t1=v.T1) -> dict:
    """Três previsões por UF (mês × UF): média sazonal da UF, AR(1) da própria UF e o AR(1)
    **nacional** repetido para todas as UFs."""
    ar_br = v.backtest(base.alvo_br, base.alvo_br.shift(1).to_frame("y_t-1"), INICIO_HISTORIA, t0=t0, t1=t1)
    saz, ar = {}, {}
    for uf in base.alvo_uf.columns:
        y = base.alvo_uf[uf]
        saz[uf] = v.backtest(y, None, INICIO_HISTORIA, t0=t0, t1=t1)
        ar[uf] = v.backtest(y, y.shift(1).to_frame("y_t-1"), INICIO_HISTORIA, t0=t0, t1=t1)
    nac = pd.DataFrame({uf: ar_br for uf in base.alvo_uf.columns})
    return {"média sazonal da UF": pd.DataFrame(saz), "AR(1) da própria UF": pd.DataFrame(ar),
            "AR(1) nacional, igual para todas": nac}


def rmse_painel(y: pd.DataFrame, previsoes: dict) -> pd.DataFrame:
    """RMSE por UF e no painel, com todas as previsões comparadas nos mesmos UF-meses."""
    pilha = pd.concat({k: p.stack(future_stack=True) for k, p in previsoes.items()}, axis=1)
    pilha["_y"] = y.stack(future_stack=True)
    pilha = pilha.dropna()
    pilha.index.names = ["mes", "uf"]
    por_uf = pilha.groupby(level="uf").apply(
        lambda g: pd.Series({k: np.sqrt(((g["_y"] - g[k]) ** 2).mean()) for k in previsoes} | {"n": len(g)}))
    painel = pd.Series({k: np.sqrt(((pilha["_y"] - pilha[k]) ** 2).mean()) for k in previsoes} | {"n": len(pilha)},
                       name="painel")
    return pd.concat([por_uf.reindex([u for u in UFS if u in por_uf.index]), painel.to_frame().T])


def regional(base: Base, prev_br: pd.Series, blocos=(), saz_uf: bool = False, t0=v.T0, t1=v.T1,
             y_uf: pd.DataFrame | None = None, y_br: pd.Series | None = None) -> pd.DataFrame:
    """Previsão por UF = previsão nacional + previsão do desvio regional da UF.

    Sem blocos e sem `saz_uf`, o desvio previsto é zero: é a régua "a UF segue o Brasil".
    `y_uf`/`y_br` permitem fazer o mesmo para um item (padrão: Alimentação e bebidas).
    """
    y_uf = base.alvo_uf if y_uf is None else y_uf
    y_br = base.alvo_br if y_br is None else y_br
    r = desvio_regional(y_uf, y_br)
    X = matriz_uf(base, r, blocos) if blocos else None
    anom = [c for c in (X.columns if X is not None else []) if c.split("_t-")[0] in ("chuva", "calor", "veranico")]
    ini = "2015-01"
    if "seca" in blocos:
        ini = "2020-01"
    rhat = v.backtest_painel(r, X, anomalia=anom, saz_uf=saz_uf, ini=ini, t0=t0, t1=t1)
    if rhat.empty:
        rhat = pd.DataFrame(0.0, index=pd.period_range(t0, t1, freq="M"), columns=r.columns)
    return rhat.add(prev_br.reindex(rhat.index), axis=0)


def _matriz_arvore(base: Base, produto: str) -> pd.DataFrame:
    """Preditores do painel de árvores, um por (mês, UF), respeitando o contrato."""
    y = base.alvo_uf
    r = desvio_regional(y, base.alvo_br)
    nac = matriz_nacional(base, base.alvo_br, produto, ("ar", "macro", "safra", "comb"))
    U = {c: base.uf[c].unstack("uf").reindex(index=y.index, columns=y.columns) for c in base.uf}
    cols = {
        "y_uf_t-1": y.shift(1), "y_uf_t-2": y.shift(2), "desvio_t-1": r.shift(1),
        "chuva_uf_t-1": U["chuva"].shift(1), "calor_uf_t-1": U["calor"].shift(1),
        "veranico_uf_t-2": U["veranico"].shift(2), "seca_uf_t-1": U["seca"].shift(1),
    }
    X = pd.DataFrame({k: df.stack(future_stack=True) for k, df in cols.items()})
    X.index.names = ["mes", "uf"]
    X = X.join(nac.rename(columns=lambda c: f"br_{c}"), on="mes")
    X["mes_do_ano"] = X.index.get_level_values("mes").month
    X["uf_codigo"] = pd.Categorical(X.index.get_level_values("uf"), categories=UFS).codes
    return X


def arvores_painel(base: Base, tipo: str = "hgb", produto: str = "fim_mes", t0=v.T0, t1=v.T1,
                   refit: int = 3, semente: int = 0) -> pd.DataFrame:
    """Árvores de decisão no painel UF × mês (degrau 3), com origem móvel.

    Treina com todas as UFs e meses anteriores a t (desde 2007-07; antes de 2015 as colunas
    de outras fontes ficam vazias e a árvore lida com isso). Reestima a cada `refit` meses
    para caber no tempo. `tipo`: "hgb" (HistGradientBoosting) ou "rf" (Random Forest).
    Devolve a previsão por UF (mês × UF).
    """
    from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor

    X = _matriz_arvore(base, produto)
    y = base.alvo_uf.stack(future_stack=True).rename("_y")
    y.index.names = ["mes", "uf"]
    d = X.join(y).dropna(subset=["_y", "y_uf_t-1"])
    d = d[d.index.get_level_values("mes") >= P(INICIO_HISTORIA)]
    mes = d.index.get_level_values("mes")
    feats = [c for c in X.columns]
    out, modelo = {}, None
    for i, t in enumerate(pd.period_range(t0, t1, freq="M")):
        if modelo is None or i % refit == 0:
            tr = d[mes < t]
            if tipo == "hgb":
                modelo = HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05, max_leaf_nodes=15,
                                                       min_samples_leaf=20, l2_regularization=1.0, random_state=semente)
            else:
                modelo = RandomForestRegressor(n_estimators=300, min_samples_leaf=10, max_features=0.33,
                                               random_state=semente, n_jobs=-1)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                modelo.fit(tr[feats].values, tr["_y"].values)
        te = d[mes == t]
        if len(te):
            for u, p in zip(te.index.get_level_values("uf"), modelo.predict(te[feats].values)):
                out[(t, u)] = p
    s = pd.Series(out)
    s.index.names = ["mes", "uf"]
    return s.unstack("uf").reindex(columns=[u for u in UFS if u in s.index.get_level_values("uf")])


def agregar_br(prev_uf: pd.DataFrame) -> pd.Series:
    """Previsões por UF -> previsão do Brasil, com os mesmos pesos regionais do alvo."""
    return nacional(prev_uf)
