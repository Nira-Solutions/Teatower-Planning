# -*- coding: utf-8 -*-
"""Gabarit x20 = gabarit Boxmaker x25 (outil 169899, 95 x 92 x 197 mm) raccourci a 158 mm. On retire 39 mm par long panneau, en deux bandes de 19,5 mm
ou seuls passent des traits horizontaux : encoche, languette, fond automatique, predecoupe et rabats restent identiques."""
import json, os, pymupdf
H = os.path.dirname(os.path.abspath(__file__)); mm = 25.4/72; Z = [(50, 69.5), (145, 164.5), (340, 359.5), (435, 454.5)]
p = pymupdf.open(os.path.join(H, "..", "..", "..", "188887_1782024_FRUITS_Vlakkartonnen_gestanste_doos_Lowres_V5.pdf"))[0]
fx = lambda x: x - sum(min(max(x - a, 0), b - a) for a, b in Z); P = lambda q: f"{fx(q.x*mm):.3f},{q.y*mm:.3f}"; out = {"cut": "", "crease": ""}
for d in p.get_drawings():
    if d["type"] == "s" and d.get("layer") in ("Cut", "Crease"):
        for it in d["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                assert abs(a.y - b.y)*mm < .01 or not any(min(a.x, b.x)*mm < z1 and max(a.x, b.x)*mm > z0 for z0, z1 in Z), (a, b)
                out[d["layer"].lower()] += f"M{P(a)} L{P(b)} "
            elif it[0] == "c": out[d["layer"].lower()] += f"M{P(it[1])} C{P(it[2])} {P(it[3])} {P(it[4])} "
            else: print("autre", it)
json.dump(out, open(os.path.join(H, "Boite_x20_semi_auto", "gabarit_x20.json"), "w")); print({k: len(v) for k, v in out.items()})
