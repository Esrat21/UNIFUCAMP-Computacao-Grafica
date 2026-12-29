# Lista de revisão: aulas 11 a 16

**Computação Gráfica | UNIFUCAMP**

São 14 questões curtas, por tema. Faça no papel e escreva as contas, não só o resultado. Comece pelo tema em que você tem mais dúvida.

Lembretes: x para a direita, y para cima, z na direção de quem olha. No z-buffer, menor é mais perto.

## Visibilidade

**1.** Um telhado tem duas águas que se encontram na cumeeira, no ponto (0, 2, 0). A água da frente tem normal (0, 1, 1) e a de trás, (0, 1, −1).

a) Com o olho em (0, 5, 2), quais águas aparecem?

b) E com o olho em (0; 2,5; 6)?

c) Com o olho em z = 6, a partir de que altura as duas aparecem?

**2.** O algoritmo do pintor ordena as faces pela distância do centro até o olho. As distâncias são: chão 10,2; casa 13,0; poste 4,1.

a) Em que ordem ele desenha?

b) A casa está em cima do chão. O que aparece de errado na imagem?

c) Dê dois consertos possíveis.

**3.** Duas peças passam pelos mesmos cinco pixels. A peça A é desenhada primeiro.

| Pixel | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| z de A | 0,3 | 0,4 | 0,5 | 0,6 | 0,7 |
| z de B | 0,7 | 0,6 | 0,45 | 0,4 | 0,3 |

a) Que peça fica em cada pixel?

b) Que z fica guardado?

c) As peças se atravessam. Entre que pixels isso acontece?

**4.** Três objetos cobrem o mesmo pixel, nesta ordem: casa com z = 0,4, árvore com z = 0,7 e nuvem com z = 0,9. O que aparece no pixel em cada programa?

| Programa | O z-buffer começa em | O teste é |
|---|---|---|
| a | `np.inf` | `z < guardado` |
| b | `np.inf` | `z > guardado` |
| c | `-np.inf` | `z > guardado` |

## Luz

**5.** Um chão branco e fosco tem normal (0, 1, 0), ka = 0,1 e kd = 0,8. Calcule o tom para cada direção L da luz.

a) (0, 1, 0)

b) (0,6; 0,8; 0)

c) (1, 0, 0)

d) (0, −1, 0)

Por que c e d dão o mesmo tom?

**6.** Uma conta de luz deu tom 1,4 em um pixel e 0,6 no vizinho. O programa faz `(cor * 255).astype("uint8")`, sem cortar antes.

a) Que número é gravado em cada pixel?

b) Qual dos dois fica mais escuro na imagem? Qual deveria ficar?

## Tonalização

**7.** Os vértices de um triângulo têm tons 0,9, 0,3 e 0,3. Um pixel tem pesos 0,5, 0,25 e 0,25.

a) Que tom ele recebe com Gouraud?

b) Com tonalização constante, todos os pixels do triângulo têm o mesmo tom. Quantas vezes a luz é calculada?

c) O que seria misturado no lugar dos tons, com Phong?

**8.** Escolha o modo de tonalização e diga se as faces vizinhas usam a mesma normal no vértice ou normais separadas.

a) um dado

b) uma bola de gude

c) uma lata de refrigerante: a lateral e a tampa

## Textura

**9.** Uma textura tem quatro desenhos lado a lado, todos com a mesma largura. A face usa os vértices na ordem: embaixo à esquerda, embaixo à direita, em cima à direita, em cima à esquerda.

a) Escreva a lista uv para mostrar só o terceiro desenho.

b) Escreva a lista uv para mostrar os quatro, repetidos duas vezes na vertical.

**10.** Um pixel cai entre os centros de dois texels vizinhos, um com tom 0,2 e outro com tom 1,0. Com o filtro bilinear, ele leu 0,4.

a) A que fração do caminho entre os dois centros ele está, contando a partir do 0,2?

b) Que tom ele leria com o vizinho mais próximo?

**11.** Uma aresta do piso vai de u = 0 a u = 1. No meio dela, na tela, o programa certo lê u = 0,4. Um programa que mistura o u direto lê 0,5.

a) Que extremo está mais perto da câmera: u = 0 ou u = 1?

b) Em uma parede de frente para a câmera, com todos os pontos à mesma profundidade, os dois programas dão resultados diferentes?

## Serrilhado

**12.** A imagem final tem 320 × 240 pixels, e o seu computador aguenta calcular até 1 milhão de pixels por imagem.

a) Qual é o maior k possível?

b) Quantos pixels são calculados com esse k?

**13.** Uma textura tem 32 × 32 texels.

a) Quantos níveis tem o mipmap, contando o original, até chegar a 1 × 1?

b) Quantos texels eles somam?

c) Em que situação o nível 0 é a escolha certa?

## Leitura de imagens

**14.** Olhe as figuras.

![Uma feira com banca, jarro, guarda-sol e caixote](../imagens/lista_cena.png)

a) O caixote desta cena é um cubo, e o jarro é redondo. A imagem tem 960 × 720 pixels. O que está errado, e que linha do programa você abriria?

![Três recortes da mesma borda, marcados I, II e III](../imagens/lista_amostras.png)

b) Os três recortes usam k = 1, k = 2 e k = 4, fora de ordem. Qual é qual? Que pista você usou?
