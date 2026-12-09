
> **Fontes:** `docs/analises/safras_oferta/01_analise_cobertura_safra_mt.md` (set/2026, revisado em 12/11), `02_estudo_safras_oferta.md`, `03_auditoria_eda_safras_oferta.md` e `04_plano_decisoes_safras_oferta.md` (os três de 05/11/2026). Autor dos commits: Luiz.
> Achados originais do notebook 13: [[Achados da EDA por Notebook]]. Decisão 41 em [[Plano e Organização da EDA]]. Volta para o [[Índice do Projeto]].

Depois de fechar o notebook 13, o grupo fez uma conferência independente das suas conclusões, recalculando os números a partir dos Parquets locais. O resultado é um conjunto de **correções de alcance** (o que os dados permitem dizer) e um **plano de decisões** que ainda não foi executado.

---

## 1. A safra de Mato Grosso (documento 01)

- O IPCA só existe em 16 UFs; ficam de fora AL, AM, AP, **MT**, PB, PI, RN, RO, RR, SC e TO. É uma restrição do IBGE/SNIPC, não erro de coleta.
- **MT é o maior produtor:** 29,26 % da soja (44,5 milhões t) e 38,56 % do milho (50,5 milhões t) do Brasil em 2023.
- **Nada de MT foi perdido:** a espinha de 27 UFs e os LEFT JOINs preservam MT; ele só sai no filtro final (`24_junta.py`, linhas com `ipca_var_alimentacao` vazio). Os dados continuam em `data/interim/safra_uf_mes.parquet`, `producao_uf_ano.parquet` e `data/processed/calendario_uf_mes.parquet`.
- **Três alternativas propostas** (nenhuma tratada como ganho comprovado):

| Alternativa | Pergunta | Fundamento citado | Status |
|---|---|---|---|
| Safra nacional por cultura (soma das 27 UFs, revisão sobre o total) | como evolui a produção brasileira daquele alimento? | González-Rivera e Helfand (2001), Chiodi (2006), BCB (2022) | **usada na modelagem** (revisão nacional de milho, soja, feijão e arroz e do RS para o arroz), com uma diferença: ver P-03 |
| Clima ponderado pela produção (pesos PAM por UF, T-022) | como está o clima onde a cultura é plantada? | Schlenker e Roberts (2009) | não feito |
| Matriz de exposição produtor → consumidor (inspirada no SLX) | quanto cada capital está exposta a cada produtor? | Halleck Vega e Elhorst (2015) | não feito; exige dados de fluxo não verificados |

---

## 2. O que os achados permitem dizer (documento 02)

| Achado do notebook 13 | Leitura sustentada |
|---|---|
| Revisões locais × preços: correlações de −0,039 a +0,049 | o pareamento local simples tem pouco sinal (resultado negativo a preservar) |
| Arroz do RS × capitais: −0,15 a −0,16 | associação **fraca**, compatível com o mecanismo de oferta; não "alta", nem lag "identificado" (o RS já é −0,148 no contemporâneo) |
| A comparação com o notebook 09 | o 13 usa **Pearson** (`.corr()` sem `method`), o 09 usa **Spearman**: a diferença não pode ser atribuída só ao pareamento |
| Revisão = 0 em muitos meses | quer dizer "estimativa publicada inalterada", não "ausência de choque" |
| Área de soja/milho cresce e de arroz/feijão cai | tendências nacionais divergentes; **H2 parcialmente investigada** |

**A H2 da Proposta é uma cadeia de quatro elos:** expansão da soja → realocação da área do feijão → menos oferta de feijão → preço do feijão sobe. O notebook mostrou só o primeiro padrão, em áreas nacionais agregadas.

| Par de áreas | Spearman em nível (n = 12) | Spearman em primeiras diferenças (n = 11) |
|---|---:|---:|
| Soja × arroz | −0,832 (p = 0,0008) | **+0,191** (p = 0,57) |
| Soja × feijão | −0,881 (p = 0,0002) | **+0,173** (p = 0,61) |

