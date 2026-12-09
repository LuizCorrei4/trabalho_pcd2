# Plano de Modelagem: prever o IPCA com os dados do projeto

**Disciplina:** SSC0957 — Prática em Ciência de Dados II (Prof. Alexandre Delbem — USP), etapa 3: *modelos sobre dados representativos para um propósito*
**Data:** 01/12/2026 · **Status:** ~~proposta; três decisões do grupo em aberto (seção 10)~~ **substituído** pelo [plano v2](plano_modelagem_alimentacao.md) (03/12/2026)

> [!WARNING]
> **Plano substituído (decisão do grupo registrada em 09/12/2026).** A versão final da modelagem é a que foi levada ao vídeo final: o [plano v2](plano_modelagem_alimentacao.md), com alvo **IPCA Alimentação e bebidas**, executado nos notebooks 15 a 19. Este plano (alvo IPCA geral) não foi executado; as três decisões da seção 10 ficam encerradas pelo v2. O documento fica como registro histórico.
>
> **Numeração das decisões:** a numeração oficial do projeto é a do Obsidian (Decisões 1 a 54). As D26 a D33 deste documento são locais; a correspondência com a numeração oficial está na nota `03 - Modelagem/Planos de Modelagem` do Obsidian.
**Continua:** [`plano_execucao_eda_grupo.md`](plano_execucao_eda_grupo.md) · **Atualiza:** [T-041](../../tickets/04-modelagem/T-041-supervisionado.md) (escrito para o DIEESE) e [T-042](../../tickets/04-modelagem/T-042-shap.md)

> **De onde vêm os números.** Todos saem de
> [`src/analise/diagnostico_previsibilidade_ipca.py`](../../src/analise/diagnostico_previsibilidade_ipca.py), que só lê `data/` e não grava nada:
> `python -m src.analise.diagnostico_previsibilidade_ipca` (~2 min; com `--rf`, ~10 min).
> RMSE em pontos percentuais (p.p.) da variação mensal. "R²" é **fora da amostra e contra a média sazonal**; só o teste de split, o de vazamento e o do acumulado em 12 meses usam o R² comum.

---

## 1. O plano em uma página

**O que prever.** A variação mensal do **IPCA geral**, para o Brasil e para as 16 UFs. *Alimentação e bebidas*, o alvo da EDA, vira um componente do índice e o segundo placar.

**Dois produtos.**

| Produto | Quando a previsão é feita | O que ela antecipa |
|---|---|---|
| **Nowcast** (principal) | último dia do mês `t` | o IPCA de `t`, cerca de 10 dias antes do IBGE |
| **h = 1** (secundário) | logo após sair o IPCA de `t` | o IPCA de `t+1` |

**Como.** Prever 13 componentes da cesta, cada um com o driver que o move, e somar pelos pesos (que já são conhecidos). Não é um modelo único sobre as 108 colunas.

**O que esperar**, medido com origem móvel de 2019-01 a 2026-06:

| Produto | Melhor régua | Candidato simples já medido |
|---|---|---|
| Nowcast, Brasil | AR(1) + sazonal: RMSE 0,340 | **0,268** (R² 0,51; DM = 2,3) |
| Nowcast, por UF (2021-08 em diante) | AR(1) nacional: 0,426 | **0,338** (R² 0,46) |
| h = 1, Brasil | AR(1) + sazonal: 0,340 | 0,342: empate. A meta é empatar ou ganhar por combinação |
| Nowcast, alimentação no domicílio | AR(1): 0,893 | **0,834** (média de três modelos; R² 0,31) |
| h ≥ 3 | média sazonal | nada ganha dela. **Não prometer** |

**Três frases para a banca.** (i) O IPCA tem memória de dois meses, não de doze. (ii) 72 % da variância vem de três coisas: combustível, comida em casa e conta de luz. (iii) O combustível do IPCA dá para *ver* antes de o IBGE publicar, e é isso que faz o modelo funcionar.

