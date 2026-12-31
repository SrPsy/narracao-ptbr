"""Ferramentas para preparar roteiro de narração em pt-BR.

Três utilitários sem dependências externas:
- ``numeros``: números por extenso para o TTS, legenda numérica intacta;
- ``frases``: quebra do roteiro em frases para gerar uma a uma;
- ``duracao``: estimativa de duração da fala contra a meta do formato.
"""

from .duracao import Avaliacao, avaliar_roteiro, contar_palavras, estimar_segundos
from .frases import quebrar_em_frases
from .numeros import inteiro_por_extenso, numeros_por_extenso, preparar_texto

__version__ = "0.1.0"

__all__ = [
    "Avaliacao",
    "avaliar_roteiro",
    "contar_palavras",
    "estimar_segundos",
    "inteiro_por_extenso",
    "numeros_por_extenso",
    "preparar_texto",
    "quebrar_em_frases",
]
