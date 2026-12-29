"""Aula 01: Introdução à Computação Gráfica. Versão em arquivo único do caderno."""

# Aula 01: Introdução à Computação Gráfica

# 1. Uma imagem é uma tabela de números

import numpy as np
import matplotlib.pyplot as plt

def mostrar(imagem, titulo="", grade=True):
    """Mostra a imagem com cada pixel bem grande."""
    altura, largura = imagem.shape[:2]
    fig, ax = plt.subplots(figsize=(4.5, 4.5 * altura / largura + .4))
    ax.imshow(imagem, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    ax.set_title(titulo)
    if grade and largura <= 20:
        ax.set_xticks(range(largura)); ax.set_yticks(range(altura))
        ax.set_xticks(np.arange(-.5, largura), minor=True); ax.set_yticks(np.arange(-.5, altura), minor=True)
        ax.grid(which="minor", color="#999999", linewidth=.8); ax.tick_params(which="both", length=0)
    else:
        ax.axis("off")
    plt.show()

cinza = np.array([
    [  0, 128, 255],
    [255,   0, 128],   # mude aqui: troque o 0 do meio por 255
    [128, 255,   0],
], dtype=np.uint8)

mostrar(cinza, "3 linhas e 3 colunas")

# 2. Uma cor são três números

def mostrar_cor(r, g, b):
    quadro = np.zeros((1, 1, 3), dtype=np.uint8)
    quadro[0, 0] = (r, g, b)
    fig, ax = plt.subplots(figsize=(2.2, 2.2))
    ax.imshow(quadro); ax.axis("off"); ax.set_title(f"({r}, {g}, {b})")
    plt.show()

mostrar_cor(50, 180, 230)   # mude aqui

# Exercício 1 (fácil)

# Escreva aqui as suas três tentativas
mostrar_cor(255, 0, 0)

# 3. Quantos números cabem em uma foto?

telas = {"HD": (1280, 720), "Full HD": (1920, 1080), "QHD": (2560, 1440), "4K": (3840, 2160)}

for nome, (largura, altura) in telas.items():
    pixels = largura * altura
    megabytes = pixels * 3 / 1_000_000
    milhar = f"{pixels:,}".replace(",", ".")
    print(f"{nome:8} {largura} x {altura} = {milhar:>9} pixels, cerca de {megabytes:.0f} MB sem compressão")

print()
print("4K dividido por Full HD:", (3840 * 2160) / (1920 * 1080))

# 4. Onde fica cada pixel

imagem = np.full((4, 6, 3), 255, dtype=np.uint8)   # 4 linhas, 6 colunas, fundo branco

x, y = 3, 1
imagem[y, x] = (200, 50, 31)

mostrar(imagem, "pixel (3, 1)")

# Erro comum

# Esta parte falha de propósito, por isso fica comentada:
# x, y = 5, 1
# imagem[x, y] = (200, 50, 31)   # errado: deveria ser imagem[y, x]

# Exercício 2 (médio)

cantos = np.full((8, 8, 3), 255, dtype=np.uint8)
# Escreva aqui

mostrar(cantos, "quatro cantos")

# 5. Como um triângulo vira pixels

def lado(a, b, p):
    """Positivo se p está de um lado da reta que vai de a até b, negativo se está do outro."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

def dentro(p, a, b, c):
    s = [lado(a, b, p), lado(b, c, p), lado(c, a, p)]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)

def rasterizar(a, b, c, largura, altura):
    quadro = np.full((altura, largura, 3), 255, dtype=np.uint8)
    pintados = []
    for y in range(altura):
        for x in range(largura):
            if dentro((x, y), a, b, c):
                quadro[y, x] = (200, 50, 31)
                pintados.append((x, y))
    return quadro, pintados

# o triângulo do exercício feito em sala
A, B, C = (1, 1), (6.4, 2.2), (2.2, 4.8)
quadro, pintados = rasterizar(A, B, C, 8, 6)

mostrar(quadro, f"{len(pintados)} pixels")
print(pintados)
assert len(pintados) == 11

# Exercício 3 (médio)

# Escreva aqui

# 6. A caneca dos slides

#@title Funções da caneca (execute uma vez)
def unitario(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def modelo(lados=40):
    """Lista de vértices e lista de triângulos (três índices cada)."""
    vertices, triangulos = [], []
    perfil = [(0, 0), (.95, 0), (1, .1), (1, 2.2), (.9, 2.2), (.9, .15), (0, .15)]
    for raio, y in perfil:
        for i in range(lados):
            t = 2 * np.pi * i / lados
            vertices.append((raio * np.cos(t), y, raio * np.sin(t)))
    for j in range(len(perfil) - 1):
        for i in range(lados):
            a, b = j * lados + i, j * lados + (i + 1) % lados
            triangulos += [(a, a + lados, b), (b, a + lados, b + lados)]
    base, passos, volta = len(vertices), max(5, lados // 3), max(5, lados // 4)
    for i in range(passos + 1):
        t = -np.pi * .6 + 1.2 * np.pi * i / passos
        for j in range(volta):
            s = 2 * np.pi * j / volta
            r = .62 + .13 * np.cos(s)
            vertices.append((1 + r * np.cos(t), 1.12 + r * 1.05 * np.sin(t), .17 * np.sin(s)))
    for i in range(passos):
        for j in range(volta):
            a, b = base + i * volta + j, base + i * volta + (j + 1) % volta
            triangulos += [(a, a + volta, b), (b, a + volta, b + volta)]
    return np.array(vertices), np.array(triangulos)

def projetar(vertices, camera, largura, altura, zoom=2.6):
    """De 3D para a tela: devolve x, y e a distância até a câmera."""
    olho, alvo = np.array(camera, float), np.array((.15, 1.05, 0))
    frente = unitario(alvo - olho)
    direita = unitario(np.cross(frente, (0, 1, 0)))
    cima = np.cross(direita, frente)
    p = (vertices - olho) @ np.stack([direita, cima, frente]).T
    escala = zoom * altura / 2
    return np.stack([largura / 2 + escala * p[:, 0] / p[:, 2], altura / 2 - escala * p[:, 1] / p[:, 2], p[:, 2]], axis=1)

def desenhar(lados=40, cor=(204, 41, 26), camera=(-1.6, 3.1, 5.6), luz=(-.55, 1, .75), largura=330, altura=290, com_luz=True):
    vertices, triangulos = modelo(lados)
    tela = projetar(vertices, camera, largura, altura)
    imagem = np.full((altura, largura, 3), 255.)
    distancia = np.full((altura, largura), np.inf)          # z-buffer
    luz = unitario(np.array(luz, float))
    for tri in triangulos:
        a, b, c = tela[tri]
        x0, x1 = int(max(min(a[0], b[0], c[0]), 0)), int(min(max(a[0], b[0], c[0]) + 1, largura - 1))
        y0, y1 = int(max(min(a[1], b[1], c[1]), 0)), int(min(max(a[1], b[1], c[1]) + 1, altura - 1))
        area = lado(a, b, c)
        if abs(area) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        wa, wb, wc = lado(b, c, (X, Y)) / area, lado(c, a, (X, Y)) / area, lado(a, b, (X, Y)) / area
        z = 1 / (wa / a[2] + wb / b[2] + wc / c[2] + 1e-12)
        trecho = distancia[y0:y1 + 1, x0:x1 + 1]
        pinta = (wa >= 0) & (wb >= 0) & (wc >= 0) & (z < trecho)
        trecho[pinta] = z[pinta]
        p, q, r = vertices[tri]
        normal = unitario(np.cross(q - p, r - p))
        if normal @ (np.array(camera) - p) < 0:
            normal = -normal
        brilho = .3 + .75 * max(normal @ luz, 0) if com_luz else 1
        imagem[y0:y1 + 1, x0:x1 + 1][pinta] = np.clip(np.array(cor) * brilho, 0, 255)
    return imagem.astype(np.uint8), len(triangulos)

imagem, quantos = desenhar(
    lados=40,                  # mude aqui: 5, 8, 12, 80
    cor=(204, 41, 26),         # mude aqui: a cor da sua caneca
    camera=(-1.6, 3.1, 5.6),   # mude aqui: tente (4, 1, 4)
    luz=(-.55, 1, .75),        # mude aqui: tente (1, 0.2, 0.3)
)
mostrar(imagem, f"{quantos} triângulos")

# As etapas lado a lado

vertices, _ = modelo(40)
pontos = projetar(vertices, (-1.6, 3.1, 5.6), 330, 290)

fig, eixos = plt.subplots(1, 3, figsize=(13, 4))
eixos[0].scatter(pontos[:, 0], pontos[:, 1], s=3, color="#C8321F")
eixos[0].set(xlim=(0, 330), ylim=(290, 0), aspect="equal", title="vértices")
eixos[1].imshow(desenhar(com_luz=False)[0]); eixos[1].set_title("rasterização, sem luz")
eixos[2].imshow(desenhar()[0]); eixos[2].set_title("com luz")
for e in eixos: e.axis("off")
plt.show()

# Exercício 4 (desafio)

# Escreva aqui

# Gabarito

# Exercício 2
cantos = np.full((8, 8, 3), 255, dtype=np.uint8)
for x, y in [(0, 0), (7, 0), (0, 7), (7, 7)]:   # o último índice é 7, não 8
    cantos[y, x] = (200, 50, 31)
mostrar(cantos, "quatro cantos")

# Exercício 3
maior, pintados10 = rasterizar((10, 10), (64, 22), (22, 48), 80, 60)
mostrar(maior, f"{len(pintados10)} pixels")