```mermaid
flowchart LR
    A["ANP do mês<br/>(por UF)"] --> C1["Combustíveis<br/>31 % da variância"]
    B["IPCA até t−1<br/>(2006 em diante)"] --> C2["Alimentação no domicílio<br/>25 %"]
    M["IGP-M e dólar do mês"] --> C2
    K["Clima · safra<br/>(só se passar na ablação)"] -.-> C2
    B --> C3["Energia elétrica<br/>15 %"]
    B --> C4["Outros 10 componentes<br/>28 %"]
    C1 --> S["Soma pelos pesos de t<br/>(conhecidos em t−1)"]
    C2 --> S
    C3 --> S
    C4 --> S
    S --> BR["IPCA Brasil"]
    S --> UF["IPCA de 16 UFs"]
    BR --> V["Origem móvel · réguas ·<br/>extremos · intervalo de 80 %"]
    UF --> V
```

---

## 2. O que os dados permitem

### 2.1 Inventário

| Fonte | Em disco | Buraco que importa | Papel no modelo |
|---|---|---|---|
| **IPCA/SIDRA**, blocos brutos (`data/raw/sidra_ipca/chunks`) | 2006-07 → 2026-08; 11 UFs desde 2006-07, ES e MS desde 2014-01, AC/MA/SE desde 2018-05 | o coletor só exporta alimentos; o índice geral e os 9 grupos ficaram nos blocos | **alvo**, pesos e inércia |
| **ANP** combustíveis | 2004-05 → 2026-07 | 33 dos 138 meses sem líquidos; CSV fixo num commit, não atualiza | **driver nº 1** do nowcast e da diferença entre UFs |
| **BCB/SGS** | 2014-01 → 2026-08 | começa em 2014; a API tem série anterior | IGP-M e dólar para alimentos |
| **LSPA** | 2014-01 → 2026-08, 27 UFs × 11 culturas | revisão vazia em janeiro | candidato, só em alimentos |
| **INMET** | 2014-01 → 2026-09, 27 UFs | rede cai à metade em 2021; AC, SE e CE ralos | candidato: hortaliças e tubérculos |
| **Monitor de Secas** | 2015-01 → 2026-06 | 65,7 % das linhas; 27 UFs só em 2023 | teste de robustez, fora do modelo principal |
| **Tabela fato** | 2015-01 → 2026-06, 2.088 × 108 | alvo só de alimentos; são 138 meses independentes, não 2.088 | fonte de X e do segundo placar |

### 2.2 Seis achados que definem o plano

1. **O IPCA completo já está em disco.** O coletor baixa a classificação inteira (`c315/all`) e filtra alimentos depois. Dos blocos saem o índice geral, os 9 grupos e 188 códigos completos na janela da fato. O agregado das 16 UFs reproduz a série nacional do BCB com erro médio de **0,003 p.p.** (2020+). A história útil passa de 138 para **242 meses**.
2. **Três componentes são 72 % da variância** do índice, e se comportam de formas opostas (tabela 2.3).
3. **A ANP enxerga o combustível do IPCA antes do IBGE.** Correlação no mesmo mês de **0,955** (Brasil) e 0,91 (UF × mês), repasse de 0,98. Com um mês de atraso cai para 0,46: o valor está na informação *do mês*.
4. **O sinal acaba em dois meses.** R² do AR(1): 0,21 (h=1), 0,09 (h=2), 0,01 (h=3), ≤ 0 (h=6 e 12). Em alimentos: 0,21, 0,02, 0,00.
5. **A diferença entre UFs não tem inércia, mas tem combustível.** A autocorrelação do desvio regional é 0,05. O ANP *da própria UF* leva a correlação com esse desvio a **0,47**. Combustível e energia são 32 % e 26 % da variância regional do índice. (O achado do nb 14, de que nada local explica a parte regional, continua valendo para **alimentos**.)
6. **O split decide o resultado.** O mesmo Random Forest, com as mesmas 11 colunas "inocentes", dá **R² 0,61** com K-fold aleatório, 0,62 separando por UF e **0,11** no tempo. As colunas macro são a impressão digital do mês: no split errado, a árvore copia as outras UFs.

### 2.3 De onde vem a variação do IPCA (2015-01 a 2026-06)

| Componente | Peso | % da variância | Inércia (AC1) | Tratamento inicial |
|---|---:|---:|---:|---|
| Combustíveis de veículos | 5,9 % | **31** | 0,44 | nowcast: ANP do mês; h=1: AR(1) |
| Alimentação no domicílio | 15,7 % | **25** | 0,52 | AR + IGP-M/dólar; clima e safra por ablação |
| Energia elétrica | 4,0 % | **15** | −0,08 | média sazonal (não tem inércia); bandeira tarifária, se coletada |
| Transportes, resto | 13,2 % | 8 | 0,59 | AR(1) + sazonal |
| Educação | 5,5 % | 4 | 0,13 | sazonal (fevereiro) |
| Habitação sem energia | 11,5 % | 4 | 0,53 | AR(1); GLP da ANP (corr 0,93 com o gás de botijão) |
| Outros 7 | 44 % | 12 | 0,2 a 0,6 | AR(1) + sazonal; passagem aérea: só sazonal |

