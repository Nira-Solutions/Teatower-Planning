# -*- coding: utf-8 -*-
"""Textures V11 des 6 faces (face, cote, dos 5 langues, dessus, dessous code-barres, cote uni) -> build/tex11_<ref>_*.png. Lance par build_rendu_v11.sh."""
import os, re, subprocess, tempfile, pymupdf
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
X0, Y0, K = 4, 253, 72/25.4
def cap(a):
    r, k, w, h = a; o = os.path.join(B, f"tex11_{r}_{k}.png")
    subprocess.run([CH, "--headless=new", f"--user-data-dir={tempfile.mkdtemp()}", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h+200}", "--virtual-time-budget=6000", f"--screenshot={o}", "file:///" + os.path.join(B, f"tex11_{r}_{k}.html").replace("\\", "/")], check=True, capture_output=True)
    im = Image.open(o).convert("RGB").crop((0, 0, w, h)); im.save(o); return r, k, im.size
R = ("279", "735", "631", "880")
print(list(ThreadPoolExecutor(4).map(cap, [(r, k, w, h) for r in R for k, w, h in (("front", 1900, 3160), ("side", 1840, 3160), ("back", 1900, 3160), ("top", 1900, 1840))])))
for r in R:
    p = pymupdf.open(os.path.join(B, f"v11art_{r}.pdf"))[0]; s = p.rect.width/(526.4)
    c = pymupdf.Rect((433.2-X0)*s, (380.2-Y0)*s, (524.4-X0)*s, (474.4-Y0)*s); pm = p.get_pixmap(matrix=pymupdf.Matrix(6, 6), clip=c)
    im = Image.frombytes("RGB", (pm.width, pm.height), pm.samples).rotate(-90, expand=True); im.save(os.path.join(B, f"tex11_{r}_bottom.png"))
    f = Image.open(os.path.join(B, f"tex11_{r}_side.png")); g = Image.new("RGB", (184, 316), f.getpixel((1800, 3000))); g.paste(f.getpixel((12, 12)), (0, 0, 184, 75)); g.save(os.path.join(B, f"tex11_{r}_left.png"))
    print(r, im.size, f.getpixel((1800, 3000)), f.getpixel((12, 12)))
