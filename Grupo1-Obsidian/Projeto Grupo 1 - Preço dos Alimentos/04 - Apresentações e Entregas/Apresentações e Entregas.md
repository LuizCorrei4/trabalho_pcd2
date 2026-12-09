
> O material de cada apresentação do projeto e onde encontrá-lo. Volta para o [[Índice do Projeto]].

> [!warning] Datas
> O repositório não registra os dias das apresentações; as datas abaixo são as dos commits do material. A 2ª apresentação (EDA) não tem material no repositório: ela só é citada pelo plano v2 e pelo roteiro da 3ª. Por decisão do grupo (P-08, 09/12/2026), datas, feedback e autoria não serão registrados.

---

## Critérios da disciplina

`docs/apresentacao/criterios_disciplina_delbem.md` lista o que o Prof. Alexandre Delbem avalia: integração de fontes heterogêneas, resoluções espaço-temporais distintas, comportamento principal, **padrões em extremos**, **casos especiais**, **representatividade por propósito**, erros grosseiros, relações não óbvias e muitos critérios de desempenho. Os notebooks temáticos e os planos de modelagem foram estruturados sobre essa lista.

---

## Apresentação da proposta (agosto)

- **Commit:** 06/08 (Luiz), `docs/slide_apresentacao.md` e `docs/possiveis_perguntas.md`.
- **Conteúdo:** fontes de dados, agregação das variáveis e análise estatística inicial da Proposta 1 (`docs/planejamento/Proposta.md`).
- Os dois arquivos foram reorganizados em 03/09 e já não existem com esses nomes.

## 1ª apresentação: da coleta bruta à tabela fato (setembro)

| Material | Caminho | Commit |
|---|---|---|
| Roteiro completo (30 slides, contagens finas e comandos de reprodução) | `docs/apresentacao/roteiro_detalhado.md` | 03/09, Arthur Fillietaz |
| Roteiro simplificado (15 slides, com notas de fala) | `docs/apresentacao/roteiro_simplificado.md` | 03/09, Arthur Fillietaz |
| Preparação do palestrante (7 módulos, um por bloco de slides, e simulado com 15 perguntas da banca) | `docs/apresentacao/preparacao_palestrante/` | 03/09, Luiz |
| Slides em PDF | `docs/apresentacao.pdf` | 17/09, Arthur Fillietaz |
| Notebook de prova executável das 34 decisões | `notebooks/08_decisoes_e_resultado_da_juncao.ipynb` | 17/09, Arthur Fillietaz |

**Mensagem:** seis pesquisas de cinco instituições viram uma tabela única UF × mês (2.088 × 108), com cada vazio documentado e três erros silenciosos evitados (sinal de menos do SIDRA, mês como texto, safra multiplicando linhas). Conteúdo detalhado em [[Passo a Passo das Decisões]].

## 2ª apresentação: a análise exploratória

- **Material no repositório:** nenhum roteiro próprio. O conteúdo são os notebooks 09 a 14 ([[Achados da EDA por Notebook]]).
- **Crítica do professor**, registrada no roteiro da 3ª apresentação: *"todo número precisa dizer de onde veio"*. Daí a caixa **"Como medimos"** (Dado · Conta · Ressalva) em todos os slides seguintes.
- O slide "Próximos passos" dessa apresentação é a lista que o plano v2 seguiu (ver [[Plano e Organização da EDA]], seção 3).

## 3ª apresentação: modelos para a inflação de alimentos (dezembro)

- **Roteiro:** `docs/apresentacao/roteiro_apresentacao_3_modelagem.md` (03/12, Arthur Araujo), 14 slides e glossário.
- **Cada slide traz:** título, mensagem, números, figura de `outputs/figuras/modelagem/`, caixa "Como medimos" e o notebook/seção de onde sai cada número.

| Slide | Título |
|---|---|
| 1 | O que ajuda a antecipar a inflação de alimentos? |
| 2 | 8 anos a mais de história, sem coleta nova |
| 3 | O mesmo modelo: R² 0,61 ou 0,08 |
| 4 | O que todo modelo precisa vencer |
| 5 | Do AR(1) à combinação: 12 % menos erro |
| 6 | O intervalo de 80 % cobre 85 % dos meses |
| 7 | Prever uma UF é prever o Brasil |
| 8 | Café, arroz e óleo têm memória; tomate e batata, não |
| 9 | O modelo vê o choque que passa pelo atacado, não o de oferta |
| 10 | IGP-M e dólar carregam os choques; o clima nunca passa de 0,06 p.p. |
| 11 | Só a memória passa com certeza; o atacado dá o maior ganho |
| 12 | Mesmo sem restrições, a árvore escolhe o ciclo nacional |
| 13 | Os dois meses que ninguém tinha visto |
| 14 | A comida sobe com o atacado e com a sua própria inércia; o clima local não ajuda a prever |

Números detalhados em [[Resultados da Modelagem]].

## Vídeo final (dezembro)

- **Arquivos:** quatro PDFs em `temp/video_final/`, gerados em 09/12. A pasta `temp/` está no `.gitignore`: **os PDFs não estão versionados** (ver P-09).

| Parte | Páginas | Conteúdo |
|---|---:|---|
| 1 de 4 · Das seis fontes à tabela fato | 24 | pergunta, cinco hipóteses, alvo, fontes, INMET, regras por fonte, sinal de menos, calendário + LEFT JOIN, vazios, a tabela |
| 2 de 4 · A análise exploratória | 32 | notebooks 09 a 14, com caixas "Como chegamos a este número" e fichas de fórmulas |
| 3 de 4 · Os modelos | 38 | notebooks 15 a 19 |
| 4 de 4 · Síntese e conclusões | 9 | vereditos das hipóteses, limites e próximos passos |

**Frase final do vídeo:** *"A comida sobe junta no país inteiro, puxada pela própria inércia e pelo atacado. O clima e a safra do lugar onde se consome não ajudam a prever o preço; o que a move está longe de onde ela é consumida."*

**Próximos passos listados no vídeo:** clima ponderado pela produção (T-022), agregando anomalias por estação; dados de **nível** de preço e de frete por rota; série semanal oficial da ANP; veranico refeito no dado diário; modelar por item com o polo produtor certo.

---

## Relatório final

**Não houve relatório escrito: o vídeo final substituiu o relatório** (decisão registrada em 09/12/2026, P-05). O ticket T-050 foi marcado como "🔁 Substituído pelo vídeo final" e o T-051 (apresentação) como feito pelo vídeo. Em `reports/` há só `link_notion.txt`, que aponta para a página de registros do grupo no Notion.
