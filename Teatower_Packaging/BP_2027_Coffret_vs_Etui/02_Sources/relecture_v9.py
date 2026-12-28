# -*- coding: utf-8 -*-
"""Document de relecture V9 : 1 page par recette (face, cote, dos a l'endroit) + planche des 4 dos."""
import os
from PIL import Image, ImageDraw, ImageFont; Image.init()
H = os.path.dirname(os.path.abspath(__file__)); F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", s)
N = {"279": "Panier de grand-maman", "735": "Pêche de vigne BIO", "631": "Thé des amoureux", "880": "Blue Earl Grey BIO"}
I = lambda r, k: Image.open(f"{H}/build/tex9_{r}_{k}.png").convert("RGB"); pages = []
for r, n in N.items():
    p = Image.new("RGB", (5960, 3560), "#F7F3EF"); d = ImageDraw.Draw(p); d.text((80, 70), f"{n} (I0{r}) : face, côté, dos", font=F(90), fill="#3A2A22"); d.text((3990, 85), "En jaune : à recevoir avant l'impression", font=F(66), fill="#3A2A22")
    x = 80
    for k in ("front", "side", "back"): i = I(r, k); p.paste(i, (x, 280)); x += i.width + 70
    pages.append(p)
pages[0].save(f"{H}/../01_Anciennes_versions/V9/V9_Relecture_4_boites.pdf", save_all=True, append_images=pages[1:], resolution=360, quality=92)
o = Image.new("RGB", (4*1330 + 5*60, 2212 + 120), "#F7F3EF")
for j, r in enumerate(N): o.paste(I(r, "back").resize((1330, 2212), Image.LANCZOS), (60 + j*1390, 60))
o.save(f"{H}/../01_Anciennes_versions/V9/V9_Dos_4_boites.png", optimize=True)
