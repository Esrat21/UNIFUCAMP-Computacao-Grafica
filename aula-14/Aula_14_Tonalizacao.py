"""Aula 14: Tonalização constante, Gouraud e Phong. Versão em arquivo único do caderno."""

# Aula 14: Tonalização constante, Gouraud e Phong

from math import cos, sin, tan, radians, pi
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def mostrar(imagens, titulos=None, lado=3.9):
    """Mostra imagens lado a lado."""
    fig, eixos = plt.subplots(1, len(imagens), figsize=(lado * len(imagens), lado + .3), squeeze=False)
    for ax, imagem, titulo in zip(eixos[0], imagens, titulos or [""] * len(imagens)):
        ax.imshow(imagem); ax.set_title(titulo); ax.axis("off")
    plt.show()

# Ferramentas das aulas anteriores

def translacao(tx, ty, tz):
    return np.array([[1, 0, 0, tx], [0, 1, 0, ty], [0, 0, 1, tz], [0, 0, 0, 1]], dtype=float)

def escala(sx, sy, sz):
    return np.array([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]], dtype=float)

def rotacao_x(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], dtype=float)

def rotacao_y(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], dtype=float)

def homogeneas(pontos):
    """Acrescenta o 1: de (n, 3) para (n, 4)."""
    pontos = np.asarray(pontos, dtype=float)
    return np.hstack([pontos, np.ones((len(pontos), 1))])

def aplicar(M, pontos):
    """Aplica M a cada linha de pontos e divide pelo w (que só é diferente de 1 na perspectiva)."""
    r = homogeneas(pontos) @ M.T
    return r[:, :3] / r[:, 3:]

def cubo():
    """Lado 1, centro na origem."""
    v = np.array([(-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5),
                  (-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5)])
    f = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]   # frente, trás, direita, esquerda, cima, baixo
    return v, f

def piramide():
    """Base 1 x 1 em y = 0, altura 1."""
    v = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (0, 1, 0)])
    return v, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]

def revolucao(perfil, n=24):
    """Gira o perfil [(raio, altura), ...], de baixo para cima, em torno do eixo y."""
    v = np.array([(r*cos(2*pi*k/n), y, -r*sin(2*pi*k/n)) for r, y in perfil for k in range(n)])
    f = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(perfil)-1) for k in range(n)]
    return v, f

def normal(v, face):
    a, b, c = v[face[0]], v[face[1]], v[face[2]]
    n = np.cross(b-a, c-a); t = np.linalg.norm(n)
    if t < 1e-12:                                   # quadrilátero com dois vértices iguais (ponta de uma revolução)
        n = np.cross(c-a, v[face[-1]]-a); t = np.linalg.norm(n)
    return n/t if t > 1e-12 else n

def triangulos(faces):
    """Quebra cada face em triângulos em leque. Devolve (n, 3) e o índice da face de origem."""
    t = [((f[0], f[i], f[i+1]), k) for k, f in enumerate(faces) for i in range(1, len(f)-1)]
    return np.array([a for a, _ in t]), np.array([b for _, b in t])

def paralela(largura, altura, perto, longe):
    """Projeção ortográfica: caixa centrada no eixo -z da câmera vira o cubo de -1 a 1."""
    return np.array([[2/largura, 0, 0, 0], [0, 2/altura, 0, 0], [0, 0, -2/(longe-perto), -(longe+perto)/(longe-perto)], [0, 0, 0, 1]], dtype=float)

def perspectiva(campo, proporcao, perto, longe):
    """campo: ângulo vertical de visão, em graus. proporcao: largura / altura."""
    f = 1/tan(radians(campo)/2)
    return np.array([[f/proporcao, 0, 0, 0], [0, f, 0, 0], [0, 0, (longe+perto)/(perto-longe), 2*longe*perto/(perto-longe)], [0, 0, -1, 0]], dtype=float)

