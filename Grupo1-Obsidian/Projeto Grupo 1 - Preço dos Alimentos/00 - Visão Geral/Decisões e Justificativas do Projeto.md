
> **Projeto:** O que realmente move o preço da comida no Brasil?  
> **Subtítulo:** Anomalias climáticas, custo logístico e macroeconomia na volatilidade regional da cesta básica  
> **Disciplina:** SSC0957 — Prática em Ciência de Dados II  
> **Referência técnica:** notebook `08_decisoes_e_resultado_da_juncao.ipynb` (decisões 1 a 34, dados) · notebooks `09` a `14` (EDA, decisões 35 a 41) · notebooks `15` a `19` (modelagem, decisões 42 a 54)
> **Última atualização:** 09/12/2026 · índice geral em [[Índice do Projeto]]

Esta nota registra as principais decisões tomadas ao longo do desenvolvimento do projeto e as justificativas para cada uma delas. O objetivo é manter um histórico das escolhas metodológicas, facilitando a compreensão, reprodução e apresentação do projeto.

> [!info] Status atual (09/12/2026) **Concluído:** planejamento, coleta das 6 fontes, junção em uma tabela única (`UF × mês`), análise exploratória (notebooks 09 a 14), modelagem (notebooks 15 a 19), 3ª apresentação e vídeo final.
> **Próximo passo principal:** clima ponderado pela produção (T-022, repriorizado). As 12 inconsistências de registro foram resolvidas com o grupo em 09/12/2026: [[Inconsistências e Pendências de Registro]].
> Detalhe das fontes: [[Resumo]] · junção: [[Integração das Bases]] · EDA: [[Achados da EDA por Notebook]] · modelagem: [[Resultados da Modelagem]] · cronologia: [[Linha do Tempo do Projeto]].

---

## 1. Escolha do tema

### Contexto

O projeto surgiu a partir de uma discussão sobre possíveis relações entre fenômenos climáticos e impactos econômicos. Inicialmente, foram consideradas diferentes possibilidades, como:

- Ondas de calor na Europa;
- Impactos do El Niño na economia;
- Relações entre eventos climáticos e preços de alimentos.

As opções foram comparadas por três critérios: **dados disponíveis**, **possibilidade de cruzar fontes diferentes** e **relevância do problema**. Também se quis evitar fontes com as quais o grupo já teve dificuldade em trabalhos anteriores (como o DataSUS). Após essa discussão, decidimos investigar a relação entre **anomalias climáticas, custos logísticos, fatores macroeconômicos e preços de alimentos no Brasil**.

### Por que escolhemos este tema?

- **Relevância econômica:** alimentos possuem impacto direto no orçamento das famílias e na inflação;
- **Relevância regional:** os preços podem variar significativamente entre diferentes regiões do Brasil;
- **Possível influência climática:** eventos extremos e alterações nas condições climáticas podem afetar produção e oferta de alimentos;
- **Influência logística:** custos de transporte e distribuição podem contribuir para diferenças regionais nos preços;
- **Influência macroeconômica:** inflação, câmbio, juros e outras variáveis econômicas podem afetar os preços dos alimentos;
- **Viabilidade dos dados:** são públicos e em formato de tabela (sem mapas de satélite nem PDFs complicados), e permitem combinar dados climáticos, agrícolas, econômicos e de preços.

### Pergunta central

> **Quais fatores ajudam a explicar a volatilidade regional dos preços dos alimentos no Brasil?**

A partir dessa pergunta, buscamos investigar principalmente a contribuição de:

1. Anomalias climáticas;
2. Produção e estimativas de safra;
3. Custos logísticos;
4. Variáveis macroeconômicas;
5. Características regionais.

---

## 2. Hipóteses do projeto

> [!important] Hipóteses oficiais (decisão do grupo, 09/12/2026, P-01)
> As cinco hipóteses abaixo (H1 a H5) são as **hipóteses oficiais** do projeto. Estão nesta nota desde a criação do cofre (20/08/2026, commit `5f877bb`) e guiaram a junção, a EDA, a modelagem, a 3ª apresentação e o vídeo final.
> As hipóteses H1 a H4 de `docs/planejamento/Proposta.md` foram escritas na fase de proposta e **não guiaram o projeto**. Só aparecem nos notebooks 12 e 13, que testaram duas delas; lá, e em qualquer outro lugar, devem ser citadas como "H1 da Proposta", "H2 da Proposta" etc. A Proposta e os títulos dos notebooks 12 e 13 receberam um aviso explicando isso.

