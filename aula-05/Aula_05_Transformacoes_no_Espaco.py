"""Aula 05: Transformações no espaço. Versão em arquivo único do caderno."""

# Aula 05: Transformações no espaço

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

def cubo():
    """Cubo de lado 1 com o centro na origem: oito vértices e seis faces. A aula 6 explica as faces."""
    v = np.array([(-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5),
                  (-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5)])
    f = [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]
    return v, f

def discos(lugares):
    """As bolinhas de uma face do dado: discos deitados em z = 0.501."""
    volta = [2 * pi * i / 16 for i in range(16)]
    v = np.array([(x + 0.09 * cos(a), y + 0.09 * sin(a), 0.501) for x, y in lugares for a in volta])
    return v, [tuple(range(16 * i, 16 * i + 16)) for i in range(len(lugares))]

# Parte 1: o espaço

P = (3, 2, 1)
x, y, z = P
caminho = [((0, 0, 0), (x, 0, 0), EIXO_X), ((x, 0, 0), (x, y, 0), EIXO_Y), ((x, y, 0), P, EIXO_Z)]

display(ver(pontos=[(P, P)], linhas=caminho, eixos=4, chao=8, tamanho=7, centro=(1, 1, 0)))

# 1.2. A matriz ganha uma linha e uma coluna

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

def homogeneas(pontos):
    """Acrescenta o 1: de (n, 3) para (n, 4)."""
    pontos = np.asarray(pontos, dtype=float)
    return np.hstack([pontos, np.ones((len(pontos), 1))])

def aplicar(M, pontos):
    """Aplica M a cada linha de pontos."""
    r = homogeneas(pontos) @ M.T
    return r[:, :3] / r[:, 3:]          # a última coluna vale 1 hoje. Na Aula 07 ela muda

print(homogeneas([(1, 2, 3)]))
print(aplicar(translacao(2, 0, -1), [(1, 2, 3)]))

# Esta parte falha de propósito, por isso fica comentada:
# aplicar(translacao(2, 0, -1), (1, 2, 3))

# 1.3. O mesmo cubo, várias peças

VERTICES, FACES = cubo()

def bloco(M, cor):
    return aplicar(M, VERTICES), FACES, cor

tampo = bloco(translacao(0, 1.4, 0) @ escala(3, 0.2, 1.6), "#C18B50")
pes = [bloco(translacao(x, 0.65, z) @ escala(0.2, 1.3, 0.2), "#955E39")
       for x in (-1.3, 1.3) for z in (-0.6, 0.6)]

display(ver([tampo] + pes, chao=6, centro=(0, 0.6, 0)))

# Parte 2: girar em torno de um eixo

def rotacao_z(graus):
    c, s = cos(radians(graus)), sin(radians(graus))
    return np.array([[c, -s, 0, 0],
                     [s,  c, 0, 0],
                     [0,  0, 1, 0],
                     [0,  0, 0, 1]], dtype=float)

def limpo(pontos):
    """Arredonda para ler melhor."""
    return np.round(pontos, 2) + 0.0

print(limpo(aplicar(rotacao_z(90), [(1, 0, 0)])))

# 2.2. A regra da mão direita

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

print("em torno de x, y vai para", limpo(aplicar(rotacao_x(90), [(0, 1, 0)])))
print("em torno de y, z vai para", limpo(aplicar(rotacao_y(90), [(0, 0, 1)])))
print("em torno de z, x vai para", limpo(aplicar(rotacao_z(90), [(1, 0, 0)])))

# Exercício 1 (fácil): no papel

P = (1, 2, 3)

a = (0, 0, 0)     # troque pelos seus valores
b = (0, 0, 0)
c = (0, 0, 0)
d = (0, 0, 0)
e = (0, 0, 0)

def conferir_papel(**suas):
    matrizes = dict(a=translacao(2, 0, -1), b=escala(2, 1, 3), c=rotacao_x(90), d=rotacao_y(90), e=rotacao_z(90))
    for item, sua in suas.items():
        certa = aplicar(matrizes[item], [P])[0]
        errados = [nome for nome, s, k in zip("xyz", sua, certa) if abs(s - k) > 0.01]
        print(item, "| certo" if not errados else f"| {sua}: confira {', '.join(errados)}")

conferir_papel(a=a, b=b, c=c, d=d, e=e)

# 2.3. Um dado para enxergar o giro

q = 0.25
BOLINHAS = {1: [(0, 0)],
            2: [(-q, q), (q, -q)],
            3: [(-q, q), (0, 0), (q, -q)],
            4: [(-q, q), (q, q), (-q, -q), (q, -q)],
            5: [(-q, q), (q, q), (0, 0), (-q, -q), (q, -q)],
            6: [(-q, q), (q, q), (-q, 0), (q, 0), (-q, -q), (q, -q)]}
