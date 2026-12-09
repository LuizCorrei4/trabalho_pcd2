
> Divergências encontradas na revisão de 09/12/2026, ao cruzar os 72 commits, os documentos de `docs/`, os notebooks, os tickets e os PDFs do vídeo final. Cada item diz **o que diverge**, **onde** e **como foi resolvido**.
>
> ✅ **Todos os 12 itens foram resolvidos em 09/12/2026**, numa sessão do grupo em call. Critério geral adotado: **vale o que foi levado ao vídeo final**. Volta para o [[Índice do Projeto]].

**Status:** 🔴 aberto, precisa de contexto do grupo · 🟡 registrado no cofre, falta confirmar · 🟢 resolvido

---

| # | Status | Tema | Resumo |
|---|---|---|---|
| P-01 | 🟢 | Numeração das hipóteses | resolvido em 09/12: H1 a H5 são as oficiais; as da Proposta citadas como "H1 da Proposta" |
| P-02 | 🟢 | Veredito da H2 e revisão das safras | resolvido em 09/12: vale o vídeo ("confirmada na área; não melhora a previsão"); nb 13 reescrito; D-SAF-02 a 06 não feitas |
| P-03 | 🟢 | Revisão de safra em janeiro na modelagem | resolvido em 09/12: fica o que foi para o vídeo (janeiro = 0 na modelagem), registrado como exceção à Decisão 23 |
| P-04 | 🟢 | Plano de modelagem v1 × v2 e numeração de decisões | resolvido em 09/12: versão final = v2 (a do vídeo); numeração oficial = cofre (1 a 54) |
| P-05 | 🟢 | Tickets desatualizados | resolvido em 09/12: status de todos os tickets e do README atualizados |
| P-06 | 🟢 | Correção do INMET e dados locais | resolvido em 09/12: fato do vídeo gerada após a correção de 28/10 (segundo o grupo); cópia local de 03/09 conferida e limpa; hashes registrados |
| P-07 | 🟢 | Célula vazia no notebook 08 | resolvido em 09/12: célula de rascunho removida |
| P-08 | 🟢 | Datas das apresentações e autoria da modelagem | encerrado em 09/12: o grupo decidiu não registrar datas, feedback nem autoria |
| P-09 | 🟢 | Arquivos fora do Git em `temp/` | encerrado em 09/12: PDFs do vídeo e notas de estudo ficam em `temp/`, fora do Git |
| P-10 | 🟢 | ANP "sem script de download" | resolvido: texto corrigido nas notas de dados |
| P-11 | 🟢 | Pequenas divergências | resolvido em 09/12: título do docs/README e R² 0,03 → 0,08 no plano v2 corrigidos; link do nb 12 corrigido |
| P-12 | 🟢 | Coletor do IPCA e trimestre incompleto | encerrado em 09/12: registrado como limitação conhecida (usar --force) |

---

## P-01 — Numeração das hipóteses 🟢

- **Proposta** (`docs/planejamento/Proposta.md`, Fase 5): H1 diesel explica > 50 % da variância em estados remotos · H2 paradoxo da safra recorde (realocação de área → preço do feijão) · H3 histerese (alta rápida, queda lenta) · H4 El Niño inverte a correlação tomate × chuva no Sudeste.
- **Este cofre** ([[Decisões e Justificativas do Projeto]], seção 2): H1 Clima · H2 Produção agrícola · H3 Logística · H4 Macroeconomia · H5 Efeito regional.
- **Notebooks 12, 13 e 14** e o plano da EDA usam a numeração da Proposta ("H1" = diesel). O notebook 19, o roteiro da 3ª apresentação e o vídeo final usam a do cofre e citam a da Proposta entre parênteses ("H3 Logística (e H1 da Proposta)").
- **Resolução (09/12/2026, decisão do grupo em call):** as hipóteses da Proposta foram feitas no início e **não guiaram o projeto**. As oficiais são as **H1 a H5** deste cofre, que existem aqui desde 20/08/2026 (commit `5f877bb`).
- **O que foi alterado:**
    - [[Decisões e Justificativas do Projeto]], seção 2: renomeada para "Hipóteses do projeto", com o aviso de que H1 a H5 são as oficiais;
    - `docs/planejamento/Proposta.md`: aviso no início e na Fase 5 de que as H1 a H4 dali não guiaram o projeto, com a correspondência;
    - `notebooks/12` e `13`: títulos trocados para "H1 da Proposta = H3 Logística" e "H2 da Proposta = H2 Produção agrícola", com uma nota explicando a numeração (só markdown, sem reexecução). No 12, corrigido também o link quebrado para a Proposta (item de P-11).

## P-02 — Veredito da H2 e revisão das safras 🟢