### 2.4 O que **não** ajudou

| Previsão h = 1, RMSE | IPCA geral | Alimentação |
|---|---:|---:|
| **AR(1) + sazonal, treino desde 2007** | **0,340** | **0,649** |
| AR(1) + sazonal, treino desde 2007, 3 harmônicos | 0,346 | 0,641 |
| AR(1) + sazonal, treino desde 2015, 3 harmônicos | 0,355 | 0,676 |
| AR + macro (2015+) | 0,354 | 0,682 |
| AR + clima (2015+) | 0,361 | 0,703 |
| AR + safra (2015+) | 0,363 | 0,707 |
| Random Forest: AR + grupos (2007+) | 0,361 | 0,633 |
| Random Forest: tudo (2015+) | 0,379 | 0,657 |
| média do Random Forest (2007+) com o AR(1) | 0,342 | 0,621 |

**Sete anos e meio a mais de história valeram mais que os blocos de macro, clima e safra.** (As linhas de 2015+ usam 3 harmônicos em vez de 12 dummies por causa da amostra curta; com o mesmo ajuste o ganho da história longa continua: 0,346 × 0,355 e 0,641 × 0,676.) É coerente com a EDA (nbs 11 a 14: clima e safra locais ≈ 0). Esses blocos ainda podem servir **dentro do item certo** (hortaliças × chuva, café × calor, óleo × grãos): por isso entram por ablação, e não no índice. O Random Forest perde do AR(1) no índice e empata em alimentos; a **média dos dois** é a melhor em alimentos (0,621, ganho ainda não significativo), o que sustenta o degrau 4 da seção 7.

---

## 3. Decisões (continuam a [linha do tempo](linha_do_tempo_decisoes.md), D25)

| # | Decisão | Por quê | Descartado |
|---|---|---|---|
| **D26** | Alvo = variação mensal do **IPCA geral**, Brasil + 16 UFs | é a inflação do enunciado e já está em disco | acumulado em 12 meses: repetir o último valor dá R² 0,95 sem prever nada; alvo "relativo" (artefato com combustíveis, nb 14) |
| **D27** | Dois horizontes: **nowcast e h=1**; h=2 e 3 só como resultado negativo | achado 4 | prometer 6 ou 12 meses |
| **D28** | **Por componente, somando pelos pesos** | o peso de `t` só usa preços até `t−1` (erro mediano 0,0007); cada erro tem dono | um modelo só sobre 108 colunas |
| **D29** | Treino **desde 2007-07** no que só usa IPCA; desde 2015 só onde macro e clima obrigam | 0,340 × 0,355 | cortar tudo em 2015 |
| **D30** | **Origem móvel**, sempre por data | achado 6 | `train_test_split`, K-fold, GroupKFold por UF |
| **D31** | **Régua dupla:** só ganha quem bate o melhor entre média sazonal e AR(1), **em cada janela** | o AR(1) ganha em 2019-23 (0,367 × 0,436) e perde em 2024-26 (0,277 × 0,245) | comparar só com "último mês" |
| **D32** | Clima, safra, seca e macro entram como **blocos com ablação** | tabela 2.4 | jogar ~180 defasagens |
| **D33** | Base de modelagem é **artefato novo**; a fato não muda | os notebooks 09-14 conferem 2.088 × 108 | regravar a fato |

---

## 4. Contrato de informação: o que se sabe e quando

É a defesa contra o vazamento mais difícil de ver: usar um dado que existe na tabela, mas ainda não tinha sido publicado.

| Família | Nowcast de `t` | h=1 (prever `t+1`) | Observação |
|---|---|---|---|
| IPCA e subitens, variação | até `t−1` | até `t` | em `t`, os itens **são** o alvo |
| Pesos do IPCA | `t` | derivar de `t` | conferido no diagnóstico |
| ANP, média do mês | `t` | `t` | usar a série **semanal** por estado: a mensal só atualiza por volta do dia 10 do mês seguinte, quase junto com o IPCA |
| IGP-M, dólar, Selic | `t` | `t` | IGP-M sai no fim do próprio mês |
| INMET | `t−1` | `t` | um mês de folga, por segurança |
| LSPA, Monitor de Secas | `t−1` | `t` | saem depois do mês de referência (**conferir as datas na F0**) |

