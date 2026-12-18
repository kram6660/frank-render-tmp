# xs_char.py — 星宿篇 v2 Blender 程序化古风人物（bpy 4.2）
# 用法: blender -b -P xs_char.py -- --char xingsu --item front --out out/
# 思路: 自写 FK 骨架(同时生成 Armature 记录) → 硬部件(头/手/鞋)挂关节，软部件(广袖重力袖袋/裙摆/披帛/长发)按姿势现算
#       Cycles 纯自发光 + N·L 色带(二/三阶赛璐璐) + Freestyle 描边，透明底 PNG
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
CHAR = arg('--char', 'xingsu'); ITEM = arg('--item', 'front'); OUT = arg('--out', 'out')
os.makedirs(OUT, exist_ok=True)
D = math.radians
LIGHT = Vector((-0.45, -0.75, 0.55)).normalized()   # 固定世界光（左前上）

def hx(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c] + [1]

# ---------------- 角色配色 ----------------
CHARS = {
 'xingsu': dict(skin=('#fff1e8', '#f4d0c4'), robe=('#f7f9fd', '#d3d9ec', '#ffffff'), trim=('#3c5cb8', '#263c80'),
               lining=('#d9e4ff', '#9fb2e0'), hair=('#2e3650', '#262d45', '#6a79a6'), iris='#4a6ab8', iris2='#22346e',
               sash=('#3c5cb8', '#263c80'), pibo=('#c4dafc', '#9db4e4'), crown=('#e8eefc', '#9aa8c8'), gem='#5a8aff',
               shoe=('#3c5cb8', '#263c80'), lips='#c9645a', blush='#ffcfc8'),
}
C = CHARS[CHAR]

# ---------------- 场景/渲染设置 ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 24; S.cycles.use_denoising = False
S.cycles.max_bounces = 0; S.render.film_transparent = True
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
S.render.use_freestyle = True; S.render.line_thickness_mode = 'ABSOLUTE'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
VL = S.view_layers[0]; FS = VL.freestyle_settings
FS.crease_angle = D(128); FS.use_culling = False
LS = FS.linesets[0] if FS.linesets else FS.linesets.new('L')
LS.select_by_visibility = True; LS.select_by_edge_types = True
LS.select_silhouette = LS.select_border = LS.select_crease = True
LS.select_by_collection = True
NOFS = bpy.data.collections.new('nofs'); S.collection.children.link(NOFS)
LS.collection = NOFS; LS.collection_negation = 'EXCLUSIVE'
LS.linestyle = LS.linestyle or bpy.data.linestyles.new('ls')
LS.linestyle.color = hx('#262a40')[:3]; LS.linestyle.thickness = 2.0
LS.linestyle.thickness_position = 'INSIDE'

MATS = {}
def toon(name, base, shade, hi=None, lining=None, thr=0.42, hthr=0.86):
    key = name
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    geo = N.new('ShaderNodeNewGeometry'); dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = LIGHT
    L.new(geo.outputs['Normal'], dot.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = hx(shade)
    cr.elements[1].position = thr; cr.elements[1].color = hx(base)
    if hi:
        e = cr.elements.new(hthr); e.color = hx(hi)
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    L.new(dot.outputs['Value'], mr.inputs[0]); L.new(mr.outputs[0], ramp.inputs[0])
    col = ramp.outputs[0]
    if lining:
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        rr = N.new('ShaderNodeValToRGB'); c2 = rr.color_ramp; c2.interpolation = 'CONSTANT'
        c2.elements[0].color = hx(lining[1]); c2.elements[1].position = 0.5; c2.elements[1].color = hx(lining[0])
        inv = N.new('ShaderNodeMath'); inv.operation = 'MULTIPLY'; inv.inputs[1].default_value = -1
        L.new(mr.outputs[0], inv.inputs[0]); mr2 = N.new('ShaderNodeMapRange'); mr2.inputs[1].default_value = -1
        L.new(inv.outputs[0], mr2.inputs[0]); L.new(mr2.outputs[0], rr.inputs[0])
        L.new(geo.outputs['Backfacing'], mix.inputs['Factor']); L.new(col, mix.inputs[6]); L.new(rr.outputs[0], mix.inputs[7])
        col = mix.outputs[2]
    L.new(col, em.inputs['Color']); L.new(em.outputs[0], out.inputs[0])
    MATS[key] = m; return m

def flat(name, color):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear()
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = hx(color)
    m.node_tree.links.new(e.outputs[0], o.inputs[0]); MATS[name] = m; return m

M_SKIN = lambda: toon('skin', C['skin'][0], C['skin'][1], thr=0.36)
M_ROBE = lambda: toon('robe', C['robe'][0], C['robe'][1], C['robe'][2], lining=C['lining'], thr=0.40, hthr=0.9)
M_TRIM = lambda: toon('trim', C['trim'][0], C['trim'][1], lining=C['trim'])
M_HAIR = lambda: toon('hair', C['hair'][0], C['hair'][1], C['hair'][2], thr=0.36, hthr=0.78)
M_SASH = lambda: toon('sash', C['sash'][0], C['sash'][1])
M_PIBO = lambda: toon('pibo', C['pibo'][0], C['pibo'][1], lining=(C['pibo'][1], C['pibo'][1]))
M_CROWN = lambda: toon('crown', C['crown'][0], C['crown'][1], '#ffffff', thr=0.35, hthr=0.8)
M_SHOE = lambda: toon('shoe', C['shoe'][0], C['shoe'][1])

def mkobj(name, verts, faces, mat, smooth=True, subsurf=0, nofs=False, coll=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    (NOFS if nofs else (coll or S.collection)).objects.link(ob)
    if mat: me.materials.append(mat)
    if not nofs and len(faces) > 3:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if subsurf:
        md = ob.modifiers.new('ss', 'SUBSURF'); md.levels = subsurf; md.render_levels = subsurf
    return ob

# ---------------- 通用放样（环 → 管） ----------------
def loft(name, rings, mat, cap_start=False, cap_end=False, subsurf=1, nofs=False):
    """rings: list of lists of Vector (同点数, 闭环)"""
    n = len(rings[0]); V = []; F = []
    for r in rings: V += r
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j; b = i * n + (j + 1) % n
            F.append((a, b, b + n, a + n))
    if cap_start:
        c = len(V); V.append(sum(rings[0], Vector()) / n)
        for j in range(n): F.append((c, (j + 1) % n, j))
    if cap_end:
        c = len(V); k = (len(rings) - 1) * n; V.append(sum(rings[-1], Vector()) / n)
        for j in range(n): F.append((c, k + j, k + (j + 1) % n))
    return mkobj(name, V, F, mat, subsurf=subsurf, nofs=nofs)

def frame(t, up=Vector((0, 0, 1))):
    t = t.normalized(); u = t.cross(up)
    if u.length < 1e-3: u = t.cross(Vector((0, 1, 0)))
    u.normalize(); v = u.cross(t).normalized(); return u, v

def ring_at(c, t, r1, r2, n=20, up=Vector((0, 0, 1)), fn=None):
    u, v = frame(t, up); pts = []
    for j in range(n):
        th = 2 * math.pi * j / n; d = math.cos(th) * u * r1 + math.sin(th) * v * r2
        p = c + d
        if fn: p = fn(p, d, th)
        pts.append(p)
    return pts

def tube(name, path, radii, mat, n=16, flat=1.0, up=Vector((0, 0, 1)), caps=(True, True), subsurf=1, nofs=False):
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        rings.append(ring_at(p, t, radii[i], radii[i] * flat, n, up))
    return loft(name, rings, mat, caps[0], caps[1], subsurf, nofs)

def catmull(pts, k=6):
    P = [pts[0]] + pts + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in range(k):
            t = s / k
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1]); return out

