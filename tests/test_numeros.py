import unittest

from narracao_ptbr.numeros import (
    inteiro_por_extenso,
    numeros_por_extenso,
    preparar_texto,
)


class TestInteiroPorExtenso(unittest.TestCase):
    def test_unidades_e_dezenas(self):
        casos = {
            0: "zero", 1: "um", 9: "nove", 16: "dezesseis",
            21: "vinte e um", 50: "cinquenta", 86: "oitenta e seis",
            99: "noventa e nove",
        }
        for numero, esperado in casos.items():
            with self.subTest(numero=numero):
                self.assertEqual(inteiro_por_extenso(numero), esperado)

    def test_centenas(self):
        self.assertEqual(inteiro_por_extenso(100), "cem")
        self.assertEqual(inteiro_por_extenso(101), "cento e um")
        self.assertEqual(inteiro_por_extenso(250), "duzentos e cinquenta")
        self.assertEqual(inteiro_por_extenso(999), "novecentos e noventa e nove")

    def test_milhares(self):
        self.assertEqual(inteiro_por_extenso(1000), "mil")
        self.assertEqual(inteiro_por_extenso(1100), "mil e cem")
        self.assertEqual(inteiro_por_extenso(1120), "mil cento e vinte")
        self.assertEqual(inteiro_por_extenso(2026), "dois mil e vinte e seis")
        self.assertEqual(inteiro_por_extenso(15000), "quinze mil")

    def test_milhoes_e_bilhoes(self):
        self.assertEqual(inteiro_por_extenso(1_000_000), "um milhão")
        self.assertEqual(inteiro_por_extenso(2_000_000), "dois milhões")
        self.assertEqual(inteiro_por_extenso(1_000_000_000), "um bilhão")
        self.assertEqual(inteiro_por_extenso(86_000_000_000), "oitenta e seis bilhões")
        self.assertEqual(
            inteiro_por_extenso(1_500_000), "um milhão e quinhentos mil"
        )

    def test_negativo_e_limite(self):
        self.assertEqual(inteiro_por_extenso(-5), "menos cinco")
        with self.assertRaises(ValueError):
            inteiro_por_extenso(1_000_000_000_000)
        with self.assertRaises(TypeError):
            inteiro_por_extenso(1.5)


class TestNumerosNoTexto(unittest.TestCase):
    def test_inteiro_no_texto(self):
        self.assertEqual(
            numeros_por_extenso("São 86 bilhões de neurônios."),
            "São oitenta e seis bilhões de neurônios.",
        )

    def test_separador_de_milhar(self):
        self.assertEqual(
            numeros_por_extenso("Ele tem 1.000 seguidores."),
            "Ele tem mil seguidores.",
        )

    def test_decimal_simples(self):
        self.assertEqual(
            numeros_por_extenso("Pesa 3,5 quilos."),
            "Pesa três vírgula cinco quilos.",
        )
        self.assertEqual(
            numeros_por_extenso("Nota 9,75 na prova."),
            "Nota nove vírgula setenta e cinco na prova.",
        )

    def test_percentual(self):
        self.assertEqual(
            numeros_por_extenso("Cerca de 50% das pessoas."),
            "Cerca de cinquenta por cento das pessoas.",
        )
        self.assertEqual(
            numeros_por_extenso("Subiu 3,5% ontem."),
            "Subiu três vírgula cinco por cento ontem.",
        )

    def test_sem_numeros_nao_muda(self):
        texto = "Nenhum algarismo aqui, só palavras."
        self.assertEqual(numeros_por_extenso(texto), texto)

    def test_preparar_texto_mantem_legenda_numerica(self):
        resultado = preparar_texto("Em 50 minutos, 3 corações.")
        self.assertEqual(resultado["legenda"], "Em 50 minutos, 3 corações.")
        self.assertEqual(
            resultado["narracao"], "Em cinquenta minutos, três corações."
        )


if __name__ == "__main__":
    unittest.main()
