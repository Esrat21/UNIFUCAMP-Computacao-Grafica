"""Aula 12: Laboratório de z-buffer. Versão em arquivo único do caderno."""

# Aula 12: Laboratório de z-buffer

from math import cos, sin, tan, radians, pi
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def ampliar(imagem, vezes):
    """Aumenta sem suavizar, para enxergar cada pixel."""
    return imagem.resize((imagem.width * vezes, imagem.height * vezes), Image.Resampling.NEAREST)

# Ferramentas das aulas anteriores

def translacao(tx, ty, tz):
    return np.array([[1, 0, 0, tx], [0, 1, 0, ty], [0, 0, 1, tz], [0, 0, 0, 1]], dtype=float)

def escala(sx, sy, sz):
    return np.array([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]], dtype=float)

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

def arestas(faces): return sorted({tuple(sorted((f[i], f[(i+1) % len(f)]))) for f in faces for i in range(len(f))})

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

# Parte 1: o caso que o pintor não resolve

OLHO, ALVO, CAMPO = (0, 0, 6), (0, 0, 0), 40      # câmera sugerida, com imagem quadrada
FUNDO = (1, 1, 1)
VERMELHO, AMARELO, AZUL = (.78, .20, .12), (.96, .76, .18), (.17, .42, .69)

def caso_dificil():
    """Três faixas, dois triângulos cada. Cada faixa começa perto (z = 0.5) e termina longe (z = -0.5)."""
    v = np.array([
        (-1.6, -1.1,  .5), ( 1.6, -1.1, -.5), ( 1.6, -.6, -.5), (-1.6, -.6,  .5),       # vermelha
        ( 1.5, -1.4,  .5), (-0.1,  1.4, -.5), (-0.6,  1.1, -.5), ( 1.0, -1.7, .5),       # azul
        ( 0.6,  1.1,  .5), ( 0.1,  1.4,  .5), (-1.5, -1.4, -.5), (-1.0, -1.7, -.5)])     # amarela
    faces = [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7), (8, 9, 10), (8, 10, 11)]
    return v, faces, [VERMELHO]*2+[AZUL]*2+[AMARELO]*2

def triangulos_cruzados():
    """Dois triângulos que se atravessam na reta x = 0."""
    v = np.array([(-1.4, -1, .6), (1.4, 0, -.6), (-1.4, 1, .6),
                  (1.4, -1, .6), (1.4, 1, .6), (-1.4, 0, -.6)])
    return v, [(0, 1, 2), (3, 4, 5)], [VERMELHO, AZUL]

def projetar(v, olho, alvo, campo, largura, altura, perto=.5, longe=30):
    M = para_tela(largura, altura) @ perspectiva(campo, largura / altura, perto, longe) @ olhar(olho, alvo)
    return aplicar(M, v)

def em_triangulos(faces, cores):
    """Quebra cada face em triângulos, em leque, e repete a cor."""
    return [((f[0], f[i], f[i + 1]), cor) for f, cor in zip(faces, cores) for i in range(1, len(f) - 1)]

def pintor(v, faces, cores, tamanho):
    """Aula 11: da face com o centro mais longe do olho para a mais perto."""
    imagem = Image.new("RGB", (tamanho, tamanho), "white")
    desenho = ImageDraw.Draw(imagem)
    tela = projetar(v, OLHO, ALVO, CAMPO, tamanho, tamanho)
    distancia = lambda k: np.linalg.norm(v[list(faces[k])].mean(axis=0) - np.asarray(OLHO))
    for k in sorted(range(len(faces)), key=distancia, reverse=True):
        desenho.polygon([tuple(p[:2]) for p in tela[list(faces[k])]], fill=tuple(round(255 * c) for c in cores[k]))
    return imagem

v, faces, cores = caso_dificil()
tela = projetar(v, OLHO, ALVO, CAMPO, 360, 360)
print("vértice 0 na tela:", tela[0].round(2))
display(pintor(v, faces, cores, 360))

# Parte 2: uma tabela de profundidade

class Quadro:
    """Imagem e z-buffer do mesmo tamanho."""
    def __init__(self, largura, altura, fundo=(1, 1, 1)):
        self.largura, self.altura = largura, altura
        self.cor = np.ones((altura, largura, 3)) * np.asarray(fundo, dtype=float)   # cores de 0 a 1
        self.z = np.full((altura, largura), np.inf)                                 # nada desenhado ainda

    def imagem(self):
        return Image.fromarray((np.clip(self.cor, 0, 1) * 255).round().astype("uint8"))

