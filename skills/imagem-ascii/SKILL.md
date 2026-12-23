---
name: imagem-ascii
description: Transforma qualquer imagem em animação ASCII para site (HTML/JS sem dependências), a partir de uma receita JSON com efeitos por região (vento, água, brilho, fumaça, piscar, pulsar, flutuar), partículas, reação ao mouse, entrada e rolagem. Use quando pedirem para animar uma imagem em ASCII/caracteres, criar fundo ou topo animado de página nesse estilo, ou ajustar uma animação já feita com esta skill.
---

# Imagem ASCII animada

Regra central: a IA só escreve a **receita**. Quem gera a animação é o código. Nunca escreva o HTML à mão nem edite arquivos gerados; para mudar algo, mude a receita e gere de novo.

## Passos

1. Crie uma pasta para o trabalho, fora desta skill, com a imagem e `receita.json`. Olhe a imagem para achar as regiões.
2. Traduza o pedido usando só os campos abaixo. O que a pessoa não pediu fica no padrão; não invente efeitos.
3. Gere: `python <skill>/scripts/gerar.py receita.json --saida saida`
   - `ERRO:` diz o campo a corrigir. Não contorne a validação.
4. Abra `saida/previa.png` (quadros em 0 s, 1 s e 2,5 s) e confira se cada efeito caiu no lugar certo e se a imagem continua legível. Se não, ajuste a receita e repita.
5. Entregue `pagina.html` (prévia), `trecho.html` (colar no site) e `receita.json`.
6. Colocar em um site ou repositório só com autorização de quem pediu.

## Receita

```json
{
  "imagem": "foto.png",
  "colunas": 130,
  "efeitos": [
    {"tipo": "agua", "forca": 1, "velocidade": 1,
     "onde": [{"retangulo": [0, 60, 100, 100]}],
     "exceto": [{"elipse": [20, 70, 10, 15]}]}
  ],
  "particulas": "neve",
  "mouse": true
}
```

| Campo | Valores | Padrão |
|---|---|---|
| `colunas` | 40 a 240; mais = mais detalhe e mais peso | 130 |
| `efeitos` | até 7; `forca` 0 a 3, `velocidade` 0.1 a 4 | nenhum |
| `particulas` | `neve`, `chuva`, `folhas`, `vagalumes` | nenhuma |
| `quantidade` | 0.1 a 3 (partículas) | 1 |
| `mouse` | caracteres se afastam do cursor | true |
| `entrada` | imagem se forma ao carregar (1,2 s) | false |
| `rolagem` | imagem se desfaz ao rolar a página | false |
| `fundo` | cor da `pagina.html` e da prévia | `#0a0d12` |

Regiões, em % da imagem (0 a 100, a partir do canto superior esquerdo). `onde` soma as regiões e `exceto` subtrai:
- `{"tudo": true}`
- `{"retangulo": [esquerda, topo, direita, base]}`
- `{"elipse": [centro x, centro y, raio x, raio y]}`
- `{"poligono": [[x, y], ...]}`
- `{"mascara": "arquivo.png"}` (branco = dentro)
- Em qualquer uma, `"cor": "#3a7bd5", "tolerancia": 60` limita aos pontos parecidos com a cor.

## Do pedido para o efeito

| A pessoa diz | Use |
|---|---|
| folhas, cabelo, tecido, bandeira | `vento` |
| lago, mar, reflexo | `agua` |
| luzes, estrelas, janelas | `brilho` |
| fumaça, vapor, névoa, fogo | `fumaca` |
| tela com defeito, neon falhando | `piscar` |
| respirar, pulsar, chamar atenção | `pulsar` |
| personagem ou objeto flutuando | `flutuar` |
| devagar / rápido | `velocidade` 0.5 / 2 |
| sutil / forte | `forca` 0.5 / 2 |

Em `piscar`, mantenha `velocidade` até 1: piscadas rápidas fazem mal a pessoas fotossensíveis.

Limite: os efeitos deformam e iluminam a imagem; não criam partes novas. Andar ou virar a cabeça exige vídeo, vários quadros ou uma cena programada. Diga isso em vez de improvisar.

## Efeito que não existe

Só com pedido claro e sem combinação que resolva. Acrescente uma função em `EFEITOS` (`scripts/motor.js`), usando apenas `x, y, t, F`, `h()` e `sen()`: nunca `Math.random`, `Date` ou rede. Depois:
1. `python testes/testar.py`: só o efeito novo pode falhar, e apenas em "iguais à referência".
2. Se outro efeito mudou, o motor quebrou algo: corrija. Não atualize a referência para esconder isso.
3. `python testes/testar.py --atualizar` e acrescente o efeito às tabelas acima.

## Editor visual

Para a pessoa pintar as regiões: `python <skill>/scripts/gerar.py --editor ARQUIVO.html`. Usa o mesmo motor, mas exporta direto o código, sem receita.

## O que é garantido

Mesma imagem, mesma receita e mesma versão da skill geram o mesmo arquivo, byte a byte (compare o `sha256`). Cada quadro depende só da receita e do tempo, fora a interação do mouse e da rolagem. Requer Python com Pillow e Node.
