# -*- coding: utf-8 -*-
"""V13 = V12 piste k. Ordre : capture_v12.py k ; build_rendu_v12.sh <blender> k (MODES ci-dessous) ; livrer_v13.py ; comparatif_v13.py."""
import os
from PIL import Image
O = "../00_V13_A_VALIDER/"; os.makedirs(O, exist_ok=True)
for m, t in (("scene", "4_boites"), ("display", "display_x8"), ("faces_279", "Panier_de_grand-maman_toutes_faces"), ("faces_735", "Peche_de_vigne_toutes_faces"), ("faces_631", "The_des_amoureux_toutes_faces"), ("faces_880", "Blue_Earl_Grey_toutes_faces")):
    Image.open(f"build/v12k_rendu_{m}.png").convert("RGB").save(f"{O}V13_3D_{t}.jpg", quality=94)
o = Image.new("RGB", (4 * 960, 1590), "#FFFFFF")
for i, r in enumerate(("279", "735", "631", "880")): o.paste(Image.open(f"build/tex12k_{r}_front.png").resize((950, 1580), Image.LANCZOS), (i * 960 + 5, 5))
o.save(O + "V13_faces_avant.png")
o = Image.new("RGB", (4 * 930, 1590), "#FFFFFF")
for i, r in enumerate(("279", "735", "631", "880")): o.paste(Image.open(f"build/tex12k_{r}_left.png").resize((920, 1580), Image.LANCZOS), (i * 930 + 5, 5))
o.save(O + "V13_cotes_anglais_QR.png")
