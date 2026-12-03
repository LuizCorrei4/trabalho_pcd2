# Roteiro da 3ª apresentação: modelos para a inflação de alimentos

**Para quem é este arquivo:** o grupo, para montar os slides (no Google Apresentações ou no Claude).
Cada slide traz o título, a mensagem, os números de destaque, a figura, a caixa **"Como medimos"**
(Dado · Conta · Ressalva), as decisões e de onde sai cada número. Foi escrito por causa da crítica do
professor na 2ª apresentação: **todo número precisa dizer de onde veio.**

- **Figuras:** `outputs/figuras/modelagem/` (150 DPI).
- **Notebooks:** `notebooks/15` a `19`, já executados, com as saídas gravadas.
- **Tabelas:** `outputs/tabelas/resultados_modelos.csv` (todos os modelos e critérios) e `modelagem_decisoes.json`.
- **Plano:** [`docs/planejamento/plano_modelagem_alimentacao.md`](../planejamento/plano_modelagem_alimentacao.md).

> **Sugestão de formato para a caixa "Como medimos":** uma etiqueta pequena em caixa-alta, como as de
> "Decisões e justificativas" do deck da 2ª apresentação, com três linhas: **Dado:** · **Conta:** ·
> **Ressalva:**. No rodapé de cada slide, "Notebook NN, seção X".

---

## Slide 1 · A pergunta da etapa 3

**Título:** O QUE AJUDA A ANTECIPAR A INFLAÇÃO DE ALIMENTOS?
**Mensagem:** a EDA mostrou correlações; agora medimos o que de fato **melhora a previsão** em meses que o modelo nunca viu.

- **Alvo:** variação % mensal do IPCA *Alimentação e bebidas*, Brasil e 16 UFs (o mesmo alvo da EDA).
- **Dados:** só os que já tínhamos; nenhuma coleta nova.
- **Princípio:** um fator só "importa" se, sem ele, o modelo erra mais fora da amostra.

**Decisões e justificativas**
- *Alimentação, e não o IPCA geral.* **Por quê:** é a pergunta do projeto, e no IPCA geral o ganho viria da gasolina,
  que mede o mesmo preço que o IBGE.
- *Prever para explicar.* **Por quê:** correlação no mesmo período pode ser tendência comum; o ganho fora da amostra não.

---

## Slide 2 · A base dos modelos

**Título:** 8 ANOS A MAIS DE HISTÓRIA, SEM COLETA NOVA
**Figura:** `fig_15_01_alvo_e_janelas.png`

| Número | O que é |
|---|---|
| **240 meses** | história do alvo do Brasil, de 2006-07 a 2026-06 (a tabela fato tinha 138) |
| **0,000 p.p.** | maior diferença entre o alvo da base e o da tabela fato, nos 2.088 UF-meses |
| **0,003 p.p.** | erro médio do agregado nacional contra a série oficial do BCB (2020+) |

**Como medimos.**
- **Dado:** os 162 blocos brutos que o coletor do IPCA já tinha baixado do SIDRA (classificação completa, `c315/all`).
- **Conta:**
  - Brasil = média das UFs ponderada pelo peso regional do IPCA (POF 2017-18);
  - para validar a agregação, a mesma conta foi aplicada ao índice geral e comparada com a SGS 433.
- **Ressalva:** os pesos de 2020 são aplicados ao período todo; o erro de 0,003 p.p. mede o custo disso.

*Notebook 15, seções 1.2, 2.2 e 2.3.*

---

## Slide 3 · Como evitar enganar a si mesmo

**Título:** O MESMO MODELO: R² 0,61 OU 0,08
**Figura:** `fig_16_01_origem_movel.png`

| Número | O que é |
|---|---|
| **0,61** | R² de um Random Forest com K-fold aleatório |
| **0,08** | R² do **mesmo** modelo prevendo anos que não viu (a média sazonal dá 0,04) |
| **24 de 24** | meses sorteados em que a linha do modelo é idêntica com a base cortada naquele mês (teste de truncamento) |
| **0,699 × 0,620** | erro com o IGP-M e o dólar embaralhados no tempo × com os dados reais (placebo) |

**Como medimos.**
- **Dado:** tabela fato, as mesmas 11 colunas nos três splits.
- **Conta:**
  - **origem móvel:** para prever cada mês, o modelo é reestimado só com o passado (90 reestimativas);
  - **contrato de informação:** cada variável entra com o atraso com que é publicada (o IGP-M sai no fim do mês;
    clima, safra, ANP e seca, com 1 mês de atraso).
