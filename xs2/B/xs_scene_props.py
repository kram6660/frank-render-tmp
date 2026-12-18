# xs_scene_props.py — 关键道具（与人物同一 toon 着色 + Freestyle 描边，透明底 PNG）；由 xs_scene.py exec 载入
# 光：道具模式用人物同款 LIGHT(-0.45,-0.75,0.55)（左前上）；入场景时人物路/合成按场景 light.json 再调色

def ribbon(name, pts, w, mat, twist=0.0, nofs=False, taper=True):
    """沿折线的扁带（草叶/飘带）：宽 w，法向朝 -Y 再绕切线扭转"""
    vs = []; f = []; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(V((0, -1, 0)))
        if side.length < 1e-4: side = V((1, 0, 0))
        side.normalize(); side = Matrix.Rotation(twist * i / n, 3, t) @ side
        ww = w * ((1 - i / (n - 1)) ** 0.7 if taper else 1)
        vs += [p - side * ww * 0.5, p + side * ww * 0.5]
    for i in range(n - 1):
        f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return mkobj(name, vs, f, mat, smooth=True, nofs=nofs, recalc=False)

def curve_pts(p0, p1, bend, n=12, wob=0.0, seed=0):
    p0, p1 = V(p0), V(p1); out = []
    for i in range(n):
        t = i / (n - 1); p = p0.lerp(p1, t) + V(bend) * math.sin(math.pi * t) * 0.5 + V(bend) * t * t * 0.5
        if wob: p += V((noise.noise(V((t * 3, seed, 0))) * wob, 0, 0))
        out.append(p)
    return out

def prop_windknot():
    camera((0, -7, 1.2), (0, 0, 1.15), lens=50)
    mg = toon('wk_grass', '#8ab85a', shade='#5a8a4a', hi='#c8e08a', thr=0.42, hthr=0.85, nz=0.05)
    mg2 = toon('wk_grass2', '#b8c86a', shade='#7a9a4a', thr=0.42, hthr=1, nz=0.05)
    rnd = random.Random(3)
    for k in range(9):
        a = (k - 4) * 0.11; top = V((math.sin(a) * 1.6 + rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), 2.3 + rnd.uniform(-0.2, 0.3)))
        pts = [V((0.03 * (k - 4), 0, 0)).lerp(V((0, 0, 1.0)), t / 5) for t in range(6)] + [V((0, 0, 1.0)).lerp(top, t / 7) + V((math.sin(a) * 0.3 * math.sin(math.pi * t / 7), 0, 0)) for t in range(1, 8)]
        ribbon('wk_b%d' % k, pts, 0.11, mg if k % 3 else mg2, twist=0.6 * (1 if k % 2 else -1))
    # 结：两个交叉草环 + 绕扎 + 两条飘尾（风吹）
    mk = toon('wk_knot', '#d8c060', shade='#a08a40', hi='#fff0a0', thr=0.42, hthr=0.82)
    torus('wk_k1', (0, -0.02, 1.05), 0.2, 0.045, mk, seg=40, rs=8, rot=(D(90), D(35), 0))
    torus('wk_k2', (0, -0.04, 1.05), 0.2, 0.045, mk, seg=40, rs=8, rot=(D(90), D(-35), 0))
    for j in range(5):
        torus('wk_wrap%d' % j, (0, 0, 0.82 + j * 0.06), 0.1, 0.022, mk, seg=24, rs=6, rot=(D(4 * (j % 2)), 0, 0))
    for s in (-1, 1):
        pts = curve_pts((0.05 * s, -0.05, 1.0), (s * 1.25, -0.2, 0.55 + 0.25 * s), (s * 0.2, 0, 0.35), n=12, wob=0.08, seed=s)
        ribbon('wk_tail%d' % s, pts, 0.09, mk, twist=1.5)
    # 底部短须根
    for k in range(5):
        cyl('wk_r%d' % k, (0, 0, 0.05), (0.18 * (k - 2), 0, -0.3), 0.02, 0.008, toon('wk_root', '#a08a6a'), seg=5)

