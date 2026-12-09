
> Os números e as conclusões de cada notebook da EDA, como estão gravados nos próprios notebooks (seções finais) e no vídeo final (parte 2). Organização e decisões: [[Plano e Organização da EDA]]. Volta para o [[Índice do Projeto]].

> [!warning] Sobre os números
> A tabela fato **não está no Git**: cada integrante gerou a sua com `python -m src.coleta.runner --completo`. O notebook 11, por exemplo, usa a coleta de 08/10/2026. Os números abaixo são os que cada notebook imprime. Ver pendência P-06 em [[Inconsistências e Pendências de Registro]].

---

## Notebook 09 — EDA geral da tabela fato

**Responsável:** Arthur Araujo · **Ticket:** T-030 (único ticket marcado como feito) · **Figuras:** 23, em `outputs/figuras/eda_*.png` · **Tabela:** `outputs/tabelas/eda_choques_alvo.csv`

O T-030 foi escrito para a cesta do DIEESE (R$). Com o alvo em variação %, "nominal × real" virou "alimentos × IPCA geral" e o ranking de custo virou ranking de inflação acumulada na janela comum 2018-05 → 2026-06.

| # | Achado | Número | O que aconteceu depois |
|---|---|---|---|
| 1 | O alvo é sobretudo **nacional** | o mês explica **73,2 %** da variância; a UF, **0,1 %** | confirmado e detalhado no 14 (três camadas) |
| 2 | O ranking entre UFs **não é fixo** | ρ = −0,11 entre 2018-22 e 2022-26 (SP de 11º a 1º; MA de 3º a 16º) | confirmado no 14 (só 0,3 % da camada regional é nível fixo) |
| 3 | As UFs **divergem nos choques** | dispersão × nível da inflação: ρ = 0,71; até ~3,1 p.p. em 2021 | confirmado no 14, por episódio |
| 4 | Choques **assimétricos** | 88 choques (\|z\| ≥ 2): 73 de alta, 15 de queda; 15 de 16 UFs em choque em 2019-12 (carne +17 %) | explicado em parte no 14 (resposta ao IGP-M 2,3× maior na alta) |
| 5 | **Sazonalidade** forte | dez +1,13 %, jan +1,04 %, ago −0,15 %; chuva × preço r de 0,64 a 0,80 fora do Sul | **corrigido** no 11 e no 14: tirado o calendário, a chuva não passa em nenhum lag |
| 6 | No mesmo mês, **preços amplos** dominam | GLP 12m +0,68, diesel 12m +0,46, IGP-M +0,45, Selic −0,43, dólar 12m +0,31, chuva +0,23, safra ≈ 0 | **refinado** no 12 e no 14: só o IGP-M resiste; dólar age com 4 a 8 meses; GLP e diesel eram ciclo compartilhado; Selic tem causalidade invertida |

**Figuras candidatas:** `eda_08_heatmap_uf_mes.png`, `eda_11_dispersao_entre_ufs.png`, `eda_15_sazonalidade_chuva_vs_preco.png`.

---

## Notebook 10 — Subitens, volatilidade e Lei de Engel

**Responsável:** Ana · **Figuras:** `fig_10_01` a `fig_10_04`

| Achado | Número |
|---|---|
| Itens **comercializáveis** seguem o país | parcela explicada pelo mês: óleo de soja 80,5 %, carnes 76,0 %, batata 75,9 %, arroz 74,7 %, leite longa vida 70,7 %, tomate 69,5 %, café 68,3 % |
| Itens de **cadeia local** seguem a UF | hortaliças 36,8 %, carnes industrializadas 27,4 %, farinhas 25,6 %, pão francês 22,9 % |
| Perecíveis oscilam e voltam; commodities mudam de patamar | STL: sazonal do arroz de −1,6 % a +3,8 % ao mês; do tomate, de −16 % a +20 %. Base 100 em jan/2019: óleo de soja +135,9 %, arroz +54,6 %, grupo +46,9 % até dez/2022. Base 100 em jan/2023: café +55,1 %, carnes +16,7 %, grupo +14,3 % até 2026-06 |
| Os choques são agrícolas | 67 % dos 88 choques (59) foram puxados por itens agrícolas/in natura |
| **Lei de Engel** | peso da comida no orçamento: Norte 27,3 %, Nordeste 25,5 %, Sul 22,9 %, Centro-Oeste 21,4 %, Sudeste 21,3 %. Um choque de 10 % na comida soma +2,73 p.p. ao IPCA geral do Norte e +2,13 p.p. ao do Sudeste |