def ribbon(name, path, width, mat, side_fn, subsurf=1, nofs=False, thick=0.004):
    V = []; F = []; n = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        s = side_fn(p, t, i / (n - 1)); w = width(i / (n - 1)) if callable(width) else width
        nrm = t.cross(s).normalized() * thick
        V += [p - s * w / 2 - nrm, p + s * w / 2 - nrm, p + s * w / 2 + nrm, p - s * w / 2 + nrm]
    for i in range(n - 1):
        a = 4 * i
        for j in range(4):
            F.append((a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j))
    F.append((0, 1, 2, 3)); k = 4 * (n - 1); F.append((k + 3, k + 2, k + 1, k))
    return mkobj(name, V, F, mat, subsurf=subsurf, nofs=nofs)

def ellipsoid(name, c, R, rx, ry, rz, mat, seg=24, rings=14, nofs=False):
    V = []; F = []
    for i in range(rings + 1):
        ph = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            V.append(c + R @ Vector((math.sin(ph) * math.cos(th) * rx, math.sin(ph) * math.sin(th) * ry, math.cos(ph) * rz)))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg; F.append((a, a + seg, b + seg, b))
    return mkobj(name, V, F, mat, nofs=nofs)

# ---------------- 骨架 FK ----------------
def R(axis, deg): return Matrix.Rotation(D(deg), 3, axis)
LEN = dict(up=0.27, fo=0.24, th=0.43, sh=0.42)

def fk(P):
    J = {}; root = Vector((0, 0, P.get('pz', 0.95)))
    Mb = R('Z', P.get('yaw', 0)) @ R('X', -P.get('lean', 0)) @ R('Y', P.get('tilt', 0))
    Mc = Mb @ R('Z', P.get('twist', 0)) @ R('X', -P.get('chest', 0))
    J['Mb'], J['Mc'] = Mb, Mc; J['pelvis'] = root
    J['neck'] = root + Mc @ Vector((0, 0.0, 0.46))
    hy, hp, hr = P.get('head', (0, 0, 0))
    Mh = Mc @ R('Z', hy) @ R('X', hp) @ R('Y', hr); J['Mh'] = Mh
    J['head'] = J['neck'] + Mh @ Vector((0, -0.005, 0.165))
    for s, sg in (('L', 1), ('R', -1)):
        fl, ab, el, tw = P.get('arm' + s, (0, 12, 10, 0))
        sh = root + Mc @ Vector((sg * 0.155, 0.01, 0.405)); J['sh' + s] = sh
        Mu = Mc @ R('X', -fl) @ R('Y', -sg * ab) @ R('Z', sg * tw)
        el_p = sh + Mu @ Vector((0, 0, -LEN['up'])); Mf = Mu @ R('X', -el)
        wr = el_p + Mf @ Vector((0, 0, -LEN['fo']))
        J['el' + s], J['wr' + s], J['Mu' + s], J['Mf' + s] = el_p, wr, Mu, Mf
        hf, ha, kn = P.get('leg' + s, (0, 3, 0))
        hip = root + Mb @ Vector((sg * 0.085, 0, -0.04))
        Ml = Mb @ R('X', -hf) @ R('Y', -sg * ha)
        kp = hip + Ml @ Vector((0, 0, -LEN['th'])); Mk = Ml @ R('X', kn)
        an = kp + Mk @ Vector((0, 0, -LEN['sh']))
        fa = P.get('foot' + s, None)
        Mft = Mk @ R('X', -kn * 0 + (fa if fa is not None else 0))
        J['hip' + s], J['kn' + s], J['an' + s], J['Mk' + s] = hip, kp, an, Mk
        fd = (Mb @ Vector((0, -1 if fa is None else 1, 0))); fd.z = 0
        J['toe' + s] = an + fd.normalized() * 0.11 + Vector((0, 0, -0.02))
    return J

