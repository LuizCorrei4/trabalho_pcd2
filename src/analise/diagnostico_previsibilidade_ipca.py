"""Diagnóstico de previsibilidade do IPCA — insumo do plano de modelagem.

Reproduz os números citados em `docs/planejamento/plano_modelagem_ipca.md`. Só lê
o que já está em `data/` e só usa pandas, numpy e scipy (o que está na `.venv`);
não grava nada.

    python -m src.analise.diagnostico_previsibilidade_ipca         # ~2 min
    python -m src.analise.diagnostico_previsibilidade_ipca --rf    # + Random Forest, ~10 min

Três regras que a estrutura deste arquivo existe para garantir:

* **Origem móvel.** Toda previsão de `t` usa só meses anteriores a `t`, com o
  modelo reestimado a cada mês. Não há split aleatório.
* **Sazonalidade e anomalia estimadas no treino.** As dummies de mês entram na
  regressão sem penalização e são reestimadas a cada origem, então a "anomalia"
  de cada variável nunca usa o futuro.
* **O holdout não é tocado.** A avaliação para em 2026-06. De 2026-07 em diante
  os dados existem em disco, mas ninguém olhou: é o teste virgem do plano.
"""

from __future__ import annotations

import sys
import warnings

import numpy as np
import pandas as pd
from scipy.optimize import nnls

from src import config

warnings.filterwarnings("ignore")

CHUNKS = config.DATA_RAW / "sidra_ipca" / "chunks"
MARCADORES = ["-", "...", "..", "X", ""]

# Janela de avaliação (o fim é o da tabela fato; depois disso é holdout).
T0, T1 = "2019-01", "2026-06"

# Peso de cada área urbana no IPCA nacional (estrutura POF 2017-18). `conferir_base`
# valida contra a série nacional do BCB; a Fase 1 do plano troca pelos oficiais.
PESO_UF = pd.Series(
    {"SP": .3228, "MG": .0969, "RJ": .0943, "RS": .0861, "PR": .0809, "BA": .0599,
     "GO": .0417, "DF": .0406, "PA": .0394, "PE": .0392, "CE": .0323, "ES": .0186,
     "MA": .0162, "MS": .0157, "SE": .0103, "AC": .0051}
)

# Componentes que se excluem e somam 100 % da cesta. Os três com dinâmica própria
# (combustível, energia, passagem) saem de dentro do grupo a que pertencem.
GRUPOS = {"11": "alim_dom", "12": "alim_fora", "2": "habitacao", "3": "artigos",
          "4": "vestuario", "5": "transportes", "6": "saude", "7": "despesas",
          "8": "educacao", "9": "comunicacao"}
DESTAQUES = {"2202": "energia", "5104": "comb_veic", "5101010": "passagem"}
PARTES = ["alim_dom", "alim_fora", "hab_sem_energia", "energia", "artigos", "vestuario",
          "transp_resto", "comb_veic", "passagem", "saude", "despesas", "educacao", "comunicacao"]
SEM_INERCIA = ("energia", "passagem")  # autocorrelação <= 0: média sazonal no lugar do AR


def P(s: str) -> pd.Period:
    return pd.Period(s, "M")


# ============================================================================
# 1. Base: IPCA completo a partir dos blocos brutos do SIDRA
# ============================================================================
def carregar_ipca_completo() -> pd.DataFrame:
    """Blocos brutos -> longo (mes, uf, cod, medida, v), com todos os itens do IPCA.

    O coletor baixa a classificação inteira (`c315/all`) e só depois filtra
    alimentos; os blocos guardam o índice geral, os 9 grupos e os subitens.
    """
    partes = []
    for arq in sorted(CHUNKS.glob("*.parquet")):
        d = pd.read_parquet(arq)
        d.columns = [str(c) for c in d.columns]
        item = next(c for c in d if "Geral, grupo" in c and "Código" not in c)
        mes = next(c for c in d if "Mês" in c and "Código" in c)
        medida = next(c for c in d if "Variável" in c and "Código" not in c)
        txt = d["Valor"].astype(str).str.strip()
        partes.append(pd.DataFrame({
            "mes": d[mes].astype(str), "uf": d["regiao_padronizada"].str[-2:],
            "item": d[item], "medida": d[medida],
            "v": pd.to_numeric(txt.where(~txt.isin(MARCADORES)), errors="coerce"),
        }).dropna(subset=["v"]))
    df = pd.concat(partes, ignore_index=True)
    df["mes"] = pd.PeriodIndex(df["mes"].str[:4] + "-" + df["mes"].str[4:6], freq="M")
    df["cod"] = df["item"].str.split(".").str[0].replace("Índice geral", "0")
    df["medida"] = np.where(df["medida"].str.contains("Peso"), "peso", "var")
    return df


def largo(df: pd.DataFrame, cod: str, medida: str) -> pd.DataFrame:
    return (df[(df["cod"] == cod) & (df["medida"] == medida)]
            .pivot_table(index="mes", columns="uf", values="v", aggfunc="first"))


