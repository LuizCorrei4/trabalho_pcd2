
> **Fontes:** `docs/planejamento/plano_modelagem_ipca.md` (v1, 01/12/2026, Arthur Fillietaz), `docs/planejamento/plano_modelagem_alimentacao.md` (v2, 03/12/2026, Arthur Araujo; executado no mesmo dia), `src/analise/diagnostico_previsibilidade_ipca.py` e `src/analise/diagnostico_alimentacao.py`.
> Resultados: [[Resultados da Modelagem]]. Volta para o [[Índice do Projeto]].

Esta nota continua a numeração de [[Passo a Passo das Decisões]] e [[Plano e Organização da EDA]] com as decisões da modelagem (42 a 54).

> [!note] Duas numerações de decisões no repositório
> O plano v1 numera as suas decisões como **D26 a D33**, continuando `docs/planejamento/linha_do_tempo_decisoes.md` (D1 a D25). **A numeração oficial é a deste cofre (Decisões 1 a 54)**, decidida pelo grupo em 09/12/2026 (P-04); as D1 a D33 dos documentos são locais, e a correspondência está na seção 4.

---

## 1. Dois planos, um executado

| | Plano v1 (`plano_modelagem_ipca.md`) | **Plano v2 (`plano_modelagem_alimentacao.md`)** |
|---|---|---|
| Data / autor | 01/12, Arthur Fillietaz | 03/12, Arthur Araujo |
| Status no arquivo | **substituído pelo v2** (aviso acrescentado em 09/12/2026) | "executado em 03/12/2026 (notebooks 15 a 19)": **versão final** |
| Alvo | variação mensal do **IPCA geral**, Brasil + 16 UFs | **Alimentação e bebidas**, o mesmo alvo da EDA |
| Dados | exigia coleta nova (ANP semanal oficial, IPCA recoletado, BCB desde 2006) | **só o que já estava em disco** |
| Motor do resultado | a gasolina da ANP (correlação de 0,955 com o componente do IPCA) | inércia da comida + IGP-M do mês |
| Estrutura | 13 componentes do IPCA somados pelos pesos | Brasil, 16 UFs e itens |
| Previsão ao vivo | sim, novembro/2026, congelada antes de 11/12 | não |
| Propósito | prever | **prever para explicar**: um fator só importa se melhorar a previsão fora da amostra |

O v2 aproveita o protocolo do v1 (origem móvel, régua dupla, contrato de informação, escada, testes de vazamento) e troca o alvo.

**Achados do diagnóstico do v1 que continuam valendo:**

1. O IPCA completo já estava em disco: o coletor baixa a classificação inteira (`c315/all`) e filtra alimentos depois. A história útil passa de 138 para 242 meses.
2. O sinal acaba em dois meses: R² do AR(1) de 0,21 (h = 1), 0,09 (h = 2), 0,01 (h = 3), ≤ 0 em h = 6 e 12. Em alimentos: 0,21, 0,02, 0,00.
3. **O split decide o resultado:** o mesmo Random Forest dá R² alto com K-fold aleatório e quase zero separando no tempo (as colunas macro são a "impressão digital" do mês).
4. Sete anos e meio a mais de história valeram mais que os blocos de macro, clima e safra.

---

## 2. Decisões da modelagem

### 🧭 Decisão 42 — Qual alvo modelar?

- 🔀 **Opções:** IPCA geral, com alimentação como segundo placar (v1) · **Alimentação e bebidas** (v2).
- ✅ **Escolha:** Alimentação e bebidas, no Brasil, nas 16 UFs e nos itens.
- 💡 **Por quê:** é a pergunta do projeto (Proposta, 1ª e 2ª apresentações); cabe no prazo sem coleta nova; e no IPCA geral o ganho viria quase todo da gasolina da ANP, que mede o mesmo preço que o IBGE: um nowcast legítimo, mas que não responde "o que move". **Custo aceito:** a comida é menos previsível (R² ~0,3 contra ~0,5).
- ✅ **Versão final = v2**, a que foi levada ao vídeo final (decisão do grupo, 09/12/2026). O v1 continua no repositório como registro histórico, com um aviso de "substituído" no topo; as três decisões em aberto da sua seção 10 ficam encerradas pelo v2.

### 🧭 Decisão 43 — Como medir a importância de um fator?

- ✅ **Escolha:** **prever para explicar**: o fator importa se, sem ele, o modelo erra mais em meses que nunca viu (**ablação**).
- 💡 **Por quê:** correlação no mesmo período pode ser tendência comum; ganho fora da amostra, não.

### 🧭 Decisão 44 — Que horizonte prometer?

- ✅ **Escolha:** dois produtos: **h = 1** (logo depois de sair o IPCA de `t`, prever `t+1`) e **fim do mês** (nowcast: no último dia de `t`, prever `t` ~10 dias antes do IBGE).
- 🔀 **Descartado:** h ≥ 2 (R² de 0,02 em h = 2; nada ganha da média sazonal).

