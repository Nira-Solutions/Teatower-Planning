# -*- coding: utf-8 -*-
"""Rendu 3D realiste des 4 boites x20 (Blender Cycles). Usage : blender -b -P rendu_blender.py -- <dossier_build> <scene|rayon> <sortie.png> [echantillons] [largeur]
Textures : build/tex_<ref>_<front|side|top>.png (STYLE=inspi bash build_v3.sh puis captures). Unite = cm."""
import bpy, bmesh, math, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; B, MODE, OUT = A[:3]; SPP = int(A[3]) if len(A) > 3 else 64; WID = int(A[4]) if len(A) > 4 else 1200
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = S.collection
def lin(h): return tuple(((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (1, 3, 5))) + (1,)
def mat(name, col=None, img=None, rough=.5, coat=0, trans=0, ior=1.45, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .25
    p.inputs["Transmission Weight"].default_value = trans; p.inputs["IOR"].default_value = ior
    if col: p.inputs["Base Color"].default_value = lin(col)
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(B, img), check_existing=True); t.extension = "EXTEND"; t.interpolation = "Cubic"; nt.links.new(t.outputs[0], p.inputs["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 18; n.inputs["Detail"].default_value = 8; b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .02
        g = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], n.inputs["Vector"]); nt.links.new(n.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
    return m
def add(me, loc=(0, 0, 0), rz=0, mats=(), smooth=False, bevel=0, seg=3):
    o = bpy.data.objects.new(me.name, me); C.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz))
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = seg; b.limit_method = "ANGLE"; b.harden_normals = False
    return o
TEX = os.environ.get("TEX", "tex")   # tex = V8 (BP), tex9 = V9
BASE = {"279": "#FF9FC6", "735": "#FFC55C", "631": "#A8E29B", "880": "#9DD0F7"}
MB = {}
V11 = TEX.startswith(("tex11", "tex12"))   # V11 : 6 faces distinctes (dos 5 langues, dessous code-barres, cote gauche uni)
def boite(ref, x, y, z, rz, rx=0):
    W, D, H = 9.5, 9.2, 15.8; me = bpy.data.meshes.new("boite"); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    if ref not in MB: MB[ref] = [mat(f"{ref}{k}", img=f"{TEX}_{ref}_{k}.png", rough=.42, coat=.12, bump=.05) for k in (("front", "side", "top", "back", "left", "bottom") if V11 else ("front", "side", "top"))] + [mat(f"{ref}u", BASE[ref], rough=.45)]
    v = [bm.verts.new((sx*W/2, sy*D/2, h)) for h in (0, H) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for idx, mi, uvs in (((0, 1, 5, 4), 0, 1), ((1, 2, 6, 5), 1, 1), ((4, 5, 6, 7), 2, 1), ((2, 3, 7, 6), 3, 1), ((3, 0, 4, 7), 4 if V11 else 1, 1), ((3, 2, 1, 0), 5 if V11 else 3, 1)):
        f = bm.faces.new([v[i] for i in idx]); f.material_index = mi
        for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); o = add(me, (x, y, z), rz, MB[ref], bevel=.07)
    if rx: o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); return o
    # rabat du couvercle : fente fine sur les cotes, 0,4 mm sous l'arete du dessus
    me2 = bpy.data.meshes.new("fente"); bm = bmesh.new()
    for s in (-1, 1):
        q = [bm.verts.new((s*(W/2+.002), a, b)) for a, b in ((-D/2+.12, H-.13), (D/2-.12, H-.13), (D/2-.12, H-.10), (-D/2+.12, H-.10))]; bm.faces.new(q)
    bm.to_mesh(me2); add(me2, (x, y, z), rz, [MB.setdefault("f", mat("f", "#6A5A58", rough=.9))]); return o
def cyl(r, h, loc, col, seg=160):
    me = bpy.data.meshes.new("socle"); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h/2)); bm.to_mesh(me)
    o = add(me, loc, 0, [mat("socle", col, rough=.6, bump=.12)], bevel=.12, seg=4)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o
def bloc(w, d, h, loc, col, rz=0, rough=.6, bevel=.12):
    me = bpy.data.meshes.new("bloc"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, verts=bm.verts, vec=(w, d, h)); bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, h/2)); bm.to_mesh(me)
    return add(me, loc, rz, [mat("bloc", col, rough=rough, bump=.1)], bevel=bevel)
