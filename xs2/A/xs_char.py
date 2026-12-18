# xs_char.py — 星宿篇 v2 Blender 程序化古风人物 r4（bpy 4.2/4.3）
# 用法: blender -b -P xs_char.py -- --char xingsu --shard 0/8 --out out/   （或 --only walk_q,e_calm_f_0_o）
# 思路: 自写 FK 骨架 → 硬部件(头/五指手/鞋/道具)挂关节，软部件(广袖重力袖袋/裙摆/披帛/分缕长发)按姿势+风向现算
#       Cycles 纯自发光 → 分层输出(lit 亮色 / shd 暗色 / nrm 相机空间法线+材质码 / Freestyle 线) → post.py 按任意光位合成
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
CHAR = arg('--char', 'xingsu'); OUT = arg('--out', 'out'); SHARD = arg('--shard', '0/1'); ONLY = arg('--only', '')
LIST = '--list' in argv
D = math.radians
Z = Vector((0, 0, 1))

def hx(h):   # Raw 视图变换：直接用 sRGB 值
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1]

# ======================= 角色表 =======================
BASE_F = dict(sex='f', k=1.0, ws=1.0, hsc=1.0, outfit='robe', sleeve='wide', pibo=True, eyes='f', beard=None, horns=False,
              tusks=False, back='waist', bangs='f', hood=False, glow=None, float=False, cape=None, mark=None,
              skin=('#fff1e8', '#f2cfc2'), lips='#c9645a', blush='#ffcfc8', line='#262a40', shoe=('#3c5cb8', '#263c80'),
              fx='#9cc4ff')
def F(**kw):
    d = dict(BASE_F); d.update(kw); return d
def Mm(**kw):
    d = dict(BASE_F); d.update(sex='m', ws=1.16, k=1.06, pibo=False, eyes='m', back='none', bangs='m', lips='#b86a5e', blush=None)
    d.update(kw); return d
CH = {
 'xingsu': F(name='星宿', hair='starbun', robe=('#f7f9fd', '#d0d7ec', '#ffffff'), trim=('#3c5cb8', '#263c80'), lining=('#d9e4ff', '#9fb2e0'),
             hairc=('#2e3650', '#222840', '#6a79a6'), iris='#4a6ab8', iris2='#22346e', sash=('#3c5cb8', '#263c80'),
             pibo_c=('#c4dafc', '#9db4e4'), crown=('#e8eefc', '#9aa8c8'), gem='#5a8aff', mark='#5a8aff'),
 'xingsu_kid': F(name='幼年星宿', k=0.60, hsc=1.34, hair='twinbun', outfit='tunic', sleeve='narrow', pibo=False, back='shoulder', bangs='kid',
             robe=('#d9cdb4', '#b3a585', None), trim=('#8a6e4a', '#6a5236'), lining=('#c9bb9c', '#a39374'), pants=('#8a7a60', '#665844'),
             hairc=('#2e3650', '#222840', '#5a6890'), iris='#4a6ab8', iris2='#22346e', sash=('#8a6e4a', '#6a5236'), ribbon='#c8402a',
             crown=None, gem=None, shoe=('#6a5236', '#4a3a26'), skin=('#fbe6d8', '#e9c3b0')),
 'minghao': F(name='明皓仙子', k=0.94, hsc=1.08, hair='twinbun', back='shoulder', bangs='kid', robe=('#fff4d8', '#f2d79e', '#ffffff'),
             trim=('#f08a2c', '#c4661a'), lining=('#ffe2a8', '#f0be70'), hairc=('#4a3428', '#3a2820', '#8a6a52'), iris='#c8842a',
             iris2='#7a4a14', sash=('#f08a2c', '#c4661a'), pibo_c=('#ffd28a', '#f2ae5a'), ribbon='#f08a2c', crown=None, gem='#ffb040',
             shoe=('#f08a2c', '#c4661a'), mark='#ff8a3a', fx='#ffd28a'),
 'yuxiu': F(name='毓秀仙子', hair='pinbun', buyao=True, robe=('#fff0f3', '#f5c9d4', '#ffffff'), trim=('#e0607e', '#b8405e'),
             lining=('#ffd6e0', '#f0a8bc'), hairc=('#3a2a38', '#2c1f2c', '#7a5a78'), iris='#c85a7e', iris2='#7a2a48',
             sash=('#e0607e', '#b8405e'), pibo_c=('#ffc6d4', '#f29ab2'), crown=('#ffe0e8', '#d8a0b0'), gem='#ff6a90', shoe=('#e0607e', '#b8405e'),
             mark='#ff6a90', fx='#ffb0c8'),
 'fengya': F(name='丰雅仙子', hair='pinbun', robe=('#effaf6', '#bfe2d6', '#ffffff'), trim=('#2a9a84', '#1a7262'), lining=('#c8f0e4', '#94d2c0'),
             hairc=('#23363a', '#182a2e', '#5a7a80'), iris='#2a9a84', iris2='#145a4c', sash=('#2a9a84', '#1a7262'),
             pibo_c=('#bfeadc', '#8ccfba'), crown=('#e4fff6', '#8cc8b6'), gem='#3ad0a8', shoe=('#2a9a84', '#1a7262'), fx='#9ff0d8'),
 'shijie': F(name='师姐', hair='pinbun', k=1.02, robe=('#f6f0fd', '#d8c8f0', '#ffffff'), trim=('#7a5ab8', '#5a3e90'), lining=('#e4d8ff', '#bca8ec'),
             hairc=('#2a2438', '#1e1a2a', '#64587e'), iris='#7a5ab8', iris2='#40286e', sash=('#7a5ab8', '#5a3e90'),
             pibo_c=('#dccfff', '#b8a4ec'), crown=('#efe8ff', '#a898c8'), gem='#9a7aff', shoe=('#7a5ab8', '#5a3e90'), fx='#c8b4ff'),
 'yuanshi': Mm(name='元始仙尊', hair='topknot', eyes='old', back='waist', beard='long', k=1.08, robe=('#fffaf0', '#ecdcb8', '#ffffff'),
             trim=('#d8a530', '#a8781a'), lining=('#fff0c8', '#e6c98a'), hairc=('#f4f4f6', '#c8ccd8', '#ffffff'), iris='#8a6a3a',
             iris2='#4a3a1a', sash=('#d8a530', '#a8781a'), crown=('#ffd86a', '#c09030'), gem='#ff6a3a', shoe=('#a8781a', '#7a5410'),
             skin=('#f8e4d4', '#e2c0aa'), fx='#ffe08a'),
 'qihai': Mm(name='气海老祖', hair='bald', eyes='old', back='none', beard='long', k=1.0, robe=('#e8eef4', '#b8c4d4', '#ffffff'),
             trim=('#4a6a8a', '#324a66'), lining=('#d4dee8', '#a4b4c8'), hairc=('#eceef2', '#bcc2cc', '#ffffff'), iris='#5a7a9a',
             iris2='#2a3a5a', sash=('#4a6a8a', '#324a66'), crown=None, gem=None, shoe=('#4a6a8a', '#324a66'),
             skin=('#f6dfcc', '#dcb89e'), fx='#b8e0ff'),
 'juyang': Mm(name='巨阳仙尊', hair='topknot', back='none', beard='short', k=1.12, ws=1.3, robe=('#fff2e4', '#f0c8a0', '#ffffff'),
             trim=('#d0402a', '#9a2818'), lining=('#ffd6b0', '#f0a878'), hairc=('#2a1e1a', '#1e1612', '#6a4a3a'), iris='#c0602a',
             iris2='#6a2a10', sash=('#d0402a', '#9a2818'), crown=('#ffd040', '#c08a18'), gem='#ff3a1a', shoe=('#9a2818', '#6a180c'),
             skin=('#f6dcc6', '#dcb494'), fx='#ffb060'),
 'fangyuan': Mm(name='方源', hair='topknot', back='waist', eyes='cold', robe=('#3a3640', '#24222a', '#5a5664'), trim=('#8a2a2a', '#5a1a1a'),
             lining=('#4a2a2e', '#2e1a1e'), hairc=('#16161c', '#0c0c10', '#3a3a48'), iris='#5a1a1a', iris2='#2a0a0a',
             sash=('#8a2a2a', '#5a1a1a'), crown=('#2a2a32', '#16161c'), gem='#c02a2a', shoe=('#24222a', '#141218'),
             skin=('#f4e2d6', '#d8bcaa'), line='#141218', fx='#ff6a5a'),
 'lover': Mm(name='东海异人', hair='topknot', back='waist', eyes='m', robe=('#eefaf8', '#b8e0dc', '#ffffff'), trim=('#2a8a9a', '#1a6270'),
             lining=('#c8eef0', '#94ccd2'), hairc=('#1e2a34', '#141c24', '#4a6a7a'), iris='#3ae0e0', iris2='#0a8a8a',
             sash=('#2a8a9a', '#1a6270'), crown=('#e8f4f8', '#98b8c4'), gem='#3ae0e0', shoe=('#2a8a9a', '#1a6270'), fx='#8af8f0'),
 'beast': Mm(name='兽人', hair='wild', outfit='tunic', sleeve='narrow', back='shoulder', eyes='beast', k=1.16, ws=1.42, horns=True, tusks=True,
             robe=('#8a6e4e', '#64503a', None), trim=('#4a3a2a', '#30261a'), lining=('#7a6044', '#5a4630'), pants=('#5a4a3a', '#3e3228'),
             hairc=('#3a3028', '#2a221c', '#6a5a48'), iris='#e0c020', iris2='#8a6a00', sash=('#4a3a2a', '#30261a'), cape=('#b8a488', '#8a7860'),
             crown=None, gem=None, shoe=('#4a3a2a', '#30261a'), skin=('#9ab08a', '#748a66'), lips='#5a6a4a', line='#1e2418', fx='#ffb040'),
 'youhun': Mm(name='幽魂魔尊', hair='hood', hood=True, back='none', eyes='glow', glow='#c070ff', float=True, k=1.1,
             robe=('#3a2e4a', '#241c30', '#54466a'), trim=('#7a3ab8', '#4e2280'), lining=('#2a1e38', '#1a1226'), hairc=('#2a2036', '#1a1424', '#4a3a5e'),
             iris='#c070ff', iris2='#ffffff', sash=('#7a3ab8', '#4e2280'), crown=None, gem='#c070ff', shoe=('#241c30', '#141018'),
             skin=('#6a6480', '#4a4460'), lips='#3a2e4a', line='#120c1a', fx='#c070ff'),
}
C = CH[CHAR]

# ======================= 场景/渲染 =======================
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 16; S.cycles.use_denoising = False
S.cycles.max_bounces = 0; S.render.film_transparent = True
S.view_settings.view_transform = 'Raw'; S.view_settings.look = 'None'
S.render.use_freestyle = True; S.render.line_thickness_mode = 'ABSOLUTE'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
VL = S.view_layers[0]; FS = VL.freestyle_settings
FS.crease_angle = D(128); FS.use_culling = False; FS.as_render_pass = True
LS = FS.linesets[0] if FS.linesets else FS.linesets.new('L')
LS.select_by_visibility = True; LS.select_by_edge_types = True
LS.select_silhouette = LS.select_border = LS.select_crease = True
LS.select_by_collection = True
NOFS = bpy.data.collections.new('nofs'); S.collection.children.link(NOFS)
LS.collection = NOFS; LS.collection_negation = 'EXCLUSIVE'
LS.linestyle = LS.linestyle or bpy.data.linestyles.new('ls')
LS.linestyle.color = hx(C['line'])[:3]; LS.linestyle.thickness = 2.0
LS.linestyle.thickness_position = 'INSIDE'
for nm, tp in (('shd', 'COLOR'), ('nrm', 'COLOR'), ('mat', 'VALUE')):
    a = VL.aovs.add(); a.name = nm; a.type = tp

S.use_nodes = True; NT = S.node_tree; NT.nodes.clear()
RL = NT.nodes.new('CompositorNodeRLayers'); COMP = NT.nodes.new('CompositorNodeComposite')
NT.links.new(RL.outputs['Image'], COMP.inputs['Image'])
FO = NT.nodes.new('CompositorNodeOutputFile'); FO.format.file_format = 'PNG'; FO.format.color_mode = 'RGBA'
FO.file_slots.clear()
for nm, src in (('img', 'Image'), ('shd', 'shd'), ('nrm', 'nrm'), ('mat', 'mat'), ('fs', 'Freestyle')):
    FO.file_slots.new(nm + '_'); NT.links.new(RL.outputs[src], FO.inputs[-1])

