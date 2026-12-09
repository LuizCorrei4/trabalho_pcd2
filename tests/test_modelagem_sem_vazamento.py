"""Testes automáticos de vazamento da modelagem (seção 6 do plano de modelagem v2).

    python -m unittest tests.test_modelagem_sem_vazamento -v      (~1 min; precisa de data/)

Quatro garantias:

* **truncamento** — a linha t da matriz de preditores é idêntica com a base inteira e com
  a base cortada em t (nenhuma coluna usa o futuro);
* **contrato** — toda coluna tem o atraso mínimo da sua família (só o IGP-M do produto
  "fim do mês" pode ser do próprio mês);
* **placebo** — embaralhando no tempo o IGP-M e o dólar, o ganho do degrau 1 some;
* **código** — nenhum `train_test_split` nem `shuffle=True` em `src/modelagem/`.
"""

import dataclasses
import re
import unittest
from pathlib import Path

import numpy as np

from src import config
from src.modelagem import base_alimentacao as ba
from src.modelagem import modelos as mo
from src.modelagem import validacao as v

TODOS = ("ar", "macro", "clima", "safra", "comb", "seca")
TEM_DADOS = config.DATA_PROCESSED.joinpath("fato_alimentos_combustiveis_uf_mes.parquet").exists()


@unittest.skipUnless(TEM_DADOS, "a pasta data/ não está neste computador (rode a coleta antes)")
class TestModelagemSemVazamento(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.base = ba.carregar_base()

    def test_base_para_em_2026_06(self):
        """Os meses da conferência final ficam lacrados."""
        self.assertEqual(self.base.alvo_br.index.max(), ba.FIM_ANALISE)
        self.assertEqual(self.base.nac.index.max(), ba.FIM_ANALISE)

    def test_truncamento(self):
        rng = np.random.default_rng(0)
        meses = rng.choice(np.arange(len(self.base.alvo_br.loc["2016-01":])), 12, replace=False)
        idx = self.base.alvo_br.loc["2016-01":].index
        r = ba.desvio_regional(self.base.alvo_uf, self.base.alvo_br)
        XU = ba.matriz_uf(self.base, r, ("ar", "clima", "seca", "comb"))
        for i in meses:
            t = idx[i]
            bt = ba.truncar(self.base, t)
            for produto in ("fim_mes", "h1"):
                a = ba.matriz_nacional(self.base, self.base.alvo_br, produto, TODOS).loc[t]
                b = ba.matriz_nacional(bt, bt.alvo_br, produto, TODOS).loc[t]
                self.assertTrue(a.equals(b), f"a linha {t} ({produto}) muda quando a base é cortada em {t}")
            au = XU.xs(t, level="mes")
            bu = ba.matriz_uf(bt, ba.desvio_regional(bt.alvo_uf, bt.alvo_br), ("ar", "clima", "seca", "comb")).xs(t, level="mes")
            self.assertTrue(au.equals(bu.reindex(au.index)), f"a linha {t} das UFs usa o futuro")

    def test_contrato(self):
        """Só o IGP-M do produto 'fim do mês' pode ser do mês t; todo o resto tem atraso >= 1."""
        for produto in ("fim_mes", "h1"):
            X = ba.matriz_nacional(self.base, self.base.alvo_br, produto, TODOS + ("safra_arroz_rs",))
            for col in X.columns:
                k = min(int(x) for x in re.findall(r"t-(\d+)", col))
                minimo = 0 if (produto == "fim_mes" and col.startswith("igpm")) else 1
                self.assertGreaterEqual(k, minimo, f"{col} viola o contrato no produto {produto}")

    def test_placebo(self):
        """Com o IGP-M e o dólar deslocados 37 meses em círculo, o degrau 1 perde o ganho."""
        y = self.base.alvo_br
        real = v.rmse(y, mo.linear(self.base, y, ("ar", "macro"), "fim_mes"))
        nac = self.base.nac.copy()
        for c in ("igpm", "d_dolar"):
            s = nac[c].dropna()
            nac.loc[s.index, c] = np.roll(s.values, 37)
        falsa = dataclasses.replace(self.base, nac=nac)
        placebo = v.rmse(y, mo.linear(falsa, y, ("ar", "macro"), "fim_mes"))
        self.assertGreater(placebo, real, f"o placebo ({placebo:.3f}) não deveria errar menos que o real ({real:.3f})")


class TestCodigoSemSplitAleatorio(unittest.TestCase):

    def test_sem_split_aleatorio(self):
        proibidos = ("train_test_split", "shuffle=True", "KFold(")
        for arq in Path(config.RAIZ, "src", "modelagem").glob("*.py"):
            texto = arq.read_text(encoding="utf-8")
            for p in proibidos:
                self.assertNotIn(p, texto, f"{arq.name} contém {p}")


if __name__ == "__main__":
    unittest.main()
