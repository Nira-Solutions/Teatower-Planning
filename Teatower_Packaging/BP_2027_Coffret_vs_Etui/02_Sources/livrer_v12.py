# -*- coding: utf-8 -*-
"""Copie les rendus V12 dans 01_Anciennes_versions/V12."""
from PIL import Image
O="../01_Anciennes_versions/V12/"
for p,n in (("a","A_une_couleur_par_recette"),("b","B_fond_blanc_unique")):
    for m,t in (("scene","4_boites"),("faces_735","Peche_de_vigne_toutes_faces"),("faces_279","Panier_de_grand-maman_toutes_faces")):
        Image.open(f"build/v12{p}_rendu_{m}.png").convert("RGB").save(f"{O}V12_{n}_{t}.jpg",quality=94)
i=Image.open("build/v12_planche.png")
for k,n in enumerate("AB"): i.crop((0,800*k,2860,800*k+800)).save(f"{O}V12_{n}_faces_a_plat.png")
