# Plano de Modelagem v2: a inflação de alimentos, com os dados que já temos

**Disciplina:** SSC0957 — Prática em Ciência de Dados II (Prof. Alexandre Delbem — USP), etapa 3: *modelos sobre dados representativos para um propósito*
**Data:** 03/12/2026 · **Status:** executado em 03/12/2026 (notebooks 15 a 19); resultados na seção 0
**Continua:** [`plano_execucao_eda_grupo.md`](plano_execucao_eda_grupo.md) (a EDA, notebooks 09 a 14) · **Alternativa a:** [`plano_modelagem_ipca.md`](plano_modelagem_ipca.md) (aproveita o protocolo dele; muda o alvo e dispensa coleta nova)

> **De onde vêm os números.** Todos foram medidos, não estimados:
> - `python -m src.analise.diagnostico_alimentacao` (~2 min): grupo Alimentação, itens e UFs (seções [A], [B] e [C] da saída);
> - `python -m src.analise.diagnostico_previsibilidade_ipca --rf` (~10 min): horizontes, armadilhas de vazamento e Random Forest.
>
> Os dois scripts só leem `data/` e não gravam nada. RMSE em pontos percentuais (p.p.) da variação mensal. "R²" é **fora da amostra e contra a média sazonal** (seção 11).

---

## 0. Resultado da execução (03/12/2026)

O plano foi executado inteiro, com os dados em disco. Cada número abaixo é impresso por uma célula dos notebooks, e
cada notebook termina com uma tabela de rastreabilidade (número → seção → função).

| Fase | Onde | Resultado principal |
|---|---|---|
| F0, F1 | [notebook 15](../../notebooks/15_base_modelagem_alimentacao.ipynb), `src/modelagem/base_alimentacao.py` | alvo desde 2006-07 (240 meses), idêntico ao da fato nos 2.088 UF-meses; agregado nacional com erro de 0,003 p.p. contra a SGS 433; truncamento OK em 24 meses |
| F2 | [notebook 16](../../notebooks/16_regua_validacao.ipynb), `src/modelagem/validacao.py` | as seis réguas reproduzidas exatamente; Random Forest com R² 0,61 no split aleatório e 0,08 no temporal |
| F3 | [notebook 17](../../notebooks/17_modelos_alimentacao.ipynb), `src/modelagem/modelos.py` | **Brasil: 0,571 contra 0,649 do AR(1)** (−12 %, IC 90 % do ganho de 0,006 a 0,140 p.p.); teste 0,442 contra 0,464 (não significativo); UFs: o modelo local empata com o Brasil repetido (0,635 × 0,636); itens: o AR(1) vence em todos |
| F4 | [notebook 18](../../notebooks/18_extremos_casos_especiais.ipynb) | o modelo antecipa de 59 % a 70 % dos choques que passam pelo atacado (pandemia, deflações) e ~0 % dos de oferta (greve de 2018, carne em 2019); subestima os picos em 0,86 p.p. |
| F5 | [notebook 19](../../notebooks/19_interpretacao_e_conferencia.ipynb) | só a memória ajuda fora do acaso; IGP-M + dólar dá o maior ganho pontual (12,5 %), em todas as regiões, mais no Norte (16 %); clima e safra ≈ 0; no Random Forest, memória 52 % e atacado 30 % |
| F6 | notebook 19, seção 6; [roteiro dos slides](../apresentacao/roteiro_apresentacao_3_modelagem.md) | 2026-07 e 2026-08 dentro do intervalo de 80 % (erros de +0,50 e −0,01 p.p.) |

**Testes:** `python -m unittest tests.test_modelagem_sem_vazamento -v` (truncamento, contrato, placebo e código; 5 de 5 passam).
**Tabelas:** `outputs/tabelas/resultados_modelos.csv`, `modelagem_previsoes_brasil.csv`, `modelagem_previsoes_uf.csv`,
`modelagem_decisoes.json`. **Figuras:** `outputs/figuras/modelagem/` (14 figuras, 150 DPI).

