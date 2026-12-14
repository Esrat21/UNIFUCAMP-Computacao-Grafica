# Aula 02 · Pixels e imagens em Python

**Computação Gráfica com Python · UNIFUCAMP**

Na Aula 01, vimos que uma imagem raster pode ser descrita como uma grade de pixels. Nesta aula, vamos abrir uma imagem em Python, descobrir onde cada cor está na matriz, alterar um pixel e uma região e conferir o resultado em um PNG.

O trabalho desta aula é com a **representação da imagem**. As primitivas e a rasterização 2D vêm na próxima aula.

**Apoio visual.** A apresentação está disponível em [PowerPoint](apresentacao.pptx).

## Objetivos

- Relacionar a posição visual `(x, y)` à leitura `imagem[y, x]`.
- Distinguir o tamanho do arquivo em pixels, `(largura, altura)`, do formato do array RGB, `(altura, largura, 3)`.
- Interpretar os três canais RGB e trabalhar com valores de 0 a 255.
- Alterar um pixel e uma região sem sobrescrever o original.
- Exportar o resultado como PNG e verificar se o arquivo contém as alterações.

## Antes da aula

Use um notebook Python no Google Colab ou no Jupyter. No Colab, comece testando os imports. Se faltar algum pacote em um notebook, execute `%pip install numpy pillow matplotlib` em uma célula separada. Para instalar em um ambiente Python local, use o comando abaixo no terminal do ambiente.

```bash
python -m pip install numpy pillow matplotlib
```

As células abaixo funcionam em ordem. A própria aula gera o arquivo de entrada, então ninguém precisa baixar uma imagem. O primeiro bloco que cria a paisagem é apenas preparação do exemplo. Pode deixá-lo pronto para a turma e começar a explicação pela leitura do PNG.

| Parte | Tempo sugerido | O que observar |
| --- | ---: | --- |
| Retomada e primeira matriz | 20 min | A turma identifica linha e coluna antes de executar |
| Abertura do PNG e leitura dos canais | 25 min | A turma explica a ordem da largura e da altura |
| Edição e exportação guiadas | 35 min | A turma prevê a região alterada e confere o arquivo |
| Desafio individual e fechamento | 20 min | A turma entrega o par de PNGs e justifica os índices |

## 1. A primeira imagem tem 15 pixels

No quadro, desenhe 3 linhas e 5 colunas. Numere linhas e colunas a partir de zero. Peça que a turma encontre a posição `(x=3, y=1)` antes de revelar o valor.

| Linha y e coluna x | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 64 | 128 | 192 | 255 |
| 1 | 255 | 192 | 128 | **64** | 0 |
| 2 | 0 | 128 | 255 | 128 | 0 |

Em cinza de 8 bits, cada posição guarda um número. Neste exemplo, 0 é preto e 255 é branco. Na convenção usada na aula, a origem fica no canto superior esquerdo, `x` cresce para a direita e `y` para baixo. O NumPy recebe os índices na ordem **linha, coluna**.

```python
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

cinza = np.array([
    [0, 64, 128, 192, 255],
    [255, 192, 128, 64, 0],
    [0, 128, 255, 128, 0],
], dtype=np.uint8)

print(cinza.shape)  # (3, 5)
print(cinza[1, 3])   # 64

fig, ax = plt.subplots(figsize=(5, 3))
ax.imshow(cinza, cmap="gray", vmin=0, vmax=255,
          origin="upper", interpolation="nearest")
ax.set_xticks(range(5))
ax.set_yticks(range(3))
ax.set(xlabel="x (coluna)", ylabel="y (linha)")
plt.show()
```

**O que mostrar.** A ampliação deixa cada célula visível. `interpolation="nearest"` mantém as transições com aparência de blocos na visualização. Isso não altera os valores do array.

## 2. Prepare e abra o PNG da aula

Execute a preparação abaixo uma vez no notebook. Ela cria uma paisagem de 48 × 32 pixels. A imagem não depende de internet ou de arquivos da turma.

