# -*- coding: utf-8 -*-
"""PDF 1:1 des 4 boites x20 a plat + planche PNG (silhouette decoupee)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); O = os.path.join(H, "Boite_x20_semi_auto"); CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
N = {"279": "Panier_de_grand-maman", "735": "Peche_de_vigne_BIO", "631": "The_des_amoureux", "880": "Blue_Earl_Grey_BIO"}; W, Hh = 1990, 1081
def ch(*a): subprocess.run([CH, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=5000", *a], check=True, stderr=subprocess.DEVNULL)
url = lambda n: "file:///" + os.path.join(B, n).replace("\\", "/")
P = Image.new("RGB", (2*W + 300, 2*Hh + 420), "#F7F3EF"); d = ImageDraw.Draw(P); f = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 44)
for i, (r, n) in enumerate(N.items()):
    ch("--no-pdf-header-footer", f"--print-to-pdf={os.path.join(H, '..', '01_Anciennes_versions', 'V9', 'PDF_imprimeur', f'V9_Boite_x20_{r}_{n}_a_plat.pdf')}", url(f"v9plat_{r}.html"))
    ch(f"--window-size={W},{Hh+120}", f"--screenshot={os.path.join(B, f'v9plat_{r}.png')}", url(f"v9plat_{r}.html")); im = Image.open(os.path.join(B, f"v9plat_{r}.png")).convert("RGB").crop((0, 0, W, Hh))
    # silhouette : on inonde l'exterieur jusqu'au trait de coupe
    m = Image.new("L", (W, Hh), 0); import json, re
    g = json.load(open(os.path.join(O, "gabarit_x20.json"))); k = W/526.4; q = ImageDraw.Draw(m)
    for a in re.findall(r"M([-\d.]+),([-\d.]+) ([LC])([^M]*)", g["cut"] + g["crease"]):
        z = [tuple(map(float, c.split(","))) for c in a[3].split()]; s = (float(a[0]), float(a[1]))
        if a[2] == "C": pts = [s] + [tuple((1-t)**3*s[j]+3*(1-t)**2*t*z[0][j]+3*(1-t)*t*t*z[1][j]+t**3*z[2][j] for j in (0, 1)) for t in (x/12 for x in range(1, 13))]
        else: pts = [s, z[0]]
        q.line([((x-4)*k, (y-253)*k) for x, y in pts], fill=128, width=5)
    ImageDraw.floodfill(m, (1, 1), 255); ImageDraw.floodfill(m, (W-2, 2), 255); m = m.point(lambda v: 0 if v == 255 else 255).filter(ImageFilter.GaussianBlur(.8))
    x, y = 100 + (i % 2)*(W+100), 130 + (i//2)*(Hh+150); sh = Image.new("L", (W, Hh), 0); sh.paste(m); sh = sh.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v*.22)); P.paste("#5A4036", (x+8, y+14), sh); P.paste(im, (x, y), m)
    d.text((x+60, y+40), n.replace("_", " ").replace("Peche", "Pêche").replace("The des", "Thé des"), font=f, fill="#3A2A22")
P.save(os.path.join(H, "..", "01_Anciennes_versions", "V9", "V9_Boites_x20_a_plat.png"), optimize=True); print(P.size)
