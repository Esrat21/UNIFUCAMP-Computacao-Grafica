"""Aula 15: Laboratório de texturas. Versão em arquivo único do caderno."""

# Aula 15: Laboratório de texturas

from math import cos, sin, tan, radians, pi
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def mostrar(imagens, titulos=None, lado=4):
    """Mostra imagens lado a lado, sem suavizar. Aceita tabelas de 0 a 1 e imagens do Pillow."""
    fig, eixos = plt.subplots(1, len(imagens), figsize=(lado * len(imagens), lado), squeeze=False)
    for ax, imagem, titulo in zip(eixos[0], imagens, titulos or [""] * len(imagens)):
        ax.imshow(imagem, interpolation="nearest"); ax.set_title(titulo); ax.axis("off")
    plt.show()

def conferir(respostas):
    for nome, veio, certo in respostas:
        try:
            ok = np.shape(veio) == np.shape(certo) and np.allclose(veio, certo, atol=.011)
        except ValueError:                              # pares de tamanhos diferentes, como (0,5, 0)
            ok = False
        print(f"certo  | {nome}" if ok else f"errado | {nome}: veio {veio}, esperado {certo}")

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

def para_pixels(v, camera, projecao, q):
    """Devolve (x, y, z) na tela e o w de cada vértice."""
    clip = homogeneas(v) @ (projecao @ camera).T
    w = clip[:, 3]
    return aplicar(para_tela(q.largura, q.altura), clip[:, :3] / w[:, None]), w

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

def normais_dos_vertices(v, faces):
    """Soma das normais das faces vizinhas, com tamanho 1."""
    n = np.zeros((len(v), 3))
    for f in faces:
        n[list(f)] += normal(v, f)
    return unitarios(n)

# Parte 1: a imagem que vamos colar