def make_armature(J):
    a = bpy.data.armatures.new('rig'); ob = bpy.data.objects.new('rig', a); S.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, h, t, par=None):
        b = a.edit_bones.new(n); b.head = h; b.tail = t
        if par: b.parent = a.edit_bones[par]
    bone('spine', J['pelvis'], J['neck']); bone('head', J['neck'], J['head'], 'spine')
    for s in 'LR':
        bone('up' + s, J['sh' + s], J['el' + s], 'spine'); bone('fo' + s, J['el' + s], J['wr' + s], 'up' + s)
        bone('th' + s, J['hip' + s], J['kn' + s], 'spine'); bone('sh' + s, J['kn' + s], J['an' + s], 'th' + s)
    bpy.ops.object.mode_set(mode='OBJECT'); ob.hide_render = True; return ob

# ---------------- 身体 ----------------
def torso(J):
    Mb, Mc, p = J['Mb'], J['Mc'], J['pelvis']
    # (h, rx, ry, dy)
    prof = [(-0.06, 0.150, 0.110, 0.0), (0.02, 0.128, 0.092, 0.0), (0.10, 0.118, 0.085, 0.0), (0.18, 0.128, 0.090, -0.008),
            (0.25, 0.142, 0.100, -0.016), (0.31, 0.150, 0.098, -0.012), (0.36, 0.160, 0.090, -0.004), (0.40, 0.160, 0.080, 0),
            (0.43, 0.120, 0.065, 0), (0.455, 0.055, 0.048, 0)]
    rings = []
    for h, rx, ry, dy in prof:
        w = min(1, max(0, (h - 0.05) / 0.25)); M = (Mb if w < 0.5 else Mc)
        c = p + M @ Vector((0, dy, h)); rr = []
        for j in range(24):
            th = 2 * math.pi * j / 24; x = math.cos(th) * rx; y = math.sin(th) * ry
            rr.append(c + M @ Vector((x, y, 0)))
        rings.append(rr)
    loft('torso', rings, M_ROBE(), cap_start=False, cap_end=True)
    # 腰封
    band = []
    for h, k in ((0.015, 1.06), (0.05, 1.07), (0.085, 1.07), (0.12, 1.06)):
        rx = 0.128 + (0.118 - 0.128) * (h - 0.02) / 0.08; ry = 0.092 + (0.085 - 0.092) * (h - 0.02) / 0.08
        c = p + Mb @ Vector((0, 0, h)); band.append([c + Mb @ Vector((math.cos(2 * math.pi * j / 24) * rx * k, math.sin(2 * math.pi * j / 24) * ry * k, 0)) for j in range(24)])
    loft('sash', band, M_SASH(), subsurf=1)
    # 交领（右衽：左襟压右，领线从穿者左肩→右腰）
    tri = BVHTree.FromPolygons([v.co.copy() for v in []], []) if False else None
    def surf(x, h, off):
        # 胸前表面点（按 prof 插值）
        for i in range(len(prof) - 1):
            if prof[i][0] <= h <= prof[i + 1][0]:
                a, b = prof[i], prof[i + 1]; t = (h - a[0]) / (b[0] - a[0]); break
        else:
            a = b = prof[-2]; t = 0
        rx = a[1] + (b[1] - a[1]) * t; ry = a[2] + (b[2] - a[2]) * t; dy = a[3] + (b[3] - a[3]) * t
        xx = max(-0.98, min(0.98, x / rx)); y = -math.sqrt(1 - xx * xx) * ry + dy - off
        M = Mb if h < 0.17 else Mc
        return p + M @ Vector((x, y, h))
    for nm, sg, off in (('collar_in', -1, 0.004), ('collar_out', 1, 0.008)):
        pts = []
        for i in range(13):
            t = i / 12; h = 0.445 - t * 0.33; x = sg * (0.045 - t * 0.115) if t < 1 else sg * -0.07
            x = sg * (0.05 * (1 - t) ** 1.3) - sg * 0.075 * t
            pts.append(surf(x, h, off))
        nk = J['neck']; back = [nk + Mc @ Vector((sg * 0.055, 0.03, -0.02)), nk + Mc @ Vector((sg * 0.06, -0.005, -0.012))]
        path = catmull(back + pts, 3)
        ribbon(nm, path, 0.034 if nm == 'collar_out' else 0.028, M_TRIM() if nm == 'collar_out' else toon('wl', '#ffffff', '#d4dbef'),
               lambda q, t, u: (Mc @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.003)
    # 腰封垂带 + 玉佩
    for sg in (-1, 1):
        a = p + Mb @ Vector((sg * 0.03, -0.105, 0.05)); pts = [a, a + Mb @ Vector((sg * 0.012, -0.03, -0.15)), a + Mb @ Vector((sg * 0.02, -0.04, -0.38))]
        ribbon('tassel%d' % sg, catmull(pts, 5), 0.022, M_SASH(), lambda q, t, u: Vector((1, 0, 0)).cross(Vector((0, 0, 1))).cross(t).normalized() if False else (Mb @ Vector((1, 0, 0))), thick=0.002)
    ellipsoid('jade', p + Mb @ Vector((0.0, -0.13, -0.16)), Mb, 0.022, 0.008, 0.026, toon('jade', '#cfe8e4', '#86b4b0', '#ffffff'))

def skirt(J):
    """布料从上往下垂：高度 z 的环包住所有高于 z 的腿部采样点"""
    pel = J['pelvis']; Mb = J['Mb']; wz = pel.z + 0.06
    samp = []
    for s in 'LR':
        for a, b in (('hip', 'kn'), ('kn', 'an'), ('an', 'toe')):
            for k in range(9): samp.append(J[a + s].lerp(J[b + s], k / 8))
    for j in range(16):
        th = 2 * math.pi * j / 16; samp.append(pel + Mb @ Vector((math.cos(th) * 0.13, math.sin(th) * 0.095, 0.0)))
    zb = max(0.012, min(p.z for p in samp) - 0.005)
    NZ = 18; rings = []; prev = None; ex_prev = (0, 0)
    fwd = Mb @ Vector((0, -1, 0)); fwd.z = 0; fwd.normalize(); side = Vector((-fwd.y, fwd.x, 0))
    for i in range(NZ + 1):
        t = i / NZ; z = wz + (zb - wz) * (t ** 0.9)
        pts = [q for q in samp if q.z >= z - 0.03] or [pel]
        xs = [q.dot(side) for q in pts]; ys = [q.dot(fwd) for q in pts]
        cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
        m = 0.05 + 0.10 * t ** 1.2 + (0.14 * max(0, (0.25 - z) / 0.25) ** 2 if pel.z < 0.7 else 0)
        ex = (max(xs) - min(xs)) / 2 + m; ey = (max(ys) - min(ys)) / 2 + m * 0.85
        ex = max(ex, ex_prev[0] * 0.995); ey = max(ey, ex_prev[1] * 0.99); ex_prev = (ex, ey)
        if prev:
            cx = prev[0] * 0.25 + cx * 0.75; cy = prev[1] * 0.25 + cy * 0.75
        prev = (cx, cy); rr = []
        for j in range(40):
            th = 2 * math.pi * j / 40
            pl = 1 + 0.035 * t * math.sin(7 * th + 1.3) + 0.02 * t * math.sin(13 * th)
            rr.append(side * (cx + math.cos(th) * ex * pl) + fwd * (cy + math.sin(th) * ey * pl) + Vector((0, 0, z)))
        rings.append(rr)
    loft('skirt', rings, M_ROBE(), subsurf=1)
    # 裙摆蓝缘
    hem = []
    for k, rr in enumerate((rings[-2], rings[-1])):
        hem.append([q + (q - Vector((q.x, q.y, q.z))) for q in rr])
    edge = [[q * 1.0 + (q - (sum(rings[-1], Vector()) / 40)).normalized() * 0.004 for q in rings[-1]]]
    top = [[r.lerp(q, 0.75) + (r - (sum(rings[-1], Vector()) / 40)).normalized() * 0.004 for r, q in zip(rings[-1], rings[-2])]]
    loft('hem', top + edge, M_TRIM(), subsurf=1)
    for s in 'LR':   # 鞋头
        a, tt = J['an' + s], J['toe' + s]
        d = (tt - a); d.z = 0
        if d.length < 1e-4: continue
        M = Matrix((d.normalized().cross(Vector((0, 0, 1))), -d.normalized(), Vector((0, 0, 1)))).transposed() if False else None
        yv = -d.normalized(); xv = yv.cross(Vector((0, 0, 1))); Mm = Matrix((xv, yv, Vector((0, 0, 1)))).transposed()
        ellipsoid('shoe' + s, a.lerp(tt, 0.6) + Vector((0, 0, 0.012)), Mm, 0.035, 0.075, 0.03, M_SHOE())

def arm(J, s, P):
    sh, el, wr = J['sh' + s], J['el' + s], J['wr' + s]
    sg = 1 if s == 'L' else -1
    down = Vector((0, 0, -1))
    path = catmull([sh + J['Mc'] @ Vector((-sg * 0.03, 0, 0.0)), sh, sh.lerp(el, 0.5), el, el.lerp(wr, 0.5), wr], 3)
    n = len(path); rings = []; drape = P.get('drape', 0.20)
    for i, c in enumerate(path):
        t = i / (n - 1)
        tg = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        gp = down - tg * down.dot(tg); m = gp.length
        gd = gp.normalized() if m > 1e-3 else Vector((0, 0, 0))
        r = 0.05 + 0.035 * t
        bag = drape * (max(0, (t - 0.25) / 0.75) ** 1.4) * m
        bell = drape * 0.36 * (1 - m) * t ** 1.6
        u, v = frame(tg)
        rr = []
        for j in range(24):
            th = 2 * math.pi * j / 24; d = math.cos(th) * u + math.sin(th) * v
            w = max(0.0, d.dot(gd)) ** 1.3
            rr.append(c + d * (r + bell) + gd * bag * w + down * bag * w * 0.35)
        rings.append(rr)
    # 袖口外翻一圈（衬里色由背面材质给）
    loft('sleeve' + s, rings, M_ROBE(), subsurf=1)
    cuff = [rings[-1], [q + (q - sum(rings[-1], Vector()) / 24).normalized() * 0.006 + (wr - path[-2]).normalized() * 0.012 for q in rings[-1]]]
    loft('cuff' + s, cuff, M_TRIM(), subsurf=1)
    # 前臂(袖内)+手
    Mf = J['Mf' + s]; hd = Mf @ Vector((0, 0, -1))
    tube('fore' + s, [el.lerp(wr, 0.4), wr], [0.026, 0.022], M_SKIN(), n=12, subsurf=1)
    hand(J, s, P.get('hand' + s, 'open'))

def hand(J, s, kind):
    sg = 1 if s == 'L' else -1
    Mf = J['Mf' + s] @ R('Z', sg * J.get('htw' + s, 0)); wr = J['wr' + s]; hd = Mf @ Vector((0, 0, -1))
    palm_c = wr + hd * 0.045
    if kind == 'fist':
        ellipsoid('hand' + s, palm_c, Mf, 0.03, 0.026, 0.038, M_SKIN()); return
    ellipsoid('hand' + s, palm_c, Mf, 0.036, 0.016, 0.05, M_SKIN())
    thumb_b = wr + hd * 0.02 + Mf @ Vector((-sg * 0.025, -0.01, 0))
    tube('thumb' + s, [thumb_b, thumb_b + Mf @ Vector((-sg * 0.018, -0.022, -0.03))], [0.009, 0.007], M_SKIN(), n=10)
    if kind == 'point':
        b = palm_c + hd * 0.035 + Mf @ Vector((-sg * 0.012, 0, 0))
        tube('index' + s, [b, b + hd * 0.06], [0.0075, 0.006], M_SKIN(), n=10)
    elif kind == 'open':
        b = palm_c + hd * 0.03
        ellipsoid('fingers' + s, b + hd * 0.03, Mf, 0.031, 0.011, 0.038, M_SKIN())
    elif kind == 'cast':
        for k in range(4):
            x = (-sg) * (0.018 - k * 0.012); b = palm_c + hd * 0.035 + Mf @ Vector((x, 0, 0))
            spread = Mf @ Vector((x * 0.6, -0.012 if kind == 'cast' else 0.006, 0))
            L = [0.045, 0.05, 0.047, 0.038][k]
            tube('fing%s%d' % (s, k), [b, b + hd * L * 0.55 + spread * 0.5, b + hd * L + spread], [0.0072, 0.0068, 0.006], M_SKIN(), n=8)

# ---------------- 头 ----------------
HA, HB, HC = 0.092, 0.100, 0.120
def head_verts():
    V = []; F = []; seg = 48; rings = 36
    for i in range(rings + 1):
        ph = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            x = math.sin(ph) * math.cos(th) * HA; y = math.sin(ph) * math.sin(th) * HB; z = math.cos(ph) * HC
            if z < 0:
                t = min(1, -z / HC); x *= 1 - 0.40 * t ** 1.5
                if y < 0: y *= 1 - 0.18 * t ** 2
                z *= 1 + 0.16 * t
                y += 0.012 * t * (1 if y > 0 else 0)
            if y > 0: y *= 1.04          # 后脑
            V.append(Vector((x, y, z)))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg; F.append((a, a + seg, b + seg, b))
    return V, F

def head(J, expr):
    Mh, hc = J['Mh'], J['head']
    V, F = head_verts(); bvh = BVHTree.FromPolygons(V, F)
    W = lambda v: hc + Mh @ v
    mkobj('head', [W(v) for v in V], F, M_SKIN())
    tube('neck', [J['neck'] + J['Mc'] @ Vector((0, 0.005, -0.02)), hc + Mh @ Vector((0, 0.01, -0.07))], [0.034, 0.032], M_SKIN(), n=14)
    def proj(x, z, off):
        hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        if hit[0] is None: return None
        return W(hit[0] + hit[1] * off)
    def decal(name, pts2, off, color, nofs=True):
        c = sum(pts2, Vector((0, 0))) / len(pts2)
        V3 = [proj(p.x, p.y, off) for p in pts2]; cc = proj(c.x, c.y, off)
        if None in V3 or cc is None: return
        V3.append(cc); n = len(pts2); Fc = [(n, j, (j + 1) % n) for j in range(n)]
        return mkobj(name, V3, Fc, flat(name + color, color), smooth=False, nofs=nofs)
    def ell(cx, cz, rx, rz, n=28, clip=None):
        out = []
        for j in range(n):
            th = 2 * math.pi * j / n; z = cz + math.sin(th) * rz
            if clip is not None: z = min(z, clip)
            out.append(Vector((cx + math.cos(th) * rx, z)))
        return out
    def stroke(name, pts2, w0, w1, off, color):
        # 2D 折线 → 面片（宽度从 w0 到 w1，两端尖）
        P2 = [Vector(p) for p in pts2]; n = len(P2); L_ = []; R_ = []
        for i, p in enumerate(P2):
            t = (P2[min(i + 1, n - 1)] - P2[max(i - 1, 0)]).normalized(); nrm = Vector((-t.y, t.x))
            u = i / (n - 1); w = (w0 + (w1 - w0) * u) * (math.sin(math.pi * min(1, max(0.0, u)) ) ** 0.35 if n > 2 else 1)
            L_.append(p + nrm * w / 2); R_.append(p - nrm * w / 2)
        ring = L_ + R_[::-1]; V3 = [proj(q.x, q.y, off) for q in ring]
        if None in V3: return
        Fq = [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)]
        mkobj(name, V3, Fq, flat(name + color, color), smooth=False, nofs=True)
    E = dict(calm=dict(open=1.0, brow=0, mouth='line', look=(0, 0)),
             smile=dict(open=0, happy=1, brow=0.004, mouth='smile', blush=1, look=(0, 0)),
             angry=dict(open=0.72, brow=-1, mouth='frown', look=(0, -0.002)),
             shock=dict(open=1.15, brow=0.012, mouth='o', look=(0, 0), small_iris=1),
             blink=dict(open=0, brow=0, mouth='line', look=(0, 0)))[expr]
    lash = C['hair'][1]; brow_c = C['hair'][0]
    for sg in (1, -1):
        ex, ez = sg * 0.037, -0.012; rx, rz = 0.024, 0.024 * max(E['open'], 0.01)
        top = ez + 0.024 * min(E['open'], 1.0) * (0.85 if E['open'] < 1 else 1)
        if E['open'] > 0.05:
            decal('eyew%d' % sg, ell(ex, ez, rx, 0.024, clip=top), 0.0015, '#ffffff')
            ir = 0.0145 * (0.8 if E.get('small_iris') else 1); lx, lz = E['look']
            decal('iris%d' % sg, ell(ex + lx - sg * 0.002, ez + lz - 0.001, ir, ir * 1.38, clip=top), 0.0025, C['iris'])
            decal('irisd%d' % sg, ell(ex + lx - sg * 0.002, ez + lz + 0.006, ir * 0.85, ir * 0.7, clip=top), 0.0030, C['iris2'])
            decal('pup%d' % sg, ell(ex + lx - sg * 0.002, ez + lz, ir * 0.42, ir * 0.62, clip=top), 0.0035, '#141a30')
            decal('hl%d' % sg, ell(ex - sg * 0.002 - 0.006, min(ez + 0.009, top - 0.006), 0.0048, 0.0055), 0.0045, '#ffffff')
            decal('hl2%d' % sg, ell(ex - sg * 0.002 + 0.006, ez - 0.012, 0.0022, 0.0022), 0.0045, '#e8f0ff')
            # 上睫毛：沿眼白上沿，外眼角上挑
            arc = []
            for k in range(11):
                u = k / 10; a = math.pi * (1 - u) if sg > 0 else math.pi * u
                xx = ex + math.cos(a) * rx * 1.08; zz = min(ez + math.sin(a) * 0.024 * 1.02, top + 0.0012)
                arc.append((xx, zz))
            arc = arc if sg > 0 else arc  # 内→外
            ox, oz = arc[-1]; arc.append((ox + sg * 0.007, oz + 0.004))
            stroke('lash%d' % sg, arc, 0.0045, 0.0055, 0.005, lash)
            stroke('lowl%d' % sg, [(ex + sg * 0.004, ez - 0.0225), (ex + sg * 0.016, ez - 0.019), (ex + sg * 0.024, ez - 0.012)], 0.0016, 0.002, 0.004, lash)
        else:
            if E.get('happy'):
                arc = [(ex - 0.022 + 0.044 * k / 10, ez - 0.004 + 0.011 * math.sin(math.pi * k / 10)) for k in range(11)]
            else:
                arc = [(ex - 0.023 + 0.046 * k / 10, ez - 0.004 - 0.005 * math.sin(math.pi * k / 10)) for k in range(11)]
            if sg < 0: arc = arc[::-1]
            stroke('lashc%d' % sg, arc, 0.004, 0.005, 0.005, lash)
        # 眉
        b = E['brow']
        if b == -1:
            br = [(sg * 0.016, 0.022), (sg * 0.035, 0.030), (sg * 0.058, 0.036)]
        else:
            br = [(sg * 0.017, 0.030 + b), (sg * 0.036, 0.037 + b), (sg * 0.057, 0.034 + b * 0.6)]
        stroke('brow%d' % sg, br, 0.0042, 0.0025, 0.004, brow_c)
        if E.get('blush'):
            decal('blush%d' % sg, ell(sg * 0.046, -0.040, 0.014, 0.006), 0.0015, C['blush'])
    # 鼻、嘴
    stroke('nose', [(0.002, -0.040), (0.0045, -0.046)], 0.0022, 0.0018, 0.003, C['skin'][1])
    mz = -0.073; m = E['mouth']
    if m == 'line':
        stroke('mouth', [(-0.010, mz + 0.001), (0, mz), (0.010, mz + 0.001)], 0.0022, 0.0022, 0.003, C['lips'])
    elif m == 'smile':
        stroke('mouth', [(-0.014, mz + 0.005), (-0.006, mz - 0.001), (0.006, mz - 0.001), (0.014, mz + 0.005)], 0.0026, 0.0026, 0.003, C['lips'])
    elif m == 'frown':
        stroke('mouth', [(-0.011, mz - 0.003), (0, mz + 0.0005), (0.011, mz - 0.003)], 0.0024, 0.0024, 0.003, C['lips'])
    elif m == 'o':
        decal('mouth', ell(0, mz - 0.002, 0.0075, 0.0095), 0.003, '#8a3a40')
    hair(J, bvh, W)

