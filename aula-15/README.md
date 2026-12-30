# Aula 15: Laboratório de texturas

Colar imagens em um cubo, em uma parede e em um piso, com repetição, interpolação e correção de perspectiva. A cena abaixo tem 42 triângulos:

![Um pátio com piso xadrez, parede de tijolos, um cartaz e três caixotes](imagens/patio.png)

O mesmo xadrez em um chão de 60 metros cintila ao longe quando a câmera sobe e desce 2 centímetros:

![Chão xadrez até o horizonte, com o fundo cintilando](imagens/cintila.gif)

| Arquivo | O que é |
|---|---|
| [Caderno da aula](Aula_15_Texturas.ipynb) | Código, exercícios e desafio. Abre no Google Colab |
| [Slides](https://docs.google.com/presentation/d/1FLMk2i_5wz1F8CYruciEQmlQD1f1VTY_ZzZYHuZlmYQ/edit) | Apresentação da aula, no Google Slides |
| [Código em arquivo único](Aula_15_Texturas.py) | Para executar no terminal |
| [Imagens](imagens) | O pátio e a animação do chão |

## Executar no seu computador

```bash
python -m pip install -r requirements.txt
python Aula_15_Texturas.py
```

As figuras abrem em sequência. Feche cada janela para continuar.

Para usar uma foto sua, deixe o arquivo nesta pasta e troque o nome em `ARQUIVO`, na parte 6.1 do caderno.