- **Ressalva:** no split aleatório, o modelo vê as outras UFs do mesmo mês e "reconhece" o mês pelo dólar e pela Selic.

*Notebook 16, seção 1; notebook 15, seção 5; teste `tests/test_modelagem_sem_vazamento.py`.*

---

## Slide 4 · A régua

**Título:** O QUE TODO MODELO PRECISA VENCER
**Figura:** `fig_16_02_reguas_brasil.png`

| Régua | RMSE (p.p.), 2019-01 a 2026-06 |
|---|---:|
| média sazonal | 0,729 |
| repetir o último mês | 0,766 |
| **AR(1) + sazonal** | **0,649** (R² 0,21 contra a média sazonal) |

- **Horizonte:** R² de 0,21 em 1 mês, de 0,02 em 2 meses e ≤ 0 de 3 em diante. A comida tem memória de um mês.
- **UFs:** prever cada UF com o número do Brasil erra 0,799, contra 0,835 com a história da própria UF. Vale em 13 de 16
  UFs.

**Como medimos.**
- **Dado:** alvo desde 2007-07, avaliado em 90 meses (validação de 2019 a 2023 e teste de 2024 a 2026-06).
- **Conta:**
  - RMSE = raiz da média dos erros ao quadrado;
  - R² contra a média sazonal = quanto do erro quadrático do calendário o modelo elimina.
- **Ressalva:** o teste é mais calmo (desvio-padrão de 0,67 contra 0,85 na validação). Por isso todo modelo erra menos
  ali, e só se compara na mesma janela.

*Notebook 16, seções 2, 4 e 5.*

---

## Slide 5 · A escada de modelos no Brasil

**Título:** DO AR(1) À COMBINAÇÃO: 12 % MENOS ERRO
**Figura:** `fig_17_01_escada_brasil.png`

| Degrau | Modelo | Validação | Teste | Decisão |
|---|---|---:|---:|---|
| 0 | AR(1) + sazonal | 0,724 | 0,464 | régua |
| 1 | + IGP-M (mês t e t−1) + dólar (t−4 a t−8) | 0,691 | 0,446 | fica |
| 2 | + clima / + safra / + combustível / + seca | 0,683 / 0,685 / pior / sem meses | — | clima e safra ficam (ganho de 1 %); combustível sai |
| 3 | Random Forest no painel UF × mês | 0,642 | 0,522 | fica (5 % melhor que o linear na validação) |
| 4 | **média de AR(1), linear e Random Forest** | **0,626** | **0,442** | **modelo final** |

**Número de destaque:** **0,571** nos 90 meses, contra 0,649 do AR(1). O ganho de 0,078 p.p. tem intervalo de 90 % de
0,006 a 0,140.

**Como medimos.**
- **Dado:** previsões fora da amostra de 2019-01 a 2026-06.
- **Conta:**
  - cada degrau só fica se errar menos na **validação** (regra fixada no plano antes dos resultados);
  - intervalo do ganho por bootstrap em blocos de 6 meses (2.000 sorteios).
- **Ressalva:** no teste, o ganho é de 0,022 p.p. e não é significativo (intervalo de −0,020 a 0,075).

*Notebook 17, seções A.1 a A.4.*

---

## Slide 6 · A previsão, com incerteza

**Título:** O INTERVALO DE 80 % COBRE 85 % DOS MESES
**Figura:** `fig_17_02_final_e_intervalo.png`

- **Cobertura:** 84,8 % (meta do plano: de 75 % a 85 %); largura média de 1,51 p.p.
- **Os meses que escapam** são os choques.

**Como medimos.**
- **Dado:** erros do modelo final.
- **Conta:** intervalo = previsão + quantis de 10 % e 90 % dos erros **anteriores** àquele mês.
- **Ressalva:** precisa de 24 meses de erros, então começa em 2021-01 (66 meses).

*Notebook 17, seção A.5.*

---

## Slide 7 · As UFs

**Título:** PREVER UMA UF É PREVER O BRASIL
**Figura:** `fig_17_04_ganho_por_uf.png`

| Número | O que é |
|---|---|
| **0,636 × 0,635** | régua (o Brasil repetido em todas as UFs) × modelo com memória, clima, seca e combustível da UF |
| **0,13** | correlação entre o desvio regional previsto e o real |
| **I = 0,11 (p = 0,15)** | I de Moran do erro médio por UF: sem padrão geográfico |