**Desvios em relação ao plano, e por quê:**

- **SHAP → importância por permutação** (`scikit-learn`), por família de variáveis. Dá a mesma leitura sem instalar
  nada no ambiente.
- **PySAL → I de Moran implementado em `validacao.moran`** (numpy), com vizinhança pelas capitais da `dim_uf.csv`.
- **Feijão:** o plano o citava ao lado do arroz no bloco de safra, mas ele não está entre os 16 itens da fato; o teste
  de safra por item ficou só no arroz.
- **Árvores reestimadas a cada 3 meses**, e não todo mês, por tempo de execução.
- **O modelo final das UFs só existe de 2022-07 em diante:** ele inclui a seca, aprovada na validação, que começa em
  2020 e precisa de 24 meses de treino completos.

---

## 1. O plano em uma página

**O que muda em relação ao plano anterior**

| | Plano anterior (`plano_modelagem_ipca.md`) | Este plano |
|---|---|---|
| Alvo principal | IPCA geral | **Alimentação e bebidas**, o mesmo alvo da EDA |
| Dados | exige coleta nova (ANP semanal oficial, IPCA recoletado) | **só o que já está em disco** |
| Motor do resultado | a gasolina da ANP, que é o mesmo preço que o IBGE mede | inércia da comida + IGP-M do mês, testando clima e safra |
| Previsão ao vivo de novembro | sim (depende da ANP nova) | não |
| Propósito | prever | **prever para explicar**: um fator só "importa" se melhorar a previsão fora da amostra |

**A pergunta da etapa 3:** dos fatores que a EDA estudou, **quais de fato ajudam a antecipar a inflação de alimentos, e onde (país, UF, item)?**

**Os dois produtos**

| Produto | Quando a previsão é feita | Usa |
|---|---|---|
| **h = 1** | logo depois de sair o IPCA do mês `t` | IPCA até `t`; prevê `t+1` |
| **Fim do mês** (nowcast) | no último dia do mês `t`, ~10 dias antes do IBGE | IPCA até `t−1` + o que já saiu sobre `t` (IGP-M, dólar) |

**O que esperar** (medido com origem móvel, 2019-01 a 2026-06, 90 meses):

| Nível | Melhor régua | Melhor candidato simples já medido |
|---|---|---|
| Brasil | AR(1) + sazonal: RMSE **0,649** | média de AR(1) e "AR(1) + IGP-M/dólar do mês": **0,604** (R² 0,31; DM = 1,6, ainda não significativo) |
| 16 UFs | prever cada UF com o **número nacional**: 0,799 | a meta é ver se algo local melhora isso; a EDA diz que não |
| Itens | média sazonal de cada item | café (R² 0,74), arroz (0,52) e óleo de soja (0,50) têm memória; tomate, batata e hortaliças, quase nenhuma |
| h ≥ 2 | média sazonal | nada ganha dela (R² 0,02 em h = 2). **Não prometer** |

**Três frases para a banca.** (i) A inflação de alimentos tem memória de um mês e responde ao atacado (IGP-M) do mesmo mês. (ii) Prever uma UF é prever o Brasil: o número nacional erra menos que a história da própria UF. (iii) Clima e safra locais não ajudam a prever o grupo; o teste é se ajudam no item certo (hortaliças, arroz, café).

```mermaid
flowchart LR
    H["IPCA desde 2006<br/>(blocos brutos já baixados)"] --> B["Base de modelagem<br/>Brasil · 16 UFs · itens"]
    F["Tabela fato<br/>2015-01 a 2026-06"] --> B
    B --> R["Réguas<br/>média sazonal · último mês · AR(1)"]
    B --> M["Modelos por blocos<br/>macro · clima · safra · combustível · seca"]
    R --> V["Origem móvel<br/>validação 2019-23 · teste 2024-26"]
    M --> V
    V --> E["Explicação<br/>quanto cada bloco melhora, por nível"]
    E --> A["Resposta: o que move<br/>a comida, e onde"]
```

