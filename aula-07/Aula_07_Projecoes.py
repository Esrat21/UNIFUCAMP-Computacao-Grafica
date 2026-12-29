"""Aula 07: Projeções paralela e em perspectiva. Versão em arquivo único do caderno."""

# Aula 07: Projeções paralela e em perspectiva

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

def arestas(faces):
    """Cada aresta uma vez só, mesmo quando duas faces a dividem."""
    return sorted({tuple(sorted((f[i], f[(i+1) % len(f)]))) for f in faces for i in range(len(f))})

def casa():
    """Paredes de 2 x 1,4 x 2 e telhado de quatro águas: lista de (vértices, faces, cor)."""
    vc, fc = cubo()
    vp, fp = piramide()
    return [(aplicar(translacao(0, .7, 0) @ escala(2, 1.4, 2), vc), fc, (.93, .87, .74)),
            (aplicar(translacao(0, 1.4, 0) @ escala(2.4, 1.1, 2.4), vp), fp, (.72, .32, .23))]

def mostrar(desenhos, limite=1.5, titulos=None, passo=.5):
    """desenhos: um item por quadro. Cada item é uma lista de (pontos, faces, cor)."""
    fig, eixos = plt.subplots(1, len(desenhos), figsize=(5.2*len(desenhos), 5.2), squeeze=False)
    for i, (ax, pecas) in enumerate(zip(eixos[0], desenhos)):
        for pontos, faces, cor in pecas:
            for a, b in arestas(faces):
                ax.plot([pontos[a][0], pontos[b][0]], [pontos[a][1], pontos[b][1]], color=cor, lw=2.5)
        marcas = np.arange(-limite, limite + .01, passo)
        ax.set(xlim=(-limite, limite), ylim=(-limite, limite), aspect="equal", xticks=marcas, yticks=marcas)
        ax.grid(color="#DDDDDD"); ax.set_axisbelow(True)
        if titulos: ax.set_title(titulos[i])
    plt.show()

PRETO, VERMELHO = "#1C1C1C", "#C8321F"

# Parte 1: projeção paralela

def frente(pontos):
    return pontos[:, [0, 1]]          # fica x e y, sai o z

paredes, telhado = casa()
print("um vértice da casa:", paredes[0][0], "->", frente(paredes[0])[0])

mostrar([[(frente(v), faces, cor) for (v, faces, _), cor in zip(casa(), (PRETO, VERMELHO))]], limite=3)

# 1.2. Três vistas

COMPRIDA = escala(1, 1, 2)

def vista(pontos, qual):
    x, y, z = pontos.T
    if qual == "frente": return np.stack([x, y], axis=1)      # sai o z
    if qual == "lado":   return np.stack([-z, y], axis=1)     # sai o x: olhando da direita
    if qual == "cima":   return np.stack([x, -z], axis=1)     # sai o y: a planta

nomes = ["frente", "lado", "cima"]
mostrar([[(vista(aplicar(COMPRIDA, v), n), faces, cor) for (v, faces, _), cor in zip(casa(), (PRETO, VERMELHO))] for n in nomes],
        limite=3, titulos=nomes)

# 1.3. Girar antes de projetar

CENTRO = translacao(0, -1.2, 0)                       # o meio da casa vai para a origem
isometrica = rotacao_x(35.26) @ rotacao_y(-45) @ CENTRO

c = .5 * cos(radians(45))                             # a profundidade entra pela metade, a 45 graus
obliqua = np.array([[1, 0, -c, 0],
                    [0, 1, -c, 0],
                    [0, 0,  1, 0],
                    [0, 0,  0, 1]]) @ CENTRO

mostrar([[(frente(aplicar(M, v)), faces, cor) for (v, faces, _), cor in zip(casa(), (PRETO, VERMELHO))]
         for M in (isometrica, obliqua)], limite=3, titulos=["isométrica", "oblíqua"])

eixos_do_mundo = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1)])
girados = aplicar(rotacao_x(35.26) @ rotacao_y(-45), eixos_do_mundo)
print("tamanho de cada eixo no desenho isométrico:", np.linalg.norm(frente(girados), axis=1).round(2))

# Parte 2: projeção em perspectiva

def projetar(pontos):
    pontos = np.asarray(pontos, dtype=float)
    distancia = -pontos[:, 2]
    return pontos[:, :2] / distancia[:, None]

for z in (-2, -4, -8):
    print(f"poste de altura 2 em z = {z}: altura no vidro {projetar([(0, 2, z)])[0][1]}")

# Exercício 1 (fácil): a mesma casa, no papel

#            A       B       C       D
na_paralela = [(0, 0), (0, 0), (0, 0), (0, 0)]      # troque pelos seus valores
na_perspectiva = [(0, 0), (0, 0), (0, 0), (0, 0)]

pontos_do_papel = np.array([(1, 1, -2), (1, 1, -4), (-1, -1, -4), (0, 2.4, -3)])

