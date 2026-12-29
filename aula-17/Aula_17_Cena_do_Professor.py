"""Aula 17: a cena do professor. Versão em arquivo único do caderno."""

# Aula 17: a cena do professor

from math import cos, sin, tan, radians, pi
from time import perf_counter

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def ampliar(imagem, vezes):
    """Aumenta sem suavizar, para enxergar cada pixel."""
    return imagem.resize((imagem.width * vezes, imagem.height * vezes), Image.Resampling.NEAREST)

def para_imagem(cor):
    """Tabela de cores de 0 a 1 vira imagem do Pillow."""
    return Image.fromarray((np.clip(cor, 0, 1) * 255).round().astype("uint8"))

# Ferramentas das aulas anteriores

# Aulas 5 a 9: transformações, malhas, projeção, câmera e conferência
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

# Aulas 12 a 16: z-buffer, luz, tonalização, textura e anti-serrilhado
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

def reduzir(cor, k):
    """Superamostragem: média de cada bloco k x k."""
    h, w = cor.shape[0]//k, cor.shape[1]//k
    return cor[:h*k, :w*k].reshape(h, k, w, k, 3).mean((1, 3))

# Parte 1: as malhas

PERFIL_FOGUETE = [(0, .12), (.34, .12), (.20, .5), (.42, .56), (.47, 1.3), (.44, 2.1), (.30, 2.75), (.13, 3.15), (0, 3.35)]

def galpao():
    """Dez vértices e sete faces. A origem fica no chão, no meio do galpão."""
    v = np.array([(-1, 0, 1.1), (1, 0, 1.1), (1, 1.1, 1.1), (0, 1.75, 1.1), (-1, 1.1, 1.1),             # frente: 0 a 4
                  (-1, 0, -1.1), (1, 0, -1.1), (1, 1.1, -1.1), (0, 1.75, -1.1), (-1, 1.1, -1.1)])      # trás: 5 a 9
    faces = [(0, 1, 2, 3, 4),      # frente
             (5, 9, 8, 7, 6),      # trás
             (1, 6, 7, 2),         # parede direita
             (2, 7, 8, 3),         # telhado direito
             (3, 8, 9, 4),         # telhado esquerdo
             (4, 9, 5, 0),         # parede esquerda
             (0, 5, 6, 1)]         # piso
    return v, faces

def aleta():
    """Uma placa fina. A origem fica no eixo do foguete, para girar em volta dele."""
    contorno = [(.30, .55), (.95, 0), (.95, .35), (.42, 1.35)]
    v = np.array([(x, y, z) for z in (.04, -.04) for x, y in contorno])
    return v, [(0, 1, 2, 3), (4, 7, 6, 5), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 4, 5, 1)]

for nome, malha in (("galpão", galpao()), ("aleta", aleta()), ("foguete", revolucao(PERFIL_FOGUETE, 32))):
    print(nome, conferir_malha(nome, *malha) or "sem problemas")

# Parte 2: as texturas

