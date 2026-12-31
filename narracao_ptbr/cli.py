"""Interface de linha de comando.

Uso:
    python -m narracao_ptbr roteiro.txt
    python -m narracao_ptbr roteiro.txt --ppm 170

Imprime as frases numeradas (prontas para gerar uma a uma no TTS),
a versão com números por extenso para a narração, a contagem de
palavras e a duração estimada contra a meta de 60–75s.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .duracao import PPM_PADRAO, avaliar_roteiro
from .frases import quebrar_em_frases
from .numeros import numeros_por_extenso


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="narracao_ptbr",
        description="Prepara um roteiro de narração em pt-BR: frases, "
        "números por extenso e duração estimada.",
    )
    parser.add_argument("roteiro", help="arquivo .txt com o roteiro")
    parser.add_argument(
        "--ppm",
        type=float,
        default=PPM_PADRAO,
        help=f"ritmo da voz em palavras por minuto (padrão: {PPM_PADRAO})",
    )
    parser.add_argument("--minimo", type=float, default=60, help="duração mínima em segundos (padrão: 60)")
    parser.add_argument("--maximo", type=float, default=75, help="duração máxima em segundos (padrão: 75)")
    args = parser.parse_args(argv)

    caminho = Path(args.roteiro)
    if not caminho.is_file():
        print(f"erro: arquivo não encontrado: {caminho}", file=sys.stderr)
        return 2
    texto = caminho.read_text(encoding="utf-8").strip()
    if not texto:
        print("erro: o roteiro está vazio", file=sys.stderr)
        return 2

    frases = quebrar_em_frases(texto)
    print(f"Frases ({len(frases)}):")
    for i, frase in enumerate(frases, start=1):
        print(f"{i:>3}. {frase}")

    print("\nNarração (números por extenso, para o TTS):")
    print(numeros_por_extenso(texto))

    print("\nLegenda (versão numérica, para a tela):")
    print(texto)

    avaliacao = avaliar_roteiro(
        numeros_por_extenso(texto),
        palavras_por_minuto=args.ppm,
        minimo=args.minimo,
        maximo=args.maximo,
    )
    print(f"\nDuração: {avaliacao.resumo()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
