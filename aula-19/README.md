# Aula 19: Devolutiva e revisão

Ligar defeitos de imagem à linha do código que os causou e resolver questões curtas sobre as aulas 11 a 16.

![A cena da feira com três defeitos](imagens/feira_com_defeitos.png)

Compare com a cena certa. Quantos defeitos você acha, e que linha abriria para cada um?

![A cena da feira sem defeitos](imagens/feira_certa.png)

| Arquivo | O que é |
|---|---|
| [Lista de revisão](materiais/lista_de_revisao.md) | 14 questões curtas, por tema. Também em [PDF](materiais/lista_de_revisao.pdf), para imprimir |
| [Slides](https://docs.google.com/presentation/d/16mA5Bc46tzbD35pZQ4DT0dAYxPWi0D3PJp9Lyp3Kozk/edit) | Apresentação da aula, no Google Slides |
| [Imagens](imagens) | A cena com e sem defeitos |

## Como estudar com a lista

1. Comece pelo tema em que a questão feita em aula travou.
2. Escreva a conta inteira, mesmo quando o resultado parecer óbvio.
3. Compare com a conta de um colega e procurem a primeira linha que não bate.
4. Refaça a questão no dia seguinte, sem olhar.

## Seis testes para achar um defeito

| O que se vê | Teste | O que deve acontecer |
|---|---|---|
| objeto no lugar errado | `aplicar(M, [(0, 0, 0)])` | o resultado é o ponto da translação |
| falta uma parede | desenhar com `so_frente=False` | a imagem não muda, se a malha é fechada |
| o que está atrás aparece na frente | desenhar com a lista invertida | a imagem não muda |
| cores que não existem na cena | `q.cor.max()` | no máximo 1, depois do `clip` |
| textura torcida | pintar um canto da textura | o canto aparece no vértice certo |
| a cena muda de lugar com k maior | desenhar com k = 1 e k = 2 | o conteúdo é o mesmo, e só as bordas mudam |

## Para consultar

- Azevedo, Conci e Vasconcelos: Renderização, com visibilidade, iluminação e texturas.
- SAGAH 2022, *Computação gráfica e processamento de imagens*: O processo de renderização, Sombreamento, Textura em objetos 3D e Serrilhado (*aliasing*).
