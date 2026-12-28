# -*- coding: utf-8 -*-
"""Planches de test des fonds uniques V12 (apres capture_v12.py c..j et rendus « concurrence »). Rayon = usage interne, ne pas committer."""
import os
from PIL import Image, ImageDraw, ImageFont
from faces_v12 import FONDS
O = "../01_Anciennes_versions/V12/Tests_couleur_de_fond/"; os.makedirs(O, exist_ok=True); F = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 30); L = "acdefghij"; R = ("279", "735", "631", "880")
nom = lambda p: "Une couleur par recette (version retenue)" if p == "a" else FONDS[p][0]
w, h = 210, 349; o = Image.new("RGB", (3*(4*w+40)+20, 3*(h+70)), "#D9D6D2"); d = ImageDraw.Draw(o)
for k, p in enumerate(L):
    x, y = 20+(k%3)*(4*w+40), (k//3)*(h+70); d.text((x, y+16), nom(p), font=F, fill="#1E1A18")
    for j, r in enumerate(R): o.paste(Image.open(f"build/tex12{p}_{r}_front.png").resize((w-2, h), Image.LANCZOS), (x+j*w, y+58))
o.save(O+"Test_9_fonds_faces.png")
W = 1250; ims = []
for p in L:
    i = Image.open(f"build/v12{p}_rendu_concurrence.png").convert("RGB"); i = i.resize((W, round(i.height*W/i.width)), Image.LANCZOS); ims.append(i.crop((0, int(i.height*.39), W, int(i.height*.65))))
q = ims[0].height+46; o = Image.new("RGB", (2*W+20, 5*q), "white"); d = ImageDraw.Draw(o)
for k, (p, i) in enumerate(zip(L, ims)): x, y = (k%2)*(W+20), (k//2)*q; d.text((x+10, y+7), nom(p), font=F, fill="#1E1A18"); o.paste(i, (x, y+46))
o.save(O+"Test_9_fonds_Rayon.jpg", quality=92)
