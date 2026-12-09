"""Régua de avaliação dos modelos (fase F2 do plano v2).

Tudo o que mede um modelo mora aqui, para todos os notebooks usarem a mesma régua:

* `backtest` / `backtest_painel` — **origem móvel**: para prever o mês t, o modelo é
  reestimado só com meses anteriores a t. Não existe split aleatório neste projeto.
* `reguas` — os três modelos simples que todo candidato precisa vencer.
* `placar` — RMSE, MAE, viés, correlação, R² contra a média sazonal, Diebold-Mariano
  com erro-padrão robusto, acerto de direção.
* `bootstrap_delta`, `extremos`, `intervalo`, `moran` — os outros critérios do plano.

A regressão usada em todo o projeto (`ridge_previsao`) tem duas propriedades que evitam
vazamento: (1) as dummies de mês do ano entram sem penalização e são reestimadas a cada
origem, então a "anomalia" de cada preditor (o desvio do seu normal sazonal) é calculada
só com o treino; (2) a força da penalização (λ) é escolhida por validação *leave-one-out*
dentro do treino.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from src import config
from src.modelagem.base_alimentacao import P, UFS

T0, T1 = P("2019-01"), P("2026-06")   # janela de avaliação (validação + teste)
VALIDACAO = (P("2019-01"), P("2023-12"))
TESTE = (P("2024-01"), P("2026-06"))
LAMBDAS = np.logspace(-2, 5, 36)


# ============================================================================
# 1. A regressão
# ============================================================================
def sazonalidade(idx: pd.PeriodIndex, k: int | None) -> np.ndarray:
    """Dummies dos 12 meses (k=None) ou intercepto + k pares seno/cosseno (amostra curta)."""
    m = np.asarray(idx.month)
    if k is None:
        return np.eye(12)[m - 1]
    cols = [np.ones(len(m))]
    for j in range(1, k + 1):
        cols += [np.sin(2 * np.pi * j * m / 12), np.cos(2 * np.pi * j * m / 12)]
    return np.column_stack(cols)


def ridge_previsao(Ztr, Xtr, ytr, Zte, Xte, detalhar: bool = False):
    """Ridge com a parte sazonal (Z) livre e os preditores (X) penalizados.

    Passos: (1) tira de y e de X a média sazonal do treino; (2) padroniza X; (3) escolhe λ
    por leave-one-out no treino; (4) prevê. Com `detalhar`, devolve também a contribuição
    de cada preditor e da parte sazonal na previsão.
    """
    by = np.linalg.lstsq(Ztr, ytr, rcond=None)[0]
    saz = Zte @ by
    if Xtr is None or Xtr.shape[1] == 0:
        return (saz, saz, {}) if detalhar else saz
    ry = ytr - Ztr @ by
    bx = np.linalg.lstsq(Ztr, Xtr, rcond=None)[0]
    rx, rxte = Xtr - Ztr @ bx, Xte - Zte @ bx
    dp = rx.std(0)
    ok = dp > 1e-8
    rx, rxte = rx[:, ok] / dp[ok], rxte[:, ok] / dp[ok]
    U, s, Vt = np.linalg.svd(rx, full_matrices=False)
    uy, hz = U.T @ ry, (np.linalg.qr(Ztr)[0] ** 2).sum(1)
    melhor = (np.inf, LAMBDAS[-1])
    for lam in LAMBDAS:
        d = s ** 2 / (s ** 2 + lam)
        loo = (ry - U @ (d * uy)) / np.clip(1 - hz - ((U ** 2) * d).sum(1), 1e-3, None)
        melhor = min(melhor, (float(np.mean(loo ** 2)), lam))
    b = Vt.T @ ((s / (s ** 2 + melhor[1])) * uy)
    pred = saz + rxte @ b
    if not detalhar:
        return pred
    contrib = np.zeros((Xte.shape[0], Xte.shape[1]))
    contrib[:, ok] = rxte * b
    return pred, saz, contrib


def backtest(y: pd.Series, X: pd.DataFrame | None = None, ini: str = "2007-07", k: int | None = None,
             t0: pd.Period = T0, t1: pd.Period = T1, min_treino: int = 30, detalhar: bool = False, h: int = 1):
    """Origem móvel: previsão de cada mês de `t0` a `t1` com o modelo reestimado só com o passado.

    `X` já deve vir defasado pelo contrato de informação (`base_alimentacao.matriz_*`).
    Treina com as linhas completas de `ini` até t−h (h = horizonte: a previsão de t é feita
    em t−h, quando o alvo de t−h+1 em diante ainda não saiu); precisa de `min_treino` meses.
    Com `detalhar`, devolve um DataFrame com a previsão, a parte sazonal e a contribuição
    de cada preditor.
    """
    X = pd.DataFrame(index=y.index) if X is None else X
    d = pd.concat([y.rename("_y"), X], axis=1).loc[P(ini) if isinstance(ini, str) else ini:].dropna()
    cols = list(X.columns)
    out, det = {}, {}
    for t in pd.period_range(t0, t1, freq="M"):
        tr = d[d.index <= t - h]
        if t not in d.index or len(tr) < min_treino:
            continue
        te = d.loc[[t]]
        r = ridge_previsao(sazonalidade(tr.index, k), tr[cols].values if cols else None, tr["_y"].values,
                           sazonalidade(te.index, k), te[cols].values if cols else None, detalhar=detalhar)
        if detalhar:
            pred, saz, contrib = r
            out[t] = pred[0]
            det[t] = {"previsao": pred[0], "sazonal": saz[0], **({c: contrib[0, i] for i, c in enumerate(cols)} if cols else {})}
        else:
            out[t] = r[0]
    if detalhar:
        return pd.DataFrame(det).T
    return pd.Series(out, dtype=float)


def reguas(y: pd.Series, ini: str = "2007-07", t0=T0, t1=T1) -> dict:
    """As três réguas: média sazonal, último mês e AR(1) + sazonal (treino desde `ini`)."""
    return {
        "média sazonal": backtest(y, None, ini, t0=t0, t1=t1),
        "último mês": y.shift(1).loc[t0:t1],
        "AR(1) + sazonal": backtest(y, y.shift(1).rename("y_t-1").to_frame(), ini, t0=t0, t1=t1),
    }


def backtest_painel(r: pd.DataFrame, X: pd.DataFrame | None, anomalia: list | tuple = (),
                    saz_uf: bool = False, ini: str = "2015-01", t0=T0, t1=T1, min_meses: int = 24) -> pd.DataFrame:
    """Origem móvel em painel UF × mês, para o desvio regional `r` (mês × UF).

    * `saz_uf`: tira de r a média da própria UF naquele mês do ano (calculada no treino).
    * `anomalia`: colunas de X que viram desvio do normal da UF naquele mês do ano
      (normal calculado no treino; mês do ano sem histórico usa a média da UF).
    * O resto é uma Ridge com intercepto e λ por leave-one-out, empilhando as UFs.

    Devolve as previsões do desvio, mês × UF. Sem `saz_uf` e sem X, a previsão é zero
    (é a régua: "a UF segue o Brasil").
    """
    y = r.stack(future_stack=True).rename("_y")
    y.index.names = ["mes", "uf"]
    X = pd.DataFrame(index=y.index) if X is None else X
    d = pd.concat([y, X], axis=1).dropna()
    d = d[d.index.get_level_values("mes") >= P(ini)]
    cols = list(X.columns)
    mes = d.index.get_level_values("mes")
    cal = np.asarray(mes.month)
    ufv = np.asarray(d.index.get_level_values("uf"))
    out = {}
    for t in pd.period_range(t0, t1, freq="M"):
        tr, te = np.asarray(mes < t), np.asarray(mes == t)
        if te.sum() == 0 or len(set(mes[tr])) < min_meses:
            continue
        ytr, yte_idx = d["_y"].values[tr].copy(), d.index[te]
        base_te = np.zeros(te.sum())
        if saz_uf:
            m_uf = pd.Series(ytr).groupby([ufv[tr], cal[tr]]).mean()
            m_u = pd.Series(ytr).groupby(ufv[tr]).mean()
            f = lambda u, c: m_uf.get((u, c), m_u.get(u, 0.0))
            ytr = ytr - np.array([f(u, c) for u, c in zip(ufv[tr], cal[tr])])
            base_te = np.array([f(u, c) for u, c in zip(ufv[te], cal[te])])
        if cols:
            Xtr, Xte = d[cols].values[tr].astype(float).copy(), d[cols].values[te].astype(float).copy()
            for j, c in enumerate(cols):
                if c in anomalia:
                    s = pd.Series(Xtr[:, j])
                    n_uf, n_u = s.groupby([ufv[tr], cal[tr]]).mean(), s.groupby(ufv[tr]).mean()
                    g = lambda u, cc: n_uf.get((u, cc), n_u.get(u, 0.0))
                    Xtr[:, j] -= np.array([g(u, cc) for u, cc in zip(ufv[tr], cal[tr])])
                    Xte[:, j] -= np.array([g(u, cc) for u, cc in zip(ufv[te], cal[te])])
            pred = base_te + ridge_previsao(np.ones((tr.sum(), 1)), Xtr, ytr, np.ones((te.sum(), 1)), Xte)
        else:
            pred = base_te
        for (_, u), p in zip(yte_idx, pred):
            out[(t, u)] = p
    s = pd.Series(out)
    s.index.names = ["mes", "uf"]
    return s.unstack("uf")


# ============================================================================
# 2. Métricas
# ============================================================================
def _alinhar(*series):
    q = pd.concat(series, axis=1).dropna()
    return [q.iloc[:, i] for i in range(q.shape[1])]


def dm_hac(y: pd.Series, a: pd.Series, b: pd.Series, lags: int | None = None) -> tuple[float, float]:
    """Diebold-Mariano: o modelo `b` erra menos que `a`? Estatística > 0 quando sim.

    d_t = erro²(a) − erro²(b). A variância da média de d usa Newey-West com
    lags = ⌊n^(1/3)⌋, que corrige a autocorrelação dos erros. p-valor bilateral (normal).
    """
    yy, aa, bb = _alinhar(y, a, b)
    d = ((yy - aa) ** 2 - (yy - bb) ** 2).values
    n = len(d)
    if n < 10 or d.std() == 0:
        return np.nan, np.nan
    L = int(np.floor(n ** (1 / 3))) if lags is None else lags
    dc = d - d.mean()
    v = dc @ dc / n + 2 * sum((1 - j / (L + 1)) * (dc[j:] @ dc[:-j]) / n for j in range(1, L + 1))
    est = d.mean() / np.sqrt(v / n)
    return float(est), float(2 * stats.norm.sf(abs(est)))


def direcao(y: pd.Series, p: pd.Series) -> float:
    """% dos meses em que o modelo acerta se a inflação acelera ou desacelera em relação a t−1."""
    ant = y.shift(1)
    yy, pp, aa = _alinhar(y, p, ant)
    if np.allclose(pp, aa):  # "repetir o último mês" nunca prevê mudança: o critério não se aplica
        return np.nan
    return float((np.sign(pp - aa) == np.sign(yy - aa)).mean() * 100)


def placar(y: pd.Series, modelos: dict, ref: str = "média sazonal", base: str = "AR(1) + sazonal",
           meses: pd.PeriodIndex | None = None) -> pd.DataFrame:
    """Tabela de critérios. Todos os modelos são comparados **nos mesmos meses**."""
    q = pd.concat([y.rename("_y")] + [p.rename(k) for k, p in modelos.items()], axis=1)
    if meses is not None:
        q = q.reindex(meses)
    q = q.dropna()
    linhas = {}
    for nome in modelos:
        e = q["_y"] - q[nome]
        dm, pdm = (np.nan, np.nan) if nome == base or base not in q else dm_hac(q["_y"], q[base], q[nome])
        linhas[nome] = {
            "n": len(q), "RMSE": np.sqrt((e ** 2).mean()), "MAE": e.abs().mean(), "viés": -e.mean(),
            "corr": np.corrcoef(q["_y"], q[nome])[0, 1] if q[nome].std() > 0 else np.nan,
            "R² vs sazonal": 1 - (e ** 2).sum() / ((q["_y"] - q[ref]) ** 2).sum() if ref in q else np.nan,
            "DM vs AR(1)": dm, "p (DM)": pdm,
            "direção (%)": direcao(q["_y"], q[nome]),
        }
    return pd.DataFrame(linhas).T


def rmse(y: pd.Series, p: pd.Series) -> float:
    yy, pp = _alinhar(y, p)
    return float(np.sqrt(((yy - pp) ** 2).mean()))


def bootstrap_delta(y: pd.Series, a: pd.Series, b: pd.Series, bloco: int = 6, B: int = 2000,
                    semente: int = 0) -> dict:
    """Intervalo de 90 % para RMSE(a) − RMSE(b), por bootstrap em blocos de meses seguidos.

    Positivo = `b` erra menos. Blocos de 6 meses preservam a autocorrelação dos erros.
    """
    yy, aa, bb = _alinhar(y, a, b)
    ea, eb = (yy - aa).values ** 2, (yy - bb).values ** 2
    n = len(ea)
    rng = np.random.default_rng(semente)
    reps = []
    for _ in range(B):
        ini = rng.integers(0, n - bloco + 1, size=int(np.ceil(n / bloco)))
        idx = np.concatenate([np.arange(s, s + bloco) for s in ini])[:n]
        reps.append(np.sqrt(ea[idx].mean()) - np.sqrt(eb[idx].mean()))
    lo, hi = np.quantile(reps, [0.05, 0.95])
    return {"delta": float(np.sqrt(ea.mean()) - np.sqrt(eb.mean())), "ic90_inf": float(lo), "ic90_sup": float(hi),
            "n": n}


def extremos(y: pd.Series, p: pd.Series, q: float = 0.10) -> dict:
    """Viés (previsto − real) e MAE nos q% de meses mais altos, mais baixos e no miolo."""
    yy, pp = _alinhar(y, p)
    alto, baixo = yy >= yy.quantile(1 - q), yy <= yy.quantile(q)
    e = pp - yy
    return {"n_cauda": int(alto.sum()), "viés cauda alta": float(e[alto].mean()), "viés cauda baixa": float(e[baixo].mean()),
            "MAE cauda alta": float(e[alto].abs().mean()), "MAE cauda baixa": float(e[baixo].abs().mean()),
            "MAE miolo": float(e[~alto & ~baixo].abs().mean())}


def intervalo(y: pd.Series, p: pd.Series, nivel: float = 0.80, min_hist: int = 24) -> pd.DataFrame:
    """Intervalo por quantis dos erros passados (expanding): só usa erros de meses anteriores.

    Os quantis são assimétricos de propósito: se o modelo costuma errar mais para cima,
    o intervalo fica maior desse lado.
    """
    yy, pp = _alinhar(y, p)
    e = yy - pp
    a = (1 - nivel) / 2
    linhas = {}
    for i, t in enumerate(e.index):
        if i < min_hist:
            continue
        passado = e.iloc[:i]
        linhas[t] = {"y": yy[t], "previsao": pp[t], "inf": pp[t] + passado.quantile(a), "sup": pp[t] + passado.quantile(1 - a)}
    out = pd.DataFrame(linhas).T
    out["dentro"] = (out["y"] >= out["inf"]) & (out["y"] <= out["sup"])
    return out


# ============================================================================
# 3. Espaço: I de Moran
# ============================================================================
def matriz_vizinhanca(k: int = 3) -> pd.DataFrame:
    """Pesos espaciais: cada UF tem como vizinhas as k capitais mais próximas (distância
    geodésica entre as coordenadas da `data/processed/dim_uf.csv`), com linhas somando 1."""
    dim = pd.read_csv(config.DIM_UF).set_index("sigla_uf").loc[UFS]
    lat, lon = np.radians(dim["lat"].values), np.radians(dim["lon"].values)
    dlat, dlon = lat[:, None] - lat[None, :], lon[:, None] - lon[None, :]
    h = np.sin(dlat / 2) ** 2 + np.cos(lat[:, None]) * np.cos(lat[None, :]) * np.sin(dlon / 2) ** 2
    dist = 2 * 6371 * np.arcsin(np.sqrt(h))
    np.fill_diagonal(dist, np.inf)
    W = np.zeros_like(dist)
    for i in range(len(UFS)):
        W[i, np.argsort(dist[i])[:k]] = 1 / k
    return pd.DataFrame(W, index=UFS, columns=UFS)


def moran(valores: pd.Series, W: pd.DataFrame, permutacoes: int = 9999, semente: int = 0) -> dict:
    """I de Moran de um valor por UF, com p-valor por permutação (pseudo-p, unilateral).

    I > 0: UFs vizinhas parecidas (padrão espacial). I ≈ −1/(n−1): sem padrão.
    """
    v = valores.reindex(W.index).dropna()
    Wm = W.loc[v.index, v.index].values
    Wm = Wm / Wm.sum(axis=1, keepdims=True)
    z = (v - v.mean()).values
    n = len(z)

    def I(zz):
        return n / Wm.sum() * (zz @ Wm @ zz) / (zz @ zz)

    obs = I(z)
    rng = np.random.default_rng(semente)
    perm = np.array([I(rng.permutation(z)) for _ in range(permutacoes)])
    return {"I": float(obs), "esperado": -1 / (n - 1), "p": float(((perm >= obs).sum() + 1) / (permutacoes + 1)), "n": n}
