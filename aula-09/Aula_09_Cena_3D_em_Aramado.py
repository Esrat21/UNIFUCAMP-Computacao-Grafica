"""Aula 09: Laboratório, cena 3D em aramado. Versão em arquivo único do caderno."""

# Aula 09: Laboratório, cena 3D em aramado

from math import cos, sin, tan, radians, pi

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

# Aula 5: transformações no espaço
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

def rotacao_z(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)

def homogeneas(pontos):
    """Acrescenta o 1: de (n, 3) para (n, 4)."""
    pontos = np.asarray(pontos, dtype=float)
    return np.hstack([pontos, np.ones((len(pontos), 1))])

def aplicar(M, pontos):
    """Aplica M a cada ponto e divide pelo w, que só é diferente de 1 na perspectiva."""
    r = homogeneas(pontos) @ M.T
    return r[:, :3] / r[:, 3:]

# Aula 6: malhas (vértices, faces), com as faces em ordem anti-horária vistas de fora
def cubo():
    """Lado 1, centro na origem."""
    v = np.array([(-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5),
                  (-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5)])
    return v, [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]

def piramide():
    """Base 1 x 1 em y = 0, altura 1."""
    v = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (0, 1, 0)])
    return v, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]

def revolucao(perfil, n=24):
    """Gira o perfil [(raio, altura), ...], de baixo para cima, em torno do eixo y."""
    v = np.array([(r * cos(2*pi*k/n), y, -r * sin(2*pi*k/n)) for r, y in perfil for k in range(n)])
    faces = [(i*n + k, i*n + (k+1) % n, (i+1)*n + (k+1) % n, (i+1)*n + k)
             for i in range(len(perfil) - 1) for k in range(n)]
    return v, faces

def normal(v, face):
    """Normal unitária da face. Aponta para fora se a ordem for anti-horária."""
    a, b, c = v[face[0]], v[face[1]], v[face[2]]
    n = np.cross(b - a, c - a)
    t = np.linalg.norm(n)
    if t < 1e-12:                         # ponta de uma revolução: dois vértices no mesmo lugar
        n = np.cross(c - a, v[face[-1]] - a)
        t = np.linalg.norm(n)
    return n / t if t > 1e-12 else n

def triangulos(faces):
    """Quebra cada face em triângulos. Devolve os triângulos e a face de origem de cada um."""
    t = [((f[0], f[i], f[i+1]), k) for k, f in enumerate(faces) for i in range(1, len(f) - 1)]
    return np.array([a for a, _ in t]), np.array([b for _, b in t])

def arestas(faces):
    """Cada aresta uma vez só, mesmo quando duas faces a dividem."""
    return sorted({tuple(sorted((f[i], f[(i+1) % len(f)]))) for f in faces for i in range(len(f))})

# Aula 7: projeção em perspectiva e passagem para pixels
def perspectiva(campo, proporcao, perto, longe):
    """campo: ângulo vertical de visão, em graus. proporcao: largura / altura."""
    f = 1 / tan(radians(campo) / 2)
    return np.array([[f/proporcao, 0, 0, 0],
                     [0, f, 0, 0],
                     [0, 0, (longe+perto)/(perto-longe), 2*longe*perto/(perto-longe)],
                     [0, 0, -1, 0]], dtype=float)

def para_tela(largura, altura):
    """De -1..1, com y para cima, para pixels, com y para baixo."""
    return np.array([[largura/2, 0, 0, largura/2],
                     [0, -altura/2, 0, altura/2],
                     [0, 0, 1, 0],
                     [0, 0, 0, 1]], dtype=float)

# Aula 8: câmera
def unitario(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)

def olhar(posicao, alvo, cima=(0, 1, 0)):
    """Leva o mundo para o sistema em que a câmera está na origem, olhando para -z."""
    frente = unitario(np.subtract(alvo, posicao))
    direita = unitario(np.cross(frente, cima))
    topo = np.cross(direita, frente)
    R = np.eye(4)
    R[0, :3], R[1, :3], R[2, :3] = direita, topo, -frente
    return R @ translacao(*(-np.asarray(posicao, dtype=float)))

# Parte 1: o caminho de um vértice

