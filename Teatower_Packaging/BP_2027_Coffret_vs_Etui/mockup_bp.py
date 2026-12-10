# -*- coding: utf-8 -*-
"""Mockups BP 2027 GMS : A = coffret C0196 x10 (gamme permanente, codes identité v1.0)
B = étui dressé type Clipper x15, C = même étui x20. Réutilise les illustrations de gen_box.py.
Usage : mockup_bp.py <dossier_build> <logo.svg> <sources_top8>"""
import os, sys, importlib.util
B, LOGO, SRC = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ["gen_box.py", B, LOGO, os.path.join(SRC, "gen_parts", "boxes.json"), "279"]
spec = importlib.util.spec_from_file_location("gb", os.path.join(SRC, "gen_box.py"))
gb = importlib.util.module_from_spec(spec); spec.loader.exec_module(gb)
CORAL, CORALD, CORALL, CREAM, INK = "#EC8475", "#D9624F", "#F6B3A8", "#FFF8F2", "#1E1A18"
PF, PO, CV = "Playfair Display", "Poppins", "Caveat"

def T(x, y, s, txt, fam=PO, col=CREAM, w=600, anchor="middle", it=False, ls=0):
    st = ' font-style="italic"' if it else ""
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-weight="{w}" font-size="{s}" fill="{col}" text-anchor="{anchor}" letter-spacing="{ls}"{st}>{txt}</text>'

def logo_block(cx, y, size):
    w = size * .8; vh = 1346 * .885; h = w * vh / 1573
    g = f'<svg x="{cx-w/2:.2f}" y="{y+size*.12:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="384 487 1573 {vh:.0f}" fill="{INK}" style="color:{INK}">{gb.logo_inner}</svg>'
    return (f'<rect x="{cx-size/2}" y="{y}" width="{size}" height="{size*.92}" rx="2" fill="{CREAM}"/>' + g)

def teabag(cx, y, h, col=CORALD):
    # picto infusette : etiquette, fil, sachet a coins coupes, ligne de pliure ; h = hauteur totale
    k = h / 12
    bw, bh, by = 6.4 * k, 7 * k, y + 5 * k
    return (f'<rect x="{cx-1.7*k:.2f}" y="{y:.2f}" width="{3.4*k:.2f}" height="2.4*k" fill="{col}"/>'.replace('2.4*k', f'{2.4*k:.2f}')
        + f'<path d="M{cx:.2f},{y+2.4*k:.2f} C{cx+1.2*k:.2f},{y+3.4*k:.2f} {cx-1.2*k:.2f},{y+4*k:.2f} {cx:.2f},{by:.2f}" fill="none" stroke="{col}" stroke-width="{.35*k:.2f}"/>'
        + f'<path d="M{cx-bw/2+1.4*k:.2f},{by:.2f} L{cx+bw/2-1.4*k:.2f},{by:.2f} L{cx+bw/2:.2f},{by+1.4*k:.2f} L{cx+bw/2:.2f},{by+bh:.2f} L{cx-bw/2:.2f},{by+bh:.2f} L{cx-bw/2:.2f},{by+1.4*k:.2f} Z" fill="none" stroke="{col}" stroke-width="{.55*k:.2f}" stroke-linejoin="round"/>'
        + f'<line x1="{cx-bw/2+.9*k:.2f}" x2="{cx+bw/2-.9*k:.2f}" y1="{by+2.4*k:.2f}" y2="{by+2.4*k:.2f}" stroke="{col}" stroke-width="{.35*k:.2f}" stroke-dasharray="{.6*k:.2f} {.5*k:.2f}"/>')