def nacional(x: pd.DataFrame) -> pd.Series:
    """Média das UFs ponderada pelo peso regional, renormalizada pelas presentes."""
    w = x.notna().mul(PESO_UF.reindex(x.columns), axis=1)
    return (x.fillna(0) * w.div(w.sum(axis=1), axis=0)).sum(axis=1)


def componentes(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(variação %, peso %) nacionais das 13 partes de `PARTES`."""
    var, peso = {}, {}
    for cod, nome in {**GRUPOS, **DESTAQUES}.items():
        v, w = largo(df, cod, "var"), largo(df, cod, "peso")
        peso[nome] = nacional(w)
        var[nome] = nacional((v * w).reindex(columns=w.columns)) / peso[nome]
    var, peso = pd.DataFrame(var), pd.DataFrame(peso)
    var["passagem"], peso["passagem"] = var["passagem"].fillna(0), peso["passagem"].fillna(0)

    peso["hab_sem_energia"] = peso["habitacao"] - peso["energia"]
    var["hab_sem_energia"] = (
        var["habitacao"] * peso["habitacao"] - var["energia"] * peso["energia"]
    ) / peso["hab_sem_energia"]
    peso["transp_resto"] = peso["transportes"] - peso["comb_veic"] - peso["passagem"]
    var["transp_resto"] = (
        var["transportes"] * peso["transportes"] - var["comb_veic"] * peso["comb_veic"]
        - var["passagem"] * peso["passagem"]
    ) / peso["transp_resto"]
    return var[PARTES], peso[PARTES]


def montar_series(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por mês: alvos nacionais e candidatos a preditor."""
    s = pd.DataFrame({"geral": nacional(largo(df, "0", "var")),
                      "alim": nacional(largo(df, "1", "var"))})
    for cod, nome in {"1107": "carnes", "1103": "tuberculos", "1105": "hortalicas",
                      "5104001": "gasolina", "2201004": "glp"}.items():
        s[nome] = nacional(largo(df, cod, "var"))

    m = pd.read_parquet(config.DATA_INTERIM / "macro_br_mes.parquet")
    m = m.set_index(m["ano_mes"].dt.to_period("M")).drop(columns="ano_mes").astype(float)
    s["ipca_sgs433"] = m["ipca_mm"]
    s["geral"] = m["ipca_mm"].reindex(s.index).fillna(s["geral"])
    s["d_dolar"] = np.log(m["dolar_ptax_medio"]).diff() * 100
    s["igpm"], s["selic"] = m["igpm"], m["selic"]

    c = pd.read_parquet(config.DATA_INTERIM / "combustiveis_uf_mes.parquet")
    c["mes"] = pd.PeriodIndex(c["ano_mes"].astype(str), freq="M")
    s["anp_gasolina"] = c.groupby("mes")["comb_var_mm_gasolina"].median()
    s["anp_glp"] = c.groupby("mes")["comb_var_mm_glp_13kg"].median()

    cl = pd.read_parquet(config.DATA_INTERIM / "clima_uf_mes.parquet")
    cl["mes"] = pd.PeriodIndex(cl["ano_mes"].astype(str), freq="M")
    for col in ("chuva_mm_mes", "dias_calor_extremo", "max_dias_secos_seguidos"):
        s["c_" + col] = cl.groupby("mes")["clima_" + col].mean()

    sf = pd.read_parquet(config.DATA_INTERIM / "safra_uf_mes.parquet")
    sf["mes"] = sf["ano_mes"].dt.to_period("M")
    n = (sf.groupby(["produto", "ano_safra", "mes"])["producao_t"].sum().astype(float)
         .reset_index().sort_values(["produto", "mes"]))
    n["rev"] = n.groupby(["produto", "ano_safra"])["producao_t"].pct_change() * 100
    for prod in ("milho", "soja", "feijao", "arroz"):
        # janeiro não tem revisão (não há mês anterior na mesma safra): 0 = "sem notícia"
        s["s_" + prod] = n[n["produto"] == prod].set_index("mes")["rev"].clip(-50, 50)
        s.loc[(s.index >= P("2014-01")) & s["s_" + prod].isna(), "s_" + prod] = 0.0
    return s.sort_index()


# ============================================================================
# 2. Ridge com sazonalidade livre + backtest de origem móvel
# ============================================================================
LAMBDAS = np.logspace(-2, 5, 36)


def _saz(idx: pd.PeriodIndex, k: int | None) -> np.ndarray:
    """Dummies de mês (k=None) ou intercepto + k harmônicos (amostra curta)."""
    m = idx.month.values
    if k is None:
        return np.eye(12)[m - 1]
    cols = [np.ones(len(m))]
    for j in range(1, k + 1):
        cols += [np.sin(2 * np.pi * j * m / 12), np.cos(2 * np.pi * j * m / 12)]
    return np.column_stack(cols)


def _ridge(Ztr, Xtr, ytr, Zte, Xte):
    by = np.linalg.lstsq(Ztr, ytr, rcond=None)[0]
    if Xtr is None:
        return Zte @ by
    ry = ytr - Ztr @ by
    bx = np.linalg.lstsq(Ztr, Xtr, rcond=None)[0]
    rx, rxte = Xtr - Ztr @ bx, Xte - Zte @ bx
    dp = rx.std(0)
    ok = dp > 1e-8
    rx, rxte = rx[:, ok] / dp[ok], rxte[:, ok] / dp[ok]
    U, s, Vt = np.linalg.svd(rx, full_matrices=False)
    uy, hz = U.T @ ry, (np.linalg.qr(Ztr)[0] ** 2).sum(1)
    melhor = (np.inf, LAMBDAS[-1])
    for lam in LAMBDAS:  # lambda por validação leave-one-out, só com o treino
        d = s ** 2 / (s ** 2 + lam)
        loo = (ry - U @ (d * uy)) / np.clip(1 - hz - ((U ** 2) * d).sum(1), 1e-3, None)
        melhor = min(melhor, (float(np.mean(loo ** 2)), lam))
    b = Vt.T @ ((s / (s ** 2 + melhor[1])) * uy)
    return Zte @ by + rxte @ b


def preditores(S: pd.DataFrame, y: str, h: int, blocos: list[str]) -> pd.DataFrame:
    """Matriz de preditores; toda coluna está defasada ao menos `h` meses, exceto o
    bloco `do_mes` (IGP-M e dólar), que é conhecido antes da divulgação do IPCA."""
    c = {}
    if "ar1" in blocos:
        c["y1"] = S[y].shift(h)
    if "ar" in blocos:
        for k in range(3):
            c[f"y{k}"] = S[y].shift(h + k)
        c["y_m12"] = S[y].shift(h).rolling(12).mean()
    if "grupos" in blocos:
        for g in ("alim_dom", "alim_fora", "hab_sem_energia", "energia", "artigos", "vestuario",
                  "transp_resto", "comb_veic", "saude", "despesas", "glp"):
            c[g + "_0"], c[g + "_1"] = S[g].shift(h), S[g].shift(h + 1)
    if "macro" in blocos:
        for g in ("igpm", "d_dolar"):
            c[g + "_0"], c[g + "_1"] = S[g].shift(h), S[g].shift(h + 1)
        c["dolar_4a8"] = S["d_dolar"].shift(max(h, 4)).rolling(5).mean()
        c["dolar_1a6"] = S["d_dolar"].shift(h).rolling(6).mean()
        c["d_selic6"] = S["selic"].diff(6).shift(h)
    if "clima" in blocos:
        c["calor"] = S["c_dias_calor_extremo"].shift(h)
        c["calor3"] = S["c_dias_calor_extremo"].shift(h).rolling(3).mean()
        c["veranico"] = S["c_max_dias_secos_seguidos"].shift(h + 2)
        c["chuva3"] = S["c_chuva_mm_mes"].shift(h).rolling(3).mean()
    if "safra" in blocos:
        for p in ("milho", "soja", "feijao", "arroz"):
            c["s_" + p] = S["s_" + p].shift(h).rolling(2).mean()
    if "do_mes" in blocos:
        c.update(igpm_t=S["igpm"], igpm_t1=S["igpm"].shift(1), dol_t=S["d_dolar"], dol_t1=S["d_dolar"].shift(1))
    return pd.DataFrame(c)


def backtest(S, y, h, blocos, ini, k=None, t0=T0, t1=T1) -> pd.Series:
    X = preditores(S, y, h, blocos) if blocos else pd.DataFrame(index=S.index)
    d = pd.concat([S[y].rename("_y"), X], axis=1).loc[P(ini):].dropna()
    cols = list(X.columns)
    out = {}
    for t in pd.period_range(t0, t1, freq="M"):
        tr = d[d.index <= t - h]
        if t not in d.index or len(tr) < 30:
            continue
        te = d.loc[[t]]
        out[t] = _ridge(_saz(tr.index, k), tr[cols].values if cols else None, tr["_y"].values,
                        _saz(te.index, k), te[cols].values if cols else None)[0]
    return pd.Series(out, dtype=float)


# ============================================================================
# 3. Métricas
# ============================================================================
def dm(y, a, b) -> float:
    """Estatística de Diebold-Mariano simples; > 0 quando `b` erra menos que `a`."""
    q = pd.concat([y, a, b], axis=1, keys=["y", "a", "b"]).dropna()
    d = (q.y - q.a) ** 2 - (q.y - q.b) ** 2
    return float(d.mean() / (d.std() / np.sqrt(len(d)))) if d.std() > 0 else np.nan


def placar(y, modelos: dict, ref: str, base: str) -> pd.DataFrame:
    linhas = {}
    for nome, p in modelos.items():
        q = pd.concat([y, p, modelos[ref]], axis=1, keys=["y", "p", "r"]).dropna()
        e = q.y - q.p
        linhas[nome] = {
            "n": len(q), "RMSE": np.sqrt((e ** 2).mean()), "MAE": e.abs().mean(), "vies": -e.mean(),
            "corr": np.corrcoef(q.y, q.p)[0, 1],
            "R2_vs_sazonal": 1 - (e ** 2).sum() / ((q.y - q.r) ** 2).sum(),
            "DM_vs_AR1": np.nan if nome == base else dm(y, modelos[base], p),
        }
    return pd.DataFrame(linhas).T.round(3)


def titulo(t: str) -> None:
    print("\n" + "=" * 100 + f"\n{t}\n" + "=" * 100)


# ============================================================================
# 4. Blocos do diagnóstico
# ============================================================================
def conferir_base(df, S, var, peso):
    titulo("[1] Base: o IPCA completo já está em disco")
    g = largo(df, "0", "var")
    ini = g.apply(lambda s: s.first_valid_index()).astype(str)
    print("Índice geral por UF, 1º mês:", ini.value_counts().to_dict(), "| último mês:", str(g.index.max()))
    jan = (df["mes"] >= P("2015-01")) & (df["mes"] <= P("2026-06")) & (df["medida"] == "var")
    print("Códigos com cobertura completa (>= 2.088 UF-meses) na janela da fato:",
          int((df[jan].groupby("cod").size() >= 2088).sum()))
    e = (nacional(g) - S["ipca_sgs433"]).abs()
    print(f"Agregado das 16 UFs x SGS 433: MAE {e.loc[P('2015-01'):P(T1)].mean():.4f} pp (2015+), "
          f"{e.loc[P('2020-01'):P(T1)].mean():.4f} pp (2020+)")
    x = g.loc[P("2020-01"):P(T1)].dropna(axis=1)
    w, _ = nnls(x.values, S["ipca_sgs433"].loc[x.index].values)
    print("Pesos regionais implícitos (NNLS 2020+), desvio máx. dos usados:",
          round(float((pd.Series(w, x.columns) - PESO_UF).abs().max()), 4))
    soma = (var * peso).sum(axis=1) / peso.sum(axis=1)
    print(f"Soma das 13 partes x IPCA: MAE {(soma - S['geral']).abs().loc[P('2015-01'):P(T1)].mean():.4f} pp")

    for cod, nome in {"1": "alimentação", "5": "transportes"}.items():
        p, v = largo(df, cod, "peso"), largo(df, cod, "var")
        r = {}
        for rot, d in {"t-1": 1, "t": 0}.items():
            est = p.shift(1) * (1 + v.shift(d) / 100) / (1 + g.shift(d) / 100)
            r[rot] = (p - est).loc[P("2020-03"):P(T1)].abs().stack().median()
        print(f"Peso de {nome}: erro mediano se atualizado com preços de t-1 = {r['t-1']:.4f}; de t = {r['t']:.4f}"
              "  -> o peso de t já é conhecido em t-1")


def variancia(df, var, peso):
    titulo("[2] De onde vem a variação do IPCA (2015-01 a 2026-06)")
    for nome, cod in {"IPCA geral": "0", "Alimentação e bebidas": "1"}.items():
        d = largo(df, cod, "var").loc[P("2015-01"):P(T1)].stack().rename("v").reset_index()
        tot = ((d.v - d.v.mean()) ** 2).sum()

        def parte(chave):
            return ((d.groupby(chave).v.transform("mean") - d.v.mean()) ** 2).sum() / tot * 100
        print(f"{nome:22s} painel n={len(d)} dp={d.v.std():.3f} | mês explica {parte(d.mes):.1f}% · "
              f"UF {parte(d.uf):.1f}% · mês do ano {parte(d.mes.dt.month):.1f}%")

    def ac1(s):
        s = s - s.groupby(s.index.month).transform("mean")
        return np.corrcoef(s.values[1:], s.values[:-1])[0, 1]
    j = slice(P("2015-01"), P(T1))
    c = (var * peso / 100).loc[j]
    tab = pd.DataFrame({
        "peso_%": peso.loc[j].mean(), "dp": var.loc[j].std(),
        "AC1_dessaz": {n: ac1(var[n].loc[j]) for n in PARTES},
        "%_da_variancia": {n: np.cov(c[n], c.sum(axis=1))[0, 1] / c.sum(axis=1).var() * 100 for n in PARTES},
    }).sort_values("%_da_variancia", ascending=False)
    print(tab.round(2).to_string())
    print("Casos especiais: variação % e contribuição (p.p.) no índice")
    for m, parte_ in (("2020-04", "comb_veic"), ("2020-05", "comb_veic"), ("2021-07", "energia"), ("2021-09", "energia"),
                      ("2022-07", "comb_veic"), ("2022-08", "comb_veic"), ("2025-01", "energia"), ("2025-02", "energia")):
        v_, w_ = var.loc[P(m), parte_], peso.loc[P(m), parte_]
        print(f"  {m} {parte_:10s} {v_:+7.2f} %  -> {v_ * w_ / 100:+.2f} p.p.")


def horizonte_1(S):
    titulo(f"[3] Previsão 1 mês à frente (h=1), {T0} a {T1}, origem móvel")
    esp = {"AR1 + sazonal (2007+)": (["ar1"], "2007-07", None), "AR + grupos (2007+)": (["ar", "grupos"], "2007-07", None),
           "AR1 + sazonal (2007+, 3 harm.)": (["ar1"], "2007-07", 3), "AR1 + sazonal (2015+)": (["ar1"], "2015-01", 3), "AR + macro (2015+)": (["ar", "macro"], "2015-01", 3),
           "AR + clima (2015+)": (["ar", "clima"], "2015-01", 3), "AR + safra (2015+)": (["ar", "safra"], "2015-01", 3),
           "AR + macro + clima + safra (2015+)": (["ar", "macro", "clima", "safra"], "2015-01", 3)}
    for y, nome in {"geral": "IPCA GERAL", "alim": "ALIMENTAÇÃO E BEBIDAS"}.items():
        alvo = S[y].loc[P(T0):P(T1)]
        mod = {"média sazonal": backtest(S, y, 1, [], "2007-07"), "último mês": S[y].shift(1).loc[P(T0):P(T1)]}
        for rot, (bl, ini, k) in esp.items():
            mod[rot] = backtest(S, y, 1, bl, ini, k)
        print(f"\n--- {nome} (dp do alvo {alvo.std():.3f})")
        print(placar(alvo, mod, "média sazonal", "AR1 + sazonal (2007+)").to_string())


def horizontes(S):
    titulo("[4] Até que horizonte há sinal? R² fora da amostra do AR1 contra a média sazonal")
    linhas = {}
    for y in ("geral", "alim"):
        alvo = S[y].loc[P(T0):P(T1)]
        for h in (1, 2, 3, 6, 12):
            r, a = backtest(S, y, h, [], "2007-07"), backtest(S, y, h, ["ar1"], "2007-07")
            linhas[(y, h)] = {"RMSE_sazonal": np.sqrt(((alvo - r) ** 2).mean()), "RMSE_AR1": np.sqrt(((alvo - a) ** 2).mean()),
                              "R2": 1 - ((alvo - a) ** 2).sum() / ((alvo - r) ** 2).sum()}
    print(pd.DataFrame(linhas).T.round(3).to_string())
    for y in ("geral", "alim"):
        ac = ((1 + S[y] / 100).rolling(12).apply(np.prod, raw=True) - 1) * 100
        q = pd.concat([ac, ac.shift(1)], axis=1).loc[P(T0):P(T1)].dropna()
        print(f"Armadilha: acumulado em 12 meses ({y}), 'repetir o último valor' dá R² = "
              f"{1 - ((q.iloc[:, 0] - q.iloc[:, 1]) ** 2).sum() / ((q.iloc[:, 0] - q.iloc[:, 0].mean()) ** 2).sum():.3f}")


def repasse_anp(df) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Combustível do IPCA previsto pela ANP da própria UF e do próprio mês.

    Regressão empilhada (16 UFs), reestimada a cada mês só com o passado.
    """
    v, w = largo(df, "5104", "var"), largo(df, "5104", "peso")
    c = pd.read_parquet(config.DATA_INTERIM / "combustiveis_uf_mes.parquet")
    c["mes"] = pd.PeriodIndex(c["ano_mes"].astype(str), freq="M")
    x = c.pivot(index="mes", columns="sigla_uf", values="comb_var_mm_gasolina")[v.columns]
    a = pd.concat([v.stack().rename("y"), x.stack().rename("x")], axis=1).dropna().reset_index()
    a.columns = ["mes", "uf", "y", "x"]
    prev = {}
    for t in pd.period_range(T0, T1, freq="M"):
        tr, te = a[a.mes < t], a[a.mes == t]
        if len(te) >= 8:
            b = np.polyfit(tr.x, tr.y, 1)
            prev[t] = pd.Series(np.polyval(b, te.x.values), index=te.uf.values)
    prev = pd.DataFrame(prev).T
    prev.index = pd.PeriodIndex(prev.index, freq="M")
    b = np.polyfit(a[a.mes <= P(T1)].x, a[a.mes <= P(T1)].y, 1)
    print(f"Repasse ANP -> combustível do IPCA: beta {b[0]:.2f}, corr UF x mês "
          f"{a[a.mes <= P(T1)][['x', 'y']].corr().iloc[0, 1]:.3f}")
    return prev.reindex(columns=v.columns), v, w


def nowcast(df, S, var, peso):
    titulo("[5] Nowcast (fim do mês t, antes da divulgação do IPCA de t): soma das 13 partes")
    idx = pd.period_range(T0, T1, freq="M")
    print("corr no mesmo mês: ANP gasolina x combustíveis do IPCA", round(S[["anp_gasolina", "comb_veic"]].loc[:P(T1)].corr().iloc[0, 1], 3),
          "| ANP GLP x gás de botijão do IPCA", round(S[["anp_glp", "glp"]].loc[:P(T1)].corr().iloc[0, 1], 3),
          "| ANP gasolina de t-1 x combustíveis de t", round(S["anp_gasolina"].shift(1).loc[:P(T1)].corr(S["comb_veic"].loc[:P(T1)]), 3))
    anp_uf, _, w = repasse_anp(df)
    w = w.reindex(anp_uf.index)
    anp = nacional(anp_uf * w) / nacional(w)
    ar = {n: backtest(S, n, 1, ["ar1"], "2007-07") for n in PARTES}
    sz = {n: backtest(S, n, 1, [], "2007-07") for n in PARTES}
    tem = anp.reindex(idx).notna()
    comb = anp.reindex(idx).fillna(ar["comb_veic"])
    alim = backtest(S, "alim_dom", 1, ["ar1", "do_mes"], "2015-01", 3)
    W = peso.loc[idx] / 100

    def soma(**troca):
        return sum(troca.get(n, sz[n] if n in SEM_INERCIA else ar[n]) * W[n] for n in PARTES)
    y = S["geral"].reindex(idx)
    mod = {"média sazonal": backtest(S, "geral", 1, [], "2007-07"), "AR1 direto": backtest(S, "geral", 1, ["ar1"], "2007-07"),
           "partes, h=1 (sem ANP)": soma(), "partes + ANP do mês": soma(comb_veic=comb),
           "partes + ANP + IGP-M/dólar do mês": soma(comb_veic=comb, alim_dom=alim)}
    print(f"Meses do backtest com ANP utilizável: {int(tem.sum())} de {len(idx)}")
    for nome, ii in {"VALIDAÇÃO 2019-01 a 2023-12": idx[idx <= P("2023-12")], "TESTE 2024-01 a 2026-06": idx[idx >= P("2024-01")], "TUDO": idx}.items():
        print(f"\n--- {nome}")
        print(placar(y.loc[ii], {k: v.reindex(ii) for k, v in mod.items()}, "média sazonal", "AR1 direto").to_string())

    final = mod["partes + ANP + IGP-M/dólar do mês"]
    cima, baixo = y >= y.quantile(.9), y <= y.quantile(.1)
    print("\nExtremos (9 meses em cada cauda), viés médio (previsto - real):")
    for k in ("média sazonal", "AR1 direto", "partes + ANP + IGP-M/dólar do mês"):
        print(f"  {k:36s} cauda alta {(mod[k] - y)[cima].mean():+.2f} | cauda baixa {(mod[k] - y)[baixo].mean():+.2f} | MAE no miolo {(mod[k] - y)[~cima & ~baixo].abs().mean():.2f}")
    e = y - final
    li = {t: (final[t] + e[e.index < t].quantile(.1), final[t] + e[e.index < t].quantile(.9)) for t in idx[24:]}
    li = pd.DataFrame(li, index=["lo", "hi"]).T
    dentro = (y.loc[li.index] >= li.lo) & (y.loc[li.index] <= li.hi)
    print(f"Intervalo de 80 % por quantis de resíduo: cobertura {dentro.mean():.1%}, largura média {(li.hi - li.lo).mean():.2f} pp")
    prev = pd.DataFrame({n: (comb if n == "comb_veic" else alim if n == "alim_dom" else sz[n] if n in SEM_INERCIA else ar[n]) * W[n] for n in PARTES})
    ec = (var.loc[idx, PARTES] * W) - prev
    tot = ec.sum(axis=1)
    print("Quanto cada parte pesa no erro do nowcast (%):",
          pd.Series({n: np.cov(ec[n], tot)[0, 1] / tot.var() * 100 for n in PARTES}).round(0).sort_values(ascending=False).head(5).to_dict())
    perf = soma(comb_veic=comb, alim_dom=alim, energia=var["energia"].reindex(idx))
    print(f"Teto se a energia elétrica fosse conhecida: RMSE {np.sqrt(((y - perf) ** 2).mean()):.3f} (contra {np.sqrt(((y - final) ** 2).mean()):.3f})")
    return anp_uf


def alimentacao(df, S):
    titulo("[5b] Alimentação no domicílio: o que melhora o AR1?")
    sub = [str(c) for c in range(1101, 1117)]
    peso = pd.DataFrame({c: nacional(largo(df, c, "peso")) for c in sub})
    S = S.join(pd.DataFrame({c: nacional(largo(df, c, "var") * largo(df, c, "peso")) / peso[c] for c in sub}))
    y = S["alim_dom"].loc[P(T0):P(T1)]
    w = peso.loc[y.index].div(peso.loc[y.index].sum(axis=1), axis=0)
    mod = {"média sazonal": backtest(S, "alim_dom", 1, [], "2007-07"),
           "AR1 direto": backtest(S, "alim_dom", 1, ["ar1"], "2007-07"),
           "soma dos 16 subgrupos (AR1)": sum(backtest(S, c, 1, ["ar1"], "2007-07") * w[c] for c in sub),
           "AR1 + IGP-M/dólar do mês (2015+)": backtest(S, "alim_dom", 1, ["ar1", "do_mes"], "2015-01", 3),
           "AR1 + clima (2015+)": backtest(S, "alim_dom", 1, ["ar1", "clima"], "2015-01", 3),
           "AR1 + safra (2015+)": backtest(S, "alim_dom", 1, ["ar1", "safra"], "2015-01", 3)}
    mod["média de AR1, subgrupos e IGP-M/dólar"] = sum(mod[k] for k in list(mod)[1:4]) / 3
    print(placar(y, mod, "média sazonal", "AR1 direto").to_string())


def por_uf(df, S, anp_uf):
    titulo("[6] Nowcast por UF (só meses com ANP contínua: 2021-08 a 2026-06)")
    idx = pd.period_range("2021-08", T1, freq="M")
    g, v, w = largo(df, "0", "var"), largo(df, "5104", "var"), largo(df, "5104", "peso")
    S = S.copy()
    S["resto"] = nacional((g * 100 - v * w) / (100 - w))
    resto = backtest(S, "resto", 1, ["ar1"], "2007-07")
    y, wi = g.loc[idx], w.loc[idx] / 100

    def rep(s):
        return pd.DataFrame({u: s.reindex(idx) for u in y.columns})
    p = {"média sazonal nacional": rep(backtest(S, "geral", 1, [], "2007-07")),
         "AR1 nacional": rep(backtest(S, "geral", 1, ["ar1"], "2007-07")),
         "resto AR1 + ANP nacional": rep(resto) * (1 - wi) + rep(anp_uf.mean(axis=1)) * wi,
         "resto AR1 + ANP da própria UF": rep(resto) * (1 - wi) + anp_uf.reindex(idx) * wi}
    ref = None
    for nome, q in p.items():
        e = (y - q).stack().dropna()
        ref = ref or float((e ** 2).mean())
        d = pd.concat([y.sub(y.mean(axis=1), axis=0).stack(), q.sub(q.mean(axis=1), axis=0).stack()], axis=1).dropna()
        cr = d.corr().iloc[0, 1] if d.iloc[:, 1].std() > 1e-9 else np.nan
        print(f"{nome:32s} n={len(e)} RMSE por UF {np.sqrt((e ** 2).mean()):.3f} | R² vs sazonal {1 - (e ** 2).mean() / ref:.2f} | corr com o desvio regional {cr:.2f}")
    for nome, cod in {"IPCA geral": "0", "alimentação": "1"}.items():
        r = largo(df, cod, "var").loc[P("2019-01"):P(T1)]
        r = r.sub(r.mean(axis=1), axis=0)
        z = pd.concat([r.stack(), r.shift(1).stack()], axis=1).dropna()
        print(f"  autocorrelação do desvio regional de um mês para o outro ({nome}): {z.corr().iloc[0, 1]:.2f}")
    d = y.sub(y.mean(axis=1), axis=0)
    cont = {n: largo(df, c, "var").loc[idx] * largo(df, c, "peso").loc[idx] / 100 for n, c in {"combustíveis": "5104", "energia": "2202", "alimentação no domicílio": "11"}.items()}
    for n, c in cont.items():
        z = pd.concat([d.stack(), c.sub(c.mean(axis=1), axis=0).stack()], axis=1).dropna()
        print(f"  {n}: {np.cov(z.iloc[:, 0], z.iloc[:, 1])[0, 1] / z.iloc[:, 0].var() * 100:.0f}% da variância do desvio regional")


def armadilhas(com_rf: bool, S):
    titulo("[7] Armadilhas de vazamento na tabela fato (alvo: ipca_var_alimentacao)")
    f = pd.read_parquet(config.DATA_PROCESSED / "fato_alimentos_combustiveis_uf_mes.parquet").sort_values(["sigla_uf", "ano_mes"]).reset_index(drop=True)
    y = f["ipca_var_alimentacao"].values
    itens = [c for c in f if c.startswith("ipca_var_") and not c.startswith("ipca_var_alimentacao")]

    def r2(a, b):
        return 1 - ((a - b) ** 2).sum() / ((a - a.mean()) ** 2).sum()
    for nome, cols in {"16 itens do IPCA no mesmo mês": itens, "alvo relativo + IPCA cheio do mês": ["ipca_var_alimentacao_relativa", "macro_ipca_mm"]}.items():
        A = np.column_stack([np.ones(len(f)), f[cols].values])
        print(f"  {nome:36s} R² = {r2(y, A @ np.linalg.lstsq(A, y, rcond=None)[0]):.2f}  (parte do alvo: proibido em t)")
    if not com_rf:
        print("  (split aleatório x temporal e Random Forest: rode com --rf)")
        return
    feat = ["macro_dolar_ptax_medio", "macro_selic", "macro_igpm", "clima_chuva_mm_mes", "clima_temp_media", "clima_dias_calor_extremo",
            "clima_max_dias_secos_seguidos", "comb_preco_glp_13kg", "safra_producao_t_milho", "safra_producao_t_soja", "mes"]
    Z = f[feat].astype(float)
    Z = Z.fillna(Z.median()).values
    rng = np.random.default_rng(0)
    uf_fold = f["sigla_uf"].map({u: i % 5 for i, u in enumerate(rng.permutation(f["sigla_uf"].unique()))}).values
    for nome, dobra in {"K-fold aleatório": rng.integers(0, 5, len(f)), "K-fold por UF (o mês vaza)": uf_fold}.items():
        p = np.zeros(len(f))
        for k in range(5):
            p[dobra == k] = Floresta(40, 5, k).fit(Z[dobra != k], y[dobra != k]).predict(Z[dobra == k])
        print(f"  Random Forest, {nome:28s} R² = {r2(y, p):.2f}")
    p, q = np.full(len(f), np.nan), np.full(len(f), np.nan)
    for ano in range(2019, 2027):
        tr, te = (f["ano"] < ano).values, (f["ano"] == ano).values
        p[te] = Floresta(40, 5, ano).fit(Z[tr], y[tr]).predict(Z[te])
        q[te] = f[te]["mes"].map(f[tr].groupby("mes")["ipca_var_alimentacao"].mean())
    m = ~np.isnan(p)
    print(f"  Random Forest, {'temporal (2019-2026)':28s} R² = {r2(y[m], p[m]):.2f}  (média sazonal: {r2(y[m], q[m]):.2f})")

    titulo("[8] Random Forest x AR1 no nacional, h=1 (reestimado a cada 3 meses)")
    for alvo in ("geral", "alim"):
        yy = S[alvo].loc[P(T0):P(T1)]
        mod = {"média sazonal": backtest(S, alvo, 1, [], "2007-07"), "AR1 + sazonal": backtest(S, alvo, 1, ["ar1"], "2007-07")}
        for nome, bl, ini in (("RF: AR + grupos (2007+)", ["ar", "grupos"], "2007-07"), ("RF: tudo (2015+)", ["ar", "macro", "grupos", "clima", "safra"], "2015-01")):
            X = preditores(S, alvo, 1, bl)
            X["mes"], X["sen"], X["cos"] = X.index.month, np.sin(2 * np.pi * X.index.month / 12), np.cos(2 * np.pi * X.index.month / 12)
            d = pd.concat([S[alvo].rename("_y"), X], axis=1).loc[P(ini):].dropna()
            out = {}
            for i, t in enumerate(yy.index):
                if i % 3 == 0:
                    tr = d[d.index < t]
                    rf = Floresta(150, 3, 1).fit(tr.drop(columns="_y").values, tr["_y"].values)
                out[t] = rf.predict(d.loc[[t]].drop(columns="_y").values)[0]
            mod[nome] = pd.Series(out)
            mod[nome + " + AR1 (média)"] = (mod[nome] + mod["AR1 + sazonal"]) / 2
        print(f"\n--- {alvo}")
        print(placar(yy, mod, "média sazonal", "AR1 + sazonal").to_string())


# ============================================================================
# Random Forest mínimo em numpy (o scikit-learn não está instalado na .venv)
# ============================================================================
class Floresta:
    def __init__(self, n, minimo, semente):
        self.n, self.minimo, self.semente = n, minimo, semente

    def _cresce(self, X, y, idx, rng):
        yy, n = y[idx], len(idx)
        if n < 2 * self.minimo or yy.std() < 1e-12:
            return yy.mean()
        melhor = (0.0, None, None)
        tot = yy.sum()
        for f in rng.choice(X.shape[1], max(1, X.shape[1] // 3), replace=False):
            o = np.argsort(X[idx, f], kind="mergesort")
            xs, cs, nl = X[idx, f][o], np.cumsum(yy[o])[:-1], np.arange(1, n)
            g = cs ** 2 / nl + (tot - cs) ** 2 / (n - nl) - tot ** 2 / n
            g = np.where((xs[1:] > xs[:-1]) & (nl >= self.minimo) & (n - nl >= self.minimo), g, -np.inf)
            k = int(g.argmax())
            if g[k] > melhor[0] + 1e-12:
                melhor = (g[k], f, (xs[k] + xs[k + 1]) / 2)
        if melhor[1] is None:
            return yy.mean()
        m = X[idx, melhor[1]] <= melhor[2]
        return (melhor[1], melhor[2], self._cresce(X, y, idx[m], rng), self._cresce(X, y, idx[~m], rng))

    def fit(self, X, y):
        rng = np.random.default_rng(self.semente)
        self.arv = [self._cresce(X, y, rng.integers(0, len(y), len(y)), rng) for _ in range(self.n)]
        return self

    def _desce(self, no, X, idx, out):
        if not isinstance(no, tuple):
            out[idx] += no
            return
        m = X[idx, no[0]] <= no[1]
        self._desce(no[2], X, idx[m], out)
        self._desce(no[3], X, idx[~m], out)

    def predict(self, X):
        out = np.zeros(len(X))
        for a in self.arv:
            self._desce(a, X, np.arange(len(X)), out)
        return out / self.n


def main() -> None:
    pd.set_option("display.width", 220)
    df = carregar_ipca_completo()
    var, peso = componentes(df)
    S = montar_series(df).join(var)
    conferir_base(df, S, var, peso)
    variancia(df, var, peso)
    horizonte_1(S)
    horizontes(S)
    anp_uf = nowcast(df, S, var, peso)
    alimentacao(df, S)
    por_uf(df, S, anp_uf)
    armadilhas("--rf" in sys.argv, S)


if __name__ == "__main__":
    main()
