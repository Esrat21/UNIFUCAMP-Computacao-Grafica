# Aula 16: Serrilhado e anti-serrilhado

Descobrir por que bordas retas viram degraus e por que um piso xadrez inventa curvas ao longe, e corrigir os dois calculando mais amostras por pixel.

![A praça sem e com anti-serrilhado, com um recorte ampliado de cada uma](imagens/comparacao.png)

À esquerda, uma amostra por pixel. À direita, dezesseis amostras e a média.

| Arquivo | O que é |
|---|---|
| [Caderno da aula](Aula_16_Serrilhado_e_Anti_Serrilhado.ipynb) | Código, exercícios e desafio. Abre no Google Colab |
| [Slides](https://docs.google.com/presentation/d/1V2PS4-fzr34DtkF70zF4UCMxJnlXo5zErEfGdRHOW4E/edit) | Apresentação da aula, no Google Slides |
| [Código em arquivo único](Aula_16_Serrilhado_e_Anti_Serrilhado.py) | Para executar no terminal |
| [Imagens](imagens) | A comparação sem e com anti-serrilhado |

A função `lado_a_lado`, da última parte, monta a comparação que o trabalho pede.

## Executar no seu computador

```bash
python -m pip install -r requirements.txt
python Aula_16_Serrilhado_e_Anti_Serrilhado.py
```

As figuras abrem em sequência. Feche cada janela para continuar. O programa grava `comparacao.png` na pasta em que for executado.