def prop_starboard():
    camera((0, -7.6, 6.2), (0, 0.4, 0.2), lens=40)
    board('pb', (0, 0, 0.6), 4.0, base='#1e2458', line='#8ab8ff', rim='#e0c060')
    stones_on_board('pbs', (0, 0, 0.6), 4.0 / 18, ('#14142a', '#f4f4ff'), 26, seed=11, r=0.09)
    mw = toon('pb_leg', '#3a2a4a')
    for sx in (-1, 1):
        for sy in (-1, 1): cyl('pb_l%d%d' % (sx, sy), (sx * 1.9, sy * 1.9, 0), (sx * 1.9, sy * 1.9, 0.2), 0.18, 0.14, mw, seg=10)
    for k, (x, col) in enumerate(((-2.9, '#14142a'), (2.9, '#f4f4ff'))):  # 棋罐
        lathe('pb_jar%d' % k, (x, -1.2, 0), [(0.3, 0), (0.48, 0.25), (0.45, 0.5), (0.3, 0.6), (0, 0.6)], toon('pb_jar', '#7a5a3a', hthr=0.85), seg=20)
        for j in range(3):
            sphere('pb_js%d_%d' % (k, j), (x + (j - 1) * 0.12, -1.25 + 0.05 * j, 0.66), 0.09, toon('stone_' + col, col, hi=cmix(col, '#ffffff', 0.55), hthr=0.8), sc=(1, 1, 0.45), sub=2)
    halo('pb_h', (0, 0.6, 0.8), 4.2, '#8ab8ff', 0.18, 2.4)

def prop_wisdom_gu():
    camera((-4.2, -4.0, 1.8), (0, 0.55, 0.1), lens=50)
    mb = toon('wg_body', '#7ad8c0', shade='#3a8a8a', hi='#d8fff0', thr=0.42, hthr=0.8, nz=0.05)
    mgd = toon('wg_gold', '#e8c060', shade='#a07a30', hi='#fff4c0', thr=0.4, hthr=0.8)
    for k in range(5):  # 体节
        sphere('wg_s%d' % k, (0, 0.05 * k, -0.05 - 0.02 * k), 0.36 - 0.05 * k, mb, sc=(1, 1.1, 0.8), sub=3)
        OBJS[-1].location = (0, 0, 0)
        torus('wg_band%d' % k, (0, 0.05 * k, -0.05 - 0.02 * k), 0.36 - 0.05 * k, 0.025, mgd, seg=32, rs=6, rot=(D(90), 0, 0))
        OBJS[-1].location = (0, 0.33 * k - 0.0, 0) if False else (0, 0, 0)
    # 实际体节沿 +y 往后、+z 抬（用 location 偏移保持描边）
    for k in range(5):
        for nm in ('wg_s%d' % k, 'wg_band%d' % k):
            bpy.data.objects[nm].location = (0, 0.32 * k, 0.06 * k)
    sphere('wg_head', (0, -0.38, 0.06), 0.3, mb, sc=(1.05, 0.9, 0.9), sub=3)
    for s in (-1, 1):
        sphere('wg_eye%d' % s, (s * 0.16, -0.6, 0.14), 0.085, toon('wg_eye', '#2a2a5a', hi='#ffffff', thr=0.3, hthr=0.75), sub=2)
        cyl('wg_ant%d' % s, (s * 0.1, -0.55, 0.3), (s * 0.45, -0.85, 0.85), 0.02, 0.012, mgd, seg=5)
        sphere('wg_antt%d' % s, (s * 0.45, -0.85, 0.85), 0.05, emis('wg_glow', '#fff0a0'))
        for j in range(3):  # 足
            cyl('wg_leg%d%d' % (s, j), (s * 0.25, 0.2 * j - 0.1, -0.15), (s * 0.55, 0.2 * j - 0.2, -0.45), 0.025, 0.018, mgd, seg=5)
        # 翅（半透明发光）
        nx = 10; vs = [V((s * 0.15, 0.0, 0.3))]
        for i in range(nx + 1):
            th = 2 * math.pi * i / nx; root = V((s * 0.15, 0.0, 0.3)); tip = V((s * 1.25, 0.85, 0.7)); ax = tip - root
            perp = V((-ax.y, ax.x * 0.3, 0.25)).normalized() * 0.32
            vs.append(root + ax * (0.5 - 0.5 * math.cos(th)) + perp * math.sin(th) * (0.6 + 0.4 * (1 - math.cos(th)) / 2))
        f = [(0, i + 1, i + 2) for i in range(nx - 1)]
        mkobj('wg_wing%d' % s, vs, f, emis('wg_wing', '#bff0ff', alpha=0.55), nofs=False, recalc=False)
    # 九转：九道金环环绕
    for k in range(9):
        torus('wg_ring%d' % k, (0, 0.6, 0.15), 1.35 + 0.035 * k, 0.012, emis('wg_ring', '#ffe08a'), seg=96, rs=5, rot=(D(72), D(-18), D(20 * k)), nofs=True)
    halo('wg_h', (0, 0.9, 0.15), 2.2, '#9affe8', 0.28, 2.2)

