
> Cronologia reconstruída a partir do histórico do Git (72 commits, de 06/08 a 09/12/2026) e das datas escritas nos próprios documentos. Volta para o [[Índice do Projeto]].
> A linha do tempo **das decisões** até 17/09 também existe em `docs/planejamento/linha_do_tempo_decisoes.md` (numeração D1 a D25, diferente da numeração 1 a 34 deste cofre; ver [[Inconsistências e Pendências de Registro]]).

**Quem é quem nos commits:** `LuizCorrei4` e `Luiz G C dos Santos` = Luiz · `Arthur` = Arthur Araujo · `Arthurfillie` = Arthur Fillietaz · `anapbatista` e `Ana Paula de Abreu Batista` = Ana · `Italo Carlos` = Italo.

> [!warning] Datas das apresentações
> O repositório não registra em que dia aconteceram a 1ª, a 2ª e a 3ª apresentações. As datas abaixo são as dos **commits** do material; o grupo decidiu não registrar as datas reais (P-08, 09/12/2026).

---

## Etapa 1 — Planejamento e coleta (agosto)

| Data | Quem | O que entrou no repositório |
|---|---|---|
| 06/08 | Luiz | estrutura inicial do repositório (`.gitignore`, `README`, `requirements`); slides e perguntas da apresentação da proposta (`docs/slide_apresentacao.md`, `docs/possiveis_perguntas.md`) |
| 06/08 | Italo | primeiros dados (depois removidos do Git) |
| 13/08 | Arthur Fillietaz | **backlog de tickets** T-001 a T-051; commit "T-017 e T-014: exploração IPCA por subitem e dados CONAB" |
| 13/08 | Italo | coletores LSPA e BCB (T-012, T-013); elementos alimentícios da cesta básica; link do Notion |
| 13/08 | Luiz | scripts de extração do IPCA (SIDRA) |
| 13/08 | Arthur Araujo | coleta das suas fontes |
| 20/08 | Luiz | série histórica do IPCA de alimentos via SIDRA (PR #2) |
| 20/08 | Ana | **criação deste cofre do Obsidian** (PR #1) |
| 20/08 | Arthur Fillietaz | exploração e plano de junção |
| 27/08 | Arthur Fillietaz | **correção do sinal de menos do SIDRA** (tratamento dos marcadores textuais; ver Decisão 8); união das bases |
| 27/08 | Luiz | orquestrador central de coletas; limites temporais das tabelas 2938 e 7060 do IPCA |
| 27/08 | Italo | dados de combustíveis da ANP (o `combustivel.csv` desse commit é até hoje a fonte da ANP) |
| 27/08 | Ana | datasets selecionados e justificados (Obsidian) |

## Etapa 1 — Junção e 1ª apresentação (setembro)

| Data | Quem | O que entrou no repositório |
|---|---|---|
| 03/09 | Luiz | merge da `feat/unified_runner` (PR #3): coletor da ANP integrado, tratamento de ponta a ponta, documentação em camadas e guia do desenvolvedor; recuperação automática do `combustivel.csv`; auditoria da safra de MT |
| 03/09 | Arthur Fillietaz | roteiros da 1ª apresentação (completo, 30 slides, e simplificado, 15 slides) |
| 03/09 | Ana | atualização do Obsidian |
| 17/09 | Arthur Fillietaz | `notebooks/08_decisoes_e_resultado_da_juncao.ipynb` (as 34 decisões, executáveis); `docs/apresentacao.pdf`; linha do tempo das decisões |

## Etapa 2 — Análise exploratória (outubro e novembro)

| Data | Quem | O que entrou no repositório |
|---|---|---|
| 01/10 | Arthur Araujo | **notebook 09** (EDA geral, 23 figuras `eda_*.png`) |
| 01/10 | Luiz | plano de execução da EDA, esqueletos dos notebooks 10 a 14 e `src/analise/eda_utils.py` |
| 01/10 | Ana | última atualização do Obsidian antes desta |
| 08/10 | Ana | **notebook 10** (subitens e Lei de Engel) |
| 15/10 | Italo | **notebook 14** (macro, defasagens e síntese); célula vazia no notebook 08 (ver P-07) |
| 15/10 | Arthur Araujo | **notebook 12** (combustíveis e H1 da Proposta) |
| 28/10 | Luiz | **notebook 13** (safras e H2) |
| 28/10 | Arthur Fillietaz | **notebook 11** (clima e secas) e correção no coletor do INMET (dias duplicados no `2026.zip`; commit "ababa", ver P-06) |
| 05/11 | Luiz | estudos de safras: interpretação crítica, auditoria e plano de decisões (datados de 05/11, commitados em 12/11) |
| 06/11 | Ana | notebook 10 revisado |
| 12/11 | Luiz | reorganização de `docs/analises/` em três temas; revisão metodológica da análise de MT |

## Etapa 3 — Modelagem e entrega (dezembro)

| Data | Quem | O que entrou no repositório |
|---|---|---|
| 01/12 (doc) · 03/12 (commit) | Arthur Fillietaz | **plano de modelagem v1** (alvo IPCA geral) e diagnóstico de previsibilidade |
| 03/12 | Arthur Araujo | **plano de modelagem v2** (alvo alimentação), **notebooks 15 a 19**, `src/modelagem/`, testes de vazamento, 14 figuras, tabelas de resultados e **roteiro da 3ª apresentação** |
| 09/12 | Luiz | limpeza de arquivos de `temp/` |
| 09/12 | — | PDFs do **vídeo final** (4 partes) em `temp/video_final/` (pasta fora do Git) |

---

## Marcos

```mermaid
flowchart LR
    A["06/08<br/>proposta"] --> B["13/08<br/>backlog de tickets"]
    B --> C["20/08<br/>alvo = IPCA/SIDRA<br/>grão UF × mês"]
    C --> D["27/08<br/>bug do sinal de menos<br/>corrigido"]
    D --> E["03/09<br/>tabela fato<br/>2.088 × 108"]
    E --> F["17/09<br/>notebook 08"]
    F --> G["01/10<br/>EDA geral (09)"]
    G --> H["15/10 a 28/10<br/>frentes 10 a 14"]
    H --> I["05/11<br/>revisão crítica<br/>das safras"]
    I --> J["01/12<br/>plano v1<br/>(IPCA geral)"]
    J --> K["03/12<br/>plano v2 executado<br/>(15 a 19)"]
    K --> L["09/12<br/>vídeo final"]
```