Antes da análise dos dados, estabelecemos as hipóteses abaixo, investigadas ao longo do projeto.

| Hipótese                   | Enunciado                                                                                                                               | Fonte(s) que a sustentam na tabela |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| **H1 — Clima**             | Anomalias climáticas podem estar associadas a alterações na produção agrícola e, consequentemente, à variação dos preços dos alimentos. | `inmet_clima`, `monitor_secas_ana` |
| **H2 — Produção agrícola** | Variações na produção ou nas estimativas de safra podem ajudar a explicar movimentos nos preços dos alimentos.                          | `estimativas_safra_UF` (LSPA/PAM)  |
| **H3 — Logística**         | Diferenças nos custos e condições logísticas podem contribuir para a maior volatilidade dos preços em determinadas regiões.             | `anp_combustiveis`                 |
| **H4 — Macroeconomia**     | Variáveis macroeconômicas podem influenciar os preços dos alimentos independentemente de fatores climáticos e produtivos.               | `bcb_var_macroeconomicas`          |
| **H5 — Efeito regional**   | A magnitude desses efeitos pode variar entre estados ou regiões brasileiras.                                                            | estrutura `UF × mês` da tabela     |

> **Observação (atualizada em 09/12/2026):** as hipóteses foram testadas na EDA e na modelagem. Os vereditos estão na seção 13: H1 e H3 não se sustentam como fatores de previsão; H4 é apoiada; H2 e H5 têm apoio parcial.

### Correspondência com as hipóteses da Proposta

A Proposta original formulou quatro hipóteses mais específicas, com outra numeração. Elas não são as hipóteses do projeto, mas os notebooks 12, 13 e 14 testaram algumas delas; a tabela abaixo diz a qual hipótese oficial cada uma corresponde.

| Proposta | Enunciado | Corresponde a | Testada em |
|---|---|---|---|
| H1 | em estados distantes dos polos produtores (ex.: AM, AP), o diesel explica > 50 % da variância do preço de alimentos | **H3 Logística** | notebook 12 |
| H2 | "paradoxo da safra recorde": a soja toma a área do feijão e o preço do feijão sobe | **H2 Produção agrícola** | notebook 13 e [[Revisão Crítica das Safras]] |
| H3 | histerese: a alta após uma seca é rápida (~2 meses) e a queda é lenta (~6+ meses) | H1 Clima (e assimetria em geral) | notebooks 12 e 14 |
| H4 | em anos de El Niño, a correlação tomate × chuva no Sudeste inverte de sinal | H1 Clima | não testada (sem índice ENSO na fato) |

---

## 3. Levantamento e avaliação das fontes de dados

Foram levantadas e avaliadas sete fontes candidatas (mais uma, CEPEA/ESALQ, prevista e não coletada). A avaliação considerou:

- relevância para o problema de pesquisa;
- disponibilidade de variáveis relacionadas às hipóteses;
- cobertura temporal e geográfica;
- periodicidade (queremos **mensal**) e granularidade por UF;
- qualidade e completude dos dados;
- possibilidade de integração com as demais fontes.

Resultado: **seis pesquisas de cinco instituições** (IBGE/SIDRA como alvo, mais INMET, ANA, IBGE/LSPA, BCB e ANP). A disciplina pedia pelo menos três fontes. A avaliação detalhada de cada uma está em [[Resumo]].

| **Base**                  | **Fonte / Instituição**       | **Papel / Contribuição no Projeto**                                                                                                                                                                                 | **Decisão**                                                                       |
| ------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `sidra_ipca`              | [[IBGE]] / [[SIDRA]]          | **Variável-alvo (target):** variação percentual mensal e pesos orçamentários de itens de alimentação, em 16 áreas urbanas (convertidas para UF).                                                                    | ✅ Utilizar                                                                        |
| `bcb_var_macroeconomicas` | [[Banco Central do Brasil]]   | **Contexto macroeconômico:** câmbio (PTAX), Selic, IPCA geral e IGP-M, com _broadcast_ nacional (mesmo valor em todas as UFs no mês).                                                                               | ✅ Utilizar                                                                        |
| `inmet_clima`             | [[INMET]]                     | **Choques climáticos:** chuva mensal, temperaturas médias, índices de extremo (dias sem chuva, maior sequência seca, calor extremo) e umidade, agregados por UF pela **mediana** das estações (701 estações).       | ✅ Utilizar                                                                        |
| `estimativas_safra_UF`    | [[IBGE]] ([[LSPA]] / [[PAM]]) | **Choques de oferta agrícola:** produção estimada e **revisão % mensal** da estimativa, para 11 culturas por UF.                                                                                                    | ✅ Utilizar                                                                        |
| `monitor_secas_ana`       | [[ANA]]                       | **Persistência de secas:** severidade e duração contínua de seca grave (S2+) por UF. Só cobre o país inteiro a partir de 2023.                                                                                      | 🟡 Utilizar com ressalva (usar `seca_monitorado` ou recortar a partir de 2020-01) |
| `conab`                   | CONAB                         | Safra, estoques e balanço de oferta/demanda. Dados **anuais por ano-safra**.                                                                                                                                        | ❌ Descartar                                                                       |
| `anp_combustiveis`        | ANP                           | **Custos logísticos e de cocção:** diesel (frete agrícola) e GLP 13 kg (cocção doméstica), além de diesel S10, gasolina e etanol. Traz a dimensão **espacial** de custo que variáveis macro nacionais não capturam. | ✅ Utilizar                                                                        |


