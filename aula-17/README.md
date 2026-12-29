# Aula 17: Oficina do trabalho

Terminar a cena da dupla, trocar o caderno com outra dupla e corrigir o que a revisão mostrar.

![Base de lançamento com foguete, galpão, caixa listrada e antena](imagens/base_de_lancamento.png)

Esta é a cena do professor, um exemplo que cumpre todos os requisitos. Use para comparar, não para copiar.

| Arquivo | O que é |
|---|---|
| [Cena do professor](Aula_17_Cena_do_Professor.ipynb) | Um trabalho completo, das malhas à comparação. Abre no Google Colab |
| [Conferência](Aula_17_Conferencia.ipynb) | Executa o caderno da sua dupla do zero e diz o que falta |
| [Defeitos comuns](defeitos_comuns.md) | Figura, sintoma, causa e conserto |
| [Ficha de revisão](ficha_de_revisao.md) | O que observar no caderno da outra dupla |
| [Modelo da página](modelo_pagina.md) | A página que explica as escolhas |
| [Slides](apresentacao.pdf) | Apresentação da aula, em PDF |
| [Cena do professor em arquivo único](Aula_17_Cena_do_Professor.py) | Para executar no terminal |
| [Conferência em arquivo único](Aula_17_Conferencia.py) | Para executar no terminal |

## Conferir o trabalho da dupla

No Colab ou no Jupyter, ponha `trabalho.ipynb` na mesma pasta da conferência, troque o nome na primeira célula e execute tudo. No terminal:

```bash
python -m pip install -r requirements.txt
python Aula_17_Conferencia.py trabalho.ipynb
```

O caderno da dupla precisa ter `MINHA_CENA`, no formato da Aula 9, e a função `desenhar_minha_cena(cena, largura, altura, k=1, luz=None)`. Os outros nomes estão explicados na conferência, que também permite usar nomes diferentes.

A conferência não vê se um objeto está flutuando ou se a textura saiu virada. Olhe a imagem também.
