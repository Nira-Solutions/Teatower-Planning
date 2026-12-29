# -*- coding: utf-8 -*-
"""Relit les codes-barres EAN sur les 4 planches a plat V14 et compare a dos_v11.EAN."""
import cv2, glob, numpy as np, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import dos_v11 as D
det = cv2.barcode.BarcodeDetector()
for f in sorted(glob.glob(os.path.join(H, "..", "00_V14_A_VALIDER", "A_plat", "V14_a_plat_*.png"))):
    r = os.path.basename(f).split("_")[3]; i = cv2.imdecode(np.fromfile(f, np.uint8), 1); lus = set()
    for im in (i, cv2.rotate(i, cv2.ROTATE_90_CLOCKWISE)):
        for k in (1, .6):
            t = det.detectAndDecode(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))[0]
            lus |= {t} if isinstance(t, str) else set(t)
    lus.discard(""); print(r, lus, "OK" if lus == {D.EAN[r]} else "ERREUR")