---

## 5. O destino das 108 colunas

| Família (nº) | Entra como | Não entra |
|---|---|---|
| identificação (6) | `sigla_uf`, dummies de `mes` | `ano` numérico (a árvore decora o período) |
| `ipca_var_*` (17) | só defasadas | em `t`: os 16 itens "explicam" R² 0,82 do alvo por construção |
| `ipca_peso_*` (17) | em `t`, multiplicando o driver; a base nova traz também os pesos de combustíveis e energia | soma entre níveis da hierarquia |
| `acum12`, `relativa` (2) | — | o acumulado de `t` contém o alvo; relativa + IPCA cheio o reconstroem (R² 1,00) |
| `macro_*` (5) | IGP-M em `t` e `t−1`; Δlog do dólar em `t`, `t−1` e média `t−4..t−8` (nb 14); ΔSelic | `macro_ipca_mm` em `t` (é o alvo); dólar em nível; Selic em nível (causalidade invertida) |
| `comb_*` (19) | variação mensal de gasolina, etanol, diesel e GLP em `t` | preço em R$ (tendência), `var12` (sobreposta), S10 (r = 0,98 com o comum), sobrecusto (efeito fixo da UF) |
| `clima_*` (11) | **anomalia com normal estimada no treino**, defasada; versão ponderada pela produção (T-022) | valor bruto: é calendário (nb 11) |
| `safra_producao_*` (11) | — | é estimativa do ano inteiro, não fluxo |
| `safra_revisao_*` (11) | revisão **nacional** (27 UFs, com MT), média de 2-3 meses, defasada | revisão da própria UF |
| `seca_*` (9) | robustez, de 2020 em diante | `NaN → 0` |

---

## 6. Protocolo de validação

**Origem móvel:** o modelo é reestimado a cada mês, só com o passado.

| Janela | Meses | Uso |
|---|---|---|
| Treino inicial | 2007-07 → 2018-12 | (2015-01 → 2018-12 nos blocos macro e clima) |
| **Validação** | 2019-01 → 2023-12 (60) | hiperparâmetros, blocos, combinação. Tem calmaria **e** choque |
| **Teste** | 2024-01 → 2026-06 (30) | uma vez, com tudo decidido |
| **Holdout virgem** | 2026-07 → 2026-11 (5) | uma vez, no fim; novembro é **previsão ao vivo** |

> **Honestidade sobre o teste.** A EDA e este diagnóstico olharam até 2026-06. O teste serve, mas não é virgem. O único período que nenhuma decisão usou é 2026-07 em diante. (O T-041 validava só em 2024, o segundo ano menos volátil desde 2015: não há choque grande ali para escolher modelo.)

**Réguas obrigatórias:** média sazonal, último mês, AR(1) + sazonal. Focus/BCB como régua externa, se coletado. O **IPCA-15 fica de fora** do modelo: é a mesma pesquisa, com metade da coleta em comum, e transformaria o nowcast em cópia; serve só como teto, se o grupo quiser.

**Critérios de desempenho** (são vários, como a disciplina pede):

| Critério | Métrica |
|---|---|
| Erro | RMSE, MAE, viés, R² contra a média sazonal |
| Ganho real | Diebold-Mariano com erro-padrão HAC; bootstrap em blocos de meses (os mesmos meses para todas as UFs; n = meses) |
| Direção | % de acerto de aceleração ou desaceleração |
| **Extremos** | viés e MAE nos decis superior e inferior |
| Incerteza | cobertura e largura do intervalo de 80 % |
| Espaço | RMSE por UF e região; correlação com o desvio regional; I de Moran dos resíduos (PySAL) |
| Regime | calmo × choque, e os casos especiais um a um |
| Parcimônia | nº de parâmetros por ganho de RMSE |

**Testes automáticos de vazamento** (`tests/test_modelagem_sem_vazamento.py`):

- [ ] *Truncamento:* a linha `t` da matriz é idêntica com a base cortada em `t` e com a base inteira.
- [ ] *Placebo temporal:* deslocar o driver em círculo; o ganho tem de sumir.
- [ ] *Contrato:* nenhuma coluna viola a tabela da seção 4.
- [ ] *Código:* nenhum `train_test_split` nem `shuffle=True` em `src/modelagem/`; escala e imputação dentro do `Pipeline`.