# ---------- emplacement code-barres EAN-13 (code a attribuer : prefixe Teatower 5413393) ----------
_L = ["0001101","0011001","0010011","0111101","0100011","0110001","0101111","0111011","0110111","0001011"]
_G = ["0100111","0110011","0011011","0100001","0011101","0111001","0000101","0010001","0001001","0010111"]
_R = ["1110010","1100110","1101100","1000010","1011100","1001110","1010000","1000100","1001000","1110100"]
_PAR = ["LLLLLL","LLGLGG","LLGGLG","LLGGGL","LGLLGG","LGGLLG","LGGGLL","LGLGLG","LGLGGL","LGGLGL"]
def ean_check(d12): return str((10 - sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d12)) % 10) % 10)
EAN_DEMO = "541339300000"; EAN_DEMO += ean_check(EAN_DEMO)
def ean13(x, y, w, h, code=EAN_DEMO):
    """Pave blanc w x h (mm) avec code-barres EAN-13 centre, chiffres dessous."""
    d = code; bits = "101" + "".join((_L if _PAR[int(d[0])][i] == "L" else _G)[int(c)] for i, c in enumerate(d[1:7])) + "01010" + "".join(_R[int(c)] for c in d[7:]) + "101"
    mod = (w - 2) / 104; x0 = x + 1 + 9 * mod; bh = h - 2 - 3.2 * mod * 3
    g = f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx=".6" fill="#FFFFFF"/>'
    for i, b in enumerate(bits):
        if b == "1":
            guard = i < 3 or 45 <= i < 50 or i >= 92
            g += f'<rect x="{x0 + i * mod:.3f}" y="{y + 1:.2f}" width="{mod:.3f}" height="{bh + (2.2 * mod * 3 if guard else 0):.2f}" fill="{INK}"/>'
    fs = 9 * mod; ty = y + h - 1.1
    g += T(x0 - 4.5 * mod, ty, fs, d[0], PO, INK, 500)
    g += T(x0 + (3 + 21) * mod, ty, fs, d[1:7], PO, INK, 500, ls=1.6 * mod)
    g += T(x0 + (50 + 21) * mod, ty, fs, d[7:], PO, INK, 500, ls=1.6 * mod)
    return g

FR = ["Fraise", "Framboise", "Mûre", "Cassis"]
def fruit(n, x, y, s): return gb.fruit_icon(n, x, y, s)

# ---------- A : coffret 90 mm ----------
A_lid_top = (f'<rect width="94" height="95.2" fill="{CORAL}"/>' + logo_block(47, 9, 40)
    + T(47, 63, 8, "Le panier", PF, CREAM, 700) + T(47, 72.5, 8, "de grand-maman", PF, CREAM, 700)
    + T(47, 80.5, 3, "INFUSION DE FRUITS", ls=.6)
    + "".join(fruit(n, x, y, 1.15) for n, (x, y) in zip(FR, [(9, 9), (85, 9), (9, 86), (85, 86)])))
A_lid_front = (f'<rect width="94" height="35" fill="{CREAM}"/>' + teabag(14, 8, 19)
    + T(52, 16, 4.6, "10 INFUSETTES", PO, CORALD, 700, ls=.4)
    + T(52, 23, 3.2, "SOUS ENVELOPPE", PO, CORALD, 600, ls=.6))
A_lid_right = (f'<rect width="95.2" height="35" fill="{CORALD}"/>' + T(47.6, 20, 3.4, "FRAISE · MÛRE · CASSIS · FRAMBOISE", ls=.3))
A_body_front = (f'<rect width="90" height="55" fill="{CORAL}"/>'
    + "".join(fruit(n, 15 + i * 20, 22, 2.3) for i, n in enumerate(FR))
    + gb.flag_round(14, 44.5, 2.2) + T(18.5, 45.6, 2.7, "Marque belge créatrice de thés et d'infusions", anchor="start", w=500))
A_body_right = (f'<rect width="90" height="55" fill="{CORALL}"/>' + T(28, 20, 7.6, "Le panier", CV, CORALD, 600) + T(28, 29, 7.6, "de grand-maman", CV, CORALD, 600)
    + fruit("Fraise", 19, 41, 1.6) + fruit("Cassis", 37, 41, 1.6) + ean13(55, 13, 31, 24))

