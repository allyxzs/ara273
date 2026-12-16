#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (960x540) com PIL.

Reflete a UI real: dashboard índigo escuro, vidro, arcos âmbar do mapa
de conexões e números grandes da demo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from intercambio_cultural import core  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
L, A = 960, 540
FUNDO, VIDRO, BORDA = (16, 13, 43), (34, 28, 80), (110, 96, 220)
TEXTO, SUAVE, AMBAR, INDIGO = (243, 239, 255), (182, 173, 232), (255, 178, 36), (124, 108, 255)
POS = {"Marina": (170, 380), "Yuki": (720, 150), "Sofia": (400, 140), "Diego": (110, 240),
       "Amina": (455, 235), "Lukas": (435, 95), "Priya": (620, 300), "Tomás": (215, 460)}
PAIS = {"Marina": "Brasil", "Yuki": "Japão", "Sofia": "Portugal", "Diego": "México",
        "Amina": "Marrocos", "Lukas": "Alemanha", "Priya": "Índia", "Tomás": "Argentina"}


def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    caminho = "/usr/share/fonts/truetype/dejavu/" + nome
    return ImageFont.truetype(caminho, tamanho) if os.path.exists(caminho) \
        else ImageFont.load_default()


def cena(fase):
    d = core.demo()
    img = Image.new("RGB", (L, A), FUNDO)
    dr = ImageDraw.Draw(img, "RGBA")
    dr.ellipse([560, -260, 1160, 240], fill=(59, 47, 143, 110))
    dr.ellipse([-220, 330, 320, 760], fill=(90, 58, 0, 90))
    dr.text((36, 26), "ARA 273 · Intercâmbio Cultural", font=fonte(30, True), fill=TEXTO)
    dr.text((36, 64), "Conexões entre culturas e países — mapa local", font=fonte(16), fill=SUAVE)
    for i, rotulo in enumerate(("Mapa", "Encontros", "Pessoas")):
        x = 660 + i * 96
        cor = AMBAR if i == 0 else VIDRO
        dr.rounded_rectangle([x, 28, x + 86, 60], 16, fill=cor, outline=BORDA)
        dr.text((x + 43, 44), rotulo, font=fonte(13, i == 0),
                fill=(36, 26, 0) if i == 0 else SUAVE, anchor="mm")
    dr.rounded_rectangle([36, 96, 760, 504], 24, fill=VIDRO + (215,), outline=BORDA, width=2)
    for i, (valor, rotulo) in enumerate(((d["total_pessoas"], "pessoas"),
                                         (d["total_paises"], "países"),
                                         (d["total_conexoes"], "conexões"))):
        x = 66 + i * 150
        dr.text((x, 112), str(valor), font=fonte(42, True),
                fill=(TEXTO, AMBAR, INDIGO)[i])
        dr.text((x + 2, 160), rotulo, font=fonte(14), fill=SUAVE)
    for c in d["conexoes"][:14]:
        a, b = POS[c["de"]], POS[c["para"]]
        pts = []
        for i in range(31):
            t = i / 30
            x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * (a[0] + b[0]) / 2 + t ** 2 * b[0]
            y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * (min(a[1], b[1]) - 55) + t ** 2 * b[1]
            pts.append((x, y))
        for i in range(0, 30, 2):
            if (i // 2 + fase) % 2 == 0:
                dr.line([pts[i], pts[i + 1]], fill=AMBAR + (190,), width=2)
    for nome, (x, y) in POS.items():
        pulso = 3 * math.sin(fase / 2 + x / 90)
        dr.ellipse([x - 17 - pulso, y - 17 - pulso, x + 17 + pulso, y + 17 + pulso],
                   fill=(36, 29, 94), outline=INDIGO, width=2)
        dr.text((x, y + 30), nome, font=fonte(13, True), fill=TEXTO, anchor="mm")
        dr.text((x, y + 46), PAIS[nome], font=fonte(11), fill=SUAVE, anchor="mm")
    dr.rounded_rectangle([784, 96, 924, 504], 24, fill=VIDRO + (215,), outline=BORDA, width=2)
    dr.text((802, 116), "Encontros", font=fonte(18, True), fill=TEXTO)
    y = 152
    for c in d["encontros"][:4]:
        dr.text((802, y), f'{c["de"]} × {c["para"]}', font=fonte(13, True), fill=TEXTO)
        dr.text((802, y + 20), f'{c["encontro_sugerido"]["utc"]} UTC', font=fonte(12), fill=SUAVE)
        dr.text((906, y), str(c["pontos"]), font=fonte(20, True), fill=AMBAR, anchor="ra")
        y += 74
    dr.text((802, 470), "127.0.0.1:2730", font=fonte(12), fill=SUAVE)
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(0).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=150, loop=0)
    print("print.png e demo.gif gerados (960x540, 12 quadros)")


if __name__ == "__main__":
    main()
