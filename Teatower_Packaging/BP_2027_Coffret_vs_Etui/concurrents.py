# -*- coding: utf-8 -*-
"""Textures des vraies boites concurrentes pour la simulation de rayon V9 : photos Open Food Facts (CC BY-SA), redressees et eclaircies.
Photos dans build/concurrents/ : usage interne, ne pas committer (repo public). Dimensions en cm approximatives. Ecrit build/tex9c_<cle>.png + build/conc.json."""
import json, os
from PIL import Image, ImageOps
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build")
# cle: (fichier, l, p, h, coins en % HG, HD, BD, BG)
P = {
 "cli1": ("clipper_5021991941436", 8.8, 7, 14, (3, 1, 98, 2, 96.5, 99, 1, 96)), "cli2": ("clipper_5021991943096", 8.8, 7, 14, (0, 0, 100, 0, 100, 100, 1, 99)), "cli3": ("clipper_5021991942853", 8.8, 7, 14, (1, 2, 100, 4, 91, 100, 1, 98)),
 "kus1": ("kusmi-tea_3585810078991", 12, 6, 11.5, (5, 8.5, 99, 8, 99, 79.5, 5, 79)), "kus2": ("kusmi-tea_3585810097695", 12, 6, 11.5, (1, 7, 94, 7, 94, 90, 1, 90)),
 "lip1": ("lipton_8711200404810", 13, 7, 7.5, (1, 1, 99, 1, 99, 99, 1, 99)), "lip2": ("lipton_8720608026531", 11.5, 8, 11.2, (0, 0, 100, 0, 100, 99.5, 0, 99.5)), "lip3": ("lipton_8711327515758", 11, 8, 11, (1, 12, 99, 12, 97, 99, 1, 99)),
 "lip4": ("lipton_8711327515536", 11, 8, 11, (1, 1, 99, 1, 99, 99, 1, 99)), "lip5": ("lipton_3228881025258", 13, 7, 7.2, (1, 2, 99, 2, 98.5, 98, 2, 98)),
 "puk1": ("pukka_5060229011107", 7.8, 7, 14.2, (2.5, 2, 76, 1.5, 75.5, 99, 2.5, 97)), "puk2": ("pukka_5060229013927", 7.8, 7, 14.2, (6, 0, 96, 0, 99, 100, 3, 100)), "puk3": ("pukka_5060229014344", 7.8, 7, 14.2, (11, 8, 91, 8, 90, 90.5, 9.5, 90)), "puk4": ("pukka_5060229014443", 7.8, 7, 14.2, (0, 0, 100, 0, 100, 100, 0, 100)),
 "twi1": ("twinings_0070177077198", 13, 7, 8, (1, 4, 100, 4, 99, 91, 1, 91)), "twi2": ("twinings_5055953902463", 13, 7, 7.4, (0, 1, 100, 1, 100, 99, 0, 99)), "twi3": ("twinings_5055953902586", 13, 7, 7.8, (1, 1.5, 99, 1.5, 94, 95, 4, 97)),
 "yog1": ("yogi-tea_4012824405219", 7.6, 7, 13.2, (1, 0, 97, 0, 97, 98, 1, 100)), "yog2": ("yogi-tea_4012824406179", 7.6, 7, 13.2, (4.5, 1, 99, 1, 96, 94, 6, 95.5)), "yog3": ("yogi-tea_4012824406209", 7.6, 7, 13.2, (3, 1, 94, 0, 98, 98.5, 2, 97.5)), "yog4": ("yogi-tea_4012824402645", 7.6, 7, 13.2, (24, 11, 99, 7, 97, 92, 25, 98)),
}
J = {}
for k, (f, l, p, h, q) in P.items():
    i = ImageOps.exif_transpose(Image.open(f"{B}/concurrents/{f}.jpg")).convert("RGB"); w0, h0 = i.size; c = [(q[j]/100*w0, q[j+1]/100*h0) for j in (0, 6, 4, 2)]   # HG, BG, BD, HD
    W, H = round(l*70), round(h*70); t = i.transform((W, H), Image.QUAD, [v for xy in c for v in xy], Image.BICUBIC)
    g = t.convert("L").histogram(); n = W*H; s = 0
    for v in range(256):
        s += g[v]
        if s > n*.97: break
    m = min(1.7, max(1, 238/max(v, 1))); t = t.point(lambda x: min(255, int(x*m))); t.save(f"{B}/tex9c_{k}.png")
    e = t.crop((int(W*.92), int(H*.3), W, int(H*.7))).resize((1, 1), Image.BOX).getpixel((0, 0)); J[k] = dict(w=l, d=p, h=h, col="#%02X%02X%02X" % e)
json.dump(J, open(f"{B}/conc.json", "w"))