---

## 2. Por que alimentação

1. **É a pergunta do projeto.** A Proposta e as duas apresentações tratam de "o que move o preço da comida". A fase de modelagem da Proposta pede um modelo do IPCA-Alimentação para **explicar** (importância dos fatores, por região, análise de resíduos). Trocar de alvo na terceira apresentação obrigaria a recontar a história.
2. **A EDA já deixou o caminho pronto.** O slide "Próximos passos" da segunda apresentação diz o que levar para a modelagem; este plano segue a lista (tabela da seção 4).
3. **Cabe no prazo sem coleta nova.** O alvo e o histórico longo já estão em disco.
4. **O resultado é mais honesto para a disciplina.** No IPCA geral, o ganho vem quase todo da gasolina da ANP, que mede o mesmo preço que o IBGE (correlação de 0,955). É um nowcast legítimo, mas não responde "o que move".

**O custo:** a comida é menos previsível que o IPCA geral (R² ~0,3 contra ~0,5). Isso não é fracasso: é a medida de quanto da inflação de alimentos se consegue antecipar com dados públicos.

---

## 3. Os dados que já temos

| Fonte | Em disco | Papel |
|---|---|---|
| **IPCA, blocos brutos** (`data/raw/sidra_ipca/chunks`) | 2006-07 → 2026-08; 11 UFs desde 2006-07, ES e MS desde 2014-01, AC/MA/SE desde 2018-05 | **alvo** e sua história longa: Alimentação, itens e pesos, por UF. O coletor baixa a classificação inteira (`c315/all`) |
| **Tabela fato** (`data/processed/fato_alimentos_combustiveis_uf_mes.parquet`) | 2015-01 → 2026-06, 2.088 × 108 | fonte dos preditores, já limpos e documentados no dicionário |
| BCB/SGS | 2014-01 → 2026-08 | IGP-M e dólar |
| INMET | 2014-01 → 2026-07 (2026-09 em quem recoletou depois) | clima por UF (rede cai à metade em 2021, nb 11) |
| LSPA | 2014-01 → 2026-08 | revisões de safra das 27 UFs, inclusive das sem IPCA (como o MT) e do RS, polo do arroz |
| ANP | 2004-05 → 2026-07, com 33 meses vazios | combustível, só contínuo de 2021-07 em diante |
| Monitor de Secas | 2015-01 → 2026-06 | só de 2020 em diante (cobertura ≥ 90 %) |

**Não entra:** coleta nova de qualquer fonte, previsão ao vivo, IPCA-15.

**Uma escolha que importa:** a história do alvo começa em **2007-07**, não em 2015. Treinar o AR(1) da alimentação desde 2007 erra 0,649; desde 2015, 0,676. Os blocos que dependem de outras fontes (macro, clima, safra) começam onde a fonte começa (2015).

---

## 4. O que a EDA decidiu, e como o modelo usa

| Conclusão da EDA (notebook) | No modelo |
|---|---|
| 73 % da variância é o mês, comum às UFs; 0,1 % é a UF (09) | o nível Brasil é o principal; para cada UF, a régua é o número nacional |
| Três camadas: 17 % sazonal, 56 % ciclo nacional, 27 % regional (14) | mês do ano sempre presente; o alvo regional é **alvo − média das UFs no mês** |
| IGP-M no mesmo mês e dólar de 4 a 8 meses antes resistem (14) | bloco macro: IGP-M em `t` e `t−1`; dólar como média de `t−4` a `t−8` |
| Selic tem causalidade invertida; o alvo relativo cria artefato (14) | fora |
| Chuva × preço era calendário; tirado o mês do ano, some (11) | clima só como **anomalia** (desvio do normal do mês), com normal estimada no treino |
| Exceção: hortaliças encarecem no mês seguinte a chuva acima do normal (11) | teste dedicado: hortaliças × anomalia de chuva, **por UF** |
| Safra da própria UF ≈ 0; o arroz do RS chega às capitais (13) | revisão **nacional** e do polo produtor (RS → arroz), nunca a da própria UF |
| Variação do diesel 90 % nacional; sobrecusto fixo; H1 rejeitada (12) | combustível como fator nacional, só de 2021-07; S10 e sobrecusto fora |
| 1.216 UF-meses valem ~10 meses independentes (14) | validação sempre por data; p-valor com erro-padrão robusto |
| O grupo dilui o choque de um item (café +71 % em 2024-25) (10, 14) | modelar também por item |

