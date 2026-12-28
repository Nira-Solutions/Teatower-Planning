# -*- coding: utf-8 -*-
"""V11 : 4 PDF 1:1 pour Boxmaker (calques et tons directs Cut / Crease / No Varnish, comme leur modele 1782024) + PNG a plat + PNG des dos.
Lancer apres : VER=v11 STYLE=inspi mockup_v9.py ... (voir build_v11.sh)"""
import os, re, json, subprocess, sys, tempfile, pymupdf
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import dos_v11 as D
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); O = os.path.join(H, "Boite_x20_semi_auto"); CH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
N = {"279": "Panier_de_grand-maman", "735": "Peche_de_vigne_BIO", "631": "The_des_amoureux", "880": "Blue_Earl_Grey_BIO"}
G = json.load(open(os.path.join(O, "gabarit_x20.json"))); K = 72/25.4; X0, Y0, PH = 4, 253, 286
url = lambda n: "file:///" + os.path.join(B, n).replace("\\", "/")
def ch(*a): return subprocess.run([CH, "--headless=new", f"--user-data-dir={tempfile.mkdtemp()}", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", *a], check=True, capture_output=True).stdout.decode("utf-8", "replace")
def ops(path, h):
    f = lambda c: "{:.3f} {:.3f}".format((float(c.split(",")[0])-X0)*K, h-(float(c.split(",")[1])-Y0)*K); o = []
    for a, t, z in re.findall(r"M([-\d.]+,[-\d.]+) ([LC])([^M]*)", path): o.append(f"{f(a)} m " + " ".join(f(c) for c in z.split()) + (" l S" if t == "L" else " c S"))
    return "\n".join(o)
zx, zy, zw, zh = D.ZONE; box = (183-zy-zh, 380.1+zx, zh, zw)        # zone DDM, coordonnees planche (dos : matrice 0 1 -1 0 183 380.1)
NV = [box, (217.6, 479.2, 20.2, 40.8), (467.3, 479.2, 20.2, 40.8), (13, 370, 8.8, 110)]
def faire(rn):
    r, n = rn
    tmp = os.path.join(B, f"v11art_{r}.pdf"); ch("--no-pdf-header-footer", f"--print-to-pdf={tmp}", url(f"v11plat_art_{r}.html"))
    d = pymupdf.open(tmp); assert len(d) == 1, len(d); p = d[0]; p.wrap_contents(); h = p.rect.height
    res = d.xref_get_key(p.xref, "Resources"); rx, pre = (int(res[1].split()[0]), "") if res[0] == "xref" else (p.xref, "Resources/")
    s = ""
    for nm, alt in (("Cut", "0 0 0 1"), ("Crease", "0 1 1 0"), ("NoVarnish", ".35 0 .45 0")):
        fn = d.get_new_xref(); d.update_object(fn, f"<</FunctionType 2/Domain[0 1]/C0[0 0 0 0]/C1[{alt}]/N 1>>")
        cs = d.get_new_xref(); d.update_object(cs, f"[/Separation/{nm.replace('NoVarnish', 'No#20Varnish')}/DeviceCMYK {fn} 0 R]")
        oc = d.add_ocg({"NoVarnish": "No Varnish"}.get(nm, nm), on=True)
        for k, v in ((f"ColorSpace/CS{nm}", f"{cs} 0 R"), (f"Properties/OC{nm}", f"{oc} 0 R")):
            dic, key = k.split("/")
            if d.xref_get_key(rx, pre + dic)[0] == "null": d.xref_set_key(rx, pre + dic, "<<>>")
            d.xref_set_key(rx, pre + k, v)
        body = ops(G["cut" if nm == "Cut" else "crease"], h) if nm != "NoVarnish" else "\n".join(f"{(x-X0)*K:.3f} {h-(y-Y0+b)*K:.3f} {a*K:.3f} {b*K:.3f} re S" for x, y, a, b in NV)
        s += f"\n/OC /OC{nm} BDC q /GSop gs /CS{nm} CS 1 SCN {.7 if nm != 'NoVarnish' else 1.4} w\n{body}\nQ EMC\n"
    if d.xref_get_key(rx, pre + "ExtGState")[0] == "null": d.xref_set_key(rx, pre + "ExtGState", "<<>>")
    gs = d.get_new_xref(); d.update_object(gs, "<</Type/ExtGState/OP true/op true/OPM 1>>"); d.xref_set_key(rx, pre + "ExtGState/GSop", f"{gs} 0 R")
    c = d.get_new_xref(); d.update_object(c, "<<>>"); d.update_stream(c, s.encode()); old = d.xref_get_key(p.xref, "Contents")[1]
    d.xref_set_key(p.xref, "Contents", f"[{old.strip('[]')} {c} 0 R]")
    out = os.path.join(H, "..", "00_EN_VIGUEUR_V11", "3_PDF_imprimeur", f"V11_Boite_x20_{r}_{n}_a_plat_5_langues.pdf"); d.save(out, garbage=3, deflate=True); d.close()
    q = pymupdf.open(out); pg = q[0]; pm = pg.get_pixmap(dpi=300); png = os.path.join(H, "..", "00_EN_VIGUEUR_V11", "2_A_plat_et_dos", f"V11_a_plat_{r}_{n}.png"); pm.save(png)
    log = [(r, [round(v/K, 1) for v in pg.rect[2:]], len(q), [o["name"] for o in q.get_ocgs().values()], pm.width, pm.height)]
    ch("--window-size=1900,3280", f"--screenshot={os.path.join(B, f'tex11_{r}_back.png')}", url(f"tex11_{r}_back.html"))
    # controle : aucun bloc de texte ne deborde
    t = open(os.path.join(B, f"tex11_{r}_back.html"), encoding="utf-8").read().replace("</body>", "<script>document.fonts.ready.then(()=>{document.title=[...document.querySelectorAll('.l4')].map(e=>(e.offsetHeight/20).toFixed(1)+'<='+(e.dataset.h/20)+(e.offsetHeight>e.dataset.h?' DEBORDE':'')).join(' | ')})</script></body>").replace("<head>", "<head><title>x</title>")
    open(os.path.join(B, f"_ctl_{r}.html"), "w", encoding="utf-8").write(t); log.append("  " + re.search(r"<title>(.*?)</title>", ch("--dump-dom", url(f"_ctl_{r}.html")))[1].replace("&lt;", "<")); return log
from concurrent.futures import ThreadPoolExecutor
for a in ThreadPoolExecutor(4).map(faire, N.items()): print(*a, sep="\n")
o = Image.new("RGB", (4*1900+5*60, 3160+120), "#F0ECE8")
for j, r in enumerate(N): o.paste(Image.open(os.path.join(B, f"tex11_{r}_back.png")).convert("RGB").crop((0, 0, 1900, 3160)), (60+j*1960, 60))
o.save(os.path.join(H, "..", "00_EN_VIGUEUR_V11", "2_A_plat_et_dos", "V11_Dos_5_langues.png"), optimize=True)