**Como medimos.**
- **Dado:** desvio da UF em relação ao Brasil, de 2022-07 a 2026-06 (o modelo inclui a seca, que só começa em 2020).
- **Conta:**
  - Ridge em painel com origem móvel;
  - anomalias de clima calculadas só no treino;
  - Moran com vizinhança pelas 3 capitais mais próximas e 9.999 permutações.
- **Ressalva:** com 16 UFs, o Moran tem pouco poder.

*Notebook 17, seções C.1 e C.2.*

---

## Slide 8 · Os itens

**Título:** CAFÉ, ARROZ E ÓLEO TÊM MEMÓRIA; TOMATE E BATATA, NÃO
**Figura:** `fig_17_03_itens.png`

| Item | R² do AR(1) contra a média sazonal |
|---|---:|
| café moído | 0,74 |
| arroz | 0,52 |
| óleo de soja | 0,50 |
| hortaliças / tomate / batata | 0,04 / 0,03 / 0,06 |

- **IGP-M e dólar não ajudam em nenhum item.** O clima da UF reduz o erro das hortaliças em 0,3 % (validação) e 1,1 %
  (teste), na direção do notebook 11 e com tamanho desprezível.

**Como medimos.**
- **Dado:** itens agregados para o Brasil, com o peso do item em cada UF.
- **Conta:** perecíveis por UF = previsão nacional do item + desvio previsto com o clima da UF.
- **Ressalva:** o feijão não está entre os 16 itens da tabela fato.

*Notebook 17, seções B.1 e B.2.*

---

## Slide 9 · Extremos e casos especiais

**Título:** O MODELO VÊ O CHOQUE QUE PASSA PELO ATACADO, NÃO O DE OFERTA
**Figuras:** `fig_18_02_casos_especiais.png` e `fig_18_01_erro_nos_extremos.png`

| Episódio | Choque além do calendário | O modelo antecipou |
|---|---:|---:|
| pandemia + câmbio (set-nov/2020) | +5,3 p.p. | 70 % |
| deflação de 2017 (jul-set) | −3,0 p.p. | 68 % |
| deflação de 2023 (jun-set) | −4,0 p.p. | 59 % |
| guerra + diesel (mar-abr/2022) | +2,8 p.p. | 30 % |
| greve dos caminhoneiros (mai-jun/2018) | +1,4 p.p. | 1 % |
| carne, China (nov-dez/2019) | +2,5 p.p. | nada |

- **Extremos:** nos 10 % de meses mais altos, o modelo prevê 0,86 p.p. a menos; nos 10 % mais baixos, 0,53 p.p. a mais.
  Os picos são mais difíceis que os vales.

**Como medimos.**
- **Dado:** previsões fora da amostra, estendidas até 2017-07 para os dois primeiros casos.
- **Conta:**
  - choque = acumulado real − acumulado da média sazonal;
  - % antecipado = (acumulado previsto − média sazonal) ÷ choque.
- **Ressalva:** os casos de 2017 e 2018 não entram em nenhuma métrica de desempenho.

*Notebook 18, seções 1 e 2.*

---

## Slide 10 · O que o modelo viu em cada caso

**Título:** IGP-M E DÓLAR CARREGAM OS CHOQUES; O CLIMA NUNCA PASSA DE 0,06 P.P.
**Figura:** `fig_18_03_decomposicao_casos.png`

- **Pandemia:** o IGP-M sozinho somou +1,08 p.p. por mês à previsão, e o dólar mais +0,40.
- **Deflação de 2017:** dólar (−0,46), safra (−0,41, a supersafra) e IGP-M (−0,22).
- **Café:** subiu 71 % em dez meses, mas é ~2,4 % do grupo, e por isso quase não aparece nele.

**Como medimos.**
- **Conta:** a previsão linear de cada mês é a soma exata do calendário com coeficiente × desvio padronizado de cada
  preditor (conferido numericamente).
- **Ressalva:** é a decomposição do membro linear do modelo final.

*Notebook 18, seções 2.1 e 2.2.*

---

## Slide 11 · O que move a comida (ablação)

**Título:** SÓ A MEMÓRIA PASSA COM CERTEZA; O ATACADO DÁ O MAIOR GANHO
**Figuras:** `fig_19_01_ablacao_brasil.png` e `fig_19_03_sintese_blocos_niveis.png`

