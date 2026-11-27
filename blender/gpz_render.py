# ГПЗ стройплощадка + Liebherr LTM 1070-4.2 — сцена и рендер Cycles
# Запуск: blender -b -P gpz_render.py
import bpy, math, os
from mathutils import Vector

OUT = os.path.join(os.path.expanduser("~"), "Documents", "VR-Banksman")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- материалы ----------
MATS = {}
def mat(name, col, rough=0.5, metal=0.0, emit=None):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = 40
    MATS[name] = m; return m

YEL = mat("yellow", (0.92, 0.62, 0.0), 0.35, 0.1)
DARK = mat("dark", (0.03, 0.035, 0.04), 0.6, 0.3)
STEEL = mat("steel", (0.45, 0.47, 0.5), 0.35, 0.9)
TYRE = mat("tyre", (0.01, 0.01, 0.01), 0.9)
GLASS = mat("glass", (0.25, 0.4, 0.5), 0.05, 0.6)
CONC = mat("concrete", (0.55, 0.53, 0.5), 0.95)
WHITE = mat("white", (0.85, 0.86, 0.85), 0.4, 0.1)
INSUL = mat("insul", (0.7, 0.72, 0.74), 0.25, 0.9)
GREY = mat("grey", (0.35, 0.38, 0.42), 0.5, 0.6)
PRIMER = mat("primer", (0.35, 0.06, 0.04), 0.6, 0.2)
ORANGE = mat("orange", (0.9, 0.25, 0.0), 0.5)
RED = mat("red", (0.6, 0.02, 0.03), 0.5)
ASPH = mat("asphalt", (0.04, 0.042, 0.045), 0.95)
PIPES = [mat("p1", (0.6, 0.62, 0.64), 0.3, 0.8), mat("p2", (0.2, 0.32, 0.5), 0.45),
         mat("p3", (0.75, 0.55, 0.1), 0.45), mat("p4", (0.25, 0.4, 0.2), 0.5)]
FLAME = mat("flame", (1, 0.4, 0.05), 0.5, 0, emit=(1, 0.45, 0.08))
WOOD = mat("wood", (0.3, 0.18, 0.08), 0.9)

def link(o, parent=None):
    if parent: o.parent = parent
    return o
def box(sx, sy, sz, m, x=0, y=0, z=0, parent=None, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, 0, rz))
    o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(m); return link(o, parent)
def cyl(r, h, m, x=0, y=0, z=0, rot=(0, 0, 0), parent=None, v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=(x, y, z), rotation=rot)
    o = bpy.context.object; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return link(o, parent)
def sph(r, m, x, y, z, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=48, ring_count=24)
    o = bpy.context.object; o.scale.z = sz; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def rod(p1, p2, r, m):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=10, location=(p1 + p2) / 2)
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(m); return o
def empty(loc, rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("e", None); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; return link(o, parent)

# ---------- земля ----------
bpy.ops.mesh.primitive_plane_add(size=4000)
g = bpy.context.object
gm = bpy.data.materials.new("ground"); gm.use_nodes = True
nt = gm.node_tree; bsdf = nt.nodes["Principled BSDF"]
noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 6; noise.inputs["Detail"].default_value = 12
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color = (0.22, 0.18, 0.13, 1); ramp.color_ramp.elements[1].color = (0.42, 0.36, 0.28, 1)
nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.4
nt.links.new(noise.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = 1; g.data.materials.append(gm)
box(260, 9, 0.06, ASPH, 0, -32, 0.03); box(9, 260, 0.06, ASPH, -26, 0, 0.03)
for x in range(-125, 125, 8): box(3, 0.2, 0.07, WHITE, x, -32, 0.04)

# ---------- кран Liebherr LTM 1070-4.2 (по фото и паспорту) ----------
CHAS = mat("chassis", (0.035, 0.038, 0.042), 0.55, 0.4)
LGREY = mat("lightgrey", (0.5, 0.52, 0.55), 0.45, 0.5)
CHROME = mat("chrome", (0.9, 0.9, 0.92), 0.08, 1.0)
CHEV = None
def bbox(sx, sy, sz, m, x=0, y=0, z=0, parent=None, rz=0, ry=0, bev=0.07):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z), rotation=(0, ry, rz))
    o = bpy.context.object; o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    md = o.modifiers.new("b", 'BEVEL'); md.width = bev; md.segments = 3; md.limit_method = 'ANGLE'
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return link(o, parent)
def ocyl(w, h, length, m, x, y, z, parent, rot=(0, math.pi / 2, 0)):  # овальный профиль стрелы
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=length, vertices=24, location=(x, y, z), rotation=rot)
    o = bpy.context.object; o.scale = (h, w, 1)
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return link(o, parent)
# красно-белые шевроны
cm = bpy.data.materials.new("chevron"); cm.use_nodes = True; cn = cm.node_tree
wave = cn.nodes.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'DIAGONAL'; wave.inputs["Scale"].default_value = 3
wave.wave_profile = 'SAW'
cr = cn.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'CONSTANT'
cr.color_ramp.elements[0].color = (0.7, 0.02, 0.02, 1); cr.color_ramp.elements[1].position = 0.5; cr.color_ramp.elements[1].color = (0.9, 0.9, 0.9, 1)
cn.links.new(wave.outputs["Fac"], cr.inputs["Fac"]); cn.links.new(cr.outputs["Color"], cn.nodes["Principled BSDF"].inputs["Base Color"])
CHEV = cm