def para_tela(largura, altura):
    """De -1..1 (y para cima) para pixels (y para baixo)."""
    return np.array([[largura/2, 0, 0, largura/2], [0, -altura/2, 0, altura/2], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)

def unitario(v): v = np.asarray(v, dtype=float); return v/np.linalg.norm(v)

def olhar(posicao, alvo, cima=(0, 1, 0)):
    """Matriz da câmera: leva o mundo para o sistema em que a câmera está na origem olhando para -z."""
    frente = unitario(np.subtract(alvo, posicao)); direita = unitario(np.cross(frente, cima)); topo = np.cross(direita, frente)
    R = np.eye(4); R[0, :3], R[1, :3], R[2, :3] = direita, topo, -frente
    return R @ translacao(*(-np.asarray(posicao, dtype=float)))

def de_frente(v, face, olho): return normal(v, face) @ (np.asarray(olho)-v[face[0]]) > 0

def soldar(v, faces):
    """Junta vértices que estão no mesmo lugar e tira cantos repetidos das faces."""
    unicos, numero = np.unique(np.round(v, 6), axis=0, return_inverse=True)
    numero = numero.reshape(-1)
    novas = []
    for f in faces:
        g = [int(numero[i]) for i in f]
        g = [g[i] for i in range(len(g)) if g[i] != g[i - 1]]
        if len(g) >= 3: novas.append(tuple(g))
    return unicos, novas

class Quadro:
    """Imagem e z-buffer do mesmo tamanho."""
    def __init__(self, largura, altura, fundo=(1, 1, 1)):
        self.largura, self.altura = largura, altura
        self.cor = np.ones((altura, largura, 3)) * np.asarray(fundo, dtype=float)   # cores de 0 a 1
        self.z = np.full((altura, largura), np.inf)                                 # nada desenhado ainda

    def imagem(self):
        return Image.fromarray((np.clip(self.cor, 0, 1) * 255).round().astype("uint8"))

def lado(a, b, x, y):
    """Positivo de um lado da reta a-b, negativo do outro, zero em cima dela."""
    return (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])

def pesos(tela, x, y):
    """Coordenadas baricêntricas do ponto (x, y) no triângulo de vértices tela[0], tela[1] e tela[2]."""
    a, b, c = tela
    area = lado(a, b, c[0], c[1])
    return lado(b, c, x, y) / area, lado(c, a, x, y) / area, lado(a, b, x, y) / area

def pintar_triangulo(q, tela, cor):
    """Pinta o triângulo de uma cor só, com teste de z."""
    tela = np.asarray(tela, dtype=float)
    xi, xf = max(int(tela[:, 0].min()), 0), min(int(tela[:, 0].max()) + 1, q.largura)
    yi, yf = max(int(tela[:, 1].min()), 0), min(int(tela[:, 1].max()) + 1, q.altura)
    if xi >= xf or yi >= yf or abs(lado(tela[0], tela[1], tela[2, 0], tela[2, 1])) < 1e-9:
        return                                      # fora da imagem ou visto de perfil
    X, Y = np.meshgrid(np.arange(xi, xf) + .5, np.arange(yi, yf) + .5)
    p0, p1, p2 = pesos(tela, X, Y)
    z = p0 * tela[0, 2] + p1 * tela[1, 2] + p2 * tela[2, 2]
    z_caixa, cor_caixa = q.z[yi:yf, xi:xf], q.cor[yi:yf, xi:xf]        # janelas para as tabelas, não cópias
    vale = (p0 >= 0) & (p1 >= 0) & (p2 >= 0) & (z < z_caixa) & (z >= -1) & (z <= 1)
    z_caixa[vale] = z[vale]
    cor_caixa[vale] = cor

def escalar(A, B):
    """Produto escalar linha por linha: devolve uma coluna (m, 1)."""
    return (A * B).sum(axis=1, keepdims=True)

def unitarios(A):
    """Cada linha com tamanho 1."""
    return A / np.linalg.norm(A, axis=1, keepdims=True)

def reflexao(ponto, n, cor, olho, luz, ka=.25, kd=.75, ks=.4, brilho=30, cor_luz=(1, 1, 1)):
    """Phong: ambiente + difusa + especular. ponto e n: (m, 3). luz: posição (x, y, z)."""
    n = unitarios(n)
    L = unitarios(np.asarray(luz) - ponto)
    V = unitarios(np.asarray(olho) - ponto)
    cor, cor_luz = np.asarray(cor, dtype=float), np.asarray(cor_luz, dtype=float)

    nl = escalar(n, L)
    R = 2 * nl * n - L
    ambiente = ka * cor * cor_luz
    difusa = kd * np.maximum(nl, 0) * cor * cor_luz
    especular = np.where(nl > 0, ks * np.maximum(escalar(R, V), 0) ** brilho, 0) * cor_luz
    return ambiente + difusa + especular

