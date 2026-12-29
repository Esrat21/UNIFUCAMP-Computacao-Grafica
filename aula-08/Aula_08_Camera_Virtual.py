"""Aula 08: Câmera virtual. Versão em arquivo único do caderno."""

# Aula 08: Câmera virtual

from math import cos, sin, tan, radians, pi

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

# ---------- Aula 05: transformações no espaço ----------
def translacao(tx, ty, tz):
    return np.array([[1, 0, 0, tx],
                     [0, 1, 0, ty],
                     [0, 0, 1, tz],
                     [0, 0, 0, 1]], dtype=float)

def escala(sx, sy, sz):
    return np.array([[sx, 0, 0, 0],
                     [0, sy, 0, 0],
                     [0, 0, sz, 0],
                     [0, 0, 0, 1]], dtype=float)

def rotacao_x(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[1, 0,  0, 0],
                     [0, c, -s, 0],
                     [0, s,  c, 0],
                     [0, 0,  0, 1]], dtype=float)

def rotacao_y(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[ c, 0, s, 0],
                     [ 0, 1, 0, 0],
                     [-s, 0, c, 0],
                     [ 0, 0, 0, 1]], dtype=float)

def homogeneas(pontos):
    """Acrescenta o 1 a cada ponto: de (n, 3) para (n, 4)."""
    pontos = np.asarray(pontos, dtype=float)
    return np.hstack([pontos, np.ones((len(pontos), 1))])

def aplicar(M, pontos):
    """Aplica M a cada ponto e divide pelo quarto número, o w."""
    r = homogeneas(pontos) @ M.T
    return r[:, :3] / r[:, 3:]

# ---------- Aula 06: malhas ----------
def cubo():
    """Lado 1, centro na origem."""
    v = np.array([(-.5, -.5,  .5), (.5, -.5,  .5), (.5, .5,  .5), (-.5, .5,  .5),
                  (-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5)])
    f = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]
    return v, f

def piramide():
    """Base 1 x 1 em y = 0, altura 1."""
    v = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (0, 1, 0)])
    return v, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]

def revolucao(perfil, n=24):
    """Gira o perfil [(raio, altura), ...] em torno do eixo y."""
    v = np.array([(r*cos(2*pi*k/n), y, -r*sin(2*pi*k/n)) for r, y in perfil for k in range(n)])
    f = [(i*n + k, i*n + (k+1) % n, (i+1)*n + (k+1) % n, (i+1)*n + k)
         for i in range(len(perfil) - 1) for k in range(n)]
    return v, f

def arestas(faces):
    """Cada aresta uma vez só, mesmo quando duas faces a dividem."""
    return sorted({tuple(sorted((f[i], f[(i+1) % len(f)]))) for f in faces for i in range(len(f))})

# ---------- Aula 07: projeções ----------
def paralela(largura, altura, perto, longe):
    return np.array([[2/largura, 0, 0, 0],
                     [0, 2/altura, 0, 0],
                     [0, 0, -2/(longe - perto), -(longe + perto)/(longe - perto)],
                     [0, 0, 0, 1]], dtype=float)

def perspectiva(campo, proporcao, perto, longe):
    """campo: ângulo vertical de visão, em graus. proporcao: largura / altura."""
    f = 1/tan(radians(campo)/2)
    return np.array([[f/proporcao, 0, 0, 0],
                     [0, f, 0, 0],
                     [0, 0, (longe + perto)/(perto - longe), 2*longe*perto/(perto - longe)],
                     [0, 0, -1, 0]], dtype=float)

def para_tela(largura, altura):
    """De -1..1, com y para cima, para pixels, com y para baixo."""
    return np.array([[largura/2, 0, 0, largura/2],
                     [0, -altura/2, 0, altura/2],
                     [0, 0, 1, 0],
                     [0, 0, 0, 1]], dtype=float)

# ---------- a cena: uma praça ----------
def casa():
    """Paredes de 2 x 1,4 x 2 e telhado de quatro águas: lista de (vértices, faces, cor)."""
    vc, fc = cubo()
    vp, fp = piramide()
    return [(aplicar(translacao(0, .7, 0) @ escala(2, 1.4, 2), vc), fc, (.93, .87, .74)),
            (aplicar(translacao(0, 1.4, 0) @ escala(2.4, 1.1, 2.4), vp), fp, (.72, .32, .23))]