q = Quadro(4, 3)
print(q.z)

# Exercício 1 (fácil): no papel

minha_grade = [
    ".......",      # y = 0: troque pelos seus valores
    ".......",
    ".......",
    ".......",
    ".......",
    ".......",
]

def conferir_papel(grade):
    certa = ["AAAALLL", "AAAALLL", "AAAALLL", "AAA..LL", "AA....L", "A......"]
    erros = [(x, y, certa[y][x]) for y in range(6) for x in range(7) if grade[y][x] != certa[y][x]]
    if not erros:
        print("certo: 42 pixels iguais")
    else:
        x, y, c = erros[0]
        print(f"{len(erros)} pixels diferentes. O primeiro é x = {x}, y = {y}: esperado '{c}', veio '{grade[y][x]}'")

conferir_papel(minha_grade)

# Parte 3: de onde vem o z de cada pixel

def lado(a, b, x, y):
    """Positivo de um lado da reta a-b, negativo do outro, zero em cima dela."""
    return (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])

a, b, c = (.5, .5), (8.5, .5), (.5, 8.5)
print("dentro:", lado(a, b, 2.5, 4.5))
print("do outro lado:", lado(a, b, 2.5, -3.5))

# 3.2. Três pesos

def pesos(tela, x, y):
    """Coordenadas baricêntricas do ponto (x, y) no triângulo de vértices tela[0], tela[1] e tela[2]."""
    a, b, c = tela
    area = lado(a, b, c[0], c[1])
    return lado(b, c, x, y) / area, lado(c, a, x, y) / area, lado(a, b, x, y) / area

exemplo = [(.5, .5, .2), (8.5, .5, .6), (.5, 8.5, .8)]       # x, y e z de cada vértice
for x, y in [(2, 4), (6, 4)]:
    p0, p1, p2 = pesos(exemplo, x + .5, y + .5)
    dentro = p0 >= 0 and p1 >= 0 and p2 >= 0
    print(f"pixel ({x}, {y}): pesos {p0:.2f}, {p1:.2f}, {p2:.2f}  soma {p0 + p1 + p2:.0f} ", "dentro" if dentro else "fora")

p0, p1, p2 = pesos(exemplo, 2.5, 4.5)
print("z no pixel (2, 4):", round(p0 * .2 + p1 * .6 + p2 * .8, 2))

# 3.3. Exercício 2 (médio): o seu z-buffer

def meu_triangulo(q, tela, cor):
    for y in range(q.altura):
        for x in range(q.largura):
            p0, p1, p2 = pesos(tela, x + .5, y + .5)
            # 1. se algum peso for negativo, pule o pixel (continue)
            # 2. calcule o z com os três pesos
            # 3. compare com q.z[y, x]; se estiver mais perto, atualize q.z e q.cor

AZUL_PAPEL = [(.5, .5, .5), (5.5, .5, .5), (.5, 5.5, .5)]
LARANJA_PAPEL = [(6.5, .5, 0), (6.5, 4.5, 0), (2.5, .5, .8)]

def testar(funcao):
    A, L = (0, 0, 1), (1, .5, 0)
    def grade(*triangulos):
        q = Quadro(7, 6)
        for t, cor in triangulos:
            funcao(q, t, cor)
        letra = lambda c: "A" if np.allclose(c, A) else "L" if np.allclose(c, L) else "."
        return ["".join(letra(q.cor[y, x]) for x in range(7)) for y in range(6)], q
    azul = ["AAAAAA.", "AAAAA..", "AAAA...", "AAA....", "AA.....", "A......"]
    dois = ["AAAALLL", "AAAALLL", "AAAALLL", "AAA..LL", "AA....L", "A......"]
    casos = [("só o azul", [(AZUL_PAPEL, A)], azul),
             ("azul, depois laranja", [(AZUL_PAPEL, A), (LARANJA_PAPEL, L)], dois),
             ("laranja, depois azul", [(LARANJA_PAPEL, L), (AZUL_PAPEL, A)], dois),
             ("vértices no outro sentido", [(AZUL_PAPEL[::-1], A)], azul)]
    for nome, triangulos, esperado in casos:
        veio, q = grade(*triangulos)
        if veio == esperado:
            print("certo  |", nome)
        else:
            y = next(i for i in range(6) if veio[i] != esperado[i])
            print("errado |", nome, f"| linha y = {y}: veio {veio[y]}, esperado {esperado[y]}")
    _, q = grade((LARANJA_PAPEL, L))
    ok = np.isclose(q.z[0, 3], .6)
    print("certo  | o z ficou anotado" if ok else f"errado | o z ficou anotado | q.z[0, 3] veio {q.z[0, 3]}, esperado 0.6")