def hair(J, bvh, W):
    Mh = J['Mh']; HS = 1.10
    def sph(az, el, k=HS):   # az: 0=正前(-Y)，正值向穿者左(+X)；el: 仰角
        d = Vector((math.sin(D(az)) * math.cos(D(el)) * HA, -math.cos(D(az)) * math.cos(D(el)) * HB, math.sin(D(el)) * HC))
        hit = bvh.ray_cast(Vector((0, 0, 0.01)) + d * 3, -d.normalized())
        base = hit[0] if hit[0] is not None else d
        return base + base.normalized() * (k - 1) * 0.1
    # 头顶发壳
    V, F = head_verts(); keep = {}
    V2 = []
    for i, v in enumerate(V):
        V2.append(v * 1.075 + Vector((0, 0.004, 0.006)))
    F2 = []
    for f in F:
        cs = [V[i] for i in f]; cy = sum(c.y for c in cs) / 4; cz = sum(c.z for c in cs) / 4; cx = sum(abs(c.x) for c in cs) / 4
        front_face = cy < -0.02 and cz < 0.055 - 0.25 * max(0, cx - 0.06)
        if front_face or cz < -0.075 or (cz < -0.03 and cy < 0.02): continue
        F2.append(f)
    mkobj('hcap', [W(v) for v in V2], F2, M_HAIR(), subsurf=0)
    # 刘海：8 缕
    for k, (az, tip_el, w) in enumerate([(-66, -14, 0.046), (-48, 4, 0.050), (-31, 16, 0.052), (-15, 9, 0.050), (0, 20, 0.046),
                                          (14, 11, 0.050), (30, 17, 0.052), (47, 3, 0.050), (65, -16, 0.046)]):
        pts = [sph(az * 0.4, 75, 1.06), sph(az * 0.75, 52, 1.12), sph(az * 0.95, 32, 1.12), sph(az * 0.97, tip_el, 1.07)]
        path = [W(p) for p in catmull(pts, 4)]
        ribbon('bang%d' % k, path, lambda u, w=w: w * (1 - u ** 2.2) + 0.002, M_HAIR(),
               lambda q, t, u: (q - W(Vector((0, 0, 0)))).normalized().cross(t).normalized(), thick=0.006)
    # 鬓边长发两缕
    for sg in (1, -1):
        pts = [sph(sg * 80, 35, 1.10), sph(sg * 88, 0, 1.12), sph(sg * 90, -40, 1.14), Vector((sg * 0.085, -0.03, -0.20)), Vector((sg * 0.10, -0.06, -0.36))]
        path = [W(p) for p in catmull(pts, 4)]
        ribbon('lock%d' % sg, path, lambda u: 0.032 * (1 - u ** 2) + 0.003, M_HAIR(),
               lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.007)
    # 背后长发（到腰）
    rings = []
    spine = [Vector((0, 0.06, 0.02)), Vector((0, 0.10, -0.08)), Vector((0, 0.115, -0.22)), Vector((0, 0.12, -0.40)), Vector((0, 0.11, -0.58)), Vector((0, 0.10, -0.72))]
    sp = catmull(spine, 4)
    for i, c in enumerate(sp):
        u = i / (len(sp) - 1); wx = 0.085 + 0.02 * math.sin(math.pi * min(1, u * 1.6)) - 0.075 * u ** 2.5; wy = 0.035 * (1 - u) + 0.012
        rr = []
        for j in range(24):
            th = 2 * math.pi * j / 24; wav = 1 + (0.04 + 0.10 * u) * abs(math.sin(3 * th))
            rr.append(W(c + Vector((math.cos(th) * wx * wav, math.sin(th) * wy, 0))))
        rings.append(rr)
    loft('backhair', rings, M_HAIR(), cap_end=True, subsurf=1)
    # 高髻 + 星冠
    ellipsoid('bun', W(Vector((0, 0.035, 0.155))), Mh @ R('X', 20), 0.058, 0.050, 0.060, M_HAIR())
    tb = []
    for k in range(6):
        a = 2 * math.pi * k / 6
    tor = []
    for i in range(13):
        ph = 2 * math.pi * i / 12; c = Vector((math.cos(ph) * 0.05, 0.04 + math.sin(ph) * 0.045, 0.11))
        tor.append(W(c))
    tube('bunring', tor, [0.016] * 13, M_HAIR(), n=12, caps=(False, False))
    # 冠：前弧 + 三星
    arc = [W(Vector((math.sin(a) * 0.062, -0.012 + 0.03 * (1 - math.cos(a)), 0.165 + 0.012 * math.cos(a)))) for a in [D(x) for x in range(-70, 71, 14)]]
    tube('crownband', arc, [0.0075] * len(arc), M_CROWN(), n=10)
    for k, (ax, sz, up) in enumerate([(0, 0.032, 0.05), (-0.04, 0.022, 0.03), (0.04, 0.022, 0.03)]):
        c = Vector((ax, -0.005 + abs(ax) * 0.4, 0.165 + up)); pts = []
        for j in range(10):
            r = sz if j % 2 == 0 else sz * 0.42; a = math.pi / 2 + j * math.pi / 5
            pts.append(c + Vector((math.cos(a) * r, 0, math.sin(a) * r)))
        Vs = [W(p + Vector((0, -0.004, 0))) for p in pts] + [W(p + Vector((0, 0.004, 0))) for p in pts] + [W(c + Vector((0, -0.008, 0))), W(c + Vector((0, 0.008, 0)))]
        Fs = [(20, j, (j + 1) % 10) for j in range(10)] + [(21, 10 + (j + 1) % 10, 10 + j) for j in range(10)] + [(j, 10 + j, 10 + (j + 1) % 10, (j + 1) % 10) for j in range(10)]
        mkobj('star%d' % k, Vs, Fs, M_CROWN(), smooth=False)
    ellipsoid('gem', W(Vector((0, -0.012, 0.215))), Mh, 0.008, 0.006, 0.008, toon('gem', C['gem'], '#2a4aa8', '#e0ecff'))
    # 星坠流苏
    for sg in (1, -1):
        a = Vector((sg * 0.062, 0.0, 0.16)); pts = [a, a + Vector((sg * 0.01, -0.005, -0.05)), a + Vector((sg * 0.012, -0.005, -0.10))]
        ellipsoid('tg%d' % sg, W(a + Vector((sg * 0.004, 0.0, -0.012))), Mh, 0.007, 0.005, 0.009, toon('gem', C['gem'], '#2a4aa8', '#e0ecff'))