MATS = {}
def _shader(name, base, shade, thr, hi, lining=None, lshade=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); geo = N.new('ShaderNodeNewGeometry')
    def rgb(c):
        n = N.new('ShaderNodeRGB'); n.outputs[0].default_value = hx(c); return n.outputs[0]
    lit = rgb(base); shd = rgb(shade)
    if lining:
        for which, a, b in (('lit', lit, rgb(lining)), ('shd', shd, rgb(lshade or lining))):
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            L.new(geo.outputs['Backfacing'], mx.inputs['Factor']); L.new(a, mx.inputs[6]); L.new(b, mx.inputs[7])
            if which == 'lit': lit = mx.outputs[2]
            else: shd = mx.outputs[2]
    L.new(lit, em.inputs['Color']); L.new(em.outputs[0], out.inputs[0])
    a1 = N.new('ShaderNodeOutputAOV'); a1.aov_name = 'shd'; L.new(shd, a1.inputs['Color'])
    vt = N.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
    L.new(geo.outputs['Normal'], vt.inputs[0])
    mad = N.new('ShaderNodeVectorMath'); mad.operation = 'MULTIPLY_ADD'
    mad.inputs[1].default_value = (0.5, 0.5, 0.5); mad.inputs[2].default_value = (0.5, 0.5, 0.5)
    L.new(vt.outputs[0], mad.inputs[0])
    a2 = N.new('ShaderNodeOutputAOV'); a2.aov_name = 'nrm'; L.new(mad.outputs[0], a2.inputs['Color'])
    a3 = N.new('ShaderNodeOutputAOV'); a3.aov_name = 'mat'; a3.inputs['Value'].default_value = thr + (0.5 if hi else 0)
    return m

def toon(name, base, shade, hi=None, lining=None, thr=0.42):
    if name not in MATS:
        MATS[name] = _shader(name, base, shade, thr, hi, lining[0] if lining else None, lining[1] if lining else None)
    return MATS[name]
def flat(name, color):
    if name not in MATS: MATS[name] = _shader(name, color, color, 0.0, False)
    return MATS[name]

M_SKIN = lambda: toon('skin', C['skin'][0], C['skin'][1], thr=0.36)
M_ROBE = lambda: toon('robe', C['robe'][0], C['robe'][1], C['robe'][2], lining=C['lining'], thr=0.40)
M_TRIM = lambda: toon('trim', C['trim'][0], C['trim'][1], lining=C['trim'])
M_HAIR = lambda: toon('hair', C['hairc'][0], C['hairc'][1], C['hairc'][2], thr=0.38)
M_SASH = lambda: toon('sash', C['sash'][0], C['sash'][1])
M_PIBO = lambda: toon('pibo', C['pibo_c'][0], C['pibo_c'][1], lining=(C['pibo_c'][1], C['pibo_c'][1]))
M_CROWN = lambda: toon('crown', C['crown'][0], C['crown'][1], '#ffffff', thr=0.35)
M_SHOE = lambda: toon('shoe', C['shoe'][0], C['shoe'][1])
M_GEM = lambda: toon('gem', C['gem'], C['gem'], '#ffffff', thr=0.2)

def mkobj(name, verts, faces, mat, smooth=True, subsurf=0, nofs=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me)
    (NOFS if nofs else S.collection).objects.link(ob)
    if mat: me.materials.append(mat)
    if not nofs and len(faces) > 3:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if subsurf:
        md = ob.modifiers.new('ss', 'SUBSURF'); md.levels = subsurf; md.render_levels = subsurf
    return ob

def loft(name, rings, mat, cap_start=False, cap_end=False, subsurf=1, nofs=False):
    n = len(rings[0]); V = []; Fc = []
    for r in rings: V += r
    for i in range(len(rings) - 1):
        for j in range(n):
            a = i * n + j; b = i * n + (j + 1) % n; Fc.append((a, b, b + n, a + n))
    if cap_start:
        c = len(V); V.append(sum(rings[0], Vector()) / n)
        for j in range(n): Fc.append((c, (j + 1) % n, j))
    if cap_end:
        c = len(V); k = (len(rings) - 1) * n; V.append(sum(rings[-1], Vector()) / n)
        for j in range(n): Fc.append((c, k + j, k + (j + 1) % n))
    return mkobj(name, V, Fc, mat, subsurf=subsurf, nofs=nofs)

def frame(t, up=Z):
    t = t.normalized(); u = t.cross(up)
    if u.length < 1e-3: u = t.cross(Vector((0, 1, 0)))
    u.normalize(); v = u.cross(t).normalized(); return u, v

def ring_at(c, t, r1, r2, n=20, up=Z):
    u, v = frame(t, up)
    return [c + math.cos(2 * math.pi * j / n) * u * r1 + math.sin(2 * math.pi * j / n) * v * r2 for j in range(n)]

def tube(name, path, radii, mat, n=16, flat_=1.0, up=Z, caps=(True, True), subsurf=1, nofs=False):
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        rings.append(ring_at(p, t, radii[i], radii[i] * flat_, n, up))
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
    V = []; Fc = []; n = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        s = side_fn(p, t, i / (n - 1)); w = width(i / (n - 1)) if callable(width) else width
        nrm = t.cross(s).normalized() * thick
        V += [p - s * w / 2 - nrm, p + s * w / 2 - nrm, p + s * w / 2 + nrm, p - s * w / 2 + nrm]
    for i in range(n - 1):
        a = 4 * i
        for j in range(4): Fc.append((a + j, a + (j + 1) % 4, a + 4 + (j + 1) % 4, a + 4 + j))
    Fc.append((0, 1, 2, 3)); k = 4 * (n - 1); Fc.append((k + 3, k + 2, k + 1, k))
    return mkobj(name, V, Fc, mat, subsurf=subsurf, nofs=nofs)

def ellipsoid(name, c, Rm, rx, ry, rz, mat, seg=24, rings=14, nofs=False):
    V = []; Fc = []
    for i in range(rings + 1):
        ph = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            V.append(c + Rm @ Vector((math.sin(ph) * math.cos(th) * rx, math.sin(ph) * math.sin(th) * ry, math.cos(ph) * rz)))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg; Fc.append((a, a + seg, b + seg, b))
    return mkobj(name, V, Fc, mat, nofs=nofs)

def basis(x, y, z):  # 列向量矩阵
    return Matrix((x, y, z)).transposed()

# ======================= 骨架 FK =======================
def R(axis, deg): return Matrix.Rotation(D(deg), 3, axis)
LEN = dict(up=0.27, fo=0.24, th=0.43, sh=0.42)
WS = C['ws']

def fk(P):
    J = {}; root = Vector((0, P.get('px', 0), P.get('pz', 0.95)))
    Mb = R('Z', P.get('yaw', 0)) @ R('X', P.get('lean', 0)) @ R('Y', P.get('tilt', 0))
    Mc = Mb @ R('Z', P.get('twist', 0)) @ R('X', P.get('chest', 0)) @ R('Y', P.get('ctilt', 0))
    J['Mb'], J['Mc'] = Mb, Mc; J['pelvis'] = root
    J['neck'] = root + Mc @ Vector((0, 0.0, 0.46))
    hy, hp, hr = P.get('head', (0, 0, 0))
    Mh = Mc @ R('Z', hy) @ R('X', hp) @ R('Y', hr); J['Mh'] = Mh
    J['head'] = J['neck'] + Mh @ Vector((0, -0.005, 0.165 * C['hsc']))
    for s, sg in (('L', 1), ('R', -1)):
        sh = root + Mc @ Vector((sg * 0.155 * WS, 0.01, 0.405)); J['sh' + s] = sh
        if ('ik' + s) in P:      # 两骨 IK：目标=腕(相对骨盆,世界轴)，pole=肘朝向，palm=掌心朝向
            tgt = root + Vector(P['ik' + s]); pole = Vector(P.get('pole' + s, (sg * 1.0, 0.5, -0.6)))
            d = tgt - sh; dist = min(max(d.length, 0.08), LEN['up'] + LEN['fo'] - 1e-3); dn = d.normalized()
            a_ = (LEN['up'] ** 2 + dist ** 2 - LEN['fo'] ** 2) / (2 * dist); h_ = math.sqrt(max(0.0, LEN['up'] ** 2 - a_ * a_))
            pp = pole - dn * pole.dot(dn); pp = pp.normalized() if pp.length > 1e-4 else Vector((sg, 0, 0))
            el_p = sh + dn * a_ + pp * h_; wr = sh + dn * dist
            A = (wr - el_p).normalized(); pv = Vector(P.get('palm' + s, (-sg, 0, 0)))
            Pn = pv - A * pv.dot(A); Pn = Pn.normalized() if Pn.length > 1e-4 else frame(A)[0]
        else:
            fl, ab, el, tw = P.get('arm' + s, (8, 14, 25, 20))
            Mu = Mc @ R('X', -fl) @ R('Y', -sg * ab) @ R('Z', sg * tw)
            el_p = sh + Mu @ Vector((0, 0, -LEN['up'])); Mf = Mu @ R('X', -el)
            wr = el_p + Mf @ Vector((0, 0, -LEN['fo']))
            Mh_ = Mf @ R('Z', sg * P.get('htw' + s, 0))
            A = Mh_ @ Vector((0, 0, -1)); Pn = Mh_ @ Vector((-sg, 0, 0))
        J['el' + s], J['wr' + s], J['A' + s], J['Pn' + s] = el_p, wr, A, Pn
        hf, ha, kn = P.get('leg' + s, (0, 3, 0))[:3]
        hip = root + Mb @ Vector((sg * 0.085 * (1 + (WS - 1) * 0.6), 0, -0.04))
        Ml = Mb @ R('X', -hf) @ R('Y', -sg * ha)
        kp = hip + Ml @ Vector((0, 0, -LEN['th'])); Mk = Ml @ R('X', kn)
        an = kp + Mk @ Vector((0, 0, -LEN['sh']))
        if ('knee' + s) in P:
            kp = root + Vector(P['knee' + s]); an = root + Vector(P['ank' + s])
        J['hip' + s], J['kn' + s], J['an' + s], J['Mk' + s] = hip, kp, an, Mk
        # 脚：默认平放朝身体前方；foot=脚掌相对小腿的角度(度)，'flat' 时取平地
        fwd = Ml @ Vector((0, -1, 0)); fwd.z = 0
        if fwd.length < 1e-3: fwd = Mb @ Vector((0, -1, 0)); fwd.z = 0
        fwd.normalize()
        pitch = P.get('foot' + s, 0)   # 正=脚尖上翘（脚跟着地），负=踮脚（脚尖着地）
        fd = (fwd * math.cos(D(pitch)) + Z * math.sin(D(pitch)))
        if P.get('footdir' + s) is not None: fd = Vector(P['footdir' + s])
        J['fd' + s] = fd.normalized()
        J['toe' + s] = an + J['fd' + s] * 0.12 + Vector((0, 0, -0.035))
    return J

def ground_fix(P, ground=0.0):
    """站立/行走：把最低的脚落到地面"""
    J = fk(P)
    lo = min(min(J['an' + s].z - 0.055, J['toe' + s].z - 0.015) for s in 'LR')
    P = dict(P); P['pz'] = P.get('pz', 0.95) + (ground - lo) + P.get('lift', 0); return P