def tour(profil, loc, m, n=160):
    me = bpy.data.meshes.new("tour"); bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in profil]; es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs+es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2*math.pi, steps=n, use_merge=True, use_duplicate=False); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me)
    o = add(me, loc, 0, [m], smooth=True); s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 2; return o
def fil(pts, r, loc, m, rz=0):
    cu = bpy.data.curves.new("fil", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 8; cu.resolution_u = 24; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
    for p, c in zip(sp.bezier_points, pts): p.co = c; p.handle_left_type = p.handle_right_type = "AUTO"
    cu.materials.append(m); o = bpy.data.objects.new("fil", cu); C.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); return o
def lampe(loc, cible, size, power, col="#FFFFFF"):
    l = bpy.data.lights.new("l", "AREA"); l.size = size; l.energy = power; l.color = lin(col)[:3]; o = bpy.data.objects.new("l", l); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(cible)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def camera(loc, cible, mm, focus, fstop):
    c = bpy.data.cameras.new("c"); c.lens = mm; c.clip_end = 2000; c.dof.use_dof = True; c.dof.focus_distance = focus; c.dof.aperture_fstop = fstop; o = bpy.data.objects.new("c", c); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector(cible)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); S.camera = o
def sachet(base, a, rz):
    """infusette pyramide : voile transparent, 4 soudures, feuilles et fruits visibles dedans ; rend le sommet"""
    R = a/math.sqrt(3); h = a*math.sqrt(2/3); V = [Vector((R*math.cos(math.radians(rz+k)), R*math.sin(math.radians(rz+k)), 0)) for k in (-90, 30, 150)] + [Vector((0, 0, h))]
    voile = mat("voile", "#FFF8EC", rough=.5); voile.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .3
    me = bpy.data.meshes.new("pyramide"); bm = bmesh.new(); v = [bm.verts.new(p) for p in V]; [bm.faces.new([v[i] for i in f]) for f in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (2, 1, 0))]
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True); bm.to_mesh(me); add(me, base, 0, [voile], smooth=False)
    blanc = mat("soudure", "#FFFFFF", rough=.6); up = []
    for i, k in ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)):
        cu = bpy.data.curves.new("s", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .035; sp = cu.splines.new("POLY"); sp.points.add(1); sp.points[0].co = (*V[i], 1); sp.points[1].co = (*V[k], 1); cu.materials.append(blanc); o = bpy.data.objects.new("s", cu); C.objects.link(o); o.location = base
    import random; rn = random.Random(7); feuilles = [mat("f1", "#5B1420", rough=.7), mat("f2", "#8C1F2E", rough=.7), mat("f3", "#3A2418", rough=.8), mat("f4", "#C8553A", rough=.7), mat("f5", "#6F7A35", rough=.8)]
    for n in range(420):
        w = [-math.log(rn.random()) for _ in range(4)]; w[3] *= .42; tot = sum(w); p = sum((V[q]*(w[q]/tot) for q in range(4)), Vector()); p = p*.9 + Vector((0, 0, h*.028))
        me = bpy.data.meshes.new("feuille"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); L_ = rn.uniform(.08, .17); bmesh.ops.scale(bm, verts=bm.verts, vec=(L_, L_*rn.uniform(.3, .6), L_*rn.uniform(.2, .45))); bm.to_mesh(me)
        o = add(me, Vector(base)+p, 0, [feuilles[min(4, int(rn.random()**1.4*5))]]); o.rotation_euler = [rn.uniform(0, 6.28) for _ in range(3)]
    return Vector(base)+V[3]
def tasse(x, y, z, rz):
    """tasse en verre, the, infusette dedans, fil par-dessus le bord, etiquette carree noire"""
    L = (x, y, z); blanc = mat("porcelaine", "#FFFDF8", rough=.18, coat=.4); verre = mat("verre", "#FFFFFF", rough=0, trans=1, ior=1.47)
    tour([(0, 0), (4.2, 0), (4.6, .1), (7.2, .95), (7.35, 1.05), (7.2, 1.12), (4.4, .4), (0, .35)], L, blanc)
    tour([(0, .4), (2.4, .4), (3.0, .55), (3.75, 1.9), (4.1, 4.2), (4.2, 6.6), (4.12, 6.72), (4.02, 6.6), (3.92, 4.2), (3.57, 2.0), (2.85, .8), (2.3, .7), (0, .7)], L, verre)
    the = mat("the", "#C8461E", rough=0, trans=1, ior=1.33); nt = the.node_tree; the.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
    ab = nt.nodes.new("ShaderNodeVolumeAbsorption"); ab.inputs["Color"].default_value = lin("#F07A3C"); ab.inputs["Density"].default_value = .38; nt.links.new(ab.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    tour([(0, .69), (2.3, .69), (2.86, .79), (3.58, 1.99), (3.93, 4.2), (3.985, 5.4), (0, 5.4)], L, the)
    fil([(0, -3.85, 5.6), (0, -5.0, 6.1), (0, -6.5, 5.2), (0, -6.5, 3.2), (0, -5.1, 2.0), (0, -3.7, 2.2)], .34, L, verre, rz + 90)
    sachet((x-.75, y-1.0, z+1.75), 3.0, 20)
    # fil et etiquette (a l'avant de la tasse)
    a = math.radians(-68); d = lambda r, h: (r*math.cos(a), r*math.sin(a), h)
    fil([(-.75, -1.0, 1.75+3.0*math.sqrt(2/3)), d(2.2, 6.3), d(4.13, 6.83), d(4.33, 6.2), d(4.36, 5.0)], .035, L, mat("coton", "#FFFFFF", rough=.9))
    me = bpy.data.meshes.new("etiq"); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); q = [bm.verts.new(c) for c in ((-.85, 0, -1.7), (.85, 0, -1.7), (.85, 0, 0), (-.85, 0, 0))]; f = bm.faces.new(q)
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); e = add(me, (x+4.42*math.cos(a), y+4.42*math.sin(a), z+5.05), 0, [mat("etiq", img="tex_etiquette.png", rough=.45)]); e.rotation_euler = (math.radians(-4), math.radians(3), a+math.pi/2)
    s = e.modifiers.new("s", "SOLIDIFY"); s.thickness = .04