def bola(lado=240, centro=(0, 0, 0)):
    """Pontos e normais de uma bola de raio 1 vista de frente, um por pixel. dentro diz que pixels ela ocupa."""
    eixo = (np.arange(lado) + .5) / lado * 2.2 - 1.1
    X, Y = np.meshgrid(eixo, -eixo)                         # y cresce para cima no mundo
    dentro = X ** 2 + Y ** 2 < 1
    x, y = X[dentro], Y[dentro]
    normais = np.stack([x, y, np.sqrt(1 - x ** 2 - y ** 2)], axis=1)
    return normais + np.asarray(centro, dtype=float), normais, dentro

def pintar(cores, dentro, fundo=.93):
    """Coloca a cor de cada ponto no seu pixel. As cores vão de 0 a 1."""
    imagem = np.full((*dentro.shape, 3), float(fundo))
    imagem[dentro] = np.clip(cores, 0, 1)
    return Image.fromarray((imagem * 255).round().astype("uint8"))

# Parte 1: uma conta por face

LARANJA = (.93, .45, .12)
OLHO, LUZ = (0, 0, 10), (-4, 5, 6)        # os mesmos da Aula 13

def esfera(aneis=7, lados=12):
    perfil = [(sin(pi * i / aneis), -cos(pi * i / aneis)) for i in range(aneis + 1)]
    return soldar(*revolucao(perfil, lados))

v, faces = esfera()
print(len(v), "vértices,", len(faces), "faces,", sum(de_frente(v, f, OLHO) for f in faces), "de frente para o olho")

CAMERA = olhar(OLHO, (0, 0, 0))
PARALELA = paralela(2.2, 2.2, .5, 30)

def para_pixels(v, camera, projecao, q):
    """Devolve (x, y, z) na tela e o w de cada vértice."""
    clip = homogeneas(v) @ (projecao @ camera).T
    w = clip[:, 3]
    return aplicar(para_tela(q.largura, q.altura), clip[:, :3] / w[:, None]), w

q = Quadro(360, 360)
tela, w = para_pixels(v, CAMERA, PARALELA, q)
print("w de todos os vértices:", np.unique(w))

# 1.2. Tonalização constante

def esfera_constante(q, v, faces, **material):
    tela, w = para_pixels(v, CAMERA, PARALELA, q)
    for f in faces:
        if not de_frente(v, f, OLHO):
            continue
        centro = v[list(f)].mean(axis=0)
        cor = reflexao(centro[None], normal(v, f)[None], LARANJA, OLHO, LUZ, **{"ks": 0, **material})
        for i in range(1, len(f) - 1):
            pintar_triangulo(q, tela[[f[0], f[i], f[i + 1]]], cor)

pontos, normais_exatas, dentro = bola(360)
exata = pintar(reflexao(pontos, normais_exatas, LARANJA, OLHO, LUZ), dentro, fundo=1)

constante = Quadro(360, 360)
esfera_constante(constante, v, faces)
mostrar([exata, constante.imagem()], ["a bola da Aula 13", "malha, uma conta por face"])

y = 180
linha = (constante.cor[y, :, 0] * 255).round().astype(int)
trocas = np.flatnonzero(np.diff(linha)) + 1
print("linha", y, "do canal vermelho, em trechos:")
for a, b in zip(np.r_[0, trocas], np.r_[trocas, len(linha)]):
    print(f"  x de {a:3d} a {b - 1:3d}: {linha[a]}")

fila = []
for aneis, lados in ((7, 12), (14, 24), (28, 48)):
    q = Quadro(360, 360)
    mais_faces = esfera(aneis, lados)
    esfera_constante(q, *mais_faces)
    fila.append((q.imagem(), f"{len(mais_faces[1])} faces"))
