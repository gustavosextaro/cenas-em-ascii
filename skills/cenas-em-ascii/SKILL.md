---
name: cenas-em-ascii
description: Cria cenas animadas originais feitas de letras e símbolos (ASCII), desenhadas só com código Python, com abertura e laço perfeito, e grava em vídeo 4K e Full HD para wallpaper. Use quando pedirem uma cena, paisagem, criatura ou wallpaper animado em ASCII/caracteres, uma variação de cena pronta (fênix, ronin, dragão, templo e outras) ou uma abertura para uma cena. Para animar uma foto ou imagem existente em um site, use imagem-ascii.
---

# Cenas em ASCII

A cena é um arquivo Python com fórmulas. O motor desenha os quadros, troca cada ponto por um caractere e grava o vídeo. Não use imagens prontas nem IA geradora de imagem. Fale em linguagem simples: quem pede pode não programar.

## Passos

1. **Confira o computador:** `python <skill>/codigo/criar.py checar`. Se faltar algo, diga o quê e peça autorização para instalar.
2. **Pasta de trabalho:** use a que a pessoa já tiver (contém `codigo/criar.py`). Se não houver, crie uma fora da skill: `python <skill>/codigo/criar.py iniciar "PASTA"`. Arquivos existentes não são substituídos. Nunca trabalhe dentro da pasta da skill.
3. **Escolha o ponto de partida** na tabela abaixo e copie com outro nome, sem espaço nem acento. Não altere as cenas prontas sem pedido.
4. **Escreva a cena** seguindo o contrato. Leia o arquivo copiado e, para os detalhes das funções, `motor.py`.
5. **Prévia:** em `PASTA/codigo`, rode `python criar.py previa NOME`. Abra `PASTA/previas/folha_NOME.png`, corrija o que estiver fraco e repita.
6. **Mostre a prévia à pessoa** e espere a aprovação antes de gravar, salvo se ela já pediu o vídeo pronto.
7. **Vídeo:** `python criar.py video NOME` (alguns minutos; rode em segundo plano). Sai em `PASTA/videos/novos`. Gravar de novo substitui o vídeo de mesmo nome.
8. **Leia a conferência:** `abre`, `volta` e `fecha` devem ficar perto de `viz`; quadros `OK`; `inversoes fortes/s` até 3. Se não, corrija e grave de novo.

## Ponto de partida

| Pedido | Copie |
|---|---|
| Paisagem, céu, clima | `modelo_pintura.py` (mínimo), `trem.py`, `vulcao.py` |
| Pessoa em silhueta | `ronin.py` |
| Lugar que muda de estação ou luz | `templo.py` |
| Criatura ou objeto 3D | `modelo_3d.py` (mínimo), `fenix.py` |
| Seres na água, transparência | `medusas.py`, `carpas.py` |
| Máquina, engrenagens | `astro.py` |
| Construção ou terreno 3D | `ilha.py` |
| Espaço, luz curvada | `buraco.py` |

`dragao`, `beco`, `farol` e `guardiao` usam um sistema mais antigo: não servem de modelo para cópia. `motor.py` depende de `farol.py` e `guardiao.py`; mantenha os dois.

## Contrato de uma cena

- `NQ`: quadros do laço, 30 por segundo, mínimo 180. `TIPO`: `'P'` (pintura, 216x384) ou `'T'` (3D, 648x1152).
- `cena(t,tau)` devolve imagem float32 RGB, de 0 a cerca de 1, no tamanho do tipo.
- **Laço:** `t` vai de 0 a 1 e o fim emenda com o começo. Só ciclos inteiros: `np.sin(3*f)` com `f=TAU*t`, nunca `2.5*f`. Para deslocar ruído, `NN*t`.
- **Abertura:** `tau` vai de 0 a 6 segundos durante o fim do laço; depois vale 99. Tudo termina antes de `tau=6`, quando a imagem já é a do laço.
- **`Tela` (3D):** `sup` superfície, `fio` linha, `nuvem` pontos com luz, `ponto` partículas. `b` é o segundo em que o elemento nasce, até 4.8. `soma=True` deixa transparente.
- Sorteios só com semente fixa e um gerador separado para a abertura, para não mudar o laço.
- Antes de potência fracionada, use `sen()` ou `np.maximum(...,0)`: negativos pequenos viram NaN.

## Qualidade

- A abertura conta algo da própria cena (cinzas viram fênix, um golpe revela o ronin). Evite só escurecer e clarear.
- Um assunto grande e legível, fundo escuro, poucas cores fortes e movimento em três camadas: assunto, ambiente e partículas.
- Pessoas em silhueta. Rosto, mãos e expressão ficam fracos só com fórmulas; avise em vez de prometer.
- No máximo três clarões por segundo, por causa de pessoas fotossensíveis.
- Cenas e personagens originais. Referências servem para estudar a técnica, não para copiar código, cena ou personagem de outra pessoa.
- Publicar ou enviar o resultado só com autorização.
