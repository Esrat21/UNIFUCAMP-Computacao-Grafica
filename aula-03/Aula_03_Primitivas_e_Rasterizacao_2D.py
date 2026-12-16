from PIL import Image, ImageDraw

# 1. Crie uma tela e o horizonte.
imagem = Image.new("RGB", (640, 420), "#C9F1EB")
desenho = ImageDraw.Draw(imagem)
desenho.rectangle((0, 175, 639, 419), fill="#167F9C")
desenho.rectangle((0, 287, 639, 419), fill="#116582")
desenho.ellipse((480, 41, 552, 113), fill="#FFD77D")
# Ondas: segmentos de reta com comprimentos e posições diferentes.
desenho.line([(35, 222), (112, 222)], fill="#83D5D4", width=4)
desenho.line([(467, 245), (560, 245)], fill="#83D5D4", width=4)
desenho.line([(24, 367), (86, 367)], fill="#4EB7C6", width=4)
desenho.line([(523, 362), (604, 362)], fill="#4EB7C6", width=4)

# 2. Três elipses sobrepostas compõem a ilha.
desenho.ellipse((95, 278, 550, 393), fill="#1698A6")
desenho.ellipse((118, 292, 528, 377), fill="#D19354")
desenho.ellipse((118, 273, 528, 359), fill="#F2CB82")
desenho.arc((139, 279, 505, 345), 15, 160, fill="#FFE5A8", width=4)

# 3. O tronco é um polígono preenchido e levemente curvado.
desenho.ellipse((283, 307, 389, 337), fill="#DBA761")
tronco = [(294, 322), (304, 271), (315, 222), (329, 177),
          (345, 136), (359, 105), (373, 110), (360, 148),
          (346, 191), (334, 237), (324, 282), (322, 322)]
desenho.polygon(tronco, fill="#955E39", outline="#71452F", width=3)
desenho.line([(313, 316), (322, 267), (333, 220), (347, 175),
              (364, 117)], fill="#D8A16B", width=5)
# Pequenos segmentos marcam as fibras do tronco.
for p1, p2 in [((306, 294), (319, 299)), ((313, 262), (326, 267)),
               ((321, 232), (335, 236)), ((331, 202), (345, 207)),
               ((341, 172), (354, 177)), ((353, 144), (365, 149))]:
    desenho.line([p1, p2], fill="#71452F", width=3)

# 4. Folhas largas com pontas e recortes; todos os polígonos saem da copa.
folhas = [
    ([(361,113),(330,92),(296,79),(256,79),(220,93),(194,117),
       (175,148),(201,130),(213,133),(231,115),(246,119),(266,105),
       (284,111),(307,101),(328,111)], "#276F4C", [(360,113),(308,95),(263,92),(220,110),(184,140)]),
    ([(362,111),(343,76),(315,47),(277,29),(242,29),(220,35),
       (255,41),(263,51),(283,54),(292,67),(313,74),(317,89),(343,112)], "#409451",
      [(361,110),(318,64),(277,43),(232,35)]),
    ([(365,111),(361,78),(369,46),(391,23),(423,12),(410,32),
       (415,43),(397,55),(401,67),(386,82),(391,98),(371,119)], "#288452",
      [(366,112),(379,68),(410,22)]),
    ([(370,112),(406,73),(442,54),(480,53),(516,67),(550,98),
       (513,83),(500,88),(476,74),(455,83),(433,80),(416,95),(397,95),(380,119)], "#398F50",
      [(371,113),(427,78),(477,65),(540,92)]),
    ([(369,119),(409,116),(447,129),(480,155),(499,193),(470,169),
       (457,168),(440,150),(426,155),(408,138),(392,142),(372,132)], "#226E4B",
      [(374,123),(420,129),(462,151),(493,185)]),
    ([(356,117),(320,123),(281,142),(258,172),(246,201),(268,180),
       (282,176),(298,158),(311,160),(328,144),(344,145),(363,130)], "#3E9658",
      [(357,123),(315,140),(280,166),(252,194)])
]
for contorno, cor, nervura in folhas:
    desenho.polygon(contorno, fill=cor)
    desenho.line(nervura, fill="#83BE65", width=3)

# 5. Três cocos grandes e arredondados ficam à frente das folhas.
for caixa in [(332, 112, 361, 145), (365, 111, 395, 144), (350, 136, 379, 165)]:
    desenho.ellipse(caixa, fill="#75452E", outline="#4F3027", width=3)
    x0, y0, x1, y1 = caixa
    desenho.ellipse((x0+6, y0+5, x0+15, y0+12), fill="#C18B50")
    desenho.point((x1-7, y1-8), fill="#D6AA71")

imagem.save("ilha.png")
