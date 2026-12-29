"""Aula 11: Linhas e superfícies ocultas. Versão em arquivo único do caderno."""

# Aula 11: Linhas e superfícies ocultas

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

# Aula 9: aramado
def desenhar_aramado(desenho, tela, faces, cor='#1C1C1C', espessura=2):
    for a, b in arestas(faces):
        desenho.line([tuple(tela[a, :2]), tuple(tela[b, :2])], fill=cor, width=espessura)

# Parte 1: esta face está virada para mim?

#        frente  trás  direita  esquerda  cima  baixo
contas = [4,     None, None,    None,     None, None]     # troque os None pelos seus valores

def conferir_contas(contas):
    olho = np.array([3, 2, 5])
    nomes = ["frente", "trás", "direita", "esquerda", "cima", "baixo"]
    normais = np.array([(0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)])
    pontos = np.array([(1, 1, 1), (1, 1, -1), (1, 1, 1), (-1, 1, 1), (1, 1, 1), (1, -1, 1)])
    for nome, n, p, sua in zip(nomes, normais, pontos, contas):
        if sua is None:
            print(f"{nome:9}| falta responder")
        elif np.isclose(sua, n @ (olho - p)):
            print(f"{nome:9}| certo, a face {'aparece' if sua > 0 else 'não aparece'}")
        else:
            print(f"{nome:9}| ainda não. olho - p é {tuple((olho - p).tolist())}")

conferir_contas(contas)

# 1.2. A função

def de_frente(v, face, olho):
    """True se a normal da face aponta para o lado do olho."""
    return normal(v, face) @ (np.asarray(olho) - v[face[0]]) > 0

v, faces = cubo()
v = aplicar(escala(2, 2, 2), v)
for nome, f in zip(["frente", "trás", "direita", "esquerda", "cima", "baixo"], faces):
    print(f"{nome:9}", "aparece" if de_frente(v, f, (3, 2, 5)) else "não aparece")

PERTO, LONGE = 0.5, 40

def matriz_da_camera(olho, alvo, campo, largura, altura):
    return para_tela(largura, altura) @ perspectiva(campo, largura / altura, PERTO, LONGE) @ olhar(olho, alvo)

def aramado(cena, olho, alvo, campo, largura=480, altura=360, so_frente=True):
    imagem = Image.new("RGB", (largura, altura), "white")
    desenho = ImageDraw.Draw(imagem)
    T = matriz_da_camera(olho, alvo, campo, largura, altura)
    for nome, (v, faces), M, cor in cena:
        mundo = aplicar(M, v)
        visiveis = [f for f in faces if de_frente(mundo, f, olho)] if so_frente else faces
        rgb = tuple(round(255 * c) for c in cor)
        desenhar_aramado(desenho, aplicar(T, mundo), visiveis, rgb, 2)
    return imagem

um_cubo = [("cubo", cubo(), escala(2, 2, 2), (.17, .42, .69))]
print("todas as faces:")
display(aramado(um_cubo, (3, 2, 5), (0, 0, 0), 40, so_frente=False))
print("só as de frente:")
display(aramado(um_cubo, (3, 2, 5), (0, 0, 0), 40))

# 1.3. Por que não basta olhar o z da normal

def pelo_z(v, face, olho, alvo):
    """O teste errado: olha só o z da normal no sistema da câmera."""
    na_camera = aplicar(olhar(olho, alvo), v)
    return normal(na_camera, face)[2] > 1e-9

def pintar_faces(cena, olho, alvo, campo, teste, largura=640, altura=260):
    """Pinta, na ordem da lista, as faces que passam no teste."""
    imagem = Image.new("RGB", (largura, altura), "white")
    desenho = ImageDraw.Draw(imagem)
    T = matriz_da_camera(olho, alvo, campo, largura, altura)
    for nome, (v, faces), M, cor in cena:
        mundo = aplicar(M, v)
        tela = aplicar(T, mundo)
        for f in faces:
            if teste(mundo, f):
                desenho.polygon([tuple(tela[i, :2]) for i in f], fill=tom(cor, normal(mundo, f)), outline="#1C1C1C")
    return imagem

LUZ = unitario((.4, .8, .5))

def tom(cor, n):
    """Clareia a face conforme a direção, para dar para ver onde uma termina. A aula 13 explica esta conta."""
    claro = .55 + .45 * max(0, n @ LUZ)
    return tuple(round(255 * c * claro) for c in cor)