---

## 5. Contrato de informação: o que se sabe e quando

É a defesa contra o vazamento mais difícil de ver: usar um dado que existe na tabela, mas ainda não tinha sido publicado na data da previsão.

| Família | Fim do mês (prever `t`) | h = 1 (prever `t+1`) | Por quê |
|---|---|---|---|
| IPCA, alimentação e itens | até `t−1` | até `t` | em `t`, os itens **são** o alvo (R² 0,82 por construção) |
| Pesos do IPCA | `t` | `t` | o peso de `t` só usa preços até `t−1` |
| IGP-M, dólar | `t` | `t` | o IGP-M sai no fim do próprio mês |
| INMET, ANP | `t−1` | `t` | por segurança: a ANP mensal só sai por volta do dia 10 do mês seguinte |
| LSPA, Monitor de Secas | `t−1` | `t` | saem depois do mês de referência |

**Proibido em qualquer caso:** `acum12` e `relativa` do mês (contêm o alvo), colunas `var12`, preços em nível (tendência), `ano` numérico.

---

## 6. Protocolo de validação

**Origem móvel:** para cada mês de avaliação, o modelo é reestimado só com o passado. Nunca `train_test_split`, K-fold aleatório ou divisão por UF.

> **Por que isso decide o resultado.** O mesmo Random Forest, com as mesmas colunas, dá R² **0,61** com K-fold aleatório e **0,08** separando no tempo (número do notebook 16; corrigido em 09/12/2026, antes dizia 0,03). As colunas nacionais funcionam como a "impressão digital" do mês: no split errado, a árvore copia a resposta das outras UFs daquele mesmo mês.

| Janela | Meses | Uso |
|---|---|---|
| Treino inicial | 2007-07 → 2018-12 (2015-01 → 2018-12 nos blocos de outras fontes) | — |
| **Validação** | 2019-01 → 2023-12 (60) | escolher blocos e combinação. Tem calmaria **e** choque (pandemia) |
| **Teste** | 2024-01 → 2026-06 (30) | uma vez, com tudo decidido |
| **Conferência final** | 2026-07 → 2026-08 (2) | os únicos meses que nenhuma análise viu; só Brasil, só para mostrar, não para concluir |

> **Honestidade sobre o teste.** A EDA olhou até 2026-06, então o teste não é virgem. Os blocos testados estão declarados **antes** (seção 8), e o número de tentativas é contado e reportado.

**Réguas obrigatórias:** média sazonal, último mês, AR(1) + sazonal. Um modelo só "ganha" se bater a **melhor** das três na mesma janela.

**Critérios de desempenho** (vários, como a disciplina pede):

| Critério | Métrica |
|---|---|
| Erro | RMSE, MAE, viés, R² contra a média sazonal |
| Ganho real | Diebold-Mariano com erro-padrão robusto; bootstrap em blocos de meses |
| Direção | % de acerto de aceleração ou desaceleração |
| Extremos | viés e MAE nos 10 % de meses mais altos e mais baixos |
| Incerteza | cobertura e largura do intervalo de 80 % |
| Espaço | RMSE por UF e região; I de Moran dos resíduos (PySAL) |
| Regime | meses calmos × meses de choque; casos especiais um a um |

**Testes automáticos de vazamento** (`tests/test_modelagem_sem_vazamento.py`): truncamento (a linha `t` é igual com a base cortada em `t`); placebo (deslocar o preditor no tempo apaga o ganho); contrato (nenhuma coluna viola a seção 5); nenhum `shuffle=True` em `src/modelagem/`.