> [!note] Diretriz de uso no modelo As bases ✅ compõem a estrutura principal do pipeline. A `monitor_secas_ana` entra como complemento, **com controle estrito de nulos** no período pré-monitoramento (coluna `seca_monitorado`). A `conab` foi **descartada**: a frequência é anual por ano-safra (ex.: 2024/25), virar mês exigiria suposições, e o LSPA já mede o mesmo fenômeno mês a mês.
> 
> **Por que INMET _e_ ANA?** Elas se complementam: o INMET mede o clima de cada dia (um pico de calor, uma chuva forte); a ANA resume a **seca prolongada** em um índice pronto.

---

## 4. Escolha da variável de preço (alvo)

|Cesta básica do DIEESE|**IPCA de alimentos (IBGE/SIDRA)**|
|---|---|---|
|O que é|valor da cesta em R$, por capital|variação % mensal dos preços, por área urbana|
|Formato|relatórios mensais em **PDF**, com layout que muda entre anos|**API pública**, tabela pronta|
|Preço por produto|fechado ao público desde 2018|disponível (arroz, tomate, café, carnes...)|
|Cobertura|17 capitais|16 áreas urbanas|
|Tipo de número|valor em R$ (tem tendência, exigiria deflacionar)|variação % (comparável entre meses e regiões)|

✅ **Escolha:** IPCA do grupo _Alimentação e bebidas_ e de itens selecionados. Ler os PDFs do DIEESE era a tarefa mais arriscada do projeto (ticket T-011) e foi abandonada.

**Três alvos, em colunas separadas** (cada um responde a uma pergunta diferente):

|Coluna|Cálculo|Serve para|
|---|---|---|
|`ipca_var_alimentacao`|variação % no mês|**alvo principal**|
|`ipca_var_alimentacao_acum12`|12 meses **compostos** (multiplicados, não somados)|suavizar a sazonalidade|
|`ipca_var_alimentacao_relativa`|alimentos − IPCA cheio|quanto a comida subiu **além** da inflação geral|

---

## 5. Escolha do período analisado

✅ **Período:** `2015-01 → 2026-06` (**138 meses**), fixado em `src/config.py`.

**Justificativa:** é o período em que **todas** as fontes existem ao mesmo tempo; junho de 2026 é o último mês que todas têm. Cobre ciclos agrícolas completos e eventos relevantes (ex.: crise hídrica de 2021, choque do diesel de 2022).

Algumas fontes foram baixadas **desde antes**, de propósito:

| Fonte             | Baixada desde | Por que a folga                                                       |
| ----------------- | ------------- | --------------------------------------------------------------------- |
| IPCA              | 2006-07       | o acumulado em 12 meses de jan/2015 precisa de 2014                   |
| INMET, safra, BCB | 2014-01       | variáveis defasadas (ex.: chuva de 6 meses antes) sem perder o início |
| ANP               | 2004-05       | a variação em 12 meses de jan/2015 precisa de jan/2014                |

> [!warning] Cuidado Cálculos que olham para trás (acumulados, variações anuais, defasagens) devem ser feitos **na série inteira, antes do corte**.

---

## 6. Granularidade (o que uma linha representa)

Cada fonte chega com um grão diferente (IPCA: item × área urbana × mês; INMET: estação × hora; safra: produto × UF × mês; seca: UF × mês; BCB: Brasil × mês; ANP: combustível × UF × mês).

✅ **Escolha:** **UF × mês, formato largo** (uma linha por estado por mês). A chave é `(sigla_uf, ano_mes)`.

