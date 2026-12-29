"""Aula 13: Fontes de luz e modelos de reflexão. Versão em arquivo único do caderno."""

# Aula 13: Fontes de luz e modelos de reflexão

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

def unitario(v):
    """Aula 8: mesma direção, tamanho 1."""
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)

def mostrar(imagens, titulos=None):
    """Mostra imagens lado a lado."""
    fig, eixos = plt.subplots(1, len(imagens), figsize=(3.6 * len(imagens), 3.9), squeeze=False)
    for ax, imagem, titulo in zip(eixos[0], imagens, titulos or [""] * len(imagens)):
        ax.imshow(imagem); ax.set_title(titulo); ax.axis("off")
    plt.show()

# Parte 1: um ponto e três direções

ponto = np.array([0, 0, 0])
n = np.array([0, 1, 0])
luz = np.array([3, 4, 0])
olho = np.array([0, 5, 0])

L = unitario(luz - ponto)       # tamanho de (3, 4, 0): raiz de 9 + 16 = 5
V = unitario(olho - ponto)
print("L =", L, "  V =", V)

for graus in (0, 37, 60, 90, 120):
    t = np.radians(graus)
    direcao = np.array([np.sin(t), np.cos(t), 0])
    print(f"luz a {graus:3d} graus da normal: n . L = {n @ direcao:5.2f}")

# Parte 2: as três parcelas

cor = np.array([1, .5, 0])
ka, kd, ks, brilho = .2, .75, .4, 4

ambiente = ka * cor
print("ambiente:", ambiente)

# 2.2. Difusa: o cosseno

nl = n @ L
difusa = kd * max(0, nl) * cor
print("n . L =", round(nl, 2), "  difusa:", difusa.round(3))

# 2.3. Especular: o reflexo

R = 2 * nl * n - L
rv = R @ V
especular = ks * max(0, rv) ** brilho * np.ones(3)      # a cor do brilho é a da luz, não a da superfície
print("R =", R.round(2), "  R . V =", round(rv, 2), "  especular:", especular.round(3))

total = ambiente + difusa + especular
print("cor do ponto:", total.round(2))
display(Image.new("RGB", (120, 60), tuple((255 * np.clip(total, 0, 1)).round().astype(int).tolist())))

# Exercício 1 (fácil): no papel

meu_nl = 0
meu_R = (0, 0, 0)
meu_rv = 0
minha_cor = (0, 0, 0)
cor_com_luz_embaixo = (0, 0, 0)

def conferir_papel(nl, R, rv, cor_final, embaixo):
    for nome, veio, certo in (("n . L", nl, .6), ("R", R, (-.8, .6, 0)), ("R . V", rv, .6),
                              ("cor do ponto", cor_final, (.70, .38, .05)), ("luz embaixo", embaixo, (.2, .1, 0))):
        ok = np.allclose(veio, certo, atol=.011)
        print(f"certo  | {nome}" if ok else f"errado | {nome}: veio {veio}, esperado {certo}")

conferir_papel(meu_nl, meu_R, meu_rv, minha_cor, cor_com_luz_embaixo)

# Parte 3: muitos pontos de uma vez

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

pontos, normais, dentro = bola()
print(len(pontos), "pontos. O primeiro:", pontos[0].round(2))

# Exercício 2 (médio): escreva `minha_reflexao`

def escalar(A, B):
    """Produto escalar linha por linha: devolve uma coluna (m, 1)."""
    return (A * B).sum(axis=1, keepdims=True)

def unitarios(A):
    """Cada linha com tamanho 1."""
    return A / np.linalg.norm(A, axis=1, keepdims=True)

def minha_reflexao(ponto, n, cor, olho, luz, ka=.25, kd=.75, ks=.4, brilho=30):
    n = unitarios(n)
    L = unitarios(np.asarray(luz) - ponto)
    V = unitarios(np.asarray(olho) - ponto)
    cor = np.asarray(cor, dtype=float)
    ambiente = np.zeros_like(ponto, dtype=float)       # troque pelas suas contas
    difusa = np.zeros_like(ponto, dtype=float)
    especular = np.zeros_like(ponto, dtype=float)
    return ambiente + difusa + especular

def testar(funcao):
    p, m = np.zeros((1, 3)), np.array([[0., 1, 0]])
    laranja, material = (1, .5, 0), dict(ka=.2, kd=.75, ks=.4, brilho=4)
    casos = [("a conta da Parte 2", m, (0, 5, 0), (3, 4, 0), material, (.964, .564, .164)),
             ("só ambiente e difusa", m, (0, 5, 0), (3, 4, 0), {**material, "ks": 0}, (.8, .4, 0)),
             ("luz atrás da superfície", m, (0, 5, 0), (3, -4, 0), material, (.2, .1, 0)),
             ("olho na direção do reflexo", m, (-3, 4, 0), (3, 4, 0), material, (1.2, .8, .4)),
             ("normal de tamanho 2", 2 * m, (0, 5, 0), (3, 4, 0), material, (.964, .564, .164))]
    for nome, normal, olho, luz, mat, esperado in casos:
        veio = np.asarray(funcao(p, normal, laranja, olho, luz, **mat))[0]
        ok = np.allclose(veio, esperado, atol=.002)
        print(f"certo  | {nome}" if ok else f"errado | {nome}: veio {veio.round(3)}, esperado {esperado}")