---

## 7. A escada de modelos

Só se sobe um degrau quando o anterior está medido, e só se **fica** nele se ganhar na validação.

| Degrau | Modelo | Fica se |
|---|---|---|
| 0 | réguas: média sazonal, último mês, AR(1) + sazonal | reproduz 0,729 / 0,766 / 0,649 (± 0,005) |
| 1 | **o modelo da EDA:** AR(1) + mês do ano + IGP-M (`t`, `t−1`) + dólar (`t−4` a `t−8`), em Ridge | bate o AR(1) na validação |
| 2 | + um bloco de cada vez: clima, safra, combustível, seca (seção 8) | o bloco melhora a validação |
| 3 | árvores (Random Forest, gradient boosting) no **painel UF × mês** | ganha do degrau 2 por ≥ 3 %; senão, vale o simples |
| 4 | **combinação:** média simples dos aprovados | já medido: 0,604 × 0,649 |
| 5 | intervalo de 80 % por quantis de resíduo | cobertura entre 75 % e 85 % |

**O que já se sabe sobre os degraus 1 a 3** (2019-2026, Brasil):

| Modelo | RMSE |
|---|---:|
| AR(1) + sazonal | **0,649** |
| AR(1) + IGP-M/dólar do mês | 0,638 |
| AR(1) + clima | 0,690 |
| AR(1) + safra | 0,687 |
| AR + macro com defasagens (sem o IGP-M do mês) | 0,682 |
| Random Forest: AR + grupos do IPCA | 0,633 |
| Random Forest + AR(1), média | 0,621 |
| AR(1) e AR(1) + IGP-M/dólar, média | **0,604** |

Na validação (2019-23), clima e safra pioram (0,778 e 0,776 contra 0,724); no teste (2024-26), empatam. **O IGP-M do próprio mês é o único preditor externo que ajuda**, coerente com o notebook 14.

---

## 8. Blocos declarados antes de ver o resultado

Cada bloco é testado sozinho sobre o degrau 1, nos três níveis. A lista é fechada agora; o que não está aqui não entra.

| Bloco | Variáveis | Nível e janela | Hipótese testada |
|---|---|---|---|
| Macro | IGP-M `t`, `t−1`; dólar média `t−4..t−8` | Brasil, 2015+ | o atacado e o câmbio antecipam a comida (nb 14) |
| Clima | anomalia de chuva, calor extremo `t−1`, veranico `t−2` | Brasil, UFs e hortaliças/tomate/batata, 2015+ | H do clima; exceção das hortaliças (nb 11) |
| Safra | revisão nacional de milho, soja, feijão, arroz; revisão do RS para o arroz | Brasil e itens arroz/feijão, 2015+ | polo produtor → capitais (nb 13) |
| Combustível | variação do diesel e do GLP, média das UFs | Brasil e UFs, 2021-08+ | H1: frete pesa mais longe dos polos (nb 12) |
| Seca | severidade média, área em seca grave | UFs, 2020+ | seca no Sul e no Centro-Oeste (nb 11, 14) |

**O teste por item** usa os itens em que há algo a explicar: os com memória (café, arroz, óleo de soja, aves e ovos, frango, farinhas) e os perecíveis com hipótese climática (hortaliças, tomate, batata). R² do AR(1) por item, 2019-2026:

| Item | R² AR(1) | Item | R² AR(1) |
|---|---:|---|---:|
| café | **0,74** | carnes industrializadas | 0,18 |
| arroz | **0,52** | açúcares | 0,16 |
| óleo de soja | **0,50** | leite longa vida | 0,07 |
| aves e ovos | 0,40 | batata | 0,06 |
| frango em pedaços | 0,38 | hortaliças | 0,04 |
| farinhas | 0,37 | tomate | 0,03 |
| frango inteiro | 0,29 | carnes | −0,02 |