| Sem o bloco… | o erro do Brasil sobe | IC 90 % |
|---|---:|---|
| memória (mês anterior) | +0,027 p.p. (4,4 %) | 0,014 a 0,042 |
| IGP-M + dólar | +0,077 p.p. (12,5 %) | −0,038 a 0,195 |
| informação do próprio mês | +0,032 p.p. | −0,031 a 0,081 |
| clima | +0,004 p.p. | −0,024 a 0,028 |
| safra | +0,001 p.p. | −0,032 a 0,036 |

- **Por região, o IGP-M + dólar ajuda em todas,** e mais no Norte (16 %) que no Sudeste (8 %): apoio parcial a H5.

**Como medimos.**
- **Conta:** RMSE sem o bloco − RMSE com o bloco, nos mesmos meses; intervalo por bootstrap em blocos de 6 meses.
- **Ressalva:** só a memória tem intervalo fora do zero.

*Notebook 19, seções 1, 2 e 5.*

---

## Slide 12 · O que o Random Forest usa

**Título:** MESMO SEM RESTRIÇÕES, A ÁRVORE ESCOLHE O CICLO NACIONAL
**Figura:** `fig_19_02_importancia_permutacao.png`

- **Memória do Brasil:** 52 % da importância. **IGP-M + dólar:** 30 %. **Safra:** 10 %.
- **Clima da UF e combustível:** zero.

**Como medimos.**
- **Conta:**
  - Random Forest treinado até 2023-12;
  - cada família de colunas é embaralhada 30 vezes nos UF-meses de 2024-01 a 2026-06;
  - importância = aumento médio do RMSE.
- **Ressalva:** substitui o SHAP previsto no plano; dá a mesma leitura por família.

*Notebook 19, seção 4.*

---

## Slide 13 · A conferência final

**Título:** OS DOIS MESES QUE NINGUÉM TINHA VISTO

| Mês | Real | Previsto | Dentro do intervalo de 80 %? |
|---|---:|---:|---|
| 2026-07 | −0,64 % | −0,15 % | sim |
| 2026-08 | −0,33 % | −0,35 % | sim |

**Como medimos.**
- **Dado:** 2026-07 e 2026-08 estavam nos blocos brutos desde outubro, mas lacrados (a base dos modelos parava em
  2026-06).
- **Conta:** abertos uma única vez, com os modelos já decididos.
- **Ressalva:** dois meses ilustram; não provam.

*Notebook 19, seção 6.*

---

## Slide 14 · Conclusão

**Título:** A COMIDA SOBE COM O ATACADO E COM A SUA PRÓPRIA INÉRCIA; O CLIMA LOCAL NÃO AJUDA A PREVER

- **O que move (fora da amostra):**
  - a inércia de um mês;
  - o ciclo nacional (IGP-M e dólar);
  - juntar modelos diferentes (12 % menos erro que o AR(1)).
- **O que não ajuda a antecipar:** clima e safra locais, combustível, qualquer fator local para a diferença entre UFs.
- **Contraria as hipóteses:**
  - clima (H1 da nota de decisões) e logística (H1 da Proposta) não melhoram a previsão;
  - H5 tem apoio parcial (o efeito do atacado é maior no Norte).
- **Limites:**
  - 30 meses de teste;
  - choques de oferta repentinos (greve, carne) são imprevisíveis com dados mensais;
  - tudo é associação, não causa.

---

## Apêndice · Glossário de métodos

| Termo | O que é |
|---|---|
| Origem móvel | prever cada mês com um modelo reestimado só com os meses anteriores |
| Régua | modelo simples que todo candidato precisa vencer |
| RMSE | erro típico, em p.p., que pune mais os erros grandes |
| R² contra a média sazonal | quanto do erro quadrático do calendário o modelo elimina |
| Diebold-Mariano | teste de se dois modelos erram de forma diferente além do acaso (erro-padrão de Newey-West) |
| Bootstrap em blocos | reamostrar trechos de 6 meses seguidos para obter o intervalo de um ganho |
| Ablação | tirar um bloco de variáveis e medir quanto o erro piora |
| Importância por permutação | embaralhar uma família de colunas e medir quanto o modelo piora |
| Contrato de informação | cada variável entra com o atraso com que é publicada |
| Teste de truncamento | conferir que a linha de um mês não muda quando se apagam os meses seguintes |
| I de Moran | autocorrelação espacial dos erros entre UFs vizinhas |
