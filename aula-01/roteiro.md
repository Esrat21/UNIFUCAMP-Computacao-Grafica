# Aula 01: Introdução à Computação Gráfica

## Objetivos da aula

- Compreender o conceito de Computação Gráfica e suas aplicações.
- Diferenciar as principais áreas relacionadas à computação visual.
- Entender como imagens, cores e objetos são representados digitalmente.
- Conhecer os fundamentos do processamento gráfico e da renderização.

## 1. O que é Computação Gráfica?

Computação Gráfica é a área da Ciência da Computação que estuda métodos e técnicas para criação, representação, manipulação e visualização de informações gráficas por meio de computadores.

Uma imagem digital pode ser produzida a partir de modelos matemáticos, dados, objetos geométricos e informações sobre materiais e iluminação.

### No quadro

Dados e modelos → Processamento gráfico → Imagem

### Explicação

Quando movimentamos um personagem em um jogo, o computador não precisa possuir uma fotografia pronta para cada posição possível. Ele mantém uma representação do personagem e calcula como ele deve aparecer de acordo com sua posição, a câmera e a iluminação.

**Pergunta para a turma:** como um computador consegue representar um ambiente tridimensional em uma tela plana?

## 2. História e evolução

| Período | Desenvolvimento |
|---|---|
| Décadas de 1950 e 1960 | Primeiros sistemas gráficos interativos e desenho assistido por computador |
| 1963 | Sketchpad, de Ivan Sutherland, marco da interação gráfica |
| Década de 1970 | Desenvolvimento de algoritmos de representação e iluminação de superfícies |
| Década de 1980 | Popularização das interfaces gráficas e dos computadores pessoais |
| Década de 1990 | Expansão dos jogos tridimensionais e da aceleração gráfica |
| Décadas de 2000 e 2010 | GPUs programáveis, gráficos de alta definição e renderização avançada |
| Década de 2020 | Expansão do ray tracing em tempo real, reconstrução de imagens por IA e ambientes imersivos |

### Explicação

A evolução da Computação Gráfica está associada tanto ao desenvolvimento de algoritmos quanto ao aumento da capacidade de processamento. Técnicas que antes exigiam horas de processamento podem, em determinadas condições, ser executadas em tempo real.

## 3. Aplicações

| Área | Aplicação |
|---|---|
| Jogos digitais | Personagens, ambientes, iluminação e efeitos visuais |
| Cinema | Animações, efeitos especiais e cenários digitais |
| Engenharia | Projetos CAD e visualização de estruturas |
| Arquitetura | Modelagem e apresentação de edificações |
| Medicina | Visualização tridimensional de estruturas anatômicas |
| Ciência | Visualização de simulações e dados complexos |
| Interfaces | Janelas, ícones, elementos gráficos e animações |
| Realidade virtual e aumentada | Ambientes imersivos e sobreposição de objetos digitais |

**Discussão:** quais dessas aplicações os alunos utilizam diariamente sem perceber?

## 4. Áreas relacionadas

| Área | Objetivo principal | Exemplo |
|---|---|---|
| Computação Gráfica | Gerar imagens a partir de modelos e dados | Renderizar um carro em um jogo |
| Processamento de Imagens | Transformar ou melhorar imagens existentes | Ajustar o contraste de uma fotografia |
| Visão Computacional | Extrair informações de imagens | Detectar um carro em uma fotografia |

### No quadro

Computação Gráfica: modelos → imagens

Processamento de Imagens: imagens → imagens

Visão Computacional: imagens → informações

### Explicação

Essa classificação é uma simplificação didática. As áreas podem trabalhar conjuntamente. Um sistema de realidade aumentada, por exemplo, pode utilizar visão computacional para reconhecer o ambiente e Computação Gráfica para inserir objetos virtuais nele.

## 5. Representação de imagens

### Imagens matriciais (raster)

São representadas por uma grade de elementos chamados pixels. Cada elemento armazena informações sobre a cor ou intensidade luminosa de uma região da imagem.

Formatos comuns: PNG, JPEG e BMP.

### Imagens vetoriais

São representadas por descrições matemáticas de objetos geométricos, como segmentos de reta, curvas e polígonos.

Formato comum: SVG.

| Característica | Matricial | Vetorial |
|---|---|---|
| Representação | Grade de pixels | Descrições geométricas |
| Ampliação | Pode evidenciar pixels ou perder nitidez | A geometria pode ser recalculada na nova escala |
| Aplicação | Fotografias e texturas | Logotipos, diagramas e ilustrações |

### Explicação

Uma circunferência vetorial pode ser descrita por seu centro e raio. Uma circunferência matricial é armazenada por meio dos pixels que a compõem. Para exibir uma imagem vetorial em uma tela convencional, sua geometria normalmente precisa ser convertida em pixels.

