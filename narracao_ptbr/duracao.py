"""Estimativa de duração da fala a partir da contagem de palavras.

Vídeo curto de curiosidade costuma mirar 60–75 segundos de narração.
Descobrir que o roteiro ficou curto (ou longo) só depois de gerar o
áudio custa retrabalho; estimar antes, pelo ritmo da voz escolhida,
evita isso. O ritmo é configurável porque cada voz de TTS fala numa
velocidade: meça uma amostra real e ajuste ``palavras_por_minuto``.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

# Ritmo padrão: narração pt-BR confortável. Vozes rápidas de TTS
# passam de 160 ppm; ajuste com uma amostra medida da sua voz.
PPM_PADRAO = 150

_PALAVRA = re.compile(r"[0-9A-Za-zÀ-ÿ]+(?:[-'][0-9A-Za-zÀ-ÿ]+)*")


def contar_palavras(texto: str) -> int:
    """Conta palavras do texto (números contam como palavra falada)."""
    return len(_PALAVRA.findall(texto))


def estimar_segundos(texto: str, palavras_por_minuto: float = PPM_PADRAO) -> float:
    """Duração estimada da fala, em segundos, sem contar silêncios."""
    if palavras_por_minuto <= 0:
        raise ValueError("palavras_por_minuto deve ser positivo")
    return contar_palavras(texto) / palavras_por_minuto * 60


@dataclass(frozen=True)
class Avaliacao:
    """Resultado da conferência de um roteiro contra uma faixa de duração."""

    palavras: int
    segundos: float
    minimo: float
    maximo: float
    palavras_por_minuto: float

    @property
    def cabe(self) -> bool:
        return self.minimo <= self.segundos <= self.maximo

    @property
    def palavras_faltando(self) -> int:
        """Palavras a acrescentar para atingir o mínimo (0 se já atinge)."""
        necessarias = math.ceil(self.minimo / 60 * self.palavras_por_minuto)
        return max(0, necessarias - self.palavras)

    @property
    def palavras_sobrando(self) -> int:
        """Palavras a cortar para não passar do máximo (0 se já cabe)."""
        permitidas = math.floor(self.maximo / 60 * self.palavras_por_minuto)
        return max(0, self.palavras - permitidas)

    def resumo(self) -> str:
        base = (
            f"{self.palavras} palavras, ~{self.segundos:.0f}s de fala "
            f"a {self.palavras_por_minuto:.0f} palavras/minuto "
            f"(meta: {self.minimo:.0f}–{self.maximo:.0f}s)"
        )
        if self.cabe:
            return base + " — cabe na meta."
        if self.palavras_faltando:
            return base + f" — curto: faltam ~{self.palavras_faltando} palavras."
        return base + f" — longo: sobram ~{self.palavras_sobrando} palavras."


def avaliar_roteiro(
    texto: str,
    palavras_por_minuto: float = PPM_PADRAO,
    minimo: float = 60,
    maximo: float = 75,
) -> Avaliacao:
    """Confere se o roteiro cabe na faixa de duração (padrão: 60–75s)."""
    if minimo < 0 or maximo < minimo:
        raise ValueError("faixa de duração inválida")
    return Avaliacao(
        palavras=contar_palavras(texto),
        segundos=estimar_segundos(texto, palavras_por_minuto),
        minimo=minimo,
        maximo=maximo,
        palavras_por_minuto=palavras_por_minuto,
    )