SLEW, LUFF, BLEN, ROPE = math.radians(70), math.radians(58), 25.4, 14.0
# ---- Liebherr LTM 1070-4.2: геометрия по паспорту (тот же расчёт, что в SketchUp-модели) ----
LY = mat("ltm_yellow", (0.955, 0.49, 0.0), 0.32, 0.1)
LD = mat("ltm_dark", (0.034, 0.039, 0.045), 0.55, 0.4)
LG = mat("ltm_grey", (0.30, 0.32, 0.35), 0.45, 0.5)
LK = TYRE; LW = WHITE; LR = mat("ltm_red", (0.58, 0.007, 0.015), 0.45)
LC = CHROME; LGL = GLASS; LL = mat("lamp", (1, 1, 0.9), 0.2, 0, emit=(0.4, 0.4, 0.35))
def mk(name, verts, faces, m, parent, smooth=False, bev=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bev:
        md = o.modifiers.new("b", 'BEVEL'); md.width = bev; md.segments = 2; md.limit_method = 'ANGLE'
    o.parent = parent; return o
def extrude(name, ring, vec, m, parent, smooth=False, bev=0.0):
    n = len(ring); v = [tuple(p) for p in ring] + [tuple(Vector(p) + Vector(vec)) for p in ring]
    f = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    o = mk(name, v, f, m, parent, smooth, bev)
    if smooth:  # торцы плоские
        o.data.polygons[0].use_smooth = False; o.data.polygons[1].use_smooth = False
    return o
def L_bx(P, x, y, z, dx, dy, dz, m, name='box', bev=0.02):
    return extrude(name, [(x, y, z), (x + dx, y, z), (x + dx, y + dy, z), (x, y + dy, z)], (0, 0, dz), m, P, bev=bev)
def L_cy(P, c, axis, r, h, m, name='cyl', seg=32):
    a = Vector(axis).normalized(); t = a.orthogonal().normalized(); b = a.cross(t)
    ring = [Vector(c) + r * (math.cos(2 * math.pi * k / seg) * t + math.sin(2 * math.pi * k / seg) * b) for k in range(seg)]
    return extrude(name, ring, a * h, m, P, smooth=True)
def L_prism(P, pts, y0, w, m, name='prism'):
    return extrude(name, [(p[0], y0, p[1]) for p in pts], (0, w, 0), m, P, bev=0.03)
def L_oval(P, x0, ln, yc, zc, w, h, m, name='sec'):
    r = min(w, h) * 0.28; ring = []
    for cx, cz, a0 in [(w/2-r, h/2-r, 0), (-(w/2-r), h/2-r, 90), (-(w/2-r), -(h/2-r), 180), (w/2-r, -(h/2-r), 270)]:
        for k in range(7):
            a = math.radians(a0 + k * 15); ring.append((x0, yc + cx + r * math.cos(a), zc + cz + r * math.sin(a) * 1.25))
    return extrude(name, ring, (ln, 0, 0), m, P, smooth=True)
def L_rod(P, p1, p2, r, m, name='rod'):
    return L_cy(P, p1, Vector(p2) - Vector(p1), r, (Vector(p2) - Vector(p1)).length, m, name, 12)

crane = empty((0, 0, 0))
FRONT, REAR, AX = 6.759, -3.354, [3.975, 2.325, 0.275, -1.375]
c = crane
L_bx(c, REAR + 0.3, -1.0, 0.45, FRONT - REAR - 0.6, 2.0, 0.8, LD, 'frame')
L_bx(c, REAR, -1.275, 1.25, 8.25, 2.55, 0.3, LD, 'side_lower')
L_bx(c, REAR, -1.275, 1.55, 8.25, 2.55, 0.316, LY, 'deck')
L_bx(c, REAR - 0.02, -1.29, 1.42, 8.29, 2.58, 0.06, LG, 'grey_strip')
L_prism(c, [[4.9, 1.25], [FRONT, 1.25], [FRONT, 1.95], [6.64, 2.80], [6.38, 2.95], [4.9, 2.95]], -1.275, 2.55, LY, 'driver_cab')
L_prism(c, [[6.72, 2.0], [6.80, 2.0], [6.66, 2.78], [6.58, 2.78]], -1.15, 2.30, LGL, 'windscreen')
L_bx(c, 5.2, 1.27, 2.05, 1.15, 0.03, 0.75, LGL, 'win_L'); L_bx(c, 5.2, -1.30, 2.05, 1.15, 0.03, 0.75, LGL, 'win_R')
L_bx(c, 6.25, -1.25, 2.93, 0.5, 2.5, 0.05, LD, 'sun_visor')
L_bx(c, FRONT - 0.15, -1.25, 0.55, 0.32, 2.5, 0.70, LD, 'bumper')
L_bx(c, FRONT + 0.005, -0.9, 1.35, 0.02, 1.8, 0.5, LD, 'grille')
for y in (-0.95, 0.95): L_cy(c, [FRONT + 0.17, y, 0.95], [1, 0, 0], 0.11, 0.03, LL, 'headlamp', 16)
L_bx(c, REAR - 0.05, -1.22, 1.25, 0.6, 2.44, 0.95, LG, 'rear_unit')
for s in (1, -1):
    L_rod(c, [6.2, s * 1.28, 2.65], [6.55, s * 1.62, 2.65], 0.025, LD, 'mirror_arm')
    L_bx(c, 6.45, 1.55 if s > 0 else -1.67, 2.15, 0.08, 0.12, 0.55, LD, 'mirror')
    L_bx(c, 5.35, 1.275 if s > 0 else -1.305, 0.45, 0.7, 0.03, 0.75, LD, 'steps')
    L_bx(c, 0.65, 1.0 if s > 0 else -1.25, 0.55, 1.35, 0.25, 0.65, LD, 'toolbox')
    L_bx(c, REAR - 0.07, 0.85 if s > 0 else -1.15, 1.55, 0.03, 0.3, 0.12, LR, 'rear_lamp')
for x in AX:
    for y in (-1.05, 1.05):
        s = 1 if y > 0 else -1
        L_cy(c, [x, y - s * 0.2225, 0.74], [0, s, 0], 0.74, 0.445, LK, 'tyre', 40)
        L_cy(c, [x, y + s * 0.2235, 0.74], [0, s, 0], 0.42, 0.02, LG, 'rim', 24)
        L_cy(c, [x, y + s * 0.2435, 0.74], [0, s, 0], 0.14, 0.03, LD, 'hub', 12)
for x in (5.326, -2.665):  # выносные опоры 6.3 м поперёк
    for s in (-1, 1):
        L_bx(c, x - 0.2, 1.0 if s > 0 else -2.95, 1.0, 0.4, 1.95, 0.32, LY, 'beam')
        L_bx(c, x - 0.21, 2.75 if s > 0 else -2.95, 0.98, 0.42, 0.2, 0.36, LD, 'beam_end')
        L_cy(c, [x, s * 3.15, 0.10], [0, 0, 1], 0.13, 1.0, LC, 'jack', 16)
        L_cy(c, [x, s * 3.15, 1.0], [0, 0, 1], 0.19, 0.25, LY, 'jack_housing', 16)
        L_bx(c, x - 0.25, s * 3.15 - 0.25, 0.0, 0.5, 0.5, 0.10, LG, 'pad')
        L_bx(c, x - 0.6, s * 3.15 - 0.6, -0.12, 1.2, 1.2, 0.12, WOOD, 'mat')
upper = empty((0, 0, 0), (0, 0, SLEW), crane)
u = upper
L_cy(u, [0, 0, 1.866], [0, 0, 1], 1.2, 0.24, LD, 'slew_ring', 48)
L_bx(u, -2.3, -1.1, 2.1, 4.0, 2.2, 0.62, LY, 'upper_frame')
L_bx(u, -3.42, -1.2, 2.1, 1.15, 2.4, 1.0, LG, 'cw_10_7t')
L_bx(u, -3.30, -1.05, 3.1, 0.95, 2.1, 0.28, LG, 'cw_3_8t')
L_bx(u, -2.27, -1.2, 2.1, 0.06, 2.4, 0.9, LY, 'cw_frame')
L_cy(u, [-1.75, -0.95, 3.05], [0, 1, 0], 0.32, 1.0, LD, 'winch', 32)
L_prism(u, [[-0.1, 2.25], [1.55, 2.25], [1.85, 2.95], [1.62, 3.95], [-0.1, 3.95]], 0.32, 0.95, LY, 'crane_cab')
L_prism(u, [[1.86, 2.98], [1.92, 2.98], [1.69, 3.88], [1.63, 3.88]], 0.38, 0.83, LGL, 'cab_glass')
L_bx(u, 0.05, 1.265, 2.55, 1.45, 0.03, 1.25, LGL, 'cab_door_glass')
L_bx(u, 0.05, 0.40, 3.95, 1.4, 0.8, 0.02, LGL, 'cab_roof_glass')
PIV = (-2.0, -0.45, 3.2)
boom = empty(PIV, (0, -LUFF, 0), upper)
b = boom
L_oval(b, -0.6, 10.9, 0, 0, 0.86, 0.95, LY, 'base_section')
ext = (BLEN - 11.0) / 5.0
for i in range(1, 6): L_oval(b, -0.4 + ext * i, 10.6, 0, 0, 0.86 - i * 0.065, 0.95 - i * 0.07, LY, 'tele_%d' % i)
hx = 10.2 + ext * 5
L_bx(b, hx, -0.4, -0.42, 0.85, 0.8, 0.86, LY, 'boom_head')
for k in range(5): L_cy(b, [hx + 0.5, -0.3 + k * 0.15, -0.1], [0, 1, 0], 0.46, 0.06, LD, 'sheave', 24)
L_bx(b, hx + 0.86, -0.36, -0.25, 0.02, 0.72, 0.6, LR, 'chevron_red', 0)
for y in (-0.24, 0.0, 0.24): L_bx(b, hx + 0.875, y - 0.04, -0.25, 0.01, 0.08, 0.6, LW, 'chevron_white', 0)
for z in (0.38, -0.1):
    for y in (-0.56, -0.82): L_rod(b, [0.8, y, z], [9.4, y, z], 0.035, LY, 'jib_chord')
for k in range(11):
    x = 0.8 + k * 0.86
    for y in (-0.56, -0.82): L_rod(b, [x, y, -0.1], [x + 0.43, y, 0.38], 0.025, LY, 'jib_diag')
a = LUFF; att = 6.1
pb = (PIV[0] + att * math.cos(a) + 0.48 * math.sin(a), PIV[1], PIV[2] + att * math.sin(a) - 0.48 * math.cos(a))
pa = (1.35, PIV[1], 2.35); mid = tuple((pa[i] + pb[i]) / 2 for i in range(3))
L_rod(u, pa, mid, 0.26, LY, 'luff_barrel'); L_rod(u, mid, pb, 0.17, LC, 'luff_rod')
tl = Vector((PIV[0] + (hx + 0.5) * math.cos(a) + 0.1 * math.sin(a), PIV[1], PIV[2] + (hx + 0.5) * math.sin(a) - 0.1 * math.cos(a)))
cs, ss = math.cos(SLEW), math.sin(SLEW)
tip = Vector((tl.x * cs - tl.y * ss, tl.x * ss + tl.y * cs, tl.z - 0.5))
hook = tip - Vector((0, 0, ROPE))
for dy in (-0.12, 0.12): rod(tip + Vector((0, dy, 0)), hook + Vector((0, dy, 0.7)), 0.018, DARK)
hb = empty((hook.x, hook.y, hook.z), (0, 0, SLEW))
L_bx(hb, -0.2, -0.33, -0.2, 0.4, 0.66, 0.9, LR, 'block_body')
for dz in (-0.03, 0.21): L_bx(hb, -0.21, -0.34, dz, 0.42, 0.68, 0.1, LW, 'block_stripe', 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.06, location=(0, 0, -0.75), rotation=(math.pi / 2, 0, 0))
hk = bpy.context.object; hk.data.materials.append(LD); hk.parent = hb
L_cy(hb, [0, 0, -0.6], [0, 0, 1], 0.07, 0.4, LD, 'hook_shank', 12)
print("LTM tip", tuple(round(v, 2) for v in tip), "radius", round(math.hypot(tip.x, tip.y), 2))
# груз: теплообменник на сёдлах
vz = hook.z - 1.1 - 3.2 - 1.3
vrot = SLEW + 0.4
ves = empty((hook.x, hook.y, vz), (0, 0, vrot))
cyl(1.1, 5.2, INSUL, 0, 0, 0.2, (0, math.pi / 2, 0), ves)
for sgn in (-1, 1):
    d = sph(1.1, INSUL, 0, 0, 0, 1); d.parent = ves; d.location = (sgn * 2.6, 0, 0.2); d.scale = (0.45, 1, 1)
    box(0.35, 2.0, 1.0, PRIMER, sgn * 1.6, 0, -0.85, ves)
for x in (-1.2, 0.8):
    cyl(0.22, 0.6, STEEL, x, 0, 1.5, parent=ves); cyl(0.38, 0.08, STEEL, x, 0, 1.8, parent=ves)
cv, sv = math.cos(vrot), math.sin(vrot)
for lx in (-2.2, 2.2):
    lug = Vector((hook.x + lx * cv, hook.y + lx * sv, vz + 1.38))
    rod(hook - Vector((0, 0, 0.95)), lug, 0.035, mat("sling", (0.05, 0.2, 0.8), 0.6))
# опасная зона
for a in range(24):
    an = a / 24 * math.tau
    p = (-1 + math.cos(an) * 7.5, math.sin(an) * 7.5)
    cyl(0.04, 0.9, ORANGE, p[0], p[1], 0.45, v=8)
    an2 = (a + 1) / 24 * math.tau
    rod((p[0], p[1], 0.9), (-1 + math.cos(an2) * 7.5, math.sin(an2) * 7.5, 0.9), 0.015, RED)
# банксмен
box(0.5, 0.3, 1.0, ORANGE, 12, -12, 1.25); box(0.42, 0.25, 0.8, DARK, 12, -12, 0.4); sph(0.17, WHITE, 12, -12, 1.95)

# ---------- ГПЗ ----------
def rack(x0, y0, length, h, along_x=True):
    for t in range(0, int(length) + 1, 6):
        for o in (-3, 3):
            x, y = (x0 + t, y0 + o) if along_x else (x0 + o, y0 + t)
            box(0.45, 0.45, h, STEEL, x, y, h / 2)
        for zz in (h * 0.6, h):
            if along_x: box(0.4, 6.6, 0.4, STEEL, x0 + t, y0, zz)
            else: box(6.6, 0.4, 0.4, STEEL, x0, y0 + t, zz)
    for i in range(8):
        zz = (h * 0.6 if i < 4 else h) + 0.4; off = -2.4 + (i % 4) * 1.5; r = 0.22 + 0.1 * (i % 4)
        if along_x: cyl(r, length, PIPES[i % 4], x0 + length / 2, y0 + off, zz, (0, math.pi / 2, 0), v=16)
        else: cyl(r, length, PIPES[i % 4], x0 + off, y0 + length / 2, zz, (math.pi / 2, 0, 0), v=16)
    for t in range(3, int(length), 12):
        box(5, 6, 1.6, GREY, x0 + t if along_x else x0, y0 if along_x else y0 + t, h + 1.6)
rack(-110, 48, 96, 8); rack(-60, 20, 70, 7, along_x=False)
# эстакада с площадкой (цель)
tx, ty = math.cos(2.15) * 24, math.sin(2.15) * 24
for x in (-5, 0, 5):
    for y in (-5, 0, 5): box(0.5, 0.5, 9, STEEL, tx + x, ty + y, 4.5)
box(11, 11, 0.4, CONC, tx, ty, 8.8)
for s in (-5.4, 5.4):
    box(11, 0.08, 0.9, YEL, tx, ty + s, 9.5); box(0.08, 11, 0.9, YEL, tx + s, ty, 9.5)
def column(x, y, r, h):
    cyl(r, h, INSUL, x, y, h / 2, v=48); sph(r, INSUL, x, y, h, 0.6); box(r * 2.6, r * 2.6, 1.2, CONC, x, y, 0.6)
    for zz in range(6, int(h), 7):
        bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.8, minor_radius=0.06, location=(x, y, zz + 1))
        bpy.context.object.data.materials.append(YEL)
        cyl(r + 0.9, 0.12, GREY, x, y, zz)
    box(0.5, 0.08, h, YEL, x, y - r - 0.5, h / 2)