### 🧭 Decisão 45 — Quanto de história usar?

- ✅ **Escolha:** alvo desde **2006-07** (240 meses no Brasil), reconstruído dos 162 blocos brutos do SIDRA já baixados; treino do que só usa IPCA desde **2007-07**; os blocos de outras fontes começam onde a fonte começa (2015).
- 💡 **Por quê:** o AR(1) treinado desde 2007 erra 0,649; desde 2015, 0,676.
- **Conferência:** o alvo reconstruído é idêntico ao da fato nos 2.088 UF-meses (diferença máxima 0,000 p.p.); o agregado nacional (média das UFs pelo peso regional POF 2017-18) reproduz a SGS 433 do BCB com erro médio de 0,003 p.p. (2020+).

### 🧭 Decisão 46 — Que informação existe na data da previsão? (contrato de informação)

| Família | Fim do mês (prever `t`) | h = 1 (prever `t+1`) | Por quê |
|---|---|---|---|
| IPCA, alimentação e itens | até `t−1` | até `t` | em `t`, os itens **são** o alvo (R² 0,82 por construção) |
| Pesos do IPCA | `t` | `t` | o peso de `t` só usa preços até `t−1` |
| IGP-M, dólar | `t` | `t` | o IGP-M sai no fim do próprio mês |
| INMET, ANP | `t−1` | `t` | a ANP mensal só sai por volta do dia 10 do mês seguinte |
| LSPA, Monitor de Secas | `t−1` | `t` | saem depois do mês de referência |

**Proibido em qualquer caso:** `ipca_var_alimentacao_acum12` e `_relativa` do mês (contêm o alvo; relativa + IPCA cheio reconstroem o alvo com R² 1,00), colunas `var12`, preços em nível, `ano` numérico (a árvore decora o período).

### 🧭 Decisão 47 — Como validar?

- 🔀 **Descartados:** `train_test_split`, K-fold aleatório, GroupKFold por UF.
- ✅ **Escolha:** **origem móvel** (reestimar a cada mês só com o passado), sempre por data, com todas as UFs de um mês no mesmo bloco.

| Janela | Meses | Uso |
|---|---|---|
| Treino inicial | 2007-07 → 2018-12 (2015-01 → 2018-12 nos blocos de outras fontes) | — |
| Validação | 2019-01 → 2023-12 (60) | escolher blocos e combinação; tem calmaria e choque |
| Teste | 2024-01 → 2026-06 (30) | uma vez, com tudo decidido |
| Conferência final | 2026-07 → 2026-08 (2) | lacrada até a F6 |

- ⚠️ **Honestidade registrada no plano:** a EDA olhou até 2026-06, então o teste não é virgem; os blocos foram declarados antes e o número de tentativas é contado.

### 🧭 Decisão 48 — Contra o que comparar?

- ✅ **Escolha:** três **réguas** obrigatórias (média sazonal, último mês, AR(1) + sazonal); um modelo só ganha se bater a **melhor** das três na mesma janela.
- 💡 **Por quê:** o AR(1) ganha numa janela e perde em outra; comparar só com "último mês" infla qualquer ganho.

### 🧭 Decisão 49 — Que modelos tentar, e em que ordem?

**Escada:** só se sobe um degrau quando o anterior está medido, e só se **fica** nele se ganhar na validação.

| Degrau | Modelo | Fica se |
|---|---|---|
| 0 | réguas | reproduz 0,729 / 0,766 / 0,649 (± 0,005) |
| 1 | o modelo da EDA: AR(1) + mês do ano + IGP-M (`t`, `t−1`) + dólar (`t−4` a `t−8`), em Ridge | bate o AR(1) na validação |
| 2 | + um bloco de cada vez (clima, safra, combustível, seca) | o bloco melhora a validação |
| 3 | árvores (Random Forest, gradient boosting) no painel UF × mês | ganha do degrau 2 por ≥ 3 % |
| 4 | combinação: média simples dos aprovados | — |
| 5 | intervalo de 80 % por quantis de resíduo | cobertura entre 75 % e 85 % |

**Blocos declarados antes de ver o resultado** (lista fechada):

| Bloco | Variáveis | Nível e janela | Hipótese testada |
|---|---|---|---|
| Macro | IGP-M `t`, `t−1`; dólar média `t−4..t−8` | Brasil, 2015+ | atacado e câmbio antecipam a comida (nb 14) |
| Clima | anomalia de chuva, calor extremo `t−1`, veranico `t−2` | Brasil, UFs, hortaliças/tomate/batata, 2015+ | H1 Clima; exceção das hortaliças (nb 11) |
| Safra | revisão nacional de milho, soja, feijão, arroz; revisão do RS para o arroz | Brasil e item arroz, 2015+ | polo produtor → capitais (nb 13) |
| Combustível | variação do diesel e do GLP | Brasil e UFs, 2021-08+ | H3 Logística / H1 da Proposta (nb 12) |
| Seca | severidade média, área em seca grave | UFs, 2020+ | seca no Sul e Centro-Oeste (nb 11, 14) |