# ======================= 身体 =======================
def torso(J):
    Mb, Mc, p = J['Mb'], J['Mc'], J['pelvis']
    male = C['sex'] == 'm'
    prof = [(-0.06, 0.150, 0.110, 0.0), (0.02, 0.128, 0.092, 0.0), (0.10, 0.118, 0.085, 0.0), (0.18, 0.128, 0.090, -0.008),
            (0.25, 0.142, 0.100, -0.016), (0.31, 0.150, 0.098, -0.012), (0.36, 0.160, 0.090, -0.004), (0.40, 0.160, 0.080, 0),
            (0.43, 0.120, 0.065, 0), (0.455, 0.055, 0.048, 0)]
    if male:
        prof = [(h, rx * (1.08 if h < 0.2 else 1.0), ry * (1.04 if h < 0.2 else 0.98), dy * 0.3) for h, rx, ry, dy in prof]
    prof = [(h, rx * (1 + (WS - 1) * min(1, max(0.35, (h + 0.06) / 0.4))), ry * (1 + (WS - 1) * 0.5), dy) for h, rx, ry, dy in prof]
    rings = []
    for h, rx, ry, dy in prof:
        w = min(1, max(0, (h - 0.05) / 0.25)); M = (Mb if w < 0.5 else Mc)
        c = p + M @ Vector((0, dy, h))
        rings.append([c + M @ Vector((math.cos(2 * math.pi * j / 24) * rx, math.sin(2 * math.pi * j / 24) * ry, 0)) for j in range(24)])
    loft('torso', rings, M_ROBE(), cap_end=True)
    band = []
    for h, k in ((0.015, 1.06), (0.05, 1.07), (0.085, 1.07), (0.12, 1.06)):
        i0 = 1; a, b = prof[1], prof[2]; t = (h - a[0]) / (b[0] - a[0])
        rx = a[1] + (b[1] - a[1]) * t; ry = a[2] + (b[2] - a[2]) * t
        c = p + Mb @ Vector((0, 0, h)); band.append([c + Mb @ Vector((math.cos(2 * math.pi * j / 24) * rx * k, math.sin(2 * math.pi * j / 24) * ry * k, 0)) for j in range(24)])
    loft('sash', band, M_SASH(), subsurf=1)
    def surf(x, h, off):
        for i in range(len(prof) - 1):
            if prof[i][0] <= h <= prof[i + 1][0]:
                a, b = prof[i], prof[i + 1]; t = (h - a[0]) / (b[0] - a[0]); break
        else:
            a = b = prof[-2]; t = 0
        rx = a[1] + (b[1] - a[1]) * t; ry = a[2] + (b[2] - a[2]) * t; dy = a[3] + (b[3] - a[3]) * t
        xx = max(-0.98, min(0.98, x / rx)); y = -math.sqrt(1 - xx * xx) * ry + dy - off
        return p + (Mb if h < 0.17 else Mc) @ Vector((x, y, h))
    for nm, sg, off in (('collar_in', -1, 0.004), ('collar_out', 1, 0.008)):
        pts = []
        for i in range(13):
            t = i / 12; h = 0.445 - t * 0.33; x = sg * (0.05 * (1 - t) ** 1.3) - sg * 0.075 * t
            pts.append(surf(x, h, off))
        nk = J['neck']; back = [nk + Mc @ Vector((sg * 0.055, 0.03, -0.02)), nk + Mc @ Vector((sg * 0.06, -0.005, -0.012))]
        ribbon(nm, catmull(back + pts, 3), 0.034 if nm == 'collar_out' else 0.028,
               M_TRIM() if nm == 'collar_out' else toon('wl', '#ffffff', '#d4dbef'),
               lambda q, t, u: (Mc @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.003)
    if C['outfit'] == 'robe':
        for sg in (-1, 1):
            a = p + Mb @ Vector((sg * 0.03, -0.105, 0.05)); pts = [a, a + Mb @ Vector((sg * 0.012, -0.03, -0.15)), a + Mb @ Vector((sg * 0.02, -0.04, -0.38))]
            for q in pts: q.z = max(q.z, 0.03 + (pts.index(q) == 1) * 0.01)
            if p.z < 0.7: pts = [pts[0], pts[0].lerp(pts[1], 0.5), pts[1] + Mb @ Vector((0, -0.06, 0))]
            ribbon('tassel%d' % sg, catmull(pts, 5), 0.022, M_SASH(), lambda q, t, u: (Mb @ Vector((1, 0, 0))), thick=0.002)
        if C.get('gem'):
            if p.z > 0.7: ellipsoid('jade', p + Mb @ Vector((0.0, -0.13, -0.16)), Mb, 0.022, 0.008, 0.026, toon('jade', '#cfe8e4', '#86b4b0', '#ffffff'))
    if C.get('cape'):    # 兽皮披肩
        rings = []
        for k, (h, sc) in enumerate(((0.47, 0.55), (0.42, 1.12), (0.33, 1.2), (0.22, 1.22))):
            c = p + Mc @ Vector((0, 0.005, h)); rr = []
            for j in range(32):
                th = 2 * math.pi * j / 32; jag = (0.035 * (j % 2)) if k == 3 else 0
                rr.append(c + Mc @ Vector((math.cos(th) * 0.165 * WS * sc, math.sin(th) * 0.11 * sc, -jag)))
            rings.append(rr)
        loft('cape', rings, toon('cape', C['cape'][0], C['cape'][1], lining=C['cape']), subsurf=1)

def skirt(J, P):
    pel = J['pelvis']; Mb = J['Mb']; wz = pel.z + 0.06
    tunic = C['outfit'] == 'tunic'
    samp = []; low = pel.z < 0.7
    segs = (('hip', 'kn'),) if tunic else ((('hip', 'kn'), ('kn', 'an'), ('an', 'toe')) if low else (('hip', 'kn'), ('kn', 'an')))
    for s in 'LR':
        for a, b in segs:
            for k in range(9): samp.append(J[a + s].lerp(J[b + s], k / 8))
    for j in range(16):
        th = 2 * math.pi * j / 16; samp.append(pel + Mb @ Vector((math.cos(th) * 0.13 * WS, math.sin(th) * 0.095, 0.0)))
    if tunic:
        zb = max(0.02, min(J['knL'].z, J['knR'].z) + 0.06)
    else:
        floor = min(J['anL'].z, J['anR'].z)
        zb = 0.004 if low else max(0.012, floor - 0.04)
        if C['float']: zb = max(zb, pel.z - 0.85)
    NZ = 18; rings = []; prev = None; ex_prev = (0, 0)
    fwd = Mb @ Vector((0, -1, 0)); fwd.z = 0; fwd.normalize(); side = Vector((-fwd.y, fwd.x, 0))
    wind = P.get('wind', Vector((0, 0, 0)))
    for i in range(NZ + 1):
        t = i / NZ; z = wz + (zb - wz) * (t ** 0.9)
        pts = []
        for q in samp:     # 布从上往下垂：低于本环的采样点按「腰→该点」的帐篷线收拢
            if q.z >= z - 0.03: pts.append(q)
            else:
                f = max(0.0, min(1.0, (wz - z) / max(1e-3, wz - q.z)))
                pts.append(Vector((pel.x + (q.x - pel.x) * f, pel.y + (q.y - pel.y) * f, z)))
        xs = [q.dot(side) for q in pts]; ys = [q.dot(fwd) for q in pts]
        cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
        m = 0.05 + (0.06 if tunic else 0.10) * t ** 1.2 + (0.07 * max(0, (0.12 - z) / 0.12) ** 2 if pel.z < 0.7 else 0)
        ex = (max(xs) - min(xs)) / 2 + m; ey = (max(ys) - min(ys)) / 2 + m * 0.85
        ex = max(ex, ex_prev[0] * 0.995); ey = max(ey, ex_prev[1] * 0.99); ex_prev = (ex, ey)
        if prev: cx = prev[0] * 0.25 + cx * 0.75; cy = prev[1] * 0.25 + cy * 0.75
        prev = (cx, cy); rr = []
        off = wind * (0.12 * t ** 1.5)
        for j in range(40):
            th = 2 * math.pi * j / 40
            pl = 1 + 0.035 * t * math.sin(7 * th + 1.3) + 0.02 * t * math.sin(13 * th)
            zz = z
            if C['float'] and i == NZ: zz = z + 0.05 * (j % 2)
            rr.append(side * (cx + math.cos(th) * ex * pl) + fwd * (cy + math.sin(th) * ey * pl) + Vector((0, 0, zz)) + off)
        rings.append(rr)
    loft('skirt', rings, M_ROBE(), subsurf=1)
    ctr = sum(rings[-1], Vector()) / 40
    edge = [[q + (q - ctr).normalized() * 0.004 for q in rings[-1]]]
    top = [[r.lerp(q, 0.75) + (r - ctr).normalized() * 0.004 for r, q in zip(rings[-1], rings[-2])]]
    loft('hem', top + edge, M_TRIM(), subsurf=1)
    if tunic:   # 裤腿
        pc = C['pants']
        for s in 'LR':
            tube('pant' + s, [J['hip' + s].lerp(J['kn' + s], 0.3), J['kn' + s], J['an' + s] + Vector((0, 0, -0.025))], [0.07 * WS ** 0.5, 0.058, 0.05],
                 toon('pants', pc[0], pc[1]), n=14)
    if C['float'] or low: return
    for s in 'LR':   # 鞋
        a, fd = J['an' + s], J['fd' + s]
        yv = -fd; xv = yv.cross(Z).normalized(); zv = xv.cross(yv).normalized()
        sc = 1.15 if C['sex'] == 'm' else 1.0
        ellipsoid('shoe' + s, a + fd * 0.055 + zv * -0.028 + Vector((0, 0, -0.008)), basis(xv, yv, zv), 0.032 * sc, 0.076 * sc, 0.026, M_SHOE())
        ellipsoid('shoet' + s, a + fd * 0.12 + zv * -0.018, basis(xv, yv, zv), 0.016 * sc, 0.02 * sc, 0.016, M_SHOE())

def arm(J, s, P):
    sh, el, wr = J['sh' + s], J['el' + s], J['wr' + s]
    sg = 1 if s == 'L' else -1
    g = (Vector((0, 0, -1)) + P.get('wind', Vector((0, 0, 0))) * 0.9).normalized()
    path = catmull([sh + J['Mc'] @ Vector((-sg * 0.03, 0, 0.0)), sh, sh.lerp(el, 0.5), el, el.lerp(wr, 0.5), wr], 3)
    n = len(path); rings = []
    wide = C['sleeve'] == 'wide'
    drape = P.get('drape', 0.20) if wide else 0.0
    for i, c in enumerate(path):
        t = i / (n - 1)
        tg = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        gp = g - tg * g.dot(tg); m = gp.length
        gd = gp.normalized() if m > 1e-3 else Vector((0, 0, 0))
        r = (0.05 + 0.035 * t) if wide else (0.048 - 0.012 * t) * (1 + (WS - 1) * 0.6)
        bag = drape * (max(0, (t - 0.25) / 0.75) ** 1.4) * m
        bell = drape * 0.36 * (1 - m) * t ** 1.6
        u, v = frame(tg); rr = []
        for j in range(24):
            th = 2 * math.pi * j / 24; d = math.cos(th) * u + math.sin(th) * v
            w = max(0.0, d.dot(gd)) ** 1.3
            rr.append(c + d * (r + bell) + gd * bag * w + g * bag * w * 0.35)
        rings.append(rr)
    loft('sleeve' + s, rings, M_ROBE(), subsurf=1)
    cuff = [rings[-1], [q + (q - sum(rings[-1], Vector()) / 24).normalized() * 0.006 + (wr - path[-2]).normalized() * 0.012 for q in rings[-1]]]
    loft('cuff' + s, cuff, M_TRIM(), subsurf=1)
    tube('fore' + s, [el.lerp(wr, 0.4), wr], [0.026, 0.022], M_SKIN(), n=12, subsurf=1)
    hand(J, s, P.get('hand' + s, 'relax'))

# 手型：每指(根,中,末)屈曲度；spread 指间张角；thumb 拇指屈曲 0..1
HANDS = {
 'relax': dict(c=[(18, 25, 15), (24, 30, 18), (30, 35, 20), (36, 40, 22)], spread=3, thumb=0.35),
 'open':  dict(c=[(4, 4, 2), (4, 4, 2), (5, 5, 3), (6, 6, 3)], spread=7, thumb=0.1),
 'cast':  dict(c=[(-8, 2, 0), (-6, 2, 0), (-4, 3, 0), (0, 5, 2)], spread=13, thumb=0.0),
 'point': dict(c=[(0, 2, 0), (80, 95, 55), (85, 95, 55), (88, 95, 55)], spread=2, thumb=0.8),
 'sword': dict(c=[(0, 0, 0), (0, 0, 0), (85, 95, 55), (88, 95, 55)], spread=1, thumb=0.9),
 'fist':  dict(c=[(85, 100, 60), (88, 100, 60), (90, 100, 60), (92, 100, 60)], spread=0, thumb=1.0),
 'hold':  dict(c=[(45, 45, 25), (48, 48, 25), (50, 50, 25), (52, 52, 25)], spread=2, thumb=0.6),
 'pinch': dict(c=[(30, 35, 20), (35, 40, 20), (70, 80, 50), (75, 85, 50)], spread=1, thumb=0.75),
 'claw':  dict(c=[(20, 50, 40), (20, 50, 40), (22, 52, 40), (25, 55, 40)], spread=12, thumb=0.3),
}
def hand(J, s, kind):
    sg = 1 if s == 'L' else -1
    hk = HANDS[kind]
    wr = J['wr' + s]; A = J['A' + s]; Pn = J['Pn' + s]; Sp = (-sg * A.cross(Pn)).normalized()
    hs = 1.1 if C['sex'] == 'm' else 1.0
    hs *= 1.15 if C.get('horns') else 1.0
    M = M_SKIN()
    palm_c = wr + A * 0.042 * hs
    ellipsoid('palm' + s, palm_c, basis(Sp, Pn, A), 0.034 * hs, 0.0135 * hs, 0.044 * hs, M, seg=20, rings=12)
    LEN_F = [(0.026, 0.017, 0.014), (0.029, 0.019, 0.015), (0.027, 0.018, 0.014), (0.021, 0.014, 0.012)]
    RAD = [0.0082, 0.0085, 0.008, 0.007]
    J['tip' + s] = []
    for k in range(4):
        base = wr + A * 0.078 * hs + Sp * (0.0235 - k * 0.0158) * hs + Pn * 0.002
        ang = (1.5 - k) * hk['spread']
        d = Matrix.Rotation(D(ang), 3, Pn) @ A
        B = d.cross(Pn).normalized()
        pts = [base - d * 0.012]; p = base
        for j in range(3):
            d = Matrix.Rotation(D(hk['c'][k][j]), 3, B) @ d
            p = p + d * LEN_F[k][j] * hs; pts.append(p)
        rr = [RAD[k] * hs, RAD[k] * hs, RAD[k] * 0.92 * hs, RAD[k] * 0.82 * hs]
        tube('fing%s%d' % (s, k), pts, rr, M, n=8, subsurf=1)
        J['tip' + s].append(p)
    tb = 0.6 * hk['thumb']
    b0 = wr + A * 0.022 * hs + Sp * 0.028 * hs + Pn * 0.006 * hs
    d1 = (A * 0.8 + Sp * (0.38 - tb * 0.3) + Pn * (0.3 + tb * 0.5)).normalized()
    p1 = b0 + d1 * 0.03 * hs
    d2 = (d1 + (Pn * 0.6 - Sp * 0.8) * tb).normalized()
    p2 = p1 + d2 * 0.026 * hs
    tube('thumb' + s, [b0 - d1 * 0.01, b0, p1, p2], [0.0095 * hs, 0.0098 * hs, 0.0088 * hs, 0.0075 * hs], M, n=8, subsurf=1)
    J['palm' + s] = palm_c + Pn * 0.03 * hs + A * 0.015; J['A' + s] = A; J['Pn' + s] = Pn; J['thumb' + s] = p2

# ======================= 头 =======================
HA, HB, HC = 0.092, 0.100, 0.120
_HV = None
def head_verts():
    global _HV
    if _HV: return _HV
    V = []; Fc = []; seg = 80; rings = 56
    jaw = 0.40 if C['sex'] == 'f' else 0.30
    for i in range(rings + 1):
        ph = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            x = math.sin(ph) * math.cos(th) * HA; y = math.sin(ph) * math.sin(th) * HB; z = math.cos(ph) * HC
            if z < 0:
                t = min(1, -z / HC); x *= 1 - jaw * t ** 1.5
                if y < 0: y *= 1 - 0.18 * t ** 2
                z *= 1 + 0.16 * t
                y += 0.012 * t * (1 if y > 0 else 0)
            if y > 0: y *= 1.04
            if y < 0:   # 鼻梁/鼻尖凸起（侧面/3/4 有鼻线）
                if -0.058 < z < -0.004:
                    hz = (z + 0.004) / -0.042 if z > -0.046 else max(0, 1 - (-0.046 - z) / 0.012)
                    y -= 0.0105 * hz * math.exp(-(x / 0.0095) ** 2)
            V.append(Vector((x, y, z)))
    for i in range(rings):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg; Fc.append((a, a + seg, b + seg, b))
    _HV = (V, Fc); return _HV

EXPR = {
 'calm':  dict(open=1.0, brow=0, mouth='line'),
 'smile': dict(open=0.9, brow=0.004, mouth='smile', blush=1, lid=0.25),
 'happy': dict(open=0, happy=1, brow=0.004, mouth='smile', blush=1),
 'angry': dict(open=0.72, brow=-1, mouth='frown', look=(0, -0.002)),
 'shock': dict(open=1.15, brow=0.012, mouth='o', small_iris=1),
 'sad':   dict(open=0.8, brow='sad', mouth='sad', look=(0, -0.004), lid=0.2),
 'sneer': dict(open=0.62, brow=-0.5, mouth='sneer', look=(0.004, 0)),
 'wail':  dict(open=0, squeeze=1, brow='sad', mouth='wail'),
 'laugh': dict(open=0, happy=1, brow=0.006, mouth='a', blush=1),
 'roar':  dict(open=1.0, brow=-1, mouth='roar', small_iris=1),
}
def head(J, expr, eyes='o', mouth=None, cam_yaw=0):
    Mh, hc = J['Mh'], J['head']; hsc = C['hsc']
    V, Fc = head_verts(); bvh = BVHTree.FromPolygons(V, Fc)
    W = lambda v: hc + Mh @ (v * hsc)
    hmat = M_SKIN()
    mkobj('head', [W(v) for v in V], Fc, hmat)
    tube('neck', [J['neck'] + J['Mc'] @ Vector((0, 0.005, -0.02)), hc + Mh @ Vector((0, 0.01, -0.07 * hsc))],
         [0.034 * (1.25 if C['sex'] == 'm' else 1) * WS ** 0.5, 0.032 * (1.2 if C['sex'] == 'm' else 1)], M_SKIN(), n=14)
    def proj(x, z, off):
        hit = bvh.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        if hit[0] is None: return None
        return W(hit[0] + hit[1] * off)
    def decal(name, pts2, off, color):
        c = sum(pts2, Vector((0, 0))) / len(pts2)
        V3 = [proj(p.x, p.y, off) for p in pts2]; cc = proj(c.x, c.y, off)
        if None in V3 or cc is None: return
        V3.append(cc); n = len(pts2)
        return mkobj(name, V3, [(n, j, (j + 1) % n) for j in range(n)], flat('f' + color, color), smooth=False, nofs=True)
    def ell(cx, cz, rx, rz, n=28, clip=None, clipb=None):
        out = []
        for j in range(n):
            th = 2 * math.pi * j / n; z = cz + math.sin(th) * rz
            if clip is not None: z = min(z, clip)
            if clipb is not None: z = max(z, clipb)
            out.append(Vector((cx + math.cos(th) * rx, z)))
        return out
    def stroke(name, pts2, w0, w1, off, color, taper=0.35):
        P2 = [Vector(p) for p in pts2]; n = len(P2); L_ = []; R_ = []
        for i, p in enumerate(P2):
            t = (P2[min(i + 1, n - 1)] - P2[max(i - 1, 0)]).normalized(); nrm = Vector((-t.y, t.x))
            u = i / (n - 1); w = (w0 + (w1 - w0) * u) * (math.sin(math.pi * min(1, max(0.0, u))) ** taper if n > 2 else 1)
            L_.append(p + nrm * w / 2); R_.append(p - nrm * w / 2)
        ring = L_ + R_[::-1]; V3 = [proj(q.x, q.y, off) for q in ring]
        if None in V3: return
        mkobj(name, V3, [(i, i + 1, 2 * n - 2 - i, 2 * n - 1 - i) for i in range(n - 1)], flat('f' + color, color), smooth=False, nofs=True)
    E = dict(EXPR[expr])
    if eyes == 'c': E['open'] = 0; E.pop('happy', None)
    elif eyes == 'h': E['open'] = min(E['open'], 0.45) if E['open'] > 0 else 0.4; E.pop('happy', None)
    if mouth: E['mouth'] = mouth
    et = C['eyes']; lash = C['hairc'][1] if et != 'old' else '#6a6a72'; brow_c = C['hairc'][0] if et != 'old' else '#d8d8e0'
    if C['hood']: brow_c = lash = '#141018'
    ey = {'f': (0.024, 0.024, 1.0), 'm': (0.024, 0.017, 0.82), 'cold': (0.025, 0.014, 0.8), 'old': (0.022, 0.011, 0.78),
          'beast': (0.022, 0.016, 0.9), 'glow': (0.022, 0.012, 1.0)}[et]
    for sg in (1, -1):
        ex, ez = sg * 0.037, -0.012; rx = ey[0]; rh = ey[1]
        op = E['open']; top = ez + rh * min(op, 1.0) * (0.85 if op < 1 else 1) - rh * E.get('lid', 0)
        if et == 'glow' and op > 0.05:
            decal('glow%d' % sg, ell(ex, ez, rx, rh * 0.9), 0.0015, C['glow'])
            decal('glowc%d' % sg, ell(ex, ez, rx * 0.45, rh * 0.45), 0.003, '#ffffff')
        elif op > 0.05:
            decal('eyew%d' % sg, ell(ex, ez, rx, rh * max(op, 1.0), clip=top), 0.0015, '#ffffff' if et != 'beast' else '#f0e8a0')
            ir = 0.0145 * ey[2] * (0.8 if E.get('small_iris') else 1); lx, lz = E.get('look', (0, 0))
            ir_z = ir * (1.38 if et == 'f' else 1.1)
            decal('iris%d' % sg, ell(ex + lx - sg * 0.002, ez + lz - 0.001, ir, ir_z, clip=top), 0.0025, C['iris'])
            decal('irisd%d' % sg, ell(ex + lx - sg * 0.002, ez + lz + ir_z * 0.4, ir * 0.85, ir_z * 0.5, clip=top), 0.0030, C['iris2'])
            if et == 'beast':
                decal('pup%d' % sg, ell(ex + lx - sg * 0.002, ez + lz, ir * 0.18, ir_z * 0.8, clip=top), 0.0035, '#141a10')
            else:
                decal('pup%d' % sg, ell(ex + lx - sg * 0.002, ez + lz, ir * 0.42, ir_z * 0.45, clip=top), 0.0035, '#141a30')
            if et in ('f', 'm'):
                decal('hl%d' % sg, ell(ex - sg * 0.002 - 0.006, min(ez + 0.009, top - 0.006), 0.0048 * ey[2], 0.0055 * ey[2]), 0.0045, '#ffffff')
                decal('hl2%d' % sg, ell(ex - sg * 0.002 + 0.006, ez - 0.012 * ey[2], 0.0022, 0.0022), 0.0045, '#e8f0ff')
            arc = []
            for k in range(11):
                u = k / 10; a = math.pi * (1 - u) if sg > 0 else math.pi * u
                arc.append((ex + math.cos(a) * rx * 1.08, min(ez + math.sin(a) * rh * 1.02, top + 0.0012)))
            if et == 'f':
                ox, oz = arc[-1]; arc.append((ox + sg * 0.007, oz + 0.004))
            stroke('lash%d' % sg, arc, 0.0045 if et == 'f' else 0.0034, 0.0055 if et == 'f' else 0.0034, 0.005, lash)
            if et == 'f':
                stroke('lowl%d' % sg, [(ex + sg * 0.004, ez - 0.0225), (ex + sg * 0.016, ez - 0.019), (ex + sg * 0.024, ez - 0.012)], 0.0016, 0.002, 0.004, lash)
        else:
            if E.get('happy'):
                arc = [(ex - 0.022 + 0.044 * k / 10, ez - 0.004 + 0.011 * math.sin(math.pi * k / 10)) for k in range(11)]
            elif E.get('squeeze'):
                arc = [(ex - sg * 0.02, ez + 0.006), (ex + sg * 0.012, ez - 0.002), (ex - sg * 0.02, ez - 0.01)]
            else:
                arc = [(ex - 0.023 + 0.046 * k / 10, ez - 0.004 - 0.005 * math.sin(math.pi * k / 10)) for k in range(11)]
            if sg < 0 and not E.get('squeeze'): arc = arc[::-1]
            stroke('lashc%d' % sg, arc, 0.004, 0.005, 0.005, lash, taper=0.25)
        b = E['brow']
        if b == 'sad':
            br = [(sg * 0.016, 0.040), (sg * 0.035, 0.036), (sg * 0.056, 0.027)]
        elif isinstance(b, (int, float)) and b < 0:
            k = -b; br = [(sg * 0.016, 0.030 - 0.008 * k), (sg * 0.035, 0.033 - 0.003 * k), (sg * 0.058, 0.036)]
        else:
            br = [(sg * 0.017, 0.030 + b), (sg * 0.036, 0.037 + b), (sg * 0.057, 0.034 + b * 0.6)]
        bw = 0.0042 if C['sex'] == 'f' else 0.0062
        if et == 'old':
            br = [br[0], br[1], br[2], (sg * 0.068, 0.020), (sg * 0.072, 0.008)]; bw = 0.0075
        stroke('brow%d' % sg, br, bw, bw * 0.6, 0.004, brow_c)
        if E.get('blush') and C.get('blush'):
            decal('blush%d' % sg, ell(sg * 0.046, -0.040, 0.014, 0.006), 0.0015, C['blush'])
    # 鼻：正面一点，3/4 远侧加鼻梁线
    nose_c = C['skin'][1]
    stroke('nose', [(0.002, -0.040), (0.0045, -0.046)], 0.0022, 0.0018, 0.003, nose_c)
    s_y = math.sin(D(cam_yaw)); c_y = math.cos(D(cam_yaw))
    if abs(s_y) > 0.25 and c_y > -0.2:
        fs = 1 if s_y < 0 else -1
        stroke('nosebr', [(fs * 0.0065, -0.018), (fs * 0.0068, -0.032), (fs * 0.0050, -0.044), (fs * 0.0010, -0.0485)], 0.0018, 0.0022, 0.0035,
               '#c89a8a' if C['skin'][0] != '#6a6480' else '#2a2438', taper=0.5)
    if C.get('mark'):
        decal('mark', [Vector((0, 0.058)), Vector((0.005, 0.050)), Vector((0, 0.040)), Vector((-0.005, 0.050))], 0.003, C['mark'])
    mz = -0.073; m = E['mouth']; lc = C['lips']
    if m == 'line':
        stroke('mouth', [(-0.010, mz + 0.001), (0, mz), (0.010, mz + 0.001)], 0.0022, 0.0022, 0.003, lc)
    elif m == 'smile':
        stroke('mouth', [(-0.014, mz + 0.005), (-0.006, mz - 0.001), (0.006, mz - 0.001), (0.014, mz + 0.005)], 0.0026, 0.0026, 0.003, lc)
    elif m == 'frown':
        stroke('mouth', [(-0.011, mz - 0.003), (0, mz + 0.0005), (0.011, mz - 0.003)], 0.0024, 0.0024, 0.003, lc)
    elif m == 'sad':
        stroke('mouth', [(-0.009, mz - 0.003), (0, mz - 0.0005), (0.009, mz - 0.003)], 0.002, 0.002, 0.003, lc)
    elif m == 'sneer':
        stroke('mouth', [(-0.011, mz - 0.001), (0, mz), (0.008, mz + 0.002), (0.014, mz + 0.007)], 0.0024, 0.0024, 0.003, lc)
    elif m in ('o', 'u'):
        decal('mouth', ell(0, mz - 0.002, 0.0075 if m == 'o' else 0.005, 0.0095 if m == 'o' else 0.006), 0.003, '#8a3a40')
    elif m in ('a', 'wail', 'roar'):
        rr = {'a': (0.012, 0.010), 'wail': (0.014, 0.014), 'roar': (0.020, 0.016)}[m]
        decal('mouth', ell(0, mz - 0.004, rr[0], rr[1], clip=mz + 0.002), 0.003, '#7a2a34')
        decal('tongue', ell(0, mz - 0.004 - rr[1] * 0.55, rr[0] * 0.6, rr[1] * 0.35), 0.0035, '#d86a70')
        if m == 'roar' and C.get('tusks'): pass
    elif m == 'e':
        decal('mouth', ell(0, mz - 0.002, 0.012, 0.005, clip=mz + 0.001), 0.003, '#7a2a34')
    elif m == 'i':
        decal('mouth', ell(0, mz - 0.001, 0.011, 0.003), 0.003, '#7a2a34')
    hair(J, bvh, W, cam_yaw)
    if C.get('beard'): beard(J, W)
    if C.get('tusks'):
        for sg in (1, -1):
            b = W(Vector((sg * 0.014, -0.085, -0.082)))
            tube('tusk%d' % sg, [b, b + Mh @ Vector((sg * 0.006, -0.008, 0.03 * hsc))], [0.0065, 0.001], toon('tusk', '#fff8e0', '#d8ccaa'), n=8)
    return W

def beard(J, W):
    Mh = J['Mh']; col = toon('beard', C['hairc'][0], C['hairc'][1], thr=0.38)
    if C['beard'] == 'long':
        for k, x in enumerate((-0.03, -0.012, 0.012, 0.03, 0.0)):
            ln = 0.30 - abs(x) * 3.5
            pts = [W(Vector((x * 0.8, -0.070, -0.095))), W(Vector((x, -0.072, -0.14))), W(Vector((x * 1.1, -0.06, -0.14 - ln * 0.5))), W(Vector((x * 0.6, -0.05, -0.14 - ln)))]
            ribbon('beard%d' % k, catmull(pts, 4), lambda u: 0.03 * (1 - u ** 1.6) + 0.002, col, lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.006)
    else:
        pts = [W(Vector((0, -0.083, -0.098))), W(Vector((0, -0.084, -0.125))), W(Vector((0, -0.07, -0.16)))]
        ribbon('beard0', catmull(pts, 4), lambda u: 0.035 * (1 - u ** 2) + 0.002, col, lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.006)
    for sg in (1, -1):   # 八字须
        pts = [W(Vector((sg * 0.004, -0.092, -0.060))), W(Vector((sg * 0.02, -0.088, -0.066))), W(Vector((sg * 0.034, -0.075, -0.086)))]
        ribbon('mus%d' % sg, catmull(pts, 4), lambda u: 0.009 * (1 - u) + 0.002, col, lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.003)

def hair(J, bvh, W, cam_yaw):
    Mh = J['Mh']; hsc = C['hsc']; HS = 1.10; MH = M_HAIR(); kind = C['hair']; wind = J.get('wind', Vector((0, 0, 0)))
    def sph(az, el, k=HS):
        d = Vector((math.sin(D(az)) * math.cos(D(el)) * HA, -math.cos(D(az)) * math.cos(D(el)) * HB, math.sin(D(el)) * HC))
        hit = bvh.ray_cast(Vector((0, 0, 0.01)) + d * 3, -d.normalized())
        base = hit[0] if hit[0] is not None else d
        return base + base.normalized() * (k - 1) * 0.1
    Minv = Mh.inverted()
    wl = Minv @ wind     # 风（头局部）
    V, Fc = head_verts()
    if kind == 'hood':
        V2 = [v * 1.22 + Vector((0, 0.012, 0.01)) for v in V]; F2 = []
        for f in Fc:
            cs = [V[i] for i in f]; cy = sum(c.y for c in cs) / 4; cz = sum(c.z for c in cs) / 4; cx = sum(abs(c.x) for c in cs) / 4
            if cy < -0.03 and cz < 0.075 and cz > -0.115 and cx < 0.085: continue
            if cz < -0.11 and cy < 0.0: continue
            F2.append(f)
        mkobj('hood', [W(v) for v in V2], F2, toon('hood', C['robe'][0], C['robe'][1], lining=('#0c0812', '#0c0812')))
        # 兜帽下垂到肩
        rings = []
        for k, (z, sc) in enumerate(((-0.06, 1.26), (-0.14, 1.5), (-0.22, 1.85), (-0.30, 2.1))):
            rings.append([W(Vector((math.cos(2 * math.pi * j / 32) * HA * sc, 0.02 + math.sin(2 * math.pi * j / 32) * HB * sc * 0.9, z))) for j in range(32)])
        rr = [[q for q in r] for r in rings]
        loft('hoodcape', rr, toon('hood', C['robe'][0], C['robe'][1]), subsurf=1)
        return
    if kind == 'bald':
        F2 = [f for f in Fc if (sum(V[i].z for i in f) / 4) < 0.035 and (sum(V[i].y for i in f) / 4) > 0.02 and (sum(V[i].z for i in f) / 4) > -0.08]
        mkobj('hcap', [W(v * 1.06 + Vector((0, 0.004, 0))) for v in V], F2, MH)
        return
    V2 = [v * 1.075 + Vector((0, 0.004, 0.006)) for v in V]; F2 = []
    for f in Fc:
        cs = [V[i] for i in f]; cy = sum(c.y for c in cs) / 4; cz = sum(c.z for c in cs) / 4; cx = sum(abs(c.x) for c in cs) / 4
        front_face = cy < -0.02 and cz < 0.055 - 0.25 * max(0, cx - 0.06)
        if front_face or cz < -0.075 or (cz < -0.03 and cy < 0.02): continue
        F2.append(f)
    mkobj('hcap', [W(v) for v in V2], F2, MH, subsurf=0)
    side_fn = lambda q, t, u: (q - W(Vector((0, 0, 0)))).normalized().cross(t).normalized()
    # 刘海
    if C['bangs'] == 'f':
        B = [(-66, -14, 0.046), (-48, 4, 0.050), (-31, 16, 0.052), (-15, 9, 0.050), (0, 20, 0.046), (14, 11, 0.050), (30, 17, 0.052), (47, 3, 0.050), (65, -16, 0.046)]
    elif C['bangs'] == 'kid':
        B = [(-60, 6, 0.05), (-40, 14, 0.052), (-20, 18, 0.052), (0, 20, 0.05), (20, 18, 0.052), (40, 14, 0.052), (60, 6, 0.05)]
    else:   # 男：中分两侧 + 鬓角
        B = [(-58, -6, 0.05), (-40, 22, 0.055), (-14, 34, 0.05), (14, 34, 0.05), (40, 22, 0.055), (58, -6, 0.05)]
    if kind == 'wild':
        B = [(-60, 8, 0.05), (-35, 24, 0.055), (-10, 30, 0.05), (12, 30, 0.05), (36, 24, 0.055), (60, 8, 0.05)]
    for k, (az, tip_el, w) in enumerate(B):
        pts = [sph(az * 0.4, 75, 1.06), sph(az * 0.75, 52, 1.12), sph(az * 0.95, 32, 1.12), sph(az * 0.97, tip_el, 1.07)]
        ribbon('bang%d' % k, [W(p) for p in catmull(pts, 4)], lambda u, w=w: w * (1 - u ** 2.2) + 0.002, MH, side_fn, thick=0.006)
    # 鬓发
    lock_len = {'f': 0.36, 'kid': 0.16, 'm': 0.20}[C['bangs']]
    for sg in (1, -1):
        pts = [sph(sg * 80, 35, 1.10), sph(sg * 88, 0, 1.12), sph(sg * 90, -40, 1.14),
               Vector((sg * 0.085, -0.03, -0.06 - lock_len * 0.4)) + wl * 0.05, Vector((sg * 0.10, -0.05, -lock_len)) + wl * 0.12]
        ribbon('lock%d' % sg, [W(p) for p in catmull(pts, 4)], lambda u: (0.032 if C['bangs'] != 'm' else 0.026) * (1 - u ** 2) + 0.003, MH,
               lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.007)
    # 背后长发：底层一整片（窄）+ 上层 7 缕错落（宽窄/长短/波相位各异，尖梢，带风）→ 分缕可读
    blen = {'waist': 0.72, 'shoulder': 0.30, 'none': 0}[C['back']]
    if blen:
        sp = catmull([Vector((0, 0.07, 0.02)), Vector((0, 0.10, -0.08)), Vector((0, 0.112, -0.22)), Vector((0, 0.115, -0.05 - blen * 0.55)),
                      Vector((0, 0.11, -0.05 - blen * 0.85))], 4)
        rings = []
        for i, c in enumerate(sp):
            u = i / (len(sp) - 1); wx = 0.078 + 0.012 * math.sin(math.pi * min(1, u * 1.6)) - 0.05 * u ** 2.5; wy = 0.03 * (1 - u) + 0.01
            rings.append([W(c + wl * (0.2 * u ** 1.6) + Vector((math.cos(2 * math.pi * j / 20) * wx, math.sin(2 * math.pi * j / 20) * wy, 0))) for j in range(20)])
        loft('backhair', rings, MH, cap_end=True, subsurf=1)
        LENS = [0.84, 0.95, 0.9, 1.0, 0.93, 0.97, 0.82]; XS = [-0.082, -0.056, -0.028, 0.0, 0.028, 0.056, 0.082]
        for k in range(7):
            ln = blen * LENS[k]; x0 = XS[k] * (1 if blen > 0.5 else 0.9); ph = k * 1.7
            depth = 0.112 + (0.010 if k % 2 else 0.004)
            pts = []
            for t in (0, 0.2, 0.45, 0.7, 0.88, 1.0):
                z = 0.0 - t * (ln + 0.03); y = depth + 0.018 * math.sin(math.pi * min(1, t * 1.8)) - 0.012 * t
                x = x0 * (1 + 0.7 * t) + 0.012 * math.sin(2.6 * t * math.pi + ph) * t
                pts.append(Vector((x, y, z)) + wl * (0.25 * t ** 1.6))
            path = [W(p) for p in catmull(pts, 3)]
            wk = (0.046 if blen > 0.5 else 0.040) * (1.15 - 0.3 * abs(XS[k]) / 0.082)
            ribbon('bh%d' % k, path, lambda u, wk=wk: wk * (1 - u ** 2.4) * (0.75 + 0.25 * math.sin(math.pi * min(1, u * 3))) + 0.0015, MH,
                   lambda q, t, u: ((Mh @ Vector((1, 0, 0))) - t * (Mh @ Vector((1, 0, 0))).dot(t)).normalized(), thick=0.006, subsurf=1)
    # 发髻/冠
    if kind == 'starbun':
        ellipsoid('bun', W(Vector((0, 0.035, 0.155))), Mh @ R('X', 20), 0.058 * hsc, 0.050 * hsc, 0.060 * hsc, MH)
        tor = [W(Vector((math.cos(2 * math.pi * i / 12) * 0.05, 0.04 + math.sin(2 * math.pi * i / 12) * 0.045, 0.11))) for i in range(13)]
        tube('bunring', tor, [0.016 * hsc] * 13, MH, n=12, caps=(False, False))
        arc = [W(Vector((math.sin(a) * 0.062, -0.012 + 0.03 * (1 - math.cos(a)), 0.165 + 0.012 * math.cos(a)))) for a in [D(x) for x in range(-70, 71, 14)]]
        tube('crownband', arc, [0.0075 * hsc] * len(arc), M_CROWN(), n=10)
        for k, (ax, sz, up) in enumerate([(0, 0.032, 0.05), (-0.04, 0.022, 0.03), (0.04, 0.022, 0.03)]):
            c = Vector((ax, -0.005 + abs(ax) * 0.4, 0.165 + up)); pts = []
            for j in range(10):
                r = sz if j % 2 == 0 else sz * 0.42; a = math.pi / 2 + j * math.pi / 5
                pts.append(c + Vector((math.cos(a) * r, 0, math.sin(a) * r)))
            Vs = [W(p + Vector((0, -0.004, 0))) for p in pts] + [W(p + Vector((0, 0.004, 0))) for p in pts] + [W(c + Vector((0, -0.008, 0))), W(c + Vector((0, 0.008, 0)))]
            Fs = [(20, j, (j + 1) % 10) for j in range(10)] + [(21, 10 + (j + 1) % 10, 10 + j) for j in range(10)] + [(j, 10 + j, 10 + (j + 1) % 10, (j + 1) % 10) for j in range(10)]
            mkobj('star%d' % k, Vs, Fs, M_CROWN(), smooth=False)
        ellipsoid('gemc', W(Vector((0, -0.012, 0.215))), Mh, 0.008 * hsc, 0.006 * hsc, 0.008 * hsc, M_GEM())
    elif kind == 'twinbun':
        for sg in (1, -1):
            c = Vector((sg * 0.068, 0.02, 0.118))
            ellipsoid('bun%d' % sg, W(c), Mh, 0.042 * hsc, 0.040 * hsc, 0.040 * hsc, MH)
            rb = C.get('ribbon', '#c8402a')
            for j, a in enumerate((-30, 40)):
                b0 = c + Vector((sg * 0.03, 0.0, -0.02)); pts = [b0, b0 + Vector((sg * 0.02, 0.01, -0.05)), b0 + Vector((sg * (0.03 + 0.01 * j), 0.02, -0.10)) + wl * 0.06]
                ribbon('rib%d%d' % (sg, j), [W(p) for p in catmull(pts, 4)], 0.014, toon('rib', rb, rb), lambda q, t, u: (Mh @ Vector((0, -1, 0))).cross(t).normalized(), thick=0.002)
    elif kind == 'pinbun':
        ellipsoid('bun', W(Vector((0, 0.05, 0.14))), Mh @ R('X', 35), 0.062 * hsc, 0.045 * hsc, 0.055 * hsc, MH)
        ellipsoid('bun2', W(Vector((0.03, 0.065, 0.10))), Mh @ R('X', 35), 0.04 * hsc, 0.035 * hsc, 0.04 * hsc, MH)
        a = W(Vector((-0.09, 0.05, 0.15))); b = W(Vector((0.11, 0.06, 0.12)))
        tube('pin', [a, b], [0.0045 * hsc, 0.0035 * hsc], M_CROWN(), n=8)
        ellipsoid('pingem', a, Mh, 0.011 * hsc, 0.011 * hsc, 0.011 * hsc, M_GEM())
        if C.get('buyao'):
            for j in range(3):
                t0 = a + Mh @ Vector((0.004 * j, 0, -0.01)); t1 = t0 + Mh @ Vector((-0.006, -0.003, -0.05 - 0.015 * j))
                tube('by%d' % j, [t0, t1], [0.0015, 0.0015], M_CROWN(), n=6, subsurf=0)
                ellipsoid('byg%d' % j, t1, Mh, 0.006, 0.006, 0.008, M_GEM())
    elif kind == 'topknot':
        ellipsoid('knot', W(Vector((0, 0.03, 0.145))), Mh, 0.034 * hsc, 0.034 * hsc, 0.038 * hsc, MH)
        if C.get('crown'):
            cr = M_CROWN(); c0 = Vector((0, 0.03, 0.16))
            Vb = []; Fb = []
            for i in range(2):
                for j in range(16):
                    th = 2 * math.pi * j / 16; rr = 0.045 if i == 0 else 0.05
                    z = c0.z - 0.03 + i * 0.07 + (0.012 * (1 if j in (4, 12) else 0) if i else 0)
                    Vb.append(W(Vector((math.cos(th) * rr, c0.y + math.sin(th) * rr * 0.8, z))))
            for j in range(16): Fb.append((j, (j + 1) % 16, 16 + (j + 1) % 16, 16 + j))
            mkobj('guan', Vb, Fb, toon('guan', C['crown'][0], C['crown'][1], lining=C['crown']), subsurf=1)
            tube('zan', [W(Vector((-0.085, 0.03, 0.15))), W(Vector((0.085, 0.03, 0.15)))], [0.004 * hsc] * 2, cr, n=8)
            if C.get('gem'): ellipsoid('gemc', W(Vector((0, -0.012, 0.165))), Mh, 0.009, 0.006, 0.009, M_GEM())
    elif kind == 'wild':
        for k in range(11):
            az = -150 + k * 30 + (8 if k % 2 else -4); el = 10 + 25 * (k % 3)
            b = sph(az, el, 1.08); d = (b.normalized() + Vector((0, 0.4, -0.3))).normalized()
            pts = [W(b), W(b + d * 0.08), W(b + d * 0.16 + Vector((0, 0, -0.04)))]
            tube('spk%d' % k, pts, [0.03 * hsc, 0.02 * hsc, 0.002], MH, n=10)
    if C.get('horns'):
        hm = toon('horn', '#e8dcc0', '#a89878', '#ffffff', thr=0.38)
        for sg in (1, -1):
            pts = [Vector((sg * 0.07, -0.01, 0.07)), Vector((sg * 0.11, 0.0, 0.12)), Vector((sg * 0.12, 0.05, 0.18)), Vector((sg * 0.10, 0.11, 0.20))]
            pth = [W(p) for p in catmull(pts, 4)]
            tube('horn%d' % sg, pth, [0.022 * hsc * (1 - 0.92 * i / (len(pth) - 1)) for i in range(len(pth))], hm, n=12)

def pibo(J, P):
    Mc = J['Mc']; pts = []; wind = P.get('wind', Vector((0, 0, 0)))
    for s, sg in (('L', 1), ('R', -1)):
        el = J['el' + s]; wr = J['wr' + s]; sh = J['sh' + s]
        hang_from = el.lerp(wr, 0.35) + Mc @ Vector((sg * 0.03, 0.03, -0.03))
        end = hang_from + Vector((0, 0, -0.58)) + Mc @ Vector((sg * 0.13, 0.08, 0)) + wind * 0.35
        end.z = max(end.z, 0.2)
        seg = [end, hang_from.lerp(end, 0.5) + Mc @ Vector((-sg * 0.015, -0.02, 0)) + wind * 0.1, hang_from,
               sh.lerp(el, 0.55) + Mc @ Vector((sg * 0.05, 0.09, 0)), J['pelvis'] + Mc @ Vector((sg * 0.13 * WS, 0.14, 0.27))]
        pts.append(seg if s == 'L' else seg[::-1])
    path = catmull(pts[0] + [J['pelvis'] + Mc @ Vector((0, 0.15, 0.17)) + wind * 0.05] + pts[1], 6)
    ctr = J['pelvis'] + Mc @ Vector((0, 0.02, 0.3))
    def side(q, t, u):
        rad = q - ctr; rad.z = 0; rad = rad.normalized() if rad.length > 1e-3 else Vector((0, 1, 0))
        fwd = Mc @ Vector((0, -1, 0)); wb = max(0.0, rad.dot(-fwd)) ** 0.7
        nrm = (rad * wb + fwd * (1 - wb)).normalized(); s = t.cross(nrm)
        return s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    ribbon('pibo', path, lambda u: 0.055 + 0.07 * (2 * abs(u - 0.5)) ** 3, M_PIBO(), side, thick=0.0018)

# ======================= 道具 / 特效 =======================
def props(J, P):
    pr = P.get('prop')
    if pr == 'piece':     # 棋子夹在食中指尖
        tips = J['tipR']; c = tips[0].lerp(tips[1], 0.5) + J['PnR'] * 0.008
        col = '#f8f8f4' if P.get('piece_c', 'w') == 'w' else '#1a1a22'
        ellipsoid('piece', c, basis(J['AR'], J['AR'].cross(J['PnR']).normalized(), J['PnR']), 0.014, 0.014, 0.0065, toon('piece' + col, col, '#9a9aa4' if col != '#1a1a22' else '#0a0a10', '#ffffff'))
    elif pr == 'plate':   # 星盘：双手捧在胸前
        c = (J['palmL'] + J['palmR']) / 2 + J['Mc'] @ Vector((0, -0.03, 0.03))
        n = (J['Mc'] @ Vector((0, -0.55, 0.85))).normalized(); u, v = frame(n)
        Mp = basis(u, v, n)
        ellipsoid('plate', c, Mp, 0.14, 0.14, 0.012, toon('plate', '#e8eefc', '#9aa8c8', '#ffffff', thr=0.35), seg=40, rings=10)
        for k, r in enumerate((0.11, 0.075, 0.04)):
            pts = [c + Mp @ Vector((math.cos(a) * r, math.sin(a) * r, 0.013)) for a in [2 * math.pi * i / 40 for i in range(41)]]
            tube('pring%d' % k, pts, [0.0022] * 41, toon('trim', C['trim'][0], C['trim'][1]), n=6, caps=(False, False), subsurf=0, nofs=True)
        for k in range(9):
            a = 2 * math.pi * k / 9 + 0.3; r = (0.095, 0.058, 0.02)[k % 3]
            ellipsoid('pst%d' % k, c + Mp @ Vector((math.cos(a) * r, math.sin(a) * r, 0.016)), Mp, 0.006, 0.006, 0.003, flat('fxs', '#ffffff'), seg=8, rings=4, nofs=True)
    elif pr == 'club':
        a = J['palmR']; d = (J['AR'] * 0.3 + J['Mc'] @ Vector((0, 0, 1))).normalized()
        tube('club', [a - d * 0.08, a + d * 0.25, a + d * 0.55], [0.022, 0.032, 0.05], toon('club', '#8a6a48', '#5a4430'), n=12)
    elif pr == 'grass':   # 风结草：两手之间一束草
        c = (J['palmL'] + J['palmR']) / 2
        for k in range(5):
            a = (k - 2) * 0.012
            tube('gr%d' % k, [c + Vector((a, 0, -0.06)), c + Vector((a * 1.5, -0.01, 0.02)), c + Vector((a * 3, -0.02, 0.10 + 0.01 * k))], [0.003, 0.0025, 0.001],
                 toon('grass', '#8ab84a', '#5a8a2a'), n=6)

def fx(J, P):
    kind = P.get('fx'); col = C['fx']
    if not kind: return
    k_amt = P.get('fxk', 1.0)
    if kind == 'cast':
        s = P.get('fxs', 'L')
        c = J['wr' + s] + J['A' + s] * 0.08 + J['Mc'] @ Vector((0, -0.10, 0.03))
        for k in range(int(1 + 4 * k_amt)):
            r = (0.05 + 0.035 * k) * k_amt
            pts = [c + J['Mc'] @ Vector((math.cos(a) * r, 0, math.sin(a) * r)) for a in [2 * math.pi * i / 40 for i in range(41)]]
            tube('ring%d' % k, pts, [0.0018] * 41, flat('fxr', col), n=6, caps=(False, False), nofs=True, subsurf=0)
        for k in range(7):
            a = 2 * math.pi * k / 7 + k_amt; r = 0.16 * k_amt
            ellipsoid('spark%d' % k, c + J['Mc'] @ Vector((math.cos(a) * r, -0.01, math.sin(a) * r)), Matrix.Identity(3), 0.008, 0.008, 0.008, flat('fxs', '#ffffff'), seg=10, rings=6, nofs=True)
        ellipsoid('orb', c, Matrix.Identity(3), 0.03 * (0.5 + k_amt), 0.03 * (0.5 + k_amt), 0.03 * (0.5 + k_amt), flat('fxo', '#ffffff'), nofs=True)
    elif kind == 'slash':   # 挥袖劈：沿腕轨迹的弧形光刃（向前鼓出）
        r = J['pelvis']; c = J['shR']; va = r + Vector(P['arcA']) - c; vb = r + Vector(P['arcB']) - c
        fwd = J['Mc'] @ Vector((0, -1, 0)); pts = []
        for i in range(25):
            t = i / 24; v = (va * (1 - t) + vb * t).normalized() * 0.6 + fwd * (0.18 + 0.22 * math.sin(math.pi * t))
            pts.append(c + v)
        ribbon('slash', pts, lambda u: 0.07 * math.sin(math.pi * u) ** 0.8 * k_amt + 0.002, flat('fxsl', col),
               lambda q, t, u: fwd.cross(t).normalized(), nofs=True, thick=0.001)

# ======================= 组装 =======================
def build(P, expr='calm', eyes='o', mouth=None, cam_yaw=0, head_only=False):
    P = dict(P)
    if C['float']: P['lift'] = P.get('lift', 0) + 0.10
    P = ground_fix(P) if not P.get('nofix') else P
    J = fk(P); J['wind'] = P.get('wind', Vector((0, 0, 0)))
    torso(J); skirt(J, P); arm(J, 'L', P); arm(J, 'R', P)
    head(J, expr, eyes, mouth, cam_yaw)
    if C['pibo'] and P.get('pibo', True): pibo(J, P)
    props(J, P); fx(J, P)
    k = C['k']
    if k != 1.0:
        Mk = Matrix.Diagonal((k, k, k, 1))
        for ob in list(S.collection.objects) + list(NOFS.objects):
            if ob.type == 'MESH': ob.data.transform(Mk)
        for key in list(J):
            if isinstance(J[key], Vector) and len(J[key]) == 3: J[key] = J[key] * k
        for s in 'LR': J['tip' + s] = [q * k for q in J['tip' + s]]
    return J, P

def clear():
    for ob in list(bpy.data.objects):
        if ob.type == 'MESH': bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0: bpy.data.meshes.remove(me)

# ======================= 姿势库 =======================
STAND = dict(armL=(8, 14, 25, 20), armR=(8, 14, 25, 20), legL=(0, 3, 0), legR=(0, 3, 0), lean=0, chest=0, twist=0, head=(0, 0, 0),
             handL='relax', handR='relax', htwL=35, htwR=35)
UP, DN, FW, BK = (0, 0, 1), (0, 0, -1), (0, -1, 0), (0, 1, 0)
POSES = {   # ik* = 腕目标(相对骨盆，世界轴：x 穿者左 / -y 前 / z 上)；palm* = 掌心朝向；pole* = 肘朝向
 'stand': {},
 'gather': dict(ikL=(0.08, -0.25, 0.20), ikR=(-0.08, -0.25, 0.24), palmL=(-1, 0, 0), palmR=(1, 0, 0), handL='open', handR='open', head=(0, 8, 0), chest=3),
 'cast':  dict(ikL=(0.26, -0.36, 0.62), palmL=FW, handL='cast', poleL=(1, 0.3, -0.5), ikR=(-0.04, -0.22, 0.38), palmR=(1, 0, 0), poleR=(-1, 0, -1),
               handR='sword', head=(8, 4, 0), twist=-8, drape=0.24, fx='cast', wind=Vector((0.0, 0.15, 0.25))),
 'point': dict(ikL=(0.48, -0.40, 0.46), palmL=DN, handL='point', ikR=(-0.14, -0.12, 0.12), palmR=(1, 0, 0.3), head=(22, -4, 0), twist=10),
 'reach': dict(ikR=(-0.14, -0.48, 0.30), palmR=UP, handR='open', poleR=(-1, 0.3, -0.8), lean=6, legL=(-6, 3, 0), legR=(-6, 3, 0), head=(0, 6, 0), chest=4),
 'kneel': dict(pz=0.32, kneeL=(0.10, -0.36, -0.27), kneeR=(-0.10, -0.36, -0.27), ankL=(0.09, 0.06, -0.285), ankR=(-0.09, 0.06, -0.285),
               footdirL=BK, footdirR=BK, lean=20, chest=8, head=(0, 18, 0), ikL=(0.12, -0.30, -0.04), ikR=(-0.12, -0.30, -0.04),
               palmL=DN, palmR=DN, handL='relax', handR='relax', nofix=True),
 'bow':   dict(ikL=(0.03, -0.36, 0.16), ikR=(-0.03, -0.37, 0.14), palmL=(-1, 0, 0), palmR=(1, 0, 0), handL='open', handR='fist',
               legL=(26, 3, 0), legR=(26, 3, 0), lean=28, head=(0, 14, 0), chest=6),
 'sit':   dict(pz=0.22, kneeL=(0.30, -0.22, -0.16), kneeR=(-0.30, -0.22, -0.16), ankL=(-0.07, -0.32, -0.18), ankR=(0.07, -0.30, -0.19),
               footdirL=(-1, -0.2, 0), footdirR=(1, -0.2, 0), ikL=(0.27, -0.24, 0.0), ikR=(-0.27, -0.24, 0.0), palmL=UP, palmR=UP,
               handL='open', handR='open', lean=2, nofix=True),
 'hold_piece': dict(ikR=(-0.08, -0.42, 0.28), palmR=DN, handR='pinch', prop='piece', ikL=(-0.02, -0.24, 0.20), palmL=DN, handL='relax',
               poleL=(1, 0, -1), head=(0, 12, 0)),
 'hold_plate': dict(ikL=(0.11, -0.28, 0.24), ikR=(-0.11, -0.28, 0.24), palmL=UP, palmR=UP, handL='hold', handR='hold', prop='plate', head=(0, 14, 0),
               poleL=(1, 0.2, -1), poleR=(-1, 0.2, -1)),
 'slash_a': dict(ikR=(0.12, -0.25, 0.72), palmR=FW, handR='sword', ikL=(0.25, -0.10, 0.20), twist=25, head=(-10, -4, 0), lean=-4),
 'slash_b': dict(ikR=(-0.62, -0.22, 0.22), palmR=DN, handR='sword', ikL=(0.30, 0.05, 0.25), twist=-30, head=(-20, 4, 0), lean=10, fx='slash',
               wind=Vector((0.6, 0.3, 0)), arcA=(0.12, -0.25, 0.72), arcB=(-0.62, -0.22, 0.22)),
 'tie':   dict(ikL=(0.035, -0.27, 0.15), ikR=(-0.035, -0.28, 0.17), palmL=(-1, 0, 0), palmR=(1, 0, 0), handL='pinch', handR='pinch',
               poleL=(1, 0, -1), poleR=(-1, 0, -1), head=(0, 24, 0), chest=8, lean=6, prop='grass'),
 'wail':  dict(pz=0.50, kneeL=(0.10, -0.08, -0.46), kneeR=(-0.10, -0.08, -0.46), ankL=(0.09, 0.33, -0.47), ankR=(-0.09, 0.33, -0.47),
               footdirL=BK, footdirR=BK, lean=-6, chest=-8, head=(0, -28, 0), ikL=(0.05, -0.14, 0.58), ikR=(-0.05, -0.14, 0.58),
               palmL=BK, palmR=BK, handL='fist', handR='fist', nofix=True),
 'squat': dict(pz=0.42, kneeL=(0.18, -0.38, 0.0), kneeR=(-0.18, -0.36, 0.0), ankL=(0.13, -0.06, -0.33), ankR=(-0.13, -0.05, -0.33),
               lean=26, ikR=(-0.10, -0.48, -0.26), palmR=DN, handR='open', ikL=(0.17, -0.36, 0.06), palmL=DN, head=(0, 22, 0), nofix=True),
 'hop':   dict(legL=(40, 4, 80), legR=(-10, 4, 30), ikL=(0.36, -0.10, 0.85), ikR=(-0.30, -0.05, 0.22), palmL=FW, palmR=(1, 0, 0),
               handL='open', handR='open', lift=0.10, head=(0, -10, 0)),
 'wave':  dict(ikR=(-0.32, -0.12, 0.80), palmR=FW, handR='open', head=(10, -6, 6)),
 'wave2': dict(ikR=(-0.44, -0.10, 0.72), palmR=FW, handR='open', head=(10, -6, 6)),
 'heart': dict(ikR=(0.03, -0.17, 0.36), palmR=BK, handR='open', poleR=(-1, 0, -1), head=(0, 12, 8)),
 'lookback': dict(twist=-30, head=(-55, 4, 0), armL=(10, 12, 30, 20), armR=(-10, 12, 20, 20), legL=(10, 3, 10), legR=(-6, 3, 0)),
 'teach': dict(ikR=(-0.25, -0.36, 0.40), palmR=UP, handR='open', ikL=(0.08, 0.18, 0.06), palmL=BK, poleL=(1, 0.5, -0.3), head=(0, -4, 0)),
 'laugh': dict(lean=-8, chest=-8, head=(0, -20, 0), ikL=(0.10, -0.17, 0.12), ikR=(-0.10, -0.17, 0.12), palmL=BK, palmR=BK, handL='fist', handR='fist'),
 'cross': dict(ikL=(-0.10, -0.19, 0.30), ikR=(0.10, -0.21, 0.27), palmL=BK, palmR=BK, poleL=(1, 0, -1), poleR=(-1, 0, -1), head=(0, -6, 0), chest=-3),
 'behind': dict(ikL=(0.03, 0.17, 0.08), ikR=(-0.03, 0.18, 0.10), palmL=BK, palmR=BK, poleL=(1, 0.6, -0.3), poleR=(-1, 0.6, -0.3), chest=-2, head=(0, -3, 0)),
 'roar':  dict(ikL=(0.55, -0.15, 0.70), ikR=(-0.55, -0.15, 0.70), palmL=FW, palmR=FW, handL='claw', handR='claw', head=(0, -16, 0), chest=-10, lean=-6,
               legL=(-8, 14, 0), legR=(8, 14, 0)),
 'strike_a': dict(ikR=(-0.30, 0.10, 0.62), palmR=(1, 0, 0), handR='fist', twist=20, prop='club'),
 'strike': dict(ikR=(-0.12, -0.55, 0.28), palmR=(1, 0, 0), handR='fist', ikL=(0.20, -0.05, 0.35), handL='fist', twist=-28, lean=14,
               legL=(24, 6, 20), legR=(-18, 6, 4), prop='club'),
 'claw':  dict(ikR=(-0.15, -0.50, 0.45), palmR=FW, handR='claw', ikL=(0.30, -0.25, 0.30), palmL=FW, handL='claw', lean=10, head=(0, 6, 0), fx='cast', fxs='R'),
}
def pose(name):
    P = dict(STAND); P.update(POSES[name]); return P

def _ikify(X, Y):
    """X 缺 IK/腿位置而 Y 有时，用 FK 算出 X 的对应量，保证插值连续"""
    need = [s for s in 'LR' if ('ik' + s) in Y and ('ik' + s) not in X]
    needl = [s for s in 'LR' if ('knee' + s) in Y and ('knee' + s) not in X]
    if not need and not needl: return X
    X = dict(X); J = fk(X); r = J['pelvis']
    for s in need:
        X['ik' + s] = tuple(J['wr' + s] - r); X['palm' + s] = tuple(J['Pn' + s])
        X['pole' + s] = tuple((J['el' + s] - (J['sh' + s] + J['wr' + s]) / 2).normalized())
    for s in needl:
        X['knee' + s] = tuple(J['kn' + s] - r); X['ank' + s] = tuple(J['an' + s] - r)
        if ('footdir' + s) not in X: X['footdir' + s] = tuple(J['fd' + s])
    return X

def lerp_pose(A, B, t):
    A = _ikify(A, B); B = _ikify(B, A)
    if 'pz' in B and 'pz' not in A: A = dict(A, pz=0.95)
    if 'pz' in A and 'pz' not in B: B = dict(B, pz=0.95)
    out = {}
    for k in set(A) | set(B):
        a, b = A.get(k, STAND.get(k)), B.get(k, STAND.get(k))
        if a is None: out[k] = b; continue
        if b is None: out[k] = a; continue
        if isinstance(a, bool) or isinstance(b, bool): out[k] = b if t >= 0.5 else a
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)): out[k] = a + (b - a) * t
        elif isinstance(a, (tuple, Vector)) and isinstance(b, (tuple, Vector)) and len(a) == len(b):
            out[k] = type(a)(x + (y - x) * t for x, y in zip(a, b)) if isinstance(a, tuple) else a.lerp(Vector(b), t)
        else: out[k] = b if t >= 0.5 else a
    for k in ('fx', 'prop'):   # 道具/特效只在后半段出现
        if k in B and t < 0.5: out.pop(k, None)
    if 'fx' in out: out['fxk'] = max(0.2, (t - 0.4) / 0.6) if B.get('fx') else out.get('fxk', 1)
    return out

