
> **Projeto:** O que realmente move o preço da comida no Brasil?
> **Disciplina:** SSC0957 — Prática em Ciência de Dados II (Prof. Alexandre Delbem — ICMC/USP)
> **Equipe:** Ana Paula · Arthur Araujo · Arthur Fillietaz · Italo · Luiz Gabriel
> **Última atualização do Obsidian:** 09/12/2026 (cobre os commits de 06/08 a 09/12/2026)

Porta de entrada do cofre. Cada nota abaixo resume uma etapa e aponta para o arquivo do repositório que é a fonte do número.

> [!info] Estado em 09/12/2026
> **Concluído:** planejamento, coleta das 6 fontes, junção (tabela fato 2.088 × 108), EDA (notebooks 09 a 14), modelagem (notebooks 15 a 19), roteiro da 3ª apresentação e os PDFs do vídeo final (4 partes).
> **Próximo passo principal:** clima ponderado pela produção (T-022). As inconsistências de registro (P-01 a P-12) e os tickets foram resolvidos em 09/12/2026: [[Inconsistências e Pendências de Registro]].

---

## Mapa das notas

| Pasta | Nota | O que responde |
|---|---|---|
| 00 - Visão Geral | [[Decisões e Justificativas do Projeto]] | as decisões gerais, as hipóteses e seus vereditos, métricas, resultados e limites |
| | [[Linha do Tempo do Projeto]] | o que foi feito, quando e por quem (a partir do histórico do Git) |
| | [[Inconsistências e Pendências de Registro]] | divergências entre arquivos e commits e como o grupo resolveu cada uma (todas 🟢 em 09/12) |
| 01 - Datasets | [[Resumo]] | a avaliação de cada uma das fontes |
| | [[Passo a Passo das Decisões]] | as decisões 1 a 34, da coleta à tabela fato |
| | [[Integração das Bases]] | detalhes técnicos da junção UF × mês |
| | [[Alternativas Descartadas]] | tudo o que foi avaliado e não usado (dados, EDA e modelagem) |
| 02 - Análise Exploratória | [[Plano e Organização da EDA]] | como a EDA foi dividida, decisões 35 a 41 |
| | [[Achados da EDA por Notebook]] | os números e as conclusões dos notebooks 09 a 14 |
| | [[Revisão Crítica das Safras]] | a auditoria de novembro sobre o notebook 13 e a hipótese H2 |
| 03 - Modelagem | [[Planos de Modelagem]] | plano v1 (IPCA geral) × plano v2 (alimentação), decisões 42 a 54 |
| | [[Resultados da Modelagem]] | os números dos notebooks 15 a 19 |
| 04 - Apresentações e Entregas | [[Apresentações e Entregas]] | os roteiros, o material de defesa e o vídeo final |

---

## O projeto em uma página

```
PLANEJAR        COLETAR + JUNTAR           EXPLORAR (EDA)            MODELAR                    ENTREGAR
ago/2026        ago-set/2026               out-nov/2026              dez/2026                   dez/2026
tema, alvo,     6 fontes -> tabela fato    09 geral + 5 frentes      origem móvel, régua,       3ª apresentação
hipóteses       2.088 linhas x 108 col.    (10 a 14) + revisão       escada de modelos,         vídeo final
                (notebooks 06 a 08)        das safras                ablação (15 a 19)          (4 partes)
```

**A resposta, em uma frase:** a comida sobe junta no país inteiro, puxada pela própria inércia de um mês e pelo atacado (IGP-M) e câmbio; o clima e a safra do lugar onde se consome não ajudam a prever o preço.

| Etapa | Número-síntese | Fonte |
|---|---|---|
| Dados | 2.088 UF-meses × 108 colunas, 16 UFs, 2015-01 a 2026-06 | `notebooks/08_decisoes_e_resultado_da_juncao.ipynb` |
| EDA | o mês explica 73,2 % da inflação de alimentos; a UF, 0,1 %; 0 de 156 testes regionais passam no FDR | notebooks 09 e 14 |
| Modelagem | modelo final com RMSE 0,571 p.p. contra 0,649 da régua AR(1) (−12 %, IC 90 % do ganho de 0,006 a 0,140 p.p.) | notebook 17, `outputs/tabelas/resultados_modelos.csv` |

---

## Onde está cada coisa no repositório

| Conteúdo | Caminho |
|---|---|
| Proposta original | `docs/planejamento/Proposta.md` |
| Plano da EDA | `docs/planejamento/plano_execucao_eda_grupo.md` |
| Planos de modelagem | `docs/planejamento/plano_modelagem_ipca.md` (v1) e `plano_modelagem_alimentacao.md` (v2, executado) |
| Estudos técnicos | `docs/analises/` (integração, cobertura climática, safras) |
| Roteiros de apresentação | `docs/apresentacao/` |
| Coleta e tratamento | `src/coleta/`, `src/tratamento/` (`python -m src.coleta.runner --completo`) |
| EDA e modelagem | `src/analise/`, `src/modelagem/`, `notebooks/09` a `19` |
| Testes | `tests/` (`python -m unittest discover -s tests -v`) |
| Figuras e tabelas | `outputs/figuras/eda/`, `outputs/figuras/modelagem/`, `outputs/tabelas/` |
| Backlog | `tickets/` (status atualizados em 09/12/2026) |
