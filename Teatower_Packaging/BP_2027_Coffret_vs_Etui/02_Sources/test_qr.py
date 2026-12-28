# -*- coding: utf-8 -*-
"""Relit les QR codes sur les faces rendues V14 et compare a qr_urls.json."""
import cv2, json
for r, u in json.load(open("qr_urls.json")).items():
    i = cv2.imread(f"build/tex12k_{r}_left.png"); c = i[2430:2990, 60:620]
    print(r, [cv2.QRCodeDetector().detectAndDecode(cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))[0] == u for k in (1, .6)])