def pibo(J, P):
    """披帛：左垂端 → 左肘 → 背后肩胛 → 右肘 → 右垂端"""
    Mc = J['Mc']; down = Vector((0, 0, -1)); pts = []
    for s, sg in (('L', 1), ('R', -1)):
        el = J['el' + s]; wr = J['wr' + s]; sh = J['sh' + s]
        hang_from = el.lerp(wr, 0.35) + Mc @ Vector((sg * 0.03, 0.03, -0.03))
        end = hang_from + Vector((0, 0, -0.58)) + Mc @ Vector((sg * 0.13, 0.08, 0))
        end.z = max(end.z, 0.2)
        seg = [end, hang_from.lerp(end, 0.5) + Mc @ Vector((-sg * 0.015, -0.02, 0)), hang_from, sh.lerp(el, 0.55) + Mc @ Vector((sg * 0.05, 0.09, 0)), J['pelvis'] + Mc @ Vector((sg * 0.13, 0.14, 0.27))]
        pts.append(seg if s == 'L' else seg[::-1])
    path = catmull(pts[0] + [J['pelvis'] + Mc @ Vector((0, 0.15, 0.17))] + pts[1], 6)
    ctr = J['pelvis'] + Mc @ Vector((0, 0.02, 0.3))
    def side(q, t, u):
        rad = q - ctr; rad.z = 0; rad = rad.normalized() if rad.length > 1e-3 else Vector((0, 1, 0))
        fwd = Mc @ Vector((0, -1, 0)); wb = max(0.0, rad.dot(-fwd)) ** 0.7
        nrm = (rad * wb + fwd * (1 - wb)).normalized()
        s = t.cross(nrm)
        return s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    ribbon('pibo', path, lambda u: 0.055 + 0.07 * (2 * abs(u - 0.5)) ** 3, M_PIBO(), side, thick=0.0018)

