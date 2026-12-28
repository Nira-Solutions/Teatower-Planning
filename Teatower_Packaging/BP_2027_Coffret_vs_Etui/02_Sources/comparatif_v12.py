# -*- coding: utf-8 -*-
"""Comparatif V11 / V12 A / V12 B dans le rayon : vue nette et vue floutee (lecture a 2-3 m). Usage interne (marques concurrentes) : ne pas committer les images."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); OUT = os.path.join(H, "..", "01_Anciennes_versions/V12")
F = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 34); W = 1500; os.makedirs(OUT, exist_ok=True)
src = (("V11 / V9 (actuelle)", os.path.join(H, "..", "01_Anciennes_versions", "V9", "V9_Rayon_avec_concurrents.png")), ("V12 A : une couleur par recette", f"{B}/v12a_rendu_concurrence.png"), ("V12 B : fond blanc unique", f"{B}/v12b_rendu_concurrence.png"))
for flou in (0, 1):
    im = []
    for t, p in src:
        i = Image.open(p).convert("RGB"); i = i.resize((W, round(i.height * W / i.width)), Image.LANCZOS); h = i.height; i = i.crop((0, int(h*.38), W, int(h*.66)))
        if flou: i = i.filter(ImageFilter.GaussianBlur(7))
        im.append((t, i))
    h = im[0][1].height + 56; o = Image.new("RGB", (W, 3 * h), "white"); d = ImageDraw.Draw(o)
    for k, (t, i) in enumerate(im): d.text((14, k*h + 10), t, font=F, fill="#1E1A18"); o.paste(i, (0, k*h + 56))
    o.save(os.path.join(OUT, "V12_Rayon_vue_floutee_2-3m.jpg" if flou else "V12_Rayon_comparatif.jpg"), quality=92)
