"""Aula 04: Transformações geométricas 2D. Versão em arquivo único do caderno."""

# Aula 04: Transformações geométricas 2D

from math import cos, sin, radians

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def mostrar(formas, largura, altura, passo=50):
    """Desenha formas em papel quadriculado, com o y para baixo.
    formas: lista de (pontos, cor). A origem é o ponto vermelho."""
    fig, ax = plt.subplots(figsize=(7, 7 * altura / largura))
    for pontos, cor in formas:
        ax.add_patch(plt.Polygon(pontos, facecolor=cor + "55", edgecolor=cor, linewidth=3))
    ax.scatter([0], [0], color="#C8321F", s=90, zorder=5, clip_on=False)
    ax.set(xlim=(-passo / 5, largura), ylim=(altura, -passo / 5), aspect="equal",
           xticks=range(0, largura + 1, passo), yticks=range(0, altura + 1, passo))
    ax.xaxis.tick_top(); ax.grid(color="#CCCCCC"); ax.set_axisbelow(True)
    plt.show()

# Parte 1: três regras

seta = [(30, 60), (90, 60), (90, 40), (130, 80), (90, 120), (90, 100), (30, 100)]

tx, ty = 200, 50
movida = [(x + tx, y + ty) for x, y in seta]

print("primeiro vértice:", seta[0], "->", movida[0])
mostrar([(seta, "#8A8A8A"), (movida, "#167F9C")], 400, 200)

# 1.2. Escala: multiplicar

quadrado = [(40, 30), (90, 30), (90, 80), (40, 80)]

sx, sy = 2, 2
ampliado = [(sx * x, sy * y) for x, y in quadrado]

mostrar([(quadrado, "#8A8A8A"), (ampliado, "#167F9C")], 250, 200)

# 1.3. Rotação: seno e cosseno

def girar(pontos, graus):
    t = radians(graus)
    return [(x * cos(t) - y * sin(t), x * sin(t) + y * cos(t)) for x, y in pontos]

barra = [(0, 0), (190, 0), (190, 14), (0, 14)]
mostrar([(girar(barra, 0), "#8A8A8A"), (girar(barra, 30), "#4EB7C6"), (girar(barra, 60), "#167F9C")], 250, 200)

# Exercício 1 (fácil): no papel

triangulo = [(10, 10), (40, 10), (10, 30)]

a = [(0, 0), (0, 0), (0, 0)]     # troque pelos seus valores
b = [(0, 0), (0, 0), (0, 0)]
c = [(0, 0), (0, 0), (0, 0)]

def conferir_papel(a, b, c):
    respostas = {
        "a": (a, [(x + 50, y + 20) for x, y in triangulo]),
        "b": (b, [(2 * x, 2 * y) for x, y in triangulo]),
        "c": (c, girar(triangulo, 90)),
    }
    for item, (sua, certa) in respostas.items():
        iguais = [bool(np.allclose(p, q)) for p, q in zip(sua, certa)]
        print(item, "| certo" if all(iguais) else f"| confira os vértices {[i + 1 for i, ok in enumerate(iguais) if not ok]}")

conferir_papel(a, b, c)

# Parte 2: uma matriz para cada regra

def translacao(tx, ty):
    return np.array([[1, 0, tx],
                     [0, 1, ty],
                     [0, 0, 1]], dtype=float)

def escala(sx, sy):
    return np.array([[sx, 0, 0],
                     [0, sy, 0],
                     [0, 0, 1]], dtype=float)

def rotacao(graus):
    t = radians(graus)
    return np.array([[cos(t), -sin(t), 0],
                     [sin(t),  cos(t), 0],
                     [0,       0,      1]], dtype=float)

def aplicar(M, pontos):
    """Aplica a matriz M a uma lista de pontos (x, y)."""
    colunas = np.array([[x, y, 1] for x, y in pontos], dtype=float).T   # um ponto por coluna
    resultado = M @ colunas
    return [(float(x), float(y)) for x, y in resultado[:2].T]           # descarta o 1

print(translacao(50, 20))
print(aplicar(translacao(50, 20), triangulo))

# 2.2. A ordem muda o resultado

def inteiros(pontos):
    return [(round(x), round(y)) for x, y in pontos]

ponto = [(10, 0)]
print("primeiro gira, depois move:", inteiros(aplicar(translacao(100, 0) @ rotacao(90), ponto)))
print("primeiro move, depois gira:", inteiros(aplicar(rotacao(90) @ translacao(100, 0), ponto)))

# 2.3. Exercício 2 (médio): girar em torno de um ponto