testar(minha_reflexao)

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

testar(reflexao)

# 3.1. As parcelas separadas

LARANJA = (.93, .45, .12)
OLHO, LUZ = (0, 0, 10), (-4, 5, 6)

def bola_iluminada(cor=LARANJA, luz=LUZ, lado=240, **material):
    pontos, normais, dentro = bola(lado)
    return pintar(reflexao(pontos, normais, cor, OLHO, luz, **material), dentro)

partes = [bola_iluminada(kd=0, ks=0), bola_iluminada(ka=0, ks=0), bola_iluminada(ka=0, kd=0), bola_iluminada()]
mostrar(partes, ["ambiente", "difusa", "especular", "as três somadas"])

# 3.2. O expoente

mostrar([bola_iluminada(brilho=b) for b in (2, 10, 50, 300)], [f"brilho = {b}" for b in (2, 10, 50, 300)])

# Parte 4: que luz é essa?

def tres_bolas(luz, cor=LARANJA, **material):
    fila = []
    for x in (-2.4, 0, 2.4):
        pontos, normais, dentro = bola(200, centro=(x, 0, 0))
        fila.append(np.array(pintar(reflexao(pontos, normais, cor, (0, 0, 20), luz, **material), dentro)))
    return Image.fromarray(np.hstack(fila))

direcao = unitario((-1, 1.5, 1.5))
mostrar([tres_bolas((0, 2.2, 1.6)), tres_bolas(1e6 * direcao)], ["pontual, acima da bola do meio", "direcional"])

# 4.2. Longe da lâmpada, menos luz

def minha_atenuacao(d, alcance):
    return 1.0      # escreva a conta aqui

def testar_atenuacao(funcao):
    for d, certo in ((0, 1), (2, .5), (4, .2), (6, .1)):
        veio = funcao(d, 2)
        ok = np.isclose(veio, certo)
        print(f"certo  | distância {d}, alcance 2" if ok else f"errado | distância {d}, alcance 2: veio {veio}, esperado {certo}")

testar_atenuacao(minha_atenuacao)

def atenuacao(d, alcance):
    return 1 / (1 + (d / alcance) ** 2)

def chao(lado=240, tamanho=8):
    """Pontos de um chão quadrado visto de cima. x para a direita, z para baixo na imagem."""
    eixo = (np.arange(lado) + .5) / lado * tamanho - tamanho / 2
    X, Z = np.meshgrid(eixo, eixo)
    pontos = np.stack([X.ravel(), np.zeros(lado * lado), Z.ravel()], axis=1)
    return pontos, np.tile([0., 1, 0], (lado * lado, 1)), np.ones((lado, lado), dtype=bool)

pontos, normais, dentro = chao()
luz, areia = np.array([0, 1.5, 0]), (.9, .8, .6)
distancia = np.linalg.norm(luz - pontos, axis=1, keepdims=True)

fosco = dict(ka=0, kd=1, ks=0)
sem = reflexao(pontos, normais, areia, (0, 9, 0), luz, **fosco)
com = sem * atenuacao(distancia, 2)
mostrar([pintar(.1 * np.array(areia) + .9 * c, dentro) for c in (sem, com)], ["sem atenuação", "com atenuação, alcance 2"])

# Parte 5: cor da luz e corte em 1

VERDE = (.2, 1, .2)
amostras = [(.9, .1, .1), (.95, .95, .95), (.95, .8, .1)]
mostrar([bola_iluminada(cor=c, ks=0) for c in amostras], ["luz branca"] * 3)
mostrar([bola_iluminada(cor=c, ks=0, cor_luz=VERDE) for c in amostras], ["luz verde"] * 3)

# 5.2. Quando a soma passa de 1

estourado = reflexao(np.zeros((1, 3)), np.array([[0., 1, 0]]), (1, .5, 0), (-3, 4, 0), (3, 4, 0), ka=.2, kd=.75, ks=.4, brilho=4)[0]
print("soma: ", estourado.round(2))
print("corte:", np.clip(estourado, 0, 1).round(2))

demais = dict(ka=.5, kd=1.2, ks=.6)
pontos, normais, dentro = bola()
c = reflexao(pontos, normais, LARANJA, OLHO, LUZ, **demais)
print(f"{100 * (c > 1).any(axis=1).mean():.0f}% dos pontos passaram de 1 em algum canal")
mostrar([bola_iluminada(), pintar(c, dentro)], ["ka .25, kd .75, ks .4", "ka .5, kd 1.2, ks .6"])