GIRO_DA_FACE = {1: rotacao_y(0), 2: rotacao_y(90), 6: rotacao_y(180), 5: rotacao_y(-90),
                3: rotacao_x(-90), 4: rotacao_x(90)}

def dado(M):
    pecas = [bloco(M, "#F6F1E4")]
    for numero, giro_da_face in GIRO_DA_FACE.items():
        v, f = discos(BOLINHAS[numero])
        pecas.append((aplicar(M @ giro_da_face, v), f, "#C8321F" if numero == 1 else "#1C1C1C"))
    return pecas

display(ver(dado(rotacao_y(0)), tamanho=3, eixos=1.2))

display(ver(dado(rotacao_y(90)), tamanho=3, eixos=1.2))

display(ver(dado(rotacao_x(30)), tamanho=3, eixos=1.2))

# 2.4. A ordem das rotações

A = rotacao_x(90) @ rotacao_y(90)      # primeiro y, depois x
B = rotacao_y(90) @ rotacao_x(90)      # primeiro x, depois y

lado_a_lado = dado(translacao(-1.2, 0, 0) @ A) + dado(translacao(1.2, 0, 0) @ B)
display(ver(lado_a_lado, tamanho=3.4, eixos=0))

# Parte 3: girar em torno de um ponto

parede = [bloco(translacao(0, 1.25, 0) @ escala(2, 2.5, 0.2), "#EDDDBD"),
          bloco(translacao(2.5, 1.25, 0) @ escala(1, 2.5, 0.2), "#EDDDBD"),
          bloco(translacao(1.5, 2.25, 0) @ escala(1, 0.5, 0.2), "#EDDDBD")]
PORTA = translacao(1.5, 1, 0) @ escala(1, 2, 0.1)

def mostrar_porta(G):
    display(ver(parede + [bloco(G @ PORTA, "#B5523B")], pontos=[((1, 0, 0), "dobradiça")],
                centro=(1.2, 1, 0), tamanho=4.6, eixos=2, chao=6))

mostrar_porta(rotacao_y(-100))

# Exercício 2 (médio): a função `em_torno`

def em_torno(cx, cy, cz, M):
    # Escreva aqui
    return M

mostrar_porta(em_torno(1, 0, 0, rotacao_y(-100)))

def testar(funcao):
    casos = [
        ("a dobradiça não sai do lugar", (1, 0, 0), rotacao_y(-100),  (1, 2, 0), (1, 2, 0)),
        ("porta aberta em 90 graus",     (1, 0, 0), rotacao_y(-90),   (2, 0, 0), (1, 0, 1)),
        ("dobrar sem sair do lugar",     (1, 1, 1), escala(2, 2, 2),  (2, 1, 1), (3, 1, 1)),
        ("centro na origem",             (0, 0, 0), rotacao_x(90),    (0, 1, 0), (0, 0, 1)),
    ]
    for nome, centro, M, entrada, esperado in casos:
        veio = aplicar(funcao(*centro, M), [entrada])[0]
        ok = np.allclose(veio, esperado)
        print("certo " if ok else "errado", "|", nome, "" if ok else f"| veio {limpo(veio).tolist()}, esperado {list(esperado)}")

testar(em_torno)

# Parte 4: peças presas a outras peças

AMARELO, CINZA = "#F0B429", "#5C6B73"

def haste(M, comprimento, grossura, cor):
    return bloco(M @ translacao(0, comprimento / 2, 0) @ escala(grossura, comprimento, grossura), cor)

display(ver([haste(rotacao_z(-30), 2, 0.4, AMARELO)], centro=(0, 1, 0), tamanho=3.6))

# 4.2. Cada matriz começa pela anterior

BASE = rotacao_y(20)
OMBRO = BASE @ translacao(0, 0.8, 0) @ rotacao_z(-35)
COTOVELO = OMBRO @ translacao(0, 2, 0) @ rotacao_z(-75)
GARRA = COTOVELO @ translacao(0, 1.7, 0)

print("a garra está em", limpo(aplicar(GARRA, [(0, 0, 0)])[0]))

def braco(base, ombro, cotovelo, segura=True):
    BASE = rotacao_y(base)
    OMBRO = BASE @ translacao(0, 0.8, 0) @ rotacao_z(ombro)
    COTOVELO = OMBRO @ translacao(0, 2, 0) @ rotacao_z(cotovelo)
    GARRA = COTOVELO @ translacao(0, 1.7, 0)
    pecas = [bloco(translacao(0, 0.15, 0) @ escala(2, 0.3, 2), CINZA),
             bloco(BASE @ translacao(0, 0.55, 0) @ escala(1, 0.5, 1), CINZA),
             haste(OMBRO, 2, 0.4, AMARELO),
             bloco(COTOVELO @ escala(0.55, 0.55, 0.55), CINZA),
             haste(COTOVELO, 1.7, 0.32, AMARELO),
             bloco(GARRA @ escala(1, 0.2, 0.5), CINZA),
             bloco(GARRA @ translacao(-0.47, 0.35, 0) @ escala(0.12, 0.6, 0.4), CINZA),
             bloco(GARRA @ translacao(0.47, 0.35, 0) @ escala(0.12, 0.6, 0.4), CINZA)]
    if segura:
        pecas += dado(GARRA @ translacao(0, 0.5, 0) @ escala(0.8, 0.8, 0.8))
    return pecas