def em_torno(cx, cy, M):
    # Escreva aqui
    return M

quadrado = [(160, 60), (220, 60), (220, 120), (160, 120)]     # centro em (190, 90)
mostrar([(quadrado, "#8A8A8A"), (aplicar(em_torno(190, 90, rotacao(25)), quadrado), "#167F9C")], 300, 250)

def testar(funcao):
    casos = [
        ("o centro não sai do lugar", (190, 90), rotacao(25), [(190, 90)], [(190, 90)]),
        ("giro de 90 graus",          (190, 90), rotacao(90), [(220, 60)], [(220, 120)]),
        ("dobrar sem sair do lugar",  (190, 90), escala(2, 2), quadrado, [(130, 30), (250, 30), (250, 150), (130, 150)]),
        ("centro na origem",          (0, 0),    rotacao(90), [(10, 0)], [(0, 10)]),
    ]
    for nome, (cx, cy), M, entrada, esperado in casos:
        veio = aplicar(funcao(cx, cy, M), entrada)
        print("certo " if np.allclose(veio, esperado) else "errado", "|", nome,
              "" if np.allclose(veio, esperado) else f"| veio {inteiros(veio)}, esperado {esperado}")

testar(em_torno)

# 2.4. A promessa da Aula 03

tronco = [(294, 322), (304, 271), (315, 222), (329, 177), (345, 136), (359, 105),   # subindo
          (373, 110), (360, 148), (346, 191), (334, 237), (324, 282), (322, 322)]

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

cocos = [(332, 112, 361, 145), (365, 111, 395, 144), (350, 136, 379, 165)]

AO_PE = translacao(-308, -322)      # leva o pé do coqueiro até (0, 0)

def desenhar_coqueiro(desenho, M):
    M = M @ AO_PE                   # primeiro vai para a origem, depois obedece a M
    desenho.polygon(aplicar(M, tronco), fill="#955E39")
    for contorno, cor, nervura in folhas:
        desenho.polygon(aplicar(M, contorno), fill=cor)
        desenho.line(aplicar(M, nervura), fill="#83BE65", width=2)
    for x0, y0, x1, y1 in cocos:
        centro = ((x0 + x1) / 2, (y0 + y1) / 2)
        bola = [(centro[0] + 15 * cos(radians(a)), centro[1] + 16 * sin(radians(a))) for a in range(0, 360, 15)]
        desenho.polygon(aplicar(M, bola), fill="#75452E")

praia = Image.new("RGB", (640, 420), "#C9F1EB")
desenho = ImageDraw.Draw(praia)
desenho.rectangle((0, 250, 639, 419), fill="#167F9C")
desenho.rectangle((0, 330, 639, 419), fill="#F2CB82")

desenhar_coqueiro(desenho, translacao(560, 340) @ escala(-0.5, 0.5))   # espelhado e pequeno
desenhar_coqueiro(desenho, translacao(330, 352) @ escala(0.7, 0.7))
desenhar_coqueiro(desenho, translacao(120, 385))
display(praia)

# Parte 3: os moinhos

imagem = Image.new("RGB", (640, 420), "#CFE8F3")
desenho = ImageDraw.Draw(imagem)

desenho.ellipse((420, 40, 476, 96), fill="#FFD77D")
desenho.ellipse((-120, 236, 360, 476), fill="#9CC98A")
desenho.ellipse((270, 224, 770, 484), fill="#8BBE7A")
desenho.rectangle((0, 340, 639, 419), fill="#6FA85E")
desenho.polygon([(286, 419), (312, 352), (328, 352), (354, 419)], fill="#D8BC86")
display(imagem)

# 3.2. Torre em coordenadas locais

torre = [(-34, 0), (-22, -150), (22, -150), (34, 0)]
telhado = [(-30, -148), (0, -182), (30, -148)]
porta = [(-10, 0), (-10, -30), (10, -30), (10, 0)]
janela = [(-7, -95), (-7, -112), (7, -112), (7, -95)]

def desenhar_torre(desenho, M):
    desenho.polygon(aplicar(M, torre), fill="#E9E2D0", outline="#8C7A63", width=3)
    desenho.polygon(aplicar(M, telhado), fill="#B5523B")
    desenho.polygon(aplicar(M, porta), fill="#7A4E32")
    desenho.polygon(aplicar(M, janela), fill="#5C7C8A")

BASE = translacao(320, 352)
desenhar_torre(desenho, BASE)
display(imagem)

# 3.3. Uma pá

