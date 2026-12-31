import unittest

from narracao_ptbr.frases import quebrar_em_frases


class TestQuebrarEmFrases(unittest.TestCase):
    def test_frases_simples(self):
        self.assertEqual(
            quebrar_em_frases("O olho treme. Isso é comum? Sim!"),
            ["O olho treme.", "Isso é comum?", "Sim!"],
        )

    def test_abreviacoes_nao_quebram(self):
        self.assertEqual(
            quebrar_em_frases("O Dr. Silva e a Sra. Costa chegaram. Eles sorriram."),
            ["O Dr. Silva e a Sra. Costa chegaram.", "Eles sorriram."],
        )

    def test_etc_no_meio_da_frase(self):
        frases = quebrar_em_frases("Comprei pão, leite, etc. e voltei para casa.")
        self.assertEqual(frases, ["Comprei pão, leite, etc. e voltei para casa."])

    def test_reticencias_sao_pausa_nao_fim(self):
        self.assertEqual(
            quebrar_em_frases("Ele ouviu o nome... vindo do guarda-roupa. E congelou."),
            ["Ele ouviu o nome... vindo do guarda-roupa.", "E congelou."],
        )

    def test_reticencias_unicode(self):
        self.assertEqual(
            quebrar_em_frases("Espera… você ouviu isso?"),
            ["Espera... você ouviu isso?"],
        )

    def test_numero_com_milhar_nao_quebra(self):
        self.assertEqual(
            quebrar_em_frases("São 1.000 pessoas aqui. Todas ouvindo."),
            ["São 1.000 pessoas aqui.", "Todas ouvindo."],
        )

    def test_iniciais_de_nome(self):
        self.assertEqual(
            quebrar_em_frases("J. R. Silva escreveu o livro. Vendeu bem."),
            ["J. R. Silva escreveu o livro.", "Vendeu bem."],
        )

    def test_quebras_de_linha_e_espacos(self):
        self.assertEqual(
            quebrar_em_frases("Primeira frase.\n\n   Segunda frase."),
            ["Primeira frase.", "Segunda frase."],
        )

    def test_texto_vazio(self):
        self.assertEqual(quebrar_em_frases(""), [])
        self.assertEqual(quebrar_em_frases("   \n "), [])

    def test_sem_pontuacao_final(self):
        self.assertEqual(
            quebrar_em_frases("Uma frase só sem ponto"),
            ["Uma frase só sem ponto"],
        )


if __name__ == "__main__":
    unittest.main()