- `notebooks/13_eda_safras_oferta.ipynb` (último commit 28/10): "Os dados históricos do LSPA **confirmam categoricamente** a Hipótese H2"; "transmissão" e "lags de 1 a 3 meses identificados".
- `docs/analises/safras_oferta/02` a `04` (05/11): em primeiras diferenças as correlações viram +0,19 e +0,17; o Mann-Whitney não identifica ruptura; o preço do feijão não foi analisado; conclusões devem ser rebaixadas para associação exploratória. Seis decisões D-SAF-01 a D-SAF-06 ficaram como "Proposta, a definir".
- **Vídeo final, parte 4:** "H2 Produção agrícola: **confirmada na área**; não melhora a previsão". A parte 2 traz a ressalva de que "o que se confirmou foi a perda de área".
- **Resolução (09/12/2026, decisão do grupo em call):** **o vídeo final é a fonte oficial.**
    - Veredito da H2: **confirmada na área; não melhora a previsão**, com a ressalva do vídeo (a H2 da Proposta falava do preço do feijão; o que se confirmou foi a perda de área).
    - `notebooks/13_eda_safras_oferta.ipynb`: conclusões das seções 0, 3, 4 e 5 reescritas para coincidir com o vídeo (só células markdown; números, código e figuras inalterados). Saíram "confirmam categoricamente", "Confirmada!", "transmitido", "lags identificados" e o mecanismo da CBOT apresentado como fato.
    - D-SAF-01: feita (a reescrita acima). D-SAF-02 a 06: **não feitas**; não entram no vídeo e ficam como trabalho futuro. Status atualizado na [[Revisão Crítica das Safras]] e em `docs/analises/safras_oferta/04_plano_decisoes_safras_oferta.md`.
    - Notas alteradas: [[Decisões e Justificativas do Projeto]] (seção 13), [[Achados da EDA por Notebook]], [[Plano e Organização da EDA]], [[Alternativas Descartadas]].

## P-03 — Revisão de safra em janeiro na modelagem 🟢

- **Decisão 23** ([[Passo a Passo das Decisões]]) e a D-SAF-03: a revisão de janeiro **continua vazia**; "zero diria 'a estimativa não mudou', que é outra afirmação".
- `src/modelagem/base_alimentacao.py`, função `_safra_nacional`: `r.clip(-50, 50).fillna(0)`, com o comentário "janeiro não tem mês anterior e vira 0 ('sem notícia')". O mesmo `clip` transforma os 6 infinitos encontrados pela auditoria em ±50.
- O efeito no resultado tende a ser pequeno (a safra contribui +0,001 p.p. na ablação), mas é uma regra diferente da registrada.
- **Resolução (09/12/2026, decisão do grupo em call):** **fica o que foi feito por último e levado ao vídeo final.** O código não muda e os notebooks 15 a 19 não são reexecutados.
    - Justificativa registrada: a Decisão 23 vale para a **tabela fato**; a base de modelagem é um artefato separado (Decisão 54), recalcula a revisão a partir do total nacional e precisa de número em toda linha (Ridge e Random Forest não aceitam vazio). O docstring do código já declarava a escolha ("vira 0, sem notícia"). O efeito é desprezível: bloco safra +0,001 p.p.
    - Notas alteradas: [[Passo a Passo das Decisões]] (Decisão 23, com a exceção) e [[Decisões e Justificativas do Projeto]] (seção 11, callout de exceções).

## P-04 — Plano v1 × v2 e numeração das decisões 🟢

- `docs/planejamento/plano_modelagem_ipca.md` (v1, 01/12) continua com status "proposta; três decisões do grupo em aberto", e sua decisão D26 é "alvo = IPCA geral". O v2 (03/12) foi o executado e apresentado.
- Existem **três sequências de decisões:** este cofre (1 a 34, agora 35 a 54), `linha_do_tempo_decisoes.md` (D1 a D25) e o plano v1 (D26 a D33). A correspondência v1 → cofre está em [[Planos de Modelagem]], seção 4.
- **Resolução (09/12/2026, decisão do grupo em call):**
    - **A versão final da modelagem é a que foi levada ao vídeo final: o v2.** `docs/planejamento/plano_modelagem_ipca.md` recebeu no topo o status "substituído pelo plano v2" e um aviso; o resto fica como registro histórico.
    - **A numeração oficial das decisões é a deste cofre (1 a 54).** `linha_do_tempo_decisoes.md` (D1 a D25) e o plano v1 (D26 a D33) receberam uma nota dizendo que a numeração deles é local.
    - Nota alterada: [[Planos de Modelagem]].

