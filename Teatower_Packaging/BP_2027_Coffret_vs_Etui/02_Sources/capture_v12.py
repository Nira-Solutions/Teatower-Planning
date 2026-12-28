# -*- coding: utf-8 -*-
"""V12 : genere et capture les textures des 2 pistes. Usage : py capture_v12.py [a b]. Le dessous (code-barres) est celui de la V11."""
import os, sys, subprocess, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); D = os.path.join(H, "..", "..", ".."); CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
def cap(a):
    p, r, k, w, h = a; n = os.path.join(B, f"tex12{p}_{r}_{k}")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t: subprocess.run([CH, "--headless=new", f"--user-data-dir={t}", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h+200}", "--virtual-time-budget=6000", f"--screenshot={n}.png", "file:///" + (n + ".html").replace("\\", "/")], check=True, capture_output=True)
    Image.open(n + ".png").convert("RGB").crop((0, 0, w, h)).save(n + ".png")
R = ("279", "735", "631", "880"); PS = sys.argv[1:] or ["a", "b"]
for p in PS:
    subprocess.run([r"C:\Program Files\LibreOffice\program\python.exe", "-X", "utf8", os.path.join(H, "mockup_v9.py"), B, os.path.join(D, "brand", "Teatower_logo_compact.svg"), os.path.join(H, "..", "..", "Coffrets_10_sachets_Top8_GMS", "sources")], check=True, env={**os.environ, "VER": "v12", "PISTE": p, "STYLE": "inspi", "BANDEAU": "clair"})
    for r in R: shutil.copy(os.path.join(B, f"tex11_{r}_bottom.png"), os.path.join(B, f"tex12{p}_{r}_bottom.png"))
    for r, c in (("631", "#0F6B35"), ("735", "#A81405")) if p == "k" else ():      # V13 : dessous aux nouvelles couleurs, code-barres intact
        n = os.path.join(B, f"tex12k_{r}_bottom.png"); i = Image.open(n).convert("RGB"); w, h = i.size; x0, y0, x1, y1 = Image.eval(i.convert("L"), lambda v: 255 if v > 235 else 0).getbbox()
        o = Image.new("RGB", (w, h), c); o.paste(i.crop((x0 + 3, y0 + 3, x1 - 3, y1 - 3)), (x0 + 3, y0 + 3)); o.save(n)
list(ThreadPoolExecutor(5).map(cap, [(p, r, k, w, h) for p in PS for r in R for k, w, h in (("front", 1900, 3160), ("side", 1840, 3160), ("left", 1840, 3160), ("back", 1900, 3160), ("top", 1900, 1840))]))
o = Image.new("RGB", (4 * 480 + 2 * 470, len(PS) * 800), "#888")
for i, p in enumerate(PS):
    x = 0
    for r, k in [(r, "front") for r in R] + [("735", "side"), ("735", "left")]:
        im = Image.open(os.path.join(B, f"tex12{p}_{r}_{k}.png")).resize((470 if k == "front" else 455, 782), Image.LANCZOS); o.paste(im, (x + 5, i * 800 + 8)); x += 480 if k == "front" else 465
o.save(os.path.join(B, "v12_planche.png")); print("ok")