**Justificativa:** UF e mês são as **únicas** dimensões que todas as fontes têm em comum. Município não existe no IPCA nem na seca; Brasil × mês jogaria fora a variação regional, que é a pergunta do projeto.

> [!warning] Cuidados
> 
> - A área urbana do IPCA (ex.: Região Metropolitana de Belém) vira a UF (PA), usando os 2 primeiros dígitos do código IBGE. O preço é o da **capital e arredores**, não do estado inteiro.
> - O IPCA só existe em **16 UFs**. Ficam de fora MT (maior produtor de grãos), AL, PB, PI, RN, AM, AP, RO, RR, TO e SC. O preço é medido, em parte, longe de onde a comida é produzida.

A padronização das UFs é feita pelo arquivo `dim_uf.csv` (sigla, nome, código IBGE, capital, região).

---

## 7. Organização do repositório

✅ **Escolha:** três camadas de dados e um lugar único para caminhos e referências.

- `data/raw/`: dado exatamente como veio da fonte, **nunca modificado**;
- `data/interim/`: uma tabela por fonte, já limpa e com chaves padronizadas;
- `data/processed/`: tabela final, calendário e `dim_uf.csv`;
- `src/config.py`: todos os caminhos e o período (sem caminho absoluto no código).

**Justificativa:** permite refazer qualquer etapa sem baixar tudo de novo. A regra "nunca modificar `raw/`" nasceu de um erro real: a primeira limpeza do IPCA apagava o sinal de menos e transformava deflação em inflação, e como o arquivo `raw/` já estava alterado foi preciso baixar tudo de novo (ver [[Integração das Bases]]). Os dados não vão para o Git (são pesados).

---

## 8. Junção das bases

Resumo das decisões (detalhe e justificativas em [[Integração das Bases]]):

- **Espinha:** calendário completo de 27 UFs × 138 meses (3.726 linhas) + apenas `LEFT JOIN`;
- **Mês** sempre como `Period[M]`; **UF** sempre como sigla de 2 letras;
- **Pivotar** toda fonte com mais de uma linha por UF-mês antes de juntar;
- **Prefixo por fonte** nas colunas (`ipca_`, `clima_`, `safra_`, `seca_`, `macro_`, `comb_`);
- **Filtro final:** só linhas com alvo (16 UFs) → **2.088 linhas** (16 × 138 = 2.208, menos 120 meses de AC, MA e SE, que só entram no IPCA em 2018-05);
- **Combustíveis** acrescentados depois, com um único `LEFT JOIN` sobre a tabela pronta: 2.088 linhas, de 89 para **108 colunas**.

---

# Decisões das etapas de exploração e modelagem

As decisões numeradas continuam em [[Plano e Organização da EDA]] (35 a 41) e em [[Planos de Modelagem]] (42 a 54). Esta parte resume o que ficou decidido e o que se encontrou.

## 9. Seleção de features

**Na tabela fato** (108 colunas, por família):

|Família|Colunas|Fonte|
|---|---|---|
|Identificação (UF, mês, região)|6|IBGE (`dim_uf`)|
|`ipca_*` (alvo e itens)|36|IBGE/SIDRA (+ BCB, para a variação relativa)|
|`clima_*`|11|INMET|
|`safra_*`|22|IBGE/LSPA|
|`seca_*`|9|ANA|
|`macro_*`|5|BCB|
|`comb_*`|19|ANP|

**O que a modelagem fez com cada família** (contrato da decisão 46 e blocos da decisão 49):

|Família|Entrou como|Ficou de fora|Por quê|
|---|---|---|---|
|`ipca_var_*`|só defasada (memória de 1 mês)|em `t`|os itens do mês **são** o alvo (R² 0,82 por construção)|
|`ipca_var_alimentacao_acum12`, `_relativa`|—|sempre|contêm o alvo; relativa + IPCA cheio reconstroem o alvo (R² 1,00)|
|`ipca_peso_*`|para agregar UFs e itens|soma entre níveis|hierarquia de 3 níveis|
|`macro_*`|IGP-M em `t` e `t−1`; dólar como média de `t−4` a `t−8`|Selic; dólar em nível; `macro_ipca_mm` em `t`|Selic tem causalidade invertida (Granger preço → Selic, p = 0,010); o dólar age com atraso de 4 a 8 meses (nb 14)|
|`clima_*`|**anomalia** (normal estimada só no treino), defasada: chuva, calor extremo `t−1`, veranico `t−2`|valor bruto|o bruto é calendário: +0,23 → 0,00 em anomalia (nb 11)|
|`safra_revisao_pct_*`|revisão **nacional** (27 UFs, com MT) de milho, soja, feijão e arroz; revisão do RS para o arroz|revisão da própria UF|safra local × preço local ≈ 0; o polo produtor é que chega às capitais (nb 13). ⚠️ janeiro virou 0 na modelagem (P-03)|
|`safra_producao_t_*`|—|sempre|é a estimativa do ano inteiro, não fluxo|
|`comb_*`|variação do diesel e do GLP, como fator nacional, de 2021-08 em diante|preço em R$, `var12`, S10, sobrecusto|variação 90 % nacional; sobrecusto é efeito fixo da UF; S10 r = 0,98 com o comum (nb 12)|
|`seca_*`|severidade e área em seca grave, por UF, de 2020 em diante|`NaN → 0`|cobertura ≥ 90 % só a partir de 2020|
|identificação|mês do ano|`ano` numérico|a árvore decora o período|