O padrão negativo vem da **tendência**: aparece ao comparar tamanhos de área ao longo dos anos, mas não ao comparar as mudanças de um ano para o outro. O Mann-Whitney (p ≈ 0,0013) compara dois trechos da mesma série, o que fere a premissa de amostras independentes, e não identifica uma ruptura em 2019.

**Formulação recomendada:** *"Entre 2014 e 2025, soja e milho ampliaram área enquanto arroz e feijão a reduziram. As associações entre níveis são fortes, mas sensíveis à remoção da tendência. A substituição direta de culturas e seu efeito sobre preços permanecem hipóteses a investigar."*

**Limite de modelagem registrado:** uma safra nacional repetida em todas as UFs varia só no tempo; num painel com efeito fixo de ano-mês ela é absorvida (colinearidade algébrica). Vale também para os controles macro.

---

## 3. A auditoria dos números (documento 03)

- Base conferida: 2.088 × 108, chave sem duplicata, 138 meses; AC, MA e SE com 98 meses, as outras 13 UFs com 138; 180 linhas de janeiro. **O painel é desbalanceado**: um `shift(1)` por UF só é "mês anterior" se o calendário for contíguo, e `eda_utils.py` não verifica isso.
- **Revisões antes do corte de ±50 %:** 114 valores acima do limite em módulo (~0,633 % dos 18.014 não nulos), incluindo **6 infinitos** (divisão por produção anterior zero). O `.clip()` de `24_junta.py` transforma infinito em ±50 em silêncio.
- **Volatilidade recalculada** (desvio-padrão da variação mensal, fato inteira): arroz 3,23, óleo de soja 4,61, batata 15,28, tomate 17,02 p.p.; difere do texto fixo do notebook (rotulado 2018-2024).
- **Pontos do notebook 13 a revisar** (tabela completa no documento): descrição 16 × 138 = 2.088 (errada), Pearson × Spearman, magnitudes de −0,15 chamadas de altas, participações calculadas sobre médias da fato (não nacionais), média simples entre UFs rotulada "média nacional", números fixos no caso RS, "H2 confirmada", lags "identificados".
- Os hashes SHA-256 do notebook, da fato e da safra conferidos estão no documento, para reprodução.

---

## 4. Plano de decisões (documento 04)

| Código | Decisão proposta | Prioridade | Status registrado |
|---|---|---|---|
| D-SAF-01 | revisar texto e figuras do notebook 13 (linguagem, números dinâmicos, janela explícita) | P0 | ✅ Feita em 09/12, só no texto: conclusões do notebook 13 reescritas para coincidir com o vídeo final (números e figuras inalterados) |
| D-SAF-02 | auditar o corte de ±50 % e o calendário (flags de base zero, não finito, corte) | P0 | ❌ Não feita (fora do vídeo) |
| D-SAF-03 | construir a oferta nacional e de polos, a partir das 27 UFs, antes do filtro de alvo | P1 | ❌ Não feita como planejada (fora do vídeo); a modelagem usou a revisão nacional, ver P-03 |
| D-SAF-04 | testar a transmissão arroz RS → arroz nas capitais contra uma régua com sazonalidade e a própria história | P1 | ❌ Não feita como planejada (fora do vídeo); a modelagem testou o bloco safra: +0,001 p.p. |
| D-SAF-05 | investigar a H2 por mecanismos (área, rendimento, oferta interna, preço do feijão) | P1 | ❌ Não feita (fora do vídeo); fica como trabalho futuro |
| D-SAF-06 | avaliar fontes novas (CONAB, CEPEA, fluxos) e modelos adicionais | P2 | ❌ Não feita (fora do vídeo); fica como trabalho futuro |

> [!check] Resolução da P-02 (09/12/2026, decisão do grupo)
> **O vídeo final é a fonte oficial.** Veredito da H2: **confirmada na área; não melhora a previsão**, com a ressalva de que a H2 da Proposta falava do **preço** do feijão, que não foi testado. O texto do notebook 13 foi reescrito para dizer o mesmo (D-SAF-01). As demais decisões não aparecem no vídeo e ficam registradas como **não feitas**; as que valem a pena entram nos próximos passos. `docs/analises/safras_oferta/04_plano_decisoes_safras_oferta.md` recebeu o mesmo status.