print("sem corte:", (np.array([1.2]) * 255).astype(int).astype("uint8"), "  com corte:", (np.clip([1.2], 0, 1) * 255).astype("uint8"))

# Parte 6: três bolas com defeito

def com_defeito(defeito, lado=240):
    pontos, normais, dentro = bola(lado)
    n = -normais if defeito == "normal invertida" else normais
    L = np.asarray(LUZ) - pontos
    if defeito != "L sem tamanho 1":
        L = unitarios(L)
    nl = escalar(n, L)
    if defeito != "sem max":
        nl = np.maximum(nl, 0)
    return pintar((.25 + .75 * nl) * np.asarray(LARANJA), dentro)

mostrar([com_defeito("sem max"), com_defeito("normal invertida"), com_defeito("L sem tamanho 1")], ["A", "B", "C"])

# Desafio para entregar: luz de palco

def meu_holofote(ponto, luz, direcao, graus):
    """1 para os pontos dentro do cone, 0 para os de fora. Devolve uma coluna (m, 1)."""
    return np.ones((len(ponto), 1))      # escreva aqui

pontos, normais, dentro = chao()
minhas_luzes = np.zeros_like(pontos)
pintar(minhas_luzes, dentro).save("palco.png")

# Para ir além: a versão de Blinn

def reflexao_blinn(ponto, n, cor, olho, luz, ka=.25, kd=.75, ks=.4, brilho=120):
    L, V = unitarios(np.asarray(luz) - ponto), unitarios(np.asarray(olho) - ponto)
    H = unitarios(L + V)
    nl = escalar(n, L)
    return (ka + kd * np.maximum(nl, 0)) * np.asarray(cor) + np.where(nl > 0, ks * np.maximum(escalar(n, H), 0) ** brilho, 0)

pontos, normais, dentro = bola()
blinn = [pintar(reflexao_blinn(pontos, normais, LARANJA, OLHO, LUZ, brilho=b), dentro) for b in (30, 120)]
mostrar([bola_iluminada(brilho=30)] + blinn, ["Phong, 30", "Blinn, 30", "Blinn, 120"])

faixa = Image.fromarray(np.hstack([np.array(p) for p in partes]))
faixa.save("parcelas.png")

# Gabarito

# Exercício 1. L = (0,8; 0,6; 0), então n . L = 0,6
# ambiente 0,2 e difusa 0,75 x 0,6 = 0,45: 0,65 x (1; 0,5; 0) = (0,65; 0,325; 0)
# especular 0,4 x 0,6 elevado a 4 = 0,4 x 0,13 = 0,05 em cada canal
conferir_papel(.6, (-.8, .6, 0), .6, (.70, .38, .05), (.2, .1, 0))

# Exercício 2
def minha_reflexao(ponto, n, cor, olho, luz, ka=.25, kd=.75, ks=.4, brilho=30):
    n = unitarios(n)
    L = unitarios(np.asarray(luz) - ponto)
    V = unitarios(np.asarray(olho) - ponto)
    cor = np.asarray(cor, dtype=float)
    nl = escalar(n, L)
    R = 2 * nl * n - L
    ambiente = ka * cor
    difusa = kd * np.maximum(nl, 0) * cor
    especular = np.where(nl > 0, ks * np.maximum(escalar(R, V), 0) ** brilho, 0)
    return ambiente + difusa + especular

testar(minha_reflexao)

# Exercício 3
def minha_atenuacao(d, alcance):
    return 1 / (1 + (d / alcance) ** 2)

testar_atenuacao(minha_atenuacao)

# Desafio: uma solução
def meu_holofote(ponto, luz, direcao, graus):
    L = unitarios(np.asarray(luz) - ponto)
    return (escalar(-L, unitario(direcao)[None]) >= np.cos(np.radians(graus))).astype(float)

pontos, normais, dentro = chao(360)
def lampada(luz, cor_luz, alcance):
    d = np.linalg.norm(np.asarray(luz) - pontos, axis=1, keepdims=True)
    return reflexao(pontos, normais, (.9, .9, .9), (0, 9, 0), luz, ka=0, kd=1, ks=0, cor_luz=cor_luz) * atenuacao(d, alcance)

palco = .06 * np.ones(3)                                                  # ambiente, uma vez só
palco = palco + lampada((-2.2, 1.5, -1.5), (3, .7, .5), 1.6)              # lâmpada vermelha
palco = palco + lampada((2.2, 1.5, -1.5), (.5, 1, 3), 1.6)                # lâmpada azul
foco = (0, 5, 3)
palco = palco + lampada(foco, (1.6, 1.5, 1.2), 6) * meu_holofote(pontos, foco, np.subtract((0, 0, 1), foco), 14)
display(pintar(palco, dentro))
print(f"maior valor: {palco.max():.2f}. Pontos cortados em 1: {100 * (palco > 1).any(axis=1).mean():.0f}%")