testar(meu_triangulo)

def pintar_devagar(q, tela, cor):
    """Visita todos os pixels da imagem, um por um."""
    for y in range(q.altura):
        for x in range(q.largura):
            p0, p1, p2 = pesos(tela, x + .5, y + .5)
            if p0 < 0 or p1 < 0 or p2 < 0:
                continue
            z = p0 * tela[0][2] + p1 * tela[1][2] + p2 * tela[2][2]
            if z < q.z[y, x]:
                q.z[y, x] = z
                q.cor[y, x] = cor

q = Quadro(7, 6)
pintar_devagar(q, AZUL_PAPEL, AZUL)
pintar_devagar(q, LARANJA_PAPEL, (.93, .55, .15))
print(q.z.round(1))
display(ampliar(q.imagem(), 40))

# Parte 4: o caso difícil, corrigido

tela = projetar(v, OLHO, ALVO, CAMPO, 120, 120)

inicio = perf_counter()
q = Quadro(120, 120)
for (i, j, k), cor in em_triangulos(faces, cores):
    pintar_devagar(q, tela[[i, j, k]], cor)
print(f"{perf_counter() - inicio:.2f} s para {len(faces)} triângulos em 120 x 120")

fig, eixos = plt.subplots(1, 2, figsize=(10, 5))
eixos[0].imshow(pintor(v, faces, cores, 120)); eixos[0].set_title("pintor")
eixos[1].imshow(q.imagem()); eixos[1].set_title("z-buffer")
for ax in eixos: ax.axis("off")
plt.show()

# 4.1. Só os pixels da caixa

def pintar_triangulo(q, tela, cor):
    """O mesmo resultado de pintar_devagar, com caixa e NumPy."""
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

def desenhar(q, tela, faces, cores):
    for (i, j, k), cor in em_triangulos(faces, cores):
        pintar_triangulo(q, tela[[i, j, k]], cor)

testar(pintar_triangulo)

rapido = Quadro(120, 120)
inicio = perf_counter()
desenhar(rapido, tela, faces, cores)
print(f"{1000 * (perf_counter() - inicio):.1f} ms")
print("pixels diferentes:", int((rapido.cor != q.cor).any(axis=2).sum()))

grande = Quadro(480, 480)
desenhar(grande, projetar(v, OLHO, ALVO, CAMPO, 480, 480), faces, cores)
display(grande.imagem())

# 4.2. A ordem deixou de importar. Prove.

def embaralhar(tela, faces, cores, largura, altura, vezes=20):
    """Desenha em várias ordens e devolve quantos pixels mudaram em cada uma."""
    sorteio = np.random.default_rng(12)
    base = Quadro(largura, altura); desenhar(base, tela, faces, cores)
    mudaram = []
    for _ in range(vezes):
        ordem = sorteio.permutation(len(faces))
        outro = Quadro(largura, altura)
        desenhar(outro, tela, [faces[k] for k in ordem], [cores[k] for k in ordem])
        mudaram.append(int((np.abs(outro.cor - base.cor) > 1e-9).any(axis=2).sum()))
    return mudaram

tela = projetar(v, OLHO, ALVO, CAMPO, 480, 480)
print("faixas:    ", embaralhar(tela, faces, cores, 480, 480))

v2, faces2, cores2 = triangulos_cruzados()
tela2 = projetar(v2, OLHO, ALVO, CAMPO, 480, 480)
print("cruzados:  ", embaralhar(tela2, faces2, cores2, 480, 480))

q2 = Quadro(480, 480)
desenhar(q2, tela2, faces2, cores2)
display(q2.imagem())

# Parte 5: o mapa de profundidade

def meu_mapa(q):
    cinza = np.ones((q.altura, q.largura))
    # Escreva aqui
    return cinza