> [!warning] Atenção na seleção Os pesos `ipca_peso_*` estão em três níveis que se encaixam (ex.: frango inteiro dentro de aves e ovos, dentro de alimentação). **Não somar** essas colunas. As colunas `macro_*` são idênticas em todas as UFs no mesmo mês: explicam variação **no tempo**, nunca diferença **entre estados**. O mesmo vale para a safra nacional: num painel com efeito fixo de ano-mês, ela é absorvida.

---

## 10. Métricas

**Na EDA** (o que mede associação):

|Métrica|O que mede|Onde|
|---|---|---|
|Variância explicada pelo mês: 1 − Σ(x − média do mês)² ÷ Σ(x − média geral)²|quanto da série é comum a todas as UFs|09, 10, 12|
|ρ de Spearman|associação sem supor linearidade, resistente a extremos|09, 13|
|Choque: \|z\| ≥ 2 contra a própria UF|meses atípicos sem confundir com UF mais cara|09, 10|
|CCF (driver em `t−k` × alvo em `t`) com placebo (`k` negativo)|o atraso da transmissão|11, 14|
|n efetivo (Bartlett), FDR (Benjamini-Hochberg), Driscoll-Kraay|quanta informação independente existe; muitos testes; dependência entre UFs e no tempo|14|
|Bootstrap em blocos de 6 meses, com os mesmos meses para todas as UFs|intervalo que respeita a autocorrelação|12, 14|

**Na modelagem** (o que mede previsão; ver [[Planos de Modelagem]]):

|Critério|Métrica|
|---|---|
|Erro|RMSE (principal), MAE, viés, R² contra a média sazonal|
|Ganho real|Diebold-Mariano com erro-padrão de Newey-West; IC 90 % por bootstrap em blocos de 6 meses (2.000 sorteios)|
|Direção|% de acerto de aceleração/desaceleração|
|Extremos|viés e erro nos 10 % de meses mais altos e mais baixos|
|Incerteza|cobertura e largura do intervalo de 80 %|
|Espaço|RMSE por UF e região; I de Moran dos resíduos|
|Regime|casos especiais, um a um|
|Importância|ablação (RMSE sem o bloco − RMSE com o bloco) e permutação por família|

**Por que o RMSE contra uma régua:** o R² comum premia seguir o calendário; comparar com a média sazonal e com o AR(1) diz quanto o modelo acrescenta ao que qualquer um já saberia.

---

## 11. Tratamento dos dados

**Decidido na etapa de junção:**

|Tema|Decisão|
|---|---|
|Valores faltantes|**nunca imputar zero ou repetir o último valor** quando o vazio tem significado; cada vazio é documentado no dicionário. Exceção: `safra_producao_t_*` vazio vira **0** (a UF não planta o produto).|
|Marcadores de ausência|`seca_monitorado`, `comb_observado`, `comb_observado_liquidos`, `clima_n_estacoes`|
|Outliers|`safra_revisao_pct_*` limitada a **±50 %** (winsorização; 99,1 % dos valores intactos; o bruto passava de 15 milhões %)|
|Agregações|clima: **mediana** entre estações; combustíveis: **média ponderada** pelo nº de postos|
|Periodicidade|tudo reduzido a `UF × mês`; macro por _broadcast_ nacional|
|Transformações|acumulado de 12 meses por **composição**; variações de combustível calculadas só **após** completar a grade de meses|

**Acrescentado na EDA e na modelagem:**