def prop_tower():
    camera((0, -62, 14), (3, 22, 15), lens=50)
    tower('pt', (3, 22, 0), tiers=8, r0=3.4, th=3.2)

def prop_fate_gu():
    camera((0, -4.6, 3.2), (0, 0.3, 0.15), lens=50)
    mb = toon('fg_body', '#5a3a7a', shade='#2a1a40', hi='#a88ad8', thr=0.42, hthr=0.82)
    sphere('fg_thx', (0, 0, 0.1), 0.3, mb, sc=(0.9, 1.2, 0.85), sub=3)
    sphere('fg_abd', (0, 0.55, 0.0), 0.32, mb, sc=(0.8, 1.6, 0.75), sub=3)
    sphere('fg_head', (0, -0.38, 0.14), 0.2, mb, sub=2)
    for s in (-1, 1):
        for up, (sz, rot) in enumerate(((1.15, 15), (0.8, -30))):
            nx = 12; vs = [V((s * 0.15, 0.1, 0.2))]
            for i in range(nx + 1):
                a = D(-80 + 160 * i / nx); r = sz * (0.75 + 0.25 * math.cos(a * 2))
                vs.append(V((s * (0.15 + r * math.cos(a) * 1.0), 0.1 + r * math.sin(a) * 0.5 + (0.3 if up else 0), 0.2 + r * math.sin(a) * (0.45 if not up else -0.3) + 0.15)))
            f = [(0, i + 1, i + 2) for i in range(nx)]
            mkobj('fg_w%d%d' % (s, up), vs, f, toon('fg_wing', '#7a4aa0', shade='#3a2258', hi='#c8a8f0', thr=0.4, hthr=0.86, nz=0.2, nsc=3), recalc=False)
        disc('fg_eye%d' % s, (s * 0.75, -0.02, 0.62), 0.17, toon('fg_eyes', '#e84a6a', thr=0.3, hthr=1, glow=False), seg=24, rot=(D(90), 0, 0))
        disc('fg_eyp%d' % s, (s * 0.75, -0.03, 0.62), 0.08, emis('fg_eyp', '#ffe0e8'), seg=16, rot=(D(90), 0, 0), nofs=True)
        cyl('fg_ant%d' % s, (s * 0.08, -0.5, 0.28), (s * 0.4, -0.75, 0.75), 0.018, 0.01, mb, seg=5)
    # 宿命红线：几条弯曲细线向四方延伸
    mr = emis('fg_thread', '#ff3a4a')
    rnd = random.Random(5)
    for k in range(7):
        a = rnd.uniform(0, 6.28); end = V((math.cos(a) * 2.2, rnd.uniform(-0.4, 0.6), math.sin(a) * 1.2 - 0.2))
        pts = curve_pts((0, 0.5, 0), end, (rnd.uniform(-0.5, 0.5), 0, rnd.uniform(-0.6, 0.6)), n=16)
        for i in range(len(pts) - 1):
            cyl('fg_t%d_%d' % (k, i), pts[i], pts[i + 1], 0.012, 0.012, mr, seg=4, smooth=False, nofs=True)
    halo('fg_h', (0, 0.6, 0.2), 2.0, '#c84aff', 0.25, 2.2)

