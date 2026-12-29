# Defeitos comuns: sintoma, causa e conserto

As figuras são uma cena pronta, estragada de propósito, com uma troca por vez. Esta é a versão certa:

![Base de lançamento com foguete, galpão, caixa e antena](../imagens/defeito_00_certo.png)

Procurem a figura parecida com o problema de vocês. Se nenhuma servir, tirem objetos da lista, um por vez, até o defeito sumir: o último que saiu é o suspeito.

## Malhas

### 1. Falta uma parede

![O galpão sem a parede da direita](../imagens/defeito_01_face_invertida.png)

- **Sintoma:** dá para ver através do objeto, ou uma face some conforme a câmera anda.
- **Causa:** a face está no sentido horário. `desenhar` acha que ela está de costas e pula.
- **Conserto:** inverter a ordem dos índices só daquela face. `conferir_malha` diz qual é: `galpão: a face 2 (2, 7, 6, 1) está no sentido contrário das vizinhas`.

### 2. O objeto do avesso

![O galpão visto por dentro](../imagens/defeito_02_malha_do_avesso.png)

- **Sintoma:** aparece o interior, e o lado claro fica trocado. O chão pode cintilar por baixo.
- **Causa:** todas as faces estão no sentido horário, ou a matriz tem uma escala negativa, que espelha a malha.
- **Conserto:** inverter todas as faces, com `[f[::-1] for f in faces]`, ou trocar a escala negativa por uma rotação.

## Lugar e câmera

### 3. O objeto afundou no chão

![A caixa com metade para baixo do piso](../imagens/defeito_03_enterrada.png)

- **Sintoma:** falta a parte de baixo. No caso contrário, o objeto flutua.
- **Causa:** `cubo()` tem a origem no centro. Com altura 0.9 e `y = 0`, metade fica abaixo do chão.
- **Conserto:** transladar em y pela metade da altura: `translacao(2.3, .45, 1.9)`. Se o piso tem espessura, contem a partir do topo dele.

### 4. O objeto foi parar em outro lugar

![A antena no alto do foguete](../imagens/defeito_04_ordem_das_matrizes.png)

- **Sintoma:** a posição não é a que vocês escreveram.
- **Causa:** `escala(...) @ translacao(...)`. A translação acontece primeiro e a escala multiplica o deslocamento. A antena deveria estar em x = 2.6 e foi para 2.6 × 0.05 = 0.13.
- **Conserto:** ler da direita para a esquerda: primeiro escala, depois rotação, por último translação. `translacao(...) @ rotacao_y(...) @ escala(...)`.

### 5. A cena ficou larga demais

![Foguete e caixa esticados na horizontal](../imagens/defeito_10_achatada.png)

- **Sintoma:** o que era redondo ficou oval, e o cubo parece um tijolo.
- **Causa:** a proporção passada para `perspectiva` não é a da imagem.
- **Conserto:** `perspectiva(MEU_CAMPO, largura / altura, .5, 30)`.

### 6. O chão some ou aparece onde não devia

![Câmera dentro da cena, com um pedaço do piso no horizonte](../imagens/defeito_13_atras_da_camera.png)

- **Sintoma:** falta o chão perto da câmera, surgem pedaços soltos, ou o programa para e avisa que há um vértice atrás da câmera.
- **Causa:** parte de um objeto está atrás da câmera. A divisão por w não funciona para esses pontos.
- **Conserto:** afastar a câmera e diminuir o campo, ou encurtar o objeto grande.

## Z-buffer

### 7. O que está atrás aparece na frente

![A aleta sobre a caixa e o galpão sobre o foguete](../imagens/defeito_05_sem_z.png)

- **Sintoma:** a imagem muda quando a ordem da lista muda.
- **Causa:** falta comparar o z, ou falta guardar o z depois de pintar.
- **Conserto:** as duas coisas em `triangulo`: `z < jz` no teste e `jz[ok] = z[ok]` antes de pintar. O `Quadro` é criado uma vez só, antes do laço dos objetos.

## Luz e tonalização

### 8. O redondo saiu em faixas

![Foguete com as faces aparentes](../imagens/defeito_06_facetado.png)

- **Sintoma:** dá para contar as faces de uma peça que deveria ser lisa.
- **Causa:** o objeto está com o modo `"constante"`.
- **Conserto:** `"phong"` ou `"gouraud"` para esse objeto. Nas caixas, mantenham a constante: com vértices compartilhados, Phong deixa o cubo com cara de sabonete.

### 9. Tudo branco

![Foguete e piso estourados](../imagens/defeito_07_estourada.png)

- **Sintoma:** áreas grandes sem nenhum detalhe, todas no branco ou em uma cor viva só.
- **Causa:** a soma passou de 1 e foi cortada. Aqui, `ka=.8` e `kd=1.0`.
- **Conserto:** começar com `ka + kd` perto de 1, como `ka=.35, kd=.7`, e só depois acrescentar o brilho.

## Textura

### 10. A textura está de cabeça para baixo

![A caixa com as setas para baixo](../imagens/defeito_08_textura_invertida.png)

- **Sintoma:** letras, setas ou janelas invertidas.
- **Causa:** os pares (u, v) começam pelo canto errado. O v cresce para cima, e as linhas da imagem crescem para baixo.
- **Conserto:** conferir a ordem dos cantos da face e a dos pares. Em `cubo()`, cada face lateral começa embaixo, à esquerda: `[(0, 0), (1, 0), (1, 1), (0, 1)]`.

### 11. A textura entorta no meio da face

![As juntas do piso quebradas e o círculo deformado](../imagens/defeito_09_sem_perspectiva.png)

- **Sintoma:** linhas retas quebram na diagonal da face. Em objetos pequenos quase não se vê, e no piso é evidente.
- **Causa:** o (u, v) foi misturado sem dividir por w.
- **Conserto:** usar a `triangulo` da Aula 15, com os pesos divididos por w e normalizados.

## Anti-serrilhado

### 12. Calculou 16 vezes mais e continua com degraus

![Bordas em degrau, mesmo com k = 4](../imagens/defeito_11_reducao_sem_media.png)

- **Sintoma:** a imagem com k = 4 é quase igual à imagem sem.
- **Causa:** a redução escolhe um pixel de cada bloco, com `[::k, ::k]` ou `NEAREST`, e joga os outros fora.
- **Conserto:** a média do bloco: `reshape(h, k, w, k, 3).mean(axis=(1, 3))`.

### 13. A cena encolheu para um canto

![A cena pequena, no alto à esquerda](../imagens/defeito_12_canto.png)

- **Sintoma:** com k = 1 está certo. Com k = 4, a cena ocupa um pedaço da imagem.
- **Causa:** `para_tela` recebeu 320 e 240, e o quadro tem 1280 × 960.
- **Conserto:** `para_tela(q.largura, q.altura)`.

## No caderno

| Sintoma | Causa | Conserto |
|---|---|---|
| Funciona para vocês e para em outra máquina | uma célula usa um nome criado em célula apagada, ou executada fora de ordem | reiniciar e executar tudo, do início ao fim |
| `FileNotFoundError` | o caderno abre uma imagem que não foi enviada junto | entregar a imagem na mesma pasta e abrir só pelo nome, sem `C:\Users\...` |
| Demora minutos | cálculo com k = 4 enquanto a cena ainda muda | k = 1 para montar, k = 3 ou 4 na versão final |
| A comparação não mostra diferença | recorte em uma área lisa | escolher uma borda inclinada, um objeto fino ou a textura ao longe |