**Referencial usado:** Balassa-Samuelson e lei do preço único (comercializáveis × não comercializáveis), STL (Cleveland et al., 1990), Laspeyres/POF.

---

## Notebook 11 — Clima, veranicos e secas

**Responsável:** Arthur Fillietaz · **Figuras:** `fig_11_01` a `fig_11_04` (oficiais) e `fig_11_05` a `fig_11_09` (apoio)

**Veredito da auditoria do 09:**

| Afirmação | Veredito |
|---|---|
| Correlação chuva × alvo ≈ 0 | **impreciso:** é +0,23 contra a inflação do mês |
| O +0,23 é sazonalidade | **confirmado:** em anomalia, 0,00 |
| "O clima age com defasagem de 1 a 6 meses" | **não se sustenta para o grupo:** \|ρ\| < 0,09 em todos os lags, abaixo do placebo (−0,11) |
| Há algum efeito local defasado | **sim, em hortaliças:** chuva em `t−1` +0,09 (14 de 16 UFs, p = 0,004); em `t−3`, −0,09 |
| O volume mensal esconde veranicos | **confirmado:** 21 % dos meses de chuva normal têm ≥ 10 dias secos seguidos |

**Os dez achados:**

| # | Achado | Número |
|---|---|---|
| 1 | chuva × preço do mês é calendário | +0,23 → 0,00 em anomalia |
| 2 | clima local não explica preço local do grupo, em 0 a 12 meses | \|ρ\| < 0,09 |
| 3 | hortaliças são a exceção (produção perto do consumo) | +0,09 em `t−1` |
| 4 | calor extremo é quase nacional; chuva é local | correlação entre UFs +0,32 (calor) × +0,09 (chuva) |
| 5 | o índice mensal perde veranicos que cruzam a virada do mês | vê 69 % dos 1.613 veranicos > 15 dias; Brasília 2024: 170 dias reais, 31 no índice |
| 6 | a rede do INMET **colapsou em 2021**, no ano da seca do Centro-Sul | 392 estações (2018-11) → 192 (2021-10); SE sem estação por 7 meses |
| 7 | no Norte e Nordeste, parte do "clima" é composição da rede | ruído de composição de 0,56 a 0,67 na chuva |
| 8 | o INMET reproduz El Niño/La Niña e concorda com a ANA | Sul com 136 % da chuva em 2023-24; ρ INMET × ANA mediano −0,70 (PR −0,92) |
| 9 | não há "o ano da seca": cada região teve o seu | NE 2016-17, Sul 2020, SP e MS 2021, DF, GO e AC 2024 |
| 10 | o clima que move o preço está em outra UF | RS: 383 mm em maio/2024 → arroz +3,9 % em 13 das 16 UFs; \|ρ\| local 0,08 × regiões produtoras 0,16 (mas uma média nacional sem peso dá 0,17) |

**Representatividade:** a mediana das estações fica a **230 km** da capital (Recife recebe 4,3× a chuva da "mediana de Pernambuco"); duas estações a ~200 km já contam histórias diferentes; 40 % do milho e 36 % da soja são produzidos em UFs fora do painel.

**Seca (ANA):** não há limiar; o excesso regional de inflação sobe de −0,05 p.p. (sem seca) a +0,09 p.p. (seca extrema), ρ = +0,10. A correlação de +0,67 no Sul cai para +0,05 sem o ciclo nacional.

**Mudança no código:** o `2026.zip` do INMET passou a trazer dois CSVs por estação (o INMET republica o arquivo todo mês); o coletor agora descarta dias repetidos por estação × dia. Sem isso, chuva, dias secos e veranicos dobravam em silêncio. Ver P-06.

