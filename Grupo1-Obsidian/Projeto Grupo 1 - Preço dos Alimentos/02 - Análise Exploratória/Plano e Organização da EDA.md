
> **Fonte:** `docs/planejamento/plano_execucao_eda_grupo.md` (01/10/2026) e os notebooks 09 a 14.
> **Base analisada:** `data/processed/fato_alimentos_combustiveis_uf_mes.parquet` (2.088 linhas × 108 colunas, 16 UFs, 2015-01 a 2026-06).
> Números e conclusões de cada notebook: [[Achados da EDA por Notebook]]. Revisão posterior das safras: [[Revisão Crítica das Safras]]. Volta para o [[Índice do Projeto]].

Esta nota continua a numeração de [[Passo a Passo das Decisões]] (decisões 1 a 34, da coleta à tabela fato) com as decisões da etapa de exploração (35 a 41). O formato é o mesmo: 🧭 a pergunta · 🔀 as opções · ✅ o que escolhemos · 💡 por quê · ⚠️ o cuidado.

---

## 1. Como a EDA foi dividida

```mermaid
flowchart TD
    F["Tabela fato<br/>2.088 × 108"] --> N09["09 · EDA geral<br/>Arthur Araujo<br/>6 achados"]
    N09 --> U["src/analise/eda_utils.py<br/>lags por UF, janelas, estilo"]
    U --> N10["10 · Subitens e Lei de Engel<br/>Ana"]
    U --> N11["11 · Clima, veranicos e secas<br/>Arthur Fillietaz"]
    U --> N12["12 · Diesel e logística (H1 da Proposta)<br/>Arthur Araujo"]
    U --> N13["13 · Safras (H2 da Proposta)<br/>Luiz"]
    U --> N14["14 · Macro, defasagens e síntese<br/>Italo"]
    N13 --> R["Revisão crítica das safras<br/>Luiz · 05/11"]
    N10 & N11 & N12 & N14 & R --> M["Modelagem<br/>(notebooks 15 a 19)"]
```

| Notebook | Responsável | Pergunta da frente | Commit |
|---|---|---|---|
| 09 | Arthur Araujo | o que a tabela inteira mostra antes de qualquer modelo? | 01/10 |
| 10 | Ana | a sincronia nacional vale para cada item? Como a Lei de Engel amplia o impacto no Norte/Nordeste? | 08/10, revisado 06/11 |
| 11 | Arthur Fillietaz | a correlação nula do clima é porque ele é irrelevante ou porque age com atraso? | 28/10 |
| 12 | Arthur Araujo | o diesel explica mais a comida nos estados remotos (H1 da Proposta)? | 15/10 |
| 13 | Luiz | a expansão da soja e do milho expulsou arroz e feijão (H2 da Proposta)? A safra do polo produtor chega às capitais? | 28/10 |
| 14 | Italo | qual o atraso de cada fator, e qual domina em cada região? | 15/10 |

**Cronograma planejado:** 01/10 a 08/10, com checkpoint em 05/10. **Executado:** de 01/10 a 28/10 (os notebooks 11 e 13 entraram três semanas depois do previsto).

---

## 2. Decisões da etapa de exploração

### 🧭 Decisão 35 — Como organizar a EDA de cinco pessoas?

- 🔀 **Opções:** cada um explora uma fonte livremente · **uma EDA geral seguida de frentes temáticas que a auditam**.
- ✅ **Escolha:** dois níveis. O notebook 09 levanta "fatos estilizados" da tabela inteira; os notebooks 10 a 14 começam com uma **Seção 0 de auditoria** que confere um achado do 09 e terminam confirmando, refinando ou corrigindo esse achado.
- ✅ **Mesmo roteiro em todo notebook temático:** (0) auditoria do 09 · (1) comportamento principal e sazonalidade · (2) extremos e caudas · (3) casos especiais (greve de 2018, pandemia, seca de 2021, diesel de 2022, café de 2024-25) · (4) representatividade espacial por propósito · (5) figuras e resumo.
- ✅ **Janela dupla:** ampla (2015-2026) para tendência e sazonalidade; balanceada (todas as fontes ativas ao mesmo tempo) para correlações.
- 💡 **Por quê:** o roteiro em quatro seções é exatamente a lista de critérios do Prof. Delbem (`docs/apresentacao/criterios_disciplina_delbem.md`). A auditoria cruzada fez o grupo corrigir a si mesmo: três das seis correlações mais fortes do notebook 09 não sobreviveram (ver [[Achados da EDA por Notebook]]).
- ⚠️ A "janela balanceada" de `eda_utils.obter_janela_analise` filtra observabilidade de combustível e seca; não garante, por si só, meses contíguos por UF (apontado na auditoria de safras).

### 🧭 Decisão 36 — Como comparar clima e preço sem medir o calendário?

- 🔀 **Opções:** correlacionar as séries brutas · **correlacionar anomalias** (valor − média daquele mês do ano na UF).
- ✅ **Escolha:** clima sempre em **anomalia**, e defasagens testadas contra um **placebo** (o clima do futuro contra o preço de hoje).
- 💡 **Por quê:** 66 % da variância da chuva dentro de uma UF é só o mês do ano. A correlação chuva × preço de +0,23 cai para **0,00** quando se tira o calendário (notebook 11). As duas séries têm estação; isso não é efeito.

