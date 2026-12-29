# -*- coding: utf-8 -*-
"""V12 (retour Alex Gillis, 28/12/2026) : tour + nom cote a cote, nom du the dans un bandeau « toit de pagode » (signature commune), PETIT (Nicolas 28/12), saveurs en grand (texte et dessins), texte reduit,
5 raisons FR/NL a droite et EN a gauche. PISTE=a : une couleur de fond par recette ; PISTE=b : fond blanc unique, la couleur vient des ingredients. Appele par mockup_v9.py (VER=v12)."""
import json, math, os, re
# fonds uniques testes : nom, couleur, sombre ?
FONDS = {"b": ("Blanc", "#FFFDF8", 0), "c": ("Noir", "#141213", 1), "d": ("Bleu pétrole", "#0B4F57", 1), "e": ("Bleu nuit", "#16244F", 1), "f": ("Aubergine", "#431A3D", 1), "g": ("Vert sapin", "#17432F", 1),
         "h": ("Jaune soleil", "#FFD447", 0), "i": ("Corail", "#FF8A73", 0), "j": ("Sable", "#EBD5B3", 0)}
NOM = {"279": "Le panier de grand-maman", "735": "Pêche de vigne", "631": "Le thé des amoureux", "880": "Blue Earl Grey"}
FAM = {"279": "INFUSION FRUITS", "735": "ROOIBOS", "631": "THÉ VERT", "880": "THÉ NOIR"}   # famille en grand, nom en petit dessous (Nicolas 28/12)
DESC = {"279": ("Infusion de fruits aromatisée", ("Fraise, mûre,", "cassis, framboise"), "Vruchteninfusie: aardbei, braam, zwarte bes, framboos"),
        "735": ("Rooibos vert bio aromatisé", ("Pêche", "& vanille"), "Groene rooibos: perzik & vanille"),
        "631": ("Thé vert aromatisé", ("Fraise, rose", "& lavande"), "Groene thee: aardbei, roos & lavendel"),
        "880": ("Thé noir bio aromatisé", ("Bergamote", "& bleuet"), "Zwarte thee: bergamot & korenbloem")}
# (ingredient, x, y, echelle) : derriere la tasse puis devant
POS = {"279": ([("Framboise", 79.5, 66, 5.4), ("Fraise", 16, 68, 6)], [("Mûre", 28, 86, 3.4), ("Cassis", 72, 87, 3)]),
       "735": ([("Pêche", 18, 71, 7.6), ("Souci", 83, 60, 3.6)], [("Demi-pêche", 77, 83, 6.4)]),
       "631": ([("Fraise", 16, 68, 6), ("Lavande", 83, 72, 4)], [("Rose", 28, 86, 3.3), ("Fraise", 73, 86, 3)]),
       "880": ([("Bergamote", 17.5, 71, 5.8), ("Bleuet", 79.5, 66, 5.3)], [("Bleuet", 28.5, 87, 2.8), ("Bergamote", 72, 87, 3.1)])}
