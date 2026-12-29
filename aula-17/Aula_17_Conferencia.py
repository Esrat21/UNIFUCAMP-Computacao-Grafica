"""Aula 17: conferência do trabalho. Versão em arquivo único do caderno."""

# Aula 17: conferência do trabalho

import sys

ARQUIVO = sys.argv[1] if len(sys.argv) > 1 else "Aula_17_Cena_do_Professor.ipynb"      # python Aula_17_Conferencia.py trabalho.ipynb

# Os nomes que ele procura

NOMES = {
    "cena": "MINHA_CENA",
    "malha própria": "MALHA_PROPRIA",
    "olho": "MEU_OLHO", "alvo": "MEU_ALVO", "campo": "MEU_CAMPO",
    "texturas": "MINHAS_TEXTURAS",
    "desenhar": "desenhar_minha_cena",
}
IMAGEM_FINAL, COMPARACAO = "imagem_final.png", "comparacao.png"

from math import tan, radians
from time import perf_counter, time
import contextlib, io, json, os, pathlib, re, traceback, urllib.request

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
try:
    import IPython.display
except ImportError:                       # sem o IPython, um substituto que não mostra nada
    import sys, types
    IPython = types.ModuleType("IPython"); IPython.display = types.ModuleType("IPython.display"); IPython.display.display = print; IPython.version_info, IPython.get_ipython = (99, 0), lambda: None
    sys.modules["IPython"], sys.modules["IPython.display"] = IPython, IPython.display

def display(imagem):
    """No terminal, mostra a imagem em uma janela."""
    plt.imshow(imagem); plt.axis("off"); plt.show()

# Funções das aulas 5 a 9
def translacao(tx, ty, tz):
    return np.array([[1, 0, 0, tx], [0, 1, 0, ty], [0, 0, 1, tz], [0, 0, 0, 1]], dtype=float)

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

def triangulos(faces):
    """Quebra cada face em triângulos em leque. Devolve (n, 3) e o índice da face de origem."""
    t = [((f[0], f[i], f[i+1]), k) for k, f in enumerate(faces) for i in range(1, len(f)-1)]
    return np.array([a for a, _ in t]), np.array([b for _, b in t])

def perspectiva(campo, proporcao, perto, longe):
    """campo: ângulo vertical de visão, em graus. proporcao: largura / altura."""
    f = 1/tan(radians(campo)/2)
    return np.array([[f/proporcao, 0, 0, 0], [0, f, 0, 0], [0, 0, (longe+perto)/(perto-longe), 2*longe*perto/(perto-longe)], [0, 0, -1, 0]], dtype=float)

def unitario(v): v = np.asarray(v, dtype=float); return v/np.linalg.norm(v)

def olhar(posicao, alvo, cima=(0, 1, 0)):
    """Matriz da câmera: leva o mundo para o sistema em que a câmera está na origem olhando para -z."""
    frente = unitario(np.subtract(alvo, posicao)); direita = unitario(np.cross(frente, cima)); topo = np.cross(direita, frente)
    R = np.eye(4); R[0, :3], R[1, :3], R[2, :3] = direita, topo, -frente
    return R @ translacao(*(-np.asarray(posicao, dtype=float)))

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

# 1. Buscar e executar
ENDERECO = "https://raw.githubusercontent.com/Esrat21/UNIFUCAMP-Computacao-Grafica/main/aula-17/"

def buscar(nome):
    """Procura o arquivo na pasta. O exemplo do professor também pode vir da internet."""
    caminho = pathlib.Path(nome)
    if not caminho.exists() and nome.startswith("Aula_17"):
        with contextlib.suppress(Exception):
            caminho.write_bytes(urllib.request.urlopen(ENDERECO + nome, timeout=20).read())
    if not caminho.exists():
        print(f"PROBLEMA | não achei {nome} nesta pasta: {pathlib.Path.cwd()}")
        return None
    return caminho

