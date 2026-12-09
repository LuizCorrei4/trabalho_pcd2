"""Base de modelagem da inflação de alimentos (fase F1 do plano v2).

Monta, a partir do que já está em disco, tudo o que os modelos usam:

* o **alvo** — variação % mensal do grupo *Alimentação e bebidas* do IPCA, por UF e
  agregada para o Brasil, desde 2006-07, tirada dos blocos brutos do SIDRA
  (`data/raw/sidra_ipca/chunks`, que o coletor baixa com a classificação inteira,
  `c315/all`);
* os **itens** da cesta (os 16 da tabela fato), também por UF e Brasil;
* os **preditores**, das tabelas de `data/interim/` e da tabela fato.

Regra de ouro: por padrão a base termina em **2026-06** (fim da tabela fato). Os meses
2026-07 e 2026-08 existem nos blocos, mas ficam lacrados para a conferência final (F6);
só `carregar_base(incluir_conferencia=True)` os devolve.

O **contrato de informação** (que dado se conhece em que data) está em
`matriz_nacional` e `matriz_uf`: toda coluna sai já defasada do jeito certo para o mês
que se quer prever.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src import config

CHUNKS = config.DATA_RAW / "sidra_ipca" / "chunks"
MARCADORES = ["-", "...", "..", "X", ""]  # o SIDRA usa esses textos para "sem valor"

FIM_ANALISE = pd.Period("2026-06", "M")
CONFERENCIA = (pd.Period("2026-07", "M"), pd.Period("2026-08", "M"))

# Peso de cada área urbana no IPCA nacional, em vigor desde 2020-01 (estrutura da POF
# 2017-18, divulgada pelo IBGE). Antes de 2020 os pesos oficiais eram outros; usar estes
# no período todo é uma aproximação, validada em `conferir_agregado` (o índice geral
# agregado assim reproduz a série nacional do BCB com erro médio de ~0,003 p.p. em 2020+).
PESO_UF = pd.Series(
    {"SP": .3228, "MG": .0969, "RJ": .0943, "RS": .0861, "PR": .0809, "BA": .0599,
     "GO": .0417, "DF": .0406, "PA": .0394, "PE": .0392, "CE": .0323, "ES": .0186,
     "MA": .0162, "MS": .0157, "SE": .0103, "AC": .0051}
)
UFS = list(PESO_UF.index)

# Os 16 itens da tabela fato: código do IPCA -> nome curto.
ITENS = {
    "1101002": "arroz", "1102": "farinhas", "1103003": "batata", "1103028": "tomate",
    "1104": "acucares", "1105": "hortalicas", "1107": "carnes", "1109": "carnes_ind",
    "1110": "aves_ovos", "1110009": "frango_inteiro", "1110010": "frango_pedacos",
    "1111": "leites", "1111004": "leite_longa_vida", "1112015": "pao_frances",
    "1113013": "oleo_soja", "1114022": "cafe",
}
NOME_ITEM = {
    "arroz": "arroz", "farinhas": "farinhas e massas", "batata": "batata-inglesa", "tomate": "tomate",
    "acucares": "açúcares", "hortalicas": "hortaliças", "carnes": "carnes", "carnes_ind": "carnes industr.",
    "aves_ovos": "aves e ovos", "frango_inteiro": "frango inteiro", "frango_pedacos": "frango em pedaços",
    "leites": "leites e derivados", "leite_longa_vida": "leite longa vida", "pao_frances": "pão francês",
    "oleo_soja": "óleo de soja", "cafe": "café moído",
}
# Itens com memória (R² do AR(1) >= 0,35 no diagnóstico) e perecíveis com hipótese climática (nb 11).
ITENS_MEMORIA = ["cafe", "arroz", "oleo_soja", "aves_ovos", "frango_pedacos", "farinhas"]
ITENS_PERECIVEIS = ["hortalicas", "tomate", "batata"]

PRODUTOS_SAFRA = ["milho", "soja", "feijao", "arroz"]


def P(s: str) -> pd.Period:
    return pd.Period(s, "M")


# ============================================================================
# 1. IPCA completo a partir dos blocos brutos
# ============================================================================
CACHE_IPCA = config.DATA_INTERIM / "ipca_completo_uf_mes.parquet"


def carregar_ipca_completo(usar_cache: bool = True) -> pd.DataFrame:
    """Blocos brutos do SIDRA -> tabela longa (mes, uf, cod, item, medida, v).

    `medida` é "var" (variação % no mês) ou "peso" (peso % no índice da UF).
    Cada bloco é um trimestre × nível territorial (N6 municípios, N7 regiões metropolitanas).
    Ler os 162 blocos leva ~1 min; `salvar_ipca_completo` grava uma cópia consolidada em
    `data/interim/ipca_completo_uf_mes.parquet`, que esta função usa quando existe.
    """
    if usar_cache and CACHE_IPCA.exists():
        df = pd.read_parquet(CACHE_IPCA)
        df["mes"] = pd.to_datetime(df["mes"]).dt.to_period("M")
        return df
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


def salvar_ipca_completo() -> dict:
    """Relê os blocos brutos e grava a cópia consolidada (inclui os meses lacrados: o corte
    em 2026-06 é feito por `carregar_base`, não pelo arquivo)."""
    df = carregar_ipca_completo(usar_cache=False)
    out = df.assign(mes=df["mes"].dt.to_timestamp())
    out.to_parquet(CACHE_IPCA, index=False)
    return {"arquivo": str(CACHE_IPCA.relative_to(config.RAIZ)), "linhas": len(out),
            "blocos_lidos": len(list(CHUNKS.glob("*.parquet"))), "primeiro_mes": str(df["mes"].min()),
            "ultimo_mes": str(df["mes"].max()), "codigos": int(df["cod"].nunique())}


def largo(df: pd.DataFrame, cod: str, medida: str) -> pd.DataFrame:
    """Uma série por UF (colunas) e um mês por linha, para um código e uma medida."""
    x = df[(df["cod"] == cod) & (df["medida"] == medida)].groupby(["mes", "uf"])["v"].first().unstack("uf")
    return x.reindex(columns=[u for u in UFS if u in x.columns])


def nacional(x: pd.DataFrame) -> pd.Series:
    """Média das UFs ponderada por `PESO_UF`, renormalizada pelas UFs presentes no mês."""
    w = x.notna().mul(PESO_UF.reindex(x.columns), axis=1)
    return (x.fillna(0) * w.div(w.sum(axis=1), axis=0)).sum(axis=1).where(w.sum(axis=1) > 0)


def nacional_item(df: pd.DataFrame, cod: str) -> pd.Series:
    """Item agregado para o Brasil: cada UF pesa `PESO_UF` × peso do item na UF."""
    v, w = largo(df, cod, "var"), largo(df, cod, "peso")
    return nacional((v * w).reindex(columns=w.columns)) / nacional(w)


# ============================================================================
# 2. A base
# ============================================================================
@dataclass
class Base:
    """Tudo o que os modelos usam. Índices são `pd.Period` mensais."""
    ipca: pd.DataFrame          # tabela longa do IPCA (para quem precisar de outros códigos)
    alvo_uf: pd.DataFrame       # Alimentação e bebidas, variação %: mês × UF
    alvo_br: pd.Series          # o mesmo, agregado para o Brasil
    itens_uf: dict              # nome do item -> DataFrame mês × UF
    itens_br: pd.DataFrame      # mês × item, agregado para o Brasil
    nac: pd.DataFrame           # preditores nacionais brutos, um mês por linha
    uf: pd.DataFrame            # preditores por UF, painel (mes, uf) — só 2015-01 a 2026-06
    fim: pd.Period              # último mês da base


def _safra_nacional() -> pd.DataFrame:
    """Revisão % da estimativa de produção do Brasil (27 UFs) e do RS para o arroz.

    A LSPA reestima a safra do ano inteiro todo mês. A revisão de `t` é a variação da
    estimativa entre `t−1` e `t` dentro da mesma safra; janeiro não tem mês anterior e
    vira 0 ("sem notícia"). Limitada a ±50 %, como na junção (`24_junta.py`).
    """
    sf = pd.read_parquet(config.DATA_INTERIM / "safra_uf_mes.parquet")
    sf["mes"] = sf["ano_mes"].dt.to_period("M")
    out = {}

    def revisao(g: pd.DataFrame) -> pd.Series:
        g = g.sort_values("mes")
        r = g.groupby("ano_safra")["producao_t"].pct_change() * 100
        return pd.Series(r.clip(-50, 50).fillna(0).values, index=g["mes"].values)

    br = sf.groupby(["produto", "ano_safra", "mes"], as_index=False)["producao_t"].sum()
    for p in PRODUTOS_SAFRA:
        out[f"safra_rev_{p}"] = revisao(br[br["produto"] == p])
    rs = sf[(sf["sigla_uf"] == "RS") & (sf["produto"] == "arroz")]
    out["safra_rev_arroz_rs"] = revisao(rs[["ano_safra", "mes", "producao_t"]])
    return pd.DataFrame(out)


def carregar_base(incluir_conferencia: bool = False) -> Base:
    """Monta a base. Sem `incluir_conferencia`, nada depois de 2026-06 é devolvido."""
    fim = CONFERENCIA[1] if incluir_conferencia else FIM_ANALISE
    df = carregar_ipca_completo()
    # Só os códigos que o projeto usa: índice geral (0, para conferir o agregado), o grupo
    # Alimentação e bebidas (1) e os 16 itens da tabela fato.
    df = df[(df["mes"] <= fim) & df["cod"].isin(["0", "1", *ITENS])]

    alvo_uf = largo(df, "1", "var")
    # Alimentação no Brasil: cada UF pesa pelo seu peso regional (mesma definição do
    # diagnóstico de previsibilidade, para os números baterem).
    alvo_br = nacional(alvo_uf)
    itens_uf = {nome: largo(df, cod, "var") for cod, nome in ITENS.items()}
    itens_br = pd.DataFrame({nome: nacional_item(df, cod) for cod, nome in ITENS.items()})

    # ---- preditores nacionais -------------------------------------------------
    m = pd.read_parquet(config.DATA_INTERIM / "macro_br_mes.parquet")
    m = m.set_index(m["ano_mes"].dt.to_period("M")).sort_index()
    nac = pd.DataFrame(index=pd.period_range("2006-07", fim, freq="M"))
    nac["igpm"] = m["igpm"].astype(float)
    nac["d_dolar"] = np.log(m["dolar_ptax_medio"].astype(float)).diff() * 100  # Δlog % do dólar médio

    cl = pd.read_parquet(config.DATA_INTERIM / "clima_uf_mes.parquet")
    cl = cl[cl["sigla_uf"].isin(UFS)]
    for col, nome in [("clima_chuva_mm_mes", "chuva"), ("clima_dias_calor_extremo", "calor"),
                      ("clima_max_dias_secos_seguidos", "veranico")]:
        nac[nome] = cl.groupby("ano_mes")[col].mean()  # média das 16 UFs do IPCA

    nac = nac.join(_safra_nacional())

    cb = pd.read_parquet(config.DATA_INTERIM / "combustiveis_uf_mes.parquet")
    cb = cb[cb["sigla_uf"].isin(UFS)]
    nac["diesel"] = cb.groupby("ano_mes")["comb_var_mm_diesel"].median()
    nac["glp"] = cb.groupby("ano_mes")["comb_var_mm_glp_13kg"].median()

    fato = pd.read_parquet(config.DATA_PROCESSED / "fato_alimentos_combustiveis_uf_mes.parquet")
    sev = fato[fato["seca_monitorado"]].groupby("ano_mes")["seca_severidade_media"]
    # Seca nacional só vale com >= 80 % das 16 UFs monitoradas (mesma regra do notebook 14).
    nac["seca"] = sev.mean().where(sev.count() >= 0.8 * len(UFS))
    nac = nac.loc[:fim]

    # ---- preditores por UF (painel) ----------------------------------------------
    uf = fato[["ano_mes", "sigla_uf", "clima_chuva_mm_mes", "clima_dias_calor_extremo",
               "clima_max_dias_secos_seguidos", "seca_severidade_media", "seca_monitorado",
               "comb_var_mm_diesel"]].rename(columns={
        "ano_mes": "mes", "sigla_uf": "uf", "clima_chuva_mm_mes": "chuva", "clima_dias_calor_extremo": "calor",
        "clima_max_dias_secos_seguidos": "veranico", "seca_severidade_media": "seca", "comb_var_mm_diesel": "diesel"})
    uf.loc[~uf["seca_monitorado"], "seca"] = np.nan  # NaN = UF fora do Monitor, nunca "sem seca"
    uf = uf.drop(columns="seca_monitorado").set_index(["mes", "uf"]).sort_index()

    return Base(ipca=df, alvo_uf=alvo_uf.loc[:fim], alvo_br=alvo_br.loc[:fim], itens_uf=itens_uf,
                itens_br=itens_br.loc[:fim], nac=nac, uf=uf, fim=fim)


# ============================================================================
# 3. Contrato de informação: matrizes de preditores já defasadas
# ============================================================================
# Produtos (seção 1 do plano):
#   "fim_mes" — previsão do mês t feita no último dia de t: IPCA até t−1; IGP-M e dólar de t.
#   "h1"      — previsão do mês t feita com informação até t−1 (o mesmo que prever o mês
#               seguinte logo depois de sair o IPCA). Só muda o bloco macro.
# INMET, ANP, LSPA e Monitor de Secas entram sempre com pelo menos 1 mês de atraso.
BLOCOS = ["macro", "clima", "safra", "comb", "seca"]
DEFASAGEM_MINIMA = {  # meses de atraso mínimo de cada família, por produto
    "ipca": {"fim_mes": 1, "h1": 1},
    "igpm": {"fim_mes": 0, "h1": 1},
    "dolar": {"fim_mes": 4, "h1": 4},   # a EDA (nb 14) achou o efeito de 4 a 8 meses depois
    "inmet": {"fim_mes": 1, "h1": 1},
    "lspa": {"fim_mes": 1, "h1": 1},
    "anp": {"fim_mes": 1, "h1": 1},
    "seca": {"fim_mes": 1, "h1": 1},
}


def matriz_nacional(base: Base, y: pd.Series, produto: str = "fim_mes",
                    blocos: tuple | list = ("ar",)) -> pd.DataFrame:
    """Preditores para prever a série nacional `y` no mês t, respeitando o contrato.

    Blocos: "ar" (y em t−1), "macro", "clima", "safra", "comb", "seca".
    Cada coluna da linha t só usa dados publicados até a data da previsão de t.
    """
    n = base.nac
    k_ig = DEFASAGEM_MINIMA["igpm"][produto]
    c = {}
    if "ar" in blocos:
        c["y_t-1"] = y.shift(1)
    if "macro" in blocos:
        c[f"igpm_t-{k_ig}"] = n["igpm"].shift(k_ig)
        c[f"igpm_t-{k_ig + 1}"] = n["igpm"].shift(k_ig + 1)
        c["dolar_media_t-4_a_t-8"] = n["d_dolar"].shift(4).rolling(5).mean()
    if "clima" in blocos:
        c["chuva_t-1"] = n["chuva"].shift(1)
        c["calor_t-1"] = n["calor"].shift(1)
        c["veranico_t-2"] = n["veranico"].shift(2)
    if "safra" in blocos:
        for p in PRODUTOS_SAFRA:
            c[f"safra_{p}_media_t-1_t-2"] = n[f"safra_rev_{p}"].shift(1).rolling(2).mean()
    if "safra_arroz_rs" in blocos:
        c["safra_arroz_rs_media_t-1_t-2"] = n["safra_rev_arroz_rs"].shift(1).rolling(2).mean()
    if "comb" in blocos:
        c["diesel_t-1"] = n["diesel"].shift(1)
        c["glp_t-1"] = n["glp"].shift(1)
    if "seca" in blocos:
        c["seca_t-1"] = n["seca"].shift(1)
    return pd.DataFrame(c, index=y.index)


def desvio_regional(alvo_uf: pd.DataFrame, alvo_br: pd.Series) -> pd.DataFrame:
    """Camada regional: quanto a UF ficou acima ou abaixo do Brasil no mês (p.p.)."""
    return alvo_uf.sub(alvo_br, axis=0)


def matriz_uf(base: Base, r: pd.DataFrame, blocos: tuple | list = ("ar",)) -> pd.DataFrame:
    """Preditores do desvio regional `r` (mês × UF), em painel (mes, uf).

    Blocos: "ar" (desvio da própria UF em t−1), "clima" (chuva e calor da UF em t−1,
    veranico em t−2), "seca" (severidade da UF em t−1), "comb" (diesel da UF menos a
    mediana das UFs, em t−1). As variáveis de clima entram brutas; a anomalia (desvio do
    normal da UF naquele mês do ano) é calculada **dentro do treino** por `validacao`.
    """
    def lag(df: pd.DataFrame, k: int) -> pd.Series:
        return df.shift(k).stack(future_stack=True)

    c = {}
    if "ar" in blocos:
        c["desvio_t-1"] = lag(r, 1)
    U = {col: base.uf[col].unstack("uf").reindex(index=r.index, columns=r.columns) for col in base.uf}
    if "clima" in blocos:
        c["chuva_t-1"], c["calor_t-1"], c["veranico_t-2"] = lag(U["chuva"], 1), lag(U["calor"], 1), lag(U["veranico"], 2)
    if "seca" in blocos:
        c["seca_t-1"] = lag(U["seca"], 1)
    if "comb" in blocos:
        c["diesel_rel_t-1"] = lag(U["diesel"].sub(U["diesel"].median(axis=1), axis=0), 1)
    X = pd.DataFrame(c)
    X.index.names = ["mes", "uf"]
    return X


def truncar(base: Base, t: pd.Period) -> Base:
    """A base como ela seria vista no mês t: tudo depois de t é apagado.

    Usada no teste de truncamento: a linha t da matriz de preditores tem de ser idêntica
    com a base inteira e com a base cortada em t (senão, a linha t usa o futuro).
    """
    corte = lambda x: x.loc[:t] if x.index.nlevels == 1 else x[x.index.get_level_values("mes") <= t]
    return Base(ipca=base.ipca[base.ipca["mes"] <= t], alvo_uf=corte(base.alvo_uf), alvo_br=corte(base.alvo_br),
                itens_uf={k: corte(x) for k, x in base.itens_uf.items()}, itens_br=corte(base.itens_br),
                nac=corte(base.nac), uf=corte(base.uf), fim=t)


# ============================================================================
# 4. Conferências da base
# ============================================================================
def conferir_agregado(base: Base) -> dict:
    """Quão bem a agregação por `PESO_UF` reproduz a série nacional oficial (BCB, SGS 433)."""
    m = pd.read_parquet(config.DATA_INTERIM / "macro_br_mes.parquet")
    sgs = m.set_index(m["ano_mes"].dt.to_period("M"))["ipca_mm"].astype(float)
    geral = nacional(largo(base.ipca, "0", "var"))
    e = (geral - sgs).abs().dropna()
    return {"mae_2015": float(e.loc[P("2015-01"):FIM_ANALISE].mean()),
            "mae_2020": float(e.loc[P("2020-01"):FIM_ANALISE].mean()),
            "max_2015": float(e.loc[P("2015-01"):FIM_ANALISE].max())}


def conferir_contra_fato(base: Base) -> dict:
    """O alvo por UF tirado dos blocos é o mesmo `ipca_var_alimentacao` da tabela fato?"""
    f = pd.read_parquet(config.DATA_PROCESSED / "fato_alimentos_combustiveis_uf_mes.parquet")
    f = f.set_index(["ano_mes", "sigla_uf"])["ipca_var_alimentacao"]
    g = base.alvo_uf.loc[P("2015-01"):FIM_ANALISE].stack()
    g.index.names = f.index.names = ["mes", "uf"]
    j = pd.concat([g.rename("blocos"), f.rename("fato")], axis=1)
    return {"linhas": len(j), "so_blocos": int(j["fato"].isna().sum()), "so_fato": int(j["blocos"].isna().sum()),
            "dif_max": float((j["blocos"] - j["fato"]).abs().max())}
