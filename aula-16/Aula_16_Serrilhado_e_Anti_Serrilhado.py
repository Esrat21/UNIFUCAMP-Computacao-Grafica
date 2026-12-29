"""Aula 16: Serrilhado e anti-serrilhado. Versão em arquivo único do caderno."""

# Aula 16: Serrilhado e anti-serrilhado

from math import cos, sin, tan, radians, pi
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageFilter

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def ampliar(imagem, vezes):
    """Aumenta sem suavizar, para enxergar cada pixel."""
    return imagem.resize((imagem.width * vezes, imagem.height * vezes), Image.Resampling.NEAREST)

def para_imagem(cor):
    """Tabela de cores de 0 a 1 vira imagem do Pillow."""
    return Image.fromarray((np.clip(cor, 0, 1) * 255).round().astype("uint8"))

def mostrar(imagens, titulos, altura=4.2):
    """Mostra imagens lado a lado, com os pixels à vista."""
    larguras = [im.width / im.height for im in imagens]
    fig, eixos = plt.subplots(1, len(imagens), figsize=(altura * sum(larguras), altura + .4), squeeze=False, width_ratios=larguras)
    for ax, imagem, titulo in zip(eixos[0], imagens, titulos):
        ax.imshow(imagem, interpolation="nearest"); ax.set_title(titulo); ax.axis("off")
    plt.tight_layout(); plt.show()

# Ferramentas das aulas anteriores

# Aulas 5 a 8: transformações, malhas, projeção e câmera
def translacao(tx, ty, tz):
    return np.array([[1, 0, 0, tx], [0, 1, 0, ty], [0, 0, 1, tz], [0, 0, 0, 1]], dtype=float)

def escala(sx, sy, sz):
    return np.array([[sx, 0, 0, 0], [0, sy, 0, 0], [0, 0, sz, 0], [0, 0, 0, 1]], dtype=float)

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

def normais_dos_vertices(v, faces):
    """Média das normais das faces vizinhas (aula 14)."""
    n = np.zeros_like(v)
    for f in faces: n[list(f)] += normal(v, f)
    return n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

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

# Aulas 12 a 15: z-buffer, luz, tonalização e textura
class Quadro:
    """Imagem e z-buffer do mesmo tamanho."""
    def __init__(s, largura, altura, fundo=(.81, .91, .95)):
        s.largura, s.altura = largura, altura
        s.cor = np.ones((altura, largura, 3))*np.asarray(fundo, dtype=float)
        s.z = np.full((altura, largura), np.inf)
    def imagem(s): return Image.fromarray((np.clip(s.cor, 0, 1)*255).round().astype('uint8'))