```python
from PIL import ImageDraw

BASE = "paisagem_original.png"

paisagem = Image.new("RGB", (48, 32), (24, 40, 64))
desenho = ImageDraw.Draw(paisagem)
desenho.ellipse((34, 2, 44, 12), fill=(255, 195, 108))
desenho.polygon([(0, 24), (11, 11), (24, 24),
                 (34, 13), (47, 22), (47, 31), (0, 31)],
                fill=(56, 79, 114))
desenho.polygon([(0, 26), (13, 18), (24, 24),
                 (33, 19), (47, 25), (47, 31), (0, 31)],
                fill=(43, 106, 105))
desenho.rectangle((0, 27, 47, 31), fill=(29, 62, 76))
desenho.line([(24, 31), (31, 27), (38, 26)],
             fill=(242, 164, 94), width=2)
paisagem.save(BASE)
```

Agora começa a manipulação da imagem. Pillow abre o arquivo. NumPy transforma a imagem em um array que podemos indexar e modificar. Matplotlib mostra o resultado.

```python
with Image.open(BASE) as arquivo:
    original = arquivo.convert("RGB")
    img = np.array(original)

print(original.size)  # (48, 32)
print(img.shape)      # (32, 48, 3)
print(img.dtype)      # uint8
print(tuple(img[3, 5].tolist()))  # (24, 40, 64)
```

| Expressão | Resultado | Como ler |
| --- | --- | --- |
| `original.size` | `(48, 32)` | 48 pixels de largura, 32 de altura |
| `img.shape` | `(32, 48, 3)` | 32 linhas, 48 colunas, 3 canais |
| `img[3, 5]` | `[24, 40, 64]` | Cor na linha 3, coluna 5 |
| `img[3, 5, 2]` | `64` | Componente azul dessa cor |

**O que mostrar.** São 1.536 pixels. Cada pixel RGB guarda três componentes. No array desta aula, cada componente está em um inteiro sem sinal de 8 bits, de 0 a 255. Os índices de canal são 0 para vermelho, 1 para verde e 2 para azul. O terceiro eixo do array indica **canais**, não profundidade espacial.

## 3. Veja a imagem e os canais

```python
fig, eixos = plt.subplots(1, 4, figsize=(12, 3))

eixos[0].imshow(img, origin="upper", interpolation="nearest")
eixos[0].set_title("Imagem RGB")

for i, nome in enumerate(["Vermelho", "Verde", "Azul"]):
    canal = img[:, :, i]
    eixos[i + 1].imshow(canal, cmap="gray", vmin=0, vmax=255,
                        origin="upper", interpolation="nearest")
    eixos[i + 1].set_title(nome)

for eixo in eixos:
    eixo.axis("off")

fig.tight_layout()
plt.show()
```

**O que perguntar.** Por que o painel chamado “Vermelho” aparece em preto e branco? O painel mostra a **intensidade do componente vermelho**, não a foto tingida de vermelho. A mesma escala de 0 a 255 nos três painéis torna os tons comparáveis.

## 4. Mude um pixel sem perder o original

```python
editada = img.copy()
rosa = (255, 80, 130)

x, y = 5, 3
editada[y, x] = rosa

print(tuple(img[y, x].tolist()))      # (24, 40, 64)
print(tuple(editada[y, x].tolist()))  # (255, 80, 130)
```

**O que mostrar.** Escreva primeiro `(x, y) = (5, 3)` e depois `editada[3, 5]`. Proponha trocar os índices no quadro e peça que a turma aponte o pixel que mudaria. Explique que `editada = img` criaria outro nome para o mesmo array, não uma segunda imagem independente.

### Amplie a área em torno do pixel

```python
fig, eixos = plt.subplots(1, 2, figsize=(8, 4))

for eixo, matriz, titulo in zip(
    eixos, (img, editada), ("Original", "Pixel alterado")
):
    recorte = matriz[0:8, 0:12]
    eixo.imshow(recorte, origin="upper", interpolation="nearest")
    eixo.set_title(titulo)
    eixo.set_xticks(range(12))
    eixo.set_yticks(range(8))

fig.tight_layout()
plt.show()
```

O recorte tem 8 linhas e 12 colunas. Ele só serve para inspecionar a alteração. A imagem completa continua com 48 × 32 pixels.

## 5. Pinte uma região usando fatiamento

```python
turquesa = (86, 221, 201)
editada[4:10, 6:16] = turquesa
```