mostrar(*zip(*fila))

# Parte 2: misturar valores dentro do triângulo

exemplo = [(.5, .5, 0), (8.5, .5, 0), (.5, 8.5, 0)]        # o triângulo da Aula 12
p0, p1, p2 = pesos(exemplo, 2.5, 4.5)
print("pesos do pixel (2, 4):", p0, p1, p2)

tons = [.9, .5, .3]
print("tom misturado:", round(p0 * tons[0] + p1 * tons[1] + p2 * tons[2], 3))

# 2.1. `triangulo`: a versão que recebe atributos

def triangulo(q, tela, w, atributos, pintar):
    """tela: (3, 3), com x, y em pixels e z. w: (3,), antes da divisão. atributos: (3, k), uma linha por vértice.
    pintar recebe os atributos misturados, (n, k), e devolve n cores, (n, 3)."""
    tela = np.asarray(tela, dtype=float)
    xi, xf = max(int(tela[:, 0].min()), 0), min(int(tela[:, 0].max()) + 1, q.largura)
    yi, yf = max(int(tela[:, 1].min()), 0), min(int(tela[:, 1].max()) + 1, q.altura)
    if xi >= xf or yi >= yf or abs(lado(tela[0], tela[1], tela[2, 0], tela[2, 1])) < 1e-9:
        return
    X, Y = np.meshgrid(np.arange(xi, xf) + .5, np.arange(yi, yf) + .5)
    p0, p1, p2 = pesos(tela, X, Y)
    z = p0 * tela[0, 2] + p1 * tela[1, 2] + p2 * tela[2, 2]
    z_caixa, cor_caixa = q.z[yi:yf, xi:xf], q.cor[yi:yf, xi:xf]
    vale = (p0 >= 0) & (p1 >= 0) & (p2 >= 0) & (z < z_caixa) & (z >= -1) & (z <= 1)
    if not vale.any():
        return
    z_caixa[vale] = z[vale]
    P = np.stack([p0[vale], p1[vale], p2[vale]], axis=1)          # uma linha por pixel, três pesos
    P = P / w                                                     # correção de perspectiva (Aula 15)
    P = P / P.sum(axis=1, keepdims=True)
    cor_caixa[vale] = pintar(P @ atributos)                       # mistura e pinta

q = Quadro(360, 320)
vertices_na_tela = np.array([(180., 20, 0), (20, 300, 0), (340, 300, 0)])
cores = np.array([(1., 0, 0), (0, 1, 0), (0, 0, 1)])
triangulo(q, vertices_na_tela, np.ones(3), cores, lambda a: a)
display(q.imagem())

# Exercício 1 (fácil): no papel

meu_tom = 0
minha_normal_b = (0, 0, 0)
minha_normal_c = (0, 0, 0)

def conferir(respostas):
    for nome, veio, certo in respostas:
        ok = np.shape(veio) == np.shape(certo) and np.allclose(veio, certo, atol=.011)
        print(f"certo  | {nome}" if ok else f"errado | {nome}: veio {veio}, esperado {certo}")

def conferir_papel(tom, normal_b, normal_c):
    conferir([("a) tom", tom, .4), ("b) normal", normal_b, (0, 1, 0)), ("c) normal do canto", normal_c, (.58, .58, .58))])

conferir_papel(meu_tom, minha_normal_b, minha_normal_c)

# Parte 3: uma conta por vértice, a tonalização de Gouraud

def minhas_normais(v, faces):
    n = np.zeros((len(v), 3))
    for f in faces:
        pass        # some a normal da face, normal(v, f), na linha de cada vértice dela
    return n        # falta deixar cada linha com tamanho 1

def testar_normais(funcao):
    telhado = np.array([(-4., 0, 1), (0, 3, 1), (4, 0, 1), (-4, 0, -1), (0, 3, -1), (4, 0, -1)]), [(0, 1, 4, 3), (1, 2, 5, 4)]
    tamanhos = np.linalg.norm(funcao(*esfera()), axis=1)
    conferir([("cumeeira do telhado", funcao(*telhado)[1].round(3), (0, 1, 0)),
              ("beirada do telhado", funcao(*telhado)[0].round(3), (-.6, .8, 0)),
              ("canto do cubo", funcao(*cubo())[2].round(3), (.577, .577, .577)),
              ("ponta da pirâmide", funcao(*piramide())[4].round(3), (0, 1, 0)),
              ("menor e maior tamanho na esfera", (float(tamanhos.min().round(3)), float(tamanhos.max().round(3))), (1, 1))])

