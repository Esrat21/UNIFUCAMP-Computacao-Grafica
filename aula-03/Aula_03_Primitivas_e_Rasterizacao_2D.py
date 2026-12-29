"""Aula 03: Primitivas gráficas e rasterização 2D. Versão em arquivo único do caderno."""

# Aula 03: Primitivas gráficas e rasterização 2D

from math import floor

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def ampliar(imagem, vezes):
    """Aumenta sem suavizar, para enxergar cada pixel."""
    return imagem.resize((imagem.width * vezes, imagem.height * vezes), Image.Resampling.NEAREST)

# Parte 1: a reta, pixel por pixel

fig, ax = plt.subplots(figsize=(7, 5))
ax.plot([2, 8], [2, 5], color="#C8321F", linewidth=2)
ax.scatter([2, 8], [2, 5], color="#C8321F", s=60, zorder=3)
ax.set(xlim=(-.5, 10.5), ylim=(7.5, -.5), xticks=range(11), yticks=range(8), aspect="equal")
ax.set_xticks(np.arange(-.5, 11), minor=True); ax.set_yticks(np.arange(-.5, 8), minor=True)
ax.grid(which="minor", color="#BBBBBB"); ax.tick_params(which="minor", length=0)
plt.show()

# 1.2. O algoritmo DDA

a, b = (2, 2), (8, 5)
dx, dy = b[0] - a[0], b[1] - a[1]
n = max(abs(dx), abs(dy))

print("passo   x     y    pixel")
for i in range(n + 1):
    x = a[0] + i * dx / n
    y = a[1] + i * dy / n
    print(f"  {i}   {x:4.1f}  {y:4.1f}   ({floor(x + 0.5)}, {floor(y + 0.5)})")

# 1.3. Exercício 1 (médio): escreva a função

def dda(a, b):
    pixels = []
    # Escreva aqui
    return pixels

print(dda((2, 2), (8, 5)))

def testar(funcao):
    casos = {
        "exemplo do quadro": ((2, 2), (8, 5), [(2, 2), (3, 3), (4, 3), (5, 4), (6, 4), (7, 5), (8, 5)]),
        "reta em pé":        ((3, 1), (3, 4), [(3, 1), (3, 2), (3, 3), (3, 4)]),
        "quase em pé":       ((2, 2), (4, 8), [(2, 2), (2, 3), (3, 4), (3, 5), (3, 6), (4, 7), (4, 8)]),
        "subindo na tela":   ((1, 6), (6, 2), [(1, 6), (2, 5), (3, 4), (4, 4), (5, 3), (6, 2)]),
        "um ponto só":       ((5, 5), (5, 5), [(5, 5)]),
    }
    for nome, (a, b, esperado) in casos.items():
        try:
            resposta = funcao(a, b)
        except ZeroDivisionError:
            resposta = "divisão por zero"
        print("certo " if resposta == esperado else "errado", "|", nome, "" if resposta == esperado else f"| veio {resposta}")

testar(dda)

