"""Aula 06: Modelos poliedrais e malhas. Versão em arquivo único do caderno."""

# Aula 06: Modelos poliedrais e malhas

from math import cos, sin, radians, pi

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

EIXO_X, EIXO_Y, EIXO_Z = "#C8321F", "#2F7D4F", "#2B6CB0"

def ver(pecas=(), pontos=(), linhas=(), centro=(0, 0, 0), tamanho=5, giro=30, subida=20,
        eixos=2, chao=0, contorno=True, so_frente=False, largura=640, altura=420, fundo="#F3F3F0", nitidez=1):
    """Desenha uma cena vista de cima, da direita e da frente, e devolve a imagem.
    pecas: lista de (vértices, faces, cor). pontos: lista de (ponto, texto). linhas: lista de (ponto, ponto, cor).
    centro: ponto do mundo que fica no meio da imagem. tamanho: altura visível, em unidades do mundo.
    giro e subida: de onde se olha, em graus. eixos: comprimento dos eixos. chao: lado da grade em y = 0.
    nitidez: 2 ou 3 devolve a mesma imagem com mais pixels."""
    k = 2 * nitidez                                                    # calcula no dobro do tamanho e reduz no fim
    L, A = largura * k, altura * k
    cg, sg, cs, ss = cos(radians(giro)), sin(radians(giro)), cos(radians(subida)), sin(radians(subida))
    e = A / tamanho

    def tela(p):
        """Do mundo para (coluna, linha, proximidade). As aulas 7 e 8 explicam esta conta."""
        x, y, z = (np.asarray(p, dtype=float) - np.asarray(centro, dtype=float)).T
        x, z = x * cg - z * sg, x * sg + z * cg
        y, z = y * cs - z * ss, y * ss + z * cs
        return np.stack([L / 2 + e * x, A / 2 - e * y, z], axis=-1)

    cores = np.ones((A, L, 3)) * np.array(Image.new("RGB", (1, 1), fundo))[0, 0]
    perto = np.full((A, L), -np.inf)
    luz = np.array([-0.3, 0.7, 0.75]) / np.linalg.norm([-0.3, 0.7, 0.75])
    cantos = []
    for vertices, faces, cor in pecas:
        t = tela(vertices)
        cor = np.array(Image.new("RGB", (1, 1), cor))[0, 0] if isinstance(cor, str) else np.array(cor) * 255
        for face in faces:
            p = t[list(face)]
            q = p * [1, -1, e]                               # y para cima, para medir a inclinação da face
            n = sum((np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)), np.zeros(3))
            if np.linalg.norm(n) < 1e-9 or (so_frente and n[2] <= 0): continue
            n = n / np.linalg.norm(n) * (1 if n[2] >= 0 else -1)
            tom = cor * (0.55 + 0.45 * max(float(n @ luz), 0))
            for i in range(1, len(face) - 1):
                (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = p[[0, i, i + 1]]
                area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
                xi, xf = max(int(min(x0, x1, x2)), 0), min(int(max(x0, x1, x2)) + 2, L)
                yi, yf = max(int(min(y0, y1, y2)), 0), min(int(max(y0, y1, y2)) + 2, A)
                if abs(area) < 1e-9 or xi >= xf or yi >= yf: continue
                X, Y = np.meshgrid(np.arange(xi, xf) + 0.5, np.arange(yi, yf) + 0.5)
                b = ((X - x0) * (y2 - y0) - (x2 - x0) * (Y - y0)) / area
                c = ((x1 - x0) * (Y - y0) - (X - x0) * (y1 - y0)) / area
                z = z0 + b * (z1 - z0) + c * (z2 - z0)
                dentro = (b >= 0) & (c >= 0) & (b + c <= 1) & (z > perto[yi:yf, xi:xf])
                perto[yi:yf, xi:xf][dentro] = z[dentro]; cores[yi:yf, xi:xf][dentro] = tom
            if contorno and len(face) <= 6: cantos += [(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]

    imagem = Image.fromarray(cores.round().astype("uint8")); desenho = ImageDraw.Draw(imagem)
    def risco(a, b, cor, espessura, folga=0.03):
        """Reta que só aparece onde nada está na frente dela."""
        n = max(int(np.hypot(*(b - a)[:2]) / (2 * k)), 2)
        s = a + (b - a) * np.linspace(0, 1, n)[:, None]
        x, y = np.clip(s[:, 0].astype(int), 0, L - 1), np.clip(s[:, 1].astype(int), 0, A - 1)
        vizinhos = [perto[np.clip(y + j, 0, A - 1), np.clip(x + i, 0, L - 1)] for i, j in ((0, 0), (-k, 0), (k, 0), (0, -k), (0, k))]
        livre = s[:, 2] >= np.min(vizinhos if folga else vizinhos[:1], axis=0) - folga
        for i in range(n - 1):
            if livre[i] and livre[i + 1]: desenho.line([tuple(s[i, :2]), tuple(s[i + 1, :2])], fill=cor, width=round(espessura * k / 2))
    if chao:
        m = chao / 2
        for i in np.arange(-m, m + 0.01):
            risco(*tela([(i, 0, -m), (i, 0, m)]), "#C4C4BE", 2, 0); risco(*tela([(-m, 0, i), (m, 0, i)]), "#C4C4BE", 2, 0)
    for a, b in cantos: risco(a, b, "#1C1C1C", 3)
    letra = ImageFont.truetype(font_manager.findfont("DejaVu Sans"), 18 * k)
    if eixos:
        for ponta, cor, nome in (((eixos, 0, 0), EIXO_X, "x"), ((0, eixos, 0), EIXO_Y, "y"), ((0, 0, eixos), EIXO_Z, "z")):
            a, b = tela([(0, 0, 0), ponta]); risco(a, b, cor, 7)
            if b[2] < perto[int(np.clip(b[1], 0, A - 1)), int(np.clip(b[0], 0, L - 1))]: continue
            d = (b - a)[:2] / max(np.hypot(*(b - a)[:2]), 1); lado = np.array([-d[1], d[0]])
            desenho.polygon([tuple(b[:2] + d * 10 * k), tuple(b[:2] + lado * 5 * k), tuple(b[:2] - lado * 5 * k)], fill=cor)
            desenho.text(tuple(b[:2] + d * 22 * k), nome, fill=cor, font=letra, anchor="mm")
    for a, b, cor in linhas: risco(*tela([a, b]), cor, 6, 0.05)
    for p, texto in pontos:
        x, y, _ = tela([p])[0]
        r = 5.5 * k; desenho.ellipse((x - r, y - r, x + r, y + r), fill="#1C1C1C", outline="white", width=round(1.5 * k))
        desenho.text((x - 9 * k, y - 3 * k), str(texto), fill="#1C1C1C", font=letra, anchor="rs", stroke_width=3 * k, stroke_fill="white")
    return imagem.resize((largura * nitidez, altura * nitidez), Image.LANCZOS)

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
    pontos = np.asarray(pontos, dtype=float)
    return np.hstack([pontos, np.ones((len(pontos), 1))])

def aplicar(M, pontos):
    """Aplica M a cada linha de pontos."""
    r = homogeneas(pontos) @ M.T
    return r[:, :3] / r[:, 3:]

def limpo(pontos):
    """Arredonda para ler melhor."""
    return np.round(pontos, 3) + 0.0

# Parte 1: vértices e faces

v = np.array([(-.5, -.5,  .5), ( .5, -.5,  .5), ( .5,  .5,  .5), (-.5,  .5,  .5),     # 0 a 3: frente
              (-.5, -.5, -.5), ( .5, -.5, -.5), ( .5,  .5, -.5), (-.5,  .5, -.5)])    # 4 a 7: trás

numerados = [(ponto, i) for i, ponto in enumerate(v)]
display(ver(pontos=numerados, tamanho=2.2, eixos=0))

# 1.2. Uma face é uma lista de números

AMARELO = "#F0B429"
frente = [(0, 1, 2, 3)]
display(ver([(v, frente, AMARELO)], pontos=numerados, tamanho=2.2, eixos=0))

def cubo():
    """Lado 1, centro na origem."""
    v = np.array([(-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5),
                  (-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5)])
    f = [(0, 1, 2, 3),      # frente
         (5, 4, 7, 6),      # trás
         (1, 5, 6, 2),      # direita
         (4, 0, 3, 7),      # esquerda
         (3, 2, 6, 7),      # cima
         (4, 5, 1, 0)]      # baixo
    return v, f

v, f = cubo()
display(ver([(v, f, AMARELO)], pontos=numerados, tamanho=2.2, eixos=0))

# 1.3. Por que usar números em vez de coordenadas

sem_indice = 6 * 4 * 3                    # 6 faces, 4 cantos, 3 coordenadas
com_indice = 8 * 3 + 6 * 4                # 8 vértices com 3 coordenadas, 6 faces com 4 números
print("sem índice:", sem_indice, "números | com índice:", com_indice, "números")

puxado = v.copy()
puxado[2] = (0.9, 1.0, 0.9)                                       # um vértice, três faces acompanham
inteiro = [(puxado + (-1.1, 0, 0), f, AMARELO)]

soltas = [v[list(face)] + (1.1, 0, 0) for face in f]              # cada face com as próprias cópias
soltas[0][2] = np.array((0.9, 1.0, 0.9)) + (1.1, 0, 0)            # só a face da frente soube da mudança
rasgado = [(face, [(0, 1, 2, 3)], AMARELO) for face in soltas]

display(ver(inteiro + rasgado, tamanho=3.4, eixos=0, centro=(0.1, 0.1, 0)))

# Exercício 1 (fácil): a pirâmide

vp = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (0, 1, 0)])