def triangulo(q, tela, w, atributos, pintar):
    """tela: (3, 3) com x, y em pixels e z. w: (3,) o w antes da divisão. atributos: (3, k) por vértice.
    pintar(atributos interpolados (n, k)) devolve cores (n, 3). O centro do pixel (x, y) fica em (x + 0.5, y + 0.5)."""
    (x0, y0, _), (x1, y1, _), (x2, y2, _) = tela
    xi, xf = max(int(np.floor(min(x0, x1, x2))), 0), min(int(np.ceil(max(x0, x1, x2))), q.largura)
    yi, yf = max(int(np.floor(min(y0, y1, y2))), 0), min(int(np.ceil(max(y0, y1, y2))), q.altura)
    area = (x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
    if xi >= xf or yi >= yf or abs(area) < 1e-9: return
    X, Y = np.meshgrid(np.arange(xi, xf)+.5, np.arange(yi, yf)+.5)
    b1 = ((X-x0)*(y2-y0)-(x2-x0)*(Y-y0))/area; b2 = ((x1-x0)*(Y-y0)-(X-x0)*(y1-y0))/area; b0 = 1-b1-b2
    z = b0*tela[0, 2]+b1*tela[1, 2]+b2*tela[2, 2]; jz = q.z[yi:yf, xi:xf]
    ok = (b0 >= 0) & (b1 >= 0) & (b2 >= 0) & (z < jz) & (z >= -1) & (z <= 1)
    if not ok.any(): return
    B = np.stack([b0[ok], b1[ok], b2[ok]], 1)/np.asarray(w); B /= B.sum(1, keepdims=True)     # correção de perspectiva (aula 15)
    jz[ok] = z[ok]; q.cor[yi:yf, xi:xf][ok] = pintar(B @ atributos)

def reflexao(ponto, n, cor, olho, luz, ka=.25, kd=.75, ks=.4, brilho=30, cor_luz=(1, 1, 1)):
    """Phong: ambiente + difusa + especular. ponto e n: (m, 3). luz: posição (x, y, z)."""
    n = n/np.linalg.norm(n, axis=1, keepdims=True)
    L = np.asarray(luz)-ponto; L /= np.linalg.norm(L, axis=1, keepdims=True)
    V = np.asarray(olho)-ponto; V /= np.linalg.norm(V, axis=1, keepdims=True)
    nl = (n*L).sum(1, keepdims=True); dif = np.maximum(nl, 0); R = 2*nl*n-L
    esp = np.where(nl > 0, np.maximum((R*V).sum(1, keepdims=True), 0)**brilho, 0)
    return (ka+kd*dif)*np.asarray(cor)*np.asarray(cor_luz)+ks*esp*np.asarray(cor_luz)

def amostrar(textura, uv, linear=False):
    """textura (h, w, 3) de 0 a 1. u para a direita, v para CIMA. Fora de 0 a 1, repete."""
    h, w = textura.shape[:2]; x, y = (uv[:, 0] % 1)*w, ((1-uv[:, 1]) % 1)*h
    if not linear: return textura[np.minimum(y.astype(int), h-1), np.minimum(x.astype(int), w-1)]
    x, y = x-.5, y-.5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x-x0)[:, None], (y-y0)[:, None]
    p = lambda i, j: textura[j % h, i % w]
    return (p(x0, y0)*(1-fx)+p(x0+1, y0)*fx)*(1-fy)+(p(x0, y0+1)*(1-fx)+p(x0+1, y0+1)*fx)*fy

def desenhar(q, v, faces, camera, projecao, olho, luz, cor, modo='constante', uv=None, textura=None, linear=False, so_frente=True, **mat):
    """v já em coordenadas do mundo. modo: 'constante', 'gouraud', 'phong' ou 'sem luz'. uv: lista de listas, um par por vértice de cada face.
    Não recorta no plano perto: mantenha a cena inteira na frente da câmera."""
    clip = homogeneas(v) @ (projecao @ camera).T; w = clip[:, 3]
    tela = aplicar(para_tela(q.largura, q.altura), clip[:, :3]/w[:, None]); nv = normais_dos_vertices(v, faces) if modo in ('gouraud', 'phong') else None
    for k, f in enumerate(faces):
        if so_frente and not de_frente(v, f, olho): continue
        n = normal(v, f); c = np.asarray(cor[k] if isinstance(cor, list) else cor, dtype=float); centro = v[list(f)].mean(0)[None]
        for i in range(1, len(f)-1):
            j = [0, i, i+1]; t = [f[a] for a in j]; tuv = np.array([uv[k][a] for a in j]) if uv is not None else np.zeros((3, 2))
            base = (lambda a: amostrar(textura, a[:, -2:], linear)) if textura is not None else (lambda a: np.broadcast_to(c, (len(a), 3)))
            if modo == 'sem luz': at = tuv; pin = base
            elif modo == 'constante':
                at = tuv; pin = lambda a: reflexao(centro, n[None], base(a), olho, luz, **{**mat, 'ks': 0})
            elif modo == 'gouraud':
                cv = reflexao(v[t], nv[t], c, olho, luz, **mat); at = np.hstack([cv, tuv]); pin = lambda a: a[:, :3]
            else:
                at = np.hstack([v[t], nv[t], tuv]); pin = lambda a: reflexao(a[:, :3], a[:, 3:6], base(a), olho, luz, **mat)
            triangulo(q, tela[t], w[t], at, pin)

# As peças da praça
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

# Parte 1: três defeitos na mesma imagem

OLHO, ALVO, CAMPO, LUZ = (1.2, 2, 8), (.3, 1.1, 0), 42, (6, 9, 8)
CEU = (.81, .91, .95)

def xadrez(casas=8, texels=8, a=(.88, .80, .66), b=(.62, .36, .26)):
    """Textura quadrada, com casas x casas quadrados de texels x texels."""
    linha, coluna = np.mgrid[:casas * texels, :casas * texels] // texels
    return np.where(((linha + coluna) % 2 == 0)[..., None], a, b)