cena = dict(centro=(0.6, 1.5, 0), tamanho=5.6, eixos=0, chao=8)
display(ver(braco(20, -35, -75), **cena))

display(ver(braco(20, 10, -75), **cena))

def onde_esta_a_garra(base, ombro, cotovelo):
    M = (rotacao_y(base) @ translacao(0, 0.8, 0) @ rotacao_z(ombro)
         @ translacao(0, 2, 0) @ rotacao_z(cotovelo) @ translacao(0, 1.7, 0))
    return limpo(aplicar(M, [(0, 0, 0)])[0])

# Escreva a sua previsão aqui e depois tire o # da linha de baixo
# print(onde_esta_a_garra(0, 0, -90))

# 4.3. O braço em movimento

quadros = []
for i in range(30):
    t = 2 * pi * i / 30
    pecas = braco(45 * sin(t), -25 - 20 * cos(t), -80 + 20 * sin(t))
    quadros.append(ver(pecas, centro=(0, 1.7, 0), tamanho=6.6, eixos=0, chao=8, largura=360, altura=300))

quadros[0].save("braco.gif", save_all=True, append_images=quadros[1:], duration=80, loop=0)
ver(braco(20, -35, -75), **cena, nitidez=2).save("braco.png")
print(len(quadros), "quadros salvos em braco.gif")

print("Abra o arquivo braco.gif para ver a animação.")

# Exercício 3 (médio): abra o baú

CAIXA = translacao(0, 0.5, 0) @ escala(2, 1, 1.2)
TAMPA = translacao(0, 1.1, 0) @ escala(2, 0.2, 1.2)

ABRIR = rotacao_x(0)     # troque: em_torno(..., rotacao_...(...))

def conferir_tampa(ABRIR):
    x, y, z = aplicar(ABRIR, [(0, 1, 0.6)])[0]          # a beirada da frente
    fixo = np.allclose(aplicar(ABRIR, [(1, 1, -0.6)]), (1, 1, -0.6))
    if np.allclose((y, z), (1, 0.6)): print("a tampa continua fechada")
    elif not fixo: print("a dobradiça saiu do lugar: confira o ponto e o eixo")
    elif np.allclose((x, y, z), (0, 2.13, -0.19), atol=0.02): print("certo")
    elif y < 1: print("a tampa entrou na caixa: confira o sinal do ângulo")
    else: print(f"a beirada da frente foi para {limpo((x, y, z)).tolist()}, esperado [0.0, 2.13, -0.19]")

conferir_tampa(ABRIR)
display(ver([bloco(CAIXA, "#955E39"), bloco(ABRIR @ TAMPA, "#C18B50")], centro=(0, 1.1, 0), tamanho=4.2, eixos=2, chao=6))

# Desafio para entregar

def meu_objeto(angulo_1, angulo_2):
    pecas = []
    # escreva aqui
    return pecas

ver(meu_objeto(0, 0), chao=6).save("meu_objeto.png")

# Para ir além: soltar o dado

def matriz_da_garra(base, ombro, cotovelo):
    return (rotacao_y(base) @ translacao(0, 0.8, 0) @ rotacao_z(ombro)
            @ translacao(0, 2, 0) @ rotacao_z(cotovelo) @ translacao(0, 1.7, 0))

SOLTO = matriz_da_garra(20, -35, -110) @ translacao(0, 0.5, 0) @ escala(0.8, 0.8, 0.8)     # a pose em que soltou
display(ver(braco(-20, 0, -75, segura=False) + dado(SOLTO), **cena))

# Gabarito

# Exercício 1
conferir_papel(a=(3, 2, 2), b=(2, 2, 9), c=(1, -3, 2), d=(3, 2, -1), e=(-2, 1, 3))

# Exercício 2: a matriz da direita age primeiro
def em_torno(cx, cy, cz, M):
    return translacao(cx, cy, cz) @ M @ translacao(-cx, -cy, -cz)

testar(em_torno)
mostrar_porta(em_torno(1, 0, 0, rotacao_y(-100)))

print(onde_esta_a_garra(0, 0, -90))

# Exercício 3: em torno de x, um ângulo positivo levaria o z para baixo. Por isso o sinal é negativo
ABRIR = em_torno(0, 1, -0.6, rotacao_x(-70))
conferir_tampa(ABRIR)
display(ver([bloco(CAIXA, "#955E39"), bloco(ABRIR @ TAMPA, "#C18B50")], centro=(0, 1.1, 0), tamanho=4.2, eixos=2, chao=6))