def ease(t): return t * t * (3 - 2 * t)

def seq(keys, n):
    """keys: [(t, posename or dict)] → n 帧"""
    frames = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 1
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t0 <= t <= t1:
                A = pose(a) if isinstance(a, str) else a; B = pose(b) if isinstance(b, str) else b
                frames.append(lerp_pose(A, B, ease((t - t0) / (t1 - t0) if t1 > t0 else 1))); break
    return frames

def walk_cycle(n=12, run=False):
    out = []
    for i in range(n):
        ph = i / n; w = 2 * math.pi * ph
        P = dict(STAND)
        for s, off in (('L', 0), ('R', 0.5)):
            q = (ph + off) % 1; c = math.cos(2 * math.pi * q)
            if run:
                hf = 38 * c + 4; kn = 15 + 85 * max(0, math.sin(2 * math.pi * (q - 0.5))) ** 1.2 + 10 * max(0, math.sin(2 * math.pi * q))
                foot = -15 * max(0, math.sin(2 * math.pi * (q - 0.5)))
            else:
                hf = 24 * c + 2; kn = 6 + 48 * max(0, math.sin(2 * math.pi * (q - 0.5))) ** 1.4
                foot = 12 * max(0, c) ** 3 - 22 * max(0, math.sin(2 * math.pi * (q - 0.38))) ** 4 if q > 0.38 and q < 0.85 else 12 * max(0, c) ** 3
            P['leg' + s] = (hf + (12 if run else 3), 3, kn); P['foot' + s] = foot
            sg = 1 if s == 'L' else -1
            a = -(34 if run else 20) * c
            P['arm' + s] = (a + (20 if run else 6), 12, (85 if run else 22) + (10 if run else 8) * max(0, -c), 20)
        P['lean'] = 12 if run else 3; P['twist'] = (-8 if run else -5) * math.cos(w)
        P['head'] = (0, -6 if run else -2, 0)
        P['lift'] = (0.035 * abs(math.sin(2 * w)) if run else 0.015 * (1 - abs(math.cos(w))) ** 2)
        P['wind'] = Vector((0, 0.9 if run else 0.25, 0.1))
        if run: P['handL'] = P['handR'] = 'fist'
        out.append(P)
    return out