## 6. Pixels e resolução

Pixel é um elemento de uma imagem digital matricial. Uma imagem pode ser representada por uma matriz, em que cada posição contém informações de intensidade ou cor.

### No quadro

Exemplo de uma imagem em escala de cinza com três linhas e três colunas:

$$
I = \begin{bmatrix}0 & 128 & 255 \\ 255 & 0 & 128 \\ 128 & 255 & 0\end{bmatrix}
$$

Considerando uma representação de 8 bits por pixel, 0 representa preto, 255 representa branco e os valores intermediários representam tons de cinza.

### Resolução

A resolução espacial de uma imagem digital pode ser expressa por sua largura e altura em pixels.

$$
N = L \cdot A
$$

| Resolução | Dimensões | Total de pixels |
|---|---|---:|
| HD | 1280 × 720 | 921.600 |
| Full HD | 1920 × 1080 | 2.073.600 |
| QHD | 2560 × 1440 | 3.686.400 |
| 4K UHD | 3840 × 2160 | 8.294.400 |

### Resolução, densidade e qualidade

Resolução indica as dimensões da imagem. Densidade de pixels, frequentemente expressa em PPI, relaciona a quantidade de pixels ao tamanho físico da tela. Qualidade visual também depende de fatores como compressão, contraste, nitidez e fidelidade das cores.

**Pergunta:** uma televisão 4K possui quantos pixels em relação a uma televisão Full HD? Quatro vezes mais, considerando as dimensões UHD apresentadas.

## 7. Representação de cores

### RGB

RGB é um modelo aditivo baseado em três componentes: vermelho (Red), verde (Green) e azul (Blue). É amplamente utilizado em dispositivos que emitem luz.

Em uma representação usual de 8 bits por canal, cada componente varia de 0 a 255.

| Cor | R | G | B |
|---|---:|---:|---:|
| Preto | 0 | 0 | 0 |
| Branco | 255 | 255 | 255 |
| Vermelho | 255 | 0 | 0 |
| Verde | 0 | 255 | 0 |
| Azul | 0 | 0 | 255 |
| Amarelo | 255 | 255 | 0 |
| Ciano | 0 | 255 | 255 |
| Magenta | 255 | 0 | 255 |

### Profundidade de cor

A quantidade de bits determina quantos valores podem ser codificados.

$$
C = 2^b
$$

Uma imagem RGB com 8 bits por canal utiliza 24 bits por pixel e permite 16.777.216 combinações de valores RGB.

### RGBA

Acrescenta um canal alfa, utilizado para representar opacidade. Em uma representação usual de 8 bits, alfa igual a 0 representa transparência total e 255 representa opacidade total.

### CMYK

Modelo subtrativo utilizado principalmente na impressão, baseado em ciano, magenta, amarelo e preto. Diferentemente do RGB, está relacionado à absorção de luz por pigmentos e tintas.

### Explicação

A quantidade de combinações digitais não garante que todas as cores sejam reproduzidas fielmente por qualquer dispositivo. Isso depende também do espaço de cores e das características do equipamento.

## 8. Sistemas de coordenadas

### Espaço bidimensional

Um ponto é representado por duas coordenadas.

$$
P = (x,y)
$$

No plano cartesiano usual, x cresce para a direita e y cresce para cima.

Em muitas representações de imagens digitais, a origem fica no canto superior esquerdo, x cresce para a direita e y cresce para baixo. Uma matriz costuma ser indexada pela ordem linha, coluna, correspondente a y, x.

### Espaço tridimensional

Um ponto é representado por três coordenadas.

$$
P = (x,y,z)
$$

A terceira coordenada permite representar posições no espaço tridimensional. A interpretação dos eixos depende da convenção adotada pelo sistema gráfico.

### No quadro

Desenhar um plano cartesiano, uma grade de pixels com origem no canto superior esquerdo e três eixos representando o espaço tridimensional.

## 9. Primitivas gráficas

Primitivas gráficas são elementos básicos utilizados na descrição de objetos.

- Ponto: representa uma posição.
- Segmento de reta: definido por dois pontos extremos.
- Curva: representa uma trajetória que pode ser descrita matematicamente.
- Polígono: figura delimitada por segmentos de reta.
- Triângulo: primitiva amplamente utilizada na representação de superfícies tridimensionais.

### Explicação

Modelos tridimensionais frequentemente são representados por malhas de vértices, arestas e faces. Uma superfície aparentemente curva pode ser aproximada por numerosos triângulos.

## 10. Transformações geométricas

Transformações geométricas alteram a posição, orientação ou dimensão de objetos.

| Transformação | Efeito |
|---|---|
| Translação | Desloca o objeto |
| Rotação | Altera sua orientação em relação a um centro ou eixo |
| Escala | Altera suas dimensões |

### Explicação