def prop_qifruit():
    camera((0, -5, 0.8), (0, 0, 0.35), lens=55)
    mf = toon('qf_fruit', '#ffb8a8', shade='#e87a80', hi='#ffe8d8', thr=0.4, hthr=0.93, nz=0.03)
    me = toon('qf_fruit2', '#ffe090', shade='#f0a060', thr=0.44, hthr=1, nz=0.05)
    # 桃形：两半球 + 尖
    ob = sphere('qf_body', (0, 0, 0.35), 0.48, mf, sc=(1.0, 0.92, 1.0), sub=4)
    me_ = ob.data
    for v in me_.vertices:
        p = v.co - V((0, 0, 0.35)); crease = math.exp(-(p.x / 0.08) ** 2) * 0.06 * (1 if p.y < 0 else 0.5)
        tip = max(0, p.z / 0.48) ** 4 * 0.22
        v.co = V((p.x, p.y + crease, p.z + tip)) + V((0, 0, 0.35))
    sphere('qf_blush', (0.18, -0.25, 0.22), 0.26, me, sc=(1, 0.6, 1.1), sub=2); OBJS[-1].hide_render = True
    cyl('qf_twig', (0, 0.05, 0.78), (-0.35, 0.1, 1.15), 0.04, 0.03, toon('qf_twig', '#6a4a3a'), seg=6)
    ml = toon('qf_leaf', '#7ac06a', shade='#4a8a4a', hi='#b8e8a0', thr=0.42, hthr=0.86)
    for s, (dx, dz) in enumerate(((0.45, 0.15), (-0.55, 0.05))):
        pts = curve_pts((dx * 0.2 - 0.05, 0.0, 0.8), (dx, -0.1, 0.8 + dz), (0, -0.1, 0.25), n=10)
        ribbon('qf_leaf%d' % s, pts, 0.32, ml, taper=False)
        o = OBJS[-1]
        for i, v in enumerate(o.data.vertices):
            k = i // 2; t = k / 9; v.co = pts[k].lerp(v.co, math.sin(math.pi * min(1, t * 1.05)) ** 0.8)
    # 气旋
    for k in range(3):
        torus('qf_qi%d' % k, (0, 0, 0.4 + 0.15 * k), 0.75 - 0.08 * k, 0.012, emis('qf_qi', '#ffe8a0'), seg=64, rs=5, rot=(D(78 + 6 * k), D(15 * k - 15), D(30 * k)), nofs=True)
    halo('qf_h', (0, 0.4, 0.4), 1.6, '#ffd890', 0.32, 2.0)