M = translacao(1, 1, 0) @ escala(2, 2, 2)
CAMERA = olhar((0, 0, 5), (0, 0, 0))
PROJECAO = perspectiva(90, 320 / 240, 0.5, 30)
TELA = para_tela(320, 240)

vertices, faces = cubo()
mundo = aplicar(M, vertices)
print("no mundo: ", mundo[2])
print("na câmera:", aplicar(CAMERA, mundo)[2])

pixels = aplicar(TELA @ PROJECAO @ CAMERA @ M, vertices)
print("na tela:  ", pixels[2, :2].round(2))

# Exercício 1 (fácil): no papel

pixel_a = (0, 0)     # troque pela sua resposta
pixel_b = (0, 0)

def conferir_pixel(item, sua, indice):
    certa = aplicar(TELA @ PROJECAO @ CAMERA @ M, vertices)[indice, :2]
    if np.allclose(sua, certa, atol=0.5):
        print(item, "| certo")
    else:
        na_camera = aplicar(CAMERA @ M, vertices)[indice]
        print(item, f"| ainda não. Na câmera, este vértice está em {tuple(na_camera.round(2).tolist())}. Refaça a partir daí.")

conferir_pixel("a", pixel_a, 3)
conferir_pixel("b", pixel_b, 5)

# Parte 2: uma malha feita à mão

def conferir_malha(nome, v, faces):
    """Devolve a lista de problemas da malha. Lista vazia: nenhum problema encontrado."""
    problemas = []
    for k, f in enumerate(faces):
        fora = [i for i in f if not 0 <= i < len(v)]
        if fora:
            problemas.append(f"{nome}: a face {k} usa o vértice {fora[0]}, mas eles vão de 0 a {len(v) - 1}")
        elif len(f) < 3 or len(set(f)) < len(f):
            problemas.append(f"{nome}: a face {k} tem menos de 3 vértices ou repete algum")
    if problemas:
        return problemas

    # Vértices no mesmo lugar contam como um só (a ponta de uma revolução tem vários).
    igual = np.unique(np.round(v, 6) + 0.0, axis=0, return_inverse=True)[1].ravel()

    # Faces vizinhas percorrem a aresta comum em sentidos opostos: uma vai de a até b, a outra de b até a.
    sentido = {}
    for k, f in enumerate(faces):
        for i in range(len(f)):
            a, b = int(igual[f[i]]), int(igual[f[(i+1) % len(f)]])
            if a != b:
                sentido.setdefault((a, b), []).append(k)
    briga = [k for ks in sentido.values() if len(ks) > 1 for k in ks]
    if briga:
        k = max(set(briga), key=briga.count)
        return [f"{nome}: a face {k} {tuple(faces[k])} está no sentido contrário das vizinhas"]
    abertas = sum((b, a) not in sentido for a, b in sentido)
    if abertas:
        return [f"{nome}: a malha está aberta, {abertas} arestas pertencem a uma face só"]

    # Malha fechada: o volume só dá positivo se as normais apontarem para fora.
    t, _ = triangulos(faces)
    volume = np.sum(v[t[:, 0]] * np.cross(v[t[:, 1]], v[t[:, 2]])) / 6
    if volume <= 0:
        problemas.append(f"{nome}: todas as faces estão no sentido horário, com as normais para dentro")
    return problemas

for nome, (v, f) in [("cubo", cubo()), ("pirâmide", piramide())]:
    print(nome, conferir_malha(nome, v, f) or "sem problemas")

def casco():
    v = np.array([(-1.1, .5, .5), (1.4, .5, 0), (-1.1, .5, -.5),     # em cima: 0, 1, 2
                  (-.8, 0, .3), (.7, 0, 0), (-.8, 0, -.3)])          # embaixo: 3, 4, 5
    faces = [(0, 1, 2),           # cima
             (3, 5, 4),           # baixo
             (3, 4, 1, 0)]        # lateral da frente
    # Escreva aqui: faces.append((..., ..., ..., ...)) para a outra lateral e para a traseira
    return v, faces

for problema in conferir_malha("casco", *casco()) or ["casco sem problemas"]:
    print(problema)