### 🧭 Decisão 50 — Qual é o modelo final?

- ✅ **Escolha:** a **média simples** do AR(1) + sazonal, do melhor linear (AR + macro + clima + safra) e do Random Forest (`outputs/tabelas/modelagem_decisoes.json`).
- 💡 **Por quê:** cada membro passou na sua regra da escada, e a média errou menos que qualquer um na validação (0,626).

### 🧭 Decisão 51 — Como dar a incerteza?

- ✅ **Escolha:** intervalo de 80 % = previsão + quantis de 10 % e 90 % dos erros **anteriores** àquele mês (precisa de 24 meses de erros: começa em 2021-01).

### 🧭 Decisão 52 — SHAP e PySAL?

- 🔀 **Planejado:** SHAP no melhor modelo de árvore e I de Moran pelo PySAL.
- ✅ **Feito:** **importância por permutação** por família de variáveis (`scikit-learn`) e **I de Moran implementado em numpy** (`validacao.moran`, vizinhança pelas 3 capitais mais próximas, via `dim_uf.csv`).
- 💡 **Por quê:** a mesma leitura sem instalar nada novo no ambiente.

### 🧭 Decisão 53 — Como provar que não houve vazamento?

- ✅ **Escolha:** testes automáticos em `tests/test_modelagem_sem_vazamento.py` (5 de 5 passam): **truncamento** (a linha `t` é idêntica com a base cortada em `t`; 24 de 24 meses sorteados), **placebo** (embaralhar IGP-M e dólar no tempo piora o erro de 0,620 para 0,699), **contrato** (nenhuma coluna viola a decisão 46) e **código** (nenhum `shuffle=True` nem `train_test_split` em `src/modelagem/`).

### 🧭 Decisão 54 — A tabela fato muda?

- ✅ **Escolha:** não. A base de modelagem é um **artefato novo** (`src/modelagem/base_alimentacao.py`), montado a partir dos blocos brutos do IPCA, da fato e de `data/interim/`.
- 💡 **Por quê:** os notebooks 09 a 14 conferem 2.088 × 108; regravar a fato invalidaria a EDA.

**Desvios em relação ao plano v2, registrados no próprio plano:** SHAP → permutação; PySAL → Moran em numpy; teste de safra por item só no arroz (o feijão não está entre os 16 itens da fato); árvores reestimadas a cada 3 meses (tempo de execução); o modelo final das UFs só existe de 2022-07 em diante (inclui a seca, que começa em 2020 e precisa de 24 meses de treino).

---

## 3. Fases e entregáveis

| Fase | Notebook / módulo | Conteúdo |
|---|---|---|
| F0, F1 | 15 · `src/modelagem/base_alimentacao.py` | base de modelagem, alvo desde 2006-07, preditores já defasados |
| F2 | 16 · `src/modelagem/validacao.py` | `backtest`, `placar`, Diebold-Mariano com Newey-West, bootstrap em blocos |
| F3 | 17 · `src/modelagem/modelos.py` | Brasil (degraus 1 a 5), itens, UFs |
| F4 | 18 | extremos e casos especiais |
| F5 | 19 | ablação por bloco, permutação no Random Forest |
| F6 | 19, seção 6 | conferência final; roteiro da 3ª apresentação |

**Divisão sugerida no plano v2** (cada um continuando a sua frente da EDA): Italo (régua, significância, bloco macro) · Arthur Araujo (base, combustível, UFs) · Arthur Fillietaz (clima, seca, perecíveis por UF) · Luiz (safra, arroz, polo) · Ana (itens, casos especiais). F5 e F6 de todos. Todo o material entrou num único commit de Arthur Araujo (03/12); a modelagem é registrada como trabalho do grupo (P-08).

---

## 4. Correspondência com as decisões D26 a D33 do plano v1

| Plano v1 | O que dizia | O que valeu (v2) | Neste cofre |
|---|---|---|---|
| D26 | alvo = IPCA geral | **substituída**: alimentação | Decisão 42 |
| D27 | nowcast e h = 1; h = 2 e 3 só como resultado negativo | mantida | Decisão 44 |
| D28 | por componente, somando pelos pesos | **não adotada** (sem componentes no v2) | — |
| D29 | treino desde 2007-07 no que só usa IPCA | mantida | Decisão 45 |
| D30 | origem móvel, sempre por data | mantida | Decisão 47 |
| D31 | régua dupla (melhor entre média sazonal e AR(1)) | ampliada para tripla | Decisão 48 |
| D32 | clima, safra, seca e macro como blocos com ablação | mantida | Decisões 43 e 49 |
| D33 | base de modelagem é artefato novo; a fato não muda | mantida | Decisão 54 |