Em um jogo, caminhar envolve alterações de posição, virar envolve alterações de orientação e aumentar o tamanho de um objeto envolve escala. As operações serão estudadas matematicamente nas aulas seguintes.

## 11. Pipeline gráfico

Pipeline gráfico é a sequência de etapas que transforma uma descrição de objetos em uma imagem.

### No quadro

Modelo geométrico → Transformações → Projeção → Rasterização → Processamento dos fragmentos → Imagem

| Etapa | Finalidade |
|---|---|
| Modelagem | Descrever a geometria dos objetos |
| Transformações | Posicionar os objetos e relacioná-los à câmera |
| Projeção | Mapear a geometria para uma representação de visualização |
| Rasterização | Determinar os fragmentos cobertos pelas primitivas |
| Processamento dos fragmentos | Calcular informações como cor e profundidade |
| Composição final | Produzir a imagem que será exibida |

### Explicação

Esse é um modelo simplificado de um pipeline baseado em rasterização. Implementações reais possuem outras etapas, como recorte, testes de profundidade e composição. Outros métodos de renderização podem seguir processos diferentes.

## 12. Hardware gráfico

### CPU

Unidade central de processamento. Executa instruções de propósito geral e pode realizar cálculos gráficos, além de coordenar diversas tarefas de uma aplicação.

### GPU

Unidade de processamento gráfico. Sua arquitetura favorece a execução paralela de numerosas operações, característica útil para cálculos envolvendo vértices, pixels e outros dados gráficos.

### Memória gráfica

Armazena dados utilizados no processamento, como texturas, modelos e buffers de imagem. GPUs dedicadas frequentemente possuem VRAM própria; GPUs integradas podem compartilhar a memória principal.

### Taxa de atualização e FPS

A taxa de atualização, medida em hertz (Hz), indica quantas vezes por segundo a tela pode atualizar sua exibição. FPS indica quantos quadros por segundo a aplicação produz. São grandezas relacionadas, mas não equivalentes.

**Discussão:** por que aumentar a resolução de um jogo pode reduzir seu FPS?

## 13. Renderização

Renderização é o processo de produzir uma imagem a partir de uma descrição gráfica, considerando elementos como geometria, materiais, câmera e iluminação.

### Rasterização

Converte primitivas geométricas em fragmentos associados às posições da imagem. É amplamente utilizada em aplicações interativas e jogos.

### Ray tracing

Utiliza raios para calcular interações com a geometria e, conforme o algoritmo, efeitos como sombras, reflexos e refrações. Pode produzir imagens fisicamente mais plausíveis, mas seu custo depende da complexidade e das técnicas empregadas.

| Aspecto | Rasterização | Ray tracing |
|---|---|---|
| Princípio | Cobertura de primitivas na imagem | Interseção de raios com a geometria |
| Uso | Gráficos interativos e renderização em tempo real | Efeitos de iluminação, reflexos e renderização realista |
| Custo | Geralmente eficiente para gráficos interativos | Pode exigir maior capacidade computacional |

As duas técnicas podem ser combinadas em um mesmo sistema gráfico.

## 14. Discussão e revisão

1. O que é Computação Gráfica?
2. Qual é a diferença entre Computação Gráfica e visão computacional?
3. Como uma imagem matricial é representada?
4. Por que uma imagem vetorial pode ser ampliada sem a mesma perda de nitidez de uma imagem matricial?
5. Qual é a diferença entre resolução e densidade de pixels?
6. Como o modelo RGB representa as cores?
7. Qual é a finalidade do canal alfa?
8. Qual é a diferença entre um sistema de coordenadas bidimensional e um tridimensional?
9. Por que os triângulos são importantes na representação de objetos tridimensionais?
10. Qual é a diferença entre translação, rotação e escala?
11. Qual é a função da GPU no processamento gráfico?
12. O que é renderização e como rasterização e ray tracing se diferenciam?

As questões podem ser discutidas oralmente, utilizando os conceitos apresentados durante a aula.

## Encerramento

A Computação Gráfica utiliza conceitos matemáticos, estruturas de dados, algoritmos e hardware para representar e gerar imagens. A compreensão desses fundamentos será necessária para implementar técnicas gráficas nas próximas aulas.

Na próxima aula, a proposta é iniciar a representação computacional de imagens utilizando Python, retomando os conceitos de matrizes, pixels, coordenadas e cores.

## Referências complementares

- FOLEY, J. D. et al. Computer Graphics: Principles and Practice. 3. ed. Addison-Wesley, 2013.
- HEARN, D.; BAKER, M. P.; CARITHERS, W. Computer Graphics with OpenGL. 4. ed. Pearson, 2011.
- GONZALEZ, R. C.; WOODS, R. E. Digital Image Processing. 4. ed. Pearson, 2018.