|Tema|Decisão|Origem|
|---|---|---|
|Calendário|clima em **anomalia** (valor − média daquele mês do ano na UF); na modelagem, a normal é estimada **só no treino**|nb 11, decisão 36|
|Camadas do alvo|sazonal = média do mês do ano; nacional = média das UFs no mês − sazonal; regional = UF − média das UFs no mês|nb 14, decisão 37|
|Defasagens|calculadas dentro de `src/modelagem/` com o atraso de publicação de cada fonte (contrato de informação); o T-023 não foi feito como ticket separado|decisão 46|
|Safra nacional|soma da produção das 27 UFs antes de calcular a revisão (não média das taxas estaduais)|nb 13, decisão 38|
|Seca nacional|só vale com ≥ 80 % das 16 UFs monitoradas|`base_alimentacao.py`|
|Itens no Brasil|item agregado pelo peso do item em cada UF|nb 15|
|INMET|dias repetidos entre CSVs do mesmo ZIP descartados, mantendo o arquivo mais recente (correção de 28/10)|nb 11, P-06|

> [!note] Exceção registrada (P-03, resolvida em 09/12/2026)
> Na base de modelagem, a revisão de safra **nacional** de janeiro vira **0** ("sem notícia") e o corte em ±50 % é o mesmo da junção. Na tabela fato, janeiro continua vazio (Decisão 23). A regra diferente vale só para a modelagem, porque os modelos não aceitam vazio. Por decisão do grupo, fica a versão que gerou os resultados do vídeo final; o efeito é desprezível (bloco safra +0,001 p.p. na ablação). A auditoria de novembro encontrou 6 revisões infinitas e 114 fora de ±50 % antes do corte (ver [[Revisão Crítica das Safras]]).

**Ainda não feito:** clima ponderado pela produção (T-022); tratamento dos buracos do INMET (2021-2022 e Roraima) por imputação ou NASA POWER; veranico refeito no dado diário sem corte na virada do mês.

---

## 12. Modelagem

Resumo; detalhes em [[Planos de Modelagem]] e [[Resultados da Modelagem]].

|Tema|Decisão|
|---|---|
|Alvo|variação mensal de Alimentação e bebidas (Brasil, 16 UFs e itens); o plano v1, com o IPCA geral, foi substituído|
|Horizonte|h = 1 e fim do mês (nowcast); h ≥ 2 não prometido (R² 0,02)|
|História|alvo desde 2006-07 (240 meses), dos blocos brutos do SIDRA; treino desde 2007-07|
|Validação|origem móvel; validação 2019-01 a 2023-12 (60 meses), teste 2024-01 a 2026-06 (30), conferência lacrada 2026-07 e 2026-08|
|Descartado|K-fold aleatório, `train_test_split`, divisão por UF: o mesmo Random Forest dá R² 0,61 no split aleatório e 0,08 no temporal|
|Régua|média sazonal (0,729), último mês (0,766), AR(1) + sazonal (0,649)|
|Modelos testados|AR(1) + sazonal; Ridge com macro (degrau 1); Ridge + clima/safra/combustível/seca (degrau 2); Random Forest e gradient boosting no painel (degrau 3); combinação (degrau 4); intervalo por quantis (degrau 5)|
|Modelos descartados|HistGradientBoosting (0,682 na validação, contra 0,642 do Random Forest); bloco combustível no Brasil (piora 40 % na validação); seca no Brasil (sem meses suficientes); IGP-M nos itens|
|Modelo final|média simples de AR(1) + sazonal, Ridge (AR + macro + clima + safra) e Random Forest|
|Hiperparâmetros|Ridge com λ escolhido por *leave-one-out* no treino (36 valores entre 10⁻² e 10⁵); 12 dummies de mês quando só há IPCA (desde 2007-07) e 3 harmônicos quando há blocos externos (desde 2015-01); árvores reestimadas a cada 3 meses (tempo de execução)|
|Interpretação|ablação por bloco e importância por permutação (no lugar do SHAP planejado)|
|Vazamento|4 testes automáticos em `tests/test_modelagem_sem_vazamento.py` (5 de 5 passam)|

---

## 13. Resultados

### Principais descobertas

