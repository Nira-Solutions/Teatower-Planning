# -*- coding: utf-8 -*-
"""Habillage du display x8 Teatower (plan Prodigital 1-8 Eco display, visuel reel 'Teatower 1-4 Eco display.jpg'). Ecrit build/tex_d_*.html. 1 unite = 1 mm."""
import os, re
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(H, "build"); C1, C2 = "#E0523F", "#F0A48F"
s = open(os.path.join(H, "..", "..", "..", "brand", "Teatower_logo_compact.svg"), encoding="utf-8").read()
vb = re.search(r'viewBox="([^"]+)"', s).group(1); inner = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S).group(1)
def logo(x, y, w):
    r = w * .1; return (f'<path d="M{x},{y} H{x+w-r} Q{x+w},{y} {x+w},{y+r} V{y+w} H{x+r} Q{x},{y+w} {x},{y+w-r}Z" fill="#fff" stroke="{C2}" stroke-width="{w*.035}"/>'
        f'<svg x="{x+w*.1}" y="{y+w*.1}" width="{w*.8}" height="{w*.8}" viewBox="{vb}" style="color:#1E1A18" fill="#1E1A18">{inner}</svg>')
def flag(x, y, r, k): return f'<clipPath id="{k}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath><g clip-path="url(#{k})"><rect x="{x-r}" y="{y-r}" width="{r*2/3+.2}" height="{2*r}" fill="#111"/><rect x="{x-r/3}" y="{y-r}" width="{r*2/3+.2}" height="{2*r}" fill="#FFDA25"/><rect x="{x+r/3}" y="{y-r}" width="{r*2/3}" height="{2*r}" fill="#EF3340"/></g>'
def T(x, y, z, t, w=600): return f'<text x="{x}" y="{y}" font-size="{z}" font-family="Poppins" font-weight="{w}" fill="#fff" text-anchor="middle">{t}</text>'
F = {
 "header": (320, 364, f'<rect width="320" height="364" fill="{C1}"/><path d="M0,0 H320 V95 C230,150 120,140 0,88Z" fill="{C2}"/>' + flag(160, 42, 9, "f") + logo(110, 68, 100) + T(160, 215, 24, "THÉS &amp; INFUSIONS") + T(160, 246, 15, "Infusettes pyramides", 600)),
 "lip": (270, 64, f'<rect width="270" height="64" fill="{C1}"/>' + T(135, 41, 23, "THÉS &amp; INFUSIONS")),
 "foot": (270, 235, f'<rect width="270" height="235" fill="{C1}"/>' + logo(75, 52, 120)),
 "side": (400, 1379, f'<rect width="400" height="1379" fill="{C1}"/><path d="M0,1010 C130,1030 260,1100 400,1080 V1379 H0Z" fill="{C2}" opacity=".55"/><path d="M0,1090 C150,1080 260,1160 400,1150 V1379 H0Z" fill="{C2}" opacity=".6"/>' + logo(95, 170, 210)
    + '<g fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><path d="M165,500 H230 V530 Q230,560 197,560 Q165,560 165,530Z M230,508 q24,0 22,18 q-2,16 -25,15 M182,486 q-8,-10 0,-20 q8,-10 0,-20 M208,486 q-8,-10 0,-20 q8,-10 0,-20"/></g>' + T(200, 612, 34, "Thés &amp;") + T(200, 652, 34, "infusions") + flag(200, 748, 30, "g") + T(200, 832, 34, "Plus de 10 ans") + T(200, 872, 34, "de créations.")),
}
for k, (w, h, g) in F.items():
    z = 4 if k != "side" else 2
    open(os.path.join(B, f"tex_d_{k}.html"), "w", encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@600&display=block"><style>html,body{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w*z}" height="{h*z}" viewBox="0 0 {w} {h}">{g}</svg>')
    print(k, f"{w*z},{h*z}")
