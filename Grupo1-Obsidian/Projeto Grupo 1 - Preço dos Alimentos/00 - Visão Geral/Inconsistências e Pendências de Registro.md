
> Divergências encontradas na revisão de 09/12/2026, ao cruzar os 72 commits, os documentos de `docs/`, os notebooks, os tickets e os PDFs do vídeo final. Cada item diz **o que diverge**, **onde** e **o que falta para resolver**. Ao resolver, mudar o status e anotar a decisão. Volta para o [[Índice do Projeto]].

**Status:** 🔴 aberto, precisa de contexto do grupo · 🟡 registrado no cofre, falta confirmar · 🟢 resolvido

---

| # | Status | Tema | Resumo |
|---|---|---|---|
| P-01 | 🟡 | Numeração das hipóteses | Proposta usa H1 a H4; este cofre usa H1 a H5; os notebooks 12 a 14 usam a da Proposta |
| P-02 | 🔴 | Veredito da H2 e revisão das safras | notebook 13 diz "confirmada categoricamente"; o estudo de 05/11 diz que não; D-SAF-01 a 06 sem status |
| P-03 | 🔴 | Revisão de safra em janeiro na modelagem | a base de modelagem transforma o vazio de janeiro em 0, contra a Decisão 23 |
| P-04 | 🟡 | Plano de modelagem v1 × v2 e numeração de decisões | v1 segue como "proposta" com D26 = IPCA geral; três sequências de numeração |
| P-05 | 🔴 | Tickets desatualizados | só o T-030 foi atualizado; vários feitos ou abandonados seguem "A fazer" |
| P-06 | 🔴 | Correção do INMET e dados locais não versionados | commit "ababa" corrigiu dias duplicados; não se sabe se a fato foi regerada |
| P-07 | 🔴 | Célula vazia no notebook 08 | commit de 15/10 acrescentou uma célula "fluxo" com mermaid vazio |
| P-08 | 🔴 | Datas das apresentações e autoria da modelagem | datas da 1ª, 2ª e 3ª apresentações e material da 2ª ausentes; divisão das tarefas da modelagem não registrada |
| P-09 | 🔴 | Arquivos fora do Git em `temp/` | PDFs do vídeo final e notas de estudo locais não versionados |
| P-10 | 🟡 | ANP "sem script de download" | existe recuperação automática do CSV, mas não download da ANP |
| P-11 | 🟡 | Pequenas divergências numéricas e de título | R² temporal do Random Forest (0,11 / 0,03 / 0,08); título do projeto em `docs/README.md` |
| P-12 | 🟡 | Coletor do IPCA reaproveita trimestre incompleto | pendência do plano v1, sem correção no código |

---

## P-01 — Numeração das hipóteses 🟡

- **Proposta** (`docs/planejamento/Proposta.md`, Fase 5): H1 diesel explica > 50 % da variância em estados remotos · H2 paradoxo da safra recorde (realocação de área → preço do feijão) · H3 histerese (alta rápida, queda lenta) · H4 El Niño inverte a correlação tomate × chuva no Sudeste.
- **Este cofre** ([[Decisões e Justificativas do Projeto]], seção 2): H1 Clima · H2 Produção agrícola · H3 Logística · H4 Macroeconomia · H5 Efeito regional.
- **Notebooks 12, 13 e 14** e o plano da EDA usam a numeração da Proposta ("H1" = diesel). O notebook 19, o roteiro da 3ª apresentação e o vídeo final usam a do cofre e citam a da Proposta entre parênteses ("H3 Logística (e H1 da Proposta)").
- **No cofre:** adotada a numeração H1 a H5 como principal, com a tabela de correspondência na seção 2 da nota de decisões.
- **Falta:** o grupo confirmar que H1 a H5 é a numeração oficial do relatório.

## P-02 — Veredito da H2 e revisão das safras 🔴