def quad(pts, img, M):
    me = bpy.data.meshes.new("q"); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); f = bm.faces.new([bm.verts.new(M @ Vector(p)) for p in pts])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); return add(me, mats=[mat("d_"+img, img=img, rough=.5, coat=.05)])
def display8(cx, cy, rz):
    """display x8 Teatower aux cotes du plan Prodigital (cm) : 31 x 40 au sol, flancs 137,9, tablettes a 23,5 / 55,6 / 86,9 / 118,1 ; 2 boites de front x 4 en profondeur"""
    from mathutils import Matrix
    M = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z"); cor = "#E0523F"
    def b(w, d, h, x, y, z, col, bev=.08): p = M @ Vector((x, y, z)); return bloc(w, d, h, p, col, rz, .55, bev)
    for s in (-1, 1): b(2, 40, 137.9, s*14.5, 0, 0, cor)
    b(27, .5, 137.9, 0, 19.6, 0, "#F3F1EE", 0); b(32, .5, 36.4, 0, 18.9, 131.5, cor, .15)
    quad([(-16, 18.64, 131.5), (16, 18.64, 131.5), (16, 18.64, 167.9), (-16, 18.64, 167.9)], "tex_d_header.png", M)
    quad([(-15.51, 20, 0), (-15.51, -20, 0), (-15.51, -20, 137.9), (-15.51, 20, 137.9)], "tex_d_side.png", M); quad([(15.51, -20, 0), (15.51, 20, 0), (15.51, 20, 137.9), (15.51, -20, 137.9)], "tex_d_side.png", M)
    for n, (z, ref) in enumerate(zip((118.1, 86.9, 55.6, 23.5), ("279", "735", "631", "880"))):
        b(27, 38, .5, 0, 0, z-.5, "#F3F1EE", 0)
        if n < 3: b(27, .4, 6.4, 0, -19.3, z-6.5, cor, .03); quad([(-13.5, -19.52, z-6.5), (13.5, -19.52, z-6.5), (13.5, -19.52, z-.1), (-13.5, -19.52, z-.1)], "tex_d_lip.png", M)
        for i in range(2):
            for p in range(4): q = M @ Vector(((i-.5)*11.6+.1*math.sin(n*5+i*3+p), -14.3+p*9.35+.1*math.cos(n+i*7), z)); boite(ref, *q, rz+1.2*math.sin(n*4+i*2.3+p))
    b(27, .4, 23.5, 0, -19.3, 0, cor, .03); quad([(-13.5, -19.52, 0), (13.5, -19.52, 0), (13.5, -19.52, 23.5), (-13.5, -19.52, 23.5)], "tex_d_foot.png", M)
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
def cyclo(col):
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .7
    me = bpy.data.meshes.new("fond"); bm = bmesh.new(); pr = [(-90, 0), (30, 0)] + [(30+14*math.sin(t*math.pi/40), 14-14*math.cos(t*math.pi/40)) for t in range(1, 21)] + [(44, 120)]
    a = [bm.verts.new((-140, y, z)) for y, z in pr]; b = [bm.verts.new((140, y, z)) for y, z in pr]
    for i in range(len(pr)-1): bm.faces.new((a[i], b[i], b[i+1], a[i+1]))
    bm.to_mesh(me); add(me, mats=[mat("fond", col, rough=.85)], smooth=True)
    lampe((-50, -45, 62), (0, 0, 8), 34, 36000); lampe((55, -45, 35), (0, 0, 8), 45, 12000, "#F2F4FF"); lampe((0, 10, 70), (0, 0, 5), 40, 10000)