def build(P, expr='calm'):
    J = fk(P); J['htwL'] = P.get('htwL', 0); J['htwR'] = P.get('htwR', 0)
    torso(J); skirt(J); arm(J, 'L', P); arm(J, 'R', P); head(J, expr); 
    if P.get('pibo', True): pibo(J, P)
    if P.get('fx') == 'cast': cast_fx(J)
    try: make_armature(J)
    except Exception as e: print('armature skip', e)
    return J

def cast_fx(J):
    c = J['wrL'] + (J['Mf' + 'L'] @ Vector((0, 0, -1))) * 0.07 + J['Mc'] @ Vector((0, -0.10, 0.03))
    for k in range(5):
        r = 0.05 + 0.035 * k; pts = [c + J['Mc'] @ Vector((math.cos(a) * r, 0, math.sin(a) * r)) for a in [2 * math.pi * i / 40 for i in range(41)]]
        tube('ring%d' % k, pts, [0.0018] * len(pts), flat('fxr', '#9cc4ff'), n=6, caps=(False, False), nofs=True, subsurf=0)
    for k in range(7):
        a = 2 * math.pi * k / 7; r = 0.16; cc = c + J['Mc'] @ Vector((math.cos(a) * r, -0.01, math.sin(a) * r))
        ellipsoid('spark%d' % k, cc, Matrix.Identity(3), 0.008, 0.008, 0.008, flat('fxs', '#e6f0ff'), seg=10, rings=6, nofs=True)
    ellipsoid('orb', c, Matrix.Identity(3), 0.03, 0.03, 0.03, flat('fxo', '#ffffff'), nofs=True)