def executar_caderno(caminho):
    """Executa as células de código em ordem, sem nada na memória. Devolve um dicionário com o resultado."""
    celulas = ["".join(c["source"]) for c in json.loads(caminho.read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
    r = dict(celulas=celulas, nomes={"__name__": "__main__"}, erro=None, inicio=time())
    plt.close(plt.figure())                                   # abre o matplotlib antes da troca abaixo
    mostrar, plt_show, relogio = IPython.display.display, plt.show, perf_counter()
    IPython.display.display, plt.show = lambda *a, **k: None, lambda *a, **k: plt.close("all")
    try:
        for n, codigo in enumerate(celulas, start=1):
            codigo = re.sub(r"(?m)^(\s*)[%!].*$", r"\1pass", codigo)          # comandos do caderno, como %matplotlib e !pip
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec(compile(codigo, f"célula {n}", "exec"), r["nomes"])
            except Exception as erro:
                linha = next((t.lineno for t in reversed(traceback.extract_tb(erro.__traceback__)) if t.filename == f"célula {n}"), getattr(erro, "lineno", "?"))
                r["erro"] = f"a célula de código {n} de {len(celulas)} parou na linha {linha}: {type(erro).__name__}: {erro}"
                break
    finally:
        IPython.display.display, plt.show = mostrar, plt_show
    r["tempo"] = perf_counter() - relogio
    return r

# 2. As conferências. Cada uma devolve uma lista de (situação, frase)
CERTO, RUIM, OLHAR = "certo   ", "PROBLEMA", "olhar   "

def pegar(r, nome):
    if NOMES[nome] not in r["nomes"]:
        raise LookupError(f"o caderno não criou {NOMES[nome]}")
    return r["nomes"][NOMES[nome]]

def desenho(r, cena=None, k=1, **extra):
    cena = pegar(r, "cena") if cena is None else cena
    with contextlib.redirect_stdout(io.StringIO()):
        cor = np.asarray(pegar(r, "desenhar")(cena, 320, 240, k=k, **extra), dtype=float)
    if cor.shape != (240, 320, 3):
        raise ValueError(f"{NOMES['desenhar']} devolveu formato {cor.shape}, esperado (240, 320, 3)")
    return np.clip(cor, 0, 1)

def mudou(a, b):
    """Quantos pixels ficaram visivelmente diferentes."""
    return int((np.abs(a - b) > 1.5 / 255).any(axis=2).sum())

def conferir_execucao(r):
    if r["erro"]:
        return [(RUIM, r["erro"])]
    saida = [(CERTO, f"as {len(r['celulas'])} células de código executaram em {r['tempo']:.1f} s")]
    prontas = {"trimesh", "pyrender", "moderngl", "OpenGL", "vtk", "pyvista", "open3d", "mplot3d", "plotly", "pythreejs", "vedo", "panda3d", "pygfx"}
    usadas = {p for c in r["celulas"] for l in re.findall(r"(?m)^\s*(?:from|import)\s+(.+)$", c) for p in re.findall(r"\w+", l)} & prontas
    if usadas:
        saida.append((RUIM, f"o trabalho não usa biblioteca 3D pronta, e o caderno importa {', '.join(sorted(usadas))}"))
    return saida

def conferir_objetos(r):
    cena = pegar(r, "cena")
    for i, linha in enumerate(cena):
        if len(linha) != 4 or np.shape(linha[2]) != (4, 4):
            return [(RUIM, f"a linha {i} da cena não está no formato (nome, malha, matriz 4x4, cor)")]
    if len(cena) < 3:
        return [(RUIM, f"a cena tem {len(cena)} objetos, e o trabalho pede três")]
    return [(CERTO, f"{len(cena)} objetos: {', '.join(linha[0] for linha in cena)}")]

def conferir_malhas(r):
    cena, saida = {linha[0]: linha for linha in pegar(r, "cena")}, []
    for nome, (v, faces), M, _ in cena.values():
        saida += [(RUIM, p) for p in conferir_malha(nome, aplicar(M, v), faces)]
    dela = pegar(r, "malha própria")
    if dela not in cena:
        return saida + [(RUIM, f"{NOMES['malha própria']} é '{dela}', que não está na cena")]
    v, faces = cena[dela][1]
    for pronta, (_, f) in (("cubo", cubo()), ("piramide", piramide())):
        if [tuple(x) for x in faces] == f:
            saida.append((RUIM, f"a malha de '{dela}' é a mesma de {pronta}(), da Aula 6. A dupla precisa fazer uma"))
    if not saida:
        saida.append((CERTO, f"todas as malhas estão fechadas, com normais para fora. A da dupla é '{dela}': {len(v)} vértices, {len(faces)} faces"))
    return saida

def conferir_camera(r):
    olho, alvo, campo = pegar(r, "olho"), pegar(r, "alvo"), pegar(r, "campo")
    saida, fundo = [], desenho(r, [])
    for linha in pegar(r, "cena"):
        nome, (v, faces), M, _ = linha
        na_camera = aplicar(olhar(olho, alvo), aplicar(M, v))
        if (na_camera[:, 2] > -.1).any():
            saida.append((RUIM, f"{nome}: vértices atrás da câmera ou colados nela"))
            continue
        fora = int((np.abs(aplicar(perspectiva(campo, 4 / 3, .1, 1000), na_camera)[:, :2]) > 1).any(axis=1).sum())
        if fora:
            saida.append((OLHAR, f"{nome}: {fora} de {len(v)} vértices fora da imagem. É de propósito?"))
        if mudou(desenho(r, [linha]), fundo) == 0:
            saida.append((RUIM, f"{nome} não aparece na imagem"))
    return saida or [(CERTO, "todos os objetos inteiros dentro da imagem")]

def conferir_z(r):
    cena = list(pegar(r, "cena"))
    fundo, normal_, ao_contrario = desenho(r, []), desenho(r), desenho(r, cena[::-1])
    n = mudou(normal_, ao_contrario)
    cobre = sum((np.abs(desenho(r, [linha]) - fundo) > 1.5 / 255).any(axis=2).astype(int) for linha in cena)
    if n > 380:                                  # meio por cento da imagem
        return [(RUIM, f"desenhar a lista ao contrário mudou {n} pixels: a ordem ainda decide quem fica na frente")]
    if (cobre > 1).sum() == 0:
        return [(OLHAR, "nenhum objeto passa na frente de outro. Mudem a câmera para o z-buffer aparecer")]
    if n:
        return [(OLHAR, f"desenhar a lista ao contrário mudou {n} pixels. Há duas superfícies no mesmo lugar?")]
    return [(CERTO, f"a ordem da lista não muda a imagem, e há {int((cobre > 1).sum())} pixels com um objeto na frente de outro")]

def conferir_luz(r):
    base, outra = desenho(r), desenho(r, luz=(-9, 3, 6))
    parte = mudou(base, outra) / (320 * 240)
    if parte < .01:
        return [(RUIM, "mudar a lâmpada de lugar quase não muda a imagem. A função usa o parâmetro luz?")]
    fundo, tons = desenho(r, []), []
    estourados = 100 * (base.max(axis=2) >= 1).mean()
    for linha in pegar(r, "cena"):
        so = desenho(r, [linha])
        cores = so[(np.abs(so - fundo) > 1.5 / 255).any(axis=2)]
        tons.append(f"{linha[0]} {len(np.unique((cores * 255).round(), axis=0))}")
    saida = [(CERTO, f"mudar a lâmpada de lugar muda {100 * parte:.0f}% dos pixels"),
             (OLHAR, "tons por objeto: " + ", ".join(tons) + ". Os redondos têm muitos?")]
    if estourados > 10:
        saida.append((OLHAR, f"{estourados:.0f}% dos pixels chegaram ao valor máximo. A luz está forte demais?"))
    return saida

def conferir_textura(r):
    texturas, cena = pegar(r, "texturas"), {linha[0]: linha for linha in pegar(r, "cena")}
    if not texturas:
        return [(RUIM, f"{NOMES['texturas']} está vazio")]
    saida = []
    for nome, (uv, textura) in texturas.items():
        if nome not in cena:
            saida.append((RUIM, f"a textura de '{nome}' não tem objeto com esse nome na cena")); continue
        faces, textura = cena[nome][1][1], np.asarray(textura)
        if [len(f) for f in uv] != [len(f) for f in faces]:
            saida.append((RUIM, f"{nome}: o uv precisa de um par (u, v) para cada vértice de cada face"))
        if textura.ndim != 3 or textura.shape[2] != 3 or textura.max() > 1:
            saida.append((RUIM, f"{nome}: a textura tem formato {textura.shape} e vai até {textura.max():g}. Esperado (h, w, 3), de 0 a 1"))
    if saida:
        return saida
    com = desenho(r)
    r["nomes"][NOMES["texturas"]] = {}                    # tira a textura por um instante
    try:
        n = mudou(com, desenho(r))
    finally:
        r["nomes"][NOMES["texturas"]] = texturas
    if n == 0:
        return [(RUIM, "tirar a textura não muda nenhum pixel. Ela aparece na imagem?")]
    return [(CERTO, f"textura em {', '.join(texturas)}: muda {n} pixels")]

def conferir_antisserrilhado(r):
    sem, relogio = desenho(r), perf_counter()
    com, saida = desenho(r, k=4), []
    tempo, n = perf_counter() - relogio, mudou(sem, com)
    tons = [len(np.unique((c * 255).round().reshape(-1, 3), axis=0)) for c in (sem, com)]
    if n == 0:
        saida.append((RUIM, "k = 1 e k = 4 dão a mesma imagem"))
    elif np.abs(sem - com).mean() > .05:
        saida.append((RUIM, "com k = 4 a cena mudou de lugar ou de tamanho. para_tela recebeu o tamanho grande?"))
    elif tons[1] <= tons[0]:
        saida.append((RUIM, f"com k = 4 a imagem não ganhou tons ({tons[0]} e {tons[1]}). A redução faz média ou só pula pixels?"))
    else:
        saida.append((CERTO, f"k = 4 muda {n} pixels e leva de {tons[0]} para {tons[1]} cores, em {tempo:.1f} s"))
    for arquivo, frase in ((IMAGEM_FINAL, "a imagem final"), (COMPARACAO, "a comparação")):
        p = pathlib.Path(arquivo)
        if not p.exists():
            saida.append((RUIM, f"o caderno não salvou {arquivo}, {frase}"))
        elif p.stat().st_mtime < r["inicio"] - 2:
            saida.append((RUIM, f"{arquivo} é de uma execução antiga. O caderno precisa salvar o arquivo"))
        else:
            with Image.open(p) as im:
                saida.append((CERTO, f"{arquivo}: {im.width} x {im.height}"))
            if arquivo == IMAGEM_FINAL and not (240 <= im.width <= 480 and 180 <= im.height <= 480):
                saida.append((OLHAR, "o trabalho pede uma imagem de cerca de 320 x 240"))
    return saida

ETAPAS = [("execução", conferir_execucao), ("objetos", conferir_objetos), ("malhas", conferir_malhas), ("câmera", conferir_camera),
          ("z-buffer", conferir_z), ("luz", conferir_luz), ("textura", conferir_textura), ("anti-serrilhado", conferir_antisserrilhado)]

def conferir_trabalho(r):
    """Mostra o resultado de cada etapa. Uma etapa que falha não impede as outras."""
    problemas = 0
    for etapa, funcao in ETAPAS:
        try:
            linhas = funcao(r)
        except Exception as erro:
            linhas = [(RUIM, str(erro) if isinstance(erro, LookupError) and "não criou" in str(erro) else f"a conferência parou com {type(erro).__name__}: {erro}")]
        for situacao, frase in linhas:
            print(f"{situacao} | {etapa} | {frase}")
            problemas += situacao == RUIM
    print(f"\n{problemas} problema(s)." if problemas else "\nNenhum problema. Agora olhem a imagem.")

# Executar e conferir

caminho = buscar(ARQUIVO)
if caminho:
    trabalho = executar_caderno(caminho)
    conferir_trabalho(trabalho)

# A cena de outros três lugares

def de_outros_lugares(r):
    olho, alvo = np.array(pegar(r, "olho"), dtype=float), np.array(pegar(r, "alvo"), dtype=float)
    d = np.linalg.norm(olho - alvo)
    lugares = {"a câmera de vocês": olho, "de frente, rente ao chão": alvo + (0, .02 * d, d), "do lado esquerdo": alvo + (-d, .1 * d, .1 * d), "de cima": alvo + (.01, d, .01)}
    fig, eixos = plt.subplots(1, 4, figsize=(16, 3.4))
    for ax, (titulo, lugar) in zip(eixos, lugares.items()):
        r["nomes"][NOMES["olho"]] = tuple(lugar)
        try:
            ax.imshow(desenho(r, k=2))
        except Exception as erro:
            ax.text(.5, .5, type(erro).__name__, ha="center")
        ax.set_title(titulo); ax.axis("off")
    r["nomes"][NOMES["olho"]] = tuple(olho)
    plt.show()

if caminho and not trabalho["erro"]:
    de_outros_lugares(trabalho)

# A imagem final e a comparação

if caminho:
    for arquivo in (IMAGEM_FINAL, COMPARACAO):
        if pathlib.Path(arquivo).exists():
            display(Image.open(arquivo))

# O que só vocês podem ver
