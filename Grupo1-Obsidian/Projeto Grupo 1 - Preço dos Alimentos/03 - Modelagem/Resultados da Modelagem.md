
> **Fontes:** notebooks 15 a 19 (executados, com saídas gravadas), `outputs/tabelas/resultados_modelos.csv` (todos os modelos e critérios, inclusive os que perderam), `modelagem_previsoes_brasil.csv`, `modelagem_previsoes_uf.csv`, `modelagem_decisoes.json` e as 14 figuras de `outputs/figuras/modelagem/`.
> Decisões e protocolo: [[Planos de Modelagem]]. Volta para o [[Índice do Projeto]].

**Unidade:** RMSE em pontos percentuais (p.p.) da variação mensal da alimentação. **R²** é fora da amostra e **contra a média sazonal** (0 = igual ao calendário; 1 = perfeito; negativo = pior).

---

## 1. A base (notebook 15)

| Número | O que é |
|---|---|
| 240 meses | história do alvo no Brasil, 2006-07 a 2026-06 (a fato tinha 138) |
| 0,000 p.p. | maior diferença entre o alvo da base e o da fato nos 2.088 UF-meses |
| 0,003 p.p. | erro médio do agregado nacional contra a SGS 433 do BCB (2020+) |
| 24 de 24 | meses sorteados em que o teste de truncamento passa |

**Ressalva:** os pesos regionais de 2020 (POF 2017-18) são aplicados ao período todo; o erro de 0,003 p.p. mede o custo disso.

---

## 2. A régua e o split (notebook 16)

| Régua | RMSE 2019-01 a 2026-06 |
|---|---:|
| média sazonal | 0,729 |
| último mês | 0,766 |
| **AR(1) + sazonal** | **0,649** (R² 0,21) |

- **O mesmo Random Forest, com as mesmas 11 colunas:** R² **0,61** com K-fold aleatório e **0,08** prevendo anos que não viu (a média sazonal dá 0,04). No split aleatório, o modelo "reconhece" o mês pelo dólar e pela Selic das outras UFs.
- **Horizonte:** R² de 0,21 em h = 1, 0,02 em h = 2, ≤ 0 de h = 3 em diante.
- **UFs:** prever cada UF com o número do Brasil erra 0,799, contra 0,835 com a história da própria UF (vale em 13 de 16 UFs).
- O teste (2024-26) é mais calmo que a validação (desvio-padrão de 0,67 contra 0,85): só se compara na mesma janela.

---

## 3. A escada no Brasil (notebook 17)

| Degrau | Modelo | Validação | Teste | Decisão |
|---|---|---:|---:|---|
| 0 | AR(1) + sazonal | 0,724 | 0,464 | régua |
| 1 | + IGP-M (`t`, `t−1`) + dólar (`t−4` a `t−8`) | 0,691 | 0,446 | fica |
| 2 | + clima / + safra / + combustível / + seca | 0,683 / 0,685 / pior (−40 %) / sem meses | — | clima e safra ficam (ganho de ~1 %); combustível sai |
| 3 | Random Forest no painel UF × mês | 0,642 | 0,522 | fica (5 % melhor que o linear na validação) |
| 4 | **média de AR(1), linear e Random Forest** | **0,626** | **0,442** | **modelo final** |

| Nos 90 meses (2019-01 a 2026-06) | Modelo final | AR(1) + sazonal |
|---|---:|---:|
| RMSE | **0,571** | 0,649 |
| MAE | 0,419 | 0,473 |
| R² contra a média sazonal | 0,39 | 0,21 |
| Acerto de direção | 76 % | 67 % |

- **Ganho de 0,078 p.p. (−12 %)**, IC 90 % por bootstrap em blocos de 6 meses (2.000 sorteios) de **0,006 a 0,140**. O teste de Diebold-Mariano na janela inteira dá 1,64 (p = 0,10).
- **No teste**, o ganho é de 0,022 p.p. (0,442 × 0,464) e **não é significativo** (IC de −0,020 a 0,075).
- **Intervalo de 80 %:** cobre 84,8 % dos meses (meta de 75 % a 85 %), largura média de 1,51 p.p., em 66 meses (2021-01 em diante). Os meses que escapam são os choques.

---

## 4. Itens e UFs (notebook 17)

**Itens** (R² do AR(1) contra a média sazonal, 2019-2026):

| Com memória | R² | Sem memória | R² |
|---|---:|---|---:|
| café moído | 0,74 | hortaliças | 0,04 |
| arroz | 0,52 | tomate | 0,03 |
| óleo de soja | 0,50 | batata-inglesa | 0,06 |
| aves e ovos | 0,40 | carnes | −0,02 |

- O modelo escolhido para **todos os 9 itens testados** foi o próprio **AR(1) + sazonal**: IGP-M e dólar não ajudam em nenhum item.
- O clima da UF reduz o erro das hortaliças em 0,3 % (validação) e 1,1 % (teste): na direção do notebook 11, com tamanho desprezível.

**UFs** (desvio da UF em relação ao Brasil, 2022-07 a 2026-06):