def arvore():
    tronco, ft = revolucao([(.0, 0), (.14, 0), (.12, .7), (.0, .7)], 10)
    copa, fc = revolucao([(.0, .5), (.62, .55), (.42, 1.15), (.0, 2.1)], 16)
    return [(tronco, ft, (.42, .29, .2)), (copa, fc, (.24, .5, .3))]

PERFIL_FONTE = [(.0, 0), (.9, 0), (.95, .12), (.25, .22), (.16, .75),
                (.55, .95), (.62, 1.1), (.5, 1.02), (.0, .92)]

def fonte():
    v, f = revolucao(PERFIL_FONTE, 28)
    return [(v, f, (.75, .77, .8))]

def chao(lado=9):
    m = lado/2
    return [(np.array([(-m, 0, m), (m, 0, m), (m, 0, -m), (-m, 0, -m)]), [(0, 1, 2, 3)], (.56, .72, .47))]

def praca():
    """Lista de (vértices no mundo, faces, cor)."""
    lugares = [(translacao(-1.7, 0, -1.2) @ rotacao_y(25), casa()),
               (translacao(1.1, 0, 1.1), fonte()),
               (translacao(1.9, 0, -1.7) @ escala(1.1, 1.1, 1.1), arvore()),
               (translacao(-2.9, 0, 1.3) @ escala(.8, .8, .8), arvore()),
               (np.eye(4), chao())]
    return [(aplicar(M, v), f, c) for M, pecas in lugares for v, f, c in pecas]

def desenhar_aramado(desenho, tela, faces, cor="#1C1C1C", espessura=2):
    for a, b in arestas(faces):
        desenho.line([tuple(tela[a, :2]), tuple(tela[b, :2])], fill=cor, width=espessura)

def grade(lado=9):
    """O chão dividido em quadrados de lado 1."""
    m, n = lado/2, lado + 1
    v = np.array([(i - m, 0, k - m) for k in range(n) for i in range(n)])
    f = [(k*n + i, (k+1)*n + i, (k+1)*n + i + 1, k*n + i + 1) for k in range(lado) for i in range(lado)]
    return v, f

# uma cor de caneta por peça: paredes, telhado, fonte, tronco e copa de cada árvore
CORES = ["#1C1C1C", "#C8321F", "#2B6CB0", "#8A5A3C", "#2F7D4F", "#8A5A3C", "#2F7D4F"]
CENA = [(*grade(), "#C6D2C0")] + [(v, faces, cor) for (v, faces, _), cor in zip(praca(), CORES)]

def fotografar(camera, campo=42, largura=640, altura=420, perto=.5, longe=60, espessura=2):
    imagem = Image.new("RGB", (largura, altura), "white")
    desenho = ImageDraw.Draw(imagem)
    M = perspectiva(campo, largura/altura, perto, longe) @ camera
    for v, faces, cor in CENA:
        w = (homogeneas(v) @ M.T)[:, 3]                              # distância de cada vértice até a câmera
        inteiras = [f for f in faces if (w[list(f)] > perto).all()]  # pula o que está atrás ou perto demais
        tela = aplicar(para_tela(largura, altura) @ M, v)
        desenhar_aramado(desenho, tela, inteiras, cor, espessura)
    return imagem

# Parte 1: mover a câmera é mover o mundo ao contrário

def camera_que_anda(posicao):
    x, y, z = posicao
    return translacao(-x, -y, -z)

print("a origem, vista de (0, 0, 5):", aplicar(camera_que_anda((0, 0, 5)), [(0, 0, 0)])[0])

display(fotografar(camera_que_anda((0, 1.6, 9))))

display(fotografar(camera_que_anda((2, 1.6, 9))))

# Parte 2: a matriz olhar

def unitario(v):
    """O mesmo sentido, com tamanho 1."""
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)

posicao, alvo, cima = np.array([3, 0, 4]), np.array([0, 0, 0]), (0, 1, 0)

frente = unitario(alvo - posicao)
direita = unitario(np.cross(frente, cima))
topo = np.cross(direita, frente)

print("frente ", frente)
print("direita", direita)
print("topo   ", topo)

# Exercício 1 (fácil): os três eixos, no papel

minha_frente = (0, 0, 0)          # troque pelos seus valores
minha_direita = (0, 0, 0)
meu_topo = (0, 0, 0)