def testar_mapa(funcao):
    q = Quadro(4, 1)
    q.z[0] = [np.inf, .2, .6, 1.0]
    veio, esperado = np.asarray(funcao(q))[0], [1, 0, .425, .85]
    for x in range(4):
        ok = np.isclose(veio[x], esperado[x])
        print(f"certo  | z = {q.z[0, x]}" if ok else f"errado | z = {q.z[0, x]} | veio {veio[x]:.3f}, esperado {esperado[x]}")

testar_mapa(meu_mapa)

def mapa_de_profundidade(q):
    cinza = np.ones((q.altura, q.largura))
    tem = np.isfinite(q.z)
    if tem.any():
        menor, maior = q.z[tem].min(), q.z[tem].max()
        cinza[tem] = .85 * (q.z[tem] - menor) / max(maior - menor, 1e-12)
    return cinza

fig, eixos = plt.subplots(1, 2, figsize=(10, 5))
for ax, quadro in zip(eixos, (grande, q2)):
    ax.imshow(mapa_de_profundidade(quadro), cmap="gray", vmin=0, vmax=1); ax.axis("off")
plt.show()

# Parte 6: a praça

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

LUZ = unitario((.4, .8, .5))

def tons(v, faces, cor):
    """Aula 11: clareia a face conforme a direção, para dar para ver onde uma termina."""
    return [tuple(np.asarray(cor) * (.55 + .45 * max(0, float(normal(v, f) @ LUZ)))) for f in faces]

OLHO_PRACA, ALVO_PRACA, CEU = (4.2, 3.4, 6.6), (0, .7, 0), (.81, .91, .95)

def desenhar_praca(largura, altura, perto=.5, longe=30):
    q = Quadro(largura, altura, CEU)
    for v, faces, cor in praca():
        tela = projetar(v, OLHO_PRACA, ALVO_PRACA, 42, largura, altura, perto, longe)
        desenhar(q, tela, faces, tons(v, faces, cor))
    return q

inicio = perf_counter()
q = desenhar_praca(640, 420)
print(f"{perf_counter() - inicio:.2f} s")
display(q.imagem())

largura, altura = 640, 420
triangulos_da_praca = pixels_da_caixa = 0
for v, faces, cor in praca():
    tela = projetar(v, OLHO_PRACA, ALVO_PRACA, 42, largura, altura)
    for (i, j, k), _ in em_triangulos(faces, faces):
        x, y = tela[[i, j, k], 0], tela[[i, j, k], 1]
        triangulos_da_praca += 1
        pixels_da_caixa += max(min(int(x.max()) + 1, largura) - max(int(x.min()), 0), 0) * max(min(int(y.max()) + 1, altura) - max(int(y.min()), 0), 0)

print(triangulos_da_praca, "triângulos")
print(f"imagem inteira: {triangulos_da_praca * largura * altura:>12,} pixels visitados".replace(",", "."))
print(f"só a caixa:     {pixels_da_caixa:>12,} pixels visitados".replace(",", "."))

fig, eixos = plt.subplots(1, 2, figsize=(14, 5))
eixos[0].imshow(q.imagem())
eixos[1].imshow(mapa_de_profundidade(q), cmap="gray", vmin=0, vmax=1)
for ax in eixos: ax.axis("off")
plt.show()

par = Image.new("RGB", (1290, 420), "white")
par.paste(q.imagem(), (0, 0))
par.paste(Image.fromarray((255 * mapa_de_profundidade(q)).astype("uint8")).convert("RGB"), (650, 0))
par.save("praca.png")

# Parte 7: perto, longe e empate

P = perspectiva(60, 1, 1, 10)
print("distância    z")
for d in (1, 2, 5, 10):
    print(f"{d:6d}    {aplicar(P, [(0, 0, -d)])[0, 2]:6.2f}")

# 7.2. Quando dois planos brigam pelo pixel

def parede_e_cartaz(perto, longe=100, folga=.01, bits=16, largura=480, altura=320):
    parede = np.array([(-3, 0, 0), (3, 0, 0), (3, 3.4, 0), (-3, 3.4, 0)], dtype=float)
    cartaz = np.array([(-1.6, .7, folga), (1.6, .7, folga), (1.6, 2.7, folga), (-1.6, 2.7, folga)])
    q = Quadro(largura, altura, CEU)
    for v, cor in ((parede, (.93, .87, .74)), (cartaz, (.17, .42, .69))):
        tela = projetar(v, (5, 2.4, 9), (0, 1.7, 0), 30, largura, altura, perto, longe)
        for t in ((0, 1, 2), (0, 2, 3)):
            pintar_em_bits(q, tela[list(t)], cor, bits)
    return q

