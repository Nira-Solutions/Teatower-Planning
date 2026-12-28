# -*- coding: utf-8 -*-
"""V12 (retour Alex Gillis, 28/12/2026) : tour + nom cote a cote, nom du the dans un bandeau droit, signature = la tour du logo qui sort de la tasse comme un phare (rayons), grands ingredients, texte reduit,
5 raisons FR/NL a droite et EN a gauche. PISTE=a : une couleur de fond par recette ; PISTE=b : fond blanc unique, la couleur vient des ingredients. Appele par mockup_v9.py (VER=v12)."""
import math
NOM = {"279": ("Le panier de", "grand-maman"), "735": ("Pêche", "de vigne"), "631": ("Le thé", "des amoureux"), "880": ("Blue", "Earl Grey")}
DESC = {"279": ("Infusion de fruits", "fraise, mûre, cassis, framboise", "Vruchteninfusie: aardbei, braam, zwarte bes, framboos"),
        "735": ("Rooibos vert bio", "aromatisé, sans théine", "Groene rooibos bio, perziksmaak, zonder theïne"),
        "631": ("Thé vert", "fraise, rose & lavande", "Groene thee: aardbei, roos & lavendel"),
        "880": ("Thé noir bio", "bergamote & bleuet", "Zwarte thee bio: bergamot & korenbloem")}
# (ingredient, x, y, echelle) : derriere la tasse puis devant
POS = {"279": ([("Framboise", 80, 78, 4.7), ("Fraise", 14.5, 81, 5.3)], [("Mûre", 27, 97, 3.1), ("Cassis", 73, 99, 2.7)]),
       "735": ([("Pêche", 16.5, 83, 6.9), ("Souci", 83, 73, 3.6)], [("Demi-pêche", 76, 97, 5.6)]),
       "631": ([("Fraise", 14.5, 81, 5.3), ("Lavande", 82, 79, 3.7)], [("Rose", 27, 97, 3), ("Fraise", 74, 98, 2.7)]),
       "880": ([("Bergamote", 16.5, 83, 5), ("Bleuet", 80.5, 78, 4.8)], [("Bleuet", 28, 98, 2.6), ("Bergamote", 73, 98, 2.8)])}
