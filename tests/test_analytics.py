from datetime import date
from pathlib import Path
import sqlite3
import tempfile
import unittest

import pandas as pd

from generate_data import gerar_dados
from analytics import preparar_base, resumir, executar


class TestLogiGuard(unittest.TestCase):
    def setUp(self):
        self.raw = gerar_dados(1000, seed=42)
        self.df = preparar_base(self.raw)

    def test_reprodutibilidade(self):
        pd.testing.assert_frame_equal(self.raw, gerar_dados(1000, seed=42))

    def test_classificacoes(self):
        d = self.df
        self.assertEqual(len(d), d.ID_Pacote.nunique())
        self.assertTrue((d.Flag_Entregue == d.Flag_Entrega_No_Prazo + d.Flag_Entrega_Atrasada).all())
        self.assertTrue((d.Flag_SLA_Cumprido <= d.Flag_Prazo_Vencido).all())
        self.assertTrue((d.Lead_Time_Dias.dropna() >= 0).all())
        self.assertTrue((d.Flag_Pendente_Atrasado <= d.Flag_Pendente).all())
        self.assertTrue((d[["Flag_Entregue", "Flag_Avariado", "Flag_Extraviado",
                            "Flag_Devolvido", "Flag_Pendente"]].sum(axis=1) == 1).all())

    def test_denominadores_e_agregacao(self):
        total = resumir(self.df).iloc[0]
        por_rota = resumir(self.df, ["Rota"])
        self.assertEqual(total.Pacotes, por_rota.Pacotes.sum())
        self.assertAlmostEqual(total.OTD_Pct, 100 * total.Entrega_No_Prazo / total.Entregue, places=2)
        self.assertAlmostEqual(total.SLA_Vencidos_Pct, 100 * total.SLA_Cumprido / total.Prazo_Vencido, places=2)
        self.assertAlmostEqual(total.Impacto_Estimado_BRL, total.Perda_Mercadoria_BRL + total.Custo_Reenvio_BRL, places=2)

    def test_divisao_por_zero(self):
        d = preparar_base(gerar_dados(5, inicio=date(2026, 1, 1), referencia=date(2026, 1, 1)))
        self.assertTrue(pd.isna(resumir(d).iloc[0].SLA_Vencidos_Pct))

    def test_rejeita_duplicados(self):
        with self.assertRaises(ValueError):
            preparar_base(pd.concat([self.raw, self.raw.iloc[[0]]]))

    def test_rejeita_data_futura(self):
        d = self.raw.copy()
        i = d.index[d.Status_Final.eq("Entregue")][0]
        d.loc[i, "Data_Entrega"] = "2027-01-01"
        with self.assertRaises(ValueError):
            preparar_base(d)

    def test_exportacao(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entrada = root / "entrada.csv"
            self.raw.to_csv(entrada, index=False)
            executar(entrada, root / "saida")
            with sqlite3.connect(root / "saida" / "logiguard.sqlite") as con:
                n, = con.execute("SELECT COUNT(*) FROM fato_transportes").fetchone()
                self.assertEqual(n, 1000)
                con.executescript((Path(__file__).resolve().parents[1] / "sql" / "analises.sql").read_text())

if __name__ == "__main__":
    unittest.main()