def textura_caixa(n=64):
    y, x = np.mgrid[:n, :n]
    t = np.where((((x + y) // 8) % 2 == 0)[..., None], (.95, .75, .10), (.16, .16, .17))
    t[(x < 6) | (x >= n - 6) | (y < 6) | (y >= n - 6)] = (.80, .62, .40)                # moldura de madeira
    t[(x >= 17) & (x < 47) & (y >= 13) & (y < 51)] = (.93, .91, .85)                    # etiqueta
    ponta = (y >= 17) & (y < 32) & (abs(x - 31.5) <= (y - 16) * .75)
    haste = (y >= 32) & (y < 47) & (abs(x - 31.5) < 4)
    t[ponta | haste] = (.75, .20, .14)                                                  # seta para cima
    return t

def textura_patio(n=512):
    y, x = np.mgrid[:n, :n]
    t = np.ones((n, n, 3)) * (.66, .67, .69)
    t[(x % 64 < 4) | (y % 64 < 4)] = (.45, .46, .48)                                    # juntas das placas
    raio = np.hypot(x - n * .56, y - n * .55)
    t[(raio > 60) & (raio < 76)] = (.95, .78, .15)                                      # círculo de pouso
    return t

CANTOS = [(0, 0), (1, 0), (1, 1), (0, 1)]          # as faces de cubo() começam embaixo, à esquerda
uv_cubo = [CANTOS] * 6                             # a imagem inteira em cada face

fig, eixos = plt.subplots(1, 2, figsize=(7, 3.5))
for ax, t in zip(eixos, (textura_caixa(), textura_patio())):
    ax.imshow(t); ax.axis("off")
plt.show()

# Parte 3: a cena

NO_CIRCULO = translacao(.55, 0, .45)

MINHA_CENA = [
    # nome,     malha,                          matriz,                                                             cor
    ("pátio",   cubo(),                         translacao(0, -.05, 0) @ escala(9, .1, 9),                          (.66, .67, .69)),
    ("foguete", revolucao(PERFIL_FOGUETE, 32),  NO_CIRCULO,                                                         (.93, .93, .95)),
    ("galpão",  galpao(),                       translacao(-2.35, 0, -.9) @ rotacao_y(-8),                          (.24, .46, .62)),
    ("caixa",   cubo(),                         translacao(2.3, .45, 1.9) @ rotacao_y(-24) @ escala(.9, .9, .9),    (1, 1, 1)),
    ("antena",  cubo(),                         translacao(2.6, 1.5, -2.2) @ escala(.05, 3, .05),                   (.75, .20, .15)),
]
for i in range(3):
    MINHA_CENA.append((f"aleta {i + 1}", aleta(), NO_CIRCULO @ rotacao_y(20 + 120 * i), (.80, .22, .14)))

MALHA_PROPRIA = "galpão"

MINHAS_TEXTURAS = {"caixa": (uv_cubo, textura_caixa()),
                   "pátio": (uv_cubo, textura_patio())}

# Parte 4: câmera, luz e tonalização

MEU_OLHO, MEU_ALVO, MEU_CAMPO = (4.6, 3.3, 7.2), (0, 1.15, 0), 38
MINHA_LUZ = (6, 8, 4)
CEU = (.70, .80, .90)

MEUS_MODOS = {"foguete": "phong"}                  # os outros usam "constante"
MATERIAL = dict(ka=.35, kd=.7, ks=.4, brilho=30)

# Parte 5: desenhar tudo

def desenhar_minha_cena(cena, largura, altura, k=1, luz=None):
    """Devolve a tabela de cores (altura, largura, 3)."""
    luz = MINHA_LUZ if luz is None else luz
    q = Quadro(largura * k, altura * k, CEU)
    camera, projecao = olhar(MEU_OLHO, MEU_ALVO), perspectiva(MEU_CAMPO, largura / altura, .5, 30)
    for nome, (v, faces), M, cor in cena:
        uv, textura = MINHAS_TEXTURAS.get(nome, (None, None))
        desenhar(q, aplicar(M, v), faces, camera, projecao, MEU_OLHO, luz, cor,
                 MEUS_MODOS.get(nome, "constante"), uv=uv, textura=textura, **MATERIAL)
    return reduzir(q.cor, k)

inicio = perf_counter()
com = desenhar_minha_cena(MINHA_CENA, 320, 240, k=4)
print(f"{perf_counter() - inicio:.2f} s com k = 4")

para_imagem(com).save("imagem_final.png")
display(ampliar(para_imagem(com), 3))

# Parte 6: sem e com anti-serrilhado

def lado_a_lado(sem, com, recorte, vezes=3):
    """Em cima, as duas imagens. Embaixo, o mesmo recorte das duas, ampliado."""
    altura, largura = sem.shape[:2]
    x0, y0, x1, y1 = recorte
    folga = 8
    zooms = [ampliar(para_imagem(c[y0:y1, x0:x1]), vezes) for c in (sem, com)]
    coluna = max(largura, zooms[0].width)
    folha = Image.new("RGB", (2 * coluna + folga, altura + folga + zooms[0].height), "white")
    for i, c in enumerate((sem, com)):
        folha.paste(para_imagem(c), (i * (coluna + folga), 0))
        folha.paste(zooms[i], (i * (coluna + folga), altura + folga))
    return folha

sem = desenhar_minha_cena(MINHA_CENA, 320, 240, k=1)
comparacao = lado_a_lado(sem, com, (212, 108, 318, 168))      # a antena, o fundo do pátio e o canto da caixa
comparacao.save("comparacao.png")
display(comparacao)

# Parte 7: rascunho da página das escolhas