def conferir_eixos(frente_, direita_, topo_):
    f = unitario((-4, -3, 0)); d = unitario(np.cross(f, (0, 1, 0))); t = np.cross(d, f)
    for nome, seu, certo in (("frente", frente_, f), ("direita", direita_, d), ("topo", topo_, t)):
        if np.allclose(seu, certo, atol=.005): print(nome, "| certo")
        elif np.allclose(np.cross(seu, certo), 0, atol=.005) and np.dot(seu, certo) > 0:
            print(nome, "| direção certa, mas o tamanho precisa ser 1")
        elif np.allclose(seu, -certo, atol=.005): print(nome, "| sentido contrário: confira a ordem do produto")
        else: print(nome, "| refaça a conta")

conferir_eixos(minha_frente, minha_direita, meu_topo)

# 2.2. Os eixos viram as linhas da matriz

def olhar(posicao, alvo, cima=(0, 1, 0)):
    """Matriz da câmera: leva o mundo para o sistema em que ela está na origem, olhando para -z."""
    frente = unitario(np.subtract(alvo, posicao))
    direita = unitario(np.cross(frente, cima))
    topo = np.cross(direita, frente)
    R = np.eye(4)
    R[0, :3], R[1, :3], R[2, :3] = direita, topo, -frente
    x, y, z = posicao
    return R @ translacao(-x, -y, -z)

print(olhar((3, 0, 4), (0, 0, 0)).round(2))

# 2.3. Três perguntas que testam qualquer câmera

C = olhar((3, 0, 4), (0, 0, 0))
print("a própria câmera:", aplicar(C, [(3, 0, 4)])[0].round(2))
print("o alvo:          ", aplicar(C, [(0, 0, 0)])[0].round(2))
print("1 à direita:     ", aplicar(C, [(3.8, 0, 3.4)])[0].round(2))

# 2.4. A primeira foto

OLHO, ALVO = (4.2, 3.4, 6.6), (0, .7, 0)
foto = fotografar(olhar(OLHO, ALVO), campo=42)
foto.save("praca_aramado.png")
display(foto)

# Exercício 2 (fácil): quatro fotos

posicoes = [OLHO, OLHO, OLHO, OLHO]          # troque cada posição
alvos = [ALVO, ALVO, ALVO, ALVO]             # e cada alvo