FOND = {"Framboise": "#B81F42", "Mûre": "#2A1530"}   # comble les vides entre les grains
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
def faces(e, piste):
    T, ref, base, dark, ic, PO, PAG = (e[k] for k in ("T", "ref", "base", "dark", "ic", "PO", "PAG")); INK, W0 = "#0B0B0B", "#FFFDF8"; B = piste == "b"
    past = {"279": "#FFB3D1", "735": "#FFD58A", "631": "#BDEBB0", "880": "#B5DBFA"}[ref]
    def tr(o, x, y, h, col):
        x0, y0, x1, y1 = o["box"]; k = h / (y1 - y0); return f'<path transform="translate({x-x0*k:.3f} {y-y0*k:.3f}) scale({k:.5f})" fill-rule="evenodd" fill="{col}" d="{" ".join(o["d"])}"/>'
    def logo(cx, y, h, col=INK):      # tour et nom cote a cote, traces officiels non modifies
        tw, nh = h * .495, h * .66; nw = nh * 1574.3 / 339.4; x = cx - (tw + h*.2 + nw) / 2
        return tr(PAG, x, y, h, col) + tr(PAG["mot"], x + tw + h*.2, y + h*.25, nh, col)
    def tete(w):                      # bandeau blanc marque + bandeau droit pour le nom
        return f'<rect width="{w}" height="158" fill="{base}"/>', f'<rect x="-1" y="-1" width="{w+2}" height="26.5" fill="{W0}"/><rect x="-1" y="25" width="{w+2}" height="28.5" fill="{dark}"/>'
    def phare(cx, cy, R, n=18):       # rayons de lumiere autour de la tour, fondus vers le bas
        k = f"ph{ref}{int(cx)}{int(cy)}"; g = "".join(f'<path d="M{cx},{cy} L{cx+R*math.cos(a):.2f},{cy+R*math.sin(a):.2f} L{cx+R*math.cos(a+math.pi/n):.2f},{cy+R*math.sin(a+math.pi/n):.2f}Z" fill="url(#{k})"/>' for a in (2*math.pi*q/n + math.pi/n/2 for q in range(n)))
        c, o = (past, 1) if B else (W0, .62)
        return f'<radialGradient id="{k}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{R}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/><stop offset=".55" stop-color="{c}" stop-opacity="{o*.8}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>{g}'
    def tour(cx, y, h): return tr(PAG, cx - h*.2475, y, h, dark)
    n1, n2 = NOM[ref]; a, b, nl = DESC[ref]; amp = lambda t: t.replace("&", "&amp;")
    def ing(n, x, y, s):
        if "êche" in n: return peche(x, y, s, n != "Pêche")
        g = f'<path transform="translate({x} {y+.35*s:.2f}) scale({s})" d="M-2,-1.5 Q0,-2.1 2,-1.5 Q2.2,.4 1.1,1.9 Q0,2.6 -1.1,1.9 Q-2.2,.4 -2,-1.5Z" fill="{FOND[n]}"/>' if n in FOND else ""
        return g + ic(n, x, y, s)
    st = "" if B else ' filter="url(#colle)"'
    grp = lambda L: "".join(f'<g{st}>{ing(*q)}</g>' for q in L)
    defs = '<defs><filter id="colle" x="-20%" y="-20%" width="140%" height="140%"><feMorphology in="SourceAlpha" operator="dilate" radius=".75" result="m"/><feFlood flood-color="#FFFDF8"/><feComposite in2="m" operator="in" result="c"/><feMerge><feMergeNode in="c"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
    foot = (f'<rect x="-1" y="132" width="97" height="28" fill="{dark}"/>' + T(4.5, 149.6, 17.5, "×20", PO, W0, 800, "start", ls=-.5) + T(5.4, 154.8, 3.5, '20 × 2 g = 40 g <tspan font-size="4.4">℮</tspan>', PO, W0, 600, "start")
        + e["picto"](45, 139, 10.5, 9.6, W0, dark) + T(53, 143, 3.7, "Infusettes", PO, W0, 800, "start") + T(53, 147.2, 3.7, "pyramides", PO, W0, 800, "start") + T(53, 151.4, 3, "sous enveloppe", PO, W0, 600, "start") + e["seal"](85, 145, 7.6))
    fond, bande = tete(95)
    front = (defs + fond + phare(47.5, 72, 62) + bande + logo(47.5, 3.2, 18.8) + T(47.5, 37.4, 10.4, n1, PO, W0, 800, ls=-.2) + T(47.5, 47.6, 10.4, n2, PO, W0, 800, ls=-.2)
        + grp(POS[ref][0]) + tour(47.5, 55, 38.5) + e["cup_glass"](47.5, 87.4, 38, 20.3) + grp(POS[ref][1])
        + T(47.5, 116.4, 5.8, a, PO, dark, 800) + T(47.5, 121.2, 4.5, amp(b), PO, dark, 600) + T(47.5, 124.2, 2.5, amp(nl), PO, dark, 600) + foot)
    v = VRAI.get(ref, VR)
    L5 = [v[:3], ("L'infusette pyramide", "Les saveurs ont la place de se libérer", "Piramidebuiltje, meer ruimte voor smaak"), ("Fraîcheur préservée", "Chaque infusette dans son enveloppe", "Elk builtje apart verpakt"),
          ("2 g par infusette", "Le bon dosage pour une grande tasse", "2 g per builtje, de juiste dosering"), ("Une marque belge", "Liège, Namur, Rocourt, Waterloo", "Een Belgisch merk")]
    E5 = [v[3:], ("Pyramid bag", "Room for flavours", "to unfold"), ("Sealed freshness", "Each bag in its", "own envelope"), ("2 g per bag", "The right dose", "for a large cup"), ("A Belgian brand", "4 shops", "in Belgium")]
    p5 = e["pic5"]; hero = POS[ref][0][0][0] if ref != "279" else "Fraise"
    def pic(j, x, y): return f'<circle cx="{x}" cy="{y}" r="8" fill="{past if B else W0}"/>' + ing(hero, x, y, 2.9) if j == 0 else p5(j, x, y)
    P = lambda j: 66 + 20 * j
    side = ("".join(tete(92)) + logo(46, 5, 15) + T(46, 36.6, 8.4, "5 bonnes raisons", PO, W0, 800, ls=-.1) + T(46, 43.4, 5, "de choisir Teatower", PO, W0, 600) + T(46, 48.8, 2.9, "5 goede redenen om voor Teatower te kiezen", PO, W0, 600)
        + "".join(pic(j, 13, P(j)) + T(24.5, P(j) - 1.4, 5.5, q[0], PO, dark, 800, "start", ls=-.1) + T(24.5, P(j) + 3, 3.2, q[1], PO, dark, 600, "start") + T(24.5, P(j) + 6.6, 2.7, q[2], PO, dark, 500, "start") for j, q in enumerate(L5)))
    # cote gauche = 2 rabats de ~58 mm colles : tout le texte tient sur les 56 mm cote face avant, grande tour sur le reste
    F9, B9 = tete(92)
    left = (F9 + phare(18, 88, 60) + B9 + logo(46, 5, 15) + T(46, 38, 8.4, "5 good reasons", PO, W0, 800, ls=-.1) + T(46, 45.6, 5, "to choose Teatower", PO, W0, 600) + tr(PAG, 2.5, 79, 64, dark)
        + "".join(pic(j, 45.5, P(j)) + T(55.5, P(j) - 1.8, 4.1, q[0], PO, dark, 800, "start", ls=-.1) + T(55.5, P(j) + 2.4, 3.2, q[1], PO, dark, 600, "start") + T(55.5, P(j) + 6, 3.2, q[2], PO, dark, 600, "start") for j, q in enumerate(E5)))
    top = f'<rect width="95" height="92" fill="{W0}"/>' + logo(47.5, 36, 20)
    return front, side, left, top