---

## Notebook 12 — Combustíveis, logística e a H1 da Proposta

**Responsável:** Arthur Araujo · **Figuras:** `fig_12_01` a `fig_12_05`
**H1 da Proposta** (= H3 Logística deste cofre): *"Em estados distantes dos polos produtores, o diesel explica mais de 50 % da variância do preço de alimentos."*

| Pergunta | Resposta |
|---|---|
| Sobrecusto do diesel no Norte e Nordeste? | **Norte alto:** AC +21,8 % (R$ 1,19/L), PA +7,1 %. **Nordeste ≈ 0:** só CE acima (+3,3 %). Centro-Sul mais barato (PR −3,8 %). Até 2022 o AC pagava um valor **fixo** de ~R$ 0,82/L a mais, que em % caiu de 22,6 % para 13,6 % quando o diesel nacional foi de R$ 3,60 a R$ 6,44 |
| Estrutura do preço | variação mensal: 89,6 % explicada pelo mês, 0,0 % pela UF; sobrecusto: 81,7 % explicado pela UF |
| Histerese? | no diesel, parcial e nacional (~86 % da alta de 2022 devolvida em um ano); do diesel para a comida, **não** (alta +0,08 p.p. por 1 %, queda −0,15 p.p.; p = 0,41) |
| Greve de 2018 | choque de abastecimento de perecíveis (batata +36 %, leite +13,5 %), +1,7 p.p. na alimentação, **não** maior nas UFs remotas; a ANP não mediu o diesel naqueles meses |
| Choque de 2022 | nacional: diesel ~+60 % em todas as UFs (AC 47 %), comida ~+15 %; a UF onde o diesel subiu mais não teve mais inflação |
| **Teste da H1** | janela contínua da ANP (2021-11 a 2026-06, 51 meses); R² do diesel da UF (`t` a `t−3`) sobre o alvo sem sazonalidade: de 7 % (PE) a 30 % (AC), média 17 %, perto do acaso (18 %); remotos 20,9 % × Centro-Sul 17,0 % (IC 90 % da diferença de −12,0 a +14,6 p.p.). **H1 rejeitada** na forma forte (> 50 %) e sem evidência na forma fraca |

**Para responder a H1 de verdade faltariam:** nível de preço da comida por UF, frete por rota (origem → capital) e IPCA para AM e AP.

---

## Notebook 13 — Safras, oferta e a H2 da Proposta

**Responsável:** Luiz · **Figuras:** `fig_13_01` a `fig_13_04` e `fig_13_03b`
**H2 da Proposta:** *"Efeito paradoxo de safra recorde: quando a produção nacional bate recorde, o preço do feijão pode subir por realocação de área."*

| Achado (como está no notebook) | Número |
|---|---|
| Safra local × preço local ≈ 0 é erro de pareamento | painel com a safra da própria UF: \|ρ\| ≤ 0,05; arroz do RS × IPCA do arroz nas capitais: PE −0,16 (`t−2`), RS −0,15 (`t`), PA −0,14, BA −0,14, CE −0,11, RJ −0,10, MG −0,08, SP −0,08 |
| Concentração produtiva | RS 91 % do arroz produzido nas 16 UFs do painel (70 % do país); MG/ES 80 % do café |
| Revisões de safra | inércia (revisão = 0) em mais de 50 % dos meses; picos sazonais em mar/abr e jul/ago |
| Quebra do RS (La Niña, jan → mar/2022) | soja 21,1 → 9,5 milhões t (−54,9 %), milho 5,5 → 3,0 (−46,1 %), arroz irrigado 7,8 → 7,4 (−5,1 %) |
| Volatilidade | grãos estocáveis (arroz, óleo) σ ≈ 3,5 % × olerícolas (batata, tomate) σ ≈ 16 % |
| "Efeito tesoura" (área 2014 → 2025) | soja +57,9 %, milho +44,2 %, feijão −19,6 %, arroz −25,5 %; produção: soja +92 %, milho +80 %, arroz +4 %, feijão −6 %. Spearman área soja × feijão −0,881, soja × arroz −0,832; Mann-Whitney antes × depois de 2019: p = 0,0013 |
| MT fora do alvo | MT = 29,3 % da soja e 38,6 % do milho do Brasil (2023) |