## P-05 — Tickets desatualizados 🟢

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
- **Origem:** todos os tickets vieram de um único commit, `8b36003` (13/08/2026, Arthur Fillietaz, "Tickets"): o backlog inicial, escrito quando o alvo era o DIEESE e a entrega seria relatório + apresentação.
- **Resolução (09/12/2026, decisão do grupo em call):** atualizar o status de cada ticket, com uma linha "Atualização de status (09/12/2026)" dizendo onde foi feito ou por que não.
    - ✅ Feito: T-001, T-014, T-017, T-020, T-021, T-024, T-031, T-051 (= vídeo final), além dos que já estavam (T-002, T-012, T-013, T-015, T-030).
    - ✅ Feito de outra forma: T-023 (lags na base de modelagem), T-025 (qualidade nos notebooks 08 e 09), T-041 (plano v2), T-042 (permutação no lugar de SHAP).
    - 🔁 Fora do escopo final: T-010 e T-011 (DIEESE, o alvo virou o IPCA) e T-016 (CONAB). 🔁 Repriorizados: T-022 (clima ponderado, próximo passo do vídeo) e T-040 (clusters). 🔁 Substituído pelo vídeo final: T-050 (não houve relatório escrito).
    - Resumo: **17 de 23 feitos** (13 como planejado, 4 de outra forma); os 6 restantes saíram do escopo por mudança de rumo do projeto, cada um com o motivo no ticket. Os rótulos 🔁 foram escolhidos pelo grupo no lugar de ❌ para não sugerir falha.
    - `tickets/README.md`: link para `PLANO.md` trocado pela Proposta, nome da fato corrigido, aviso de atualização e coluna *Status* no board.

## P-06 — Correção do INMET e dados locais 🟢

- Commit `dae808f` (28/10, Arthur Fillietaz, mensagem **"ababa"**): além do notebook 11, mudou `src/coleta/inmet/agrega_dia.py`. O `2026.zip` do INMET passou a trazer dois CSVs por estação (o de agosto e o de setembro), e cada dia entrava duas vezes: **chuva, dias secos e veranicos dobravam sem erro**. O coletor agora mantém só o dia do arquivo mais recente. A mudança só está documentada no notebook 11.
- Os dados não estão no Git. A cópia local deste computador é de 03/09; o notebook 11 usa a coleta de 08/10; a modelagem usa blocos do IPCA até 2026-08 (coleta de outubro).
- **Risco:** se alguém gerou a fato com o `2026.zip` duplicado antes de 28/10 e não a regerou, as colunas `clima_*` de 2026-01 a 2026-06 podem estar dobradas nos notebooks seguintes.
- **Resolução (09/12/2026, decisão do grupo em call):**
    - **Fato usada no vídeo:** segundo o grupo, foi gerada nas últimas semanas antes do vídeo final (fim de novembro / início de dezembro), portanto **depois** da correção de 28/10, com o coletor já corrigido. Sem impacto nos resultados. (Registro baseado na memória do grupo; o arquivo em si não está versionado.)
    - **Cópia deste computador, conferida em 09/12:** `data/raw/inmet/2026.zip` (03/09) tem **1 arquivo por estação** (639 estações, todos `01-01-2026_A_31-08-2026`, nenhuma duplicada); a fato gerada dele está limpa. O erro só atinge quem baixou o zip depois que o INMET acrescentou o arquivo de setembro **e** gerou a fato antes de 28/10.
    - **Efeito máximo, se alguma fato antiga tivesse sido usada:** pequeno (bloco clima +0,004 p.p. na ablação).
    - **Como conferir uma fato nova:** o notebook 11 tem a checagem de dias duplicados por estação; o coletor (`src/coleta/inmet/agrega_dia.py`) já descarta a cópia mais antiga.

> [!info] Impressões digitais (SHA-256) da cópia local de referência — coleta de 03/09/2026
> Servem para comparar cópias **da mesma coleta**. A fato do vídeo foi gerada com coleta posterior (mais meses de IPCA e clima), então o hash dela será diferente; se alguém a tiver, vale registrar o hash dela aqui também.
>
> | Arquivo | Data | SHA-256 |
> |---|---|---|
> | `data/processed/fato_alimentos_combustiveis_uf_mes.parquet` | 03/09/2026 | `4d53d74f1a565424bb9d4f10d4f78f61af703c1d5e08510a0c91f93289847f0b` |
> | `data/processed/fato_alimentos_uf_mes.parquet` | 03/09/2026 | `168910b2350bb0aeddbceff9ac9a090ea6523d8e0abf7565a65d0c0b3471d580` |
> | `data/raw/inmet/2026.zip` | 03/09/2026 | `b6ca3389d49c69563390c8725bea5167cc9ca7ade1b8d166e053e94446d6be2f` |
> | fato usada no vídeo final | fim nov./início dez. | *a registrar por quem a gerou* |