---

## 7. A escada de modelos

Só se sobe um degrau se o anterior estiver medido, e só se **fica** nele se ganhar na validação.

| Degrau | Modelo | Onde | Fica se |
|---|---|---|---|
| 0 | média sazonal, último mês, AR(1) + sazonal (SARIMA se o `statsmodels` carregar) | tudo | reproduz a régua da seção 1 |
| 1 | **repasse ANP**: regressão empilhada nas 16 UFs (gasolina, depois etanol e diesel; testar assimetria alta/queda) | combustíveis e GLP | corr ≥ 0,90 com o IPCA do mês |
| 2 | Ridge / Elastic Net por blocos (IGP-M, dólar, clima, safra) | alimentação no domicílio e seus 16 subgrupos | RMSE < AR(1) na validação |
| 3 | Random Forest, HistGradientBoosting e XGBoost num painel **UF × componente × mês** | alimentação e desvio regional | ganha do degrau 2 por ≥ 3 %; senão, vale o simples |
| 4 | **combinação**: média simples dos aprovados | final | 0,834 × 0,893 já medido em alimentos |
| 5 | intervalos: quantis de resíduo (conformal) e boosting quantílico | final | cobertura de 75 a 85 % (a versão ingênua dá 86 %) |
| 6 | clusters de UFs (T-040) por pesos e perfil de erro | leitura regional | opcional |

---

## 8. Fases, entregáveis e critérios de aceite

Total: ~39 h de trabalho. **Caminho mínimo** (F0, F1, F2, F3a, F3c e F6): ~23 h, já com o resultado principal.

**Tickets a abrir na F0:** coletor ANP oficial, IPCA completo por UF, previsão ao vivo; e reescrever o T-041 (alvo e protocolo).

### F0 — Ambiente e dados em dia (4 h)
- [ ] Instalar `scikit-learn`, `xgboost` e `statsmodels` (estão no `requirements.txt`, mas **não na `.venv`**) e `shap`; testar o *import* de cada um. O Controle de Aplicativo do Windows já bloqueou DLLs nesta máquina.
- [ ] Recoletar o IPCA com `python -m src.coleta.runner --fonte ipca --force`. ⚠️ **Sem `--force`, setembro/2026 some em silêncio:** o bloco `202607-202609` foi baixado em 08/10 só com julho e agosto, e as políticas `skip`, `update` e `backup` reaproveitam o arquivo (o certo é corrigir o coletor para nunca reaproveitar um trimestre que ainda não tinha fechado). Asserção: último mês ≥ 2026-10 e nenhum mês faltando.
- [ ] BCB desde 2006: `python -m src.coleta.runner --fonte bcb --ano-inicio 2006 --backup`; conferir que 2014+ não mudou.
- [ ] **ANP oficial:** trocar o CSV fixo pela [série histórica da ANP](https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/precos-revenda-e-de-distribuicao-combustiveis/serie-historica-do-levantamento-de-precos). A página lista arquivos **por estado**: semanal desde maio/2004 (o de 2013 em diante, atualizado em 27/11/2026) e mensal desde julho/2001 (atualizado em 10/11/2026). Usar a **semanal**, agregada ao mês: é a que chega a tempo do nowcast. Sem isso não há nowcast depois de 2026-07. **Aceite:** cobre ≥ 30 dos 33 meses vazios e tem corr ≥ 0,99 com a base atual nos meses em comum.
- [ ] *(opcional)* Bandeiras tarifárias da ANEEL. Teto do ganho já medido, se a energia fosse conhecida: RMSE 0,268 → 0,237.
- [ ] Separar o holdout: 2026-07+ em `data/processed/holdout_ipca_2026h2.parquet`, que ninguém abre antes da F6.

### F1 — Base de modelagem (5 h) → `src/modelagem/base_ipca.py`, notebook 15
- [ ] Blocos → `data/interim/ipca_completo_uf_mes.parquet` (UF × mês × componente: variação e peso).
- [ ] 13 componentes exclusivos, agregado nacional com os **pesos regionais oficiais** (o diagnóstico usa aproximação validada), matriz de preditores com a defasagem mínima da seção 4.
- **Aceite:** agregado × SGS 433 com MAE ≤ 0,01; soma das partes × índice ≤ 0,01; chave única; teste de truncamento passa.