def reta(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(abs(dx), abs(dy))
    if n == 0:
        return [a]
    return [(floor(a[0] + i * dx / n + 0.5), floor(a[1] + i * dy / n + 0.5)) for i in range(n + 1)]

grade = np.full((8, 11, 3), 255, dtype=np.uint8)
for x, y in reta((2, 2), (8, 5)):
    grade[y, x] = (22, 127, 156)          # linha, coluna: a regra da Aula 02

display(ampliar(Image.fromarray(grade), 40))

# Por que usar o eixo mais comprido?

def reta_errada(a, b):
    """Sempre anda no x, mesmo quando a reta é quase vertical."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return [(a[0] + i, floor(a[1] + i * dy / dx + 0.5)) for i in range(abs(dx) + 1)]

fig, eixos = plt.subplots(1, 2, figsize=(7, 4.5))
for ax, funcao, titulo in zip(eixos, (reta_errada, reta), ("andando no x", "andando no y")):
    quadro = np.full((11, 7, 3), 255, dtype=np.uint8)
    for x, y in funcao((2, 2), (4, 8)):
        quadro[y, x] = (22, 127, 156)
    ax.imshow(quadro); ax.set_title(titulo)
    ax.set_xticks(np.arange(-.5, 7), minor=True); ax.set_yticks(np.arange(-.5, 11), minor=True)
    ax.grid(which="minor", color="#BBBBBB"); ax.tick_params(which="minor", length=0)
plt.show()

# 1.4. A biblioteca escolhe os mesmos pixels?

def pixels_da_pillow(a, b, lado=12):
    quadro = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(quadro).line([a, b], fill=1)
    linhas, colunas = np.nonzero(np.array(quadro))
    return {(int(x), int(y)) for y, x in zip(linhas, colunas)}

pontos = [(x, y) for y in range(12) for x in range(12)]
iguais, diferentes = 0, []
for a in pontos:
    for b in pontos:
        if set(reta(a, b)) == pixels_da_pillow(a, b):
            iguais += 1
        else:
            diferentes.append((a, b))

total = len(pontos) ** 2
print(f"{iguais} de {total} retas com exatamente os mesmos pixels ({100 * iguais / total:.0f}%)")
print("exemplo diferente:", diferentes[0])
print("  nossa: ", sorted(reta(*diferentes[0])))
print("  Pillow:", sorted(pixels_da_pillow(*diferentes[0])))

def tem_empate(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(abs(dx), abs(dy))
    return any((2 * i * d) % n == 0 and (i * d) % n != 0 for i in range(n + 1) for d in (dx, dy))

assert all(tem_empate(a, b) for a, b in diferentes)
print("Todas as", len(diferentes), "diferenças são empates.")

# 1.5. Os degraus

pequena = Image.new("RGB", (18, 12), "white")
ImageDraw.Draw(pequena).line([(2, 2), (15, 8)], fill="#167F9C", width=1)

grande = Image.new("RGB", (18 * 4, 12 * 4), "white")
ImageDraw.Draw(grande).line([(2 * 4 + 2, 2 * 4 + 2), (15 * 4 + 2, 8 * 4 + 2)], fill="#167F9C", width=5)
suave = grande.resize((18, 12), Image.Resampling.BOX)

fig, eixos = plt.subplots(1, 2, figsize=(12, 4))
eixos[0].imshow(pequena, interpolation="nearest"); eixos[0].set_title("com degraus")
eixos[1].imshow(suave, interpolation="nearest"); eixos[1].set_title("com anti-aliasing")
plt.show()

# Parte 2: formas prontas

imagem = Image.new("RGB", (580, 160), "#FFFFFF")
desenho = ImageDraw.Draw(imagem)

desenho.line([(25, 125), (105, 35)], fill="#167F9C", width=6)
desenho.rectangle((135, 35, 220, 125), fill="#F2CB82", outline="#955E39", width=3)
desenho.ellipse((250, 35, 340, 125), fill="#75452E", outline="#4F3027", width=3)
desenho.polygon([(368, 125), (405, 28), (440, 125)], fill="#398F50")
desenho.arc((470, 35, 560, 125), 0, 90, fill="#C8321F", width=6)

display(imagem)

# 2.1. A elipse mora em uma caixa

def caixa_do_circulo(cx, cy, raio):
    return (cx - raio, cy - raio, cx + raio, cy + raio)

imagem = Image.new("RGB", (400, 160), "#FFFFFF")
desenho = ImageDraw.Draw(imagem)
desenho.rectangle((30, 25, 190, 135), outline="#A5B8BC")
desenho.ellipse((30, 25, 190, 135), outline="#75452E", width=5)

caixa = caixa_do_circulo(300, 80, 55)
desenho.rectangle(caixa, outline="#A5B8BC")
desenho.ellipse(caixa, fill="#C18B50", outline="#75452E", width=5)
display(imagem)

# Exercício 2 (fácil)

imagem = Image.new("RGB", (400, 200), "#FFFFFF")
desenho = ImageDraw.Draw(imagem)
# Escreva aqui

display(imagem)

# 2.2. No polígono, a ordem dos vértices importa

imagem = Image.new("RGB", (440, 180), "#FFFFFF")
desenho = ImageDraw.Draw(imagem)
desenho.polygon([(30, 30), (170, 30), (170, 150), (30, 150)], fill="#F2CB82", outline="#955E39", width=3)
desenho.polygon([(260, 30), (400, 30), (260, 150), (400, 150)], fill="#F2CB82", outline="#955E39", width=3)
display(imagem)

# 2.3. Como um polígono é preenchido

def preencher(vertices, largura, altura, cor):
    quadro = np.full((altura, largura, 3), 255, dtype=np.uint8)
    for y in range(altura):
        cruzamentos = []
        for (x0, y0), (x1, y1) in zip(vertices, vertices[1:] + vertices[:1]):
            if (y0 <= y) != (y1 <= y):                       # este lado cruza a linha y
                cruzamentos.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        cruzamentos.sort()
        for inicio, fim in zip(cruzamentos[::2], cruzamentos[1::2]):
            quadro[y, floor(inicio + 0.5):floor(fim + 0.5) + 1] = cor
    return quadro

seta = [(2, 2), (13, 7), (2, 12), (5, 7)]
display(ampliar(Image.fromarray(preencher(seta, 16, 15, (57, 143, 80))), 25))

# Parte 3: a ilha

imagem = Image.new("RGB", (640, 420), "#C9F1EB")
desenho = ImageDraw.Draw(imagem)

desenho.rectangle((0, 175, 639, 419), fill="#167F9C")      # mar
desenho.rectangle((0, 287, 639, 419), fill="#116582")      # mar mais fundo
desenho.ellipse((480, 41, 552, 113), fill="#FFD77D")       # sol: caixa quadrada

for x0, x1, y, cor in [(35, 112, 222, "#83D5D4"), (467, 560, 245, "#83D5D4"),
                       (24, 86, 367, "#4EB7C6"), (523, 604, 362, "#4EB7C6")]:
    desenho.line([(x0, y), (x1, y)], fill=cor, width=4)    # ondas

display(imagem)

# 3.2. Areia

desenho.ellipse((95, 278, 550, 393), fill="#1698A6")       # água rasa
desenho.ellipse((118, 292, 528, 377), fill="#D19354")      # lateral da areia
desenho.ellipse((118, 273, 528, 359), fill="#F2CB82")      # areia, um pouco mais alta
desenho.arc((139, 279, 505, 345), 15, 160, fill="#FFE5A8", width=4)

display(imagem)

# 3.3. Tronco

desenho.ellipse((283, 307, 389, 337), fill="#DBA761")      # sombra no chão

tronco = [(294, 322), (304, 271), (315, 222), (329, 177), (345, 136), (359, 105),   # subindo
          (373, 110), (360, 148), (346, 191), (334, 237), (324, 282), (322, 322)]   # descendo
desenho.polygon(tronco, fill="#955E39", outline="#71452F", width=3)

desenho.line([(313, 316), (322, 267), (333, 220), (347, 175), (364, 117)], fill="#D8A16B", width=5)
for p1, p2 in [((306, 294), (319, 299)), ((313, 262), (326, 267)), ((321, 232), (335, 236)),
               ((331, 202), (345, 207)), ((341, 172), (354, 177)), ((353, 144), (365, 149))]:
    desenho.line([p1, p2], fill="#71452F", width=3)

display(imagem)

# 3.4. Folhas

folhas = [
    ([(361, 113), (330, 92), (296, 79), (256, 79), (220, 93), (194, 117), (175, 148), (201, 130), (213, 133),
      (231, 115), (246, 119), (266, 105), (284, 111), (307, 101), (328, 111)],
     "#276F4C", [(360, 113), (308, 95), (263, 92), (220, 110), (184, 140)]),
    ([(362, 111), (343, 76), (315, 47), (277, 29), (242, 29), (220, 35), (255, 41), (263, 51), (283, 54),
      (292, 67), (313, 74), (317, 89), (343, 112)],
     "#409451", [(361, 110), (318, 64), (277, 43), (232, 35)]),
    ([(365, 111), (361, 78), (369, 46), (391, 23), (423, 12), (410, 32), (415, 43), (397, 55), (401, 67),
      (386, 82), (391, 98), (371, 119)],
     "#288452", [(366, 112), (379, 68), (410, 22)]),
    ([(370, 112), (406, 73), (442, 54), (480, 53), (516, 67), (550, 98), (513, 83), (500, 88), (476, 74),
      (455, 83), (433, 80), (416, 95), (397, 95), (380, 119)],
     "#398F50", [(371, 113), (427, 78), (477, 65), (540, 92)]),
    ([(369, 119), (409, 116), (447, 129), (480, 155), (499, 193), (470, 169), (457, 168), (440, 150),
      (426, 155), (408, 138), (392, 142), (372, 132)],
     "#226E4B", [(374, 123), (420, 129), (462, 151), (493, 185)]),
    ([(356, 117), (320, 123), (281, 142), (258, 172), (246, 201), (268, 180), (282, 176), (298, 158),
      (311, 160), (328, 144), (344, 145), (363, 130)],
     "#3E9658", [(357, 123), (315, 140), (280, 166), (252, 194)]),
]

def desenhar_folhas(desenho):
    for contorno, cor, nervura in folhas:
        desenho.polygon(contorno, fill=cor)
        desenho.line(nervura, fill="#83BE65", width=3)

sem_folhas = imagem.copy()       # guardamos para o experimento da próxima seção
desenhar_folhas(desenho)
display(imagem)

# 3.5. Cocos

def desenhar_cocos(desenho):
    for x0, y0, x1, y1 in [(332, 112, 361, 145), (365, 111, 395, 144), (350, 136, 379, 165)]:
        desenho.ellipse((x0, y0, x1, y1), fill="#75452E", outline="#4F3027", width=3)
        desenho.ellipse((x0 + 6, y0 + 5, x0 + 15, y0 + 12), fill="#C18B50")   # brilho

desenhar_cocos(desenho)
display(imagem)

# 3.6. E se os cocos viessem antes das folhas?

trocada = sem_folhas.copy()
d = ImageDraw.Draw(trocada)
desenhar_cocos(d)
desenhar_folhas(d)

fig, eixos = plt.subplots(1, 2, figsize=(13, 5))
recorte = (290, 60, 460, 190)
eixos[0].imshow(imagem.crop(recorte), interpolation="nearest"); eixos[0].set_title("folhas, depois cocos")
eixos[1].imshow(trocada.crop(recorte), interpolation="nearest"); eixos[1].set_title("cocos, depois folhas")
for ax in eixos: ax.axis("off")
plt.show()

# Parte 4: o seu elemento

minha_ilha = imagem.copy()
desenho = ImageDraw.Draw(minha_ilha)
# Escreva aqui

display(minha_ilha)

# Desafio para entregar

def conferir(imagem_final, arquivo):
    imagem_final.save(arquivo)
    with Image.open(arquivo) as aberto:
        salva = np.array(aberto.convert("RGB"))
    assert salva.shape == (420, 640, 3), "a imagem deve ter 640 x 420 pixels"
    assert np.array_equal(salva, np.array(imagem_final)), "o arquivo não é igual ao desenho"
    mudou = np.any(salva != np.array(imagem), axis=2)
    print("Arquivo conferido.", int(np.count_nonzero(mudou)), "pixels diferentes da ilha original.")

conferir(minha_ilha, "minha_ilha.png")

# Gabarito

# Exercício 1
def dda(a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    n = max(abs(dx), abs(dy))
    if n == 0:                    # os dois pontos são iguais: evita dividir por zero
        return [a]
    pixels = []
    for i in range(n + 1):        # n passos, n + 1 pixels
        x = a[0] + i * dx / n
        y = a[1] + i * dy / n
        pixels.append((floor(x + 0.5), floor(y + 0.5)))
    return pixels

testar(dda)

# Exercício 2: 200 - 60 = 140, 100 - 60 = 40, 200 + 60 = 260, 100 + 60 = 160
imagem_circulo = Image.new("RGB", (400, 200), "#FFF4D6")
ImageDraw.Draw(imagem_circulo).ellipse((140, 40, 260, 160), fill="#C8321F", outline="#1C1C1C", width=4)
display(imagem_circulo)

# Exercício 3
com_barco = imagem.copy()
desenho = ImageDraw.Draw(com_barco)
desenho.line([(108, 245), (108, 165)], fill="#4F3027", width=5)                       # mastro
desenho.polygon([(114, 168), (114, 236), (160, 236)], fill="#FFFFFF")                  # vela
desenho.polygon([(50, 245), (170, 245), (148, 270), (72, 270)], fill="#C8321F")        # casco por último, cobre a base do mastro
conferir(com_barco, "ilha_com_barco.png")
display(com_barco)
