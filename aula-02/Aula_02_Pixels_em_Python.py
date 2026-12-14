"""Aula 02 · Pixels e imagens em Python.

Execute com Python 3 após instalar NumPy, Pillow e Matplotlib.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

# O PNG do material pode ficar no diretório do notebook.
BASE = Path(__file__).resolve().parent / "paisagem_original.png"
SAIDA = Path("paisagem_editada.png")

# O original é procurado na pasta do script e a saída fica na pasta atual.
def main():
    """Execute a prática completa da leitura à gravação."""

    # 1. Use o PNG ou gere a imagem se ele estiver ausente
    # Se o PNG não estiver junto do código, recrie a mesma imagem.
    if not BASE.exists():
        paisagem = Image.new("RGB", (48, 32), (24, 40, 64))
        desenho = ImageDraw.Draw(paisagem)
        desenho.ellipse((34, 2, 44, 12), fill=(255, 195, 108))
        desenho.polygon([(0, 24), (11, 11), (24, 24),
                         (34, 13), (47, 22), (47, 31), (0, 31)],
                        fill=(56, 79, 114))
        desenho.polygon([(0, 26), (13, 18), (24, 24),
                         (33, 19), (47, 25), (47, 31), (0, 31)],
                        fill=(43, 106, 105))
        desenho.rectangle((0, 27, 47, 31), fill=(29, 62, 76))
        desenho.line([(24, 31), (31, 27), (38, 26)],
                     fill=(242, 164, 94), width=2)
        paisagem.save(BASE)

    # 2. Crie a primeira matriz
    # Linhas da imagem de 5 por 3 pixels.
    cinza = np.array([
        [0, 64, 128, 192, 255],
        [255, 192, 128, 64, 0],
        [0, 128, 255, 128, 0],
    ], dtype=np.uint8)

    # Linha 1, coluna 3. Resultado: 64.
    print(cinza[1, 3])

    fig, ax = plt.subplots(figsize=(5, 3))
    ax.imshow(cinza, cmap="gray", vmin=0, vmax=255,
              origin="upper", interpolation="nearest")
    ax.set_xticks(range(5))
    ax.set_yticks(range(3))
    ax.set(xlabel="x (coluna)", ylabel="y (linha)")
    plt.show()

    # 3. Abra o PNG como array RGB
    # Pillow lê o PNG. NumPy guarda os pixels.
    with Image.open(BASE) as arquivo:
        original = arquivo.convert("RGB")
        img = np.array(original)

    print(original.size)  # (48, 32)
    print(img.shape)      # (32, 48, 3)
    print(img[3, 5])      # [24 40 64]

    # 4. Examine os canais
    fig, eixos = plt.subplots(2, 2)
    campos = [img, *[img[:, :, c]
                    for c in range(3)]]
    nomes = ["RGB", "R", "G", "B"]
    for ax, canal, nome in zip(
        eixos.flat, campos, nomes
    ):
        ax.imshow(canal, cmap="gray",
                  vmin=0, vmax=255,
                  interpolation="nearest")
        ax.set_title(nome)
        ax.axis("off")
    fig.tight_layout()
    plt.show()

    # 5. Edite um pixel e uma região
    # Faça uma cópia para comparar com o original.
    editada = img.copy()

    # Ponto (x=5, y=3): use [linha, coluna].
    editada[3, 5] = (255, 80, 130)

    # Linhas 4 a 9 e colunas 6 a 15.
    editada[4:10, 6:16] = (86, 221, 201)

    # 6. Compare antes e depois
    fig, eixos = plt.subplots(1, 2)
    eixos[0].imshow(img,
                   interpolation="nearest")
    eixos[0].set_title("Original")
    eixos[1].imshow(editada,
                   interpolation="nearest")
    eixos[1].set_title("Editada")
    for ax in eixos:
        ax.axis("off")
    plt.show()

    # 7. Grave e confira o resultado
    # Exporte o array, não o gráfico.
    Image.fromarray(editada).save(SAIDA)

    with Image.open(SAIDA) as arquivo:
        reaberta = np.array(arquivo)

    assert np.array_equal(reaberta, editada)
    mudou = np.any(img != reaberta, axis=2)
    print(np.count_nonzero(mudou))  # 61


if __name__ == "__main__":
    main()