tres = [("cubo", cubo(), translacao(x, 0, 0), (.96, .76, .18)) for x in (-1.8, 0, 1.8)]
olho, alvo = (0, 1.6, 4), (0, 0, 0)
print("pelo z da normal:")
display(pintar_faces(tres, olho, alvo, 32, lambda v, f: pelo_z(v, f, olho, alvo)))
print("pela direção até o olho:")
display(pintar_faces(tres, olho, alvo, 32, lambda v, f: de_frente(v, f, olho)))

# Parte 2: o que o descarte resolve

dois = [("perto", cubo(), translacao(.5, 0, 1), (.17, .42, .69)),          # o de perto vem primeiro na lista
        ("longe", cubo(), translacao(-.3, 0, -.6), (.96, .76, .18))]
PERFIL_VASO = [(0, 0), (.6, 0), (.9, 1.3), (.75, 1.3), (.5, .15), (0, .15)]                        # sobe por fora e desce por dentro
vaso = [("vaso", revolucao(PERFIL_VASO, 28), np.eye(4), (.78, .45, .30))]

olho = (1.5, 1.6, 5)
display(pintar_faces(dois, olho, (0, 0, 0), 34, lambda v, f: de_frente(v, f, olho), 420, 320))
display(pintar_faces(vaso, olho, (0, .6, 0), 26, lambda v, f: de_frente(v, f, olho), 420, 320))

# Parte 3: o algoritmo do pintor

ordem_no_papel = ""      # por exemplo, "ABCD"

def distancia(pontos, olho):
    """Do olho ao centro da face."""
    return np.linalg.norm(pontos.mean(axis=0) - np.asarray(olho))

def ordenar(lista, olho):
    # Escreva aqui. Dica: sorted(lista, key=lambda pontos: ..., reverse=...)
    return lista

def conferir_ordem(ordem_no_papel, ordenar):
    centros = {"A": (1, 4, -2), "B": (0, 3, 2), "C": (1, 2, 4), "D": (-2, 3, 0)}
    lado = np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)])
    quadrados = [lado + c for c in centros.values()]
    certa = "".join(sorted(centros, key=lambda n: -distancia(quadrados["ABCD".index(n)], (0, 0, 6))))
    print("a |", "certo" if ordem_no_papel.upper() == certa else "ainda não. A distância de A é 9. Faça as outras três.")
    veio = "".join("ABCD"[[np.array_equal(q, x) for x in quadrados].index(True)] for q in ordenar(quadrados, (0, 0, 6)))
    if veio == certa:
        print("b | certo")
    elif veio == certa[::-1]:
        print("b | está ao contrário: o mais perto foi pintado primeiro e vai ser coberto")
    else:
        print("b | ainda não. A ordem que saiu foi", veio)

conferir_ordem(ordem_no_papel, ordenar)

# 3.1. O pintor inteiro

def faces_visiveis(cena, olho):
    """Lista de (distância, pontos no mundo, cor) das faces de frente."""
    lista = []
    for nome, (v, faces), M, cor in cena:
        mundo = aplicar(M, v)
        for f in faces:
            if de_frente(mundo, f, olho):
                pontos = mundo[list(f)]
                lista.append((distancia(pontos, olho), pontos, tom(cor, normal(mundo, f))))
    return lista

def pintor(cena, olho, alvo, campo, largura=640, altura=420, fundo="#CFE8F2", contorno=None, uma_cor=None, parar=None):
    """fundo pode ser uma cor ou uma imagem já começada."""
    imagem = fundo.copy() if isinstance(fundo, Image.Image) else Image.new("RGB", (largura, altura), fundo)
    desenho = ImageDraw.Draw(imagem)
    T = matriz_da_camera(olho, alvo, campo, largura, altura)
    lista = faces_visiveis(cena, olho)
    lista.sort(key=lambda item: item[0], reverse=True)       # da mais longe para a mais perto
    for d, pontos, cor in lista[:parar]:
        tela = [tuple(p[:2]) for p in aplicar(T, pontos)]
        desenho.polygon(tela, fill=uma_cor or cor, outline=contorno)
    return imagem

display(pintor(dois, (1.5, 1.6, 5), (0, 0, 0), 34, 420, 320, "white"))
display(pintor(vaso, (1.5, 1.6, 5), (0, .6, 0), 26, 420, 320, "white"))

# 3.2. A praça

def objeto(nome, lugar, pecas):
    """Um objeto feito de várias peças. lugar é a matriz do objeto inteiro."""
    return [(nome, malha, lugar @ M, cor) for malha, M, cor in pecas]

