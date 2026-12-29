# -*- coding: utf-8 -*-
"""V9 (retour marketing, 17/12/2026) : logo officiel avec la tour sur bandeau constant, face avant allegee, 5 arguments sur le cote. Le BP reste en V8 (mockup_v3_pastel.py).
Boites x20 GMS, V3 pastel vif (Nicolas 17/12/2026 : jeune, tres remarquant en rayon). Issue de la V2 : tasse fumante + infusette dont l'etiquette porte le logo, Belgique tres presente.
Piste A « Le cachet » : tasse en verre, grand cachet rond belge, carte de Belgique sur le cote.
Piste B « Le drapeau » : tasse blanche, drapeau qui descend du dessus de la boite sur la face avant.
Regles : drapeau jamais dans le logo, pas de lisere tricolore en bas, « Marque belge » et jamais « the belge ».
Usage : mockup_v3_pastel.py <dossier_build> <logo.svg> <sources_top8>"""
import os, sys, json, math, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[1:4]; B = ARG[0]
SRC = open(os.path.join(HERE, "mockup_bp.py"), encoding="utf-8").read().split("\nW, H = 2300, 1000")[0].replace("shade=.14", "shade=.05")
MAP = json.load(open(os.path.join(HERE, "belgique_contour.json")))
PAG = json.load(open(os.path.join(HERE, "pagode.json")))   # pagode extraite du logo, non modifiee
BD, N = 76, 20
NOIR, JAUNE, ROUGE = "#000000", "#FDDA24", "#EF3340"
CREAM, INK = "#FFF8F2", "#1E1A18"
PF, PO = "Playfair Display", "Poppins"
# couleur de l'infusion (clair, fonce), type en clair, positions
LIQ = {"279": ("#D8324A", "#8E1230"), "832": ("#E8503F", "#A81F2A"), "735": ("#E07A2C", "#9A3B12"), "631": ("#D9C04A", "#A8891E")}
TYPE = {"279": ("INFUSION", "DE FRUITS"), "832": ("INFUSION", "DE FRUITS"), "735": ("ROOIBOS", "BIO"), "631": ("THÉ VERT", "PARFUMÉ")}
LIQ["880"] = ("#D2762B", "#7A3412"); TYPE["880"] = ("THÉ NOIR", "BIO")
# V3 : fond pastel, couleur vive (dessus, textes), rayon clair, texte fonce, halo derriere la tasse
PAL = {"279": ("#FFA6D2", "#E22B82", "#FFC9E4", "#9C0F55", "#FF6DB3"), "735": ("#FFC673", "#F5791F", "#FFE09A", "#9A3F05", "#FF9F45"),
       "631": ("#BDEBA0", "#3FA648", "#DAF6C6", "#1C5E2B", "#84D46C"), "880": ("#A8D8FF", "#2B7FE0", "#CFEAFF", "#123F85", "#64B2F7")}
# STYLE=doux : pastels mats en aplat, texte noir, sans rayons (Nicolas 17/12 : il aime les pastels de la marque Avril)
DOUX = os.environ.get("STYLE") == "doux"; PFX = "v4" if DOUX else "v3"
if DOUX: PAL = {"279": ("#F9BDD0", "#F291B3", "#FBD6E2", INK, "#F291B3"), "735": ("#FBC99B", "#F6A066", "#FDE0C2", INK, "#F6A066"),
                "631": ("#B9E0C2", "#84C899", "#D6EEDC", INK, "#84C899"), "880": ("#BCDDED", "#86BDDB", "#DAECF4", INK, "#86BDDB")}
# STYLE=inspi : principes releves sur la gamme Herbal Wonders (image de Nicolas, 17/12) : deux couleurs, marque enorme, un visuel, dessins a la main, phrase drole
INSPI = os.environ.get("STYLE") == "inspi"
if INSPI:
    PFX = "v5"
    PAL = {"279": ("#FF9FC6", "#CF0F45", "#FFC3DB", "#CF0F45", "#FF9FC6"), "735": ("#FFC55C", "#DB3F08", "#FFDC97", "#DB3F08", "#FFC55C"),
           "631": ("#A8E29B", "#5A2A9C", "#CBF0C2", "#5A2A9C", "#A8E29B"), "880": ("#9DD0F7", "#1B3FB5", "#C6E4FB", "#1B3FB5", "#9DD0F7")}
MOTS = {"279": ("Comme un goûter chez elle,", "sans devoir débarrasser."), "735": ("Un soir de fin d'été,", "à boire en chaussettes."),
        "631": ("À partager.", "Ou pas."), "880": ("L'Earl Grey qui a mis", "sa belle chemise bleue."), "832": ("", "")}
# saveurs d'abord, nom du produit ensuite (Nicolas 17/12)
SAV = {"279": ("Fraise, mûre,", "cassis, framboise"), "735": ("Pêche",), "631": ("Fraise, rose", "& lavande"), "880": ("Bergamote", "& bleuet"), "832": ("",)}
sys.path.insert(0, HERE); import textes_legaux as TL
VER = os.environ.get("VER", "v9"); PISTE = os.environ.get("PISTE", "a"); T9 = {"v9": "tex9", "v11": "tex11"}.get(VER, "tex12" + PISTE)   # VER=v11 : dos 5 langues (dos_v11.py)
if VER != "v9": import dos_v11 as D11
if VER == "v12": import faces_v12 as V12
U = [0]
def uid(p): U[0] += 1; return f"{p}{U[0]}"