if MODE == "dos":
    # V11 : les 4 dos en 5 langues, presque de face pour rester lisibles
    cyclo("#F8C6D2")
    for i, r in enumerate(("279", "735", "631", "880")): boite(r, -18.6+i*12.4, 0, 0, 180)
    camera((0, -118, 11), (0, 0, 7.7), 74, 113, 16); RAT = .42
elif MODE.startswith("faces_"):
    # V11 : une recette sous toutes ses faces : face + cote, dos, couchee (dessous avec code-barres + face), dessus vu de haut
    r = MODE[6:]; cyclo({"279": "#FBD5E3", "735": "#FCE3BF", "631": "#D9F0D2", "880": "#D3E6F8"}[r])
    boite(r, -20.5, 0, 0, -34); boite(r, -3.6, 1, 0, 180); boite(r, 12.6, -5, 4.6, 0, -90); boite(r, 28, 0, 0, 34)
    camera((3.6, -108, 44), (3.6, 0, 7.0), 62, 114, 16); RAT = .44
elif MODE.startswith("six_"):
    # V14 : les 6 faces d'une recette, chacune tournee vers la camera, sur deux gradins etiquetes
    r = MODE[4:]; fond, grad, enc = {"279": ("#FBD5E3", "#FDE9F0", "#B00F3E"), "735": ("#FBD3C6", "#FDE8E0", "#A81405"), "631": ("#D9F0D2", "#ECF8E8", "#0F6B35"), "880": ("#D3E6F8", "#EAF3FC", "#1B3DB5")}[r]
    cyclo(fond); H2 = 21.5; bloc(46, 13, H2, (0, 9, 0), grad); bloc(46, 21, 2.6, (0, -9, 0), grad)
    boite(r, -14.6, 8.6, H2, -9); boite(r, 0, 8.6, H2, -90); boite(r, 14.6, 8.6, H2, 189)
    boite(r, -14.6, -12.4, 2.6, 81); boite(r, 0, -1.2, 2.6+4.6, 0, 90); boite(r, 14.6, -17, 2.6+4.6, 0, -90)
    for y, z, noms in ((2.5, H2-1.35, ("Face avant", "Côté français / néerlandais", "Dos")), (-19.5, 1.3, ("Côté anglais + QR code", "Dessus", "Dessous + code-barres"))):
        for i, t in enumerate(noms):
            cu = bpy.data.curves.new("nom", "FONT"); cu.body = t; cu.size = 1.0; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf", check_existing=True); cu.materials.append(mat("encre", enc)); o = bpy.data.objects.new("nom", cu); C.objects.link(o); o.location = (-14.6+i*14.6, y-.03, z); o.rotation_euler = (math.radians(90), 0, 0)
    camera((0, -150, 42), (0, 0, 19.0), 98, 152, 22); RAT = .9