faces_da_piramide = [
    (0, 1, 4),      # frente
    # complete: direita, trás, esquerda e base
]

def conferir_piramide(faces):
    certas = {"frente": (0, 1, 4), "direita": (1, 2, 4), "trás": (2, 3, 4), "esquerda": (3, 0, 4), "base": (3, 2, 1, 0)}
    voltas = lambda t: {tuple(t[i:] + t[:i]) for i in range(len(t))}       # (0, 1, 4) e (1, 4, 0) são a mesma face
    suas = [tuple(face) for face in faces]
    for nome, certa in certas.items():
        if any(face in voltas(certa) for face in suas): print("certo  |", nome)
        elif any(set(face) == set(certa) for face in suas): print("ordem  |", nome, "| os vértices estão certos, a volta está no outro sentido")
        else: print("falta  |", nome)

conferir_piramide(faces_da_piramide)
display(ver([(vp, faces_da_piramide, "#C8321F")], pontos=[(p, i) for i, p in enumerate(vp)], centro=(0, .45, 0), tamanho=2, eixos=0))

# Parte 2: para que lado a face aponta

a, b, c = np.array([(0, 0, 0), (2, 0, 0), (0, 3, 0)])

print("u × v =", np.cross(b - a, c - a))
print("v × u =", np.cross(c - a, b - a))

