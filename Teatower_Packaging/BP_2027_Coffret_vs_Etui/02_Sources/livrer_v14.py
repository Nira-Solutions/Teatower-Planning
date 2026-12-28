# -*- coding: utf-8 -*-
"""V14 = V12 piste k. Ordre : capture_v12.py k ; build_rendu_v12.sh <blender> k (MODES ci-dessous) ; livrer_v14.py ; comparatif_v14.py."""
import os
from PIL import Image
O = "../00_V14_A_VALIDER/"; os.makedirs(O, exist_ok=True)
for m, t in (("scene", "4_boites"), ("display", "display_x8"), ("dos", "Dos_5_langues"), ("concurrence", "Rayon_avec_concurrents"), ("biais", "Rayon_vue_client"), ("rayon", "Rayon_Teatower_seul"), ("six_279", "Panier_de_grand-maman_6_faces"), ("six_735", "Peche_de_vigne_6_faces"), ("six_631", "The_des_amoureux_6_faces"), ("six_880", "Blue_Earl_Grey_6_faces")):
    Image.open(f"build/v12k_rendu_{m}.png").convert("RGB").save(f"{O}V14_3D_{t}.jpg", quality=94)
o = Image.new("RGB", (4 * 960, 1590), "#FFFFFF")
for i, r in enumerate(("279", "735", "631", "880")): o.paste(Image.open(f"build/tex12k_{r}_front.png").resize((950, 1580), Image.LANCZOS), (i * 960 + 5, 5))
o.save(O + "V14_faces_avant.png")
o = Image.new("RGB", (4 * 930, 1590), "#FFFFFF")
for i, r in enumerate(("279", "735", "631", "880")): o.paste(Image.open(f"build/tex12k_{r}_left.png").resize((920, 1580), Image.LANCZOS), (i * 930 + 5, 5))
o.save(O + "V14_cotes_anglais_QR.png")
o = Image.new("RGB", (4 * 1530, 2510), "#FFFFFF")
for i, r in enumerate(("279", "735", "631", "880")): o.paste(Image.open(f"build/tex12k_{r}_back.png").convert("RGB").resize((1500, 2495), Image.LANCZOS), (i * 1530 + 15, 8))
o.save(O + "V14_dos_5_langues.png")