## P-07 — Célula vazia no notebook 08 🟢

- Commit `496e719` (15/10, Italo, "tematica italo") acrescentou ao notebook 08 uma célula markdown com o texto "fluxo" e um bloco mermaid vazio.
- **Resolução (09/12/2026, decisão do grupo em call):** era rascunho; a célula foi **removida** do notebook 08 (só markdown, nada reexecutado).

## P-08 — Datas das apresentações e autoria da modelagem 🟢

- O repositório não diz em que dias aconteceram a apresentação da proposta, a 1ª (dados), a 2ª (EDA) e a 3ª (modelagem), nem a entrega do vídeo.
- A 2ª apresentação não tem roteiro nem slides no repositório; a crítica do professor ("todo número precisa dizer de onde veio") só aparece citada no roteiro da 3ª.
- A modelagem inteira entrou num commit de Arthur Araujo; o plano v2 sugere uma divisão por pessoa, mas não registra quem fez o quê.
- **Resolução (09/12/2026, decisão do grupo em call):** **não serão registrados** datas das apresentações, feedback do professor nem autoria por parte da modelagem. O cofre usa as datas dos commits como referência e trata a modelagem como trabalho do grupo.

## P-09 — Arquivos fora do Git em `temp/` 🟢

- `temp/` está no `.gitignore`. Lá estão os **4 PDFs do vídeo final** e notas de estudo locais: `explicacao_hipotese_h2/`, `explicacao_h2_tesoura_representatividade/`, `explicacao_polos_e_ponderacao/`, `retomada_estudo_safras_oferta.md`, `investigacao_cobertura_safra_mt.md` e três notas sobre o diagnóstico do IPCA (`01_` a `03_`). A pasta `conclusoes_decisoes_eda_13/` está vazia.
- O commit de 09/12 removeu do Git dois arquivos que estavam em `temp/`.
- **Resolução (09/12/2026, decisão do grupo em call):** os 4 PDFs do vídeo final e as notas de estudo **ficam em `temp/`, fora do Git**. O conteúdo relevante das notas já está em `docs/analises/` e neste cofre.
- ⚠️ **Atenção:** o vídeo final é a fonte oficial usada para resolver P-01 a P-04. Os PDFs (`temp/video_final/`) existem só nas máquinas locais; quem precisar conferir uma decisão deve pedir a cópia a quem a tiver.

## P-10 — ANP "sem script de download" 🟢

- As notas de dados diziam que a ANP é a única fonte sem script de download. Desde 03/09 (`9c6776b`), `obter_combustivel_raw()` em `src/coleta/combustiveis/coletor.py` **restaura** o `combustivel.csv` do commit `b764ffb` (27/08, Italo) ou o baixa do próprio GitHub do grupo. Não há download da ANP: o CSV continua fixo e não se atualiza (o plano v1 previa trocar pela série semanal oficial).
- **Resolução:** texto corrigido nas notas de datasets ([[Resumo]], [[Integração das Bases]], [[Passo a Passo das Decisões]]). Nenhuma decisão do grupo foi necessária.

## P-11 — Pequenas divergências 🟢

- **R² temporal do Random Forest no teste do split:** 0,11 (plano v1, IPCA geral), 0,03 (plano v2, seção 6) e **0,08** (plano v2, seção 0; notebook 16; roteiro; vídeo). O cofre usa 0,08, que é o número do notebook. **Corrigido em 09/12:** o 0,03 da seção 6 do plano v2 virou 0,08 (o 0,11 do v1 fica, pois é outro alvo).
- **Título:** `docs/README.md` chama o projeto de "Crises Climáticas e Alimentares no Cenário Brasileiro"; todos os outros arquivos usam "O que realmente move o preço da comida no Brasil?". **Corrigido em 09/12:** `docs/README.md` passou a usar o título oficial.
- ~~**Links quebrados:** o notebook 12 aponta para `../docs/Proposta.md`~~ corrigido em 09/12 junto com o P-01.

## P-12 — Coletor do IPCA e trimestre incompleto 🟢

- O plano v1 registra que, sem `--force`, setembro/2026 "some em silêncio": o bloco `202607-202609` foi baixado em 08/10 só com julho e agosto, e as políticas `skip`, `update` e `backup` reaproveitam o arquivo. O código de `src/coleta/sidra_ipca/coletor.py` não mudou.
- **Resolução (09/12/2026, decisão do grupo em call):** **limitação conhecida**, sem mudar o código. `src/coleta/README.md` ganhou um aviso: para trimestres em curso, rodar `python -m src.coleta.runner --fonte ipca --force`. Também registrado em [[Decisões e Justificativas do Projeto]].