def normal(v, face):
    a, b, c = v[face[0]], v[face[1]], v[face[2]]
    n = np.cross(b - a, c - a)
    return n / np.linalg.norm(n)

for nome, face in zip(("frente", "trás", "direita", "esquerda", "cima", "baixo"), cubo()[1]):
    print(f"{nome:9}", limpo(normal(cubo()[0], face)))

# Exercício 2 (médio): a normal no papel

u = (0, 0, 0)            # troque pelos seus valores
w = (0, 0, 0)            # é o v da receita. Aqui se chama w para não apagar os vértices do cubo
produto = (0, 0, 0)

def conferir_normal(u, w, produto):
    a, b, c = np.array([(-1, 0, 1), (1, 0, 1), (0, 2, 0)])
    for nome, sua, certa in (("u", u, b - a), ("v", w, c - a), ("u × v", produto, np.cross(b - a, c - a))):
        errados = [eixo for eixo, s, k in zip("xyz", sua, certa) if abs(s - k) > 0.01]
        print(f"{nome:6}", "| certo" if not errados else f"| {sua}: confira {', '.join(errados)}")

conferir_normal(u, w, produto)

# 2.2. Quando a ordem está trocada

v, f = cubo()
trocada = [(3, 2, 1, 0)] + f[1:]

display(ver([(v + (-0.9, 0, 0), f, AMARELO), (v + (0.9, 0, 0), trocada, AMARELO)], tamanho=2.8, eixos=0, so_frente=True))

# 2.3. Tudo vira triângulo

def triangulos(faces):
    """Quebra cada face em triângulos em leque. Devolve (n, 3) e o índice da face de origem."""
    t = [((f[0], f[i], f[i + 1]), k) for k, f in enumerate(faces) for i in range(1, len(f) - 1)]
    return np.array([a for a, _ in t]), np.array([b for _, b in t])

t, origem = triangulos(cubo()[1])
print(len(t), "triângulos")
print(t[:4])
print("vieram das faces", origem)

# Parte 3: a malha está fechada?

def arestas(faces):
    """Cada aresta uma vez, com o menor número primeiro."""
    return sorted({tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in faces for i in range(len(f))})

def faces_por_aresta(faces):
    conta = {a: 0 for a in arestas(faces)}
    for f in faces:
        for i in range(len(f)):
            conta[tuple(sorted((f[i], f[(i + 1) % len(f)])))] += 1
    return conta