casa = [(cubo(),     translacao(0, .7, 0) @ escala(2, 1.4, 2),       (.93, .87, .74)),
        (piramide(), translacao(0, 1.4, 0) @ escala(2.4, 1.1, 2.4),  (.72, .32, .23))]
arvore = [(revolucao([(0, 0), (.14, 0), (.12, .7), (0, .7)], 10),            np.eye(4), (.42, .29, .20)),
          (revolucao([(0, .5), (.62, .55), (.42, 1.15), (0, 2.1)], 16),      np.eye(4), (.24, .50, .30))]
PERFIL_FONTE = [(0, 0), (.9, 0), (.95, .12), (.25, .22), (.16, .75), (.55, .95), (.62, 1.1), (.5, 1.02), (0, .92)]
taca = [(revolucao(PERFIL_FONTE, 28), np.eye(4), (.75, .77, .80))]

praca = (objeto("casa",     translacao(-1.7, 0, -1.2) @ rotacao_y(25),            casa)
         + objeto("fonte",  translacao(1.1, 0, 1.1),                              taca)
         + objeto("árvore", translacao(1.9, 0, -1.7) @ escala(1.1, 1.1, 1.1),     arvore)
         + objeto("árvore", translacao(-2.9, 0, 1.3) @ escala(.8, .8, .8),        arvore))

OLHO, ALVO, CAMPO = (4.2, 3.4, 6.6), (0, .7, 0), 42

total = sum(len(faces) for _, (v, faces), _, _ in praca)
visiveis = len(faces_visiveis(praca, OLHO))
print(f"{total} faces na praça, {visiveis} de frente")

for parar in (30, 120, None):
    display(pintor(praca, OLHO, ALVO, CAMPO, parar=parar))

# 3.3. Linhas ocultas de graça

display(pintor(praca, OLHO, ALVO, CAMPO, fundo="white", uma_cor="white", contorno="#1C1C1C"))

# Parte 4: quando o pintor erra

quadrado = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5)])
chao = [("chão", (quadrado, [(0, 1, 2, 3)]), escala(9, 1, 9), (.56, .72, .47))]

display(pintor(chao + praca, OLHO, ALVO, CAMPO))

so_o_chao = pintor(chao, OLHO, ALVO, CAMPO)
imagem = pintor(praca, OLHO, ALVO, CAMPO, fundo=so_o_chao)
imagem.save("praca_pintada.png")
display(imagem)

def chao_em_pedacos(lado, n):
    """O mesmo chão, em n x n quadrados."""
    passo = lado / n
    meio = (n - 1) / 2
    return [("chão", (quadrado, [(0, 1, 2, 3)]), translacao((i - meio) * passo, 0, (j - meio) * passo) @ escala(passo, 1, passo),
             (.56, .72, .47)) for i in range(n) for j in range(n)]

display(pintor(chao_em_pedacos(9, 12) + praca, OLHO, ALVO, CAMPO))

# 4.2. Três faixas em ciclo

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

OLHO_FAIXAS, ALVO_FAIXAS, CAMPO_FAIXAS = (0, 0, 6), (0, 0, 0), 40

def pintar_na_ordem(v, faces, cores, ordem, tamanho=300):
    """Pinta as faces exatamente na ordem dada."""
    imagem = Image.new("RGB", (tamanho, tamanho), "white")
    desenho = ImageDraw.Draw(imagem)
    tela = aplicar(matriz_da_camera(OLHO_FAIXAS, ALVO_FAIXAS, CAMPO_FAIXAS, tamanho, tamanho), v)
    for k in ordem:
        desenho.polygon([tuple(tela[i, :2]) for i in faces[k]], fill=tuple(round(255 * c) for c in cores[k]))
    return imagem

v, faces, cores = caso_dificil()
distancias = [distancia(v[list(f)], OLHO_FAIXAS) for f in faces]
ordem = sorted(range(len(faces)), key=lambda k: distancias[k], reverse=True)
print("ordem de pintura:", ordem)
display(pintar_na_ordem(v, faces, cores, ordem, 420))

from itertools import permutations

faixas = [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)]            # cada faixa como uma face só
cores_das_faixas = [VERMELHO, AZUL, AMARELO]
nomes = ["vermelha", "azul", "amarela"]

fig, eixos = plt.subplots(2, 3, figsize=(9, 6.4))
for eixo, ordem in zip(eixos.flat, permutations(range(3))):
    eixo.imshow(pintar_na_ordem(v, faixas, cores_das_faixas, ordem))
    eixo.set_title(", ".join(nomes[k] for k in ordem), fontsize=10)
    eixo.axis("off")
