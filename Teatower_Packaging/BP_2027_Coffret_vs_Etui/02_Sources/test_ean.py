# -*- coding: utf-8 -*-
"""Relit les codes-barres EAN sur les 4 planches a plat V14, les dessous et les vues 3D, et compare a dos_v11.EAN."""
import cv2, glob, numpy as np, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import dos_v11 as D
det = cv2.barcode.BarcodeDetector()
V = os.path.join(H, "..", "00_V14_A_VALIDER"); N = {"279": "Panier_de_grand-maman", "735": "Peche_de_vigne", "631": "The_des_amoureux", "880": "Blue_Earl_Grey"}
F = [(r, f) for r in N for f in (glob.glob(os.path.join(V, "A_plat", f"V14_a_plat_{r}_*.png"))[0], os.path.join(H, "build", f"tex12k_{r}_bottom.png"), os.path.join(V, f"V14_3D_{N[r]}_6_faces.jpg"))]
for r, f in F:
    i = cv2.imdecode(np.fromfile(f, np.uint8), 1); i = i[1650:2550, 1950:2750] if "6_faces" in f else i; lus = set()
    for im in (i, cv2.rotate(i, cv2.ROTATE_90_CLOCKWISE)):
        for k in (1, .6, 1.5):
            t = det.detectAndDecode(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))[0]
            lus |= {t} if isinstance(t, str) else set(t)
    lus.discard(""); print(r, os.path.basename(f), lus, "OK" if lus == {D.EAN[r]} else "ERREUR")