# ---------- B / C : étui dressé, 72 mm de large, 135 mm de haut, profondeur selon le nombre d'enveloppes ----------
BW, BH = 72, 135
def etui(BD, n, sub="SOUS ENVELOPPE"):
    front = (f'<rect width="{BW}" height="{BH}" fill="{CORAL}"/>' + logo_block(36, 8, 32)
        + T(36, 55, 8.2, "Le panier", PF, CREAM, 700) + T(36, 64.5, 8.2, "de grand-maman", PF, CREAM, 700)
        + T(36, 72, 3, "INFUSION DE FRUITS", ls=.6)
        + fruit("Fraise", 22, 94, 2.9) + fruit("Framboise", 48, 90, 2.5) + fruit("Mûre", 34, 108, 2.2) + fruit("Cassis", 54, 109, 2.2)
        + f'<rect y="120" width="{BW}" height="15" fill="{CREAM}"/>' + teabag(9.5, 121.6, 11.8)
        + T(40, 127, 3.8, f"{n} INFUSETTES", PO, CORALD, 700, ls=.4)
        + T(40, 132, 2.6, sub, PO, CORALD, 600, ls=.6))
    lst = "".join(fruit(m, 12, 34 + i * 14, 1.3) + T(20, 36 + i * 14, 4.4, m, PF, INK, 700, "start") for i, m in enumerate(["Fraise", "Mûre", "Cassis", "Framboise"]))
    right = (f'<rect width="{BD}" height="{BH}" fill="{CORALL}"/>' + T(BD/2, 20, 7.5, "La recette", CV, CORALD) + lst
        + gb.flag_round(BD/2, 89, 3.2)
        + T(BD/2, 98, 2.8, "Marque belge créatrice", PO, INK, 500) + T(BD/2, 102.5, 2.8, "de thés et d'infusions", PO, INK, 500)
        + ean13(BD/2 - min(34, BD - 8)/2, 107, min(34, BD - 8), 25))
    top = (f'<rect width="{BW}" height="{BD}" fill="{CORALD}"/>'
        + f'<path d="M8,{BD-8} L8,14 Q8,8 14,8 L58,8 Q64,8 64,14 L64,{BD-8}" fill="none" stroke="{CREAM}" stroke-width=".5" stroke-dasharray="1.6 1.2"/>'
        + T(36, BD/2+3, 3.2, "OUVRIR ICI", ls=.8))
    return front, right, top

# ---------- projection ----------
K = 3.4
ux, uy, uz = (0.93 * K, 0.30 * K), (0.62 * K, -0.40 * K), (0, -K)
def P(x, y, z, ox, oy): return (ox + x * ux[0] + y * uy[0], oy + x * ux[1] + y * uy[1] + z * uz[1])
def face(svg, w, h, o3, A, Bv, ox, oy, shade=0.0, light=0.0):
    o = P(*o3, ox, oy)
    s = f'<g transform="matrix({A[0]:.4f} {A[1]:.4f} {Bv[0]:.4f} {Bv[1]:.4f} {o[0]:.2f} {o[1]:.2f})"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" overflow="hidden">{gb.DEFS}{svg}</svg>'
    if shade: s += f'<rect width="{w}" height="{h}" fill="#000" opacity="{shade}"/>'
    if light: s += f'<rect width="{w}" height="{h}" fill="#fff" opacity="{light}"/>'
    return s + "</g>"
DOWN, BACK = (0, K), (-uy[0], -uy[1])
def shadow(w, d, ox, oy):
    c = P(w / 2, d / 2, 0, ox, oy)
    return f'<ellipse cx="{c[0]+30:.1f}" cy="{c[1]+22:.1f}" rx="{w*K*0.95:.1f}" ry="{d*K*0.32:.1f}" fill="#3a2a22" opacity=".18" filter="url(#blur)"/>'
def box_A(ox, oy):
    LW, LD, LH, BWa = 94, 95.2, 35, 90
    ix = (LW - BWa) / 2
    return "".join([shadow(LW, LD, ox, oy),
        face(A_body_front, 90, 55, (ix, ix, 55), ux, DOWN, ox, oy),
        face(A_body_right, 90, 55, (ix + 90, ix, 55), uy, DOWN, ox, oy, shade=.14),
        face(A_lid_front, LW, LH, (0, 0, 90), ux, DOWN, ox, oy),
        face(A_lid_right, LD, LH, (LW, 0, 90), uy, DOWN, ox, oy, shade=.14),
        face(A_lid_top, LW, LD, (0, LD, 90), ux, BACK, ox, oy, light=.05)])