def prop_starshield():
    camera((0, -7, 0.6), (0, 0, 0.0), lens=50)
    R = 1.8; M = (D(90), 0, 0)
    disc('ss_face', (0, 0, 0), R, emis('ss_face', '#9ac8ff', alpha=0.35), seg=6, rot=M, nofs=True)
    disc('ss_face2', (0, 0.01, 0), R * 0.72, emis('ss_face2', '#c8e0ff', alpha=0.25), seg=6, rot=M, nofs=True)
    mg = toon('ss_rim', '#f0d070', shade='#a8803a', hi='#fff8d0', thr=0.42, hthr=0.8)
    pts = [V((R * math.cos(2 * math.pi * i / 6 + math.pi / 2), 0, R * math.sin(2 * math.pi * i / 6 + math.pi / 2))) for i in range(6)]
    for i in range(6):
        cyl('ss_e%d' % i, pts[i], pts[(i + 1) % 6], 0.07, 0.07, mg, seg=8)
        sphere('ss_c%d' % i, pts[i], 0.13, mg, sub=2)
    # 星宿连线
    rnd = random.Random(8); st = [V((rnd.uniform(-1.1, 1.1), -0.02, rnd.uniform(-1.1, 1.1))) for _ in range(9)]
    ml = emis('ss_line', '#ffffff')
    for i in range(8):
        cyl('ss_l%d' % i, st[i], st[i + 1], 0.012, 0.012, ml, seg=4, smooth=False, nofs=True)
    for i, p in enumerate(st):
        sphere('ss_s%d' % i, p + V((0, -0.02, 0)), 0.06 + 0.03 * (i % 3 == 0), emis('ss_star', '#fffbe8'))
        halo('ss_sh%d' % i, p + V((0, -0.05, 0)), 0.3, '#ffffff', 0.4, 2.0)
    sphere('ss_core', (0, -0.05, 0), 0.22, mg, sub=2)
    halo('ss_h', (0, 0.3, 0), 2.6, '#7ab0ff', 0.3, 2.0)

def prop_lifedeath_gate():
    camera((0, -16, 3.2), (0, 0, 3.4), lens=45)
    ms = toon('ld_stone', '#7a7088', shade='#3a3448', hi='#b8b0c8', thr=0.45, hthr=0.88, nz=0.2, nsc=1.5)
    for s in (-1, 1):
        box('ld_pil%d' % s, (s * 3.0, 0, 3.0), (1.0, 1.0, 6.0), ms, bevel=0.06)
        box('ld_pb%d' % s, (s * 3.0, 0, 0.3), (1.5, 1.5, 0.6), ms, bevel=0.05)
        box('ld_pt%d' % s, (s * 3.0, 0, 6.1), (1.3, 1.3, 0.3), ms)
    box('ld_lint', (0, 0, 6.6), (8.6, 1.2, 0.7), ms, bevel=0.06)
    roof_hip('ld_roof', (0, 0, 6.95), 4.3, 0.8, 0.9, toon('ld_tile', '#2a2a3a', lines=('X', 3, 0.15, 0.5)), lift=0.35, over=1.15, thick=0.15)
    box('ld_plq', (0, -0.62, 5.6), (2.4, 0.1, 0.9), toon('ld_plq', '#1a1a24'))
    box('ld_plqb', (0, -0.64, 5.6), (2.7, 0.06, 1.1), toon('ld_gold', '#d8b050'))
    # 门内：阴阳涡（左白右黑，S 形分界）
    nseg = 64; cz = 2.9; R = 2.35
    for half, col in ((0, '#f4f0ff'), (1, '#16121e')):
        vs = [V((0, 0.05, cz))]
        for i in range(nseg + 1):
            a = math.pi / 2 + math.pi * i / nseg + (math.pi if half else 0)
            vs.append(V((R * math.cos(a), 0.05, cz + R * math.sin(a))))
        f = [(0, i + 1, i + 2) for i in range(nseg)]
        mkobj('ld_yy%d' % half, vs, f, emis('ld_yy%d' % half, col), nofs=True, recalc=False)
    for k, (dz, col) in enumerate(((R / 2, '#f4f0ff'), (-R / 2, '#16121e'))):
        disc('ld_yb%d' % k, (0, 0.03, cz + dz), R / 2, emis('ld_yy%d' % (1 - k if False else k), col), seg=48, rot=(D(90), 0, 0), nofs=True)
        disc('ld_yd%d' % k, (0, 0.02, cz + dz), R / 7, emis('ld_dot%d' % k, ('#16121e', '#f4f0ff')[k]), seg=24, rot=(D(90), 0, 0), nofs=True)
    torus('ld_ring', (0, 0, cz), R + 0.05, 0.08, toon('ld_gold', '#d8b050'), seg=96, rs=8, rot=(D(90), 0, 0))
    halo('ld_h', (0, 0.4, cz), 4.0, '#c8b8ff', 0.25, 2.0)