for x, y, r, h in ((-48, 30, 2.2, 42), (-40, 36, 1.6, 34), (-55, 38, 2.6, 48), (-36, 26, 1.3, 26)): column(x, y, r, h)
for zz in range(0, 24, 2):  # леса
    for a in range(10):
        an = a / 10 * math.tau; x, y = -36 + math.cos(an) * 2.6, 26 + math.sin(an) * 2.6
        box(0.06, 0.06, 2, STEEL, x, y, zz + 1)
        if zz % 4 == 0: box(1.7, 0.3, 0.06, WOOD, x, y, zz, rz=an + math.pi / 2)
for x in (45, 66, 87):  # шаровые резервуары СУГ
    sph(7.5, WHITE, x, 42, 11)
    for a in range(8):
        an = a / 8 * math.tau; cyl(0.35, 11, GREY, x + math.cos(an) * 6.8, 42 + math.sin(an) * 6.8, 5.5, v=12)
for x, y, r, h in ((-70, -70, 13, 14), (-35, -78, 11, 13), (20, -80, 9, 11)): cyl(r, h, WHITE, x, y, h / 2, v=64)
cyl(0.9, 75, STEEL, 105, -70, 37.5)  # факел
bpy.ops.mesh.primitive_cone_add(radius1=1.6, depth=7, location=(105, -70, 79)); bpy.context.object.data.materials.append(FLAME)
for i in range(3):
    an = i / 3 * math.tau; rod((105, -70, 60), (105 + math.cos(an) * 25, -70 + math.sin(an) * 25, 0), 0.03, DARK)