def idle_cycle(n=6):
    out = []
    for i in range(n):
        b = math.sin(2 * math.pi * i / n)
        P = dict(STAND); P['chest'] = 1.2 * b; P['armL'] = (8, 14 + 1.0 * b, 25, 20); P['armR'] = (8, 14 + 1.0 * b, 25, 20)
        P['head'] = (0, -0.8 * b, 0); P['lift'] = 0.0
        if C['float']: P['lift'] = 0.025 * b
        out.append(P)
    return out

# ======================= 计划（每角色动作清单） =======================
VIEWS = {'f': 0, 'q': -35, 's': -90, 'qb': -145, 'b': 180}
ACT = {   # name: (keys, nframes)
 'sit': ([(0, 'stand'), (1, 'sit')], 6), 'kneel': ([(0, 'stand'), (1, 'kneel')], 6), 'bow': ([(0, 'stand'), (1, 'bow')], 6),
 'reach': ([(0, 'stand'), (1, 'reach')], 6), 'point': ([(0, 'stand'), (1, 'point')], 6),
 'hold_piece': ([(0, 'stand'), (1, 'hold_piece')], 6), 'hold_plate': ([(0, 'stand'), (1, 'hold_plate')], 6),
 'cast': ([(0, 'stand'), (0.4, 'gather'), (1, 'cast')], 8), 'slash': ([(0, 'stand'), (0.45, 'slash_a'), (1, 'slash_b')], 6),
 'tie': ([(0, 'stand'), (1, 'tie')], 6), 'wail': ([(0, 'stand'), (1, 'wail')], 6), 'squat': ([(0, 'stand'), (1, 'squat')], 6),
 'hop': ([(0, 'stand'), (0.5, 'hop'), (1, 'stand')], 6), 'wave': ([(0, 'stand'), (0.6, 'wave'), (1, 'wave2')], 6),
 'heart': ([(0, 'stand'), (1, 'heart')], 6), 'lookback': ([(0, 'stand'), (1, 'lookback')], 6), 'teach': ([(0, 'stand'), (1, 'teach')], 6),
 'laugh': ([(0, 'stand'), (1, 'laugh')], 6), 'cross': ([(0, 'stand'), (1, 'cross')], 6), 'behind': ([(0, 'stand'), (1, 'behind')], 6),
 'roar': ([(0, 'stand'), (1, 'roar')], 6), 'strike': ([(0, 'stand'), (0.4, 'strike_a'), (1, 'strike')], 6),
 'claw': ([(0, 'stand'), (1, 'claw')], 6),
}
ACT_EXPR = {'point': 'angry', 'kneel': 'calm', 'bow': 'calm', 'cast': 'calm', 'slash': 'angry', 'wail': 'wail', 'laugh': 'laugh',
            'roar': 'roar', 'heart': 'smile', 'wave': 'smile', 'hop': 'happy', 'squat': 'smile', 'teach': 'calm', 'sneer': 'sneer', 'strike': 'angry',
            'claw': 'sneer', 'tie': 'calm', 'hold_piece': 'sneer', 'lookback': 'sad', 'behind': 'calm', 'cross': 'sneer', 'hold_plate': 'calm'}