FOND = {"Framboise": "#B81F42", "Mûre": "#2A1530"}   # comble les vides entre les grains
PILE = {"279": (("Fraise", 4), ("Mûre", 3.8), ("Framboise", 3.8)), "735": (("Pêche", 5.6), ("Demi-pêche", 5.6), ("Souci", 3.6)), "631": (("Fraise", 4), ("Rose", 3.8), ("Lavande", 2.9)), "880": (("Bergamote", 4), ("Bleuet", 3.6), ("Bergamote", 3.6))}
VRAI = {"279": ("De vrais fruits", "Des morceaux visibles, pas de poudre", "Echt fruit, geen poeder", "Real fruit", "Visible pieces,", "no powder")}
VR = ("De vrais ingrédients", "Des morceaux visibles, pas de poudre", "Echte ingrediënten, geen poeder", "Real ingredients", "Visible pieces,", "no powder")
def peche(x, y, s, demi=False):
    f = '<path d="M.1,-1.7 C.7,-2.9 2,-3 2.7,-2.5 C2.2,-1.6 1.1,-1.3 .1,-1.7Z" fill="#4E9A3B"/><path d="M.1,-1.7 C1,-2.2 1.8,-2.4 2.7,-2.5" stroke="#2F6E2A" stroke-width=".1" fill="none"/>'
    if demi:
        g = ('<circle r="1.9" fill="#EE5A3C"/><circle r="1.74" fill="#FFC04A"/><circle r="1.05" fill="#FF8A4A"/><circle r=".86" fill="#E8452F"/><ellipse rx=".62" ry=".74" fill="#8A4524"/>'
             '<path d="M-.25,-.45 C-.05,-.2 -.35,.1 -.15,.45 M.2,-.5 C.05,-.1 .35,.1 .15,.5" stroke="#5E2B14" stroke-width=".1" fill="none" stroke-linecap="round"/><path d="M-1.35,-.6 A1.5,1.5 0 0 1 -.5,-1.4" stroke="#FFE3A0" stroke-width=".2" fill="none" stroke-linecap="round"/>')
    else:
        g = ('<path d="M0,-1.7 C1.1,-2.3 2.15,-1.3 2.1,0 C2.05,1.3 1,2 0,2.1 C-1,2 -2.05,1.3 -2.1,0 C-2.15,-1.3 -1.1,-2.3 0,-1.7Z" fill="#FF9F4F"/>'
             '<path d="M0,-1.7 C-1.1,-2.3 -2.15,-1.3 -2.1,0 C-2.05,1.3 -1,2 0,2.1 C-.6,1.4 -1.2,.6 -1,-.3 C-.85,-1 -.5,-1.5 0,-1.7Z" fill="#F0503F"/><path d="M-1.5,-1.3 C-1.7,.5 -1,1.5 0,2.1 C-1.6,1.8 -2.2,.6 -2,-.5Z" fill="#D9343A" opacity=".55"/>'
             '<path d="M0,-1.7 C-.75,-.7 -.8,.9 0,2.1" stroke="#C23A2A" stroke-width=".14" fill="none" stroke-linecap="round"/><ellipse cx="1.15" cy="-.75" rx=".42" ry=".26" transform="rotate(38 1.15 -.75)" fill="#FFD9A0" opacity=".9"/><path d="M0,-1.65 C0,-2 .05,-2.2 .2,-2.45" stroke="#6B4423" stroke-width=".22" fill="none" stroke-linecap="round"/>') + f
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'
def lavande(x, y, s):
    """bouquet de lavande lisible : 3 epis etages, longues tiges vertes, lien au milieu"""
    g = ""
    for a, h, b in ((-17, 5.6, -13), (17, 5.6, 13), (0, 6.6, 0)):
        g += f'<path d="M0,1.9 L{2.6*math.sin(math.radians(b)):.2f},4.7" stroke="#4E8A3A" stroke-width=".3" stroke-linecap="round"/><g transform="translate(0 1.9) rotate({a})"><path d="M0,0 V{-h}" stroke="#4E8A3A" stroke-width=".3" stroke-linecap="round"/><path d="M0,{-h+4.4:.2f} q.9,-.2 1.2,-1.1 q-1,0 -1.2,1.1Z" fill="#6BA84F"/>'
        for k in range(5):
            yy, w = -h + 3.1 - k * .82, 1 - k * .13
            g += "".join(f'<ellipse cx="{q*.52*w:.2f}" cy="{yy+abs(q)*.1:.2f}" rx="{.4*w:.2f}" ry="{.52*w:.2f}" transform="rotate({q*32} {q*.52*w:.2f} {yy:.2f})" fill="{c}"/>' for q, c in ((-1, "#6A3FC0"), (1, "#6A3FC0"), (0, "#9A74E8")))
        g += f'<ellipse cx="0" cy="{-h-.75:.2f}" rx=".24" ry=".42" fill="#7D52D6"/></g>'
    return f'<g transform="translate({x} {y}) scale({s})">{g}<rect x="-.75" y="1.55" width="1.5" height=".62" rx=".25" fill="#E2467C"/><path d="M0,1.86 q-1.3,-.9 -1.5,.05 q.2,.8 1.5,-.05 q1.3,-.9 1.5,.05 q-.2,.8 -1.5,-.05Z" fill="#F06A98"/></g>'
BIO = ("735", "880")
def coin_bio(T):
    """au-dessus du sceau belge, sans encadre ni mot BIO (Nicolas) : eurofeuille 16 x 11 mm (minimum legal 13,5 x 9), code BE-BIO-01 et origine, comme sur les emballages I0735 (Nicolas 28/12 ; pas le logo Certisys)"""
    e = re.sub(r"^.*?<svg[^>]*>", "", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "eurofeuille.svg"), encoding="utf-8").read(), flags=re.S).rsplit("</svg>", 1)[0]
    return (f'<svg x="76.2" y="113.4" width="16.2" height="10.86" viewBox="0 0 400 268">{e}</svg>'
            + "".join(T(84.3, 127.6 + 2.6 * k, 3, t, "Poppins", "#1E1A18", 600) for k, t in enumerate(("BE-BIO-01",))))