testar_normais(minhas_normais)

def normais_dos_vertices(v, faces):
    """Soma das normais das faces vizinhas, com tamanho 1."""
    n = np.zeros((len(v), 3))
    for f in faces:
        n[list(f)] += normal(v, f)
    return unitarios(n)

testar_normais(normais_dos_vertices)

nv = normais_dos_vertices(v, faces)
angulos = np.degrees(np.arccos(np.clip((nv * v).sum(axis=1), -1, 1)))
print(f"maior erro: {angulos.max():.1f} graus. Erro médio: {angulos.mean():.1f} graus")

# 3.2. Calcular nos vértices, misturar a cor

cores = reflexao(v, nv, LARANJA, OLHO, LUZ)           # uma conta por vértice: 74 linhas
print(cores.shape)

gouraud = Quadro(360, 360)
tela, w = para_pixels(v, CAMERA, PARALELA, gouraud)
for f in faces:
    if de_frente(v, f, OLHO):
        for i in range(1, len(f) - 1):
            t = [f[0], f[i], f[i + 1]]
            triangulo(gouraud, tela[t], w[t], cores[t], lambda a: a)

mostrar([constante.imagem(), gouraud.imagem(), exata], ["constante", "Gouraud", "a bola da Aula 13"])

# 3.3. Para onde foi o brilho?

def tom(n, ka=.1, kd=.5, ks=.4, brilho=4):
    """A conta da Aula 13 com L = V = (0, 1, 0), para um tom só."""
    n, L, V = np.asarray(n, dtype=float), np.array([0, 1, 0]), np.array([0, 1, 0])
    nl = n @ L
    R = 2 * nl * n - L
    return ka + kd * max(0, nl) + ks * max(0, R @ V) ** brilho

A, B = np.array([-.6, .8, 0]), np.array([.6, .8, 0])
print("tom em A:", round(tom(A), 3), "  tom em B:", round(tom(B), 3))

# Parte 4: uma conta por pixel, a tonalização de Phong

tom_gouraud = 0
normal_misturada = (0, 0, 0)
tamanho_dela = 0
tom_phong = 0

def conferir_aresta(gouraud, mistura, tamanho, phong):
    conferir([("a) Gouraud", gouraud, .5), ("b) normal misturada", mistura, (0, .8, 0)), ("b) tamanho", tamanho, .8), ("c) Phong", phong, 1.0)])

conferir_aresta(tom_gouraud, normal_misturada, tamanho_dela, tom_phong)

print("sem corrigir o tamanho:", round(tom((0, .8, 0)), 3))

# Exercício 4 (médio): a função `pintar` de Phong

def meu_pintar(a):
    return np.zeros((len(a), 3))      # troque: a[:, :3] é a posição, a[:, 3:] é a normal

def esfera_phong(pintar_pixels, tamanho=360):
    q = Quadro(tamanho, tamanho)
    tela, w = para_pixels(v, CAMERA, PARALELA, q)
    atributos = np.hstack([v, nv])                     # (74, 6)
    for f in faces:
        if de_frente(v, f, OLHO):
            for i in range(1, len(f) - 1):
                t = [f[0], f[i], f[i + 1]]
                triangulo(q, tela[t], w[t], atributos[t], pintar_pixels)
    return q

def testar_pintar(funcao):
    p, n = np.array([[0., 0, 1], [.6, 0, .8]]), np.array([[0., 0, 1], [.6, 0, .8]])
    certo = reflexao(p, n, LARANJA, OLHO, LUZ)
    veio = np.asarray(funcao(np.hstack([p, n])))
    for i in range(2):
        ok = np.allclose(veio[i], certo[i], atol=.002)
        print(f"certo  | pixel {i}" if ok else f"errado | pixel {i}: veio {veio[i].round(3)}, esperado {certo[i].round(3)}")

