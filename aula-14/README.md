# Aula 14: Tonalização constante, Gouraud e Phong

Desenhar a mesma esfera de 84 faces de três jeitos, com a conta da luz feita por face, por vértice ou por pixel, e descobrir quando usar cada um.

![A mesma esfera com tonalização constante, de Gouraud e de Phong](imagens/tres_esferas.png)

Quando a esfera gira, o brilho de Gouraud (à esquerda) pisca. O de Phong fica parado:

![Duas esferas girando, uma com o brilho piscando](imagens/giro.gif)

| Arquivo | O que é |
|---|---|
| [Caderno da aula](Aula_14_Tonalizacao.ipynb) | Código, exercícios e desafio. Abre no Google Colab |
| [Slides](https://docs.google.com/presentation/d/1if8Ks1o9YWPrL5fe1EB0hY3ca6aSnvgcf9mlxYTw8hI/edit) | Apresentação da aula, no Google Slides |
| [Código em arquivo único](Aula_14_Tonalizacao.py) | Para executar no terminal |
| [Imagens](imagens) | As três esferas e a animação |

## Executar no seu computador

```bash
python -m pip install -r requirements.txt
python Aula_14_Tonalizacao.py
```

As figuras abrem em sequência. Feche cada janela para continuar.