Com clima, safra ou IGP-M **na média nacional**, nenhum item melhora de forma clara. A única exceção, açúcares com safra (0,16 → 0,22), não tem canal óbvio (a cana não está no bloco) e entra na validação como suspeita, não como achado. Por isso o teste climático dos perecíveis tem de ser **por UF**, onde o notebook 11 achou o sinal.

---

## 9. Fases, entregáveis e critérios de aceite

"F" = fase. Cada fase depende da anterior até a F2; depois, as frentes trabalham em paralelo. Total: ~30 h. **Caminho mínimo** (F0, F1, F2, F3a, F5 nacional e F6): ~17 h.

### F0 — Preparação (2 h)
- [x] Criar `src/modelagem/` e mover para lá as funções reaproveitáveis de `src/analise/diagnostico_previsibilidade_ipca.py` (`carregar_ipca_completo`, `backtest`, `placar`, `dm`).
- [x] Ambiente `pcd2`: `scikit-learn`, `xgboost` e `statsmodels` já importam; faltam `shap` e PySAL (`esda`, `libpysal`). **Instalar só depois de o grupo concordar.** *(Não foi preciso: ver seção 0.)*
- [x] Lacrar a conferência final: 2026-07 e 2026-08 não aparecem em nenhum notebook até a F6.

### F1 — Base de modelagem (4 h) → `src/modelagem/base_alimentacao.py`, notebook 15
- [x] Alvo desde 2006-07: Alimentação por UF, agregado Brasil e itens, a partir dos blocos brutos.
- [x] Preditores da fato e de `data/interim/`, já com o atraso da seção 5.
- **Aceite:** chave única; o alvo de 2015-01 a 2026-06 é idêntico ao `ipca_var_alimentacao` da fato; teste de truncamento passa.

### F2 — Régua (3 h) → `src/modelagem/validacao.py`, notebook 16
- [x] `backtest`, `placar`, Diebold-Mariano robusto e bootstrap em blocos, para Brasil, UFs e itens.
- **Aceite:** reproduz 0,729 / 0,766 / 0,649 (Brasil) e 0,888 / 0,835 / 0,799 (UFs) ± 0,005.

### F3 — Modelos (10 h) → `src/modelagem/modelos.py`, notebook 17
- [x] **F3a, Brasil (4 h):** degraus 1, 2, 4 e 5.
- [x] **F3b, itens (3 h):** degrau 1 nos itens com memória; clima por UF nos perecíveis; safra no arroz.
- [x] **F3c, UFs (3 h):** a régua é o número nacional; testar se clima, seca ou combustível **da UF** melhoram a camada regional; degrau 3 no painel.
- **Aceite:** `outputs/tabelas/resultados_modelos.csv` com **todos** os modelos e critérios, inclusive os que perderam.

### F4 — Extremos e casos especiais (4 h) → notebook 18
- [x] O erro do modelo final em cada episódio: greve (2018-05/06, sem ANP), carne (2019-12), pandemia (2020), deflações de 2017 e 2023, café (2024-25).
- [x] Cauda alta e baixa: o modelo subestima os picos? Testar intervalo assimétrico.
- **Aceite:** cada caso com erro, contribuição dos blocos e uma frase de leitura.

### F5 — Interpretação (4 h) → notebook 19
- [x] **Ablação por bloco:** quanto o RMSE piora sem cada bloco, no Brasil, por região e por item. É o produto central da etapa: responde "o que move a comida" com previsão fora da amostra.
- [x] SHAP só se uma árvore ficar no degrau 3. *(O Random Forest ficou; a importância foi medida por permutação, ver seção 0.)*
- **Aceite:** tabela "bloco × nível" com o ganho de cada um; ao menos uma conclusão que contrarie a hipótese inicial; "associado a", nunca "causa".

### F6 — Entrega (3 h)
- [x] Abrir a conferência final uma única vez e reportar o erro como sair.
- [x] Figuras em `outputs/figuras/modelagem/`; slides com a caixa **"Como medimos"** em cada número, como pedido pelo professor na segunda apresentação.

---