testar_pintar(meu_pintar)
display(esfera_phong(meu_pintar).imagem())

def pintar_phong(a):
    return reflexao(a[:, :3], a[:, 3:], LARANJA, OLHO, LUZ)

testar_pintar(pintar_phong)
phong = esfera_phong(pintar_phong)
mostrar([constante.imagem(), gouraud.imagem(), phong.imagem()], ["constante", "Gouraud", "Phong"])

# Parte 5: comparar as três

certa = np.asarray(exata, dtype=float)

def erro_medio(q):
    coberto = np.isfinite(q.z) & dentro
    return np.abs(np.asarray(q.imagem(), dtype=float) - certa)[coberto].mean()

for nome, q in (("constante", constante), ("Gouraud", gouraud), ("Phong", phong)):
    print(f"{nome:10} erro médio {erro_medio(q):.1f}   ponto mais claro {np.clip(q.cor[np.isfinite(q.z)], 0, 1).mean(axis=1).max():.2f}")
print(f"{'exata':10} {'':19}ponto mais claro {certa[dentro].mean(axis=1).max() / 255:.2f}")

# 5.2. Quantas contas de luz

print("lado   constante   Gouraud     Phong")
for tamanho in (120, 240, 480):
    q = esfera_phong(pintar_phong, tamanho)
    print(f"{tamanho:4d}   {sum(de_frente(v, f, OLHO) for f in faces):9d}   {len(v):7d}   {int(np.isfinite(q.z).sum()):7d}")

# 5.3. O brilho que pisca

def desenhar(q, v, faces, camera, projecao, olho, luz, cor, modo="constante", normais=None, so_frente=True, **material):
    """Desenha uma malha. v já em coordenadas do mundo. modo: 'constante', 'gouraud' ou 'phong'.
    normais: uma por vértice. Sem elas, usa normais_dos_vertices. material: ka, kd, ks, brilho e cor_luz."""
    tela, w = para_pixels(v, camera, projecao, q)
    if normais is None:
        normais = normais_dos_vertices(v, faces)
    if modo == "gouraud":
        cores = reflexao(v, normais, cor, olho, luz, **material)
    for f in faces:
        if so_frente and not de_frente(v, f, olho):
            continue
        if modo == "constante":
            centro = v[list(f)].mean(axis=0)
            da_face = reflexao(centro[None], normal(v, f)[None], cor, olho, luz, **{**material, "ks": 0})
        for i in range(1, len(f) - 1):
            t = [f[0], f[i], f[i + 1]]
            if modo == "constante":
                pintar_triangulo(q, tela[t], da_face)
            elif modo == "gouraud":
                triangulo(q, tela[t], w[t], cores[t], lambda a: a)
            else:
                triangulo(q, tela[t], w[t], np.hstack([v[t], normais[t]]),
                          lambda a: reflexao(a[:, :3], a[:, 3:], cor, olho, luz, **material))

def quadro_do_giro(graus, modo, tamanho=200):
    q = Quadro(tamanho, tamanho)
    desenhar(q, aplicar(rotacao_y(graus), v), faces, CAMERA, PARALELA, OLHO, LUZ, LARANJA, modo)
    return q

print("giro   Gouraud   Phong    (maior valor do canal azul)")
for graus in range(0, 31, 5):
    giros = [quadro_do_giro(graus, modo) for modo in ("gouraud", "phong")]
    claro = [q.cor[np.isfinite(q.z), 2].max() for q in giros]
    print(f"{graus:3d}°   {claro[0]:7.2f}   {claro[1]:5.2f}")

quadros = []
for i in range(10):
    par = [np.asarray(quadro_do_giro(3 * i, modo).imagem()) for modo in ("gouraud", "phong")]
    quadros.append(Image.fromarray(np.hstack(par)))
quadros[0].save("giro.gif", save_all=True, append_images=quadros[1:], duration=120, loop=0)
mostrar([quadros[i] for i in (0, 3, 5)], ["0°", "9°", "15°"], lado=5)

# 5.4. O contorno

OLHO_CUBO, LUZ_CUBO = (1.6, 1.4, 2.6), (3, 4, 5)

