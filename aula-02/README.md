# Aula 02 · Pixels e imagens em Python

Nesta primeira prática, a turma abre um PNG em Python, lê uma matriz de pixels RGB, altera um ponto e uma região e exporta o resultado.

## Materiais

- [Roteiro para o Notion](roteiro.md)
- [Notebook para Jupyter ou Google Colab](Aula_02_Pixels_em_Python.ipynb)
- [Script Python comentado](Aula_02_Pixels_em_Python.py)
- [PNG original com 48 × 32 pixels](paisagem_original.png)
- [Apresentação em PowerPoint](apresentacao.pptx)
- [Slides da aula e sequência de código](https://docs.google.com/presentation/d/1XAZMn1rIwSt8GxJ-ZBEZhCD7_02_Hz3DVB7rzpd5boU/edit)

![Paisagem original da prática](paisagem_original.png)

## Execute no notebook

Abra o arquivo `.ipynb` e rode as células em ordem. Use o PNG da pasta ou deixe a célula de preparação gerar a mesma paisagem. Se precisar instalar os pacotes no notebook, execute `%pip install numpy pillow matplotlib` em uma célula separada.

## Execute no terminal

No terminal, entre nesta pasta e rode os comandos abaixo.

```bash
python -m pip install -r requirements.txt
python Aula_02_Pixels_em_Python.py
```

O script abre as figuras em sequência. Feche cada janela para continuar. O PNG final é gravado como `paisagem_editada.png` na pasta em que você executou o comando. Se o PNG original não estiver ao lado do script, ele é recriado.

## O que conferir

- O arquivo original tem 48 × 32 pixels, enquanto o array RGB tem formato `(32, 48, 3)`.
- A cor original no pixel `(x=5, y=3)` é `(24, 40, 64)`.
- A prática muda 61 pixels, incluindo um ponto rosa e um bloco turquesa.
- O desafio individual está no notebook.
