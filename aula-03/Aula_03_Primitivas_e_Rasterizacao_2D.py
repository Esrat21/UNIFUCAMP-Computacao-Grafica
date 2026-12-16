# Aula 03: Primitivas e rasterização 2D

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from math import floor

LARGURA, ALTURA = 48, 32
FUNDO = (24, 40, 64)
BRANCO = (240, 249, 255)
AZUL = (86, 221, 201)
AMARELO = (255, 195, 108)
ROSA = (255, 104, 146)

def mostrar(img, titulo=""):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.imshow(img, interpolation="nearest", origin="upper")
    h, w = img.shape[:2]
    if w <= 12 and h <= 12:
        ax.set_xticks(range(w))
        ax.set_yticks(range(h))
        ax.set_xticks(np.arange(-.5, w, 1), minor=True)
        ax.set_yticks(np.arange(-.5, h, 1), minor=True)
        ax.grid(which="minor", color="#52677c", linewidth=1)
    ax.set(title=titulo, xlabel="x (coluna)", ylabel="y (linha)")
    plt.show()

def mini_tela():
    mini = np.zeros((6, 8, 3), dtype=np.uint8)
    mini[:] = FUNDO
    return mini

mini = mini_tela()
print(mini.shape)
mostrar(mini, "6 linhas, 8 colunas")

mini = mini_tela()
mini[2, 5] = ROSA
mostrar(mini, "Pixel (5, 2)")

# Complete: mini[y, x] = AMARELO
# mostrar(mini, "Minha alteração")

def tela():
    img = np.empty((ALTURA, LARGURA, 3), dtype=np.uint8)
    img[:] = FUNDO
    return img

def ponto(img, x, y, cor):
    h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        img[y, x] = cor
        return True
    return False

mini = mini_tela()
print(ponto(mini, 5, 3, ROSA))  # True
print(ponto(mini, 8, 3, ROSA))  # False: x máximo é 7
mostrar(mini, "Um ponto válido")

mini = mini_tela()
for x in range(1, 7):
    mini[3, x] = AZUL
mostrar(mini, "Linha horizontal")

mini = mini_tela()
for y in range(1, 5):
    mini[y, 5] = AZUL
mostrar(mini, "Linha vertical")

# mini = mini_tela()
# Escreva os dois laços e chame mostrar(mini).

x0, y0 = 2, 2
x1, y1 = 8, 5
dx = x1 - x0
dy = y1 - y0
n = max(abs(dx), abs(dy))
print("dx:", dx, "dy:", dy, "passos:", n)
print("incrementos:", dx/n, dy/n)

img = np.zeros((8, 12, 3), dtype=np.uint8)
img[:] = FUNDO
for i in range(n + 1):
    x = x0 + i * dx / n
    y = y0 + i * dy / n
    px = floor(x + 0.5)
    py = floor(y + 0.5)
    print(f"{i}: ({x:.1f}, {y:.1f}) -> ({px}, {py})")
    ponto(img, px, py, AMARELO)
mostrar(img, "Segmento DDA")