def casco():
    """Seis vértices e cinco faces. A proa aponta para +x."""
    v = np.array([(-1.1, .5, .5), (1.4, .5, 0), (-1.1, .5, -.5),     # em cima: 0, 1, 2
                  (-.8, 0, .3), (.7, 0, 0), (-.8, 0, -.3)])          # embaixo: 3, 4, 5
    return v, [(0, 1, 2), (3, 5, 4), (3, 4, 1, 0), (4, 5, 2, 1), (5, 3, 0, 2)]

# Parte 3: o porto

PERFIL_FAROL = [(0, 0), (.6, 0), (.4, 2.2), (.62, 2.2), (.62, 2.35), (.3, 2.35), (.3, 2.8), (.45, 2.8), (0, 3.3)]

porto = [
    # nome,   malha,                       matriz,                                          cor
    ("farol", revolucao(PERFIL_FAROL, 12), translacao(-1.6, 0, -.8),                        (.78, .20, .12)),
    ("cais",  cubo(),                      translacao(.6, .15, -1) @ escala(3, .3, .9),     (.54, .35, .10)),
    ("barco", casco(),                     translacao(1.4, 0, 1.2) @ rotacao_y(25),         (.17, .42, .69)),
]

for nome, (v, faces), M, cor in porto:
    print(f"{nome:6} {len(v):4} vértices {len(faces):4} faces")

# 3.2. O aramado

def desenhar_aramado(desenho, tela, faces, cor="#1C1C1C", espessura=2):
    for a, b in arestas(faces):
        desenho.line([tuple(tela[a, :2]), tuple(tela[b, :2])], fill=cor, width=espessura)

def desenhar_grade(desenho, T, lado=8):
    """Quadriculado de 1 em 1 em y = 0."""
    m = lado / 2
    for k in np.arange(-m, m + 1):
        for ponta in ([(k, 0, -m), (k, 0, m)], [(-m, 0, k), (m, 0, k)]):
            (a, b) = aplicar(T, ponta)[:, :2]
            desenho.line([tuple(a), tuple(b)], fill="#CFCFCF", width=1)

PERTO, LONGE = 0.5, 30

def aramado(cena, olho, alvo, campo, largura=640, altura=480, grade=True, espessura=2):
    imagem = Image.new("RGB", (largura, altura), "white")
    desenho = ImageDraw.Draw(imagem)
    T = para_tela(largura, altura) @ perspectiva(campo, largura / altura, PERTO, LONGE) @ olhar(olho, alvo)
    if grade:
        desenhar_grade(desenho, T)
    for nome, (v, faces), M, cor in cena:
        rgb = tuple(round(255 * c) for c in cor)          # o Pillow quer inteiros de 0 a 255
        desenhar_aramado(desenho, aplicar(T @ M, v), faces, rgb, espessura)
    return imagem

OLHO, ALVO, CAMPO = (3.5, 3, 7), (0, 1, 0), 40

imagem = aramado(porto, OLHO, ALVO, CAMPO)
imagem.save("porto.png")
display(imagem)

# 3.3. A planta ajuda a escolher a matriz

def planta(cena, meia=4):
    """A cena vista de cima, com x e z nos eixos."""
    fig, ax = plt.subplots(figsize=(5, 5))
    for nome, (v, faces), M, cor in cena:
        p = aplicar(M, v)
        for a, b in arestas(faces):
            ax.plot(p[[a, b], 0], p[[a, b], 2], color=cor, linewidth=1.5)
        ax.text(p[:, 0].mean(), p[:, 2].max() + .45, nome, color=cor, ha="center", fontsize=13)
    ax.set(xlim=(-meia, meia), ylim=(meia, -meia), aspect="equal", xlabel="x", ylabel="z",
           xticks=range(-meia, meia + 1), yticks=range(-meia, meia + 1))
    ax.grid(color="#DDDDDD"); ax.set_axisbelow(True)
    plt.show()

planta(porto)

# 3.4. A câmera também é escolha

display(aramado(porto, (3.5, 3, 7), ALVO, 22, 320, 240, espessura=1))      # campo menor
display(aramado(porto, (6.5, .5, 3), ALVO, 40, 320, 240, espessura=1))     # quase no nível da água
display(aramado(porto, (.01, 10, .01), (0, 0, 0), 40, 320, 240, espessura=1))   # de cima

# Parte 4: três conferências