### F2 — Protocolo e réguas (4 h) → `src/modelagem/validacao.py`, notebook 16
- [ ] `backtest(modelo, janela)`, `placar(...)`, DM com HAC, bootstrap em blocos; as três réguas para Brasil, UFs e componentes.
- **Aceite:** reproduz 0,383 e 0,340 (IPCA) e 0,729 e 0,649 (alimentação) ± 0,005.

### F3 — Modelos por componente (12 h) → `src/modelagem/componentes.py`, notebook 17
- [ ] **F3a, combustíveis, GLP e energia (4 h):** repasse ANP por UF.
- [ ] **F3b, alimentação no domicílio (6 h):** degraus 2 e 3; ablação de macro, clima (local × ponderado, fecha o T-022) e safra nacional, **por subgrupo**. Blocos declarados **antes** de ver o resultado.
- [ ] **F3c, soma e combinação (2 h):** nowcast e h=1.
- **Aceite:** nowcast Brasil ≤ **0,30** na validação e ≤ **0,21** no teste (melhores réguas: 0,367 e 0,245); h=1 ≤ 0,34; alimentação no domicílio ≤ 0,85; `outputs/tabelas/resultados_modelos.csv` com **todos** os modelos e critérios, inclusive os que perderam.

### F4 — UFs, extremos e casos especiais (6 h) → notebook 18
- [ ] Nowcast por UF; erro por região; I de Moran dos resíduos.
- [ ] Extremos: o candidato atual subestima a cauda alta em 0,44 p.p. e superestima a baixa em 0,18 p.p.; testar boosting quantílico e assimetria.
- [ ] Casos especiais, um a um: greve (mai-jun/2018, se a ANP oficial cobrir), carne (dez/2019), pandemia (abr-mai/2020: combustíveis −9,6 % e −4,6 %), energia (jul e set/2021: +7,9 % e +6,5 %), corte de impostos (jul-ago/2022: combustíveis −14,1 % e −10,8 %), conta de luz (jan-fev/2025: −14,2 % e +16,8 %, que sozinhas movem o índice em ±0,55 p.p.).
- **Aceite:** RMSE por UF ≤ 0,36 e corr com o desvio regional ≥ 0,40 nos meses com ANP; intervalo com 75-85 % de cobertura.

### F5 — Interpretação (4 h) → notebook 19
- [ ] Ablação por família: quanto o RMSE piora sem ANP, sem macro, sem clima, sem safra, sem história longa.
- [ ] Permutação e SHAP no melhor modelo de árvore (se algum passar do degrau 2); contribuições por componente em 3 meses de choque.
- [ ] Responder: **o que move o IPCA, quanto disso dá para ver antes, e quanto é clima?**
- **Aceite:** importância por família em %; ao menos uma conclusão que contrarie a hipótese inicial; "associado a", nunca "causa".

### F6 — Congelar, conferir e entregar (4 h)
- [ ] **Antes de 11/12:** gravar a previsão de novembro/2026 (ponto e intervalo de 80 %, Brasil e UFs) em `outputs/tabelas/previsao_ao_vivo.csv` e fazer commit; o horário do commit é a prova.
- [ ] Abrir o holdout uma única vez; reportar o erro como sair.
- [ ] Seções 9 a 13 da nota de [Decisões](../../Grupo1-Obsidian/Projeto%20Grupo%201%20-%20Preço%20dos%20Alimentos/00%20-%20Visão%20Geral/Decisões%20e%20Justificativas%20do%20Projeto.md) no Obsidian; figuras em `outputs/figuras/modelagem/`; slides.

---

## 9. Cronograma e frentes