def conferir_papel(na_paralela, na_perspectiva):
    for nome, sua, certa in (("paralela", na_paralela, pontos_do_papel[:, :2]),
                             ("perspectiva", na_perspectiva, projetar(pontos_do_papel))):
        for letra, s, c in zip("ABCD", sua, certa):
            print(nome, letra, "| certo" if np.allclose(s, c, atol=.005) else f"| você pôs {s}, refaça a conta")

conferir_papel(na_paralela, na_perspectiva)

casinha = np.array([(-1, -1, -2), (1, -1, -2), (1, 1, -2), (-1, 1, -2),
                    (-1, -1, -4), (1, -1, -4), (1, 1, -4), (-1, 1, -4), (0, 2.4, -3)])
faces_casinha = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (4, 5, 1, 0),
                 (3, 2, 8), (2, 6, 8), (6, 7, 8), (7, 3, 8)]

mostrar([[(casinha[:, :2], faces_casinha, PRETO)]], limite=2.5, titulos=["paralela"])
mostrar([[(projetar(casinha), faces_casinha, PRETO)]], limite=1, titulos=["perspectiva"], passo=.25)

# 2.2. Ponto de fuga

for z in (-2, -4, -10, -100, -1000):
    print(f"z = {z:6}  ->  {projetar([(1, 1, z)])[0]}")

# Exercício 2 (médio): a função do ponto de fuga

def ponto_de_fuga(direcao):
    dx, dy, dz = direcao
    # Escreva aqui
    return (0, 0)

def testar_fuga(funcao):
    casos = [("reto para a frente", (0, 0, -1), (0, 0)), ("em diagonal", (1, 0, -1), (1, 0)),
             ("rua inclinada", (3, 2, -4), (.75, .5)), ("a mesma rua, ao contrário", (-3, -2, 4), (.75, .5)),
             ("paralela ao vidro", (1, 0, 0), None)]
    for nome, direcao, certo in casos:
        try:
            veio = funcao(direcao)
        except ZeroDivisionError:
            veio = "divisão por zero"
        ok = veio is None if certo is None else isinstance(veio, tuple) and np.allclose(veio, certo)
        print("certo " if ok else "errado", "|", nome, "" if ok else f"| veio {veio}, esperado {certo}")

testar_fuga(ponto_de_fuga)

# Parte 3: a perspectiva como matriz

P = np.array([[1, 0,  0, 0],
              [0, 1,  0, 0],
              [0, 0,  1, 0],
              [0, 0, -1, 0]], dtype=float)      # w recebe -z

ponto = [(1, 1, -4)]
antes = homogeneas(ponto) @ P.T
print("depois da matriz:", antes[0])
print("depois de dividir por w:", aplicar(P, ponto)[0])

# 3.2. O z que sobra

P[2] = [0, 0, -2, -3]
for z in (-1, -1.5, -2, -3):
    print(f"z = {z:4}  ->  {aplicar(P, [(0, 0, z)])[0][2]:.2f}")

# 3.3. O campo de visão

def perspectiva(campo, proporcao, perto, longe):
    """campo: ângulo vertical de visão, em graus. proporcao: largura / altura."""
    f = 1/tan(radians(campo)/2)
    return np.array([[f/proporcao, 0, 0, 0],
                     [0, f, 0, 0],
                     [0, 0, (longe + perto)/(perto - longe), 2*longe*perto/(perto - longe)],
                     [0, 0, -1, 0]], dtype=float)

print(perspectiva(90, 1, 1, 3).round(2))        # a matriz que acabamos de montar
for campo in (90, 60, 40):
    print(f"campo {campo}: f = {1/tan(radians(campo)/2):.2f}")

# 3.4. A paralela também é matriz

def paralela(largura, altura, perto, longe):
    """Projeção ortográfica: uma caixa à frente da câmera vira o cubo de -1 a 1."""
    return np.array([[2/largura, 0, 0, 0],
                     [0, 2/altura, 0, 0],
                     [0, 0, -2/(longe - perto), -(longe + perto)/(longe - perto)],
                     [0, 0, 0, 1]], dtype=float)

for z in (-1, -2, -3):
    print(f"z = {z}  ->  {aplicar(paralela(4, 4, 1, 3), [(1, 1, z)])[0]}")

# 3.5. De −1..1 até o pixel

def para_tela(largura, altura):
    """De -1..1, com y para cima, para pixels, com y para baixo."""
    return np.array([[largura/2, 0, 0, largura/2],
                     [0, -altura/2, 0, altura/2],
                     [0, 0, 1, 0],
                     [0, 0, 0, 1]], dtype=float)

print(aplicar(para_tela(640, 420), [(0, 0, 0), (-1, 1, 0), (.5, .5, 0)])[:, :2])

# 3.6. Do mundo ao pixel, em uma matriz só

M = para_tela(400, 400) @ perspectiva(90, 1, 1, 10)
print(aplicar(M, [(1, 1, -4)])[0][:2])

# Parte 4: a mesma casa, dos dois jeitos

