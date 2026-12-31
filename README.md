# narracao-ptbr

Ferramentas em Python puro (sem dependências externas) para criadores
brasileiros prepararem roteiro de narração em português antes de gerar
o áudio com TTS.

## Por que existe

Quem produz vídeo curto narrado por voz de IA esbarra sempre nos
mesmos três problemas:

1. **O TTS lê algarismo do jeito dele.** "86 bilhões" pode sair soletrado
   ou trocado. A solução é mandar o número por extenso para a voz e
   manter o algarismo só na legenda — duas versões do mesmo texto.
2. **Gerar o roteiro inteiro de uma vez tira o controle.** Gerando
   frase a frase, dá para ajustar pausa entre frases e regerar só a
   frase com pronúncia errada. Para isso, o roteiro precisa ser
   quebrado em frases sem tropeçar em abreviação ("Dr.", "etc.") nem
   em reticências.
3. **A duração só aparece depois do áudio pronto.** Um roteiro de
   vídeo de 60–75s precisa de um número certo de palavras para o ritmo
   da voz escolhida — voz rápida pede roteiro mais longo. Estimar
   antes evita descobrir no fim que faltaram 20 segundos de fala.

Este projeto resolve os três no texto, antes de qualquer geração de
áudio. Ele não gera áudio, não monta vídeo e não substitui ouvir a
narração e aprovar pelo ouvido.

## O que tem dentro

| Módulo | Função |
|---|---|
| `narracao_ptbr.numeros` | Números por extenso em pt-BR (0 até bilhões, decimais simples e percentuais), mantendo a versão numérica para legenda |
| `narracao_ptbr.frases` | Quebra do roteiro em frases, respeitando abreviações, iniciais, números com milhar e reticências |
| `narracao_ptbr.duracao` | Estimativa de duração da fala por palavras/minuto, com aviso de quantas palavras faltam ou sobram para a meta (padrão: 60–75s) |

## Instalação e uso

Requer Python 3.10 ou mais novo. Não há dependências para instalar:
clone o repositório e rode de dentro da pasta.

```bash
python -m narracao_ptbr exemplos/roteiro-exemplo.txt
```

Saída real desse comando:

```text
Frases (6):
  1. Você sabia que o polvo tem 3 corações?
  2. Dois deles bombeiam sangue para as guelras, e o terceiro manda sangue para o corpo inteiro.
  3. O sangue dele é azul, porque usa cobre no lugar do ferro.
  4. E tem mais: cerca de 50% dos neurônios do polvo ficam nos braços, não na cabeça.
  5. Ou seja, cada braço meio que pensa por conta própria... e ainda assim eles trabalham juntos.
  6. Incrível, né?

Narração (números por extenso, para o TTS):
Você sabia que o polvo tem três corações? Dois deles bombeiam sangue para as guelras, e o terceiro manda sangue para o corpo inteiro. O sangue dele é azul, porque usa cobre no lugar do ferro. E tem mais: cerca de cinquenta por cento dos neurônios do polvo ficam nos braços, não na cabeça. Ou seja, cada braço meio que pensa por conta própria... e ainda assim eles trabalham juntos. Incrível, né?

Legenda (versão numérica, para a tela):
Você sabia que o polvo tem 3 corações? Dois deles bombeiam sangue para as guelras, e o terceiro manda sangue para o corpo inteiro. O sangue dele é azul, porque usa cobre no lugar do ferro. E tem mais: cerca de 50% dos neurônios do polvo ficam nos braços, não na cabeça. Ou seja, cada braço meio que pensa por conta própria... e ainda assim eles trabalham juntos. Incrível, né?

Duração: 72 palavras, ~29s de fala a 150 palavras/minuto (meta: 60–75s) — curto: faltam ~78 palavras.
```

O ritmo da voz é configurável. Meça uma amostra real da sua voz
(palavras faladas ÷ minutos) e passe com `--ppm`:

