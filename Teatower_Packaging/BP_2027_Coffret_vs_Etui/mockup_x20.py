# -*- coding: utf-8 -*-
"""Mockup BP GMS 2027 (17/12/2026) : les 4 best-sellers en boite x20 sous enveloppes, 72 x 76 x 135 mm.
Reprend les helpers de mockup_bp.py et les illustrations / couleurs de famille de gen_box.py.
Usage : mockup_x20.py <dossier_build> <logo.svg> <sources_top8>"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[1:4]; B = ARG[0]
SRC = open(os.path.join(HERE, "mockup_bp.py"), encoding="utf-8").read().split("\nW, H = 2300, 1000")[0]
BD, N = 76, 20
def load(ref, i):
    sys.argv = ["mockup_bp.py", *ARG]
    ns = {"__name__": f"mk{ref}"}
    exec(SRC.replace('"boxes.json"), "279"]', f'"boxes.json"), "{ref}"]'), ns)
    gb = ns["gb"]; gb._CLIP[0] = gb._FLAG_N[0] = 1000 * (i + 1)
    base, dark, light, txt = gb.FAM[gb.CFG["family"]]; c = gb.CFG
    T, fr, CREAM, INK = ns["T"], ns["fruit"], ns["CREAM"], ns["INK"]
    L = c["lid_lines"]; bio = "BIO" in c["name"]; fl = c["flavours"]
    POS = {2: [(24, 95, 3.2), (49, 101, 2.8)], 3: [(22, 94, 2.8), (50, 92, 2.6), (36, 109, 2.2)], 4: [(22, 93, 2.7), (49, 90, 2.5), (34, 106, 1.8), (54, 109, 2.0)]}[len(fl)]
    front = (f'<rect width="72" height="135" fill="{base}"/>' + ns["logo_block"](36, 8, 32)
        + T(36, 55, 8.2, L[0], "Playfair Display", txt, 700) + T(36, 64.5, 8.2, L[1], "Playfair Display", txt, 700)
        + T(36, 72, 3, c["type"], col=txt, ls=.6) + "".join(fr(n, x, y, s) for n, (x, y, s) in zip(fl, POS))
        + f'<rect y="120" width="72" height="15" fill="{CREAM}"/>' + ns["teabag"](9.5, 121.6, 11.8, dark)
        + T(40, 127, 3.8, f"{N} INFUSETTES", col=dark, w=700, ls=.4) + T(40, 132, 2.6, "SOUS ENVELOPPE", col=dark, ls=.6))
    lst = "".join(fr(n, 18, 34 + k * 14, 1.3) + T(27, 36 + k * 14, 4.4, n, "Playfair Display", INK, 700, "start") for k, n in enumerate(fl))
    right = (f'<rect width="{BD}" height="135" fill="{light}"/>' + T(BD/2, 20, 7.5, "La recette", "Caveat", dark) + lst
        + gb.flag_round(BD/2, 89, 3.2) + T(BD/2, 98, 2.8, "Marque belge créatrice", col=INK, w=500) + T(BD/2, 102.5, 2.8, "de thés et d'infusions", col=INK, w=500)
        + ns["ean13"](BD/2-17, 107, 34, 25))
    top = (f'<rect width="72" height="{BD}" fill="{dark}"/><path d="M8,{BD-8} L8,14 Q8,8 14,8 L58,8 Q64,8 64,14 L64,{BD-8}" fill="none" stroke="{CREAM}" stroke-width=".5" stroke-dasharray="1.6 1.2"/>'
        + T(36, BD/2+3, 3.2, "OUVRIR ICI", ls=.8))
    ns["etui"] = lambda *a: (front, right, top)
    return dict(name=c["name"], front=front, box=ns["box_E"](0, 0, BD, N), defs=gb.DEFS)
R = [load(r, i) for i, r in enumerate(("279", "832", "735", "631"))]
css = open(os.path.join(B, "fonts_local.css"), encoding="utf-8").read()
HEAD = '''<defs><radialGradient id="bg" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#FBF7F2"/><stop offset="1" stop-color="#E9DFD5"/></radialGradient>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter></defs>'''
def lab(x, y, t, s=26): return f'<text x="{x}" y="{y}" font-family="Poppins" font-weight="600" font-size="{s}" fill="#4A2E1F" text-anchor="middle">{t}</text>'
def page(nm, W, H, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{HEAD}<rect width="{W}" height="{H}" fill="url(#bg)"/>{body}</svg>'
    open(os.path.join(B, nm), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body>{svg}</body></html>')
foot = lambda W, y: f'<text x="{W/2}" y="{y}" font-family="Georgia, serif" font-size="20" fill="#8a7464" text-anchor="middle">72 × 76 × 135 mm · maquette de travail, pas un BAT</text>'
page("boites_x20.html", 2300, 1000, "".join(f'<g transform="translate({70+i*555} 770) scale(1.28)">{r["box"]}</g>' + lab(325+i*555, 915, r["name"]) for i, r in enumerate(R)) + foot(2300, 972))
page("faces_x20.html", 2300, 1080, "".join(
    f'<rect x="{112+i*540}" y="84" width="446" height="837" fill="#3a2a22" opacity=".16" filter="url(#blur)"/><svg x="{102+i*540}" y="70" width="446.4" height="837" viewBox="0 0 72 135" overflow="hidden">{r["defs"]}{r["front"]}</svg>'
    + lab(325+i*540, 975, r["name"]) for i, r in enumerate(R)) + foot(2300, 1040))
print("ok")