- `notebooks/13_eda_safras_oferta.ipynb` (último commit 28/10): "Os dados históricos do LSPA **confirmam categoricamente** a Hipótese H2"; "transmissão" e "lags de 1 a 3 meses identificados".
- `docs/analises/safras_oferta/02` a `04` (05/11): em primeiras diferenças as correlações viram +0,19 e +0,17; o Mann-Whitney não identifica ruptura; o preço do feijão não foi analisado; conclusões devem ser rebaixadas para associação exploratória. Seis decisões D-SAF-01 a D-SAF-06 ficaram como "Proposta, a definir".
- **Vídeo final, parte 4:** "H2 Produção agrícola: **confirmada na área**; não melhora a previsão". A parte 2 traz a ressalva de que "o que se confirmou foi a perda de área".
- **Falta:** saber se as D-SAF foram executadas, adiadas ou abandonadas; se o notebook 13 deve ser revisto; e qual veredito da H2 vale no registro final. **No cofre** ficou: "tendência de área confirmada (descritiva, sensível à tendência); mecanismo e preço não testados; sem ganho de previsão".

## P-03 — Revisão de safra em janeiro na modelagem 🔴

- **Decisão 23** ([[Passo a Passo das Decisões]]) e a D-SAF-03: a revisão de janeiro **continua vazia**; "zero diria 'a estimativa não mudou', que é outra afirmação".
- `src/modelagem/base_alimentacao.py`, função `_safra_nacional`: `r.clip(-50, 50).fillna(0)`, com o comentário "janeiro não tem mês anterior e vira 0 ('sem notícia')". O mesmo `clip` transforma os 6 infinitos encontrados pela auditoria em ±50.
- O efeito no resultado tende a ser pequeno (a safra contribui +0,001 p.p. na ablação), mas é uma regra diferente da registrada.
- **Falta:** confirmar se foi escolha consciente da modelagem (e então registrá-la como exceção, com justificativa) ou se deve ser corrigida.

## P-04 — Plano v1 × v2 e numeração das decisões 🟡

- `docs/planejamento/plano_modelagem_ipca.md` (v1, 01/12) continua com status "proposta; três decisões do grupo em aberto", e sua decisão D26 é "alvo = IPCA geral". O v2 (03/12) foi o executado e apresentado.
- Existem **três sequências de decisões:** este cofre (1 a 34, agora 35 a 54), `linha_do_tempo_decisoes.md` (D1 a D25) e o plano v1 (D26 a D33). A correspondência v1 → cofre está em [[Planos de Modelagem]], seção 4.
- **Falta:** confirmar que o grupo decidiu pelo v2 (e quando), e se o v1 deve receber um aviso de "substituído pelo v2".

## P-05 — Tickets desatualizados 🔴

| Ticket | Status no arquivo | Situação real |
|---|---|---|
| T-001 estrutura, T-020 padronização, T-021 clima UF × mês, T-024 junção | 🔲 A fazer | feitos (tabela fato de 03/09) |
| T-014 INMET | 🔄 Em andamento | feito, com correção em 28/10 |
| T-017 IPCA subitem | 🔲 A fazer | feito (17 itens na fato) |
| T-010, T-011 DIEESE | 🔲 A fazer | **abandonados** (troca para o IPCA) |
| T-016 CONAB | 🔲 A fazer | **descartado** |
| T-031 correlação e CCF | 🔲 A fazer | feito no notebook 14 |
| T-041 supervisionado, T-042 SHAP | 🔲 A fazer | feitos com outro desenho (notebooks 15 a 19; permutação no lugar de SHAP) |
| T-022 clima ponderado, T-023 lags | 🔲 A fazer | T-022 não feito; lags feitos dentro de `src/modelagem/` |
| T-025 qualidade, T-040 clusters, T-050 relatório, T-051 apresentação | 🔲 A fazer | sem registro |

- `tickets/README.md` ainda aponta para `PLANO.md`, que não existe, e a junção ainda se chama `fato_cesta_uf_mes`.
- **Falta:** decidir se os tickets serão atualizados (o cofre já registra a situação real).

## P-06 — Correção do INMET e dados locais 🔴