# ---------------- 姿势库 ----------------
POSES = {
 'stand': dict(armL=(8, 14, 25, 20), armR=(8, 14, 25, 20)),
 'cast':  dict(armL=(80, 18, 55, -25), armR=(25, 22, 95, 60), head=(8, 4, 0), handL='cast', handR='open', fx='cast', twist=-8, drape=0.24),
 'walk':  dict(armL=(-18, 12, 18, 10), armR=(26, 12, 30, 10), legL=(-22, 2, 8), legR=(26, 2, 18), pz=0.94, lean=3, twist=6, head=(0, -2, 0)),
 'point': dict(armR=(85, 48, 8, 0), armL=(15, 10, 70, 70), handR='point', head=(-25, -4, 0), twist=-10),
 'kneel': dict(pz=0.50, legL=(0, 6, 92), legR=(0, 6, 92), armL=(28, 18, 62, 40), armR=(28, 18, 62, 40), lean=6, head=(0, 12, 0), footL=-180, footR=-180),
 'bow':   dict(armL=(55, 10, 80, 55), armR=(55, 10, 80, 55), lean=28, head=(0, 12, 0), chest=6),
}
# 项目：name -> (pose, expr, cam_yaw, framing)
ITEMS = {
 'front': ('stand', 'calm', 0, 'full'), 'q34': ('stand', 'calm', -35, 'full'), 'side': ('stand', 'calm', -90, 'full'),
 'q34b': ('stand', 'calm', -145, 'full'), 'back': ('stand', 'calm', 180, 'full'),
 'cast': ('cast', 'calm', -25, 'full'), 'walk': ('walk', 'calm', -40, 'full'), 'point': ('point', 'angry', -20, 'full'),
 'kneel': ('kneel', 'blink', -35, 'full'),
 'e_calm': ('stand', 'calm', 0, 'head'), 'e_smile': ('stand', 'smile', -25, 'head'),
 'e_angry': ('stand', 'angry', -15, 'head'), 'e_shock': ('stand', 'shock', 20, 'head'),
}

def camera(J, yaw, framing):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; ob = bpy.data.objects.new('cam', cam); S.collection.objects.link(ob)
    S.camera = ob
    if framing == 'full':
        tgt = Vector((0, 0, 0.95)); cam.ortho_scale = 2.12; S.render.resolution_x, S.render.resolution_y = 720, 1280
        LS.linestyle.thickness = 2.2
    else:
        tgt = J['head'] + Vector((0, 0, 0.0)); cam.ortho_scale = 0.46; S.render.resolution_x, S.render.resolution_y = 640, 640
        LS.linestyle.thickness = 3.0
    d = R('Z', yaw) @ Vector((0, -4, 0.15 if framing == 'full' else 0.05))
    ob.location = tgt + d
    ob.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.clip_end = 20

if __name__ == '__main__':
    pose, expr, yaw, framing = ITEMS[ITEM]
    J = build(POSES[pose], expr)
    camera(J, yaw, framing)
    S.render.filepath = os.path.abspath(os.path.join(OUT, f'{CHAR}_{ITEM}.png'))
    bpy.ops.render.render(write_still=True)
    print('RENDERED', S.render.filepath)
