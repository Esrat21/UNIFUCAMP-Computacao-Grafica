"""Aula 02: Pixels e imagens em Python. Versão em arquivo único do caderno."""

# Aula 02: Pixels e imagens em Python

# 1. Prepare o ambiente

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

BASE = Path("paisagem_original.png")
SAIDA = Path("paisagem_editada.png")

def mostrar(imagem, titulo="", ax=None):
    """Mostra cada pixel como um quadradinho, sem suavizar."""
    novo = ax is None
    if novo:
        _, ax = plt.subplots(figsize=(6, 4))
    ax.imshow(imagem, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
    ax.set_title(titulo)
    ax.locator_params(integer=True)      # só números inteiros nos eixos
    if novo:
        plt.show()

# 2. A primeira matriz

cinza = np.array([
    [  0,  64, 128, 192, 255],
    [255, 192, 128,  64,   0],
    [  0, 128, 255, 128,   0],
], dtype=np.uint8)

print(cinza[1, 3])   # linha 1, coluna 3
print(cinza.shape)   # (linhas, colunas)

mostrar(cinza, "cinza")

print(cinza[0, 4], cinza[2, 1])

# O tipo `uint8` só vai até 255

quase_branco = np.array([250], dtype=np.uint8)
print(quase_branco + 10)   # 250 + 10 = 260, mas 260 não cabe em 8 bits

# 3. Abra a paisagem

if not BASE.exists():
    paisagem = Image.new("RGB", (48, 32), (24, 40, 64))
    desenho = ImageDraw.Draw(paisagem)
    desenho.ellipse((34, 2, 44, 12), fill=(255, 195, 108))
    desenho.polygon([(0, 24), (11, 11), (24, 24), (34, 13), (47, 22), (47, 31), (0, 31)], fill=(56, 79, 114))
    desenho.polygon([(0, 26), (13, 18), (24, 24), (33, 19), (47, 25), (47, 31), (0, 31)], fill=(43, 106, 105))
    desenho.rectangle((0, 27, 47, 31), fill=(29, 62, 76))
    desenho.line([(24, 31), (31, 27), (38, 26)], fill=(242, 164, 94), width=2)
    paisagem.save(BASE)

with Image.open(BASE) as arquivo:
    original = arquivo.convert("RGB")   # garante três canais, mesmo se o PNG tiver transparência
    img = np.array(original)

print("Pillow:", original.size)   # (largura, altura)
print("NumPy: ", img.shape)       # (altura, largura, canais)

mostrar(img, "paisagem original")

# 4. Leia um pixel

x, y = 5, 3
print(img[y, x])          # três números: vermelho, verde, azul

vermelho, verde, azul = img[y, x]
print("vermelho:", vermelho, "verde:", verde, "azul:", azul)

# Exercício 1 (fácil)

# Escreva aqui

# Erro comum: trocar linha e coluna

# Esta parte falha de propósito, por isso fica comentada:
# print(img[39, 7])   # o sol está em x=39, y=7, então o certo é img[7, 39]

# 5. Separe os canais

fig, eixos = plt.subplots(2, 2, figsize=(9, 6.4))
mostrar(img, "RGB", eixos[0, 0])
mostrar(img[:, :, 0], "canal 0: vermelho", eixos[0, 1])
mostrar(img[:, :, 1], "canal 1: verde", eixos[1, 0])
mostrar(img[:, :, 2], "canal 2: azul", eixos[1, 1])
for ax in eixos.flat:
    ax.axis("off")
fig.tight_layout()
plt.show()

# 6. Mude um pixel e uma região

teste = img            # não é cópia: é outro nome para a mesma matriz
print(teste is img)

editada = img.copy()   # agora sim: uma matriz nova
print(editada is img)

# um pixel: x = 5, y = 3
editada[3, 5] = (255, 80, 130)

# uma região: linhas 4 a 9, colunas 6 a 15
editada[4:10, 6:16] = (86, 221, 201)

fig, eixos = plt.subplots(1, 2, figsize=(12, 4.2))
mostrar(img, "original", eixos[0])
mostrar(editada, "editada", eixos[1])
plt.show()

# Veja de perto

mostrar(editada[0:12, 0:20], "recorte: linhas 0 a 11, colunas 0 a 19")

# Exercício 2 (médio)

moldura = img.copy()
# Escreva aqui

mostrar(moldura, "moldura")

# 7. Salve e confira

Image.fromarray(editada).save(SAIDA)

with Image.open(SAIDA) as arquivo:
    reaberta = np.array(arquivo.convert("RGB"))

assert reaberta.shape == img.shape
assert np.array_equal(reaberta, editada)

mudou = np.any(img != reaberta, axis=2)      # verdadeiro onde algum canal mudou
alterados = int(np.count_nonzero(mudou))
print(alterados, "pixels alterados")
assert alterados == 61

# E se fosse JPEG?

Image.fromarray(editada).save("teste.jpg", quality=75)
with Image.open("teste.jpg") as arquivo:
    jpeg = np.array(arquivo)

diferentes = int(np.count_nonzero(np.any(jpeg != editada, axis=2)))
print(diferentes, "de", img.shape[0] * img.shape[1], "pixels ficaram diferentes")

# 8. Uma conta na imagem inteira

negativo = 255 - img
escura = img // 2
cinzas = (img @ [0.299, 0.587, 0.114]).astype(np.uint8)   # verde pesa mais, porque o olho é mais sensível a ele

fig, eixos = plt.subplots(1, 3, figsize=(15, 3.8))
mostrar(negativo, "255 - img", eixos[0])
mostrar(escura, "img // 2", eixos[1])
mostrar(cinzas, "tons de cinza", eixos[2])
plt.show()

# Clarear tem uma armadilha

errada = img + 80
certa = np.clip(img.astype(int) + 80, 0, 255).astype(np.uint8)

fig, eixos = plt.subplots(1, 2, figsize=(12, 4.2))
mostrar(errada, "img + 80", eixos[0])
mostrar(certa, "com clip", eixos[1])
plt.show()

print("sol original:", img[7, 39], "  errada:", errada[7, 39], "  certa:", certa[7, 39])

# Exercício 3 (médio)

noite = img.copy()
# Escreva aqui

mostrar(noite, "canto mais escuro")

# 9. Desafio para entregar

desafio = img.copy()
# Escreva aqui

# Gabarito

# Exercício 1
print("sol:    ", img[7, 39])
print("estrada:", img[28, 30])

# Exercício 2
moldura = img.copy()
branco = (255, 255, 255)
moldura[0, :] = branco
moldura[-1, :] = branco
moldura[:, 0] = branco
moldura[:, -1] = branco
mostrar(moldura, "moldura")
print(int(np.count_nonzero(np.any(moldura != img, axis=2))), "pixels: 2 x 48 + 2 x 32 - 4 cantos contados duas vezes")

# Exercício 3
noite = img.copy()
noite[0:10, 0:20] = noite[0:10, 0:20] // 2
mostrar(noite, "canto mais escuro")

# Desafio
desafio = img.copy()
desafio[5, 4] = (255, 220, 70)
desafio[18:23, 29:38] = (168, 118, 255)
Image.fromarray(desafio).save("paisagem_desafio.png")

with Image.open("paisagem_desafio.png") as arquivo:
    conferida = np.array(arquivo.convert("RGB"))
alterados = int(np.count_nonzero(np.any(conferida != img, axis=2)))
print(alterados, "pixels alterados")
assert alterados == 46
mostrar(desafio, "desafio")
