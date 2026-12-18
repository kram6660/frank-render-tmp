# xs_scene.py — 星宿篇 v2 场景路：Blender 程序化布景（与 xs_char.py 同一套赛璐璐着色：Cycles 纯自发光 + N·L 色带 + Freestyle 描边）
# 用法: blender -b -P xs_scene.py -- --scene camp --layer far|mid|fg|all --out out/ [--res 2400x1350] [--samples 16]
#       blender -b -P xs_scene.py -- --prop windknot --out out/
# 分层: 每个物体打 L 标签(far/mid/fg)，渲某层时隐藏其它层；far 不透明(含天空)，mid/fg 透明底。
# 光位: SPEC[scene]['light'] = 世界光向量(相机在 -Y 看 +Y；x 右 / -y 朝相机 / z 上)，与 xs_char.py 的 LIGHT 同一约定 → 人物路直接用作 char_light。
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix, noise, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
SCENE = arg('--scene', 'camp'); LAYERS = arg('--layer', 'all'); OUT = arg('--out', 'out'); PROP = arg('--prop')
RES = [int(v) for v in arg('--res', '2400x1350').split('x')]; SAMPLES = int(arg('--samples', '16'))
os.makedirs(OUT, exist_ok=True)
D = math.radians
V = Vector

# ---------------- 颜色 ----------------
def h2f(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
def f2h(c):
    return '#' + ''.join('%02x' % max(0, min(255, round(x * 255))) for x in c)
def lin(c):
    return [((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c]
def hx(h):
    return lin(h2f(h)) + [1]
def cmix(a, b, t):
    a, b = h2f(a), h2f(b); return f2h([x + (y - x) * t for x, y in zip(a, b)])
def cmul(a, b, t=1.0, k=1.0):
    a, b = h2f(a), h2f(b); return f2h([x * (1 + (y - 1) * t) * k for x, y in zip(a, b)])

# ---------------- 场景规格（光位表来源） ----------------
SPEC = {
 'battlefield': dict(name='人兽战场·夜火', light=(0.75, -0.35, 0.15), light_txt='右侧低位火光（暖）', key='#ff9a52', rim='#ffc27a', amb='#3a2440',
     line='#1a1020', fog='#4a2a3a', fogd=(25, 260, 0.75),
     sky=[(0, '#2a0f1c'), (0.35, '#6a2430'), (0.55, '#b0482e'), (0.62, '#3a1a2c'), (1, '#140a18')], horizon=0.42,
     moon=dict(x=0.24, y=0.80, r=0.05, c='#ffcab0', halo='#a04a40'), stars=0.25, atmo=['embers', 'smoke'],
     glow=[((6, 6, 1.2), '#ff7a2a', 14), ((-12, 22, 1.5), '#ff8a3a', 16)]),
 'camp': dict(name='兽人俘虏营·夜原', light=(0.65, -0.45, 0.1), light_txt='右前低位篝火（暖）+ 冷月顶光', key='#ffa060', rim='#ffd08a', amb='#2e2a52',
     line='#141428', fog='#2a2c55', fogd=(20, 220, 0.8),
     sky=[(0, '#141a3c'), (0.4, '#2a3170'), (0.55, '#4a3f7a'), (0.6, '#232650'), (1, '#0a0c20')], horizon=0.44,
     moon=dict(x=0.78, y=0.82, r=0.045, c='#f0f2ff', halo='#5a68b0'), stars=1.0, atmo=['embers', 'snow'],
     glow=[((4.5, 3.0, 0.8), '#ff8a3a', 9)]),
 'lecture': dict(name='古风讲堂', light=(-0.7, -0.4, 0.55), light_txt='左侧窗日光（暖白）', key='#fff0d0', rim='#ffe0a0', amb='#7a6a6a',
     line='#3a2418', fog='#e8d8c0', fogd=(18, 60, 0.35),
     sky=[(0, '#f4e6c8'), (1, '#fff8e8')], horizon=0.5, stars=0, atmo=['dust'], glow=[]),
 'eastsea': dict(name='东海落日', light=(0.15, 0.85, 0.3), light_txt='正后方夕阳逆光（橙）', key='#ffb070', rim='#ffd8a8', amb='#5a4a80',
     line='#3a2440', fog='#f0a080', fogd=(40, 400, 0.85),
     sky=[(0, '#ff9a5a'), (0.3, '#ffbe7a'), (0.5, '#ffd8a0'), (0.66, '#e8a0a0'), (0.85, '#8a7ab8'), (1, '#4a5aa0')], horizon=0.4,
     sun=dict(x=0.56, y=0.45, r=0.07, c='#fff4d0', halo='#ff9a50'), stars=0, atmo=['spray', 'gulls'], glow=[]),
 'heaven': dict(name='天庭大殿·云上天庭', light=(0.5, -0.45, 0.75), light_txt='右上高位日光（金白）', key='#fff4dc', rim='#ffe6a8', amb='#9aa6d0',
     line='#3a3a5a', fog='#e8ecff', fogd=(40, 420, 0.8),
     sky=[(0, '#fff2d8'), (0.35, '#ffe8c0'), (0.6, '#c8daf8'), (1, '#8ab0ee')], horizon=0.36,
     sun=dict(x=0.82, y=0.86, r=0.05, c='#fffbe8', halo='#ffe6a0'), stars=0, atmo=['goldmotes', 'clouddrift'], glow=[]),
 'tower': dict(name='监天塔', light=(-0.55, 0.45, 0.6), light_txt='左后月光（冷）+ 塔顶星光', key='#cfe0ff', rim='#9ac0ff', amb='#2a3266',
     line='#10142e', fog='#2a3a70', fogd=(30, 380, 0.75),
     sky=[(0, '#1a2a5a'), (0.35, '#22306a'), (0.7, '#141c48'), (1, '#070a22')], horizon=0.3,
     moon=dict(x=0.2, y=0.78, r=0.06, c='#f4f6ff', halo='#6a80d0'), stars=1.2, nebula='#5a6ad0', atmo=['stardust'],
     glow=[((0, 30, 40), '#9ac8ff', 14)]),
 'chess': dict(name='星盘棋局', light=(0.0, -0.3, 0.95), light_txt='正顶星光（冷）+ 盘面自发光', key='#d8e6ff', rim='#8ab4ff', amb='#2a2a6a',
     line='#0e1030', fog='#1c2258', fogd=(20, 200, 0.6),
     sky=[(0, '#0c1238'), (0.5, '#1a2060'), (1, '#060820')], horizon=0.5, stars=1.6, nebula='#7a5ad8', atmo=['stardust'],
     glow=[((0, 8, 0.3), '#7ab0ff', 12)]),
 'lake': dict(name='忘道湖', light=(-0.4, 0.3, 0.85), light_txt='左后高位薄雾天光（冷白）', key='#e4ecf4', rim='#c8dcf0', amb='#7a8aa8',
     line='#2a3448', fog='#c8d4e4', fogd=(25, 700, 0.72),
     sky=[(0, '#c4d0e0'), (0.45, '#d8e0ec'), (1, '#aebcd8')], horizon=0.42, stars=0, atmo=['mist', 'petals'], glow=[]),
 'pavilion': dict(name='一缺抱憾亭', light=(0.7, 0.2, 0.35), light_txt='右侧斜阳（橙）', key='#ffc890', rim='#ffe0b0', amb='#6a5a7a',
     line='#2a1c28', fog='#e0b0a0', fogd=(20, 200, 0.7),
     sky=[(0, '#f0b890'), (0.4, '#f4cca0'), (0.75, '#c8a8c0'), (1, '#8a88b8')], horizon=0.38,
     sun=dict(x=0.9, y=0.5, r=0.05, c='#fff0d0', halo='#ffa070'), stars=0, atmo=['leaves'], glow=[]),
 'formation': dict(name='九九连环不绝阵', light=(0.0, 0.2, -0.9), light_txt='阵盘底光（青金，自下而上）', key='#a8f0ff', rim='#ffe08a', amb='#1e2a4a',
     line='#0a1020', fog='#1a2a48', fogd=(20, 220, 0.7),
     sky=[(0, '#0e1a34'), (0.5, '#1a2c50'), (1, '#0a1020')], horizon=0.5, stars=0.6, nebula='#2a8aa0', atmo=['runes', 'stardust'],
     glow=[((0, 6, -0.5), '#6ae8ff', 16)]),
 'cave': dict(name='疯魔窟·元境', light=(-0.35, 0.45, 0.55), light_txt='左后上方磷火/洞口冷光（青绿）', key='#9affd8', rim='#b0ffe0', amb='#6a5a8a',
     line='#0c0614', fog='#2a1a40', fogd=(8, 90, 0.8),
     sky=[(0, '#1a0e2a'), (0.5, '#3a1a50'), (1, '#120a1e')], horizon=0.5, stars=0, atmo=['wisps', 'fog'],
     glow=[((-5, 14, 2.5), '#4affb0', 10), ((6, 20, 3), '#8a5aff', 12)]),
 'heavendao': dict(name='星空天道', light=(0.0, 0.7, 0.7), light_txt='正后方银河逆光（白金）', key='#f0f0ff', rim='#ffe8b0', amb='#2a2060',
     line='#0a0a24', fog='#2a2468', fogd=(40, 500, 0.6),
     sky=[(0, '#0a0a2a'), (0.3, '#1a1450'), (0.55, '#3a2a80'), (0.8, '#14103a'), (1, '#04041a')], horizon=0.35, stars=2.0, nebula='#b080ff',
     galaxy=True, atmo=['stardust', 'meteors'], glow=[((0, 60, 18), '#ffe8b0', 40)]),
}
SP = SPEC.get(SCENE, SPEC['camp']) if not PROP else dict(name='prop', light=(-0.45, -0.75, 0.55), key='#ffffff', rim='#ffffff', amb='#b8bcd0',
     line='#262a40', fog='#ffffff', fogd=(1000, 2000, 0), sky=[(0, '#ffffff'), (1, '#ffffff')], horizon=0.5, stars=0, glow=[])
LIGHT = V(SP['light']).normalized()
KEY, AMB = SP['key'], SP['amb']

# ---------------- 渲染设置 ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = False
S.cycles.max_bounces = 0; S.cycles.transparent_max_bounces = 16
S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'
S.render.resolution_x, S.render.resolution_y = RES; S.render.resolution_percentage = 100
S.render.use_freestyle = True; S.render.line_thickness_mode = 'ABSOLUTE'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
S.render.filter_size = 1.2
VL = S.view_layers[0]; FS = VL.freestyle_settings
FS.crease_angle = D(120); FS.use_culling = True
LS = FS.linesets[0] if FS.linesets else FS.linesets.new('L')
LS.select_by_visibility = True; LS.select_by_edge_types = True
LS.select_silhouette = LS.select_border = LS.select_crease = True
LS.select_by_collection = True
NOFS = bpy.data.collections.new('nofs'); S.collection.children.link(NOFS)
LS.collection = NOFS; LS.collection_negation = 'EXCLUSIVE'
LS.linestyle = LS.linestyle or bpy.data.linestyles.new('ls')
LS.linestyle.thickness_position = 'INSIDE'
SCALE = RES[0] / 2400.0

CUR = ['mid']
def layer(l): CUR[0] = l

# ---------------- 材质 ----------------
MATS = {}
def _nodes(m):
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return nt, nt.nodes, nt.links

def _fog(nt, N, L, col, fog=True):
    if not fog or SP['fogd'][2] <= 0: return col
    cam = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.clamp = True
    d0, d1, mx = SP['fogd']; mr.inputs[1].default_value = d0; mr.inputs[2].default_value = d1
    mr.inputs[3].default_value = 0; mr.inputs[4].default_value = mx
    L.new(cam.outputs['View Distance'], mr.inputs[0])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    L.new(mr.outputs[0], mix.inputs['Factor']); L.new(col, mix.inputs[6]); mix.inputs[7].default_value = hx(SP['fog'])
    return mix.outputs[2]

def _glow(nt, N, L, col, geo, strength=0.32):
    for (p, gc, rad) in SP.get('glow', []):
        vs = N.new('ShaderNodeVectorMath'); vs.operation = 'DISTANCE'; vs.inputs[1].default_value = p
        L.new(geo.outputs['Position'], vs.inputs[0])
        mr = N.new('ShaderNodeMapRange'); mr.clamp = True; mr.inputs[1].default_value = rad; mr.inputs[2].default_value = 0
        L.new(vs.outputs['Value'], mr.inputs[0])
        ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'EASE'
        cr.elements[0].position = 0; cr.elements[0].color = (0, 0, 0, 1)
        cr.elements[1].position = 0.5; cr.elements[1].color = [strength * 0.45] * 3 + [1]
        e = cr.elements.new(0.9); e.color = [strength] * 3 + [1]
        L.new(mr.outputs[0], ramp.inputs[0])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MIX'
        L.new(ramp.outputs[0], mix.inputs['Factor']); L.new(col, mix.inputs[6]); mix.inputs[7].default_value = hx(gc)
        col = mix.outputs[2]
    return col

def toon(name, base, shade=None, hi=None, thr=0.46, hthr=0.86, nz=0.18, nsc=0.6, lines=None, fog=True, glow=True, lit_k=0.35, shade_k=None, patch=None):
    """base=固有色。lit=固有色×主光色，shade=固有色×环境色（场景统一光）。lines=(轴,频率,线宽,暗度) 瓦垄/木纹条。"""
    key = name
    if key in MATS: return MATS[key]
    lit = cmul(base, KEY, lit_k)
    if shade is None: shade = cmul(base, AMB, 0.85 if shade_k is None else shade_k, 0.92)
    if hi is None and hthr < 1: hi = cmix(lit, '#ffffff', 0.28) if hi is None else hi
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    geo = N.new('ShaderNodeNewGeometry'); dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = LIGHT; L.new(geo.outputs['Normal'], dot.inputs[0])
    val = dot.outputs['Value']
    if nz > 0:
        tc = N.new('ShaderNodeTexCoord'); nzt = N.new('ShaderNodeTexNoise'); nzt.inputs['Scale'].default_value = nsc
        nzt.inputs['Detail'].default_value = 3
        L.new(tc.outputs['Object'], nzt.inputs['Vector'])
        sub = N.new('ShaderNodeMath'); sub.operation = 'MULTIPLY_ADD'; sub.inputs[1].default_value = nz * 2; sub.inputs[2].default_value = -nz
        L.new(nzt.outputs['Fac'], sub.inputs[0])
        add = N.new('ShaderNodeMath'); add.operation = 'ADD'; L.new(val, add.inputs[0]); L.new(sub.outputs[0], add.inputs[1]); val = add.outputs[0]
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1
    L.new(val, mr.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = hx(shade)
    cr.elements[1].position = thr; cr.elements[1].color = hx(lit)
    if hi and hthr < 1:
        e = cr.elements.new(hthr); e.color = hx(hi)
    L.new(mr.outputs[0], ramp.inputs[0]); col = ramp.outputs[0]
    if patch:  # 斑块：第二固有色按低频噪声成块（地面土/草/苔）
        pc, psc, pth = patch
        tc3 = N.new('ShaderNodeTexCoord'); nz3 = N.new('ShaderNodeTexNoise'); nz3.inputs['Scale'].default_value = psc; nz3.inputs['Detail'].default_value = 4
        L.new(tc3.outputs['Object'], nz3.inputs['Vector'])
        g3 = N.new('ShaderNodeMath'); g3.operation = 'GREATER_THAN'; g3.inputs[1].default_value = pth; L.new(nz3.outputs['Fac'], g3.inputs[0])
        m3 = N.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'
        L.new(g3.outputs[0], m3.inputs['Factor']); L.new(col, m3.inputs[6]); m3.inputs[7].default_value = hx(pc)
        col = m3.outputs[2]
    if lines:
        ax, freq, wid, dk = lines
        tc2 = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc2.outputs['Object'], sep.inputs[0])
        mm = N.new('ShaderNodeMath'); mm.operation = 'PINGPONG'; mm.inputs[1].default_value = 0.5
        ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = freq
        L.new(sep.outputs['XYZ'.index(ax)], ml.inputs[0]); L.new(ml.outputs[0], mm.inputs[0])
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wid * 0.5
        L.new(mm.outputs[0], lt.inputs[0])
        mlt = N.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; mlt.inputs[1].default_value = dk; L.new(lt.outputs[0], mlt.inputs[0])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        L.new(mlt.outputs[0], mix.inputs['Factor']); L.new(col, mix.inputs[6]); mix.inputs[7].default_value = hx(cmul(shade, '#000000', 0.3))
        col = mix.outputs[2]
    if glow: col = _glow(nt, N, L, col, geo)
    col = _fog(nt, N, L, col, fog)
    L.new(col, em.inputs['Color']); L.new(em.outputs[0], out.inputs[0])
    MATS[key] = m; return m

def emis(name, color, strength=1.0, fog=False, alpha=1.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength
    c = N.new('ShaderNodeRGB'); c.outputs[0].default_value = hx(color)
    col = _fog(nt, N, L, c.outputs[0], fog); L.new(col, e.inputs['Color'])
    if alpha < 1:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    else:
        L.new(e.outputs[0], o.inputs[0])
    MATS[name] = m; return m

def halo_mat(name, color, alpha=0.6, power=2.0, bands=False):
    """径向渐隐光晕（平面物体坐标半径 1），透明混合"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = hx(color)
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    L.new(tc.outputs['Object'], gr.inputs[0])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; L.new(gr.outputs['Fac'], pw.inputs[0])
    a = pw.outputs[0]
    if bands:
        sn = N.new('ShaderNodeMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = 0.25; L.new(a, sn.inputs[0]); a = sn.outputs[0]
    ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = alpha; L.new(a, ml.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    L.new(ml.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
    MATS[name] = m; return m

# ---------------- 物体 ----------------
OBJS = []
def mkobj(name, verts, faces, mat, smooth=False, subsurf=0, nofs=False, recalc=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    ob = bpy.data.objects.new(name, me); S.collection.objects.link(ob)
    if nofs: NOFS.objects.link(ob)
    ob['L'] = CUR[0]; OBJS.append(ob)
    if mat: me.materials.append(mat)
    if recalc and len(faces) > 1:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if subsurf:
        md = ob.modifiers.new('ss', 'SUBSURF'); md.levels = subsurf; md.render_levels = subsurf
    return ob

def tag(ob, nofs=False):
    ob['L'] = CUR[0]; OBJS.append(ob)
    if nofs: NOFS.objects.link(ob)
    return ob

def box(name, c, s, mat, rot=0, bevel=0.0, nofs=False):
    hx_, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    vs = [V((x, y, z)) for z in (-hz, hz) for y in (-hy, hy) for x in (-hx_, hx_)]
    R = Matrix.Rotation(rot, 3, 'Z'); vs = [R @ v + V(c) for v in vs]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = mkobj(name, vs, f, mat, nofs=nofs)
    if bevel:
        md = ob.modifiers.new('bv', 'BEVEL'); md.width = bevel; md.segments = 2
    return ob

def cyl(name, p0, p1, r0, r1, mat, seg=16, cap=True, smooth=True, nofs=False):
    p0, p1 = V(p0), V(p1); ax = (p1 - p0); h = ax.length; ax.normalize()
    q = ax.to_track_quat('Z', 'Y'); M = q.to_matrix()
    vs = []
    for k, (z, r) in enumerate(((0, r0), (h, r1))):
        for i in range(seg):
            a = 2 * math.pi * i / seg; vs.append(p0 + M @ V((r * math.cos(a), r * math.sin(a), z)))
    f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    if cap:
        f.append(tuple(range(seg))[::-1]); f.append(tuple(range(seg, 2 * seg)))
    ob = mkobj(name, vs, f, mat, smooth=smooth, nofs=nofs)
    if smooth and cap:
        md = ob.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = D(50)
    return ob

def lathe(name, c, prof, mat, seg=24, smooth=True, nofs=False, sx=1.0, sy=1.0, rot=0.0):
    """prof: [(r,z)...] 自下而上旋转体"""
    c = V(c); vs = []; n = len(prof)
    for (r, z) in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg + rot; vs.append(c + V((r * math.cos(a) * sx, r * math.sin(a) * sy, z)))
    f = []
    for j in range(n - 1):
        for i in range(seg):
            f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
    if prof[0][0] > 1e-4: f.append(tuple(range(seg))[::-1])
    if prof[-1][0] > 1e-4: f.append(tuple(range((n - 1) * seg, n * seg)))
    ob = mkobj(name, vs, f, mat, smooth=smooth, nofs=nofs)
    if smooth:
        md = ob.modifiers.new('es', 'EDGE_SPLIT'); md.split_angle = D(55)
    return ob

def sphere(name, c, r, mat, sc=(1, 1, 1), sub=3, smooth=True, nofs=False, disp=0.0, seed=0, dfreq=1.0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    vs = []
    for v in bm.verts:
        p = v.co.copy()
        if disp: p *= 1 + disp * noise.noise(p * dfreq + V((seed * 7.1, seed * 3.3, seed * 1.7)))
        vs.append(V(c) + V((p.x * r * sc[0], p.y * r * sc[1], p.z * r * sc[2])))
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    return mkobj(name, vs, faces, mat, smooth=smooth, nofs=nofs)

def rock(name, c, s, mat, seed=0, rough=0.35, flatten=0.7):
    return sphere(name, (c[0], c[1], c[2] + s * flatten * 0.35), s, mat, sc=(1, 0.9, flatten), sub=2, smooth=False, disp=rough, seed=seed, dfreq=1.4)

def grid(name, x0, x1, y0, y1, nx, ny, zf, mat, smooth=True, nofs=False):
    vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny; vs.append(V((x, y, zf(x, y))))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mkobj(name, vs, f, mat, smooth=smooth, nofs=nofs)

def ridge(name, x0, x1, y, h, mat, seed=0, depth=None, nx=90, sharp=1.0, base=-2):
    """山脉：沿 x 的脊线 + 往后倾斜的山面（面朝相机），多尺度噪声，三角面赛璐璐。"""
    depth = depth or h * 1.6; rnd = random.Random(seed)
    tops = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        n1 = noise.noise(V((x * 0.018 + seed, seed * 0.3, 0)))
        n2 = noise.noise(V((x * 0.06 + seed * 2, 1.3, 0)))
        n3 = noise.noise(V((x * 0.2 + seed * 5, 2.7, 0)))
        z = h * (0.62 + 0.55 * n1 + 0.22 * n2 * sharp + 0.07 * n3 * sharp)
        tops.append(max(z, h * 0.15))
    vs = []; f = []; rows = 5
    for j in range(rows + 1):
        t = j / rows
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            z = base + (tops[i] - base) * (1 - (1 - t) ** 1.5)
            yy = y - depth * (1 - t) * 0.6 + depth * 0.4 * t
            # 山面坑洼
            z += (1 - t) * t * h * 0.25 * noise.noise(V((x * 0.15, j * 0.7 + seed, seed)))
            vs.append(V((x, yy, z)))
    for j in range(rows):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mkobj(name, vs, f, mat, smooth=False)

def cloud(name, c, size, mat, seed=0, n=7, flat=0.45, spread=1.0):
    """metaball 云团（同一 family 合并），赛璐璐着色。"""
    rnd = random.Random(seed)
    mb = bpy.data.metaballs.new(name); mb.resolution = max(0.12, size * 0.05); mb.render_resolution = max(0.08, size * 0.035)
    mb.threshold = 0.6
    ob = bpy.data.objects.new(name, mb); S.collection.objects.link(ob); ob.location = c
    for k in range(n):
        e = mb.elements.new(); u = (k / max(1, n - 1) - 0.5) * 2
        e.co = (u * size * 1.4 * spread + rnd.uniform(-0.2, 0.2) * size, rnd.uniform(-0.3, 0.3) * size, (1 - abs(u)) * size * 0.35 + rnd.uniform(0, 0.3) * size)
        e.radius = size * rnd.uniform(0.55, 0.9) * (1.15 - 0.4 * abs(u))
        e.type = 'ELLIPSOID'; e.size_x = 1.0; e.size_y = 0.8; e.size_z = flat + rnd.uniform(0, 0.2)
    mb.materials.append(mat)
    return tag(ob)

def roof_poly(name, c, n, rad, H, mat, lift=0.35, over=1.0, rot=0.0, conc=1.7, rings=10, thick=0.12, finial_mat=None):
    """攒尖顶：正 n 边形，凹曲面 + 翼角起翘。"""
    c = V(c); vs = [V((c.x, c.y, c.z + H))]; seg = n * 8
    for j in range(1, rings + 1):
        t = j / rings
        for i in range(seg):
            a = 2 * math.pi * i / seg + rot
            sector = 2 * math.pi / n; am = ((a - rot) % sector) - sector / 2
            rp = math.cos(math.pi / n) / math.cos(am)  # 正多边形半径
            corner = abs(am) / (sector / 2)
            r = rad * over * t * rp * (1 + 0.06 * corner ** 3 * t)
            z = H * (1 - t) ** conc + lift * corner ** 4 * t ** 3
            vs.append(V((c.x + r * math.cos(a), c.y + r * math.sin(a), c.z + z)))
    f = [(0, 1 + (i + 1) % seg, 1 + i) for i in range(seg)]
    for j in range(rings - 1):
        for i in range(seg):
            a = 1 + j * seg + i; b = 1 + j * seg + (i + 1) % seg
            f.append((a, b, b + seg, a + seg))
    ob = mkobj(name, vs, f, mat, smooth=True)
    md = ob.modifiers.new('so', 'SOLIDIFY'); md.thickness = thick; md.offset = -1
    es = ob.modifiers.new('es', 'EDGE_SPLIT'); es.split_angle = D(40)
    if finial_mat:
        lathe(name + '_fin', (c.x, c.y, c.z + H - 0.05), [(0.0, 0), (H * 0.12, 0.05), (H * 0.09, H * 0.2), (H * 0.13, H * 0.3), (0.0, H * 0.55)], finial_mat, seg=12)
    return ob

def roof_hip(name, c, W, Dp, H, mat, lift=0.4, over=1.18, conc=1.6, n=(40, 20), thick=0.15, ridge_mat=None, tiles=None):
    """庑殿顶：半宽 W 半深 Dp，正脊长 2(W-Dp)，凹曲面+四角起翘。"""
    c = V(c); R = max(W - Dp, 0.0); W2, D2 = W * over, Dp * over; R2 = W2 - D2
    vs = []; f = []; nx, ny = n
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -W2 + 2 * W2 * i / nx; y = -D2 + 2 * D2 * j / ny
            t = max(max(abs(x) - R2, 0) / D2, abs(y) / D2); t = min(t, 1)
            cx = min(1, max(0, (abs(x) - R2) / D2)); cy = abs(y) / D2
            corner = (min(cx, cy)) ** 2
            z = H * (1 - t) ** conc + lift * corner * t ** 3
            vs.append(c + V((x, y, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = mkobj(name, vs, f, mat, smooth=True)
    md = ob.modifiers.new('so', 'SOLIDIFY'); md.thickness = thick; md.offset = -1
    es = ob.modifiers.new('es', 'EDGE_SPLIT'); es.split_angle = D(35)
    if ridge_mat:
        cyl(name + '_rg', c + V((-R2 - 0.1, 0, H + 0.08)), c + V((R2 + 0.1, 0, H + 0.08)), 0.16, 0.16, ridge_mat, seg=8)
        for s in (-1, 1):  # 鸱吻
            lathe(name + '_cw%d' % s, c + V((s * (R2 + 0.15), 0, H)), [(0.0, 0), (0.22, 0.05), (0.18, 0.45), (0.05, 0.7), (0.0, 0.72)], ridge_mat, seg=8, sx=0.6)
    return ob

def pillars_ring(prefix, c, n, rad, h, r, mat, rot=0.0, base_mat=None):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + rot; p = V(c) + V((rad * math.cos(a), rad * math.sin(a), 0))
        out.append(cyl('%s%d' % (prefix, i), p, p + V((0, 0, h)), r, r * 0.92, mat, seg=12))
        if base_mat: cyl('%sb%d' % (prefix, i), p, p + V((0, 0, 0.18)), r * 1.45, r * 1.3, base_mat, seg=12)
    return out

def stairs(name, c, w, n, step_h, step_d, mat, dirn=-1):
    c = V(c)
    for k in range(n):
        box('%s%d' % (name, k), c + V((0, dirn * k * step_d + dirn * step_d / 2 * 0, (n - k - 0.5) * step_h)), (w, step_d * (n - k) * 1.0, step_h), mat)

def railing(name, p0, p1, h, mat, n=8, r=0.05):
    p0, p1 = V(p0), V(p1)
    for i in range(n + 1):
        p = p0.lerp(p1, i / n); cyl('%sp%d' % (name, i), p, p + V((0, 0, h)), r * 1.3, r * 1.3, mat, seg=8)
        lathe('%sk%d' % (name, i), p + V((0, 0, h)), [(0.0, 0), (r * 2.0, 0.04), (r * 1.6, 0.12), (0, 0.16)], mat, seg=8)
    cyl(name + 'rail', p0 + V((0, 0, h * 0.8)), p1 + V((0, 0, h * 0.8)), r, r, mat, seg=8)
    cyl(name + 'rail2', p0 + V((0, 0, h * 0.25)), p1 + V((0, 0, h * 0.25)), r * 0.8, r * 0.8, mat, seg=8)

def flame(name, c, h, w, seed=0, cols=('#c0301a', '#ff7a20', '#ffd060', '#fff4c0'), halo=True, halo_r=None, halo_col=None, lean=0.0, tongues=None):
    """火焰：多条火舌（每条嵌套四层泪滴），边缘噪声，自发光不描边。"""
    c = V(c); rnd = random.Random(seed)
    nt_ = tongues or max(1, min(5, int(w / max(h, 0.01) * 6) + 1))
    for t in range(nt_):
        if t == 0: off, hs, ws = V((0, 0, 0)), 1.0, 1.0
        else:
            a = rnd.uniform(0, 6.28); off = V((math.cos(a) * w * 0.45, math.sin(a) * w * 0.25, 0)); hs = rnd.uniform(0.45, 0.75); ws = rnd.uniform(0.45, 0.65)
        hh, ww = h * hs, w * ws
        for k, col in enumerate(cols):
            s_ = 1 - k * 0.2; seg = 14; prof = []
            for j in range(11):
                tt = j / 10; r = ww * s_ * (math.sin(math.pi * 0.5 * min(1, tt * 3.0)) ** 0.6) * (1 - tt) ** 1.3
                prof.append((r, hh * s_ * tt * (0.9 if k else 1)))
            vs = []
            for j, (r, z) in enumerate(prof):
                for i in range(seg):
                    a = 2 * math.pi * i / seg
                    nn = noise.noise(V((math.cos(a) * 1.3 + seed + t, math.sin(a) * 1.3, z / max(hh, .01) * 2.5 + k)))
                    rr = r * (1 + 0.6 * nn * (z / max(hh, .01) + 0.3))
                    sway = (lean + 0.25 * noise.noise(V((seed + t * 3.1, 0.5, 0)))) * (z / max(hh, .01)) ** 2 * hh
                    vs.append(c + off + V((rr * math.cos(a) + sway, rr * math.sin(a) * 0.25 - k * 0.1 * ww - t * 0.02, z)))
            f = []
            for j in range(10):
                for i in range(seg):
                    f.append((j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i))
            mkobj('%s_%d_%d' % (name, t, k), vs, f, emis('fl_' + col, col), smooth=True, nofs=True)
    if halo:
        hr = halo_r or h * 1.6
        pl = mkobj(name + '_halo', [V((-1, 0, -1)), V((1, 0, -1)), V((1, 0, 1)), V((-1, 0, 1))], [(0, 1, 2, 3)],
                   halo_mat('halo_' + (halo_col or cols[1]), halo_col or cols[1], 0.32, 2.4, bands=False), nofs=True, recalc=False)
        pl.scale = (hr, 1, hr); pl.location = c + V((0, -w * 0.8, h * 0.4))

def halo(name, c, r, col, alpha=0.4, power=2.2, bands=False, face=(0, -1, 0)):
    pl = mkobj(name, [V((-1, 0, -1)), V((1, 0, -1)), V((1, 0, 1)), V((-1, 0, 1))], [(0, 1, 2, 3)], halo_mat('halo_%s_%.2f' % (col, alpha), col, alpha, power, bands), nofs=True, recalc=False)
    pl.scale = (r, 1, r); pl.location = c
    pl.rotation_euler = V(face).to_track_quat('-Y', 'Z').to_euler()
    return pl

def torus(name, c, R, r, mat, seg=96, rs=10, rot=(0, 0, 0), nofs=False, smooth=True):
    vs = []; f = []
    M = Euler(rot).to_matrix()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(rs):
            b = 2 * math.pi * j / rs
            p = V(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            vs.append(V(c) + M @ p)
    for i in range(seg):
        for j in range(rs):
            a = i * rs + j; b = i * rs + (j + 1) % rs; cc = ((i + 1) % seg) * rs + (j + 1) % rs; d = ((i + 1) % seg) * rs + j
            f.append((a, b, cc, d))
    return mkobj(name, vs, f, mat, smooth=smooth, nofs=nofs)

def disc(name, c, r, mat, seg=64, rot=(0, 0, 0), nofs=False, r_in=0.0):
    M = Euler(rot).to_matrix(); vs = []; f = []
    if r_in <= 0:
        vs = [V(c)] + [V(c) + M @ V((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)]
        f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    else:
        for rr in (r_in, r):
            vs += [V(c) + M @ V((rr * math.cos(2 * math.pi * i / seg), rr * math.sin(2 * math.pi * i / seg), 0)) for i in range(seg)]
        f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    return mkobj(name, vs, f, mat, smooth=False, nofs=nofs, recalc=False)

def tree_round(name, c, h, seed, trunk='#5a3a2a', leaf='#4a7a4a', leaf_hi=None, size=1.0, n=6):
    c = V(c); rnd = random.Random(seed)
    top = c + V((rnd.uniform(-0.3, 0.3), 0, h))
    cyl(name + '_t', c, top, 0.22 * size, 0.12 * size, toon('bark_' + trunk, trunk, nz=0.1), seg=8)
    for k in range(2):
        a = rnd.uniform(0, 6.28); b = top + V((math.cos(a) * h * 0.25, math.sin(a) * 0.3, -h * 0.15))
        cyl(name + '_b%d' % k, top - V((0, 0, h * 0.25)), b, 0.08 * size, 0.04 * size, toon('bark_' + trunk, trunk), seg=6)
    cloud(name + '_c', top - V((0, 0, h * 0.12)), h * 0.42 * size, toon('leaf_' + leaf, leaf, hi=leaf_hi, nz=0.3, nsc=1.5, thr=0.5), seed=seed, n=n, flat=0.75, spread=0.6)

def pine(name, c, h, seed, trunk='#4a3226', leaf='#3a5a48'):
    c = V(c); rnd = random.Random(seed)
    cyl(name + '_t', c, c + V((0, 0, h)), 0.2, 0.06, toon('bark_' + trunk, trunk), seg=8)
    m = toon('pine_' + leaf, leaf, nz=0.2, nsc=1.2, thr=0.5)
    for k in range(5):
        z = h * (0.35 + 0.14 * k); w = h * (0.42 - 0.07 * k) * rnd.uniform(0.85, 1.1)
        sphere('%s_l%d' % (name, k), c + V((rnd.uniform(-0.2, 0.2) * w, 0, z)), w, m, sc=(1, 0.8, 0.28), sub=2, smooth=False, disp=0.25, seed=seed + k)

def dead_tree(name, c, h, seed, col='#3a2a2a', depth=4):
    rnd = random.Random(seed); m = toon('dead_' + col, col, nz=0.1)
    def br(p, d, L, r, lv):
        q = p + d * L; cyl('%s_%d_%d' % (name, lv, rnd.randint(0, 10 ** 6)), p, q, r, r * 0.65, m, seg=6, smooth=False)
        if lv <= 0: return
        for k in range(2 if lv < depth else 3):
            nd = (d + V((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.1, 0.5)))).normalized()
            br(q, nd, L * rnd.uniform(0.55, 0.75), r * 0.62, lv - 1)
    br(V(c), V((0.1, 0, 1)).normalized(), h * 0.45, h * 0.05, depth)

def grass(name, c, area, n, h, col, seed=0, lean=0.2):
    """草丛：一簇三角叶片（单网格，平涂+描边）"""
    rnd = random.Random(seed); vs = []; f = []
    for k in range(n):
        p = V(c) + V((rnd.uniform(-area[0], area[0]), rnd.uniform(-area[1], area[1]), 0))
        hh = h * rnd.uniform(0.5, 1.2); w = hh * 0.07; a = rnd.uniform(0, 6.28); lx = rnd.uniform(-lean, lean) * hh
        b = len(vs); dx = V((math.cos(a) * w, math.sin(a) * w, 0))
        vs += [p - dx, p + dx, p + V((lx, 0, hh))]; f.append((b, b + 1, b + 2))
    return mkobj(name, vs, f, toon('grass_' + col, col, nz=0.1, thr=0.4), recalc=False)

def banner(name, p, h, w, len_, col, pole='#3a2a20', seed=0, tatter=True):
    p = V(p); cyl(name + '_pole', p, p + V((0, 0, h)), 0.06, 0.05, toon('pole_' + pole, pole), seg=8)
    nx, ny = 12, 6; vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx; v = j / ny
            x = u * len_; z = h - v * w - u * 0.15 * len_
            y = 0.25 * math.sin(u * 5 + seed) * u
            if tatter and i == nx: x -= 0.3 * abs(noise.noise(V((j * 0.9, seed, 0)))) * len_
            vs.append(p + V((x, y, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mkobj(name, vs, f, toon('ban_' + col, col, nz=0.15), smooth=True, recalc=False)

def sky_plane():
    """天空：挂在相机前 900 的大面片，按屏幕坐标(Window)上色：竖向渐变 + 日/月盘 + 星点 + 星云带。"""
    cam = S.camera; lens = cam.data.lens
    dist = 1800; hw = dist * 18 / lens * 1.1; hh = hw * RES[1] / RES[0] * 1.1
    m = bpy.data.materials.new('sky'); nt, N, L = _nodes(m)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Window'], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'B_SPLINE'
    st = SP['sky']; cr.elements[0].position = st[0][0]; cr.elements[0].color = hx(st[0][1])
    cr.elements[1].position = st[-1][0]; cr.elements[1].color = hx(st[-1][1])
    for pos, col in st[1:-1]:
        el = cr.elements.new(pos); el.color = hx(col)
    L.new(sep.outputs['Y'], ramp.inputs[0]); col = ramp.outputs[0]
    asp = RES[0] / RES[1]
    # 屏幕方坐标
    sx = N.new('ShaderNodeMath'); sx.operation = 'MULTIPLY'; sx.inputs[1].default_value = asp; L.new(sep.outputs['X'], sx.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0], cmb.inputs[0]); L.new(sep.outputs['Y'], cmb.inputs[1])
    sq = cmb.outputs[0]
    if SP.get('nebula'):
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
        nz.inputs['Distortion'].default_value = 0.6; L.new(sq, nz.inputs['Vector'])
        r2 = N.new('ShaderNodeValToRGB'); c2 = r2.color_ramp; c2.interpolation = 'CONSTANT'
        c2.elements[0].position = 0; c2.elements[0].color = (0, 0, 0, 1)
        c2.elements[1].position = 0.56; c2.elements[1].color = (0.18, 0.18, 0.18, 1)
        ee = c2.elements.new(0.64); ee.color = (0.36, 0.36, 0.36, 1)
        L.new(nz.outputs['Fac'], r2.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SCREEN'
        L.new(r2.outputs[0], mx.inputs['Factor']); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = hx(SP['nebula'])
        col = mx.outputs[2]
    if SP.get('galaxy'):
        # 斜贯天幕的银河带：到一条斜线的距离 + 噪声
        rot = N.new('ShaderNodeVectorRotate'); rot.rotation_type = 'Z_AXIS'; rot.inputs['Angle'].default_value = D(-24)
        rot.inputs['Center'].default_value = (asp / 2, 0.62, 0); L.new(sq, rot.inputs['Vector'])
        s2 = N.new('ShaderNodeSeparateXYZ'); L.new(rot.outputs[0], s2.inputs[0])
        ab = N.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; ab.inputs[1].default_value = 0.62; L.new(s2.outputs['Y'], ab.inputs[0])
        ab2 = N.new('ShaderNodeMath'); ab2.operation = 'ABSOLUTE'; L.new(ab.outputs[0], ab2.inputs[0])
        nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 5; nz2.inputs['Detail'].default_value = 8; L.new(sq, nz2.inputs['Vector'])
        ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.12; L.new(nz2.outputs['Fac'], ad.inputs[0]); L.new(ab2.outputs[0], ad.inputs[2])
        r3 = N.new('ShaderNodeValToRGB'); c3 = r3.color_ramp; c3.interpolation = 'CONSTANT'
        c3.elements[0].position = 0; c3.elements[0].color = (0.85, 0.85, 0.85, 1)
        c3.elements[1].position = 0.12; c3.elements[1].color = (0.5, 0.5, 0.5, 1)
        e3 = c3.elements.new(0.2); e3.color = (0.22, 0.22, 0.22, 1); e4 = c3.elements.new(0.3); e4.color = (0, 0, 0, 1)
        L.new(ad.outputs[0], r3.inputs[0])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'SCREEN'
        L.new(r3.outputs[0], mx.inputs['Factor']); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = hx('#e8d8ff')
        col = mx.outputs[2]
    if SP.get('stars', 0) > 0:
        for (sc, th, br) in ((140, 0.035, 1.0), (60, 0.05, 1.0), (25, 0.045, 1.0)):
            vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = sc; L.new(sq, vo.inputs['Vector'])
            # 稀疏：用 voronoi 随机色剔除
            spc = N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], spc.inputs[0])
            keep = N.new('ShaderNodeMath'); keep.operation = 'LESS_THAN'; keep.inputs[1].default_value = min(0.9, 0.22 * SP['stars'])
            L.new(spc.outputs[0], keep.inputs[0])
            lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = th * (0.6 + 0.4 * SP['stars'] / 2)
            L.new(vo.outputs['Distance'], lt.inputs[0])
            ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L.new(keep.outputs[0], ml.inputs[0]); L.new(lt.outputs[0], ml.inputs[1])
            # 越靠近地平线越少
            hz = N.new('ShaderNodeMapRange'); hz.clamp = True; hz.inputs[1].default_value = SP['horizon']; hz.inputs[2].default_value = SP['horizon'] + 0.25
            L.new(sep.outputs['Y'], hz.inputs[0])
            ml2 = N.new('ShaderNodeMath'); ml2.operation = 'MULTIPLY'; L.new(ml.outputs[0], ml2.inputs[0]); L.new(hz.outputs[0], ml2.inputs[1])
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            L.new(ml2.outputs[0], mx.inputs['Factor']); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = hx('#f4f6ff')
            col = mx.outputs[2]
    for kk in ('sun', 'moon'):
        if SP.get(kk):
            b = SP[kk]; cen = (b['x'] * asp, b['y'], 0)
            ds = N.new('ShaderNodeVectorMath'); ds.operation = 'DISTANCE'; ds.inputs[1].default_value = cen; L.new(sq, ds.inputs[0])
            r4 = N.new('ShaderNodeValToRGB'); c4 = r4.color_ramp; c4.interpolation = 'CONSTANT'
            c4.elements[0].position = 0; c4.elements[0].color = (1, 1, 1, 1)
            c4.elements[1].position = b['r']; c4.elements[1].color = (0.32, 0.32, 0.32, 1)
            e5 = c4.elements.new(b['r'] * 1.5); e5.color = (0.16, 0.16, 0.16, 1)
            e6 = c4.elements.new(b['r'] * 2.6); e6.color = (0.07, 0.07, 0.07, 1)
            e7 = c4.elements.new(b['r'] * 4.5); e7.color = (0, 0, 0, 1)
            L.new(ds.outputs['Value'], r4.inputs[0])
            # 光晕层
            g1 = N.new('ShaderNodeMath'); g1.operation = 'MULTIPLY'; g1.inputs[1].default_value = 1.0; L.new(r4.outputs[0], g1.inputs[0])
            mh = N.new('ShaderNodeMix'); mh.data_type = 'RGBA'; mh.blend_type = 'SCREEN'; mh.clamp_factor = True
            L.new(g1.outputs[0], mh.inputs['Factor']); L.new(col, mh.inputs[6]); mh.inputs[7].default_value = hx(b['halo'])
            # 盘面
            gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.9; L.new(r4.outputs[0], gt.inputs[0])
            md = N.new('ShaderNodeMix'); md.data_type = 'RGBA'
            L.new(gt.outputs[0], md.inputs['Factor']); L.new(mh.outputs[2], md.inputs[6]); md.inputs[7].default_value = hx(b['c'])
            col = md.outputs[2]
    L.new(col, e.inputs['Color']); L.new(e.outputs[0], o.inputs[0])
    layer('far')
    ob = mkobj('sky', [V((-hw, -hh, 0)), V((hw, -hh, 0)), V((hw, hh, 0)), V((-hw, hh, 0))], [(0, 1, 2, 3)], m, nofs=True, recalc=False)
    ob.parent = cam; ob.location = (0, 0, -dist)
    layer('mid')
    return ob

def edge(frac, y, z=None):
    """相机视野内的 x：frac=±1 为画面左右边缘（在深度 y 处）"""
    cam = S.camera; dist = y - cam.location.y
    return frac * dist * 18 / cam.data.lens

def camera(loc, look, lens=30, shift_y=0.0):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.clip_end = 5000; cd.clip_start = 0.1; cd.shift_y = shift_y
    cam = bpy.data.objects.new('cam', cd); S.collection.objects.link(cam); S.camera = cam
    cam.location = loc; d = V(look) - V(loc); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    return cam

# ================ 场景 ================
_here = os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P') + 1])) if '-P' in sys.argv else '.'
for _fn in ('xs_scene_sets.py', 'xs_scene_props.py'):
    _p = os.path.join(_here, _fn)
    if os.path.exists(_p): exec(compile(open(_p, encoding='utf-8').read(), _p, 'exec'))

LINEW = {'far': 1.1, 'mid': 2.0, 'fg': 3.0}
def render_layers(layers):
    for ly in layers:
        for ob in OBJS:
            ob.hide_render = (ob.get('L', 'mid') != ly)
        S.render.film_transparent = (ly != 'far')
        lc = SP['line'] if ly != 'far' else cmix(SP['line'], SP['fog'], 0.45)
        LS.linestyle.color = hx(lc)[:3]; LS.linestyle.thickness = LINEW[ly] * SCALE
        S.render.filepath = os.path.join(OUT, '%s_%s.png' % (SCENE, ly))
        bpy.ops.render.render(write_still=True)
        print('WROTE', S.render.filepath)

if PROP:
    build_prop(PROP)
    S.render.film_transparent = True; LS.linestyle.color = hx(SP['line'])[:3]; LS.linestyle.thickness = 2.0 * RES[0] / 1200
    S.render.filepath = os.path.join(OUT, 'prop_%s.png' % PROP); bpy.ops.render.render(write_still=True); print('WROTE', S.render.filepath)
else:
    build_scene(SCENE)
    sky_plane()
    render_layers(['far', 'mid', 'fg'] if LAYERS == 'all' else LAYERS.split(','))
    with open(os.path.join(OUT, '%s_light.json' % SCENE), 'w') as f:
        json.dump(dict(scene=SCENE, name=SP['name'], char_light=[round(x, 3) for x in LIGHT], light_txt=SP['light_txt'],
                       key=SP['key'], rim=SP['rim'], amb=SP['amb'], fog=SP['fog'], line=SP['line'], atmo=SP.get('atmo', []),
                       cam=dict(loc=list(S.camera.location), lens=S.camera.data.lens), res=RES), f, ensure_ascii=False, indent=1)
