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
BASE = {"279": "#FF9FC6", "735": "#FFC55C", "631": "#A8E29B", "880": "#9DD0F7"}
MB = {}
def boite(ref, x, y, z, rz):
    W, D, H = 7.2, 7.6, 13.5; me = bpy.data.meshes.new("boite"); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    if ref not in MB: MB[ref] = [mat(f"{ref}{k}", img=f"tex_{ref}_{k}.png", rough=.42, coat=.12, bump=.05) for k in ("front", "side", "top")] + [mat(f"{ref}u", BASE[ref], rough=.45)]
    v = [bm.verts.new((sx*W/2, sy*D/2, h)) for h in (0, H) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for idx, mi, uvs in (((0, 1, 5, 4), 0, 1), ((1, 2, 6, 5), 1, 1), ((4, 5, 6, 7), 2, 1), ((2, 3, 7, 6), 3, 1), ((3, 0, 4, 7), 1, 1), ((3, 2, 1, 0), 3, 1)):
        f = bm.faces.new([v[i] for i in idx]); f.material_index = mi
        for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); o = add(me, (x, y, z), rz, MB[ref], bevel=.07)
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
def tasse(x, y, z, rz):
    """tasse en verre, the, infusette dedans, fil par-dessus le bord, etiquette carree noire"""
    L = (x, y, z); blanc = mat("porcelaine", "#FFFDF8", rough=.18, coat=.4); verre = mat("verre", "#FFFFFF", rough=0, trans=1, ior=1.47)
    tour([(0, 0), (4.2, 0), (4.6, .1), (7.2, .95), (7.35, 1.05), (7.2, 1.12), (4.4, .4), (0, .35)], L, blanc)
    tour([(0, .4), (2.4, .4), (3.0, .55), (3.75, 1.9), (4.1, 4.2), (4.2, 6.6), (4.12, 6.72), (4.02, 6.6), (3.92, 4.2), (3.57, 2.0), (2.85, .8), (2.3, .7), (0, .7)], L, verre)
    the = mat("the", "#C8461E", rough=0, trans=1, ior=1.33); nt = the.node_tree; the.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1, 1, 1, 1)
    ab = nt.nodes.new("ShaderNodeVolumeAbsorption"); ab.inputs["Color"].default_value = lin("#F07A3C"); ab.inputs["Density"].default_value = .62; nt.links.new(ab.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    tour([(0, .69), (2.3, .69), (2.86, .79), (3.58, 1.99), (3.93, 4.2), (3.985, 5.4), (0, 5.4)], L, the)
    fil([(0, -3.85, 5.6), (0, -5.0, 6.1), (0, -6.5, 5.2), (0, -6.5, 3.2), (0, -5.1, 2.0), (0, -3.7, 2.2)], .34, L, verre, rz + 90)
    # infusette immergee
    me = bpy.data.meshes.new("sachet"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=24, size=1); bmesh.ops.scale(bm, verts=bm.verts, vec=(1.15, 1.45, 1)); up = bm.verts[:]
    for v in bm.verts: v.co.z = .42*(max(0, 1-(v.co.x/1.15)**2)*max(0, 1-(v.co.y/1.45)**2))**.6
    g = bmesh.ops.duplicate(bm, geom=bm.faces[:]+bm.edges[:]+bm.verts[:]); [setattr(e.co, "z", -e.co.z) for e in g["geom"] if isinstance(e, bmesh.types.BMVert)]; bm.to_mesh(me)
    o = add(me, (x-.8, y-1.7, z+3.3), 0, [mat("papier", "#FFF3E0", rough=.8)], smooth=True); o.rotation_euler = (math.radians(78), math.radians(6), math.radians(-6))
    # fil et etiquette (a l'avant de la tasse)
    a = math.radians(-68); d = lambda r, h: (r*math.cos(a), r*math.sin(a), h)
    fil([(-.7, -1.6, 4.7), d(2.2, 6.3), d(4.13, 6.83), d(4.33, 6.2), d(4.36, 5.0)], .035, L, mat("coton", "#FFFFFF", rough=.9))
    me = bpy.data.meshes.new("etiq"); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); q = [bm.verts.new(c) for c in ((-1.25, 0, -2.5), (1.25, 0, -2.5), (1.25, 0, 0), (-1.25, 0, 0))]; f = bm.faces.new(q)
    for l, u in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = u
    bm.to_mesh(me); e = add(me, (x+4.42*math.cos(a), y+4.42*math.sin(a), z+5.05), 0, [mat("etiq", img="tex_etiquette.png", rough=.45)]); e.rotation_euler = (math.radians(-4), math.radians(3), a+math.pi/2)
    s = e.modifiers.new("s", "SOLIDIFY"); s.thickness = .04
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True
if MODE == "scene":
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .6
    # fond continu (cyclo)
    me = bpy.data.meshes.new("fond"); bm = bmesh.new(); pr = [(-90, 0), (22, 0)] + [(22+14*math.sin(t*math.pi/40), 14-14*math.cos(t*math.pi/40)) for t in range(1, 21)] + [(36, 120)]
    a = [bm.verts.new((-140, y, z)) for y, z in pr]; b = [bm.verts.new((140, y, z)) for y, z in pr]
    for i in range(len(pr)-1): bm.faces.new((a[i], b[i], b[i+1], a[i+1]))
    bm.to_mesh(me); add(me, mats=[mat("fond", "#F8C6D2", rough=.85)], smooth=True)
    cyl(7.2, 3.2, (-17.6, 0, 0), "#E8573F"); bloc(13, 12, 6.2, (-5.4, 4.5, 0), "#FBF1EE", 6); cyl(6.9, 5.2, (8.6, 3.2, 0), "#8F5BD0"); bloc(12, 11, 1.8, (20.8, 0, 0), "#F2B233", -8)
    boite("279", -17.6, -.2, 3.2, -24); boite("735", -5.4, 3.8, 6.2, -14); boite("631", 8.6, 3.0, 5.2, -20); boite("880", 20.8, -.2, 1.8, -27)
    tasse(0.2, -13.5, 0, 0)
    lampe((-45, -50, 60), (0, 0, 8), 30, 56000, "#FFFFFF"); lampe((55, -40, 35), (0, 0, 8), 45, 13000, "#F2F4FF"); lampe((0, 10, 70), (0, 0, 5), 40, 12000)
    camera((-3.5, -92, 25), (1.4, 0, 9.0), 60, 90, 7); RAT = .62