1. **A inflação de alimentos é sobretudo nacional.** O mês explica 73,2 % da variância; a UF, 0,1 % (nb 09). Em camadas: 17,2 % sazonal, 56,0 % ciclo nacional, 26,8 % desvio regional (nb 14).
2. **Na camada regional, nenhum fator local passa.** 0 de 156 testes passam no FDR; o maior \|r\| é 0,084 (nb 14). Na modelagem, prever uma UF com o número do Brasil empata com o melhor modelo local (0,636 × 0,635).
3. **Dois drivers externos resistem a todos os controles:** IGP-M no mesmo mês (r = +0,52) e dólar 4 a 8 meses antes (r = +0,35 em `t−7`) (nb 14).
4. **O que antecipa a comida fora da amostra:** a inércia de um mês (único ganho fora do acaso), o atacado e o câmbio (maior ganho pontual, 12,5 %) e a combinação de modelos (RMSE 0,571 contra 0,649 do AR(1), −12 %) (nb 17 e 19).
5. **O modelo vê os choques que passam pelo atacado** (pandemia 70 %, deflações de 2017 e 2023 68 % e 59 %) **e não os de oferta** (greve de 2018 1 %, carne em 2019 nada) (nb 18).
6. **A Lei de Engel amplia o impacto no Norte e Nordeste:** a comida pesa 27,3 % do orçamento no Norte e 21,3 % no Sudeste (nb 10).

### Vereditos das hipóteses

|Hipótese (cofre)|Hipótese da Proposta|EDA|Modelagem|Veredito|
|---|---|---|---|---|
|**H1 Clima**|(H3 e H4 da Proposta tocam o clima)|chuva × preço era calendário (+0,23 → 0,00); \|ρ\| < 0,09 em 0 a 12 meses; exceção: hortaliças +0,09 em `t−1`|sem o bloco clima, o erro sobe +0,004 p.p. (IC inclui zero); hortaliças 0,3 %|**não se sustenta como fator de previsão**|
|**H2 Produção agrícola**|H2: paradoxo da safra recorde|safra local ≈ 0; arroz do RS → capitais −0,08 a −0,16; área de soja +57,9 % e feijão −19,6 % (2014-2025), mas a associação some em primeiras diferenças|revisão de safra +0,001 p.p. na ablação; 10 % da importância no Random Forest|**confirmada na área; não melhora a previsão** (veredito do vídeo final). A H2 da Proposta falava do preço do feijão, que não foi testado|
|**H3 Logística**|H1: diesel > 50 % da variância nos estados remotos|R² de 7 % (PE) a 30 % (AC), média 17 %; remotos = Centro-Sul; sem histerese diesel → comida (p = 0,41)|combustível piora o modelo nacional (40 % na validação) e tem importância zero na permutação|**rejeitada**|
|**H4 Macroeconomia**|—|IGP-M r = +0,52 (mês); dólar r = +0,35 (`t−7`); Selic com causalidade invertida|maior ganho pontual (12,5 %), em todas as regiões; IC 90 % de −0,038 a 0,195; 30 % da importância no Random Forest|**apoiada** (associação robusta na EDA; na previsão, ganho grande mas incerto)|
|**H5 Efeito regional**|—|73 % do alvo é o mês; nenhum driver local na camada regional|o atacado ajuda mais no Norte (16,0 %) que no Sudeste (7,9 %); a diferença entre UFs no mesmo mês não é previsível|**apoio parcial**|
|—|H3: histerese (alta rápida, queda lenta)|apoio parcial em outro driver: a resposta ao IGP-M é 2,3× maior na alta; não testada na seca|—|**parcial, fora do clima**|
|—|H4: El Niño inverte tomate × chuva no Sudeste|o INMET reproduz El Niño/La Niña (Sul com 136 % da chuva em 2023-24), mas a fato não tem índice ENSO|—|**não testada**|

### Hipóteses confirmadas

- **H4 Macroeconomia** (com a ressalva de que o IGP-M inclui preços agrícolas no atacado: é em parte o mesmo fenômeno medido um elo antes na cadeia).
- **H5 Efeito regional**, em parte: o mesmo choque pesa mais no Norte (Lei de Engel e ganho maior do atacado).
- **H2 Produção agrícola**, só na área: soja e milho ganharam área enquanto arroz e feijão perderam (2014-2025).

### Hipóteses não confirmadas

- **H1 Clima** e **H3 Logística** (H1 da Proposta), como fatores de previsão do grupo Alimentação.
- **H2**, na parte que liga a safra ao preço: a safra não melhora a previsão (+0,001 p.p. na ablação).

### Resultados inesperados

- **O clima medido não é o clima que importa:** a mediana das estações fica a 230 km da capital, e 40 % do milho e 36 % da soja vêm de UFs fora do painel (nb 11).
- **A rede do INMET caiu à metade em 2021** (392 → 192 estações), justamente no ano da seca do Centro-Sul (nb 11).
- **O diesel é um preço nacional com um sobrecusto fixo por UF:** o Acre pagava ~R$ 0,82/L a mais, um valor fixo em reais, não um percentual (nb 12).
- **O lag do dólar encurtou** de 7 meses (até 2022) para 4 (2023-26) (nb 14).
- **A Selic não é causa:** ela reage ao preço (nb 14).
- **Oito anos a mais de história valeram mais que todos os blocos de fatores externos juntos** (plano v1 e nb 16).
- **O mesmo Random Forest vai de R² 0,61 a 0,08** só pela forma de separar treino e teste (nb 16).