def foto_do_cubo(v, faces, modo):
    q = Quadro(300, 300)
    desenhar(q, v, faces, olhar(OLHO_CUBO, (0, 0, 0)), perspectiva(32, 1, .5, 30), OLHO_CUBO, LUZ_CUBO, LARANJA, modo)
    return q.imagem()

mostrar([foto_do_cubo(*cubo(), modo) for modo in ("constante", "gouraud", "phong")], ["constante", "Gouraud", "Phong"])

# 6.2. Separar os vértices

def separar(v, faces):
    """Cada face fica com as próprias cópias dos vértices."""
    copias = v[[i for f in faces for i in f]]
    novas, inicio = [], 0
    for f in faces:
        novas.append(tuple(range(inicio, inicio + len(f))))
        inicio += len(f)
    return copias, novas

separado = separar(*cubo())
print(len(cubo()[0]), "vértices antes,", len(separado[0]), "depois")
print("normais dos quatro cantos da frente:")
print(normais_dos_vertices(*separado)[:4])
mostrar([foto_do_cubo(*cubo(), "phong"), foto_do_cubo(*separado, "phong")], ["8 vértices", "24 vértices"])

# Parte 7: a taça da Aula 6 e a praça

TACA = [(0, 0), (.55, 0), (.55, .05), (.07, .12), (.07, .80), (.30, .95), (.48, 1.25), (.42, 1.75),     # por fora
        (.38, 1.75), (.43, 1.25), (.25, 1.00), (0, .92)]                                                # por dentro
VIDRO, OLHO_TACA, LUZ_TACA = (.61, .76, .82), (0, 2.6, 5), (-3, 5, 4)

def foto_da_taca(lados, modo, preparar=None):
    v, faces = soldar(*revolucao(TACA, lados))
    normais = None
    if preparar:
        v, faces, normais = preparar(v, faces)
    q = Quadro(330, 420)
    desenhar(q, v, faces, olhar(OLHO_TACA, (0, .87, 0)), perspectiva(23, 330 / 420, .5, 30), OLHO_TACA, LUZ_TACA, VIDRO, modo, normais=normais)
    return q.imagem()

mostrar([foto_da_taca(12, "constante"), foto_da_taca(12, "phong"), foto_da_taca(48, "constante")],
        ["12 lados, constante", "12 lados, Phong", "48 lados, constante"])

# 7.2. A praça

PERFIL_FONTE = [(.0, 0), (.9, 0), (.95, .12), (.25, .22), (.16, .75), (.55, .95), (.62, 1.1), (.5, 1.02), (.0, .92)]   # uma taça larga

def casa(): 
    """Paredes 2 x 1.4 x 2 com telhado de quatro águas. Devolve lista de peças (vértices, faces, cor)."""
    vc, fc = cubo(); vp, fp = piramide()
    return [(aplicar(translacao(0, .7, 0) @ escala(2, 1.4, 2), vc), fc, (.93, .87, .74)), (aplicar(translacao(0, 1.4, 0) @ escala(2.4, 1.1, 2.4), vp), fp, (.72, .32, .23))]

def arvore():
    t, ft = revolucao([(.0, 0), (.14, 0), (.12, .7), (.0, .7)], 10); c, fc = revolucao([(.0, .5), (.62, .55), (.42, 1.15), (.0, 2.1)], 16)
    return [(t, ft, (.42, .29, .2)), (c, fc, (.24, .5, .3))]

def fonte():
    v, f = revolucao(PERFIL_FONTE, 28); return [(v, f, (.75, .77, .8))]

def chao(lado=9): return [(np.array([(-lado/2, 0, lado/2), (lado/2, 0, lado/2), (lado/2, 0, -lado/2), (-lado/2, 0, -lado/2)]), [(0, 1, 2, 3)], (.56, .72, .47))]

def praca():
    """Lista de (vértices no mundo, faces, cor)."""
    pos = [(translacao(-1.7, 0, -1.2) @ rotacao_y(25), casa()), (translacao(1.1, 0, 1.1), fonte()), (translacao(1.9, 0, -1.7) @ escala(1.1, 1.1, 1.1), arvore()), (translacao(-2.9, 0, 1.3) @ escala(.8, .8, .8), arvore()), (np.eye(4), chao())]
    return [(aplicar(M, v), f, c) for M, pecas in pos for v, f, c in pecas]