for row in range(3):  # склад труб
    for i in range(5 - row): cyl(0.45, 9, PRIMER, 24 + i * 0.95 + row * 0.47, 6, 0.45 + row * 0.82, (math.pi / 2, 0, 0), v=20)
for i in range(5):  # бытовки
    box(6, 2.5, 2.7, WHITE, -95 + i * 7, -52, 1.35); box(1.4, 0.05, 0.9, GLASS, -96.5 + i * 7, -53.27, 1.6)
for x, y in ((30, -25), (-20, -20), (35, 25), (-10, 60)):  # осветительные мачты
    cyl(0.12, 12, GREY, x, y, 6, v=10); box(2.4, 0.3, 0.8, DARK, x, y, 12.2)
for i in range(20):
    bpy.ops.mesh.primitive_cone_add(radius1=0.22, depth=0.7, location=(-20 + i * 4, -27, 0.35)); bpy.context.object.data.materials.append(ORANGE)
box(3, 2.5, 2.8, PIPES[1], 3, -32, 1.9); box(10, 2.5, 0.4, GREY, 10, -32, 1.1)  # тягач с трейлером
for x in range(-125, 126, 5):
    for a, b in ((x, -120), (x, 120), (-125, x), (125, x)): box(0.1, 0.1, 2, STEEL, a, b, 1)