plt.show()

# 4.3. Dois triângulos que se atravessam

v2, faces2, cores2 = triangulos_cruzados()
for ordem in [(0, 1), (1, 0)]:
    display(pintar_na_ordem(v2, faces2, cores2, ordem, 260))

# Exercício 3 (médio): cortar para poder ordenar

v_cortada = np.vstack([v, [(0, -1.1, 0), (0, -.6, 0)]])          # os pontos 12 e 13 ficam no meio da vermelha
cortadas = [(0, 12, 13, 3), (12, 1, 2, 13), (4, 5, 6, 7), (8, 9, 10, 11)]
cores_cortadas = [VERMELHO, VERMELHO, AZUL, AMARELO]

minha_ordem = [0, 1, 2, 3]      # troque a ordem

def conferir_corte(ordem):
    if sorted(ordem) != [0, 1, 2, 3]:
        print("use cada número de 0 a 3 uma vez")
        return
    antes = lambda a, b: ordem.index(a) < ordem.index(b)
    regras = [(3, 0, "a amarela precisa vir antes da metade esquerda da vermelha"),
              (2, 3, "a azul precisa vir antes da amarela"),
              (1, 2, "a metade direita da vermelha precisa vir antes da azul")]
    faltam = [texto for a, b, texto in regras if not antes(a, b)]
    print("certo" if not faltam else "ainda não: " + faltam[0])

conferir_corte(minha_ordem)
display(pintar_na_ordem(v_cortada, cortadas, cores_cortadas, minha_ordem))

# Parte 5: o custo

def vezes_por_pixel(cena, olho, alvo, campo, largura=640, altura=420):
    T = matriz_da_camera(olho, alvo, campo, largura, altura)
    contagem = np.zeros((altura, largura), dtype=int)
    for d, pontos, cor in faces_visiveis(cena, olho):
        mascara = Image.new("1", (largura, altura))
        ImageDraw.Draw(mascara).polygon([tuple(p[:2]) for p in aplicar(T, pontos)], fill=1)
        contagem += np.array(mascara, dtype=int)
    return contagem

contagem = vezes_por_pixel(chao_em_pedacos(9, 12) + praca, OLHO, ALVO, CAMPO)
print("média nos pixels pintados:", round(contagem[contagem > 0].mean(), 2))
print("no pior pixel:", contagem.max())

# Parte 6: e se a decisão fosse por pixel?

x = np.linspace(-1.4, 1.4, 5)
z_vermelho = np.interp(x, [-1.4, 1.4], [.6, -.6])       # no meio, y = 0
z_azul = np.interp(x, [-1.4, 1.4], [-.6, .6])

print("     x   vermelho   azul   na frente")
for xi, a, b in zip(x, 6 - z_vermelho, 6 - z_azul):
    print(f"{xi:6.1f} {a:9.1f} {b:7.1f}   {'empate' if np.isclose(a, b) else 'vermelho' if a < b else 'azul'}")

# Desafio para entregar: a cena da dupla sem linhas de trás

MINHA_CENA = [
    # nome,      malha,      matriz,                                   cor (0 a 1)
    ("objeto 1", cubo(),     translacao(-1.2, .5, 0),                  (.78, .20, .12)),
    ("objeto 2", piramide(), translacao(.4, 0, -.6) @ escala(1, 2, 1), (.17, .42, .69)),
]
MEU_OLHO, MEU_ALVO, MEU_CAMPO = (3, 2.5, 6), (0, .5, 0), 40

minha_imagem = pintor(MINHA_CENA, MEU_OLHO, MEU_ALVO, MEU_CAMPO, fundo="white")
minha_imagem.save("minha_cena_pintada.png")
display(minha_imagem)

# Gabarito

# Exercício 1: três faces aparecem, três não
conferir_contas([4, -6, 2, -4, 1, -3])

# Exercício 2
# A: (1, 4, -8) -> 9     D: (-2, 3, -6) -> 7     B: (0, 3, -4) -> 5     C: (1, 2, -2) -> 3
def ordenar(lista, olho):
    return sorted(lista, key=lambda pontos: distancia(pontos, olho), reverse=True)

conferir_ordem("ADBC", ordenar)

# Exercício 3: metade direita da vermelha, azul, amarela, metade esquerda da vermelha
conferir_corte([1, 2, 3, 0])
display(pintar_na_ordem(v_cortada, cortadas, cores_cortadas, [1, 2, 3, 0]))