OLHO_PRACA, ALVO_PRACA, LUZ_PRACA, CEU = (4.2, 3.4, 6.6), (0, .7, 0), (4, 7, 5), (.81, .91, .95)

def desenhar_praca(largura, altura, redondas):
    q = Quadro(largura, altura, CEU)
    camera, projecao = olhar(OLHO_PRACA, ALVO_PRACA), perspectiva(42, largura / altura, .5, 30)
    for v, faces, cor in praca():
        modo = redondas if len(faces) > 6 else "constante"
        desenhar(q, v, faces, camera, projecao, OLHO_PRACA, LUZ_PRACA, cor, modo)
    return q

inicio = perf_counter()
fotos = [desenhar_praca(480, 315, modo).imagem() for modo in ("constante", "phong")]
print(f"{perf_counter() - inicio:.2f} s para as duas")
mostrar(fotos, ["tudo constante", "Phong nas peças redondas"], lado=6)

# No trabalho da dupla

def meu_alisar(v, faces, limite=50):
    """Devolve v, faces e normais, com uma normal para cada canto de cada face."""
    v2, faces2 = separar(v, faces)
    normais = normais_dos_vertices(v2, faces2)       # por enquanto, tudo com quina
    return v2, faces2, normais

par = Image.fromarray(np.hstack([np.asarray(foto_da_taca(12, "phong")), np.asarray(foto_da_taca(12, "phong", meu_alisar))]))
par.save("alisado.png")
display(par)

# as três esferas do começo do caderno
Image.fromarray(np.hstack([np.asarray(x.imagem()) for x in (constante, gouraud, phong)])).save("tres_esferas.png")

# Gabarito

# Exercício 1
# a) 0,25 x 0,8 + 0,25 x 0,4 + 0,5 x 0,2 = 0,2 + 0,1 + 0,1
# b) a soma é (0; 1,6; 0). Dividida por 1,6: (0, 1, 0)
# c) a soma é (1, 1, 1), de tamanho raiz de 3 = 1,73
conferir_papel(.4, (0, 1, 0), (.58, .58, .58))

# Exercício 2
def minhas_normais(v, faces):
    n = np.zeros((len(v), 3))
    for f in faces:
        for i in f:
            n[i] += normal(v, f)
    return n / np.linalg.norm(n, axis=1, keepdims=True)

testar_normais(minhas_normais)

# Exercício 3
# a) 0,5 x 0,5 + 0,5 x 0,5 = 0,5 (o brilho nos vértices é quase zero: 0,4 x 0,28 elevado a 4)
# b) 0,5 x (-0,6; 0,8; 0) + 0,5 x (0,6; 0,8; 0) = (0; 0,8; 0), de tamanho 0,8
# c) (0, 1, 0): n . L = 1 e R . V = 1, então 0,1 + 0,5 + 0,4 = 1
conferir_aresta(.5, (0, .8, 0), .8, 1.0)

# Exercício 4
def meu_pintar(a):
    return reflexao(a[:, :3], a[:, 3:], LARANJA, OLHO, LUZ)

testar_pintar(meu_pintar)

# Desafio: uma solução
def alisar(v, faces, limite=50):
    v2, faces2 = separar(v, faces)
    da_face = [normal(v, f) for f in faces]
    vizinhas = {}                                   # vértice original: faces que o usam
    for k, f in enumerate(faces):
        for i in f:
            vizinhas.setdefault(i, []).append(k)
    normais = []
    for k, f in enumerate(faces):
        for i in f:
            normais.append(sum(da_face[j] for j in vizinhas[i] if da_face[k] @ da_face[j] >= cos(radians(limite))))
    return v2, faces2, unitarios(np.array(normais))

mostrar([foto_da_taca(12, "phong"), foto_da_taca(12, "phong", lambda v, f: alisar(v, f, 50)), foto_da_taca(12, "phong", lambda v, f: alisar(v, f, 20))],
        ["média de todas", "limite de 50°", "limite de 20°"])