| Número | O que é |
|---|---|
| 0,636 × 0,635 | régua (o Brasil repetido em todas as UFs) × modelo com memória, clima, seca e combustível da UF: **empate** |
| 0,13 | correlação entre o desvio regional previsto e o real |
| I = 0,11 (p = 0,15) | I de Moran do erro médio por UF: sem padrão geográfico (com 16 UFs, o teste tem pouco poder) |

**Prever uma UF é prever o Brasil.**

---

## 5. Extremos e casos especiais (notebook 18)

| Episódio | Choque além do calendário | O modelo antecipou |
|---|---:|---:|
| pandemia + câmbio (set-nov/2020) | +5,3 p.p. | 70 % |
| deflação de 2017 (jul-set) | −3,0 p.p. | 68 % |
| deflação de 2023 (jun-set) | −4,0 p.p. | 59 % |
| guerra + diesel (mar-abr/2022) | +2,8 p.p. | 30 % |
| greve dos caminhoneiros (mai-jun/2018) | +1,4 p.p. | 1 % |
| carne, China (nov-dez/2019) | +2,5 p.p. | nada |

- **O modelo vê o choque que passa pelo atacado, não o de oferta.**
- **Extremos:** nos 10 % de meses mais altos, prevê 0,86 p.p. a menos; nos 10 % mais baixos, 0,53 p.p. a mais. Os picos são mais difíceis que os vales.
- **Decomposição do membro linear:** na pandemia, o IGP-M somou +1,08 p.p. por mês e o dólar +0,40; na deflação de 2017, dólar −0,46, safra −0,41 (a supersafra) e IGP-M −0,22; o clima nunca passa de ±0,06 p.p. O café subiu 71 % em dez meses, mas pesa ~2,4 % no grupo.
- Os casos de 2017 e 2018 usam previsões estendidas até 2017-07 e não entram em nenhuma métrica de desempenho.

---

## 6. O que move a comida: ablação e permutação (notebook 19)

| Sem o bloco… | o erro do Brasil sobe | IC 90 % |
|---|---:|---|
| memória (mês anterior) | +0,027 p.p. (4,4 %) | **0,014 a 0,042** |
| IGP-M + dólar | +0,077 p.p. (12,5 %) | −0,038 a 0,195 |
| informação do próprio mês | +0,032 p.p. (5,2 %) | −0,031 a 0,081 |
| clima | +0,004 p.p. | −0,024 a 0,028 |
| safra | +0,001 p.p. | −0,032 a 0,036 |

- **Só a memória tem intervalo fora do zero.** O IGP-M + dólar dá o maior ganho pontual; a história longa ajuda 4,2 %.
- **Por região:** IGP-M + dólar ajuda em todas, de 7,9 % (Sudeste) a **16,0 % (Norte)**. Clima, safra, combustível e seca ficam perto de zero e **atrapalham** quando usados por UF no Norte e no Sul (sem clima o erro cai 1,2 %; sem seca, 0,7 %; sem combustível, 0,5 %).
- **Nos itens, o IGP-M atrapalha:** ajuda o grupo e piora os itens.
- **Permutação no Random Forest** (treino até 2023-12, 30 embaralhamentos por família em 2024-01 a 2026-06): memória do Brasil **52 %**, IGP-M + dólar **30 %**, safra 10 %, clima da UF e combustível **zero**. Mesmo sem restrições, a árvore escolhe o ciclo nacional.

---

## 7. Conferência final: os dois meses lacrados (notebook 19, seção 6)

| Mês | Real | Previsto | Erro | Dentro do intervalo de 80 %? |
|---|---:|---:|---:|---|
| 2026-07 | −0,64 % | −0,15 % | +0,50 p.p. | sim (−0,72 % a +0,49 %) |
| 2026-08 | −0,33 % | −0,35 % | −0,01 p.p. | sim |

Erro absoluto médio de 0,255 p.p., igual ao do AR(1) e bem menor que o da média sazonal (0,629), que previa alta nos dois meses. **Dois meses ilustram; não provam.**

---

## 8. A resposta da etapa 3

**O que ajuda a antecipar a inflação de alimentos (fora da amostra, 2019-2026):**

1. a **inércia de um mês** (o único ganho estatisticamente distinto do acaso);
2. o **atacado e o câmbio** (IGP-M do mês e dólar de 4 a 8 meses antes): o maior ganho pontual, em todas as regiões, mais no Norte;
3. **juntar modelos diferentes**: 12 % menos erro que o AR(1).

**O que não ajuda:** clima e safra locais (ganhos de 0,1 % a 1 %, que somem no teste e na ablação); combustível (piora o modelo nacional); qualquer fator local para a diferença entre UFs.

**Vereditos das hipóteses:** ver a tabela da seção 2 de [[Decisões e Justificativas do Projeto]].

**Limites:** 90 meses de avaliação, 30 de teste, num período de choques raros; ganho no teste (5 %) não significativo; choques de oferta repentinos não são previsíveis com dados mensais; tudo é **associação** medida por ganho de previsão, não causa.