# ---------- свет, небо, камера ----------
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
wn = world.node_tree; bg = wn.nodes["Background"]; sky = wn.nodes.new("ShaderNodeTexSky")
for t in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
    try: sky.sky_type = t; break
    except Exception: pass
try: sky.sun_elevation = math.radians(32); sky.sun_rotation = math.radians(215)
except Exception: pass
wn.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(58), 0, math.radians(215)))
sun = bpy.context.object; sun.data.energy = 4.5; sun.data.angle = math.radians(1.5)

def shot(name, loc, target, lens=32):
    cam_data = bpy.data.cameras.new(name); cam_data.lens = lens
    cam = bpy.data.objects.new(name, cam_data); sc.collection.objects.link(cam)
    cam.location = loc; d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return cam
cams = [shot("cam_overview", (42, -40, 22), (-4, 6, 8)),
        shot("cam_banksman", (25.5, -19.0, 1.7), (2, 6, 9), 24),
        shot("cam_crane_close", (13, -12, 4.2), (0.5, 0, 3.0), 35)]

# ---------- Cycles на RTX ----------
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = dev; prefs.get_devices()
        for d in prefs.devices: d.use = d.type == dev
        sc.cycles.device = 'GPU'; print("GPU:", dev); break
    except Exception as ex: print("no", dev, ex)
sc.cycles.samples = 160; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -1.6
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "GPZ_LTM1070.blend"))
for cam in cams:
    sc.camera = cam; sc.render.filepath = os.path.join(OUT, cam.name + ".png")
    bpy.ops.render.render(write_still=True); print("SAVED", sc.render.filepath)