def conferir_enquadramento(nome, v, olho, alvo, campo, proporcao):
    """v já no mundo. Devolve a lista de problemas."""
    na_camera = aplicar(olhar(olho, alvo), v)
    atras = int((na_camera[:, 2] > -PERTO).sum())          # a câmera olha para -z
    if atras:
        return [f"{nome}: {atras} de {len(v)} vértices atrás da câmera ou perto demais dela"]
    p = aplicar(perspectiva(campo, proporcao, PERTO, LONGE), na_camera)
    fora = int((np.abs(p[:, :2]) > 1).any(axis=1).sum())
    return [f"{nome}: {fora} de {len(v)} vértices fora da imagem"] if fora else []

def conferir_cena(cena, olho, alvo, campo, proporcao=4/3):
    """Mostra o resultado de cada objeto. Devolve True se não achou problema."""
    tudo_certo = True
    for nome, (v, faces), M, cor in cena:
        no_mundo = aplicar(M, v)
        problemas = conferir_malha(nome, no_mundo, faces) + conferir_enquadramento(nome, no_mundo, olho, alvo, campo, proporcao)
        for p in problemas:
            print("PROBLEMA |", p)
        if not problemas:
            print("certo    |", nome)
        tudo_certo = tudo_certo and not problemas
    return tudo_certo

passou = conferir_cena(porto, OLHO, ALVO, CAMPO)

# Exercício 3 (médio): a cena com defeitos

def rampa():
    """Uma cunha: base, fundo em pé, parte inclinada e duas laterais."""
    v = np.array([(-1, 0, .5), (1, 0, .5), (1, 0, -.5), (-1, 0, -.5), (1, .8, .5), (1, .8, -.5)])
    faces = [(3, 2, 1, 0),        # base
             (1, 2, 5, 4),        # fundo em pé
             (0, 4, 5, 3),        # parte inclinada
             (0, 4, 1),           # lateral da frente
             (3, 5, 2)]           # lateral de trás
    return v, faces

com_defeito = [
    ("rampa",    rampa(),    translacao(1.5, 0, 1),                            (.17, .42, .69)),
    ("torre",    cubo(),     escala(1, 3, 1) @ translacao(-1.5, 1.5, 0),       (.78, .20, .12)),
    ("pirâmide", piramide(), translacao(.5, 0, -1.5) @ escala(-1.5, 1.5, 1.5), (.54, .35, .10)),
]

display(aramado(com_defeito, OLHO, ALVO, CAMPO))
passou = conferir_cena(com_defeito, OLHO, ALVO, CAMPO)

# Parte 5: o trabalho da dupla

def minha_malha():
    """Exemplo para trocar: um tetraedro. Anotem no papel o número de cada vértice."""
    v = np.array([(0, 0, .6), (.6, 0, -.4), (-.6, 0, -.4), (0, 1, 0)])
    faces = [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]
    return v, faces

print(conferir_malha("minha malha", *minha_malha()) or "malha sem problemas")

MINHA_CENA = [
    # nome,        malha,         matriz,                                      cor (0 a 1)
    ("objeto 1",   minha_malha(), translacao(0, 0, 0),                         (.78, .20, .12)),
    ("objeto 2",   cubo(),        translacao(-1.8, .5, 0),                     (.17, .42, .69)),
    ("objeto 3",   piramide(),    translacao(1.8, 0, 0),                       (.54, .35, .10)),
]
MEU_OLHO, MEU_ALVO, MEU_CAMPO = (3, 2.5, 6), (0, .5, 0), 40

if len(MINHA_CENA) < 3:
    print("PROBLEMA | o trabalho pede três objetos")
if conferir_cena(MINHA_CENA, MEU_OLHO, MEU_ALVO, MEU_CAMPO):
    print("As conferências passaram.")

minha_imagem = aramado(MINHA_CENA, MEU_OLHO, MEU_ALVO, MEU_CAMPO)
minha_imagem.save("minha_cena_aramado.png")
display(minha_imagem)

# Desafio para entregar: a cena da dupla em aramado