def pixels_dda(x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    n = max(abs(dx), abs(dy))
    if n == 0:
        return [(x0, y0)]

    pixels = []
    for i in range(n + 1):
        x = x0 + i * dx / n
        y = y0 + i * dy / n
        px = floor(x + 0.5)
        py = floor(y + 0.5)
        pixels.append((px, py))
    return pixels

def linha(img, x0, y0, x1, y1, cor):
    for x, y in pixels_dda(x0, y0, x1, y1):
        ponto(img, x, y, cor)

linhas = tela()
linha(linhas, 2, 2, 8, 5, AMARELO)
linha(linhas, 10, 10, 42, 22, AZUL)
linha(linhas, 42, 3, 10, 25, ROSA)
linha(linhas, 1, 28, 46, 28, BRANCO)
linha(linhas, 46, 2, 46, 25, BRANCO)
mostrar(linhas, "Vários segmentos com a mesma função")

# Confira sua previsão e desenhe aqui.

mini = mini_tela()
for y in range(1, 4):
    for x in range(2, 6):
        mini[y, x] = AZUL
mostrar(mini, "Retângulo 4 × 3")

mini2 = mini_tela()
mini2[1:4, 2:6] = AZUL
print("Resultados iguais?", np.array_equal(mini, mini2))
mostrar(mini2, "Preenchimento com fatiamento")

def retangulo(img, x, y, w, h, cor, preenchido=False):
    if w <= 0 or h <= 0:
        return
    if preenchido:
        altura, largura = img.shape[:2]
        x0, x1 = max(0, x), min(largura, x + w)
        y0, y1 = max(0, y), min(altura, y + h)
        if x0 < x1 and y0 < y1:
            img[y0:y1, x0:x1] = cor
    else:
        linha(img, x, y, x+w-1, y, cor)
        linha(img, x, y+h-1, x+w-1, y+h-1, cor)
        linha(img, x, y, x, y+h-1, cor)
        linha(img, x+w-1, y, x+w-1, y+h-1, cor)

retangulos = tela()
retangulo(retangulos, 4, 5, 15, 12, AZUL)
retangulo(retangulos, 25, 5, 15, 12, ROSA, True)
mostrar(retangulos, "Contorno e preenchimento")

# Experimente novos valores de x, y, w e h.

mini = np.zeros((9, 12, 3), dtype=np.uint8)
mini[:] = FUNDO
cx, cy, r = 5, 4, 3
for y in range(cy-r, cy+r+1):
    for x in range(cx-r, cx+r+1):
        d2 = (x-cx)**2 + (y-cy)**2
        if d2 <= r*r:
            ponto(mini, x, y, AMARELO)
mostrar(mini, "Disco: pontos dentro do raio")

def circulo(img, cx, cy, r, cor, preenchido=False):
    if r < 0:
        raise ValueError("Raio deve ser não negativo")
    limite_interno = max(0, r - 0.5)**2
    limite_externo = (r + 0.5)**2
    for y in range(cy-r, cy+r+1):
        for x in range(cx-r, cx+r+1):
            d2 = (x-cx)**2 + (y-cy)**2
            if preenchido:
                acende = d2 <= r*r
            else:
                acende = limite_interno <= d2 <= limite_externo
            if acende:
                ponto(img, x, y, cor)

circulos = tela()
circulo(circulos, 13, 15, 9, AMARELO)
circulo(circulos, 35, 15, 9, ROSA, True)
mostrar(circulos, "Contorno circular e disco")

# Teste dois raios diferentes.

MAR = (28, 111, 170)
ESPUMA = (130, 214, 229)
AREIA = (246, 211, 141)
AREIA_SOMBRA = (217, 170, 95)
TRONCO = (139, 90, 52)
TRONCO_LUZ = (193, 135, 78)
FOLHA = (37, 116, 59)
FOLHA_LUZ = (88, 178, 83)
COCO = (103, 62, 39)

cena = tela()
cena[:] = MAR
linha(cena, 3, 12, 12, 12, ESPUMA)
linha(cena, 34, 18, 44, 18, ESPUMA)
linha(cena, 1, 27, 6, 27, ESPUMA)
mostrar(cena, "1. Mar e ondas")

faixas = [
    (20, 16, 31),
    (21, 11, 36),
    (22, 8, 39),
    (23, 6, 41),
    (24, 5, 42),
    (25, 5, 42),
    (26, 7, 40),
    (27, 10, 37),
    (28, 15, 32)
]
for y, inicio, fim in faixas:
    linha(cena, inicio, y, fim, y, AREIA)
linha(cena, 15, 28, 32, 28, AREIA_SOMBRA)
mostrar(cena, "2. Ilha de areia")

linha(cena, 23, 24, 26, 9, TRONCO)
linha(cena, 24, 24, 27, 9, TRONCO)
linha(cena, 25, 24, 29, 9, TRONCO_LUZ)
mostrar(cena, "3. Tronco do coqueiro")

folhas = [
    ((27, 9), (18, 6), (10, 10)),
    ((27, 9), (20, 2), (15, 3)),
    ((27, 9), (30, 2), (36, 3)),
    ((27, 9), (36, 6), (43, 10)),
    ((27, 9), (17, 11), (12, 16)),
    ((27, 9), (35, 12), (39, 17))
]
for a, b, c in folhas:
    linha(cena, *a, *b, FOLHA)
    linha(cena, *b, *c, FOLHA)
    linha(cena, a[0], a[1]+1, b[0], b[1]+1, FOLHA_LUZ)
    linha(cena, b[0], b[1]+1, c[0], c[1]+1, FOLHA_LUZ)
mostrar(cena, "4. Folhas do coqueiro")

circulo(cena, 24, 10, 1, COCO, True)
circulo(cena, 29, 10, 1, COCO, True)
circulo(cena, 27, 13, 1, COCO, True)
ponto(cena, 24, 9, TRONCO_LUZ)
ponto(cena, 29, 9, TRONCO_LUZ)
ponto(cena, 27, 12, TRONCO_LUZ)
mostrar(cena, "5. Ilha com coqueiro e cocos")

# Personalize a cena antes de exportar.

assert pixels_dda(2, 2, 8, 5)[0] == (2, 2)
assert pixels_dda(2, 2, 8, 5)[-1] == (8, 5)
assert pixels_dda(4, 4, 4, 4) == [(4, 4)]
assert pixels_dda(8, 5, 2, 2) == pixels_dda(2, 2, 8, 5)[::-1]
teste = tela()
retangulo(teste, 3, 4, 6, 5, BRANCO, True)
assert np.count_nonzero(np.any(teste != FUNDO, axis=2)) == 30

Image.fromarray(cena).save("cena_primitivas.png")
with Image.open("cena_primitivas.png") as arquivo:
    reaberta = np.array(arquivo.convert("RGB"))
assert reaberta.shape == (32, 48, 3)
assert np.array_equal(cena, reaberta)
print("PNG verificado:", reaberta.shape)

desafio = tela()
# Complete usando retangulo, circulo e linha.
# mostrar(desafio, "Desafio")
# Image.fromarray(desafio).save("desafio_primitivas.png")