```bash
python -m narracao_ptbr roteiro.txt --ppm 170
python -m narracao_ptbr roteiro.txt --minimo 45 --maximo 60
```

Também dá para usar como biblioteca:

```python
from narracao_ptbr import preparar_texto, quebrar_em_frases, avaliar_roteiro

versoes = preparar_texto("São 86 bilhões de neurônios e 50% de chance.")
versoes["narracao"]  # 'São oitenta e seis bilhões de neurônios e cinquenta por cento de chance.'
versoes["legenda"]   # 'São 86 bilhões de neurônios e 50% de chance.'

frases = quebrar_em_frases("O Dr. Silva chegou... e sorriu! Você viu?")
# ['O Dr. Silva chegou... e sorriu!', 'Você viu?']

avaliacao = avaliar_roteiro(roteiro, palavras_por_minuto=170)
print(avaliacao.resumo())
```

## Testes

```bash
python -m unittest discover -s tests
```

33 testes cobrindo os três módulos (números, frases e duração).

## Limitações honestas

- Projeto novo, mantido por uma pessoa só, nascido do fluxo real de
  produção de um criador. Espere bordas ásperas.
- Números por extenso cobrem inteiros até bilhões, decimais simples e
  percentuais. Valores monetários ("R$ 1.500,50"), datas, horas e
  frações ("1/2") ainda não são convertidos.
- A quebra de frases usa uma lista de abreviações comuns; abreviação
  fora da lista pode quebrar a frase no lugar errado.
- A duração é estimativa por contagem de palavras, sem silêncios nem
  pausas. O número real depende da voz e da direção dada ao TTS —
  calibre o `--ppm` com uma amostra medida.
- Gênero do número ("dois"/"duas") não é ajustado pelo contexto:
  "2 corações" vira "dois corações", mas "2 mesas" também vira
  "dois mesas". Confira a frase antes de gerar.

## Roadmap

- Valores monetários e horas por extenso.
- Ajuste de gênero (dois/duas) por palavra seguinte.
- Exportar as frases numeradas em arquivo, uma por linha, para
  colar direto na ferramenta de TTS.
- Calibração de ritmo a partir de um áudio de amostra e sua transcrição.

## Créditos

Criado e mantido por **Beto Sassa**, criador brasileiro de vídeos curtos
com IA. O projeto nasceu do fluxo real de produção dele: roteiro curto,
narração frase a frase e aprovação do áudio pelo ouvido antes de montar
o vídeo.

Os créditos do conteúdo e das ferramentas que inspiraram este fluxo vão
para os criadores originais:

- **@aprendefatos** (TikTok) — referência de formato de vídeo curto de
  curiosidade: um tema só, situação real, participação do público e
  duração de 60–75 segundos, que definiu a meta do estimador de duração.
- **Arquivo do Medo (@arquivodomedo3)** (TikTok) — referência de
  narração de terror em frases curtas com pausas dramáticas, que inspirou
  a quebra de roteiro frase a frase.
- **[Pocket TTS](https://github.com/kyutai-labs/pocket-tts)**, da
  **Kyutai** (autores: Manu Orsini, Simon Rouard, Gabriel De Marmiesse,
  Václav Volhejn, Neil Zeghidour e Alexandre Défossez) — TTS open source
  com clonagem de voz usado no fluxo de narração. Código MIT, pesos
  CC BY 4.0.
- **[Kokoro](https://github.com/hexgrad/kokoro)**, de **hexgrad** —
  modelo TTS open-weight (Apache 2.0) usado como voz pronta de reserva.
- **[Humanizer](https://github.com/blader/humanizer)**, de **Siqi Chen
  (blader)** — skill MIT de revisão de texto que inspirou a passada de
  naturalidade nos roteiros antes da narração.

Este repositório não inclui código, áudio, imagem nem texto desses
criadores; os créditos acima são de inspiração e das ferramentas do
fluxo. Todo o código daqui é original.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 Beto Sassa.