def prop_talisman():
    camera((0, -5, 0.0), (0, 0, 0.0), lens=55)
    # 符纸：竖长条，微卷
    nx, ny = 6, 20; vs = []; f = []; W, H = 0.55, 2.2
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5; v = j / ny - 0.5
            vs.append(V((u * W * 2 + 0.06 * math.sin(v * 3), 0.12 * math.sin(v * 2.5 + 0.5) + 0.05 * u * u, v * H)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    mkobj('tl_paper', vs, f, toon('tl_paper', '#f4dc8a', shade='#d8b060', hi='#fff4c8', thr=0.4, hthr=0.9, nz=0.08, nsc=4), smooth=True, recalc=False)
    # 朱砂符文：马善政毛笔字体（OFL）竖排「敕令 / 画道 / 殺」+ 底部回旋笔；无字体时退回程序笔画
    mr = toon('tl_ink', '#d8282a', shade='#a01818', thr=0.3, hthr=1, glow=False)
    fp = os.path.join(_here, 'MaShanZheng-Regular.ttf')
    def py(z): return 0.12 * math.sin(z / H * 2.5 + 0.5) - 0.03
    if os.path.exists(fp):
        fnt = bpy.data.fonts.load(fp)
        for k, (ch, z, sz) in enumerate((('敕', 0.86, 0.3), ('令', 0.58, 0.3), ('画', 0.18, 0.5), ('道', -0.28, 0.5), ('殺', -0.78, 0.56))):
            cu = bpy.data.curves.new('tl_c%d' % k, 'FONT'); cu.body = ch; cu.font = fnt; cu.size = sz; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
            cu.materials.append(mr); ob = bpy.data.objects.new('tl_c%d' % k, cu); S.collection.objects.link(ob); tag(ob, nofs=True)
            ob.location = (0.0, py(z) - 0.01, z); ob.rotation_euler = (D(90) - 0.25 * math.cos(z / H * 2.5 + 0.5), 0, 0)
    else:
        strokes = [[V((0, 0, 0.95)), V((0.02, 0, 0.5)), V((-0.03, 0, -0.2)), V((0.0, 0, -0.95))]]
        for si, st in enumerate(strokes):
            for i2 in range(len(st) - 1):
                a_, b_ = st[i2].copy(), st[i2 + 1].copy(); a_.y = py(a_.z); b_.y = py(b_.z); cyl('tl_s%d_%d' % (si, i2), a_, b_, 0.04, 0.04, mr, seg=6)
    # 印章 + 灵光
    box('tl_seal', (0.33, py(-1.0) - 0.01, -1.0), (0.18, 0.02, 0.18), toon('tl_seal', '#b81e28', glow=False))
    halo('tl_h', (0, 0.3, 0), 1.9, '#ff6a4a', 0.25, 2.0)
    for k in range(3):
        torus('tl_q%d' % k, (0, 0, 0), 0.9 + 0.12 * k, 0.008, emis('tl_q', '#ffb070'), seg=64, rs=4, rot=(D(85), D(10 * k - 10), D(40 * k)), nofs=True)

PROPS = dict(windknot=prop_windknot, starboard=prop_starboard, wisdom_gu=prop_wisdom_gu, tower=prop_tower, fate_gu=prop_fate_gu,
             qifruit=prop_qifruit, starshield=prop_starshield, lifedeath_gate=prop_lifedeath_gate, talisman=prop_talisman)

def build_prop(k):
    if k == 'flametest':
        camera((0, -6, 1.0), (0, 0, 1.0), lens=40)
        flame('ft', (-1.2, 0, 0), 1.7, 0.55, seed=31); flame('ft2', (1.2, 0, 0), 2.0, 1.0, seed=7, lean=0.3); return
    random.seed(2); PROPS[k]()