XADREZ = xadrez()                          # 64 x 64 texels

def piso(largura=40, frente=5.5, fundo=-60):
    """Um retângulo no chão. A textura se repete a cada 4 unidades."""
    x = largura / 2
    v = np.array([(-x, 0, frente), (x, 0, frente), (x, 0, fundo), (-x, 0, fundo)], dtype=float)
    uv = [[(px / 4, -pz / 4) for px, _, pz in v]]
    return v, [(0, 1, 2, 3)], uv

def pecas_da_praca():
    """Lista de (vértices no mundo, faces, cor)."""
    lugares = [(translacao(-2.4, 0, -1.6) @ rotacao_y(25), casa()), (translacao(.6, 0, .6), fonte()),
               (translacao(3.2, 0, -3) @ escala(1.1, 1.1, 1.1), arvore()), (translacao(-5.6, 0, -6), arvore())]
    pecas = [(aplicar(M, v), f, c) for M, partes in lugares for v, f, c in partes]
    v, f = cubo()
    for x in (-3.9, 3.9):                                              # postes
        pecas.append((aplicar(translacao(x, 1.7, -2.2) @ escala(.07, 3.4, .07), v), f, (.30, .30, .34)))
    for y in (3.32, 3.05):                                             # fios
        pecas.append((aplicar(translacao(0, y, -2.2) @ rotacao_z(1.2) @ escala(7.8, .022, .022), v), f, (.15, .15, .18)))
    return pecas

def desenhar_praca(largura, altura, textura=XADREZ):
    q = Quadro(largura, altura, CEU)
    camera, projecao = olhar(OLHO, ALVO), perspectiva(CAMPO, largura / altura, .5, 100)
    v, f, uv = piso()
    desenhar(q, v, f, camera, projecao, OLHO, LUZ, (1, 1, 1), "sem luz", uv=uv, textura=textura)
    for v, f, cor in pecas_da_praca():
        desenhar(q, v, f, camera, projecao, OLHO, LUZ, cor, "phong" if len(f) > 6 else "constante")
    return q

LARGURA, ALTURA = 320, 240
sem = desenhar_praca(LARGURA, ALTURA).cor
display(ampliar(para_imagem(sem), 3))

RECORTES = {"borda": (40, 76, 88, 112), "fio": (96, 34, 144, 58), "chão longe": (112, 88, 208, 124)}   # x0, y0, x1, y1

def recortar(cor, caixa):
    x0, y0, x1, y1 = caixa
    return para_imagem(cor[y0:y1, x0:x1])

mostrar([recortar(sem, r) for r in RECORTES.values()], list(RECORTES))

# Parte 2: uma pergunta por pixel

def abaixo(x, y):
    """1 onde é pintado, 0 onde não é."""
    return (y > x / 2).astype(float)

def amostras(funcao, largura, altura, k=1):
    """k x k perguntas por pixel, igualmente espaçadas."""
    X, Y = np.meshgrid((np.arange(largura * k) + .5) / k, (np.arange(altura * k) + .5) / k)
    return funcao(X, Y)

print("uma pergunta por pixel:")
print(amostras(abaixo, 6, 3).astype(int))

quatro = amostras(abaixo, 6, 3, k=2)
print(quatro.astype(int))

print("\npixel (0, 0):", quatro[0:2, 0:2].mean(), "  pixel (1, 0):", quatro[0:2, 2:4].mean())

# Exercício 1 (fácil): no papel

cor_a = (0, 0, 0)      # troque pelos seus valores
cor_b = (0, 0, 0)
cor_c = (0, 0, 0)

def conferir_papel(a, b, c):
    telhado, ceu = np.array([.8, .3, .2]), np.array([.8, .9, 1])
    for item, sua, n in (("a", a, 3), ("b", b, 1), ("c", c, 2)):
        certa = (n * telhado + (4 - n) * ceu) / 4
        if np.allclose(sua, certa, atol=.006):
            print(item, "| certo")
        else:
            print(item, f"| ainda não. Some as 4 amostras, {n} do telhado e {4 - n} do céu, e divida por 4")

conferir_papel(cor_a, cor_b, cor_c)

# Parte 3: desenhe grande, depois tire a média