def desenhar_aramado(desenho, tela, faces, cor="#1C1C1C", espessura=2):
    for a, b in arestas(faces):
        desenho.line([tuple(tela[a, :2]), tuple(tela[b, :2])], fill=cor, width=espessura)

def fotografar_casas(projecao, lugares, largura=640, altura=420, espessura=2):
    """Desenha uma casa em cada lugar. lugares: lista de matrizes 4x4."""
    imagem = Image.new("RGB", (largura, altura), "white")
    desenho = ImageDraw.Draw(imagem)
    for lugar in lugares:
        for (v, faces, _), cor in zip(casa(), (PRETO, VERMELHO)):
            tela = aplicar(para_tela(largura, altura) @ projecao @ lugar, v)
            desenhar_aramado(desenho, tela, faces, cor, espessura)
    return imagem

LUGAR = translacao(0, 0, -5) @ rotacao_x(20) @ rotacao_y(-30) @ CENTRO

em_paralela = fotografar_casas(paralela(4*640/420, 4, 1, 20), [LUGAR])
em_perspectiva = fotografar_casas(perspectiva(45, 640/420, 1, 20), [LUGAR])
display(em_paralela)
display(em_perspectiva)

juntas = Image.new("RGB", (1290, 420), "#DDDDDD")
juntas.paste(em_paralela, (0, 0))
juntas.paste(em_perspectiva, (650, 0))
juntas.save("casa_dois_jeitos.png")
print("casa_dois_jeitos.png salvo:", juntas.size)

# 4.1. O que fica de fora

M = perspectiva(90, 1, 1, 10)
for nome, p in (("na frente", (1, 1, -4)), ("atrás", (1, 1, 4))):
    w = (homogeneas([p]) @ M.T)[0, 3]
    print(f"{nome:10} w = {w:4}  ->  {aplicar(M, [p])[0].round(2)}")

# Exercício 3 (médio): está dentro?

def dentro(M, ponto):
    # Escreva aqui
    return True

def testar_dentro(funcao):
    P90, C = perspectiva(90, 1, 1, 10), paralela(4, 4, 1, 10)
    casos = [("no meio", P90, (1, 1, -4), True), ("à direita demais", P90, (5, 0, -4), False),
             ("mais longe, o mesmo x cabe", P90, (5, 0, -8), True), ("na paralela não cabe", C, (5, 0, -8), False),
             ("atrás da câmera", P90, (1, 1, 4), False), ("colado na câmera", P90, (0, 0, -.5), False),
             ("longe demais", P90, (0, 0, -20), False)]
    for nome, M, p, certo in casos:
        veio = bool(funcao(M, p))
        print("certo " if veio == certo else "errado", "|", nome, "" if veio == certo else f"| {p}: veio {veio}, esperado {certo}")

testar_dentro(dentro)

# Desafio para entregar: a rua

lugares = [LUGAR]          # troque pela sua lista de matrizes

rua = fotografar_casas(perspectiva(60, 640/420, 1, 60), lugares)
rua.save("minha_rua.png")
display(rua)

# Gabarito

# Exercício 1
conferir_papel([(1, 1), (1, 1), (-1, -1), (0, 2.4)],
               [(.5, .5), (.25, .25), (-.25, -.25), (0, .8)])

# Exercício 2
def ponto_de_fuga(direcao):
    dx, dy, dz = direcao
    if dz == 0:
        return None
    return (dx / -dz, dy / -dz)

testar_fuga(ponto_de_fuga)

# Exercício 3: as três coordenadas, e não só x e y
def dentro(M, ponto):
    return np.all(np.abs(aplicar(M, [ponto])[0]) <= 1)

testar_dentro(dentro)

def altura_em_pixels(projecao, lugar, altura=420):
    """Do chão à ponta do telhado, no meio da casa."""
    pe, ponta = aplicar(para_tela(640, altura) @ projecao @ lugar, [(0, 0, 0), (0, 2.5, 0)])
    return pe[1] - ponta[1]

DISTANCIAS = (6, 10, 14, 18, 24)
lugares = [translacao(lado*3, -1.7, -d) for d in DISTANCIAS for lado in (-1, 1)]
projecoes = {"rua_paralela": paralela(7*640/420, 7, 1, 60), "rua_perspectiva": perspectiva(60, 640/420, 1, 60)}

for nome, projecao in projecoes.items():
    rua = fotografar_casas(projecao, lugares)
    if nome == "rua_perspectiva":                       # a rua segue (0, 0, -1), então foge para (0, 0)
        x, y = aplicar(para_tela(640, 420), [(0, 0, 0)])[0][:2]
        ImageDraw.Draw(rua).ellipse((x - 7, y - 7, x + 7, y + 7), outline="#2B6CB0", width=4)
    rua.save(nome + ".png")
    display(rua)
    primeira, ultima = (altura_em_pixels(projecao, lugares[i]) for i in (0, -1))
    print(f"{nome}: primeira {primeira:.1f} px, última {ultima:.1f} px, razão {primeira/ultima:.2f}")
print(f"razão das distâncias: {DISTANCIAS[-1]/DISTANCIAS[0]:.2f}")