| Fatiamento | Seleção |
| --- | --- |
| Linhas `4:10` | 4, 5, 6, 7, 8 e 9 |
| Colunas `6:16` | 6 até 15 |
| Total selecionado | 6 × 10 = 60 pixels |
| Último pixel incluído | `(x=15, y=9)` |
| Primeiro x excluído à direita | 16 |

**O que perguntar.** A linha 10 é pintada? E a coluna 16? O início entra e o fim fica de fora. O trio RGB é atribuído a todos os pixels da região. O pixel rosa está fora dela, então as duas alterações coexistem.

```python
fig, eixos = plt.subplots(1, 2, figsize=(9, 4))
for eixo, matriz, titulo in zip(
    eixos, (img, editada), ("Original", "Editada")
):
    eixo.imshow(matriz, origin="upper", interpolation="nearest")
    eixo.set_title(titulo)
    eixo.axis("off")

fig.tight_layout()
plt.show()
```

## 6. Exporte o PNG e confira

Salve o array, não a captura do gráfico. O Matplotlib mostra os pixels para inspeção. Pillow grava os dados da imagem com sua resolução original.

```python
SAIDA = "paisagem_editada.png"
Image.fromarray(editada).save(SAIDA)

with Image.open(SAIDA) as arquivo:
    reaberta = np.array(arquivo.convert("RGB"))

assert reaberta.shape == img.shape
assert np.array_equal(reaberta, editada)

mudou = np.any(img != reaberta, axis=2)
print("Pixels alterados:", np.count_nonzero(mudou))  # 61
```

**O que mostrar.** `axis=2` junta a comparação dos canais em uma resposta por pixel. O original e a versão editada têm o mesmo tamanho. Na configuração proposta, os 60 pixels do retângulo e o pixel rosa mudam de cor de fato.

No Colab, abra o painel **Arquivos** e baixe o PNG original e o editado. No Jupyter ou em um script local, procure os arquivos na pasta de execução.

## Desafio individual

Parta de uma **nova cópia** do original. A resolução final deve continuar 48 × 32. Faça as mudanças por índices, sem usar ferramentas prontas de desenho nesta etapa.

1. Pinte o pixel `(x=4, y=5)` com RGB `(255, 220, 70)`.
2. Pinte de lilás `(168, 118, 255)` uma região de 9 × 5 pixels cujo canto superior esquerdo é `(x=29, y=18)`. Escreva os dois intervalos antes de executar.
3. Salve como `paisagem_desafio.png`. Reabra o arquivo e compare com o original. Entregue o PNG original, o PNG do desafio e uma explicação curta da ordem dos índices e de por que o fim do intervalo não entra.

### Critérios de conferência

- Coordenadas corretas. O ponto amarelo aparece em `(4, 5)`.
- Região correta. A seleção tem 9 colunas por 5 linhas, sem deslocamento.
- PNG verificável. Abre normalmente, mede 48 × 32 e o arquivo original permanece intacto.
- Explicação própria. O aluno diferencia `(x, y)`, `[y, x]` e o formato do array.

## Se algo der errado

| Sintoma | Primeira conferência |
| --- | --- |
| A alteração apareceu em outro lugar | Verifique se passou a linha `y` antes da coluna `x` |
| A região tem uma linha a menos | Lembre que o limite final do fatiamento não entra |
| A comparação não mostra diferença | Confirme se chamou `img.copy()` antes de editar |
| O Matplotlib mistura as cores dos pixels na ampliação | Use `interpolation="nearest"` |
| O arquivo não abre ou não aparece | Confirme o nome, a pasta de execução e se a célula de gravação rodou |
| A leitura tem quatro canais ou uma só matriz 2D | Confira se a imagem foi convertida para `RGB` antes de criar o array |

## Fechamento

Peça para cada aluno completar duas frases sem consultar o código. “Para acessar o pixel (7, 2), escrevo…” e “O formato (32, 48, 3) significa…”. No próximo encontro, essas mesmas regras servirão para decidir quais pixels acender ao desenhar primitivas sobre a grade.

## Referências

- [NumPy · Indexação e fatiamento de arrays](https://numpy.org/doc/stable/user/basics.indexing.html)
- [Pillow · Modos, tamanho e coordenadas](https://pillow.readthedocs.io/en/stable/handbook/concepts.html)
- [Matplotlib · Visualização com imshow](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.imshow.html)