else:
    W.node_tree.nodes["Background"].inputs[0].default_value = lin("#FFFFFF"); W.node_tree.nodes["Background"].inputs[1].default_value = .35
    # rayon : 2 tablettes blanches, 3 faces par recette
    bloc(150, 1, 60, (0, 18, -6), "#E9E6E2", rough=.8, bevel=0)
    for z in (-1.6, 18.2): bloc(140, 33, 1.6, (0, 1.5, z), "#F7F6F4", rough=.35, bevel=.1)
    for z in (-1.15, 18.05): bloc(140, .25, 2.2, (0, -15.3, z-.55), "#FFFFFF", rough=.3, bevel=.05)
    for rang, refs in ((0, ("279", "735", "631", "880")), (19.8, ("880", "631", "735", "279"))):
        for i, r in enumerate(refs):
            for k in range(2):
                for p in range(2): boite(r, -27.0 + (i*2+k)*7.72 + .09*math.sin(i*7+k*3+rang), -9.6 + p*7.9 + .12*math.cos(i*5+k+rang), rang, 1.1*math.sin(i*3.1+k*5+rang+p))
    lampe((-25, -60, 70), (0, 0, 16), 55, 46000, "#FFF9F2"); lampe((45, -60, 30), (0, 0, 14), 50, 12000)
    for i, z in [(i, z) for i in range(4) for z in (0, 19.8)]:
        xx = -23.1 + i*15.44; bloc(5.2, .12, 2.3, (xx, -15.5, z-1.85-.15), "#FFFDF4", rough=.5, bevel=.02)
        cu = bpy.data.curves.new("prix", "FONT"); cu.body = "11,50 €"; cu.size = 1.25; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.font = bpy.data.fonts.load(r"C:\Windows\Fonts\arialbd.ttf", check_existing=True); cu.materials.append(mat("encre", "#1E1A18")); o = bpy.data.objects.new("prix", cu); C.objects.link(o); o.location = (xx, -15.6, z-.85); o.rotation_euler = (math.radians(90), 0, 0)
    camera((-14, -98, 27), (0, 0, 15.4), 47, 92, 11); RAT = .66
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
