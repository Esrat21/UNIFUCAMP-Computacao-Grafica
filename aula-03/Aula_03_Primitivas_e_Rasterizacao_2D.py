# Aula 03: Primitivas e rasterização 2D

# 1. Prepare o ambiente e a tela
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

def tela():
    img = np.empty((ALTURA, LARGURA, 3), dtype=np.uint8)
    img[:] = FUNDO
    return img

def mostrar(img, titulo=""):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.imshow(img, interpolation="nearest", origin="upper")
    ax.set_title(titulo)
    ax.set(xlabel="x (coluna)", ylabel="y (linha)")
    plt.show()

img = tela()
print(img.shape)  # (32, 48, 3)

# 2. Desenhe um ponto com segurança
def ponto(img, x, y, cor):
    h, w = img.shape[:2]
    if 0 <= x < w and 0 <= y < h:
        img[y, x] = cor
        return True
    return False

pontos = tela()
assert ponto(pontos, 5, 3, ROSA)
assert not ponto(pontos, -1, 3, ROSA)
assert not ponto(pontos, 48, 3, ROSA)
mostrar(pontos, "Ponto (5, 3)")

# 3. Rasterize um segmento com DDA
def pixels_dda(x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    n = max(abs(dx), abs(dy))
    if n == 0:
        return [(x0, y0)]
    return [(floor(x0 + i * dx / n + 0.5),
             floor(y0 + i * dy / n + 0.5))
            for i in range(n + 1)]

def linha(img, x0, y0, x1, y1, cor):
    for x, y in pixels_dda(x0, y0, x1, y1):
        ponto(img, x, y, cor)

print(pixels_dda(2, 2, 8, 5))
# [(2, 2), (3, 3), (4, 3), (5, 4),
#  (6, 4), (7, 5), (8, 5)]
linhas = tela()
linha(linhas, 2, 2, 8, 5, AMARELO)
linha(linhas, 10, 10, 42, 22, AZUL)
linha(linhas, 42, 3, 10, 25, ROSA)
linha(linhas, 1, 28, 46, 28, BRANCO)
linha(linhas, 46, 2, 46, 25, BRANCO)
mostrar(linhas, "Segmentos DDA")

# 4. Construa retângulos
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

# 5. Rasterize círculos por distância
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

# 6. Combine as primitivas
cena = tela()
circulo(cena, 38, 7, 5, AMARELO, True)
retangulo(cena, 0, 26, 48, 6, AZUL, True)
retangulo(cena, 14, 14, 20, 12, BRANCO, True)
linha(cena, 12, 14, 24, 5, ROSA)
linha(cena, 24, 5, 35, 14, ROSA)
linha(cena, 12, 14, 35, 14, ROSA)
retangulo(cena, 22, 19, 5, 7, FUNDO, True)
retangulo(cena, 16, 17, 4, 4, AMARELO, True)
retangulo(cena, 28, 17, 4, 4, AMARELO, True)
mostrar(cena, "Cena de primitivas")

# 7. Confira e exporte o PNG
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
