# Cenas em ASCII

Skills para o Claude Code que criam cenas animadas feitas de letras e símbolos, só com código. Você descreve a cena, vê a prévia e recebe o vídeo em 4K e Full HD, pronto para usar como wallpaper.

<table>
<tr><td align="center"><img src="imagens/fenix.webp" width="400" alt="Fênix"><br>Fênix</td><td align="center"><img src="imagens/medusas.webp" width="400" alt="Águas-vivas"><br>Águas-vivas</td></tr>
<tr><td align="center"><img src="imagens/carpas.webp" width="400" alt="Carpas"><br>Carpas</td><td align="center"><img src="imagens/ilha.webp" width="400" alt="Ilha flutuante"><br>Ilha flutuante</td></tr>
<tr><td align="center"><img src="imagens/astro.webp" width="400" alt="Relógio astronômico"><br>Relógio astronômico</td><td align="center"><img src="imagens/buraco.webp" width="400" alt="Buraco negro"><br>Buraco negro</td></tr>
<tr><td align="center"><img src="imagens/ronin.webp" width="400" alt="Ronin"><br>Ronin</td><td align="center"><img src="imagens/templo.webp" width="400" alt="Templo das quatro estações"><br>Templo das quatro estações</td></tr>
<tr><td align="center"><img src="imagens/trem.webp" width="400" alt="Trem na aurora"><br>Trem na aurora</td><td align="center"><img src="imagens/vulcao.webp" width="400" alt="Vulcão"><br>Vulcão</td></tr>
<tr><td align="center"><img src="imagens/dragao.webp" width="400" alt="Dragão"><br>Dragão</td><td align="center"><img src="imagens/beco.webp" width="400" alt="Beco"><br>Beco</td></tr>
<tr><td align="center"><img src="imagens/farol.webp" width="400" alt="Farol"><br>Farol</td><td align="center"><img src="imagens/guardiao.webp" width="400" alt="Guardião"><br>Guardião</td></tr>
</table>

## Instalar

No Claude Code, digite uma linha de cada vez:

```
/plugin marketplace add gustavosextaro/cenas-em-ascii
/plugin install cenas-em-ascii@cenas-em-ascii
```

Depois, abra uma conversa nova e digite:

```
/cenas-em-ascii:guia
```

O guia confere se o seu computador está pronto e mostra por onde começar. Você também pode ler aqui: **[Guia de uso](skills/guia/GUIA.md)**.

É preciso ter [Python](https://www.python.org/downloads/) e [ffmpeg](https://ffmpeg.org/download.html), além destes pacotes:

```
python -m pip install numpy opencv-python pillow
```

## Usar

Peça em português:

> Crie uma cena de um castelo na tempestade, azul e roxo, com raios distantes e bandeiras ao vento. Na abertura, um raio revela o castelo. Mostre a prévia antes de gravar.

Um bom pedido diz o assunto, as cores, o que se move e como a cena nasce. Também dá para variar uma pronta: *"faça o ronin com a lua azul"*. Mais exemplos e dicas no [guia de uso](skills/guia/GUIA.md).

## O que vem junto

| Skill | Para que serve |
|---|---|
| `guia` | Mostra os primeiros passos, exemplos de pedidos e soluções de problemas. |
| `cenas-em-ascii` | Cria cenas do zero e grava em vídeo. Traz 14 cenas prontas e dois modelos. |
| `imagem-ascii` | Transforma uma imagem sua em animação para site. Também precisa do [Node](https://nodejs.org/). |

## Usar sem IA

```
python skills/cenas-em-ascii/codigo/criar.py iniciar "minhas cenas"
cd "minhas cenas/codigo"
python criar.py lista
python criar.py previa ronin
python criar.py video ronin
```

A prévia sai em `previas` e o vídeo em `videos/novos`. Gravar leva alguns minutos.

## Bom saber

- Testado no Windows. Mac e Linux ainda não foram testados.
- Os vídeos prontos não estão aqui por causa do tamanho; o comando `video` grava cada um.
- No Windows, o Lively Wallpaper aceita vídeo como papel de parede. No Mac, é preciso um programa que aceite MP4.