def box_E(ox, oy, BD, n, sub="SOUS ENVELOPPE"):
    fr, ri, to = etui(BD, n, sub)
    return "".join([shadow(BW, BD, ox, oy),
        face(fr, BW, BH, (0, 0, BH), ux, DOWN, ox, oy),
        face(ri, BD, BH, (BW, 0, BH), uy, DOWN, ox, oy, shade=.14),
        face(to, BW, BD, (0, BD, BH), ux, BACK, ox, oy, light=.05)])
W, H = 2300, 1000
css = open(os.path.join(B, "fonts_local.css"), encoding="utf-8").read()
def lab(x, t1, t2):
    return (f'<text x="{x}" y="900" font-family="Poppins" font-weight="600" font-size="24" fill="#4A2E1F" text-anchor="middle">{t1}</text>'
            f'<text x="{x}" y="934" font-family="Poppins" font-size="19" fill="#6b5446" text-anchor="middle">{t2}</text>')
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><radialGradient id="bg" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#FBF7F2"/><stop offset="1" stop-color="#E9DFD5"/></radialGradient>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter></defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/><rect y="{H*0.72:.0f}" width="{W}" height="{H*0.28:.0f}" fill="#E2D6CA" opacity=".55"/>
{box_A(170, 760)}{box_E(1040, 770, 58, 15)}{box_E(1620, 770, 76, 20)}
{lab(500, "A · Coffret C0196 gamme permanente", "10 infusettes sous enveloppe · 9,99 € TTC · cube 90 mm")}
{lab(1260, "B · Étui dressé ×15", "7,99 à 9,99 € TTC · 72 × 58 × 135 mm")}{lab(1880, "C · Étui dressé ×20", "11,50 € TTC · 72 × 76 × 135 mm")}
<text x="{W/2}" y="975" font-family="Georgia, serif" font-size="18" fill="#8a7464" text-anchor="middle">Même échelle · recette Le panier de grand-maman · codes identité v1.0 (sans « Belgian Tea House ») · maquette de travail, pas un BAT</text>
</svg>'''
open(os.path.join(B, "mockup.html"), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body>{svg}</body></html>')
print("ok")

# ---------- vues rapprochees ----------
def flat(svg, w, h, x, y, k):
    return (f'<rect x="{x+10}" y="{y+14}" width="{w*k}" height="{h*k}" fill="#3a2a22" opacity=".16" filter="url(#blur)"/>'
            f'<svg x="{x}" y="{y}" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}" overflow="hidden">{gb.DEFS}{svg}</svg>')
def big(content, x, y, k): return f'<g transform="translate({x} {y}) scale({k})">{content}</g>'
def lab2(x, y, t1, t2):
    return (f'<text x="{x}" y="{y}" font-family="Poppins" font-weight="600" font-size="24" fill="#4A2E1F" text-anchor="middle">{t1}</text>'
            f'<text x="{x}" y="{y+32}" font-family="Poppins" font-size="19" fill="#6b5446" text-anchor="middle">{t2}</text>')
HEAD = f'''<defs><radialGradient id="bg" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#FBF7F2"/><stop offset="1" stop-color="#E9DFD5"/></radialGradient>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter></defs>'''
fN, rN, tN = etui(58, 15, "EN SACHET FRAÎCHEUR")
fE, _, _ = etui(58, 15)
W2, H2 = 2300, 1180
c1 = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">{HEAD}
<rect width="{W2}" height="{H2}" fill="url(#bg)"/>
{big(box_E(0, 0, 58, 15, "EN SACHET FRAÎCHEUR"), 170, 860, 1.55)}
{flat(fN, 72, 135, 900, 90, 6.2)}{flat(rN, 58, 135, 1400, 90, 6.2)}{flat(fE, 72, 135, 1830, 90, 6.2)}
{lab2(520, 1085, "Étui ×15 sans enveloppe", "72 × 58 × 135 mm · 7,99 € TTC")}
{lab2(1123, 1085, "Face avant", "logo, recette, fruits")}{lab2(1580, 1085, "Côté", "la recette en 4 fruits")}{lab2(2053, 1085, "Face avant, avec enveloppes", "seule la mention change")}
<text x="{W2/2}" y="1160" font-family="Georgia, serif" font-size="18" fill="#8a7464" text-anchor="middle">Recette Le panier de grand-maman · codes identité v1.0 (sans « Belgian Tea House ») · maquette de travail, pas un BAT</text>
</svg>'''
c2 = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">{HEAD}
<rect width="{W2}" height="{H2}" fill="url(#bg)"/>
{big(box_A(0, 0), 90, 840, 1.45)}{flat(A_lid_top, 94, 95.2, 960, 260, 5.2)}{big(box_E(0, 0, 76, 20), 1600, 860, 1.45)}
{lab2(520, 1085, "Coffret C0196 ×10", "cube 90 mm · 9,99 € TTC · cadeau sur display")}{lab2(1204, 1085, "Couvercle du coffret", "vu du dessus")}{lab2(1900, 1085, "Étui ×20", "72 × 76 × 135 mm · 11,50 € TTC")}
<text x="{W2/2}" y="1160" font-family="Georgia, serif" font-size="18" fill="#8a7464" text-anchor="middle">Recette Le panier de grand-maman · codes identité v1.0 (sans « Belgian Tea House ») · maquette de travail, pas un BAT</text>
</svg>'''
for nm, c in (("closeup_etui.html", c1), ("closeup_coffret.html", c2)):
    open(os.path.join(B, nm), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body>{c}</body></html>')
print("closeups ok")

# ---------- planches fournisseur (Boxmaker) : sans prix ----------
NOTE = '<text x="{x}" y="{y}" font-family="Georgia, serif" font-size="18" fill="#8a7464" text-anchor="middle">{t}</text>'
f1 = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">{HEAD}
<rect width="{W2}" height="{H2}" fill="url(#bg)"/>
{big(box_A(0, 0), 90, 840, 1.45)}{flat(A_lid_top, 94, 95.2, 900, 250, 5.2)}{flat(A_body_front, 90, 55, 1640, 170, 5.0)}{flat(A_body_right, 90, 55, 1640, 500, 5.0)}
{lab2(520, 1085, "Coffret C0196 actuel, nouvelle impression", "réf. 1782021 · 90 × 90 × 90 mm · fond + couvercle")}{lab2(1145, 1085, "Couvercle, vu du dessus", "une recette par boîte, 8 recettes")}{lab2(1865, 1085, "Fond : face avant et côté", "« Marque belge » + drapeau ; code-barres EAN-13")}
{NOTE.format(x=W2/2, y=1160, t="Construction inchangée (GC1 350 g, 5/0 + vernis) · seule l'impression change · EAN-13 sur fond blanc, code à attribuer · maquette de travail, pas un BAT")}
</svg>'''
f2 = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">{HEAD}
<rect width="{W2}" height="{H2}" fill="url(#bg)"/>
{big(box_E(0, 0, 58, 15), 120, 860, 1.5)}{big(box_E(0, 0, 44, 15, "EN SACHET FRAÎCHEUR"), 640, 860, 1.5)}
{flat(fE, 72, 135, 1180, 90, 6.2)}{flat(rN, 58, 135, 1690, 90, 6.2)}
{lab2(330, 1085, "A · 15 infusettes sous enveloppe", "enveloppes identiques au C0196")}{lab2(830, 1085, "B · 15 infusettes en sachet", "un seul sachet plastique, boîte plus fine")}
{lab2(1403, 1085, "Face avant", "ouverture par le dessus, sans couvercle")}{lab2(1870, 1085, "Côté", "la recette et le code-barres EAN-13")}
{NOTE.format(x=W2/2, y=1160, t="Étui en une pièce · format de travail 72 × 135 mm de face, profondeur selon l'option · EAN-13 sur le côté, code à attribuer · maquette de travail, pas un BAT")}
</svg>'''
# SRP kraft 1782009 : vue de face et vue de dessus, a l'echelle (2,6 px/mm)
S = 2.6; KR, KRD = "#C9A27A", "#A97F57"
def srp_front(x0, y0, depth, n):
    g = ""
    for i in range(n):
        g += flat(fE if depth >= 58 else fN, 72, 135, x0 + (14 + i * 82) * S, y0 + (100 - 135) * S + 100 * S - 100 * S, S).replace('opacity=".16"', 'opacity="0"')
    g += f'<path d="M{x0},{y0} L{x0+356*S},{y0} L{x0+356*S},{y0+100*S} L{x0},{y0+100*S} Z" fill="{KR}" opacity=".93"/>'
    g += f'<path d="M{x0+40*S},{y0} Q{x0+178*S},{y0+38*S} {x0+316*S},{y0}" fill="none" stroke="{KRD}" stroke-width="3"/>'
    return g
def srp_top(x0, y0, depth, rows):
    g = f'<rect x="{x0}" y="{y0}" width="{356*S}" height="{120*S}" fill="{KR}"/><rect x="{x0+3*S}" y="{y0+3*S}" width="{350*S}" height="{114*S}" fill="#E8D3B8"/>'
    for r in range(rows):
        for i in range(4):
            g += f'<rect x="{x0+(14+i*82)*S}" y="{y0+(4+r*(depth+2))*S}" width="{72*S}" height="{depth*S}" fill="{CORAL}" stroke="{CORALD}" stroke-width="2"/>'
    return g
def dim(x1, y1, x2, y2, t, vert=False):
    if vert:
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#4A2E1F" stroke-width="2"/>'
                f'<text x="{x1-12}" y="{(y1+y2)/2}" font-family="Poppins" font-size="20" fill="#4A2E1F" text-anchor="end" dominant-baseline="middle">{t}</text>')
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#4A2E1F" stroke-width="2"/>'
            f'<text x="{(x1+x2)/2}" y="{y1-12}" font-family="Poppins" font-size="20" fill="#4A2E1F" text-anchor="middle">{t}</text>')
