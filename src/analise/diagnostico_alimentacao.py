"""Diagnóstico de previsibilidade da inflação de ALIMENTAÇÃO — insumo do plano v2.

Reproduz os números de `docs/planejamento/plano_modelagem_alimentacao.md`. Reaproveita
as funções de `diagnostico_previsibilidade_ipca` (mesma base, mesma origem móvel, mesma
régua), mas olha só para a comida: o grupo Alimentação e bebidas, os itens da cesta e as
16 UFs. Só lê o que já está em `data/` e não grava nada.

    python -m src.analise.diagnostico_alimentacao      # ~5 min

Convenção dos dois produtos (igual à do plano):

* **h=1**: previsão do mês seguinte só com o IPCA até o mês atual (AR(1) + sazonal).
* **fim do mês**: previsão do mês `t` no último dia de `t`, com o IPCA até `t-1` e o
  IGP-M e o dólar do próprio mês `t` (bloco `do_mes`), que já saíram nessa data.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.analise import diagnostico_previsibilidade_ipca as d

P = d.P

# Itens da tabela fato (códigos do IPCA), na ordem do notebook 10.
ITENS = {
    "1101002": "arroz", "1102": "farinhas", "1103003": "batata", "1103028": "tomate",
    "1104": "acucares", "1105": "hortalicas", "1107": "carnes", "1109": "carnes_ind",
    "1110": "aves_ovos", "1110009": "frango_inteiro", "1110010": "frango_pedacos",
    "1111": "leites", "1111004": "leite_longa_vida", "1112015": "pao_frances",
    "1113013": "oleo_soja", "1114022": "cafe",
}
VALIDACAO = (P("2019-01"), P("2023-12"))
TESTE = (P("2024-01"), P("2026-06"))


def rmse(y, p):
    q = pd.concat([y, p], axis=1).dropna()
    return float(np.sqrt(((q.iloc[:, 0] - q.iloc[:, 1]) ** 2).mean())), len(q)


def modelos(S, y):
    """As réguas e os candidatos simples para uma série nacional `y`."""
    m = {
        "média sazonal": d.backtest(S, y, 1, [], "2007-07"),
        "último mês": S[y].shift(1).loc[P(d.T0):P(d.T1)],
        "AR1 + sazonal (h=1)": d.backtest(S, y, 1, ["ar1"], "2007-07"),
        "AR1 + IGP-M/dólar do mês (fim do mês)": d.backtest(S, y, 1, ["ar1", "do_mes"], "2015-01", 3),
        "AR1 + clima (t-1)": d.backtest(S, y, 1, ["ar1", "clima"], "2015-01", 3),
        "AR1 + safra (t-1)": d.backtest(S, y, 1, ["ar1", "safra"], "2015-01", 3),
    }
    m["média: AR1 e AR1 + IGP-M/dólar"] = (m["AR1 + sazonal (h=1)"] + m["AR1 + IGP-M/dólar do mês (fim do mês)"]) / 2
    return m


def grupo_alimentacao(S):
    d.titulo("[A] Alimentação e bebidas, Brasil: réguas e candidatos, por janela")
    alvo = S["alim"].loc[P(d.T0):P(d.T1)]
    m = modelos(S, "alim")
    for nome, (a, b) in {"VALIDAÇÃO 2019-01 a 2023-12": VALIDACAO, "TESTE 2024-01 a 2026-06": TESTE,
                         "TUDO 2019-01 a 2026-06": (P(d.T0), P(d.T1))}.items():
        ii = alvo.loc[a:b].index
        print(f"\n--- {nome} (dp do alvo {alvo.loc[ii].std():.3f})")
        print(d.placar(alvo.loc[ii], {k: v.reindex(ii) for k, v in m.items()},
                       "média sazonal", "AR1 + sazonal (h=1)").to_string())
    print(f"\nPeso médio de Alimentação e bebidas no IPCA (2015-01 a 2026-06): "
          f"{d.nacional(d.largo(DF, '1', 'peso')).loc[P('2015-01'):P(d.T1)].mean():.1f} %")


def itens(S):
    d.titulo("[B] Itens da cesta, Brasil: R² fora da amostra contra a média sazonal (2019-01 a 2026-06)")
    linhas = {}
    for cod, nome in ITENS.items():
        v, w = d.largo(DF, cod, "var"), d.largo(DF, cod, "peso")
        S[nome] = d.nacional((v * w).reindex(columns=w.columns)) / d.nacional(w)
        alvo = S[nome].loc[P(d.T0):P(d.T1)]
        base, n = rmse(alvo, d.backtest(S, nome, 1, [], "2007-07"))
        lin = {"n": n, "dp": round(alvo.std(), 2), "RMSE média sazonal": round(base, 3)}
        for rot, (bl, ini, k) in {"AR1": (["ar1"], "2007-07", None),
                                   "AR1 + IGP-M/dólar do mês": (["ar1", "do_mes"], "2015-01", 3),
                                   "AR1 + clima": (["ar1", "clima"], "2015-01", 3),
                                   "AR1 + safra": (["ar1", "safra"], "2015-01", 3)}.items():
            e, _ = rmse(alvo, d.backtest(S, nome, 1, bl, ini, k))
            lin[f"R² {rot}"] = round(1 - e ** 2 / base ** 2, 2)
        linhas[nome] = lin
    print(pd.DataFrame(linhas).T.sort_values("R² AR1", ascending=False).to_string())


def por_uf(S):
    d.titulo("[C] Alimentação e bebidas por UF, h=1 (2019-01 a 2026-06, onde a UF tem histórico)")
    g = d.largo(DF, "1", "var")
    nac_ar1 = d.backtest(S, "alim", 1, ["ar1"], "2007-07")
    erros = {"média sazonal da UF": [], "AR1 da própria UF": [], "AR1 nacional (o mesmo número para todas)": []}
    linhas = {}
    for uf in g.columns:
        S[f"uf_{uf}"] = g[uf]
        y = g[uf].loc[P(d.T0):P(d.T1)]
        prev = {"média sazonal da UF": d.backtest(S, f"uf_{uf}", 1, [], "2007-07"),
                "AR1 da própria UF": d.backtest(S, f"uf_{uf}", 1, ["ar1"], "2007-07"),
                "AR1 nacional (o mesmo número para todas)": nac_ar1}
        # Os três modelos comparados nos MESMOS meses: AC, MA e SE só têm histórico desde 2018-05,
        # e os modelos da própria UF só começam depois de 30 meses de treino.
        q = pd.concat([y.rename("y"), *[p.rename(k) for k, p in prev.items()]], axis=1).dropna()
        lin = {}
        for k in prev:
            erros[k].append(q["y"] - q[k])
            lin[k] = round(float(np.sqrt(((q["y"] - q[k]) ** 2).mean())), 3)
        lin["n"] = len(q)
        linhas[uf] = lin
    print(pd.DataFrame(linhas).T.to_string())
    print("\nRMSE no painel (todas as UFs juntas):",
          {k: round(float(np.sqrt((pd.concat(v) ** 2).mean())), 3) for k, v in erros.items()})
    r = g.loc[P("2019-01"):P(d.T1)]
    r = r.sub(r.mean(axis=1), axis=0)
    z = pd.concat([r.stack(), r.shift(1).stack()], axis=1).dropna()
    print(f"Autocorrelação do desvio regional (UF − média das UFs) de um mês para o outro: {z.corr().iloc[0, 1]:.2f}")


def main() -> None:
    global DF
    pd.set_option("display.width", 220)
    DF = d.carregar_ipca_completo()
    var, _ = d.componentes(DF)
    S = d.montar_series(DF).join(var)
    grupo_alimentacao(S)
    itens(S)
    por_uf(S)


DF: pd.DataFrame

if __name__ == "__main__":
    main()