v, f = cubo()
print("cubo inteiro:", set(faces_por_aresta(f).values()))
print("cubo sem a face de cima:", [a for a, n in faces_por_aresta(f[:4] + f[5:]).items() if n == 1])

# 3.2. V − A + F = 2

def volume(v, faces):
    """Soma de tetraedros com a ponta na origem. Só vale para malha fechada."""
    t, _ = triangulos(faces)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    return float((a * np.cross(b, c)).sum() / 6)

def conferir_malha(v, faces):
    usados = {i for f in faces for i in f}
    conta = faces_por_aresta(faces)
    V, A, F = len(usados), len(conta), len(faces)
    ruins = [a for a, n in conta.items() if n != 2]
    sentidos = [(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))]
    repetidos = sorted({s for s in sentidos if sentidos.count(s) > 1})
    print(f"V = {V}, A = {A}, F = {F}, V − A + F = {V - A + F}")
    if ruins: print(f"  aberta: {len(ruins)} arestas sem duas faces, por exemplo {ruins[:4]}"); return
    if repetidos: print(f"  fechada, mas com alguma face trocada: duas faces percorrem {repetidos[0]} no mesmo sentido"); return
    vol = volume(v, faces)
    print(f"  fechada, volume {vol:.3f}:", "faces para fora" if vol > 0 else "faces para DENTRO, inverta a ordem")

conferir_malha(*cubo())
conferir_malha(cubo()[0], [(3, 2, 1, 0)] + cubo()[1][1:])        # a frente ao contrário

# Exercício 3 (médio): o galpão

vg = np.array([(-1, 0, 1.5), (1, 0, 1.5), (1, 1.2, 1.5), (0, 1.9, 1.5), (-1, 1.2, 1.5),             # 0 a 4: frente
               (-1, 0, -1.5), (1, 0, -1.5), (1, 1.2, -1.5), (0, 1.9, -1.5), (-1, 1.2, -1.5)])       # 5 a 9: trás

galpao = [
    (0, 1, 2, 3, 4),      # frente
    (5, 6, 1, 0),         # chão
    # complete: trás, direita, telhado da direita, telhado da esquerda, esquerda
]

conferir_malha(vg, galpao)
display(ver([(vg, galpao, "#93A8B0")], pontos=[(p, i) for i, p in enumerate(vg)], centro=(0, .9, 0), tamanho=4, eixos=0, giro=20))

# Parte 4: uma taça com doze pontos

TACA = [(0, 0), (.55, 0), (.55, .05), (.07, .12), (.07, .80), (.30, .95), (.48, 1.25), (.42, 1.75),     # por fora
        (.38, 1.75), (.43, 1.25), (.25, 1.00), (0, .92)]                                                # por dentro

def mostrar_perfil(perfil):
    fig, ax = plt.subplots(figsize=(4, 5))
    ax.axvline(0, color=EIXO_Y, linewidth=3)
    ax.plot(*zip(*perfil), color="#1C1C1C", linewidth=3, marker="o")
    ax.set(xlabel="raio", ylabel="altura", aspect="equal", xlim=(-0.1, None)); ax.grid(color="#DDDDDD")
    plt.show()

mostrar_perfil(TACA)

# 4.2. Cada ponto vira um anel

n = 6
anel = np.array([(1 * cos(2 * pi * k / n), 0, -1 * sin(2 * pi * k / n)) for k in range(n)])
print(limpo(anel))
print("igual à matriz da Aula 05:", np.allclose(anel[1], aplicar(rotacao_y(60), [(1, 0, 0)])[0]))
display(ver(pontos=[(p, k) for k, p in enumerate(anel)], linhas=[(anel[k], anel[(k + 1) % n], "#1C1C1C") for k in range(n)], tamanho=2.8, eixos=1.3))

# 4.3. Quadriláteros entre um anel e o próximo

def revolucao(perfil, n=24):
    """Gira o perfil [(raio, altura), ...], de baixo para cima, em torno do eixo y."""
    v = np.array([(r * cos(2 * pi * k / n), y, -r * sin(2 * pi * k / n)) for r, y in perfil for k in range(n)])
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
         for i in range(len(perfil) - 1) for k in range(n)]
    return v, f

v, f = revolucao(TACA, 6)
print(len(v), "vértices e", len(f), "faces")
print("k = 5:", f[5])