O prazo final da disciplina não está no repositório. A data rígida usada é a divulgação do IPCA de novembro, **11/12/2026** segundo a [Agência Gov](https://agenciagov.ebc.com.br/noticias/202611/inflacao-desacelera-e-fica-em-0-14-em-outubro) (conferir no calendário do IBGE).

| Data | Fase | Saída |
|---|---|---|
| ter 01 – qua 02/12 | F0 | bibliotecas testadas, dados até out/2026, holdout separado |
| qua 02 – qui 03/12 | F1 | base de modelagem |
| qui 03 – sex 04/12 | F2 | réguas reproduzidas |
| sex 04 – ter 08/12 | F3 e F4 | modelos, UFs e extremos |
| qua 09/12 | F5 | ablação e interpretação |
| qui 10/12 | F6 | **previsão de novembro congelada** |
| sex 11/12 | F6 | previsto × real, holdout aberto |

**Frentes paralelas depois da F2:** (A) combustíveis, GLP e energia · (B) alimentação, com clima e safra · (C) UFs, extremos e casos especiais · (D) interpretação, figuras e texto. Contrato entre elas: `base_modelagem` e `placar()`, fechados na F2.

---

## 10. Decisões em aberto

| # | Pergunta | Recomendação | Se for a outra opção |
|---|---|---|---|
| 1 | O alvo é o IPCA geral ou só Alimentação e bebidas? | **IPCA geral**, com alimentação como segundo placar | só alimentação: mantém o elo com a EDA, mas R² cai de ~0,5 para 0,2-0,3 e a parte regional fica sem sinal. F0 a F2 são iguais; dá para decidir até a F3 |
| 2 | Pode haver coleta nova? | **Sim, só a ANP oficial**; bandeira tarifária é bônus | sem ANP oficial: o nowcast existe até 2026-07, sem previsão ao vivo e sem 2018 |
| 3 | Prazo da entrega e divisão das frentes? | — | se for antes de 10/12, seguir o caminho mínimo da seção 8 |

---

## 11. Riscos e plano B

| Risco | Consequência | Plano B |
|---|---|---|
| Windows bloqueia DLL do scikit-learn ou do XGBoost | sem degrau 3 nesta máquina | Colab ou outra máquina do grupo; os degraus 0 a 2 rodam só com numpy e scipy, como o diagnóstico |
| ANP oficial com layout ou cobertura diferente | 12 dos 90 meses de avaliação seguem sem ANP | AR(1) nesses meses: já é o que o diagnóstico faz (78 de 90 com ANP) |
| "O ganho é só gasolina" | crítica justa | dizer isso, com número: o ganho se mantém no teste (0,194 × 0,245) e a ablação mostra o resto. Nowcast **antecipa** o IBGE, não adivinha o futuro |
| Energia elétrica sem driver | 28 % do erro do nowcast | caso especial documentado; bandeira tarifária se houver tempo |
| Muitas tentativas na validação | ganho por sorte | blocos declarados antes; contar tentativas; holdout aberto uma vez |
| DM fraco em 30 meses | teste com DM = 1,8 (p ≈ 0,07) | reportar intervalo; só a janela inteira passa de 5 % (DM = 2,3) |
| Clima com ganho nulo | parece derrota da hipótese | **é o resultado**: mostra onde (item, região) há sinal e onde não há |

---

## 12. Aderência aos critérios do Prof. Delbem

| Critério | Onde |
|---|---|
| Representatividade por propósito | janela e amostra mudam com o fim: história longa para inércia, 2021-07+ para regional, 2020+ para seca (seções 2 e 6) |
| Muitos critérios de desempenho | 8 critérios (seção 6) |
| Comportamento principal | componentes, sazonalidade e AR (F2, F3) |
| Casos especiais | F4, um a um |
| Padrões em extremos | decis, quantílico, cobertura (F4) |
| Relações não lineares, sem pressupostos | degraus 3 e 5, comparados ao linear pela mesma régua |
| Resoluções distintas | UF × mês, Brasil × mês e componente no mesmo contrato de informação (seção 4) |
| Relações não óbvias | a ANP da própria UF explica 22 % da diferença **entre** UFs; mais história valeu mais que mais colunas |

---

## Apêndice — Limites deste diagnóstico

- **Números otimistas.** O desenho (quais componentes usam média sazonal, quais blocos) foi visto em 2019-2026. É referência de ordem de grandeza; quem decide é o holdout.
- **Regressões simples.** Ridge com λ por *leave-one-out* no treino, DM sem HAC, Random Forest em numpy com poucas árvores e sem ajuste.
- **Pesos regionais aproximados** (estrutura POF 2017-18): desvio máximo de 0,4 p.p. contra os pesos implícitos na série do BCB.
- **Não verificado:** o *import* das bibliotecas de ML nesta máquina; a cobertura real dos arquivos da ANP (a página os lista, nenhum foi baixado); as datas exatas de publicação do LSPA e do Monitor de Secas.
- **Nada do repositório mudou além de dois arquivos novos:** este plano e o script de diagnóstico.