grande = desenhar_praca(LARGURA * 4, ALTURA * 4).cor
print("sem:", sem.shape, "  grande:", grande.shape)

# 3.1. O truque do `reshape`

tabela = np.array([[ 0,  4,  8,  8],
                   [ 4,  8,  8,  8],
                   [ 0,  0, 12,  4],
                   [ 0,  0,  4,  0]])

blocos = tabela.reshape(2, 2, 2, 2)        # bloco de cima ou de baixo, linha no bloco, bloco da esquerda ou da direita, coluna no bloco
print(blocos.mean(axis=(1, 3)))

# 3.2. Exercício 2 (médio): escreva `minha_reduzir`

def minha_reduzir(cor, k):
    h, w = cor.shape[0] // k, cor.shape[1] // k
    # Escreva aqui: reshape com cinco números e a média em dois eixos
    return cor[:h, :w]

def testar(funcao):
    def cinza(linhas):
        return np.repeat(np.array(linhas, dtype=float)[..., None], 3, axis=2)
    colorida = np.zeros((2, 4, 3))
    colorida[:, :2, 0] = 1                       # dois pixels de largura vermelhos
    colorida[0, 2:, 2] = 1                       # em cima, à direita, azuis
    casos = [("a tabela da seção 3.1", cinza(tabela), 2, cinza([[4, 8], [0, 5]])),
             ("largura diferente da altura", cinza([[0, 2, 4, 6], [2, 4, 6, 8]]), 2, cinza([[2, 6]])),
             ("k = 3", cinza(np.arange(9).reshape(3, 3)), 3, cinza([[4]])),
             ("canais separados", colorida, 2, np.array([[[1, 0, 0], [0, 0, .5]]]))]
    for nome, entrada, k, esperado in casos:
        try:
            veio = np.asarray(funcao(entrada, k))
        except Exception as erro:
            print(f"errado | {nome} | {type(erro).__name__}: {erro}")
            continue
        if veio.shape != esperado.shape:
            print(f"errado | {nome} | formato {veio.shape}, esperado {esperado.shape}")
        else:
            errados = np.argwhere(~np.isclose(veio, esperado).all(axis=2))
            if len(errados) == 0:
                print(f"certo  | {nome}")
            else:
                y, x = errados[0]
                print(f"errado | {nome} | no pixel x = {x}, y = {y} veio {veio[y, x].round(2).tolist()}, esperado {esperado[y, x].tolist()}")

testar(minha_reduzir)

def reduzir(cor, k):
    """Superamostragem: média de cada bloco k x k."""
    h, w = cor.shape[0] // k, cor.shape[1] // k
    return cor[:h*k, :w*k].reshape(h, k, w, k, 3).mean(axis=(1, 3))

testar(reduzir)

com = reduzir(grande, 4)
display(ampliar(para_imagem(com), 3))

for nome, r in RECORTES.items():
    mostrar([recortar(sem, r), recortar(com, r)], [nome + ", 1 amostra", nome + ", 16 amostras"], altura=3)

do_pillow = para_imagem(grande).resize((LARGURA, ALTURA), Image.Resampling.BOX)
nossa = para_imagem(reduzir(np.clip(grande, 0, 1), 4))
diferenca = np.abs(np.array(do_pillow).astype(int) - np.array(nossa).astype(int))
print("maior diferença, de 0 a 255:", diferenca.max())

# Parte 4: quanto custa

referencia = reduzir(desenhar_praca(LARGURA * 12, ALTURA * 12).cor, 12)

medidas = []
print(" k   amostras por pixel   pixels calculados   tempo    erro médio")
for k in (1, 2, 3, 4, 6):
    inicio = perf_counter()
    cor = reduzir(desenhar_praca(LARGURA * k, ALTURA * k).cor, k)
    tempo = perf_counter() - inicio
    erro = np.abs(cor - referencia).mean() * 255
    medidas.append((k, tempo, erro))
    print(f"{k:2} {k * k:20} {LARGURA * ALTURA * k * k:19,} {tempo:6.2f} s {erro:12.2f}".replace(",", "."))

# Parte 5: borrar a imagem pronta não resolve

borrada = np.array(para_imagem(sem).filter(ImageFilter.BoxBlur(1))) / 255