def dimr(x1, y1, x2, y2, t):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#4A2E1F" stroke-width="2"/>'
            f'<text x="{x1+10}" y="{(y1+y2)/2}" font-family="Poppins" font-size="20" fill="#4A2E1F" dominant-baseline="middle">{t}</text>')
X1, X2 = 175, 1265
f3 = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W2}" height="{H2}" viewBox="0 0 {W2} {H2}">{HEAD}
<rect width="{W2}" height="{H2}" fill="url(#bg)"/>
{srp_front(X1, 330, 58, 4)}{dim(X1, 205, X1+356*S, 205, "356 mm")}{dim(X1-20, 330, X1-20, 330+100*S, "SRP 100 mm", True)}{dimr(X1+356*S+22, 330-35*S, X1+356*S+22, 330+100*S, "étui 135 mm")}
{srp_top(X1+0, 760, 58, 1)}{dim(X1-20, 760, X1-20, 760+120*S, "120 mm", True)}
{srp_front(X2, 330, 44, 4)}{dim(X2, 205, X2+356*S, 205, "356 mm")}
{srp_top(X2, 760, 44, 2)}
{lab2(X1+178*S, 1110, "A · sous enveloppe : 4 étuis par SRP", "vue de face et vue de dessus, 1 rangée")}{lab2(X2+178*S, 1110, "B · en sachet : 8 étuis par SRP", "étui plus fin, 2 rangées de 4")}
<text x="{W2/2}" y="70" font-family="Poppins" font-weight="600" font-size="30" fill="#4A2E1F" text-anchor="middle">SRP kraft actuel, réf. 1782009 (356 × 120 × 100 mm), sans modification</text>
<text x="{W2/2}" y="112" font-family="Poppins" font-size="21" fill="#6b5446" text-anchor="middle">Étui 72 mm de large et 135 mm de haut, qui dépasse du SRP · profondeur indicative 58 mm (A) et 44 mm (B), à confirmer selon vos dimensions intérieures</text>
</svg>'''
for nm, c in (("fournisseur_coffret.html", f1), ("fournisseur_etui.html", f2), ("fournisseur_srp.html", f3)):
    open(os.path.join(B, nm), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body>{c}</body></html>')
print("fournisseur ok")