haste = [(-4, -8), (-4, -122), (4, -122), (4, -8)]
vela = [(4, -30), (4, -120), (28, -116), (28, -34)]
ripas = [[(4, -60), (28, -60)], [(4, -90), (28, -90)]]

def desenhar_pa(desenho, M):
    desenho.polygon(aplicar(M, haste), fill="#6B4A33")
    desenho.polygon(aplicar(M, vela), fill="#F6F1E4", outline="#8C7A63", width=2)
    for ripa in ripas:
        desenho.line(aplicar(M, ripa), fill="#8C7A63", width=2)

EIXO = BASE @ translacao(0, -160)

desenhar_pa(desenho, EIXO @ rotacao(20))
display(imagem)

errada = imagem.copy()
desenhar_pa(ImageDraw.Draw(errada), rotacao(20) @ EIXO)
display(errada)

# 3.4. Quatro pás com um laço

cubo = [aplicar(rotacao(45 * k), [(0, -14)])[0] for k in range(8)]

def desenhar_pas(desenho, M, angulo, quantas=4):
    for k in range(quantas):
        desenhar_pa(desenho, M @ rotacao(angulo + k * 360 / quantas))
    desenho.polygon(aplicar(M, cubo), fill="#C18B50", outline="#4F3027", width=2)

desenhar_pas(desenho, EIXO, 20)
display(imagem)

# 3.5. Um moinho inteiro em uma função

def desenhar_moinho(desenho, M, angulo, quantas=4):
    desenhar_torre(desenho, M)
    desenhar_pas(desenho, M @ translacao(0, -160), angulo, quantas)

desenhar_moinho(desenho, translacao(120, 240) @ escala(0.5, 0.5), angulo=0)
desenhar_moinho(desenho, translacao(520, 228) @ escala(0.42, 0.42), angulo=35)
display(imagem)

imagem.save("moinhos.png")
with Image.open("moinhos.png") as salva:
    assert salva.size == (640, 420)
    assert np.array_equal(np.array(salva), np.array(imagem))
print("moinhos.png salvo e conferido")

# Exercício 3 (médio): mude a cena

minha_cena = imagem.copy()
desenho = ImageDraw.Draw(minha_cena)
# Escreva aqui

display(minha_cena)

# Parte 4: as pás giram

quadros = []
for i in range(12):
    quadro = Image.new("RGB", (240, 260), "#CFE8F3")
    d = ImageDraw.Draw(quadro)
    d.rectangle((0, 232, 239, 259), fill="#6FA85E")
    desenhar_moinho(d, translacao(120, 240) @ escala(0.8, 0.8), angulo=7.5 * i)
    quadros.append(quadro)

quadros[0].save("moinho.gif", save_all=True, append_images=quadros[1:], duration=80, loop=0)

print("Abra o arquivo moinho.gif para ver a animação.")

# Desafio para entregar

minha_cena = Image.new("RGB", (640, 420), "#CFE8F3")
desenho = ImageDraw.Draw(minha_cena)

def desenhar_peca(desenho, M):
    pass     # escreva aqui

minha_cena.save("minha_cena.png")

# Para ir além: desfazer uma transformação

M = translacao(520, 228) @ escala(0.42, 0.42)
(x, y), = aplicar(np.linalg.inv(M), [(520, 200)])
print(f"em coordenadas locais: ({x:.0f}, {y:.0f})")
print("acertou a torre" if -28 <= x <= 28 and -150 <= y <= 0 else "errou")

# Gabarito

# Exercício 1
a = [(60, 30), (90, 30), (60, 50)]
b = [(20, 20), (80, 20), (20, 60)]
c = [(-10, 10), (-10, 40), (-30, 10)]
conferir_papel(a, b, c)

# Exercício 2: a matriz da direita age primeiro
def em_torno(cx, cy, M):
    return translacao(cx, cy) @ M @ translacao(-cx, -cy)

testar(em_torno)
mostrar([(quadrado, "#8A8A8A"), (aplicar(em_torno(190, 90, rotacao(25)), quadrado), "#167F9C")], 300, 250)

# Exercício 3: um quarto moinho de seis pás
solucao = imagem.copy()
desenho = ImageDraw.Draw(solucao)
desenhar_moinho(desenho, translacao(560, 400) @ escala(0.6, 0.6), angulo=10, quantas=6)
display(solucao)

# Item 3: lado a lado, normal e espelhado
par = Image.new("RGB", (560, 320), "#CFE8F3")
desenho = ImageDraw.Draw(par)
desenhar_moinho(desenho, translacao(140, 300), angulo=20)
desenhar_moinho(desenho, translacao(420, 300) @ escala(-1, 1), angulo=20)
display(par)