elif MODE == "scene":
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .6
    # fond continu (cyclo)
    me = bpy.data.meshes.new("fond"); bm = bmesh.new(); pr = [(-90, 0), (22, 0)] + [(22+14*math.sin(t*math.pi/40), 14-14*math.cos(t*math.pi/40)) for t in range(1, 21)] + [(36, 120)]
    a = [bm.verts.new((-140, y, z)) for y, z in pr]; b = [bm.verts.new((140, y, z)) for y, z in pr]
    for i in range(len(pr)-1): bm.faces.new((a[i], b[i], b[i+1], a[i+1]))
    bm.to_mesh(me); add(me, mats=[mat("fond", "#F8C6D2", rough=.85)], smooth=True)
    cyl(8.8, 3.2, (-23.4, 0, 0), "#E8573F"); bloc(16, 14, 6.2, (-7.0, 5.5, 0), "#FBF1EE", 6); cyl(8.6, 5.2, (11.2, 4.2, 0), "#8F5BD0"); bloc(15, 13.5, 1.8, (27.4, 0, 0), "#F2B233", -8)
    boite("279", -23.4, -.2, 3.2, -24 if TEX == "tex" else -36); boite("735", -7.0, 4.6, 6.2, -14); boite("631", 11.2, 4.0, 5.2, -20); boite("880", 27.4, -.2, 1.8, -27)
    tasse(0.2, -13.5, 0, 0)
    # infusette pyramide seche posee devant, avec son etiquette a plat
    s = sachet((13.2, -19.5, .03), 3.9, 14); m = mat("coton2", "#FFFFFF", rough=.9)
    fil([tuple(s), (14.3, -20.6, 2.9), (15.8, -21.6, .9), (17.3, -21.6, .06), (18.5, -21.2, .07)], .035, (0, 0, 0), m)
    me = bpy.data.meshes.new("etiq2"); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); f = bm.faces.new([bm.verts.new(c) for c in ((-1.1, -1.1, 0), (1.1, -1.1, 0), (1.1, 1.1, 0), (-1.1, 1.1, 0))])
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); e = add(me, (19.5, -21.2, .05), 8, [mat("etiq2", img="tex_etiquette.png", rough=.45)]); q = e.modifiers.new("s", "SOLIDIFY"); q.thickness = .05; q.offset = 1
    lampe((-45, -50, 60), (0, 0, 8), 30, 56000, "#FFFFFF"); lampe((55, -40, 35), (0, 0, 8), 45, 13000, "#F2F4FF"); lampe((0, 10, 70), (0, 0, 5), 40, 12000)
    camera((-4.5, -116, 30), (2.0, 0, 10.2), 60, 113, 8); RAT = .62
elif MODE == "display":
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .7
    bloc(1600, 1600, 1, (0, 0, -1), "#EDE8E4", rough=.22, bevel=0); bloc(1600, 2, 700, (0, 330, 0), "#F3EEEA", rough=.9, bevel=0)
    display8(-31, 0, 22); display8(33, 10, -24)
    lampe((-190, -330, 330), (0, 0, 80), 170, 900000, "#FFFAF5"); lampe((260, -300, 180), (0, 0, 80), 200, 330000); lampe((0, 60, 420), (0, 60, 0), 200, 230000)
    camera((0, -430, 150), (1, 0, 83), 81, 425, 11); RAT = 1.2
elif MODE in ("concurrence", "biais"):
    # V9 : rayon the de GMS, 3 tablettes ; Teatower = 8 faces (2 par recette) a hauteur des yeux, entre de vrais concurrents (concurrents.py)
    import json
    CC = json.load(open(os.path.join(B, "conc.json")))
    def conc(k, x, y, z, rz):
        c = CC[k]; w, d, h = c["w"], c["d"], c["h"]; me = bpy.data.meshes.new("conc"); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
        if k not in MB: MB[k] = [mat("c"+k, img=f"tex9c_{k}.png", rough=.4, coat=.15), mat("u"+k, c["col"], rough=.45)]
        v = [bm.verts.new((sx*w/2, sy*d/2, q)) for q in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, idx in enumerate(((0, 1, 5, 4), (1, 2, 6, 5), (4, 5, 6, 7), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0))):
            f = bm.faces.new([v[i] for i in idx]); f.material_index = 0 if j == 0 else 1
            for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
        bm.to_mesh(me); add(me, (x, y, z), rz, MB[k], bevel=.06)
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .42
    bloc(260, 1, 130, (0, 18, -30), "#DAD7D3", rough=.8, bevel=0); Zs = (0, 23.5, 47)
    for z in (*Zs, 70.5): bloc(230, 33, 1.6, (0, 1.5, z-1.6), "#F7F6F4", rough=.35, bevel=.1); bloc(230, .25, 2.6, (0, -15.3, z-2.6), "#FFFFFF", rough=.3, bevel=.05)
    T3 = [("279", 2), ("735", 2), ("631", 2), ("880", 2)]
    RANGS = (("lip1", 2), ("lip5", 2), ("lip2", 2), ("lip4", 2), ("lip3", 2), ("twi1", 2), ("twi2", 2), ("twi3", 1)), (("puk4", 2), ("puk1", 2), ("puk3", 2), *T3, ("yog2", 2), ("yog1", 2), ("yog3", 2), ("yog4", 1)), (("kus1", 2), ("kus2", 2), ("cli1", 2), ("cli2", 2), ("cli3", 2), ("puk2", 2), ("puk1", 1), ("yog4", 2), ("yog1", 1), ("twi3", 2))
    for z, rg in zip(Zs, RANGS):
        larg = lambda k: 9.5 if k in BASE else CC[k]["w"]; tot = sum((larg(k)+.4)*n for k, n in rg); x = -tot/2; q = 0
        for k, n in rg:
            xx = x + (larg(k)+.4)*n/2; bloc(5.2, .12, 2.1, (xx, -15.5, z-2.35), "#FFFDF4", rough=.5, bevel=.02)
            for _ in range(n):
                w = larg(k)+.4; q += 1; haut = 1 if k in BASE or CC[k]["h"] > 9 else 2
                for p in range(2):
                    for e in range(haut):
                        a = (k, x+w/2+.07*math.sin(q*3+p+e), -9.6+p*9.6+.15*math.cos(q*5+e), z+(e*CC[k]["h"] if e else 0), 1.1*math.sin(q*3.1+p*5+e*2)); (boite if k in BASE else conc)(*a)
                x += w
    lampe((-35, -110, 120), (0, 0, 33), 90, 150000, "#FFF9F2"); lampe((70, -110, 60), (0, 0, 30), 90, 52000)
    camera((-10, -225, 46), (0, 0, 32.5), 52, 215, 14); RAT = .58
    if MODE == "biais": camera((62, -112, 47), (-3, -14, 32.5), 42, 116, 9); RAT = .66      # vue d'un client dans l'allee
