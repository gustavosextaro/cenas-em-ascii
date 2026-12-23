# Guia de uso

Você descreve uma cena, a IA programa, mostra a prévia e grava o vídeo. Não é preciso saber programar.

## Primeira vez

1. Instale o [Python](https://www.python.org/downloads/) e o [ffmpeg](https://ffmpeg.org/download.html). No instalador do Python para Windows, marque **Add Python to PATH**. O ffmpeg também precisa estar no PATH, para o terminal encontrá-lo.
2. Abra uma conversa nova no Claude Code, na pasta em que quer guardar suas cenas.
3. Peça: *"Confira se meu computador está pronto para criar cenas em ASCII."* Se faltar algo, a IA diz o quê e pede sua autorização antes de instalar.

## Sua primeira cena

Comece variando uma pronta, que é o caminho mais rápido:

> Faça o ronin com a lua azul e mais pétalas. Mostre a prévia antes de gravar.

1. **Prévia:** uma folha com vários momentos da cena, em segundos.
2. **Ajustes:** diga o que mudar, uma ou duas coisas por vez.
3. **Vídeo:** quando gostar, responda *"pode gravar"*. Leva alguns minutos.

Os arquivos ficam na sua pasta de trabalho: prévias em `previas` e vídeos em `videos/novos`.

## Como pedir uma cena nova

Diga cinco coisas:

| O quê | Exemplo |
|---|---|
| **Assunto** | um castelo no alto de um penhasco |
| **Ambiente e cores** | tempestade à noite, azul e roxo |
| **O que se move** | nuvens, chuva, bandeiras ao vento |
| **Abertura** | um raio revela o castelo |
| **Estilo** | pintura, como o ronin, ou 3D, como a fênix |

Modelo para copiar:

> Crie uma cena de **[assunto]**, com **[ambiente e cores]**. O que se move: **[movimentos]**. Abertura: **[como a cena nasce]**. Estilo: **[pintura ou 3D]**. Mostre a prévia antes de gravar.

Pedidos prontos:

- *Crie uma raposa de nove caudas em um bosque nevado, azul e branco com fogo laranja. As caudas ondulam e a neve cai. Na abertura, nove chamas acendem uma a uma e viram as caudas. Estilo 3D.*
- *Crie um navio fantasma em mar agitado, verde e preto. As velas balançam e a névoa passa. Na abertura, um relâmpago distante mostra a silhueta do navio. Estilo pintura.*
- *Crie uma floresta de cogumelos luminosos, roxo e turquesa. Eles pulsam devagar e soltam poeira brilhante. Na abertura, acendem do mais perto ao mais distante. Estilo pintura.*

## Cenas prontas para variar

| Estilo | Cenas |
|---|---|
| Paisagem e clima | `trem`, `vulcao`, `templo`, `ronin` |
| Criaturas | `fenix`, `medusas`, `carpas` |
| Objetos e espaço | `astro`, `ilha`, `buraco` |

Também vêm `dragao`, `beco`, `farol` e `guardiao`, mais difíceis de modificar.

## Como conseguir um resultado melhor

- **Um assunto grande.** Uma cena com um protagonista funciona melhor que uma com dez detalhes.
- **Poucas cores fortes sobre fundo escuro.** Os caracteres aparecem mais.
- **Pessoas em silhueta.** Rosto, mãos e expressão ficam fracos nesta técnica.
- **Abertura ligada à cena.** "As cinzas viram a fênix" é melhor que "aparece aos poucos".
- **Críticas concretas.** Prefira *"a lua está pequena e o fundo muito claro"* a *"não gostei"*.
- **Aprove a prévia antes de gravar.** É ali que os ajustes são rápidos.

## Usar como wallpaper

Cada vídeo sai em 1920×1080 e em 3840×2160, a 30 quadros por segundo.

| Arquivo | Conteúdo |
|---|---|
| `NOME-abertura-1080p.mp4` | Abertura, três repetições e encerramento, em Full HD |
| `NOME-abertura-4k.mp4` | O mesmo, em 4K |
| `NOME-4k.mp4` | Só a parte que se repete sem emenda; ideal para rodar o dia todo |

- **Windows:** use um programa que aceite vídeo, como o Lively Wallpaper, que é gratuito.
- **Mac:** use um programa de wallpaper que aceite MP4.

## Animar uma imagem sua para um site

A outra skill, `imagem-ascii`, transforma uma imagem em animação para página. Ela precisa também do [Node](https://nodejs.org/).

> Transforme `foto.png` em ASCII animado para o topo do meu site. A água se mexe, as luzes brilham e os caracteres fogem do mouse.

Você recebe uma página para ver o resultado e um trecho para colar no site. Os efeitos movimentam e iluminam a imagem, mas não criam partes novas: um personagem não vai andar nem virar a cabeça. Use imagens suas ou que você tenha permissão para usar.

## Se der problema

| O que acontece | O que fazer |
|---|---|
| A skill não aparece | Abra uma conversa nova depois de instalar |
| `python` não encontrado | Instale o Python com **Add Python to PATH** e abra o terminal de novo |
| `No module named ...` | `python -m pip install numpy opencv-python pillow` |
| `ffmpeg` não encontrado | Instale o ffmpeg, coloque no PATH e abra o terminal de novo |
| Computador lento ao gravar | É normal: a gravação usa bastante o processador por alguns minutos |
| A cena estragou depois de um ajuste | Peça para desfazer a última mudança e altere uma coisa por vez |

## Atualizar

No terminal do computador:

```
claude plugin marketplace update cenas-em-ascii
claude plugin update cenas-em-ascii@cenas-em-ascii
```

Depois, abra uma conversa nova.