def xadrez(casas=8, lado=64, clara=(.93, .90, .82), escura=(.25, .32, .40)):
    y, x = np.mgrid[:lado, :lado]                       # a linha e a coluna de cada texel
    impar = (x * casas // lado + y * casas // lado) % 2
    return np.where(impar[..., None], np.array(escura), np.array(clara))

def tijolo(lado=96, fiadas=6):
    sorteio = np.random.default_rng(3)
    y, x = np.mgrid[:lado, :lado]
    altura, largura = lado // fiadas, lado // 3
    fiada = y // altura
    x = (x + (fiada % 2) * largura // 2) % lado         # fiadas ímpares andam meio tijolo
    tom = sorteio.uniform(.8, 1.08, (fiadas, 3))[fiada, x // largura]
    cor = np.array([.68, .30, .22]) * tom[..., None] * sorteio.uniform(.94, 1.04, (lado, lado, 1))
    cor[(y % altura < 2) | (x % largura < 2)] = (.80, .77, .72)
    return np.clip(cor, 0, 1)

print(xadrez().shape)
mostrar([xadrez(), tijolo()], ["xadrez", "tijolo"])

def madeira(altura=128, largura=128, tabuas=4, semente=7):
    """Tábuas deitadas, com veios feitos de senos."""
    sorteio = np.random.default_rng(semente)
    y, x = np.mgrid[:altura, :largura]
    alta = altura // tabuas
    qual = np.minimum(y // alta, tabuas - 1)
    fase = sorteio.uniform(0, 9, tabuas)[qual]
    tom = sorteio.uniform(.85, 1.1, tabuas)[qual]
    veio = np.sin((y % alta) * .9 + 2.2 * np.sin(x * 2 * pi / largura + fase) + 3 * fase)
    cor = np.array([.74, .52, .30]) * (tom * (1 + .10 * veio))[..., None]
    cor[y % alta < 2] *= .4                             # a fresta entre as tábuas
    return np.clip(cor, 0, 1)

def lado_do_caixote(setas=True, n=128, borda=16):
    """Tábuas com moldura, pregos e, se pedido, as setas de "este lado para cima"."""
    t = madeira(n, n, 4)
    ripa = madeira(borda, n, 1, semente=2) * .85
    t[:borda], t[-borda:] = ripa, ripa
    em_pe = np.rot90(madeira(borda, n, 1, semente=5) * .85)
    t[:, :borda], t[:, -borda:] = em_pe, em_pe
    for a in (borda, n - borda - 1):
        t[a, borda:-borda] *= .4
        t[borda:-borda, a] *= .4
    y, x = np.mgrid[:n, :n]
    for cx in (7, n - 8):
        for cy in (7, n - 8):
            t[(x - cx) ** 2 + (y - cy) ** 2 < 7] = .2
    if setas:
        for cx in (n // 2 - 18, n // 2 + 18):
            ponta = (y >= 34) & (y < 58) & (abs(x - cx) <= (y - 34) * .6)
            haste = (y >= 58) & (y < 92) & (abs(x - cx) <= 5)
            t[ponta | haste] = (.20, .13, .10)
    return t

def cartaz():
    """Um cartaz de viagem. Não tem simetria nenhuma, de propósito: assim dá para ver se ele saiu virado."""
    imagem = Image.new("RGB", (160, 120), "#7CC6DE")
    d = ImageDraw.Draw(imagem)
    d.ellipse((16, 12, 46, 42), fill="#FFD84D")                                  # sol, em cima à esquerda
    d.rectangle((0, 74, 160, 120), fill="#2F7FA8")
    d.polygon([(0, 120), (0, 100), (70, 108), (110, 120)], fill="#EAD7A0")       # areia
    d.polygon([(84, 80), (138, 80), (128, 92), (94, 92)], fill="#C8321F")        # casco
    d.line((108, 28, 108, 80), fill="#4F3027", width=3)
    d.polygon([(112, 30), (112, 74), (140, 74)], fill="#FFFFFF")                 # vela maior, à direita
    d.polygon([(104, 40), (104, 74), (86, 74)], fill="#F1E3C6")
    d.rectangle((0, 0, 159, 119), outline="#FFFFFF", width=5)
    return de_imagem(imagem)

def de_imagem(imagem):
    """Imagem do Pillow para tabela de 0 a 1."""
    return np.asarray(imagem.convert("RGB"), dtype=float) / 255

mostrar([madeira(), lado_do_caixote(), cartaz()], ["madeira", "lado_do_caixote", "cartaz"])

# Parte 2: o endereço dentro da imagem

minhas_letras = ["", "", "", ""]       # a, b, c, d

LETRAS = np.array([list("ABCD"), list("EFGH"), list("IJKL"), list("MNOP")])

def conferir_letras(letras):
    for item, veio, certa in zip("abcd", letras, "AKPF"):
        print(f"certo  | {item})" if veio == certa else f"errado | {item}) veio '{veio}', esperado '{certa}'")

conferir_letras(minhas_letras)

# Exercício 2 (médio): `minha_amostra`

def minha_amostra(textura, uv):
    h, w = textura.shape[:2]
    colunas = np.zeros(len(uv), dtype=int)      # troque
    linhas = np.zeros(len(uv), dtype=int)       # troque: atenção ao v, que cresce para cima
    return textura[linhas, colunas]

def testar_amostra(funcao):
    numeros = np.arange(16.).reshape(4, 4)[..., None] * np.ones(3)       # 0 é o A, 15 é o P
    casos = [((.1, .9), "A"), ((.6, .3), "K"), ((.9, .1), "P"), ((1.35, .6), "F"), ((-.1, .9), "D"), ((.3, 1.2), "N")]
    for (u, v), certa in casos:
        veio = "ABCDEFGHIJKLMNOP"[int(funcao(numeros, np.array([[u, v]]))[0, 0])]
        print(f"certo  | ({u}, {v})" if veio == certa else f"errado | ({u}, {v}): veio {veio}, esperado {certa}")

testar_amostra(minha_amostra)

def amostrar(textura, uv, linear=False):
    """textura: (h, w, 3), de 0 a 1. uv: (n, 2). u para a direita, v para CIMA. Fora de 0 a 1, repete."""
    h, w = textura.shape[:2]
    x, y = (uv[:, 0] % 1) * w, ((1 - uv[:, 1]) % 1) * h
    if not linear:
        return textura[np.minimum(y.astype(int), h - 1), np.minimum(x.astype(int), w - 1)]
    x, y = x - .5, y - .5                                          # agora os inteiros são os centros dos texels
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]                  # quanto andou do texel x0 para o seguinte
    texel = lambda coluna, linha: textura[linha % h, coluna % w]
    em_cima = texel(x0, y0) * (1 - fx) + texel(x0 + 1, y0) * fx
    embaixo = texel(x0, y0 + 1) * (1 - fx) + texel(x0 + 1, y0 + 1) * fx
    return em_cima * (1 - fy) + embaixo * fy

testar_amostra(amostrar)

# Parte 3: ir ou voltar?

def rotacao_z(graus):
    """Aula 5: a rotação da Aula 4, com uma coordenada a mais."""
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], dtype=float)

imagem = cartaz()
h, w = imagem.shape[:2]
M = translacao(150, 25, 0) @ rotacao_z(20) @ escala(1.8, 1.8, 1)      # amplia, gira e leva para o lugar

def colar_indo(largura, altura):
    tela = np.ones((altura, largura, 3)) * .15
    y, x = np.mgrid[:h, :w]
    texels = np.stack([x.ravel() + .5, y.ravel() + .5, np.zeros(h * w)], axis=1)
    destino = aplicar(M, texels)[:, :2].astype(int)
    cabe = (destino >= 0).all(axis=1) & (destino[:, 0] < largura) & (destino[:, 1] < altura)
    tela[destino[cabe, 1], destino[cabe, 0]] = imagem[y.ravel(), x.ravel()][cabe]
    return tela

indo = colar_indo(440, 330)
mostrar([indo], ["texel por texel, para a frente"], lado=6)
print("texels:", h * w, "  área do cartaz na tela:", round(h * w * 1.8 ** 2), "pixels")

def colar_voltando(largura, altura):
    tela = np.ones((altura, largura, 3)) * .15
    y, x = np.mgrid[:altura, :largura]
    pixels = np.stack([x.ravel() + .5, y.ravel() + .5, np.zeros(largura * altura)], axis=1)
    local = aplicar(np.linalg.inv(M), pixels)
    u, v = local[:, 0] / w, 1 - local[:, 1] / h
    dentro = (u >= 0) & (u < 1) & (v > 0) & (v <= 1)
    tela[y.ravel()[dentro], x.ravel()[dentro]] = amostrar(imagem, np.stack([u, v], axis=1)[dentro])
    return tela, dentro.reshape(altura, largura)

voltando, area = colar_voltando(440, 330)
furos = (np.abs(indo - .15).max(axis=2) < 1e-9) & area
print(f"indo, ficaram {furos.sum()} furos em {area.sum()} pixels ({100 * furos.sum() / area.sum():.0f}%)")
mostrar([indo[90:190, 170:270], voltando[90:190, 170:270]], ["indo", "voltando"])

# Parte 4: a textura no triângulo

q = Quadro(320, 240)
na_tela = np.array([(30., 220, 0), (290, 220, 0), (290, 25, 0), (30, 25, 0)])      # baixo-esq., baixo-dir., cima-dir., cima-esq.
uv = np.array([(0., 0), (1, 0), (1, 1), (0, 1)])
for t in ([0, 1, 2], [0, 2, 3]):
    triangulo(q, na_tela[t], np.ones(3), uv[t], lambda a: amostrar(cartaz(), a))
display(q.imagem())

# 4.1. As linhas que entortam

PISO = np.array([(-2., 0, 2), (2, 0, 2), (2, 0, -2), (-2, 0, -2)])
OLHO_PISO = (0, 1.8, 5.2)

def piso_simples(usar_w, largura=420, altura=300):
    q = Quadro(largura, altura, (.81, .91, .95))
    tela, w = para_pixels(PISO, olhar(OLHO_PISO, (0, 0, .2)), perspectiva(44, largura / altura, .5, 60), q)
    if not usar_w:
        w = np.ones(4)
    for t in ([0, 1, 2], [0, 2, 3]):
        triangulo(q, tela[t], w[t], uv[t], lambda a: amostrar(xadrez(4), a))
    return q.imagem()

mostrar([piso_simples(False), piso_simples(True)], ["w = 1, 1, 1", "w de verdade"], lado=6)

# Exercício 3 (médio): onde é o meio?

u_direto = 0
u_sobre_w = 0
um_sobre_w = 0
u_certo = 0

def conferir_meio(direto, sobre, um, certo):
    conferir([("a) u direto", direto, .5), ("b) mistura de u/w", sobre, 1 / 6), ("b) mistura de 1/w", um, 2 / 3), ("c) u certo", certo, .25)])

conferir_meio(u_direto, u_sobre_w, um_sobre_w, u_certo)

alturas = [aplicar(perspectiva(60, 1, .5, 10), [(0, -1, -d)])[0, 1] for d in (1, 1.5, 3)]
print("na tela:", np.round(alturas, 3), "  meio entre as pontas:", round((alturas[0] + alturas[2]) / 2, 3))

# 4.2. O caixote

INTEIRA = [(0, 0), (1, 0), (1, 1), (0, 1)]

def desenhar(q, v, faces, camera, projecao, olho, luz, cor=(1, 1, 1), modo="constante", uv=None, textura=None, linear=False,
             so_frente=True, normais=None, **material):
    """A função da Aula 14, com textura. uv: uma lista por face, com um par (u, v) por canto. textura substitui cor."""
    tela, w = para_pixels(v, camera, projecao, q)
    if normais is None:
        normais = normais_dos_vertices(v, faces)
    com_imagem = textura is not None
    if modo == "gouraud":
        cores = reflexao(v, normais, (1, 1, 1) if com_imagem else cor, olho, luz, **material)
    for k, f in enumerate(faces):
        if so_frente and not de_frente(v, f, olho):
            continue
        if w[list(f)].min() <= 0:
            raise ValueError(f"a face {k} tem um vértice atrás da câmera: encurte a peça ou afaste a câmera")
        centro, n = v[list(f)].mean(axis=0)[None], normal(v, f)[None]
        for i in range(1, len(f) - 1):
            canto = [0, i, i + 1]
            t = [f[c] for c in canto]
            enderecos = np.array([uv[k][c] for c in canto], dtype=float) if com_imagem else np.zeros((3, 2))
            base = (lambda a: amostrar(textura, a[:, -2:], linear)) if com_imagem else (lambda a: np.asarray(cor, dtype=float))
            if modo == "sem luz":
                triangulo(q, tela[t], w[t], enderecos, lambda a: base(a))
            elif modo == "constante":
                triangulo(q, tela[t], w[t], enderecos, lambda a: reflexao(centro, n, base(a), olho, luz, **{**material, "ks": 0}))
            elif modo == "gouraud":
                triangulo(q, tela[t], w[t], np.hstack([cores[t], enderecos]), lambda a: a[:, :3] * (base(a) if com_imagem else 1))
            else:
                triangulo(q, tela[t], w[t], np.hstack([v[t], normais[t], enderecos]),
                          lambda a: reflexao(a[:, :3], a[:, 3:6], base(a), olho, luz, **material))

OLHO, LUZ = (1.5, 1.2, 2.6), (3, 6, 5)

def foto_da_caixa(uv, textura, modo="constante", linear=False, lado=360):
    q = Quadro(lado, lado)
    v, faces = cubo()
    desenhar(q, v, faces, olhar(OLHO, (0, 0, 0)), perspectiva(32, 1, .5, 30), OLHO, LUZ, modo=modo, uv=uv, textura=textura, linear=linear, ka=.2, kd=.9)
    return q.imagem()

mostrar([foto_da_caixa([INTEIRA] * 6, lado_do_caixote(), "sem luz"), foto_da_caixa([INTEIRA] * 6, lado_do_caixote())], ["sem luz", "com luz"])

minha_textura = cartaz()
display(foto_da_caixa([INTEIRA] * 6, minha_textura))

# Exercício 4 (médio): o UV do caixote

def folha_do_caixote():
    return np.hstack([lado_do_caixote(), lado_do_caixote(setas=False)])

LATERAL = [(0, 0), (1, 0), (1, 1), (0, 1)]       # troque
TAMPA = [(0, 0), (1, 0), (1, 1), (0, 1)]         # troque

def conferir_uv(lateral, tampa):
    conferir([("LATERAL", lateral, [(0, 0), (.5, 0), (.5, 1), (0, 1)]), ("TAMPA", tampa, [(.5, 0), (1, 0), (1, 1), (.5, 1)])])

conferir_uv(LATERAL, TAMPA)
UV_CAIXOTE = [LATERAL] * 4 + [TAMPA] * 2         # frente, trás, direita, esquerda; cima, baixo
mostrar([folha_do_caixote(), foto_da_caixa(UV_CAIXOTE, folha_do_caixote())], ["a folha", "o caixote"])

# Parte 5: chegar perto e repetir

def recorte(linear, lado=300):
    """Um pedaço do cartaz, muito ampliado."""
    y, x = np.mgrid[:lado, :lado]
    uv = np.stack([.52 + .22 * (x.ravel() + .5) / lado, .66 - .29 * (y.ravel() + .5) / lado], axis=1)
    return amostrar(cartaz(), uv, linear).reshape(lado, lado, 3)

mostrar([recorte(False), recorte(True)], ["vizinho mais próximo", "bilinear"], lado=5)

# Exercício 5 (fácil): bilinear no papel

em_cima = 0
embaixo = 0
resultado = 0

def conferir_bilinear(em_cima, embaixo, resultado):
    conferir([("em cima", em_cima, .3), ("embaixo", embaixo, .5), ("resultado", resultado, .4)])

conferir_bilinear(em_cima, embaixo, resultado)

# 5.2. Repetir

def parede(repete_u, repete_v):
    v = np.array([(-3., 0, 0), (3, 0, 0), (3, 3, 0), (-3, 3, 0)])
    uv = [[(0, 0), (repete_u, 0), (repete_u, repete_v), (0, repete_v)]]
    q = Quadro(420, 240, (.81, .91, .95))
    olho = (-1.5, 1.7, 6.6)
    desenhar(q, v, [(0, 1, 2, 3)], olhar(olho, (0, 1.4, 0)), perspectiva(36, 420 / 240, .5, 30), olho, (-2, 5, 6), uv=uv, textura=tijolo(), ka=.4, kd=.6)
    return q.imagem()

mostrar([parede(1, 1), parede(6, 3)], ["uma vez", "6 por 3"], lado=6)

# Exercício 6 (fácil): o chão

repete_x = 1
repete_z = 1

conferir([("largura", repete_x, 12.5), ("profundidade", repete_z, 10)])

# Parte 6: o pátio

def retangulo(canto, lado_u, lado_v):
    """Quatro vértices: o canto de baixo à esquerda e dois lados."""
    c, a, b = (np.asarray(p, dtype=float) for p in (canto, lado_u, lado_v))
    return np.array([c, c + a, c + a + b, c + b]), [(0, 1, 2, 3)]

def repetir(u, v):
    return [[(0, 0), (u, 0), (u, v), (0, v)]]

UV_FOLHA = [[(0, 0), (.5, 0), (.5, 1), (0, 1)]] * 4 + [[(.5, 0), (1, 0), (1, 1), (.5, 1)]] * 2

def patio():
    """Lista de peças: vértices no mundo, faces, uv e textura."""
    v, faces = cubo()
    grande = aplicar(translacao(-1.0, .6, -.6) @ rotacao_y(24) @ escala(1.2, 1.2, 1.2), v)
    pequeno = aplicar(translacao(.75, .4, .35) @ rotacao_y(-18) @ escala(.8, .8, .8), v)
    em_cima = aplicar(translacao(-1.05, 1.55, -.6) @ rotacao_y(-8) @ escala(.7, .7, .7), v)
    folha = folha_do_caixote()
    return [(*retangulo((-5, 0, 4.4), (10, 0, 0), (0, 0, -8)), repetir(12.5, 10), xadrez(2, clara=(.80, .78, .72), escura=(.47, .50, .52))),
            (*retangulo((-4, 0, -2.5), (8, 0, 0), (0, 3.2, 0)), repetir(8, 3.2), tijolo()),
            (*retangulo((.5, 1.15, -2.48), (1.8, 0, 0), (0, 1.35, 0)), repetir(1, 1), cartaz()),
            (grande, faces, UV_FOLHA, folha), (pequeno, faces, UV_FOLHA, folha), (em_cima, faces, UV_FOLHA, folha)]

OLHO_PATIO, ALVO_PATIO, LUZ_PATIO, CEU = (1.7, 2.1, 6.2), (-.15, .95, -.6), (3, 6, 5), (.81, .91, .95)

def desenhar_patio(largura, altura, linear=True):
    q = Quadro(largura, altura, CEU)
    camera, projecao = olhar(OLHO_PATIO, ALVO_PATIO), perspectiva(40, largura / altura, .5, 60)
    for v, faces, uv, textura in patio():
        desenhar(q, v, faces, camera, projecao, OLHO_PATIO, LUZ_PATIO, modo="phong" if len(faces) == 1 else "constante",
                 uv=uv, textura=textura, linear=linear, ka=.35, kd=.7, ks=0)
    return q

inicio = perf_counter()
foto = desenhar_patio(640, 420).imagem()
print(f"{perf_counter() - inicio:.2f} s, {sum(len(f) - 2 for _, faces, _, _ in patio() for f in faces)} triângulos")
foto.save("patio.png")
display(foto)

# 6.1. Uma foto sua

import os

def carregar_textura(arquivo, lado=256):
    imagem = Image.open(arquivo).convert("RGB")
    n = min(imagem.size)
    esquerda, topo = (imagem.width - n) // 2, (imagem.height - n) // 2
    return de_imagem(imagem.crop((esquerda, topo, esquerda + n, topo + n)).resize((lado, lado)))

ARQUIVO = "minha_foto.jpg"                       # troque pelo nome do seu arquivo
if os.path.exists(ARQUIVO):
    display(foto_da_caixa([INTEIRA] * 6, carregar_textura(ARQUIVO), linear=True))
else:
    print("ainda não há", ARQUIVO, "nesta pasta")

# 6.2. Textura em peça redonda

def uv_revolucao(perfil, n):
    """UV para revolucao(perfil, n), na mesma ordem das faces."""
    m = len(perfil) - 1
    return [[(k / n, i / m), ((k + 1) / n, i / m), ((k + 1) / n, (i + 1) / m), (k / n, (i + 1) / m)] for i in range(m) for k in range(n)]

def foto_da_lata(textura, giro=0, lados=24, lado=360):
    q = Quadro(lado, lado)
    olho = (0, 1.9, 4.2)
    camera, projecao = olhar(olho, (0, .62, 0)), perspectiva(28, 1, .5, 30)
    corpo = [(.5, 0), (.5, 1.2)]
    v, faces = revolucao(corpo, lados)
    desenhar(q, aplicar(rotacao_y(giro), v), faces, camera, projecao, olho, (3, 5, 5), modo="phong", uv=uv_revolucao(corpo, lados), textura=textura, linear=True)
    v, faces = revolucao([(.5, 1.2), (.46, 1.24), (.44, 1.2), (0, 1.2)], lados)
    desenhar(q, v, faces, camera, projecao, olho, (3, 5, 5), cor=(.75, .77, .8), modo="constante")
    return q.imagem()

mostrar([cartaz(), foto_da_lata(cartaz(), 8), foto_da_lata(cartaz(), 170)], ["o rótulo", "de um lado", "do outro"])

# Desafio para entregar: uma embalagem

def minha_folha():
    """160 por 160 texels. Frente de 80 x 120, lado de 40 x 120, tampa de 80 x 40."""
    imagem = Image.new("RGB", (160, 160), "#DDDDDD")
    d = ImageDraw.Draw(imagem)
    d.rectangle((0, 40, 79, 159), fill="#2F7D4F")          # frente
    d.rectangle((80, 40, 119, 159), fill="#1F5A38")        # lado
    d.rectangle((0, 0, 79, 39), fill="#FFD84D")            # tampa
    return de_imagem(imagem)

meu_uv = [INTEIRA] * 6                                      # troque: frente, trás, direita, esquerda, cima, baixo
q = Quadro(480, 360, CEU)
v, faces = cubo()
desenhar(q, aplicar(escala(1, 1.5, .5), v), faces, olhar((1.6, 1.3, 3.2), (0, 0, 0)), perspectiva(36, 480 / 360, .5, 30), (1.6, 1.3, 3.2), LUZ,
         uv=meu_uv, textura=minha_folha(), ka=.35, kd=.7)
q.imagem().save("embalagem.png")
display(q.imagem())

# Para fechar: olhe para o fundo do chão

def chao_comprido(largura, altura, olho_y=1.6, linear=False):
    v, faces = retangulo((-30, 0, 3), (60, 0, 0), (0, 0, -60))
    olho = (0, olho_y, 5)
    q = Quadro(largura, altura, CEU)
    desenhar(q, v, faces, olhar(olho, (0, olho_y - .7, 0)), perspectiva(45, largura / altura, .5, 80), olho, LUZ, modo="sem luz",
             uv=repetir(60, 60), textura=xadrez(2), linear=linear)
    return q.imagem()

display(chao_comprido(480, 300))

a, b = [np.asarray(chao_comprido(480, 300, y), dtype=int) for y in (1.6, 1.62)]
mudou = np.abs(a - b).max(axis=2) > 30
print("a câmera subiu 2 centímetros. Pixels que trocaram de cor:")
for nome, topo, base in (("no fundo", 110, 125), ("no meio", 150, 190), ("perto", 240, 300)):
    print(f"  {nome:9s} {100 * mudou[topo:base].mean():3.0f}%")

quadros = [chao_comprido(480, 300, 1.6 + .02 * sin(2 * pi * i / 12)) for i in range(12)]
quadros[0].save("cintila.gif", save_all=True, append_images=quadros[1:], duration=120, loop=0)
print("Abra cintila.gif: a câmera sobe e desce 2 centímetros, como a cabeça de quem anda.")

# Gabarito

# Exercício 1
# a) coluna int(0,1 x 4) = 0, linha int(0,1 x 4) = 0: A
# b) coluna int(2,4) = 2, linha int(0,7 x 4) = int(2,8) = 2: K
# c) coluna int(3,6) = 3, linha int(0,9 x 4) = 3: P
# d) 1,35 vira 0,35: coluna int(1,4) = 1, linha int(0,4 x 4) = 1: F
conferir_letras(["A", "K", "P", "F"])

# Exercício 2
def minha_amostra(textura, uv):
    h, w = textura.shape[:2]
    colunas = ((uv[:, 0] % 1) * w).astype(int)
    linhas = (((1 - uv[:, 1]) % 1) * h).astype(int)
    return textura[linhas, colunas]

testar_amostra(minha_amostra)

# Exercício 3
# a) 0,5 x 0 + 0,5 x 1 = 0,5
# b) u/w: 0,5 x 0/1 + 0,5 x 1/3 = 1/6.   1/w: 0,5 x 1/1 + 0,5 x 1/3 = 2/3
# c) 1/6 dividido por 2/3 = 1/4
conferir_meio(.5, 1 / 6, 2 / 3, 1 / 4)

# Exercício 4
LATERAL = [(0, 0), (.5, 0), (.5, 1), (0, 1)]
TAMPA = [(.5, 0), (1, 0), (1, 1), (.5, 1)]
conferir_uv(LATERAL, TAMPA)
display(foto_da_caixa([LATERAL] * 4 + [TAMPA] * 2, folha_do_caixote()))

# Exercício 5
# em cima: 0,75 x 0,2 + 0,25 x 0,6 = 0,3.   embaixo: 0,75 x 0,4 + 0,25 x 0,8 = 0,5.   meio: 0,4
conferir_bilinear(.3, .5, .4)

# Exercício 6: a imagem tem 2 casas de 0,4 metro, então cobre 0,8 metro
conferir([("largura", 10 / .8, 12.5), ("profundidade", 8 / .8, 10)])

# Desafio: uma solução. A caixa tem 1,0 x 1,5 x 0,5; a folha tem 160 x 160 texels.
def folha_do_suco():
    imagem = Image.new("RGB", (160, 160), "#F4EFE2")
    d = ImageDraw.Draw(imagem)
    d.rectangle((0, 40, 79, 159), fill="#F2B632")                                    # frente: 80 x 120
    d.ellipse((16, 62, 64, 110), fill="#E8742C"); d.ellipse((24, 68, 36, 80), fill="#F6A35C")
    d.polygon([(40, 62), (46, 50), (62, 48), (54, 60)], fill="#2F7D4F")
    for y, x1 in ((124, 66), (134, 52), (144, 60)): d.rectangle((14, y, x1, y + 4), fill="#7A3B12")
    d.rectangle((80, 40, 119, 159), fill="#E09B1F")                                  # lado: 40 x 120
    for y in range(56, 150, 10): d.line((86, y, 113 - (y * 7) % 17, y), fill="#7A3B12", width=2)
    d.rectangle((0, 0, 79, 39), fill="#C8321F"); d.ellipse((30, 10, 50, 30), fill="#F4EFE2")   # tampa: 80 x 40
    return de_imagem(imagem)

def regiao(x0, y0, x1, y1, n=160):
    """De texels (linha 0 em cima) para os quatro cantos em (u, v)."""
    return [(x0 / n, 1 - y1 / n), (x1 / n, 1 - y1 / n), (x1 / n, 1 - y0 / n), (x0 / n, 1 - y0 / n)]

frente, lado_, tampa = regiao(0, 40, 80, 160), regiao(80, 40, 120, 160), regiao(0, 0, 80, 40)
q = Quadro(480, 360, CEU)
olho = (1.6, 1.5, 3.4)
camera, projecao = olhar(olho, (0, .65, 0)), perspectiva(36, 480 / 360, .5, 30)
v, faces = cubo()
desenhar(q, *retangulo((-2, 0, 1.5), (4, 0, 0), (0, 0, -5)), camera, projecao, olho, LUZ, uv=repetir(2, 2.5), textura=madeira(), linear=True, ka=.4, kd=.6)
desenhar(q, aplicar(translacao(0, .75, 0) @ escala(1, 1.5, .5), v), faces, camera, projecao, olho, LUZ, uv=[frente, frente, lado_, lado_, tampa, tampa], textura=folha_do_suco(), ka=.35, kd=.7)
mostrar([folha_do_suco(), q.imagem()], ["a folha", "a embalagem"], lado=5)