def make(ref, i):
    sys.argv = ["mockup_bp.py", *ARG]
    ns = {"__name__": f"mk{ref}"}
    exec(SRC.replace('"boxes.json"), "279"]', f'"boxes.json"), "{ref}"]'), ns)
    gb = ns["gb"]; gb._CLIP[0] = gb._FLAG_N[0] = 1000 * (i + 1)
    base, dark, light, txt, pop = PAL[ref]; c = gb.CFG; X_left = ""; T, fr = ns["T"], ns["fruit"]
    if VER == "v12" and PISTE == "k":      # PISTE=k -> V13, Nicolas 28/12 : le vert doit ressortir pour le the vert, le rouge pour le rooibos
        base, dark, light, txt, pop = {"631": ("#A5DF8F", "#0F6B35", "#CBF0C2", "#0F6B35", "#A5DF8F"), "735": ("#FF7F66", "#A81405", "#FFC1B0", "#A81405", "#FF7F66")}.get(ref, PAL[ref])
    if VER == "v12" and PISTE in V12.FONDS: base = V12.FONDS[PISTE][1]   # fond unique : blanc (rejete), noir, bleu petrole
    L, fl = c["lid_lines"], c["flavours"]; l1, l2 = LIQ[ref]

    def rays(cx, cy, n=14, R=190):
        g = ""
        for k in range(0 if DOUX else n):
            a0 = 2 * math.pi * k / n; a1 = a0 + math.pi / n
            g += f'<path d="M{cx},{cy} L{cx+R*math.cos(a0):.2f},{cy+R*math.sin(a0):.2f} L{cx+R*math.cos(a1):.2f},{cy+R*math.sin(a1):.2f}Z" fill="{light}"/>'
        return g
    def steam(cx, y0, h, col, n=3, gap=7.5, sw=1.9):
        g = ""
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * gap; hh = h * (1 if k == n // 2 else .72); a = 3.1 * (1 if k % 2 else -1)
            g += (f'<path d="M{x:.2f},{y0} c{a},{-hh*.2:.2f} {a},{-hh*.32:.2f} 0,{-hh*.5:.2f} c{-a},{-hh*.18:.2f} {-a},{-hh*.32:.2f} 0,{-hh*.5:.2f}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" opacity="{.95 if k==n//2 else .75}"/>')
        return g
    def tag(x, y, w, rot):
        """etiquette papier de l'infusette : logo Teatower seul, agrafe en haut ; (x,y) = point d'accroche du fil"""
        if INSPI:     # vraie etiquette Teatower : carree, noire, logo blanc (Nicolas 17/12)
            lw = w * .78; lh = lw * 1346 * .885 / 1573
            return (f'<g transform="translate({x} {y}) rotate({rot})"><rect x="{-w/2+.9:.2f}" y="1.1" width="{w:.2f}" height="{w:.2f}" rx=".5" fill="#000" opacity=".22"/><rect x="{-w/2:.2f}" y="0" width="{w:.2f}" height="{w:.2f}" rx=".5" fill="#000000"/>'
                f'<svg x="{-lw/2:.2f}" y="{(w-lh)/2:.2f}" width="{lw:.2f}" height="{lh:.2f}" viewBox="384 487 1573 {1346*.885:.0f}" fill="#FFFFFF" style="color:#FFFFFF">{gb.logo_inner}</svg></g>')
        h = w * 1.06; cut = w * .16; lw = w * .78; lh = lw * 1346 * .885 / 1573
        shape = f'M{-w/2+cut:.2f},0 L{w/2-cut:.2f},0 L{w/2:.2f},{cut:.2f} L{w/2:.2f},{h:.2f} L{-w/2:.2f},{h:.2f} L{-w/2:.2f},{cut:.2f}Z'
        return (f'<g transform="translate({x} {y}) rotate({rot})"><path d="{shape}" transform="translate(.9 1.1)" fill="#000" opacity=".22"/><path d="{shape}" fill="#FFFDF8" stroke="#CDBBA3" stroke-width=".3"/>'
            f'<path d="{shape}" transform="translate(0 {h*.045:.2f}) scale(.91)" fill="none" stroke="{dark}" stroke-width=".55"/><rect x="-1.5" y="1.9" width="3" height=".75" rx=".3" fill="#9AA0A6"/>'
            f'<svg x="{-lw/2:.2f}" y="{(h-lh)/2+1.1:.2f}" width="{lw:.2f}" height="{lh:.2f}" viewBox="384 487 1573 {1346*.885:.0f}" fill="{INK}" style="color:{INK}">{gb.logo_inner}</svg></g>')
    def bag(x, y, w, h, op=1, fill="#FFF6E8", leaf=None):
        """sachet (mousseline) : haut pince, contenu visible en bas"""
        leaf = leaf or l2; k = uid("b")
        d = f'M{x-w*.16:.2f},{y:.2f} L{x+w*.16:.2f},{y:.2f} L{x+w/2:.2f},{y+h*.26:.2f} L{x+w/2:.2f},{y+h:.2f} L{x-w/2:.2f},{y+h:.2f} L{x-w/2:.2f},{y+h*.26:.2f}Z'
        rnd = random.Random(ref); dots = ""
        for _ in range(46):
            px, py = x + rnd.uniform(-.46, .46) * w, y + h * (.56 + .42 * rnd.random() ** .8)
            dots += f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rnd.uniform(.5, 1):.2f}" ry="{rnd.uniform(.28, .5):.2f}" transform="rotate({rnd.randint(0, 179)} {px:.2f} {py:.2f})" fill="{leaf}" opacity="{rnd.uniform(.6, .95):.2f}"/>'
        return (f'<g opacity="{op}"><clipPath id="{k}"><path d="{d}"/></clipPath><path d="{d}" fill="{fill}" opacity=".9"/><g clip-path="url(#{k})"><rect x="{x-w/2:.2f}" y="{y+h*.55:.2f}" width="{w}" height="{h}" fill="{leaf}" opacity=".32"/>{dots}</g>'
            f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width=".5" stroke-linejoin="round"/><line x1="{x-w*.5:.2f}" x2="{x+w*.5:.2f}" y1="{y+h*.26:.2f}" y2="{y+h*.26:.2f}" stroke="#fff" stroke-width=".35" opacity=".8"/></g>')

    def pyr(x, y, w, h, fill="#FFF6E8", leaf=None):
        """infusette PYRAMIDE (Nicolas 17/12 : detail important face a la concurrence) : sommet, arete avant, deux faces"""
        leaf = leaf or l2; k = uid("p"); A, G, R_, F = (x, y), (x - w*.5, y + h*.84), (x + w*.5, y + h*.78), (x + w*.12, y + h)
        P = lambda *q: "M" + " L".join(f"{a:.2f},{b:.2f}" for a, b in q) + "Z"
        rnd = random.Random(ref); dots = "".join(f'<ellipse cx="{px:.2f}" cy="{py:.2f}" rx="{rnd.uniform(.5, 1):.2f}" ry="{rnd.uniform(.28, .5):.2f}" transform="rotate({rnd.randint(0, 179)} {px:.2f} {py:.2f})" fill="{leaf}" opacity="{rnd.uniform(.6, .95):.2f}"/>'
            for px, py in ((x + rnd.uniform(-.5, .5) * w, y + h * (.55 + .45 * rnd.random() ** .8)) for _ in range(70)))
        return (f'<clipPath id="{k}"><path d="{P(A, G, F, R_)}"/></clipPath><path d="{P(A, G, F)}" fill="{fill}" opacity=".95"/><path d="{P(A, F, R_)}" fill="{fill}" opacity=".7"/>'
            f'<g clip-path="url(#{k})"><path d="M{x-w},{y+h*.56:.2f} Q{x},{y+h*.48:.2f} {x+w},{y+h*.56:.2f} V{y+h*1.1:.2f} H{x-w}Z" fill="{leaf}" opacity=".32"/>{dots}</g>'
            f'<path d="{P(A, G, F, R_)} M{x:.2f},{y:.2f} L{F[0]:.2f},{F[1]:.2f}" fill="none" stroke="#FFFFFF" stroke-width=".6" stroke-linejoin="round" stroke-linecap="round"/>')

    def picto(x, y, w, h, c, bg):
        """pictogramme pyramide avec fil et etiquette"""
        A, G, R_, F = (x, y), (x - w*.5, y + h*.82), (x + w*.5, y + h*.76), (x + w*.12, y + h); s = lambda q: f"{q[0]:.2f},{q[1]:.2f}"
        dots = "".join(f'<circle cx="{x+dx*w:.2f}" cy="{y+dy*h:.2f}" r="{h*.034:.2f}" fill="{c}"/>' for dx, dy in ((-.28, .74), (-.16, .67), (-.13, .81), (0, .74), (-.02, .88), (.19, .7), (.31, .73), (.2, .84)))
        return (f'<path d="M{s(A)} C{x+w*.1:.2f},{y-h*.34:.2f} {x+w*.5:.2f},{y-h*.3:.2f} {x+w*.5:.2f},{y+h*.02:.2f}" fill="none" stroke="{c}" stroke-width=".55" stroke-linecap="round"/><rect x="{x+w*.36:.2f}" y="{y+h*.02:.2f}" width="{w*.28:.2f}" height="{w*.28:.2f}" rx=".3" fill="{c}"/>'
            f'<path d="M{s(A)} L{s(G)} L{s(F)} L{s(R_)}Z M{s(A)} L{s(F)}" fill="none" stroke="{c}" stroke-width=".75" stroke-linejoin="round" stroke-linecap="round"/>{dots}')

    def cup_glass(cx, ry, W, H):
        k = uid("g"); e = W * .085; b = ry + H; hw, bw = W / 2, W * .33; s = ry + H * .2
        def body(i_, top):     # profil du verre
            return (f'M{cx-hw+i_:.2f},{top:.2f} C{cx-hw+i_:.2f},{ry+H*.62:.2f} {cx-bw-3+i_:.2f},{b-i_:.2f} {cx-bw+4:.2f},{b-i_:.2f} L{cx+bw-4:.2f},{b-i_:.2f} C{cx+bw+3-i_:.2f},{b-i_:.2f} {cx+hw-i_:.2f},{ry+H*.62:.2f} {cx+hw-i_:.2f},{top:.2f}')
        g = (f'<defs><linearGradient id="{k}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{l1}"/><stop offset="1" stop-color="{l2}"/></linearGradient><clipPath id="{k}c"><path d="{body(1.5, s)} Z"/></clipPath></defs>'
            f'<ellipse cx="{cx}" cy="{b+1.2}" rx="{W*.62:.2f}" ry="3.6" fill="#000" opacity=".16"/><ellipse cx="{cx}" cy="{b+.2}" rx="{W*.6:.2f}" ry="3.4" fill="#FFFDF8"/><ellipse cx="{cx}" cy="{b-.4}" rx="{W*.42:.2f}" ry="2" fill="#E9DCCB"/>')
        hx = cx + hw
        g += f'<path d="M{hx-1.2:.2f},{ry+H*.2:.2f} C{hx+11:.2f},{ry+H*.12:.2f} {hx+9.5:.2f},{ry+H*.76:.2f} {hx-5:.2f},{ry+H*.72:.2f}" fill="none" stroke="#FFFFFF" stroke-width="3.4" opacity=".92"/><path d="M{hx-1.2:.2f},{ry+H*.2:.2f} C{hx+11:.2f},{ry+H*.12:.2f} {hx+9.5:.2f},{ry+H*.76:.2f} {hx-5:.2f},{ry+H*.72:.2f}" fill="none" stroke="{light}" stroke-width="1.5"/>'
        g += f'<path d="{body(0, ry)} Z" fill="#FFFFFF" opacity=".5"/><path d="{body(1.5, s)} Z" fill="url(#{k})"/>'
        bx = cx - W * (.05 if INSPI else .2); bw_ = min(W * .42, H * .56) if INSPI else W * .4; bh_ = H * (.5 if INSPI else .62); by_ = 5.2 if INSPI else 3.2
        g += f'<g clip-path="url(#{k}c)">{(pyr if INSPI else bag)(bx, s+by_, bw_, bh_)}</g>'
        g += f'<ellipse cx="{cx}" cy="{s:.2f}" rx="{hw-1.5:.2f}" ry="{e*.9:.2f}" fill="{l1}"/><ellipse cx="{cx}" cy="{s:.2f}" rx="{hw-1.5:.2f}" ry="{e*.9:.2f}" fill="#fff" opacity=".28"/>'
        g += f'<path d="{body(0, ry)}" fill="none" stroke="#FFFFFF" stroke-width="1"/><ellipse cx="{cx}" cy="{ry}" rx="{hw}" ry="{e:.2f}" fill="#fff" fill-opacity=".22" stroke="#FFFFFF" stroke-width="1.1"/>'
        g += f'<path d="M{cx-hw+3.4:.2f},{ry+H*.3:.2f} C{cx-hw+3.6:.2f},{ry+H*.55:.2f} {cx-hw+5.4:.2f},{ry+H*.72:.2f} {cx-hw+7.6:.2f},{ry+H*.83:.2f}" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" opacity=".7"/>'
        # fil : du sachet, par-dessus le bord avant, puis etiquette
        q_ = .29 if INSPI else .2; rx = cx + W * q_; rim = ry + e * math.sqrt(max(0, 1 - (2*q_) ** 2))   # petite etiquette (Nicolas 17/12)
        g += f'<path d="M{bx:.2f},{s+by_+.2:.2f} C{bx+1:.2f},{s-2:.2f} {rx-5:.2f},{ry-1.5:.2f} {rx:.2f},{rim:.2f} L{rx+.6:.2f},{ry+H*.34:.2f}" fill="none" stroke="#FFFFFF" stroke-width=".7" stroke-linecap="round"/>'
        return g + tag(rx + .6, ry + H * .33, min(W * .235, 11) if INSPI else W * .5, -5)

    def cup_white(cx, ry, W, H):
        k = uid("w"); e = W * .1; b = ry + H; hw, bw = W / 2, W * .27
        body = f'M{cx-hw:.2f},{ry} C{cx-hw:.2f},{ry+H*.66:.2f} {cx-bw-4:.2f},{b:.2f} {cx-bw+2:.2f},{b:.2f} L{cx+bw-2:.2f},{b:.2f} C{cx+bw+4:.2f},{b:.2f} {cx+hw:.2f},{ry+H*.66:.2f} {cx+hw:.2f},{ry}Z'
        hx = cx + hw; hd = f'M{hx-1:.2f},{ry+H*.18:.2f} C{hx+12:.2f},{ry+H*.1:.2f} {hx+9:.2f},{ry+H*.74:.2f} {hx-6:.2f},{ry+H*.7:.2f}'
        g = (f'<defs><linearGradient id="{k}" x1="0" x2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".62" stop-color="#FFFAF3"/><stop offset="1" stop-color="#E2D3C0"/></linearGradient></defs>'
            f'<ellipse cx="{cx}" cy="{b+1.6}" rx="{W*.68:.2f}" ry="4.2" fill="#000" opacity=".16"/><ellipse cx="{cx}" cy="{b+.4}" rx="{W*.66:.2f}" ry="4" fill="#FFFDF8"/><ellipse cx="{cx}" cy="{b-.2}" rx="{W*.46:.2f}" ry="2.4" fill="#E6D8C6"/>'
            f'<path d="{hd}" fill="none" stroke="#E2D3C0" stroke-width="4.2"/><path d="{hd}" fill="none" stroke="#FFFDF8" stroke-width="3"/><path d="{body}" fill="url(#{k})"/>'
            f'<ellipse cx="{cx}" cy="{ry}" rx="{hw}" ry="{e:.2f}" fill="#FFFFFF" stroke="#E6D8C6" stroke-width=".4"/><ellipse cx="{cx}" cy="{ry+.7:.2f}" rx="{hw-1.8:.2f}" ry="{e-1:.2f}" fill="{l2}"/><ellipse cx="{cx}" cy="{ry+1.1:.2f}" rx="{hw-3:.2f}" ry="{e-1.7:.2f}" fill="{l1}"/>')
        rim = ry + e * .97
        g += f'<path d="M{cx-9:.2f},{ry+.8:.2f} C{cx-6:.2f},{ry-3:.2f} {cx-2:.2f},{ry+1:.2f} {cx-1:.2f},{rim:.2f} L{cx-.6:.2f},{ry+H*.3:.2f}" fill="none" stroke="{INK}" stroke-width=".55" stroke-linecap="round"/>'
        return g + tag(cx - .6, ry + H * .28, W * .5, -4)

    def seal(cx, cy, r):
        k = uid("s"); ri = r * .64; rt = r * .755
        return (f'<circle cx="{cx+.5}" cy="{cy+.8}" r="{r+.7}" fill="#000" opacity=".2"/><circle cx="{cx}" cy="{cy}" r="{r+.7}" fill="{CREAM}"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}"/>'
            f'<clipPath id="{k}"><circle cx="{cx}" cy="{cy}" r="{ri}"/></clipPath><circle cx="{cx}" cy="{cy}" r="{ri+.5}" fill="{CREAM}"/>'
            f'<g clip-path="url(#{k})">' + "".join(f'<rect x="{cx-ri+j*ri*2/3:.2f}" y="{cy-ri}" width="{ri*2/3+.05:.2f}" height="{2*ri}" fill="{q}"/>' for j, q in enumerate((NOIR, JAUNE, ROUGE))) + '</g>'
            f'<path id="{k}t" d="M{cx-rt:.2f},{cy} A{rt:.2f},{rt:.2f} 0 0 1 {cx+rt:.2f},{cy}" fill="none"/><path id="{k}u" d="M{cx-r*.9:.2f},{cy} A{r*.9:.2f},{r*.9:.2f} 0 0 0 {cx+r*.9:.2f},{cy}" fill="none"/>'
            f'<text font-family="{PO}" font-weight="600" font-size="{r*.235:.2f}" fill="{CREAM}" letter-spacing="{r*.035:.2f}" text-anchor="middle"><textPath href="#{k}t" startOffset="50%">MARQUE</textPath></text>'
            f'<text font-family="{PO}" font-weight="600" font-size="{r*.235:.2f}" fill="{CREAM}" letter-spacing="{r*.05:.2f}" text-anchor="middle"><textPath href="#{k}u" startOffset="50%">BELGE</textPath></text>')
    def carte(cx, y, w):
        k = uid("m"); s = w / 100; h = MAP["h"] * s
        return (f'<g transform="translate({cx-w/2:.2f} {y}) scale({s:.4f})"><clipPath id="{k}"><path d="{MAP["d"]}"/></clipPath><path d="{MAP["d"]}" fill="#000" opacity=".2" transform="translate(1.6 2.4)"/>'
            f'<g clip-path="url(#{k})"><rect width="33.5" height="100" fill="{NOIR}"/><rect x="33.3" width="33.5" height="100" fill="{JAUNE}"/><rect x="66.6" width="34" height="100" fill="{ROUGE}"/></g><path d="{MAP["d"]}" fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linejoin="round"/></g>'), h
    def foot(w): return (f'<rect y="121" width="{w}" height="14" fill="{dark}"/>' + T(w/2, 127.6, 4.8, f"{N} INFUSETTES", PO, INK if DOUX else "#FFFFFF", 800, ls=.3) + T(w/2, 132.2, 2.8, "SOUS ENVELOPPE", PO, INK if DOUX else "#FFFFFF", 600, ls=.4))
    def nom(y, s=8.4): 
        s = min(s, 59 / (max(map(len, L)) * .6)); return T(36, y, s, L[0], PO, txt, 800, ls=-.15) + T(36, y + s * 1.04, s, L[1], PO, txt, 800, ls=-.15)
    def side(y0, y_ean=103):
        step = 8.2
        return "".join(fr(n, 16, y0 + j * step, .88) + T(23, y0 + 1.5 + j * step, 4.2, n, PO, txt, 600, "start") for j, n in enumerate(fl)) + ns["ean13"](BD/2-17, y_ean, 34, 25)
    F4 = {4: [(9, 109.5, 2.3), (20.5, 113.5, 1.8), (51.5, 112.5, 1.6), (62.5, 109.5, 2.2)], 3: [(10, 110, 2.3), (62, 109.5, 2.2), (51.5, 113, 1.5)], 2: [(10.5, 109.5, 2.7), (61.5, 110, 2.5)]}[len(fl)]
    a, b_ = TYPE[ref]
    # ---- piste A
    A_front = (f'<rect width="72" height="135" fill="{base}"/>' + rays(33, 86) + f'<circle cx="33" cy="86" r="31.5" fill="{pop}"/>'
        + ns["logo_block"](36, 5, 19) + T(36, 30.3, 4.7, f"{a} {b_}", PO, txt, 800, ls=.4) + nom(39, 9.4)
        + steam(28, 67, 16, CREAM) + cup_glass(31, 70.5, 44, 38) + "".join(fr(n, x, y, s) for n, (x, y, s) in zip(fl, F4)) + seal(59.5, 61.5, 10.8) + foot(72))
    m, mh = carte(BD/2, 12, 52)
    A_side = (f'<rect width="{BD}" height="135" fill="{light}"/>' + m + T(BD/2, 64, 6.2, "Marque belge", PO, txt, 800) + T(BD/2, 69, 2.9, "créatrice de thés et d'infusions", PO, txt, 600) + side(76.5 if len(fl) > 2 else 80, 107.5))
    # dessus : logo Teatower seul, en encadre (Nicolas 17/12), aussi en haut de la face avant ; pas de drapeau autour
    A_top = f'<rect width="72" height="{BD}" fill="{pop}"/>' + ns["logo_block"](36, BD/2-16.6, 36)
    # ---- piste C : la vapeur de la tasse devient la pagode du logo (Nicolas 17/12)
    def pagode(cx, y, h, col):
        x0, y0, x1, y1 = PAG["box"]; k = h / (y1 - y0)
        return f'<path transform="translate({cx-(x0+x1)/2*k:.3f} {y-y0*k:.3f}) scale({k:.5f})" fill-rule="evenodd" fill="{col}" d="{" ".join(PAG["d"])}"/>'
    wisp = lambda x, y, s: f'<path d="M{x},{y} c{3*s},-3 {3*s},-5 0,-8 c{-3*s},-3 {-3*s},-5 0,-8" fill="none" stroke="#FFFFFF" stroke-width="1.7" stroke-linecap="round" opacity=".8"/>'
    FC = {4: [(8, 110, 2.1), (17.5, 114.5, 1.5), (56.5, 113.5, 1.35), (65, 110, 1.8)], 3: [(9, 110.5, 2.1), (64, 109.5, 2), (56, 114, 1.3)], 2: [(9, 110, 2.4), (62.5, 110.5, 2.3)]}[len(fl)]
    C_front = (f'<rect width="72" height="135" fill="{base}"/>' + rays(33, 80) + f'<circle cx="33" cy="80" r="33" fill="{pop}"/>'
        + ns["logo_block"](36, 4, 15) + T(36, 24.2, 4.5, f"{a} {b_}", PO, txt, 800, ls=.4) + nom(32.5, 9)
        + wisp(16, 76, 1) + wisp(43, 76, -1) + pagode(29.5, 46.5, 34, "#FFFFFF") + cup_glass(29.5, 81, 42, 28.5)
        + "".join(fr(n, x, y, s) for n, (x, y, s) in zip(fl, FC)) + seal(60, 60, 9.6) + foot(72))
    # ---- piste D : marque enorme, deux couleurs
    def trace(o, x, y, w, col):
        x0, y0, x1, y1 = o["box"]; k = w / (x1 - x0)
        return f'<path transform="translate({x-x0*k:.3f} {y-y0*k:.3f}) scale({k:.5f})" fill-rule="evenodd" fill="{col}" d="{" ".join(o["d"])}"/>'
    def doodles(pts):
        g = ""
        for kind, x, y, s in pts:
            p = {"star": "M0,-3 L.8,-.8 L3,0 L.8,.8 L0,3 L-.8,.8 L-3,0 L-.8,-.8Z", "ray": "M0,-1.4 L0,-3.4 M1.2,-.9 L2.8,-2.3 M-1.2,-.9 L-2.8,-2.3", "loop": "M-4,1 C-2,-3 0,-3 0,0 C0,2.4 -2.4,2 -1.6,0 C-.6,-2.6 3,-2.4 4,1",
                 "heart": "M0,2.6 C-4,-.4 -2.4,-3.4 0,-1.2 C2.4,-3.4 4,-.4 0,2.6Z", "dots": "M-2,0 l.01,0 M0,-1.4 l.01,0 M2,.2 l.01,0"}[kind]
            g += f'<path transform="translate({x} {y}) scale({s})" d="{p}" fill="none" stroke="{dark}" stroke-width="{(1.5 if kind=="dots" else .75)/s:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
        return g
    DO = [("star", 9, 36, 1), ("loop", 11.5, 47, 1), ("heart" if ref == "631" else "star", 46.5, 32, .7), ("heart" if ref == "631" else "ray", 66.5, 65, .9), ("loop", 62, 55.5, .85)]
    q1, q2 = MOTS[ref]
    FD = {4: [(10, 80, 3.3), (20.5, 87.5, 2.1), (56.5, 87.5, 1.6), (63.5, 78.5, 2.8)], 3: [(11, 81, 3.5), (62.5, 78, 3.2), (56.5, 90, 1.5)], 2: [(12.5, 80, 4.1), (60.5, 84, 3.1)]}[len(fl)]
    S_ = SAV[ref]; fs = {"279": 7.4, "735": 15, "631": 8.5, "880": 8.6}.get(ref, 8); y1 = 99 + (fs * .9 if len(S_) > 1 else 14)
    D_front = (f'<rect width="72" height="135" fill="{base}"/>' + T(36, 6.6, 2.35, "MARQUE BELGE CRÉATRICE DE THÉS ET D'INFUSIONS", PO, dark, 600, ls=.12)
        + trace(PAG["mot"], 3.5, 10, 65, dark) + '<g transform="translate(0,-4.2)">' + doodles(DO) + steam(32, 54.5, 23, "#FFFFFF", gap=9, sw=2.3) + cup_glass(32, 57.5, 41, 31)
        + "".join(fr(n, x, y, s) for n, (x, y, s) in zip(fl, FD)) + seal(59.5, 40, 9.4)
        + T(36, 98.6, 3.3, f"{a} {b_}", PO, dark, 600, ls=.5)
        + "".join(T(36, y1 + j * fs * 1.09, fs, m, PO, dark, 800, ls=-.15) for j, m in enumerate(S_))
        + T(36, 121.3, 4.5, " ".join(L), PF, dark, 700) + T(36, 125.2, 2.5, f"{q1} {q2}", PF, dark, 500, it=True)
        + "</g>"
        + f'<rect x="0" y="122.6" width="72" height="12.4" fill="{dark}"/>' + T(4, 132.6, 10.6, f"×{N}", PO, base, 800, "start", ls=-.3) + picto(31.5, 126, 8.6, 7.2, base, dark)
        + T(40, 127, 3.6, "Infusettes", PO, base, 800, "start") + T(40, 130.5, 3.6, "pyramides", PO, base, 800, "start") + T(40, 133.4, 2.4, "sous enveloppe", PO, base, 600, "start"))
    D_side = (f'<rect width="{BD}" height="135" fill="{base}"/>' + carte(BD/2, 10, 56)[0] + T(BD/2, 66, 7.6, "Marque belge", PF, dark, 700) + T(BD/2, 71.2, 2.9, "créatrice de thés et d'infusions", PO, dark, 600) + "".join(fr(n, 14, 78.5 + 7.8 * j, 1) + T(22.5, 80.4 + 7.8 * j, 5.6, n, PO, dark, 800, "start") for j, n in enumerate(fl)) + ns["ean13"](BD/2-17, 109.5, 34, 23))
    D_top = f'<rect width="72" height="{BD}" fill="{base}"/>' + ns["logo_block"](36, BD/2-16.6, 36)
    # ---- boite semi-auto x20 (gabarit Boxmaker 169899 raccourci) : face 95 x 158, cote 92 x 158, dessus 95 x 92
    Xo = [("star", 10, 36, 1.1), ("loop", 12, 48, 1.1), ("heart" if ref == "631" else "star", 63, 33, .8), ("heart" if ref == "631" else "ray", 89, 62, 1), ("loop", 83, 56, .9)]
    XF = {4: [(13, 75, 3.8), (26.5, 82, 2.2), (71, 82.5, 1.8), (81, 73, 3.2)], 3: [(14, 75, 4), (80.5, 71.5, 3.4), (74, 83, 1.3)], 2: [(16, 74, 4.6), (79, 79, 3.4)]}[len(fl)]
    xs = {"279": 9.2, "735": 17, "631": 10, "880": 10.2}.get(ref, 9); x1 = 95.4 + (xs * .95 if len(S_) > 1 else 14.6)
    # V8 : regles du BP etiquettes (denomination « aromatise », FR / NL / EN, quantite au recto, dessins = ingredients de la recette)
    tl = TL.D[ref] if ref in TL.D else TL.D["279"]
    def ic(n, x, y, s):
        if n == "Souci": return f'<g style="filter:none">{fr("Bleuet", x, y, s)}</g>'.replace("#3F6FD6", "#F58A1F").replace("#2C52A8", "#C9590A").replace("#26398A", "#8A3A08").replace("#7D98F0", "#FFC25A")
        if n != "Rooibos vert": return fr(n, x, y, s)
        g = ""
        for a0, l0 in ((-32, 7), (0, 8.8), (30, 7.4)):
            g += f'<g transform="rotate({a0} 0 4)"><path d="M0,4.2 V{4.2-l0}" stroke="#6F8F33" stroke-width=".4" stroke-linecap="round"/>' + "".join(f'<path d="M0,{2.6-k*.62:.2f} l{q*.62:.2f},-1.75" stroke="{("#7FA83C", "#5E8A2E")[k % 2]}" stroke-width=".42" stroke-linecap="round"/>' for k in range(int((l0-1.6)/.62)) for q in (-1, 1)) + '</g>'
        return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'
    S_ = tl.get("saveurs", S_); xs = tl.get("taille", xs); dz = tl.get("dessins", fl)
    if ref == "735": XF = [(15.5, 70, 3.2), (80.5, 73.5, 3.5)]
    if ref == "631": XF = [(14, 75, 4), (26.5, 81, 2.2), (78.5, 79, 1.75), (84, 69, 2.7)]
    xs = min(xs, 9.7) if len(S_) > 1 else xs; Xo = Xo[:3] + Xo[4:] if ref == "631" else Xo
    x1 = 105.4 if len(S_) > 1 else 110.6
    BAND = os.environ.get("BANDEAU", "clair"); bb, bi = ("#0B0B0B", "#FFFFFF") if BAND == "noir" else ("#FFFDF8", "#0B0B0B")
    def logo_off(cx, y, w):     # logo officiel complet (tour + nom), sans « Belgian Tea House »
        h = w * 1346 * .885 / 1573
        return f'<svg x="{cx-w/2:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="384 487 1573 {1346*.885:.0f}" fill="{bi}" style="color:{bi}">{gb.logo_inner}</svg>'
    def env(x, y, w, c):        # pictogramme enveloppe d'infusette
        h = w * 1.18
        return f'<g fill="none" stroke="{c}" stroke-width=".75" stroke-linejoin="round" stroke-linecap="round"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx=".7"/><path d="M{x:.2f},{y+h*.16:.2f} H{x+w:.2f}" stroke-dasharray="1 .9"/></g>' + picto(x + w*.46, y + h*.42, w*.5, h*.4, c, dark)
    Xo = [("star", 11, 46, 1.1), ("loop", 12.5, 57, 1.1), ("heart" if ref == "631" else "star", 66, 41.5, .8)] + ([("ray", 89, 63.5, 1)] if ref in ("735", "880") else [])
    BH = 37.5; XF = [(x + (3.5 if ref == "735" and x < 40 else 0), y - .6, s * (1 if ref != "735" else .92)) for x, y, s in XF]
    ty = tl["nom"]; pw = 72 if len(ty[0]) > 24 else 60
    duo = len(S_) > 1; xs = {"279": 10.1, "735": 14.6, "631": 11.4, "880": 12}[ref]; x1 = 111.6 if duo else 115.5
    X_front = (f'<rect width="95" height="158" fill="{base}"/><rect x="-1" y="-1" width="97" height="{BH+1}" fill="{bb}"/>' + logo_off(47.5, 2.4, 43.5)
        + '<g transform="translate(0,5.2)">' + doodles(Xo) + steam(43, 51, 17, "#FFFFFF", gap=11, sw=2.6) + cup_glass(43, 54, 50, 29.5) + "".join(ic(n, x, y, s) for n, (x, y, s) in zip(dz, XF)) + '</g>' + seal(81, 51, 9.8)
        + f'<rect x="{47.5-pw/2}" y="92.6" width="{pw}" height="9.2" rx="4.6" fill="{dark}"/>' + T(47.5, 97, 3.7, ty[0], PO, "#FFFFFF", 800) + T(47.5, 100.2, 2.4, ty[1], PO, "#FFFFFF", 600)
        + "".join(T(47.5, x1 + j * xs * .98, xs, m, PO, dark, 800, ls=-.2) for j, m in enumerate(S_)) + T(47.5, 128.6 if duo else 124.6, 4.6, " ".join(L), PF, dark, 700)
        + f'<rect x="-1" y="132" width="97" height="28" fill="{dark}"/>' + T(5.5, 149.4, 17.5, f"×{N}", PO, base, 800, "start", ls=-.5) + T(6.2, 154.6, 3.5, "20 × 2 g = 40 g ℮", PO, base, 600, "start")
        + picto(50.5, 138.2, 10.5, 9.4, base, dark) + T(50, 151.2, 3.1, "Infusettes", PO, base, 800) + T(50, 154.6, 3.1, "pyramides", PO, base, 800)
        + env(73.5, 135.6, 10, base) + T(78.5, 151.2, 3.1, "Fraîcheur", PO, base, 800) + T(78.5, 154.6, 3.1, "sous enveloppe", PO, base, 800))
    # cote : 5 arguments, tous verifiables (marque belge, vrais ingredients, pyramide, enveloppe, dosage)
    vrai = {"279": ("De vrais fruits", "Pas de poudre : on voit la pomme,", "les baies et l'hibiscus.", "Echt fruit, geen poeder"),
            "735": ("De vrais ingrédients", "Pas de poudre : on voit la pomme,", "le citron et les fleurs de souci.", "Echte ingrediënten, geen poeder"),
            "631": ("De vrais ingrédients", "Pas de poudre : on voit les fraises", "et les boutons de rose.", "Echte ingrediënten, geen poeder"),
            "880": ("De vrais ingrédients", "Pas de poudre : on voit les feuilles", "et les fleurs de bleuet.", "Echte ingrediënten, geen poeder")}[ref]
    ARG5 = [vrai, ("L'infusette pyramide", "De la place pour que", "les saveurs se libèrent.", "Piramidebuiltje, meer ruimte voor smaak"),
            ("Fraîcheur préservée", "Chaque infusette garde son", "parfum dans son enveloppe.", "Elk builtje apart verpakt"),
            ("2 g par infusette", "Le bon dosage pour une grande", "tasse de 25 cl.", "2 g per builtje, de juiste dosering"),
            ("Une marque belge", "Nos boutiques : Liège, Namur,", "Rocourt et Waterloo.", "Een Belgisch merk")]
    def pic5(j, cx, cy):
        g = f'<circle cx="{cx}" cy="{cy}" r="8" fill="{dark}"/>'
        if j == 0: return g.replace(dark, "#FFFDF8") + ic(dz[0], cx, cy + (0 if ref != "735" else 1), 1.35 if ref != "735" else 1.1)
        if j == 1: return g + picto(cx - .6, cy - 4.2, 9.2, 8.4, base, dark)
        if j == 2: return g + env(cx - 4.1, cy - 4.9, 8.2, base)
        if j == 3: return g + T(cx, cy + 2.1, 6.4, "2 g", PO, base, 800)
        return g + carte(cx, cy - 5, 12.4)[0]
    X_side = (f'<rect width="92" height="158" fill="{base}"/><rect x="-1" y="-1" width="94" height="{BH+1}" fill="{bb}"/>' + T(46, 15.5, 8.2, "5 bonnes raisons", PO, bi, 800, ls=-.1) + T(46, 24, 6.2, "de choisir Teatower", PO, bi, 600) + T(46, 30.4, 3.2, "5 goede redenen om Teatower te kiezen", PO, bi, 600)
        + "".join(pic5(j, 14, 50.5 + 22.6 * j) + T(26, 47.6 + 22.6 * j, 5.5, a1, PO, dark, 800, "start", ls=-.1) + T(26, 52.2 + 22.6 * j, 3.3, a2, PO, dark, 600, "start") + T(26, 56 + 22.6 * j, 3.3, a3, PO, dark, 600, "start") + T(26, 59.8 + 22.6 * j, 2.6, a4, PO, dark, 400, "start") for j, (a1, a2, a3, a4) in enumerate(ARG5)))
    X_top = f'<rect width="95" height="92" fill="{bb}"/>' + logo_off(47.5, 27, 50)
    # dos : encoche de pouce a gauche (u < 13, v 66-92), panneau blanc 15.5-91, bas : eurofeuille (bio) + emplacement EAN
    eu = ""
    if tl["bio"]:
        e = re.sub(r"^.*?<svg[^>]*>", "", open(os.path.join(HERE, "eurofeuille.svg"), encoding="utf-8").read(), flags=re.S).rsplit("</svg>", 1)[0]
        eu = f'<svg x="18" y="132.5" width="20.2" height="13.5" viewBox="0 0 400 268">{e}</svg>' + "".join(T(18, 149 + 2.8 * j, 2.3, t, PO, INK, 600, "start") for j, t in enumerate(("BE-BIO-01", "Agriculture UE/non UE")))
        eu += T(18, 154.6, 2.3, "EU-/niet-EU-landbouw", PO, INK, 600, "start")
    X_back = (f'<rect width="95" height="158" fill="{base}"/><rect x="-1" y="-1" width="97" height="14.2" fill="{bb}"/>' + trace(PAG["mot"], 15.5, 3.4, 23, bi) + T(91, 6.6, 3.8, " ".join(L), PF, dark if BAND != "noir" else bi, 700, "end") + T(91, 10.4, 2.5, " ".join(S_).replace("&", "&amp;") if "&amp;" not in " ".join(S_) else " ".join(S_), PO, dark, 600, "end")
        + '<rect x="15.5" y="14.6" width="75.5" height="141.2" rx="2" fill="#FFFDF8"/><g transform="translate(17.5 16)">' + TL.dos(ref, dark, 71.5, 115.6) + '</g>' + eu
        + ns["ean13"](54, 132.5, 35, 22) + '<rect x="56.5" y="139.5" width="30" height="5.6" fill="#FFE600"/>' + T(71.5, 143.3, 2.9, "EAN à attribuer", PO, "#000", 600))
    if VER != "v9":
        X_front = X_front.replace("40 g ℮", '40 g <tspan font-size="4.4">℮</tspan>')
        e = re.sub(r"^.*?<svg[^>]*>", "", open(os.path.join(HERE, "eurofeuille.svg"), encoding="utf-8").read(), flags=re.S).rsplit("</svg>", 1)[0]
        X_back = D11.dos(ref, dark, base, bb, bi, trace(PAG["mot"], 6.2, 2.4, 21, bi), T, " ".join(L), " ".join(V12.DESC[ref][1]).replace("&", "&amp;") if VER == "v12" else " ".join(S_), e)   # V14 : memes saveurs au dos que sur la face
    if VER == "v12": X_front, X_side, X_left, X_top = V12.faces({**globals(), **locals()}, PISTE)
    # ---- piste B : le drapeau descend du dessus sur l'avant
    fh = 19
    flag = lambda w, h: "".join(f'<rect x="{w/3*j:.2f}" width="{w/3+.05:.2f}" height="{h}" fill="{q}"/>' for j, q in enumerate((NOIR, JAUNE, ROUGE)))
    rub = lambda cx, y, w: f'<rect x="{cx-w/2+.4}" y="{y+.7}" width="{w}" height="10" rx="1.2" fill="#000" opacity=".22"/><rect x="{cx-w/2}" y="{y}" width="{w}" height="10" rx="1.2" fill="{CREAM}"/>' + T(cx, y+7, 5.8, "MARQUE BELGE", PO, INK, 600, ls=.5)
    B_front = (f'<rect width="72" height="135" fill="{base}"/>' + rays(35, 91) + f'<circle cx="35" cy="91" r="28" fill="{pop}"/>' + flag(72, fh) + f'<rect y="{fh}" width="72" height=".9" fill="{CREAM}"/>' + rub(36, 4.5, 56)
        + ns["logo_block"](36, 23, 17) + T(36, 44.5, 4.3, f"{a} {b_}", PO, txt, 800, ls=.4) + nom(52.6, 8.8)
        + steam(33, 76, 12, CREAM, sw=1.6) + cup_white(32.5, 79.5, 40, 29.5) + "".join(fr(n, x, y + .5, s) for n, (x, y, s) in zip(fl, F4)) + foot(72))
    B_side = (f'<rect width="{BD}" height="135" fill="{light}"/><rect width="{BD}" height="{fh}" fill="{ROUGE}"/><rect y="{fh}" width="{BD}" height=".9" fill="{CREAM}"/>'
        + T(BD/2, 9, 5.8, "Marque belge", PO, CREAM, 800) + T(BD/2, 14.5, 2.9, "créatrice de thés et d'infusions", PO, CREAM, 600) + T(BD/2, 33, 6.5, "La recette", "Caveat", dark) + side(43.5, 107.5) + carte(BD/2, 74, 37)[0])
    B_top = A_top
    out = dict(name=c["name"], defs=gb.DEFS)
    for q, f in (("A", (A_front, A_side, A_top)), ("B", (B_front, B_side, B_top)), ("C", (C_front, A_side, A_top)), ("D", (D_front, D_side, D_top))):
        ns["etui"] = lambda *_, f=f: f
        out[q] = dict(front=f[0], side=f[1], top=f[2], box=ns["box_E"](0, 0, BD, N))
    out["X"] = dict(under=D11.dessous(ref, ns["ean13"]) if VER != "v9" else "", left=X_left, front=X_front, side=X_side, top=X_top, back=X_back, base=base, dark=dark, band=bb)
    return out
R = [make(r, i) for i, r in enumerate(("279", "735", "631", "880"))]
css = (D11.CSS if VER != "v9" else "") + TL.CSS + open(os.path.join(B, "fonts_local.css"), encoding="utf-8").read() + "@font-face{font-family:Poppins;font-weight:800;src:url(poppins800.woff)}"
if INSPI: lab_bg = ('#FFE3EC', '#F9BFD0')
else: lab_bg = ('#FBF7F2', '#E9DFD5')
HEAD = '''<defs><radialGradient id="bg" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#FBF7F2"/><stop offset="1" stop-color="#E9DFD5"/></radialGradient>
<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="16"/></filter></defs>'''.replace('#FBF7F2', lab_bg[0]).replace('#E9DFD5', lab_bg[1])
def lab(x, y, t, s=26, w=600): return f'<text x="{x}" y="{y}" font-family="Poppins" font-weight="{w}" font-size="{s}" fill="#4A2E1F" text-anchor="middle">{t}</text>'
def page(nm, W, H, body):
    open(os.path.join(B, nm), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{HEAD}<rect width="{W}" height="{H}" fill="url(#bg)"/>{body}</svg></body></html>')
def flat(r, svg, w, x, y, k, h=135): return f'<rect x="{x+10}" y="{y+14}" width="{w*k}" height="{h*k}" fill="#3a2a22" opacity=".16" filter="url(#blur)"/><svg x="{x}" y="{y}" width="{w*k}" height="{h*k}" viewBox="0 0 {w} {h}" overflow="hidden">{r["defs"]}{svg}</svg>'
NOTE = "95 × 92 × 158 mm · maquette de travail, pas un BAT"
for q in ("D" if INSPI else "ABC"):
    page(f"{VER}_x.html", 2300, 1000, "".join(f'<g transform="translate({70+i*555} 770) scale(1.28)">{r[q]["box"]}</g>' + lab(325+i*555, 915, r["name"]) for i, r in enumerate(R)) + lab(1150, 972, NOTE, 19, 400))
    r = R[0]
    page(f"{VER}_faces_{os.environ.get('BANDEAU','clair')}.html", 2600, 1120, (flat(r, r[q]["front"], 72, 90, 60, 7.2) + flat(r, r[q]["side"], BD, 740, 60, 7.2) + flat(R[3], R[3][q]["front"], 72, 1400, 60, 3.6) + flat(R[2], R[2][q]["front"], 72, 1400, 580, 3.6)) if q != "D" else "".join(flat(R[i], R[i]["X"][k], w, x, y, z, 158) for i, k, w, x, y, z in ((0, "front", 95, 60, 60, 6.3), (0, "side", 92, 700, 60, 6.3), (1, "front", 95, 1330, 60, 3.05), (2, "front", 95, 1660, 60, 3.05), (3, "front", 95, 1990, 60, 3.05), (1, "side", 92, 1330, 575, 3.05), (2, "side", 92, 1660, 575, 3.05), (3, "side", 92, 1990, 575, 3.05))))
if INSPI:
    # 1. textures pour le rendu 3D (20 px/mm), avec la predecoupe en filigrane sur la face
    perf = '<g fill="none" stroke="#000" stroke-opacity=".28" stroke-width=".3"><path d="M0,132 H40 M55,132 H95" stroke-dasharray="2.4 1.2"/><path d="M40,132 A7.5,7.5 0 0 1 55,132"/></g>'
    for rf, r in zip(("279", "735", "631", "880"), R):
        for nm, w, h in (("front", 95, 158), ("side", 92, 158), ("top", 95, 92), ("back", 95, 158), *((("left", 92, 158),) if VER == "v12" else ())):
            if VER == "v12" and nm == "front": perf = perf.replace(".28", ".2")
            open(os.path.join(B, f"{T9}_{rf}_{nm}.html"), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} html,body{{margin:0}}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="{w*20}" height="{h*20}" viewBox="0 0 {w} {h}">{r["defs"]}{r["X"][nm]}{perf if nm == "front" else ""}</svg></body></html>')
    # 2. mise a plat sur le gabarit x20 (gabarit_x20.json, en mm), page PDF a l'echelle 1:1
    G = json.load(open(os.path.join(HERE if "HERE" in globals() else os.path.dirname(os.path.abspath(__file__)), "Boite_x20_semi_auto", "gabarit_x20.json")))
    X0, Y0, PW, PH = 4, 253, 526.4, 286
    for rf, r in zip(("279", "735", "631", "880"), R):
        x = r["X"]; pl = lambda m, w, h, s: f'<g transform="matrix({m})"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" overflow="hidden">{s}</svg></g>'
        art = (f'<rect x="{X0}" y="{Y0}" width="{PW}" height="{PH}" fill="{x["base"]}"/><rect x="432.5" y="379.5" width="97.9" height="95.6" fill="{x["dark"]}"/>'
            + f'<rect x="275" y="{Y0}" width="37.5" height="{PH}" fill="{x["band"]}"/><rect x="183" y="{Y0}" width="92.2" height="{PH}" fill="{x["band"]}"/><rect x="145.5" y="474.6" width="37.6" height="65" fill="{x["band"]}"/>'
            + pl("0 -1 1 0 275 475.1", 95.6, 158, x["front"]) + pl("0 -1 1 0 275 379.5", 92, 158, x["side"]) + pl("0 -1 1 0 183 474.6", 95, 92, x["top"]) + pl("0 1 -1 0 183 380.1", 95, 158, x["back"])
            + '<path d="M217.6,479.2 H237.8 V510 L227.8,520 H217.6Z M467.3,479.2 H487.5 V510 L477.5,520 H467.3Z M13,370 H21.8 V480 H13Z" fill="#fff"/>' + x["under"])
        if VER == "v12":      # V14 : cote anglais sur les 2 rabats du bas (x 275-433 = avant, x 25-183 = arriere), motif identique dans le recouvrement ; fonds perdus prolonges
            lf = lambda m: pl(m, 92, 158, x["left"]); W0 = "#FFFDF8"
            art = (f'<rect x="{X0}" y="{Y0}" width="{PW}" height="{PH}" fill="{x["base"]}"/>'
                + f'<rect x="183" y="{Y0}" width="92.2" height="{PH}" fill="{W0}"/><rect x="171.6" y="{Y0}" width="11.6" height="127.3" fill="{W0}"/>'
                + f'<rect x="275" y="{Y0}" width="29.2" height="35" fill="{W0}"/><rect x="304" y="{Y0}" width="25" height="35" fill="{x["dark"]}"/>'
                + f'<path d="M436,{Y0} H{X0+PW} V{Y0+PH} H434.9 V480 L432.7,474.6 V379.5 H436Z" fill="{x["dark"]}"/>'
                + lf("0 -1 1 0 275 567.1") + lf("0 1 -1 0 183 475.1")
                + pl("0 -1 1 0 275 475.1", 95.6, 158, x["front"]) + pl("0 -1 1 0 275 379.5", 92, 158, x["side"]) + pl("0 -1 1 0 183 474.6", 95, 92, x["top"]) + pl("0 1 -1 0 183 380.1", 95, 158, x["back"])
                + '<path d="M217.6,479.2 H237.8 V510 L227.8,520 H217.6Z M467.3,479.2 H487.5 V510 L477.5,520 H467.3Z M13,370 H21.8 V480 H13Z" fill="#fff"/>' + x["under"])
        for nm, ln in (("plat", 1), ("plat_art", 0)):
            lines = f'<g fill="none" stroke-width=".35"><path d="{G["crease"]}" stroke="#E6002A"/><path d="{G["cut"]}" stroke="#111"/></g>' if ln else ""
            open(os.path.join(B, f"{VER}{nm}_{rf}.html"), "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css} @page{{size:{PW}mm {PH}mm;margin:0}} html,body{{margin:0}} svg.p{{display:block;width:{PW}mm;height:{PH-.2}mm}} *{{-webkit-print-color-adjust:exact}}</style></head><body><svg class="p" xmlns="http://www.w3.org/2000/svg" viewBox="{X0} {Y0} {PW} {PH}">{r["defs"]}{art}{lines}</svg></body></html>')
print("ok")