for nome in ("fio", "chão longe"):
    r = RECORTES[nome]
    mostrar([recortar(x, r) for x in (sem, borrada, com)], [nome + ", sem", nome + ", borrada depois", nome + ", 16 amostras"], altura=2.6)

# Parte 6: o chão ao longe

texels = "PPBBPPBBPPBBPPBBPPBBPPBB"
minha_fila = "P......."           # pixels 0 a 7. O pixel 0 olha para o texel 1, que é P

def conferir_fila(fila):
    certa = "".join(texels[3 * n + 1] for n in range(8))
    erros = [n for n in range(8) if fila[n:n+1] != certa[n]]
    print("certo:", certa if not erros else f"{8 - len(erros)} de 8. Confira o pixel {erros[0]}, que olha para o texel {3 * erros[0] + 1}")

conferir_fila(minha_fila)

# 6.2. Quantos texels cabem em um pixel?

def pintar_piso(q, pintar):
    """Desenha só o piso. pintar recebe o (u, v) de cada pixel e devolve as cores."""
    v, faces, uv = piso()
    recorte = homogeneas(v) @ (perspectiva(CAMPO, q.largura / q.altura, .5, 100) @ olhar(OLHO, ALVO)).T
    w = recorte[:, 3]
    tela = aplicar(para_tela(q.largura, q.altura), recorte[:, :3] / w[:, None])
    for t in ([0, 1, 2], [0, 2, 3]):
        triangulo(q, tela[t], w[t], np.array(uv[0])[t], pintar)
    return q

def texels_por_pixel(uv, tamanho):
    """Maior salto na textura, em texels, até o pixel da direita ou o de baixo."""
    na_horizontal = np.abs(np.diff(uv, axis=1, append=uv[:, -1:])).max(axis=2)
    na_vertical = np.abs(np.diff(uv, axis=0, append=uv[-1:])).max(axis=2)
    return tamanho * np.maximum(na_horizontal, na_vertical)

q_uv = pintar_piso(Quadro(LARGURA, ALTURA), lambda uv: np.hstack([uv, 0 * uv[:, :1]]))
tem_piso = np.isfinite(q_uv.z)
saltos = texels_por_pixel(q_uv.cor[:, :, :2], len(XADREZ))

for y in (230, 150, 115, 100, 95):
    print(f"linha {y}: {saltos[y, 160]:5.1f} texels por pixel")

# 6.3. Reduzir a textura antes

def niveis(textura):
    """A textura e suas reduções pela metade, até 1 x 1. O lado deve ser potência de 2."""
    lista = [textura]
    while len(lista[-1]) > 1:
        lista.append(reduzir(lista[-1], 2))
    return lista

MIPMAP = niveis(XADREZ)
print("lados:", [len(t) for t in MIPMAP])
print("texels:", len(XADREZ) ** 2, "no original,", sum(len(t) ** 2 for t in MIPMAP), "no total")
mostrar([para_imagem(t) for t in MIPMAP], [f"nível {n}" for n in range(len(MIPMAP))], altura=1.7)

def piso_com_niveis(largura, altura):
    q = pintar_piso(Quadro(largura, altura, CEU), lambda uv: np.hstack([uv, 0 * uv[:, :1]]))
    uv, tem = q.cor[:, :, :2].copy(), np.isfinite(q.z)
    t = np.maximum(texels_por_pixel(uv, len(XADREZ)), 1)
    nivel = np.minimum(np.log2(t).round().astype(int), len(MIPMAP) - 1)
    for n, textura in enumerate(MIPMAP):
        aqui = tem & (nivel == n)
        q.cor[aqui] = amostrar(textura, uv[aqui], linear=True)
    return q.cor

piso_sem = pintar_piso(Quadro(LARGURA, ALTURA, CEU), lambda uv: amostrar(XADREZ, uv)).cor
piso_16 = reduzir(pintar_piso(Quadro(LARGURA * 4, ALTURA * 4, CEU), lambda uv: amostrar(XADREZ, uv)).cor, 4)
mostrar([para_imagem(c[80:]) for c in (piso_sem, piso_16, piso_com_niveis(LARGURA, ALTURA))],
        ["1 amostra", "16 amostras", "1 consulta, com níveis"], altura=2.8)

# Parte 7: a média é das cores, nunca do z