ACT_EYES = {'kneel': 'c', 'bow': 'h'}
SIG = {   # 招牌动作（星宿全套）
 'xingsu': ['sit', 'kneel', 'bow', 'reach', 'point', 'hold_piece', 'hold_plate', 'cast', 'slash'],
 'xingsu_kid': ['tie', 'wail', 'kneel'], 'minghao': ['squat', 'hop', 'wave'], 'yuxiu': ['heart', 'lookback', 'reach'],
 'fengya': ['bow', 'hold_plate', 'cast'], 'shijie': ['point', 'bow', 'cast'], 'yuanshi': ['teach', 'sit', 'cast'],
 'qihai': ['laugh', 'cast', 'point'], 'juyang': ['cross', 'laugh', 'strike'], 'fangyuan': ['behind', 'cast', 'point'],
 'lover': ['reach', 'lookback', 'heart'], 'beast': ['roar', 'strike', 'laugh'], 'youhun': ['claw', 'cast', 'reach'],
}
EXPRS = {'xingsu': ['calm', 'smile', 'angry', 'shock', 'sad', 'sneer'], 'xingsu_kid': ['calm', 'happy', 'sad', 'wail'],
         'minghao': ['calm', 'happy', 'smile', 'shock'], 'yuxiu': ['calm', 'smile', 'sad', 'shock'], 'fengya': ['calm', 'smile', 'angry', 'shock'],
         'shijie': ['calm', 'smile', 'angry', 'shock'], 'yuanshi': ['calm', 'smile', 'sad', 'angry'], 'qihai': ['calm', 'laugh', 'angry', 'shock'],
         'juyang': ['calm', 'laugh', 'angry', 'sneer'], 'fangyuan': ['calm', 'sneer', 'angry', 'shock'], 'lover': ['calm', 'smile', 'sad', 'shock'],
         'beast': ['calm', 'laugh', 'roar', 'angry'], 'youhun': ['calm', 'sneer', 'angry', 'roar']}