def lado_a_lado(imagens, colunas=2, folga=8):
    w, h = imagens[0].size
    linhas = -(-len(imagens) // colunas)
    folha = Image.new("RGB", (colunas*(w + folga) - folga, linhas*(h + folga) - folga), "#BBBBBB")
    for i, im in enumerate(imagens):
        folha.paste(im, (i % colunas*(w + folga), i//colunas*(h + folga)))
    return folha

display(lado_a_lado([fotografar(olhar(p, a), campo=55, largura=400, altura=264) for p, a in zip(posicoes, alvos)]))

# Parte 3: aproximar ou fechar o campo?

def distancia_para(tamanho, campo):
    # Escreva aqui
    return 5

def testar_distancia(funcao):
    casos = [(2, 90, 1), (4, 90, 2), (2, 53.13, 2), (2, 20, 5.67)]
    for tamanho, campo, certo in casos:
        veio = funcao(tamanho, campo)
        ok = abs(veio - certo) < .01
        print("certo " if ok else "errado", f"| tamanho {tamanho}, campo {campo}", "" if ok else f"| veio {veio:.2f}, esperado {certo}")

testar_distancia(distancia_para)

def mesma_fonte(campo, funcao):
    d = funcao(3, campo)
    direcao = unitario((2.8, .7, 2.3))                 # do outro lado da fonte está a casa
    fonte_no_meio = np.array([1.1, .55, 1.1])
    return fotografar(olhar(fonte_no_meio + d*direcao, fonte_no_meio), campo=campo, largura=420, altura=380)

display(lado_a_lado([mesma_fonte(c, distancia_para) for c in (70, 40, 12)], colunas=3))

# Parte 4: quando a câmera quebra

de_cima = olhar((0, 9, 0), (0, 0, 0))
print(de_cima)
display(fotografar(de_cima))

display(fotografar(olhar((0, 11, 0), (0, 0, 0), cima=(0, 0, -1)), campo=50))

# 4.2. O plano próximo

dentro_da_praca = olhar((.2, 1.2, 1.6), (1.9, .8, -1.7))
com_plano = fotografar(dentro_da_praca, campo=60, largura=420, altura=300)
sem_plano = fotografar(dentro_da_praca, campo=60, largura=420, altura=300, perto=-100)
display(lado_a_lado([com_plano, sem_plano]))

# Parte 5: a câmera dá a volta

def posicao_na_volta(k, quadros, raio, altura):
    # Escreva aqui
    return (0, altura, raio)

def testar_volta(funcao):
    casos = [("quadro 0", 0, (0, 3, 8)), ("um quarto", 9, (8, 3, 0)), ("meia volta", 18, (0, 3, -8)),
             ("três quartos", 27, (-8, 3, 0)), ("quadro 36 repete o 0", 36, (0, 3, 8))]
    for nome, k, certo in casos:
        veio = funcao(k, 36, 8, 3)
        ok = np.allclose(veio, certo)
        print("certo " if ok else "errado", "|", nome, "" if ok else f"| veio {np.round(veio, 2)}, esperado {certo}")

testar_volta(posicao_na_volta)

def dar_a_volta(funcao, arquivo, quadros=36, raio=8.4, altura=3.4):
    fotos = [fotografar(olhar(funcao(k, quadros, raio, altura), ALVO), campo=42, largura=480, altura=315)
             for k in range(quadros)]
    fotos[0].save(arquivo, save_all=True, append_images=fotos[1:], duration=90, loop=0)
    return fotos

fotos = dar_a_volta(posicao_na_volta, "minha_volta.gif")
display(lado_a_lado(fotos[::6], colunas=3))

# Desafio para entregar: o seu passeio

def meu_passeio(k, quadros):
    """Devolve posição, alvo e campo do quadro k."""
    return OLHO, ALVO, 42                    # escreva aqui

passeio = [fotografar(olhar(p, a), campo=c, largura=480, altura=315) for p, a, c in (meu_passeio(k, 24) for k in range(24))]
passeio[0].save("meu_passeio.gif", save_all=True, append_images=passeio[1:], duration=90, loop=0)

# Gabarito

# Exercício 1: a direita sai com tamanho 0,8 e precisa ser dividida por ele
conferir_eixos((-.8, -.6, 0), (0, 0, -1), (-.6, .8, 0))

# Exercício 2: uma escolha possível para cada foto
posicoes = [(-1.7, 1.6, 6.5), (1, 10, 2.5), (2.6, .35, 2.9), (-4.2, 2.4, -4.4)]
alvos = [(-1.7, 1.2, -1.2), (0, 0, 0), (-.6, .9, -.6), (1.1, .5, 1.1)]
display(lado_a_lado([fotografar(olhar(p, a), campo=55, largura=400, altura=264) for p, a in zip(posicoes, alvos)]))

# Exercício 3
def distancia_para(tamanho, campo):
    return tamanho / (2*tan(radians(campo)/2))

testar_distancia(distancia_para)
for campo in (70, 40, 12):
    print(f"campo {campo}: distância {distancia_para(3, campo):.2f}")
mesmas = lado_a_lado([mesma_fonte(c, distancia_para) for c in (70, 40, 12)], colunas=3)
mesmas.save("mesma_fonte.png")
display(mesmas)

# Exercício 4
def posicao_na_volta(k, quadros, raio, altura):
    t = 2*pi*k/quadros
    return (raio*sin(t), altura, raio*cos(t))

testar_volta(posicao_na_volta)
fotos = dar_a_volta(posicao_na_volta, "volta_na_praca.gif")
display(lado_a_lado(fotos[::6], colunas=3))

print("Abra o arquivo volta_na_praca.gif para ver a animação.")

def meu_passeio(k, quadros):
    t = 2*pi*k/quadros
    raio, altura = 8 + 2*cos(t), 3.6 - 2*cos(2*t)
    return (raio*sin(t), altura, raio*cos(t)), ALVO, 46 - 8*cos(t)

quadros = 48
passeio = [fotografar(olhar(p, a), campo=c, largura=480, altura=315) for p, a, c in (meu_passeio(k, quadros) for k in range(quadros))]
passeio[0].save("passeio.gif", save_all=True, append_images=passeio[1:], duration=90, loop=0)
display(lado_a_lado(passeio[::8], colunas=3))

p, a, _ = meu_passeio(12, quadros)
C = olhar(p, a)
print("quadro 12, câmera em", np.round(p, 2))
print("direita", C[0, :3].round(2), "| topo", C[1, :3].round(2), "| frente", (-C[2, :3]).round(2))