> [!check] Texto revisto em 09/12/2026 (P-02 resolvida)
> O notebook dizia "H2 confirmada categoricamente". As conclusões foram reescritas para coincidir com o vídeo final: **H2 confirmada na área; não melhora a previsão**; o sinal do polo produtor tem o sentido esperado, mas é pequeno. A [[Revisão Crítica das Safras]] (05/11) já tinha mostrado que: (i) em primeiras diferenças, as correlações viram **+0,19** e **+0,17** (a correlação em nível vem da tendência); (ii) o Mann-Whitney supõe amostras independentes, e não identifica ruptura; (iii) a H2 da Proposta fala do **preço** do feijão, que não foi analisado (o feijão nem está entre os itens da fato); (iv) a produção de arroz **cresceu** com menos área. O vídeo final traz a ressalva ("o que se confirmou foi a perda de área de arroz e feijão"), e agora o notebook também. Os números da tabela acima não mudaram.

---

## Notebook 14 — Macro, defasagens (CCF) e síntese multicritério

**Responsável:** Italo · **Figuras:** `fig_14_01` a `fig_14_04` (oficiais), `fig_14_05` e `fig_14_06` (apoio) · **Tabelas:** `outputs/tabelas/lags_otimos.csv` (251 pares), `eda_14_sintese_multicriterio.csv`

| # | Achado | Número |
|---|---|---|
| 1 | O alvo tem **três camadas** | 17,2 % sazonal · 56,0 % ciclo nacional · 26,8 % desvio regional |
| 2 | Na camada nacional, só **dois drivers** passam por todos os controles | IGP-M no mesmo mês r = +0,52 (estável: +0,40 a +0,58 em todos os períodos) e dólar em `t−7` r = +0,35 |
| 3 | O lag do dólar **não é constante** | 7 meses até 2022, 4 meses em 2023-26 |
| 4 | Na camada regional, **nenhum driver local** passa | 0 de 156 células passam no FDR; maior \|r\| = 0,084 (< 1 % da variância) |
| 5 | A mesma dupla domina **nas cinco regiões** | diferenças de segunda ordem: veranico no Nordeste (r = +0,34 em `t−2`), chuva e milho no Sul, seca no Sul com pouco dado |

**O que sobrou das correlações do notebook 09:** GLP (0,68) e diesel (0,46) em 12 meses caem para +0,19 e +0,17 em variação mensal e não passam no FDR; IGP-M se mantém (+0,45 → +0,52); Selic troca de sinal (−0,43 → +0,27) e não passa; dólar some no mesmo mês (−0,04) e reaparece em `t−7` (+0,35).

**Shapley do R² no Brasil:** sazonalidade 24 %, IGP-M e dólar 28 %, clima 5 %, safra 1 %, não explicado 42 %.

**Hipóteses da Proposta:** H1 (diesel em estados remotos) sem apoio; H3 (alta rápida, queda lenta) com **apoio parcial em outro driver** (IGP-M e dólar; não testada na seca); H2 e H4 dependiam de área plantada e de índice de El Niño, ausentes da fato (a H2 foi tratada no 13).

**Limites declarados:** CCF e Granger medem precedência, não causa; o IGP-M inclui preços agrícolas no atacado (é em parte o mesmo fenômeno um elo antes); a comparação clima local × clima da origem pedida no T-031 não pôde ser feita sem o T-022; a anomalia usa a média de toda a amostra (serve para descrever, não para prever).

---

## Síntese da EDA

> **A comida sobe junta no país inteiro, e o que a move está longe de onde ela é consumida.** 56 % da variância é ciclo nacional; na camada regional, o melhor fator local explica 0,7 %; clima e safra só aparecem onde a comida é plantada. (Vídeo final, parte 2, slide 27.)
