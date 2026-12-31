"""Conversão de números para extenso em português brasileiro.

Motivo prático: motores de narração (TTS) leem algarismos de forma
imprevisível — às vezes soletram, às vezes trocam a ordem. Escrever o
número por extenso no texto que vai para a voz, e manter a versão
numérica na legenda, é o fluxo que funciona para vídeo curto.

Suporta inteiros de 0 até bilhões, decimais simples (com vírgula) e
percentuais. Sem dependências externas.
"""

from __future__ import annotations

import re

_UNIDADES = [
    "zero", "um", "dois", "três", "quatro", "cinco",
    "seis", "sete", "oito", "nove", "dez", "onze", "doze",
    "treze", "catorze", "quinze", "dezesseis", "dezessete",
    "dezoito", "dezenove",
]

_DEZENAS = {
    20: "vinte", 30: "trinta", 40: "quarenta", 50: "cinquenta",
    60: "sessenta", 70: "setenta", 80: "oitenta", 90: "noventa",
}

_CENTENAS = {
    100: "cem", 200: "duzentos", 300: "trezentos", 400: "quatrocentos",
    500: "quinhentos", 600: "seiscentos", 700: "setecentos",
    800: "oitocentos", 900: "novecentos",
}

# (valor, singular, plural) das escalas grandes, da maior para a menor.
_ESCALAS = [
    (1_000_000_000, "bilhão", "bilhões"),
    (1_000_000, "milhão", "milhões"),
    (1_000, "mil", "mil"),
]

LIMITE = 999_999_999_999  # até bilhões (999 bilhões)


def _abaixo_de_mil(n: int) -> str:
    """Extenso de 1..999."""
    partes: list[str] = []
    centena, resto = divmod(n, 100)
    if centena:
        if n == 100:
            return "cem"
        # 101..199 usa "cento", não "cem": "cento e um".
        partes.append("cento" if centena == 1 else _CENTENAS[centena * 100])
    if resto:
        if resto < 20:
            partes.append(_UNIDADES[resto])
        else:
            dezena, unidade = divmod(resto, 10)
            texto = _DEZENAS[dezena * 10]
            if unidade:
                texto += " e " + _UNIDADES[unidade]
            partes.append(texto)
    return " e ".join(partes)


def inteiro_por_extenso(n: int) -> str:
    """Converte um inteiro (0 até bilhões) para extenso em pt-BR.

    >>> inteiro_por_extenso(0)
    'zero'
    >>> inteiro_por_extenso(86)
    'oitenta e seis'
    >>> inteiro_por_extenso(1000)
    'mil'
    >>> inteiro_por_extenso(2026)
    'dois mil e vinte e seis'
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("esperado um número inteiro")
    if n < 0:
        return "menos " + inteiro_por_extenso(-n)
    if n == 0:
        return "zero"
    if n > LIMITE:
        raise ValueError("número acima do limite suportado (bilhões)")

    partes: list[tuple[int, str]] = []  # (valor do bloco, texto)
    restante = n
    for valor, singular, plural in _ESCALAS:
        bloco, restante = divmod(restante, valor)
        if not bloco:
            continue
        if valor == 1_000 and bloco == 1:
            texto = "mil"
        else:
            nome = singular if bloco == 1 else plural
            texto = f"{_abaixo_de_mil(bloco)} {nome}"
        partes.append((bloco * valor, texto))
    if restante:
        partes.append((restante, _abaixo_de_mil(restante)))

    if len(partes) == 1:
        return partes[0][1]

    # Liga o último bloco com "e" quando ele é menor que 100 ou é uma
    # centena redonda (ex.: "mil e cem", "um milhão e cinquenta");
    # nos demais casos, separa com espaço ("mil cento e vinte").
    ultimo_valor, ultimo_texto = partes[-1]
    anteriores = " ".join(texto for _, texto in partes[:-1])
    if ultimo_valor < 100 or ultimo_valor % 100 == 0:
        return f"{anteriores} e {ultimo_texto}"
    return f"{anteriores} {ultimo_texto}"


def decimal_por_extenso(texto: str) -> str:
    """Extenso de um decimal simples escrito com vírgula: '3,5' -> 'três vírgula cinco'."""
    inteiro, _, fracao = texto.partition(",")
    fracao = fracao.strip()
    if not fracao:
        return inteiro_por_extenso(int(inteiro.replace(".", "") or "0"))
    # Zeros à esquerda na fração são lidos um a um: 1,05 -> "um vírgula zero cinco".
    if len(fracao) > 1 and fracao.startswith("0"):
        leitura_fracao = " ".join(_UNIDADES[int(d)] for d in fracao)
    else:
        leitura_fracao = inteiro_por_extenso(int(fracao))
    return f"{inteiro_por_extenso(int(inteiro.replace('.', '') or '0'))} vírgula {leitura_fracao}"


# Número no texto: inteiro com separador de milhar opcional (1.000),
# decimal com vírgula (3,5) e percentual opcional (50%, 3,5%).
_PADRAO_NUMERO = re.compile(
    r"(?<!\w)-?\d{1,3}(?:\.\d{3})+(?:,\d+)?%?"
    r"|(?<!\w)-?\d+(?:,\d+)?%?"
)


def _converter_ocorrencia(trecho: str) -> str:
    percentual = trecho.endswith("%")
    corpo = trecho[:-1] if percentual else trecho
    negativo = corpo.startswith("-")
    corpo = corpo.lstrip("-")
    if "," in corpo:
        extenso = decimal_por_extenso(corpo)
    else:
        extenso = inteiro_por_extenso(int(corpo.replace(".", "")))
    if negativo:
        extenso = "menos " + extenso
    if percentual:
        extenso += " por cento"
    return extenso


def numeros_por_extenso(texto: str) -> str:
    """Troca os algarismos do texto pela versão por extenso.

    >>> numeros_por_extenso("São 86 bilhões de neurônios e 50% de chance.")
    'São oitenta e seis bilhões de neurônios e cinquenta por cento de chance.'
    """
    def _trocar(m: re.Match[str]) -> str:
        try:
            return _converter_ocorrencia(m.group(0))
        except ValueError:
            return m.group(0)  # fora do limite: mantém como está

    return _PADRAO_NUMERO.sub(_trocar, texto)


def preparar_texto(texto: str) -> dict[str, str]:
    """Devolve as duas versões do mesmo trecho.

    - ``narracao``: números por extenso, para enviar ao TTS.
    - ``legenda``: texto original, com algarismos, para a tela.
    """
    return {"narracao": numeros_por_extenso(texto), "legenda": texto}