QR = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qr_v14.json")))
def qr(ref, T, tx, x=4, y=122.5, c=26):
    """QR code vers la fiche I0xxx du site (qr_urls.json) ; 4 modules de zone blanche ; entierement sur le rabat arriere, hors du joint"""
    q = QR[ref]; k = c / (q["n"] + 8)
    return (T(x + c/2, y - 5.2, 3.6, "Scannez-moi", "Poppins", tx, 800) + T(x + c/2, y - 1.6, 2.9, "Scan me", "Poppins", tx, 600) + f'<rect x="{x}" y="{y}" width="{c}" height="{c}" rx="1.4" fill="#FFFFFF"/>'
            f'<path transform="translate({x+4*k:.3f} {y+4*k:.3f}) scale({k:.5f})" d="{q["d"]}" fill="#000000" shape-rendering="crispEdges"/>')
def faces(e, piste):
    T, ref, base, dark, ic, PO, PAG = (e[k] for k in ("T", "ref", "base", "dark", "ic", "PO", "PAG")); INK, W0 = "#0B0B0B", "#FFFDF8"; B = piste == "b"
    past = {"279": "#FFB3D1", "735": "#FFD58A", "631": "#BDEBB0", "880": "#B5DBFA"}[ref]
    S = FONDS.get(piste, (0, 0, 0))[2]; tx = past if S else dark      # fond sombre : textes clairs
    def tr(o, x, y, h, col):
        x0, y0, x1, y1 = o["box"]; k = h / (y1 - y0); return f'<path transform="translate({x-x0*k:.3f} {y-y0*k:.3f}) scale({k:.5f})" fill-rule="evenodd" fill="{col}" d="{" ".join(o["d"])}"/>'
    def logo(cx, y, h, col=INK):      # tour et nom cote a cote, traces officiels non modifies
        tw, nh = h * .495, h * .66; nw = nh * 1574.3 / 339.4; x = cx - (tw + h*.2 + nw) / 2
        return tr(PAG, x, y, h, col) + tr(PAG["mot"], x + tw + h*.2, y + h*.25, nh, col)
    def toit(w, y0, y1, dy=0):        # toit de pagode : faite au centre, pans creux, pointes relevees aux aretes de la boite
        c = w / 2; return (f'M-1,{y0+4.5+dy} C{w*.03:.2f},{y0+8+dy} {w*.12:.2f},{y0+8.4+dy} {w*.23:.2f},{y0+6.4+dy} C{w*.36:.2f},{y0+4+dy} {w*.45:.2f},{y0+2+dy} {c},{y0+dy} '
                           f'C{w*.55:.2f},{y0+2+dy} {w*.64:.2f},{y0+4+dy} {w*.77:.2f},{y0+6.4+dy} C{w*.88:.2f},{y0+8.4+dy} {w*.97:.2f},{y0+8+dy} {w+1},{y0+4.5+dy}'), y1
    def tete(w):
        d, y1 = toit(w, 24.5, 54); d2, _ = toit(w, 24.5, 54, 1.7)
        return f'<rect width="{w}" height="158" fill="{base}"/><path d="{d} V-1 H-1Z" fill="{W0}"/><path d="{d} V{y1} H-1Z" fill="{dark}"/><path d="{d2}" fill="none" stroke="{W0}" stroke-width=".55" opacity=".9"/>'
    nom = NOM[ref]; a, b, nl = DESC[ref]; amp = lambda t: t.replace("&", "&amp;")
    def ing(n, x, y, s):
        if n == "Lavande": return lavande(x, y, s)
        if "êche" in n: return peche(x, y, s, n != "Pêche")
        g = f'<path transform="translate({x} {y+.35*s:.2f}) scale({s})" d="M-2,-1.5 Q0,-2.1 2,-1.5 Q2.2,.4 1.1,1.9 Q0,2.6 -1.1,1.9 Q-2.2,.4 -2,-1.5Z" fill="{FOND[n]}"/>' if n in FOND else ""
        return g + ic(n, x, y, s)
    st = "" if B else ' filter="url(#colle)"'
    grp = lambda L: "".join(f'<g{st}>{ing(*q)}</g>' for q in L)
    defs = '<defs><filter id="colle" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius=".75" result="m"/><feFlood flood-color="#FFFDF8"/><feComposite in2="m" operator="in" result="c"/><feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
    foot = (f'<rect x="-1" y="132" width="97" height="28" fill="{dark}"/>' + T(4.5, 149.6, 17.5, "×20", PO, W0, 800, "start", ls=-.5) + T(5.4, 154.8, 3.5, '20 × 2 g = 40 g <tspan font-size="4.4">℮</tspan>', PO, W0, 600, "start")
        + e["picto"](45, 139, 10.5, 9.6, W0, dark) + T(53, 143, 3.7, "Infusettes", PO, W0, 800, "start") + T(53, 147.2, 3.7, "pyramides", PO, W0, 800, "start") + T(53, 151.4, 3, "sous enveloppe", PO, W0, 600, "start") + e["seal"](85, 145, 7.6))
    front = (defs + tete(95) + logo(47.5, 3.6, 18.5) + T(47.5, 43.8, 8.6, FAM[ref], PO, W0, 800, ls=.1) + T(47.5, 50.8, 5, nom, PO, W0, 600)
        + '<g transform="translate(47.5 78.2) scale(.92) translate(-47.5 -72)">' + f'<circle cx="47.5" cy="72" r="24.5" fill="{past if B or S else W0}" opacity="{1 if B or S else .55}"/>' + e["steam"](47, 70, 16, dark if B else "#FFFFFF", gap=9, sw=2.4) + grp(POS[ref][0]) + e["cup_glass"](47, 71, 37, 23) + grp(POS[ref][1]) + '</g>'
        + "".join(T(47.5, 110.8 + 9.6 * q, 9.3, amp(t), PO, tx, 800, ls=-.2) for q, t in enumerate(b)) + T(47.5, 124, 2.4, amp(nl), PO, tx, 600) + foot + (coin_bio(T) if ref in BIO else ""))
    v = VRAI.get(ref, VR)
    L5 = [v[:3], ("L'infusette pyramide", "Les saveurs ont la place de se libérer", "Piramidebuiltje, meer ruimte voor smaak"), ("Fraîcheur préservée", "Chaque infusette dans son enveloppe", "Elk builtje apart verpakt"),
          ("2 g par infusette", "Le bon dosage pour une grande tasse", "2 g per builtje, de juiste dosering"), ("Une marque belge", "Liège, Namur, Rocourt, Waterloo", "Een Belgisch merk")]
    E5 = [v[3:], ("Pyramid bag", "Room for flavours", "to unfold"), ("Sealed freshness", "Each bag in its", "own envelope"), ("2 g per bag", "The right dose", "for a large cup"), ("A Belgian brand", "4 shops", "in Belgium")]
    p5 = e["pic5"]; hero = POS[ref][0][0][0] if ref != "279" else "Fraise"
    def pic(j, x, y): return f'<circle cx="{x}" cy="{y}" r="8" fill="{past if B else W0}"/>' + ing(hero, x, y + (1.1 if hero == "Bergamote" else 0), 2.3 if hero == "Bergamote" else 2.9) if j == 0 else (p5(j, x, y).replace(base, W0) if S else p5(j, x, y))
    P = lambda j: 71 + 18.7 * j
    side = (tete(92) + logo(46, 5, 15) + T(46, 43.6, 8, "5 bonnes raisons", PO, W0, 800) + T(46, 50.6, 5, "de choisir Teatower", PO, W0, 600) + T(46, 59, 2.9, "5 goede redenen om voor Teatower te kiezen", PO, tx, 600)
        + "".join(pic(j, 13, P(j)) + T(24.5, P(j) - 1.4, 5.5, q[0], PO, tx, 800, "start", ls=-.1) + T(24.5, P(j) + 3, 3.2, q[1], PO, tx, 600, "start") + T(24.5, P(j) + 6.6, 2.7, q[2], PO, tx, 500, "start") for j, q in enumerate(L5)))
    # cote gauche = 2 rabats de ~58 mm colles : tout le texte tient sur les 56 mm cote face avant, ingredients en grand sur le reste
    left = (tete(92) + logo(46, 5, 15) + T(46, 43.6, 8, "5 good reasons", PO, W0, 800) + T(46, 50.6, 5, "to choose Teatower", PO, W0, 600) + "".join(f"<g{st}>{ing(n_, 17, 73 + 26 * q, z * .88)}</g>" for q, (n_, z) in enumerate(PILE[ref][:2])) + qr(ref, T, tx)
        + "".join(pic(j, 45.5, P(j)) + T(55.5, P(j) - 1.8, 4.1, q[0], PO, tx, 800, "start", ls=-.1) + T(55.5, P(j) + 2.4, 3.2, q[1], PO, tx, 600, "start") + T(55.5, P(j) + 6, 3.2, q[2], PO, tx, 600, "start") for j, q in enumerate(E5)))
    top = f'<rect width="95" height="92" fill="{W0}"/>' + logo(47.5, 36, 20)
    return front, side, left, top
