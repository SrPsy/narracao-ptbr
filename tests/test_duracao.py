import unittest

from narracao_ptbr.duracao import avaliar_roteiro, contar_palavras, estimar_segundos


def roteiro_com_palavras(n: int) -> str:
    return " ".join(["palavra"] * n) + "."


class TestContarPalavras(unittest.TestCase):
    def test_contagem_basica(self):
        self.assertEqual(contar_palavras("Seu olho treme do nada"), 5)

    def test_pontuacao_nao_conta(self):
        self.assertEqual(contar_palavras("Espera... você ouviu? Sim!"), 4)

    def test_hifen_conta_uma_palavra(self):
        self.assertEqual(contar_palavras("guarda-roupa fechado"), 2)

    def test_vazio(self):
        self.assertEqual(contar_palavras(""), 0)


class TestEstimarSegundos(unittest.TestCase):
    def test_ritmo_padrao(self):
        # 150 palavras a 150 ppm = 60 segundos.
        self.assertAlmostEqual(estimar_segundos(roteiro_com_palavras(150)), 60.0)

    def test_ritmo_configuravel(self):
        # Voz rápida: 170 palavras a 170 ppm = 60 segundos.
        self.assertAlmostEqual(
            estimar_segundos(roteiro_com_palavras(170), palavras_por_minuto=170),
            60.0,
        )

    def test_ritmo_invalido(self):
        with self.assertRaises(ValueError):
            estimar_segundos("texto", palavras_por_minuto=0)


class TestAvaliarRoteiro(unittest.TestCase):
    def test_cabe_na_meta_60_75(self):
        avaliacao = avaliar_roteiro(roteiro_com_palavras(160))
        self.assertTrue(avaliacao.cabe)
        self.assertEqual(avaliacao.palavras_faltando, 0)
        self.assertEqual(avaliacao.palavras_sobrando, 0)

    def test_curto_diz_quantas_faltam(self):
        avaliacao = avaliar_roteiro(roteiro_com_palavras(100))
        self.assertFalse(avaliacao.cabe)
        self.assertEqual(avaliacao.palavras_faltando, 50)
        self.assertIn("faltam ~50 palavras", avaliacao.resumo())

    def test_longo_diz_quantas_sobram(self):
        # Máximo de 75s a 150 ppm = 187 palavras; 200 sobram 13.
        avaliacao = avaliar_roteiro(roteiro_com_palavras(200))
        self.assertFalse(avaliacao.cabe)
        self.assertEqual(avaliacao.palavras_sobrando, 13)
        self.assertIn("sobram ~13 palavras", avaliacao.resumo())

    def test_voz_rapida_precisa_de_mais_palavras(self):
        # A 170 ppm, 150 palavras dão ~53s: faltam 20 para os 60s.
        avaliacao = avaliar_roteiro(
            roteiro_com_palavras(150), palavras_por_minuto=170
        )
        self.assertFalse(avaliacao.cabe)
        self.assertEqual(avaliacao.palavras_faltando, 20)

    def test_faixa_invalida(self):
        with self.assertRaises(ValueError):
            avaliar_roteiro("texto", minimo=75, maximo=60)


if __name__ == "__main__":
    unittest.main()