### Sinais preliminares da junção e o que aconteceu com eles

- **"O diesel parece antecipar a comida"** (0,42 no mesmo mês, 0,49 com 4 meses de antecedência, em variação anual): **não resistiu.** Em variação mensal cai para +0,17 e não passa no FDR em nenhum lag; era ciclo compartilhado de 2020-22 (nb 14).
- **"O combustível varia entre estados; o dólar não":** **confirmado e quantificado.** AC +21,8 % (R$ 1,19/L), PR −3,8 %; mas o sobrecusto é constante e não explica a diferença de inflação entre UFs (nb 12).
- **"A tabela reproduz eventos conhecidos":** confirmado, e a EDA acrescentou outros (enchentes do RS em maio/2024 → arroz +3,9 % em 13 das 16 UFs; quebra do RS em 2022: soja −54,9 %).

---

## 14. Limitações

|Limitação|Efeito|O que existe para lidar com ela|
|---|---|---|
|IPCA só em 16 UFs (MT fica de fora; o Norte são só AC e PA)|o preço é medido longe de onde a comida é produzida|safra nacional (27 UFs) na modelagem; clima ponderado (T-022) não feito|
|AC, MA e SE só a partir de 2018-05|painel desbalanceado|a conta está documentada (2.088 linhas)|
|Seca só cobre o país inteiro a partir de 2023|34 a 38 % de vazios em `seca_*`|`seca_monitorado`; na modelagem, só de 2020 em diante|
|Rede do INMET: buraco em 2021-2022 (392 → 192 estações), Roraima, SE 7 meses sem estação|clima incerto justamente na crise hídrica de 2021|`clima_n_estacoes`; imputação/NASA POWER pendentes|
|Clima medido a ~230 km da capital, por mediana simples|nem o clima de onde se compra, nem o de onde se planta|T-022 (pendente)|
|ANP sem coleta em 33 meses (líquidos) e 15 (GLP); CSV fixo, sem atualização|combustível só contínuo de 2021-07|`comb_observado_liquidos`, `comb_observado`|
|Macro e safra nacional iguais em todas as UFs|não explicam diferenças regionais; absorvidas por efeito fixo de ano-mês|análise por camadas (nb 14)|
|IPCA é variação, não nível de preço|não dá para comparar o preço da comida entre UFs nem testar a H1 da Proposta a fundo|—|
|Feijão fora dos 17 itens da fato|a H2 da Proposta (preço do feijão) não pôde ser testada|—|
|90 meses de avaliação, 30 de teste, poucos choques|ganho no teste (5 %) não significativo|IC por bootstrap; conferência lacrada (2 meses)|
|Choques de oferta repentinos|imprevisíveis com dados mensais (greve de 2018, carne em 2019)|—|
|Teste não é virgem|a EDA olhou até 2026-06|blocos declarados antes; tentativas contadas|
|Causalidade|tudo é associação ou ganho de previsão|linguagem "associado a" em todos os notebooks|
|Dados fora do Git|cada integrante gera a sua tabela; números podem diferir entre coletas (hashes da cópia de referência em P-06)|ver P-06|

---

## Próximos passos

Lista do vídeo final (parte 4) e das pendências do repositório:

1. **Clima ponderado pela produção** (T-022), agregando anomalias **por estação** e incluindo as UFs sem IPCA.
2. **Dados de nível de preço e de frete por rota** (o IPCA mede variação).
3. **Série semanal oficial da ANP**, no lugar do CSV fixo.
4. **Veranico refeito no dado diário**, sem cortar na virada do mês.
5. **Modelar por item com o polo produtor certo** (arroz ← RS; soja/milho ← MT).
6. **H2 por mecanismos e auditoria do corte de ±50 %** (D-SAF-02 a 06 da [[Revisão Crítica das Safras]], registradas como não feitas).
7. **Coletor do IPCA:** hoje é limitação conhecida (usar `--force` em trimestres em curso, P-12); a correção no código fica como melhoria.
8. ~~Atualizar os tickets e resolver as pendências de registro~~ feito em 09/12/2026 ([[Inconsistências e Pendências de Registro]]).