- Commit `dae808f` (28/10, Arthur Fillietaz, mensagem **"ababa"**): além do notebook 11, mudou `src/coleta/inmet/agrega_dia.py`. O `2026.zip` do INMET passou a trazer dois CSVs por estação (o de agosto e o de setembro), e cada dia entrava duas vezes: **chuva, dias secos e veranicos dobravam sem erro**. O coletor agora mantém só o dia do arquivo mais recente. A mudança só está documentada no notebook 11.
- Os dados não estão no Git. A cópia local deste computador é de 03/09; o notebook 11 usa a coleta de 08/10; a modelagem usa blocos do IPCA até 2026-08 (coleta de outubro).
- **Risco:** se alguém gerou a fato com o `2026.zip` duplicado antes de 28/10 e não a regerou, as colunas `clima_*` de 2026-01 a 2026-06 podem estar dobradas nos notebooks seguintes.
- **Falta:** saber de quem é a tabela fato "oficial" usada nos notebooks 12 a 19, e se ela foi regerada depois de 28/10.

## P-07 — Célula vazia no notebook 08 🔴

- Commit `496e719` (15/10, Italo, "tematica italo") acrescentou ao notebook 08 uma célula markdown com o texto "fluxo" e um bloco mermaid vazio.
- **Falta:** confirmar se era um rascunho a remover ou um diagrama a completar.

## P-08 — Datas das apresentações e autoria da modelagem 🔴

- O repositório não diz em que dias aconteceram a apresentação da proposta, a 1ª (dados), a 2ª (EDA) e a 3ª (modelagem), nem a entrega do vídeo.
- A 2ª apresentação não tem roteiro nem slides no repositório; a crítica do professor ("todo número precisa dizer de onde veio") só aparece citada no roteiro da 3ª.
- A modelagem inteira entrou num commit de Arthur Araujo; o plano v2 sugere uma divisão por pessoa, mas não registra quem fez o quê.
- **Falta:** as datas, o feedback recebido em cada apresentação e a divisão real do trabalho na modelagem.

## P-09 — Arquivos fora do Git em `temp/` 🔴

- `temp/` está no `.gitignore`. Lá estão os **4 PDFs do vídeo final** e notas de estudo locais: `explicacao_hipotese_h2/`, `explicacao_h2_tesoura_representatividade/`, `explicacao_polos_e_ponderacao/`, `retomada_estudo_safras_oferta.md`, `investigacao_cobertura_safra_mt.md` e três notas sobre o diagnóstico do IPCA (`01_` a `03_`). A pasta `conclusoes_decisoes_eda_13/` está vazia.
- O commit de 09/12 removeu do Git dois arquivos que estavam em `temp/`.
- **Falta:** decidir se os PDFs finais devem ir para `docs/apresentacao/` (versionados) e se alguma nota de `temp/` deve entrar no cofre.

## P-10 — ANP "sem script de download" 🟡

- As notas de dados diziam que a ANP é a única fonte sem script de download. Desde 03/09 (`9c6776b`), `obter_combustivel_raw()` em `src/coleta/combustiveis/coletor.py` **restaura** o `combustivel.csv` do commit `b764ffb` (27/08, Italo) ou o baixa do próprio GitHub do grupo. Não há download da ANP: o CSV continua fixo e não se atualiza (o plano v1 previa trocar pela série semanal oficial).
- **No cofre:** texto corrigido nas notas de datasets.

## P-11 — Pequenas divergências 🟡

- **R² temporal do Random Forest no teste do split:** 0,11 (plano v1, IPCA geral), 0,03 (plano v2, seção 6) e **0,08** (plano v2, seção 0; notebook 16; roteiro; vídeo). O cofre usa 0,08, que é o número do notebook.
- **Título:** `docs/README.md` chama o projeto de "Crises Climáticas e Alimentares no Cenário Brasileiro"; todos os outros arquivos usam "O que realmente move o preço da comida no Brasil?".
- **Links quebrados:** o notebook 12 aponta para `../docs/Proposta.md` (o arquivo foi movido para `docs/planejamento/` em 01/10).

## P-12 — Coletor do IPCA e trimestre incompleto 🟡

- O plano v1 registra que, sem `--force`, setembro/2026 "some em silêncio": o bloco `202607-202609` foi baixado em 08/10 só com julho e agosto, e as políticas `skip`, `update` e `backup` reaproveitam o arquivo. O código de `src/coleta/sidra_ipca/coletor.py` não mudou.
- **No cofre:** registrado como pendência técnica em [[Decisões e Justificativas do Projeto]].