r1 = None     # aula 1: quantos valores guarda uma imagem colorida de 320 x 240, com 3 por pixel?
r2 = None     # aula 2: img[12, 30] é o pixel de que coluna x e que linha y? Responda (x, y)
r3 = None     # aula 3: a reta de (0, 0) a (8, 4) passa por x = 6 em que y?
r4 = None     # aula 4: para onde translacao(5, 0) @ escala(2, 2) leva (3, 1)? Responda (x, y)
r5 = None     # aula 5: para onde rotacao_y(90) leva (0, 0, 1)? Responda (x, y, z)
r6 = None     # aula 6: qual é a normal da face (0,0,0), (1,0,0), (0,1,0), nessa ordem? Responda (x, y, z)
r7 = None     # aula 7: com f = 1 e imagem quadrada, onde cai o ponto (2, 1, -4)? Responda (x, y), entre -1 e 1
r8 = None     # aula 8: câmera em (0, 0, 5) olhando a origem. Onde (1, 0, 0) fica para a câmera? Responda (x, y, z)
r9 = None     # aula 9: em uma tela de 320 x 240, em que pixel fica o ponto (0, 0) da projeção? Responda (x, y)

def conferir_revisao(respostas):
    certas = [320 * 240 * 3, (30, 12), 3, (11, 2), (1, 0, 0), (0, 0, 1), (.5, .25), (1, 0, -5), (160, 120)]
    for k, (sua, certa) in enumerate(zip(respostas, certas), start=1):
        if sua is None:
            print(f"aula {k} | sem resposta")
        elif np.shape(sua) == np.shape(certa) and np.allclose(sua, certa):
            print(f"aula {k} | certo")
        else:
            print(f"aula {k} | reveja este ponto")

conferir_revisao([r1, r2, r3, r4, r5, r6, r7, r8, r9])

# Gabarito

# Exercício 1
# a) (-0.5, 0.5, 0.5) -> mundo (0, 2, 1) -> câmera (0, 2, -4) -> (0, 0.5) -> pixel (160, 60)
# b) (0.5, -0.5, -0.5) -> mundo (2, 0, -1) -> câmera (2, 0, -6) -> x = 2 / 6 / (4/3) = 0.25 -> pixel (200, 120)
M = translacao(1, 1, 0) @ escala(2, 2, 2)
vertices, faces = cubo()
conferir_pixel("a", (160, 60), 3)
conferir_pixel("b", (200, 120), 5)

# Exercício 2: a outra lateral é (4, 5, 2, 1) e a traseira é (5, 3, 0, 2).
# Vale começar por qualquer vértice, desde que a volta seja a mesma: (1, 4, 5, 2) também serve.
v, _ = casco()
print(conferir_malha("casco", v, [(0, 1, 2), (3, 5, 4), (3, 4, 1, 0), (4, 5, 2, 1), (5, 3, 0, 2)]) or "casco sem problemas")

# Exercício 3
# rampa: a face 3 estava em ordem horária. O certo é (0, 1, 4).
# torre: a translação foi multiplicada pela escala. Primeiro a escala, depois a translação.
# pirâmide: a escala -1.5 espelhava a malha e virava as normais para dentro.
v, faces = rampa()
faces[3] = (0, 1, 4)
corrigida = [
    ("rampa",    (v, faces), translacao(1.5, 0, 1),                           (.17, .42, .69)),
    ("torre",    cubo(),     translacao(-1.5, 1.5, 0) @ escala(1, 3, 1),      (.78, .20, .12)),
    ("pirâmide", piramide(), translacao(.5, 0, -1.5) @ escala(1.5, 1.5, 1.5), (.54, .35, .10)),
]
passou = conferir_cena(corrigida, OLHO, ALVO, CAMPO)
display(aramado(corrigida, OLHO, ALVO, CAMPO))

# Revisão
conferir_revisao([
    230400,          # 320 * 240 * 3
    (30, 12),        # a linha vem primeiro: img[y, x]
    3,               # sobe 4 em 8, então meio pixel por coluna
    (11, 2),         # primeiro dobra, (6, 2), depois soma 5 em x
    (1, 0, 0),       # quem estava na frente vai para a direita
    (0, 0, 1),       # anti-horária para quem olha de frente, então aponta para quem olha
    (.5, .25),       # divide por 4, a distância até a câmera
    (1, 0, -5),      # a câmera anda para a origem e leva o mundo junto
    (160, 120),      # o meio da imagem
])