def casa_e_arvore(ordem_errada, k=4):
    """Uma árvore atrás da casa. Na ordem errada, ela entra depois da redução."""
    camera, projecao = olhar(OLHO, ALVO), perspectiva(CAMPO, LARGURA / ALTURA, .5, 100)
    pecas_casa = [(aplicar(translacao(-1, 0, 0) @ rotacao_y(25), v), f, c) for v, f, c in casa()]
    pecas_arvore = [(aplicar(translacao(-3, -4, -18) @ escala(5, 5, 5), v), f, c) for v, f, c in arvore()]
    def por(q, pecas):
        for v, f, cor in pecas:
            desenhar(q, v, f, camera, projecao, OLHO, LUZ, cor, "constante")
    q = Quadro(LARGURA * k, ALTURA * k, CEU)
    por(q, pecas_casa)
    if not ordem_errada:
        por(q, pecas_arvore)
        return reduzir(q.cor, k)
    pequeno = Quadro(LARGURA, ALTURA)
    pequeno.cor = reduzir(q.cor, k)
    z = np.minimum(q.z, 1)                                             # troca o infinito por "bem longe"
    pequeno.z = z.reshape(ALTURA, k, LARGURA, k).mean(axis=(1, 3))     # não faça isso
    por(pequeno, pecas_arvore)
    return pequeno.cor

HALO = (120, 60, 180, 105)
mostrar([recortar(casa_e_arvore(errada), HALO) for errada in (True, False)], ["reduziu a cor e o z, depois desenhou", "desenhou tudo, depois reduziu a cor"])

# Exercício 4 (médio): a comparação que o trabalho pede

def lado_a_lado(sem, com, recorte, vezes=3):
    """Em cima, as duas imagens. Embaixo, o mesmo recorte das duas, ampliado."""
    altura, largura = sem.shape[:2]
    x0, y0, x1, y1 = recorte
    folga = 8
    quadros = [para_imagem(sem), para_imagem(com)]
    zooms = [ampliar(recortar(c, recorte), vezes) for c in (sem, com)]
    coluna = max(largura, zooms[0].width)
    folha = Image.new("RGB", (2 * coluna + folga, altura + folga + zooms[0].height), "white")
    for i in range(2):
        folha.paste(quadros[i], (i * (coluna + folga), 0))
        folha.paste(zooms[i], (i * (coluna + folga), altura + folga))
    return folha

meu_recorte = (0, 0, 106, 60)          # x0, y0, x1, y1: troque

comparacao = lado_a_lado(sem, com, meu_recorte)
comparacao.save("comparacao.png")
display(comparacao)

# Desafio para entregar: a cena da dupla

# Escreva aqui

# Para ir além: outros filtros

opcoes = {"caixa": Image.Resampling.BOX, "triangular": Image.Resampling.BILINEAR, "Lanczos": Image.Resampling.LANCZOS}
versoes = [np.array(para_imagem(grande).resize((LARGURA, ALTURA), f)) / 255 for f in opcoes.values()]
mostrar([recortar(v, RECORTES["chão longe"]) for v in versoes], list(opcoes), altura=2.6)

# Gabarito

# Exercício 1
# a) (3 x telhado + 1 x céu) / 4: vermelho 0,8; verde (0,9 + 0,9) / 4 = 0,45; azul (0,6 + 1) / 4 = 0,4
conferir_papel((.8, .45, .4), (.8, .75, .8), (.8, .6, .6))

# Exercício 2
def minha_reduzir(cor, k):
    h, w = cor.shape[0] // k, cor.shape[1] // k
    return cor[:h*k, :w*k].reshape(h, k, w, k, 3).mean(axis=(1, 3))

testar(minha_reduzir)

# Exercício 3
conferir_fila("PPBBPPBB")

# Cada listra parece ter 2 pixels. São 2 x 3 = 6 texels, três vezes a largura verdadeira.
# Com a média dos 3 texels de cada pixel, o contraste cai em vez de inventar listras largas:
valores = np.array([0 if c == "P" else 1 for c in texels])
print("média de cada pixel:", valores.reshape(8, 3).mean(axis=1).round(2))

# Exercício 4: a copa da árvore da direita, onde há borda inclinada sobre o céu e sobre o piso
comparacao = lado_a_lado(sem, com, (212, 58, 318, 118))
comparacao.save("comparacao.png")
display(comparacao)