## 10. Divisão sugerida: cada um continua a sua frente da EDA

| Pessoa | Frente na EDA | Frente na modelagem |
|---|---|---|
| Italo | 14, macro e defasagens | F2 (régua e testes de significância) e bloco macro |
| Arthur Araujo | 09 e 12, fato e diesel | F1 (base) e bloco combustível; F3c (UFs) |
| Arthur Fillietaz | 11, clima e secas | blocos clima e seca; perecíveis por UF |
| Luiz | 13, safras | bloco safra; arroz e polo produtor |
| Ana | 10, itens | F3b (itens) e F4 (casos especiais) |

F5 e F6 são de todos. O contrato entre as frentes é a base da F1 e o `placar()` da F2, fechados antes de qualquer modelo.

**Cronograma** (o prazo final não está no repositório; ajustar quando o grupo confirmar):

| Data | Fase |
|---|---|
| qui 03 – sex 04/12 | F0, F1 |
| sáb 05 – dom 06/12 | F2 |
| seg 07 – ter 08/12 | F3 e F4, em paralelo |
| qua 09/12 | F5 |
| qui 10/12 | F6 |

---

## 11. Glossário

| Termo | O que é |
|---|---|
| **Origem móvel** | simular o passado mês a mês: para prever cada mês, o modelo só vê o que existia antes dele |
| **Régua** | modelo simples que todo candidato precisa vencer (média sazonal, último mês, AR(1)) |
| **Média sazonal** | prever cada mês pela média daquele mês do ano no passado |
| **AR(1) + sazonal** | prever pelo mês anterior mais o padrão do mês do ano |
| **RMSE** | erro típico da previsão, em p.p. de inflação mensal; quanto menor, melhor |
| **R² contra a média sazonal** | quanto do erro da média sazonal o modelo elimina: 0 = igual a ela, 1 = perfeito, negativo = pior |
| **Diebold-Mariano (DM)** | teste de se a diferença de erro entre dois modelos é maior que o acaso; acima de ~2, é significativa |
| **Nowcast / fim do mês** | estimar o mês corrente antes de o IBGE publicar |
| **Ablação** | tirar um bloco de variáveis e medir quanto a previsão piora: é a importância do bloco |
| **Vazamento** | usar, sem perceber, informação que não existia na data da previsão |

---

## 12. Riscos e plano B

| Risco | Consequência | Plano B |
|---|---|---|
| Nenhum bloco externo ganha do AR(1) | parece derrota | **é o resultado**, e é coerente com a EDA: mostrar onde (item, UF) há sinal e onde não há |
| DM fraco com 30 meses de teste | ganho não significativo | reportar o intervalo; a janela inteira (90 meses) é a referência |
| Muitas tentativas na validação | ganho por sorte | blocos declarados na seção 8; contar tentativas |
| Árvores perdem do linear (já acontece no Brasil) | sem SHAP | a ablação da F5 é a explicação; SHAP é bônus |
| Conferência final com só 2 meses | não serve para concluir | apresentar como ilustração; se o grupo quiser mais, `python -m src.coleta.runner --fonte ipca --force` acrescenta setembro e outubro com o mesmo coletor |

---

## 13. Aderência aos critérios do Prof. Delbem

| Critério | Onde |
|---|---|
| Representatividade por propósito | janela muda com o fim: 2007+ para inércia, 2015+ para fontes externas, 2020+ para seca, 2021-07+ para combustível (seções 3 e 8) |
| Muitos critérios de desempenho | 7 critérios (seção 6) |
| Comportamento principal | inércia, sazonalidade e o ciclo nacional (degraus 0 e 1) |
| Casos especiais | F4, um a um |
| Padrões em extremos | caudas e intervalo (F4, degrau 5) |
| Relações não lineares, sem pressupostos | degrau 3, comparado ao linear pela mesma régua |
| Resoluções distintas | Brasil, UF e item no mesmo protocolo |
| Hipóteses verificadas com dados | blocos da seção 8, cada um ligado a um notebook da EDA |