def pintar_em_bits(q, tela, cor, bits):
    """Como pintar_triangulo, mas arredonda o z de cada pixel antes de comparar."""
    X, Y = np.meshgrid(np.arange(q.largura) + .5, np.arange(q.altura) + .5)
    p0, p1, p2 = pesos(tela, X, Y)
    niveis = 2 ** bits - 1
    z = p0 * tela[0, 2] + p1 * tela[1, 2] + p2 * tela[2, 2]
    z = np.round((z + 1) / 2 * niveis) / niveis * 2 - 1
    vale = (p0 >= 0) & (p1 >= 0) & (p2 >= 0) & (z < q.z)
    q.z[vale], q.cor[vale] = z[vale], cor

fig, eixos = plt.subplots(1, 2, figsize=(14, 5))
for ax, perto in zip(eixos, (.05, 1)):
    ax.imshow(parede_e_cartaz(perto).imagem()); ax.set_title(f"perto = {perto}"); ax.axis("off")
plt.show()

# 7.3. Mas não exagere no plano próximo

fig, eixos = plt.subplots(1, 3, figsize=(16, 4))
for ax, perto in zip(eixos, (.5, 6, 9)):
    ax.imshow(desenhar_praca(320, 210, perto=perto).imagem()); ax.set_title(f"perto = {perto}"); ax.axis("off")
plt.show()

# Desafio para entregar: linhas ocultas

def desenhar_linha(q, a, b, cor=(.11, .11, .11), folga=0):
    """a e b: (x, y, z) na tela."""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        x, y, z = (a[c] + i * (b[c] - a[c]) / n for c in range(3))
        # Escreva aqui: o pixel é (int(x), int(y)). Confira se ele está dentro da imagem.

minha_cena = Quadro(480, 320)
minha_cena.imagem().save("minhas_linhas.png")

# Gabarito

# Exercício 1: a ordem não muda o resultado
conferir_papel(["AAAALLL",
                "AAAALLL",
                "AAAALLL",
                "AAA..LL",
                "AA....L",
                "A......"])

# Exercício 2
def meu_triangulo(q, tela, cor):
    for y in range(q.altura):
        for x in range(q.largura):
            p0, p1, p2 = pesos(tela, x + .5, y + .5)
            if p0 < 0 or p1 < 0 or p2 < 0:
                continue
            z = p0 * tela[0][2] + p1 * tela[1][2] + p2 * tela[2][2]
            if z < q.z[y, x]:
                q.z[y, x] = z          # esquecer esta linha faz a ordem voltar a importar
                q.cor[y, x] = cor

testar(meu_triangulo)

# Exercício 3
def meu_mapa(q):
    cinza = np.ones((q.altura, q.largura))
    tem = np.isfinite(q.z)
    menor, maior = q.z[tem].min(), q.z[tem].max()
    cinza[tem] = .85 * (q.z[tem] - menor) / (maior - menor)
    return cinza

testar_mapa(meu_mapa)

# Desafio: uma solução
def desenhar_linha(q, a, b, cor=(.11, .11, .11), folga=.0005):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        x, y, z = (a[c] + i * (b[c] - a[c]) / n for c in range(3))
        x, y = int(x), int(y)
        if 0 <= x < q.largura and 0 <= y < q.altura and z - folga <= q.z[y, x]:
            q.cor[y, x] = cor

def aramado(pecas, esconder, folga=.0005, largura=480, altura=320):
    q = Quadro(largura, altura)
    telas = [(projetar(v, OLHO_PRACA, ALVO_PRACA, 42, largura, altura), faces) for v, faces, _ in pecas]
    if esconder:
        for tela, faces in telas:
            desenhar(q, tela, faces, [(1, 1, 1)] * len(faces))      # só para preencher q.z
    for tela, faces in telas:
        for i, j in arestas(faces):
            desenhar_linha(q, tela[i], tela[j], folga=folga)
    return q

fig, eixos = plt.subplots(1, 2, figsize=(14, 5))
for ax, esconder in zip(eixos, (False, True)):
    ax.imshow(aramado(praca(), esconder).imagem()); ax.axis("off")
plt.show()
