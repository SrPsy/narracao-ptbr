"""Quebra de roteiro em frases para geração de narração frase a frase.

Gerar a narração frase a frase (em vez do roteiro inteiro de uma vez)
dá controle sobre pausas e permite regerar só a frase com pronúncia
errada. Para isso, a quebra precisa respeitar abreviações comuns
("Dr.", "Sr.", "etc."), números decimais e reticências, que não são
fim de frase.
"""

from __future__ import annotations

import re

# Abreviações pt-BR cujo ponto final não encerra a frase.
ABREVIACOES = {
    "sr", "sra", "srs", "dr", "dra", "prof", "profa", "etc", "ex",
    "pág", "pag", "av", "ed", "obs", "aprox", "min", "máx", "max",
    "nº", "no", "art", "cap", "vol", "tel", "cel",
}

_PLACEHOLDER = "\u0000"  # marca pontos que não são fim de frase
_RETICENCIAS = "\u0001"  # marca reticências (pausa, não fim de frase)


def _proteger(texto: str) -> str:
    """Troca pontos internos por placeholder para não quebrar ali."""
    # Reticências: pausa dramática dentro da frase, não fim dela.
    texto = texto.replace("...", _RETICENCIAS).replace("…", _RETICENCIAS)

    # Decimais e separadores de milhar: 3,5 não tem ponto, mas 1.000 tem.
    texto = re.sub(r"(\d)\.(\d)", rf"\1{_PLACEHOLDER}\2", texto)

    # Abreviações conhecidas seguidas de ponto.
    def _abrev(m: re.Match[str]) -> str:
        palavra = m.group(1)
        if palavra.lower() in ABREVIACOES:
            return palavra + _PLACEHOLDER
        return m.group(0)

    texto = re.sub(r"\b([A-Za-zÀ-ÿº]+)\.", _abrev, texto)

    # Iniciais de nome: "J. R. Silva" não quebra nas iniciais.
    texto = re.sub(r"\b([A-ZÀ-Þ])\.(?=\s+[A-ZÀ-Þ])", rf"\1{_PLACEHOLDER}", texto)
    return texto


def quebrar_em_frases(texto: str) -> list[str]:
    """Divide o roteiro em frases, na ordem, sem frases vazias.

    >>> quebrar_em_frases("O Dr. Silva chegou. Ele trouxe 3,5 litros... e sorriu! Você viu?")
    ['O Dr. Silva chegou.', 'Ele trouxe 3,5 litros... e sorriu!', 'Você viu?']
    """
    limpo = " ".join(texto.split())
    if not limpo:
        return []

    protegido = _proteger(limpo)

    # Corta depois de . ! ? (e combinações como ?! ou !!), mantendo a
    # pontuação e eventuais aspas/parênteses de fechamento na frase.
    partes = re.split(r"(?<=[.!?])\s+(?=[\"'“”‘’(\[]?[A-ZÀ-Þ0-9])", protegido)
    # Também corta quando a frase seguinte começa minúscula após ! ou ?
    # (interjeição seguida de continuação), mas não após ponto simples.
    refinadas: list[str] = []
    for parte in partes:
        refinadas.extend(re.split(r"(?<=[!?])\s+(?=[a-zà-ÿ])", parte))

    frases: list[str] = []
    for parte in refinadas:
        # Reticências voltam como "..." para o TTS fazer a pausa.
        restaurada = parte.replace(_RETICENCIAS, "...").replace(_PLACEHOLDER, ".")
        restaurada = restaurada.strip()
        if restaurada:
            frases.append(restaurada)
    return frases
