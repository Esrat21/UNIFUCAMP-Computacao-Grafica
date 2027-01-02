# Aula 17: Oficina do trabalho

Terminar a cena da dupla, trocar o caderno com outra dupla e corrigir o que a revisão apontar.

![Uma cena completa com pátio, foguete, galpão, caixa e antena](imagens/base_de_lancamento.png)

| Arquivo | O que é |
|---|---|
| [Caderno de conferência](Aula_17_Conferencia.ipynb) | Executa o caderno da dupla do zero e diz o que falta. Abre no Google Colab |
| [Slides](https://docs.google.com/presentation/d/1cvOlYi31IYinHsMrEXqADS1bXZnfM1VODUQClq2B1Zg/edit) | Apresentação da aula, no Google Slides |
| [Código em arquivo único](Aula_17_Conferencia.py) | A mesma conferência, para executar no terminal |
| [Defeitos comuns](materiais/defeitos_comuns.md) | Figura, sintoma, causa e conserto |
| [Ficha de revisão](materiais/ficha_de_revisao.md) | O que observar no caderno da outra dupla |
| [Imagens](imagens) | A cena certa e os defeitos |

O caderno da dupla precisa ter `MINHA_CENA`, no formato da Aula 9, e a função `desenhar_minha_cena(cena, largura, altura, k=1, luz=None)`. Os outros nomes estão explicados na conferência, que também permite usar nomes diferentes.

A conferência não vê se um objeto está flutuando ou se a textura saiu virada. Olhe a imagem também.

## Executar no seu computador

Ponha `trabalho.ipynb` nesta pasta, com as imagens que ele abre.

```bash
python -m pip install -r requirements.txt
python Aula_17_Conferencia.py trabalho.ipynb
```

As figuras abrem em sequência. Feche cada janela para continuar.