def plan(ch):
    """→ [(item_id, act, view, i, n, Pose, expr, eyes, mouth, framing)]"""
    it = []; full = ch == 'xingsu'
    for v in VIEWS:
        for i, P in enumerate(idle_cycle(6)): it.append(('idle', v, i, 6, P, 'calm', 'o', None, 'full'))
    for i, yaw in enumerate([0, -22, -45, -68, -90, -112, -135, -158, 180]):    # 转身 正→背
        it.append(('turn', 'f', i, 9, dict(STAND, yaw=yaw), 'calm', 'o', None, 'full'))
    for v in (('s', 'q', 'f', 'b') if full else ('s', 'q')):
        for i, P in enumerate(walk_cycle(12)): it.append(('walk', v, i, 12, P, 'calm', 'o', None, 'full'))
    if full or ch in ('xingsu_kid', 'minghao', 'beast'):
        for v in ('s', 'q'):
            for i, P in enumerate(walk_cycle(8, run=True)): it.append(('run', v, i, 8, P, 'angry' if ch == 'beast' else 'calm', 'o', None, 'full'))
    for a in SIG[ch]:
        keys, n = ACT[a]
        for v in (('q', 'f') if full and a in ('cast', 'kneel', 'bow', 'hold_plate', 'sit') else ('q',)):
            for i, P in enumerate(seq(keys, n)):
                e = ACT_EXPR.get(a, 'calm') if i >= n // 2 else 'calm'
                if ch == 'xingsu_kid' and a == 'kneel': e = 'sad'
                it.append((a, v, i, n, P, e, ACT_EYES.get(a, 'o') if i >= n // 2 else 'o', None, 'full'))
    # 头部表情格
    hv = {'f': 0, 'q': -35, 's': -90}
    if full:
        for e in EXPRS[ch]:
            for v in hv:
                for pt, hp in (('0', 0), ('u', -14), ('d', 14)):
                    for ey in ('o', 'c'):
                        it.append(('e_%s_%s' % (e, ey), v + pt, 0, 1, dict(STAND, head=(0, hp, 0)), e, ey, None, 'head'))
        for v in hv:
            for j, ey in enumerate(('o', 'h', 'c')): it.append(('blink', v + '0', j, 3, dict(STAND), 'calm', ey, None, 'head'))
            for j, mo in enumerate(('line', 'a', 'i', 'u', 'e', 'o')):
                it.append(('mouth', v + '0', j, 6, dict(STAND), 'calm', 'o', mo, 'head'))
    else:
        for e in EXPRS[ch]:
            for v in ('f', 'q'):
                it.append(('e_%s_o' % e, v + '0', 0, 1, dict(STAND), e, 'o', None, 'head'))
        for v in ('f', 'q'):
            for j, ey in enumerate(('o', 'h', 'c')): it.append(('blink', v + '0', j, 3, dict(STAND), 'calm', ey, None, 'head'))
            for j, mo in enumerate(('line', 'a', 'o')): it.append(('mouth', v + '0', j, 3, dict(STAND), 'calm', 'o', mo, 'head'))
    return it

# ======================= 相机/渲染 =======================
CAM = None
def camera(yaw, framing, J):
    global CAM
    if CAM is None:
        cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; CAM = bpy.data.objects.new('cam', cam); S.collection.objects.link(CAM)
        S.camera = CAM; cam.clip_end = 30
    cam = CAM.data
    if framing == 'full':
        tgt = Vector((0, 0, 1.2)); cam.ortho_scale = 2.6; S.render.resolution_x, S.render.resolution_y = 960, 1280
        LS.linestyle.thickness = 2.0; ppu = 1280 / 2.6
    else:
        tgt = Vector((0, 0, J['head'].z + 0.04 * C['k'])); cam.ortho_scale = 0.62; S.render.resolution_x, S.render.resolution_y = 600, 600
        LS.linestyle.thickness = 3.0; ppu = 600 / 0.62
    d = R('Z', yaw) @ Vector((0, -6, 0))
    CAM.location = tgt + d
    CAM.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return ppu

def px(co):
    v = world_to_camera_view(S, CAM, co)
    return [round(v.x * S.render.resolution_x, 1), round((1 - v.y) * S.render.resolution_y, 1)]

if __name__ == '__main__':
    items = plan(CHAR)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'charinfo_%s.json' % CHAR), 'w') as f:
        json.dump(dict(key=CHAR, name=C['name'], k=C['k'], line=C['line'], sex=C['sex'], hair=C['hair'], outfit=C['outfit'],
                       sig=SIG[CHAR], exprs=EXPRS[CHAR], n_items=len(items)), f, ensure_ascii=False)
    if LIST:
        print(json.dumps([(a, v, i, n) for a, v, i, n, *_ in items])); sys.exit(0)
    si, sn = map(int, SHARD.split('/'))
    sel = [x for k, x in enumerate(items) if k % sn == si]
    if ONLY: sel = [x for x in items if ('%s_%s' % (x[0], x[1])) in ONLY.split(',') or ('%s_%s_%d' % (x[0], x[1], x[2])) in ONLY.split(',')]
    meta = []
    import time
    for (act, v, i, n, P, expr, eyes, mouth, framing) in sel:
        t0 = time.time(); clear()
        yaw = VIEWS[v[:-1] if framing == 'head' else v]
        J, Pf = build(P, expr, eyes, mouth, cam_yaw=(0 if act == 'turn' else yaw) - P.get('yaw', 0))
        if act == 'turn': yaw = 0
        ppu = camera(yaw, framing, J)
        d = os.path.abspath(os.path.join(OUT, 'raw', act, v)); os.makedirs(d, exist_ok=True)
        FO.base_path = d
        for sl in FO.file_slots: sl.path = sl.path.split('_')[0] + '_%02d_' % i
        S.frame_current = 1
        bpy.ops.render.render(write_still=False)
        k = C['k']; root = J['pelvis']
        gnd = Vector((root.x, root.y, 0))
        m = dict(act=act, view=v, i=i, n=n, framing=framing, ppu=round(ppu, 3), yaw=yaw, expr=expr, eyes=eyes, mouth=mouth,
                 ground=px(gnd), pelvis=px(root), head=px(J['head']), neck=px(J['neck']), handL=px(J['wrL']), handR=px(J['wrR']),
                 footL=px(J['anL']), footR=px(J['anR']), secs=round(time.time() - t0, 2))
        meta.append(m); print('ITEM', json.dumps(m), flush=True)
    with open(os.path.join(OUT, 'meta_%s_%d.json' % (CHAR, si)), 'w') as f: json.dump(meta, f, ensure_ascii=False)