VIDRO = "#9CC3D0"
pecas = []
for x, n in ((-1.5, 6), (0, 12), (1.5, 48)):
    v, f = revolucao(TACA, n)
    pecas.append((aplicar(translacao(x, 0, 0), v), f, VIDRO))
    print(f"n = {n:2}: {len(v)} vértices, {len(f)} faces")

tacas = ver(pecas, centro=(0, .9, 0), tamanho=2.4, giro=0, eixos=0, largura=800, nitidez=2)
tacas.save("tacas.png")
display(tacas.resize((800, 420)))

# 4.4. A ponta da taça

v, f = revolucao(TACA, 24)
conferir_malha(v, f)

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

conferir_malha(*soldar(v, f))

def normal(v, face):
    a, b, c = v[face[0]], v[face[1]], v[face[2]]
    n = np.cross(b - a, c - a)
    t = np.linalg.norm(n)
    if t < 1e-12:                               # dois vértices no mesmo lugar: usa o último da face
        n = np.cross(c - a, v[face[-1]] - a)
        t = np.linalg.norm(n)
    return n / t if t > 1e-12 else n

v, f = revolucao(TACA, 24)
print("fundo da base:", limpo(normal(v, f[0])))

# 4.5. E se o perfil for lido ao contrário?

certa, ao_contrario = revolucao(TACA, 24), revolucao(TACA[::-1], 24)
conferir_malha(*soldar(*certa))
conferir_malha(*soldar(*ao_contrario))

display(ver([(certa[0] + (-.8, 0, 0), certa[1], VIDRO), (ao_contrario[0] + (.8, 0, 0), ao_contrario[1], VIDRO)],
            centro=(0, .9, 0), tamanho=2.6, eixos=0, so_frente=True))

# Desafio para entregar

def meu_objeto():
    perfil = [(0, 0), (0.5, 0), (0.5, 1), (0, 1)]      # troque pelo seu perfil, ou devolva v, f escritos por você
    return soldar(*revolucao(perfil, 24))

v, f = meu_objeto()
conferir_malha(v, f)
print(len(triangulos(f)[0]), "triângulos")
display(ver([(v, f, AMARELO)], centro=(0, .5, 0), tamanho=2, eixos=0, giro=30, so_frente=True))
display(ver([(v, f, AMARELO)], centro=(0, .5, 0), tamanho=2, eixos=0, giro=210, so_frente=True))

# Para ir além

def salvar_obj(nome, v, faces):
    with open(nome, "w") as arquivo:
        for x, y, z in np.round(v, 5) + 0.0: arquivo.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        for f in faces: arquivo.write("f " + " ".join(str(i + 1) for i in f) + "\n")

v, f = soldar(*revolucao(TACA, 48))
salvar_obj("taca.obj", v, f)
linhas_do_arquivo = open("taca.obj").read().split("\n")
print(linhas_do_arquivo[0]); print(linhas_do_arquivo[len(v)])

# Quando V − A + F não é 2

volta = [(1 + .35 * cos(2 * pi * i / 12), .35 + .35 * sin(2 * pi * i / 12)) for i in range(13)]
pneu = soldar(*revolucao(volta, 24))
conferir_malha(*pneu)
display(ver([(*pneu, "#5C6B73")], centro=(0, .3, 0), tamanho=2.8, eixos=0, subida=35))

# Gabarito

# Exercício 1
def piramide():
    """Base 1 x 1 em y = 0, altura 1."""
    v = np.array([(-.5, 0, .5), (.5, 0, .5), (.5, 0, -.5), (-.5, 0, -.5), (0, 1, 0)])
    return v, [(3, 2, 1, 0), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]

conferir_piramide(piramide()[1])
conferir_malha(*piramide())
display(ver([(*piramide(), "#C8321F")], centro=(0, .45, 0), tamanho=2, eixos=0))

# Exercício 2
conferir_normal((2, 0, 0), (1, 2, -1), (0, 2, 4))

# Exercício 3
galpao = [(0, 1, 2, 3, 4),      # frente
          (5, 6, 1, 0),         # chão
          (6, 5, 9, 8, 7),      # trás
          (1, 6, 7, 2),         # direita
          (2, 7, 8, 3),         # telhado da direita
          (3, 8, 9, 4),         # telhado da esquerda
          (5, 0, 4, 9)]         # esquerda
conferir_malha(vg, galpao)
display(ver([(vg, galpao, "#93A8B0")], centro=(0, .9, 0), tamanho=4, eixos=0, so_frente=True, giro=20))