else:
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .35
    # rayon : 2 tablettes blanches, 3 faces par recette
    bloc(220, 1, 80, (0, 18, -6), "#E9E6E2", rough=.8, bevel=0)
    for z in (-1.6, 21.6): bloc(200, 33, 1.6, (0, 1.5, z), "#F7F6F4", rough=.35, bevel=.1)
    for z in (-1.75, 21.45): bloc(200, .25, 2.2, (0, -15.3, z-.55), "#FFFFFF", rough=.3, bevel=.05)
    for rang, refs in ((0, ("279", "735", "631", "880")), (23.2, ("880", "631", "735", "279"))):
        for i, r in enumerate(refs):
            for k in range(2):
                for p in range(2): boite(r, -34.6 + (i*2+k)*9.9 + .09*math.sin(i*7+k*3+rang), -9.2 + p*9.6 + .12*math.cos(i*5+k+rang), rang, 1.1*math.sin(i*3.1+k*5+rang+p))
    lampe((-25, -60, 70), (0, 0, 16), 55, 46000, "#FFF9F2"); lampe((45, -60, 30), (0, 0, 14), 50, 12000)
    for i, z in [(i, z) for i in range(4) for z in (0, 23.2)]:
        xx = -29.65 + i*19.8; bloc(5.2, .12, 2.3, (xx, -15.5, z-1.85-.15), "#FFFDF4", rough=.5, bevel=.02)
        if os.environ.get("SANS_PRIX"): continue   # vue pour fournisseurs
        cu = bpy.data.curves.new("prix", "FONT"); cu.body = "11,50 €"; cu.size = 1.25; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf", check_existing=True); cu.materials.append(mat("encre", "#1E1A18")); o = bpy.data.objects.new("prix", cu); C.objects.link(o); o.location = (xx, -15.6, z-.85); o.rotation_euler = (math.radians(90), 0, 0)
    camera((-17, -126, 33), (0, 0, 18.0), 47, 118, 13); RAT = .66
R = S.render; R.engine = "CYCLES"; R.resolution_x = WID; R.resolution_y = int(WID*RAT); R.filepath = OUT; R.image_settings.file_format = "PNG"
cy = S.cycles; cy.samples = SPP; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 16; cy.transmission_bounces = 16; cy.caustics_refractive = True; cy.sample_clamp_indirect = 6
pf = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA"):
    try:
        pf.compute_device_type = t; pf.get_devices()
        for dv in pf.devices: dv.use = dv.type == t
        if any(dv.use for dv in pf.devices): cy.device = "GPU"; print("GPU", t); break
    except Exception as ex: print(ex)
S.view_settings.view_transform = "Khronos PBR Neutral"; S.view_settings.exposure = float(os.environ.get("EXPO", "0"))
bpy.ops.render.render(write_still=True)