### 🧭 Decisão 37 — Como testar drivers num painel em que as UFs andam juntas?

- ✅ **Escolha:** decompor o alvo em **três camadas** (sazonal 17,2 % · ciclo nacional 56,0 % · desvio regional 26,8 %) e testar cada driver só na camada em que ele pode agir; usar **n efetivo** (Bartlett), controle de falsas descobertas (**FDR**, Benjamini-Hochberg) e erro-padrão **Driscoll-Kraay** (notebook 14).
- 💡 **Por quê:** os 1.216 UF-meses do GLP em 12 meses valem ~**10 meses independentes**. Tratar cada linha como independente faz qualquer série com o ciclo de 2020-22 parecer causa. Uma série nacional (dólar, Selic) nunca explica a camada regional.

### 🧭 Decisão 38 — Com que safra comparar o preço de uma capital?

- 🔀 **Opções:** a safra da própria UF (como na tabela fato) · **a safra do polo produtor** (ex.: arroz do RS) · a safra nacional.
- ✅ **Escolha:** parear o **polo produtor com as capitais consumidoras** (notebook 13) e, na modelagem, usar a revisão **nacional** (27 UFs, incluindo MT) e a do RS para o arroz.
- 💡 **Por quê:** o RJ quase não planta arroz; o que ele consome vem do RS (91 % do arroz produzido nas 16 UFs do painel). Pareada pela UF, a correlação fica em |ρ| ≤ 0,05; pareada pelo polo, vai a −0,08 a −0,16, no sentido esperado (quebra → preço sobe), mas pequena.
- ⚠️ A força dessa conclusão foi revista em novembro: ver [[Revisão Crítica das Safras]].

### 🧭 Decisão 39 — Como tratar o diesel?

- ✅ **Escolha:** diesel como **driver nacional** (variação mensal, média das UFs), só de 2021-07 em diante (janela contínua da ANP); o sobrecusto da UF (`comb_diesel_vs_br_pct`) como efeito fixo da UF; diesel S10 fora (r = 0,98 com o comum).
- 💡 **Por quê:** a variação mensal do diesel é 89,6 % explicada pelo mês e 0,0 % pela UF; o sobrecusto é 81,7 % explicado pela UF e quase constante (notebook 12).

### 🧭 Decisão 40 — Quais variáveis macro e qual alvo levar adiante?

- ✅ **Escolha:** IGP-M no mesmo mês e em `t−1`; dólar como **janela de `t−4` a `t−8`** (não um lag único, porque o pico mudou de `t−7` até 2022 para `t−4` em 2023-26); **Selic fora**; alvo regional = **alvo − média das UFs no mês**.
- 🔀 **Descartados:** Selic como causa (o placebo dá +0,32 em `t+4` e o teste de Granger aponta preço → Selic, p = 0,010: o Banco Central reage à inflação); `ipca_var_alimentacao_relativa` como alvo regional (cria artefato com combustíveis).

### 🧭 Decisão 41 — Até onde vão as conclusões sobre safras?

- ✅ **Proposta (05/11):** rebaixar "H2 confirmada" e "transmissão comprovada" para **associação exploratória**, auditar o corte de ±50 % e construir a oferta nacional antes do filtro de alvo.
- ✅ **Resolução (09/12/2026):** o vídeo final é a fonte oficial. A H2 fica **confirmada na área; não melhora a previsão**, e o texto do notebook 13 foi reescrito para dizer o mesmo (D-SAF-01). As outras D-SAF não foram feitas e não entram no vídeo. Ver [[Revisão Crítica das Safras]].

---

## 3. O que a EDA entregou para a modelagem

Lista fechada no último slide da EDA (vídeo final, parte 2) e no notebook 14, seção 5.5:

| Tema | Encaminhamento | Origem |
|---|---|---|
| Macro | IGP-M em `t` e `t−1`; dólar como janela de `t−4` a `t−8` | 14 |
| Calendário | mês do ano sempre no modelo | 09, 14 |
| Camada regional | alvo − média das UFs no mês | 14 |
| Clima | só em anomalia; candidatos: calor extremo em `t−1`, veranico em `t−2` | 11, 14 |
| Combustível | fator nacional, só de 2021-07 | 12 |
| Safra | revisão nacional e do polo produtor, nunca a da própria UF | 13 |
| Itens | modelar também por item (o grupo dilui o choque do café, +71 % em 2024-25) | 10, 14 |
| Validação | sempre por data; p-valor com erro-padrão robusto | 14 |

---

## 4. Critérios da disciplina (checklist do plano)

| Critério do Prof. Delbem | Onde foi atendido |
|---|---|
| Múltiplas fontes integradas | notebook 14 reúne IBGE/SIDRA, LSPA, INMET, ANA, ANP e BCB na mesma matriz (`fig_14_02`) |
| Comportamento principal | sazonalidade (09, 10, 11), STL (10), CCF (14) |
| Padrões em extremos | 88 choques (09, 10), caudas do diesel (12), veranicos e calor (11), resposta nas caudas (14) |
| Casos especiais | greve de 2018 (12), pandemia (10, 14), seca de 2021 (11), quebra do RS em 2022 (13), diesel de 2022 (12), café de 2024-25 (10) |
| Representatividade por propósito | 16 UFs e MT fora (13), clima medido a 230 km da capital (11), Norte = AC e PA (12) |
| Interpretação textual | toda figura com bloco de leitura |
