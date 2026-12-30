# gm2_scene_props.py — 诡秘之主 gm2 道具（props_head + gm1 道具原样 + props_gm2.py）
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


# ======================= 商心慈篇道具（同 toon 着色 + Freestyle，透明底） =======================
def pcam(h, cz, lens=50, tilt=12, cx=0.0):
    d = 0.6 * h * lens / 18.0; a = D(tilt)
    camera((cx, -d * math.cos(a), cz + d * math.sin(a)), (cx, 0, cz), lens=lens)

INK = '#1e1618'

# ======================= 诡秘之主 gm1 道具（同 toon 着色 + Freestyle，透明底） =======================
INK = '#1a1614'

def newspaper_geo(n, s=1.0):
    """《廷根先驱报》慈善版：竖立局部（朝 -y，宽 3.0 高 2.1），微弯纸面 + 报头 + 中文大标题 + 版画插图 + 栏线"""
    W, H = 3.0 * s, 2.1 * s; nx, ny = 16, 10; vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5; v = j / ny - 0.5
            vs.append(V((u * W, 0.03 * math.sin(u * 6.0) + 0.06 * (u * 2) ** 4, v * H)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    mkobj(n + '_paper', vs, f, toon('newsprint', '#e8e0cc', shade='#bdb39a', thr=0.3, hthr=1, nz=0.04, nsc=3), smooth=True, recalc=False)
    ink = emis('np_ink', INK); grey = emis('np_grey', '#8a8476'); red = emis('np_red', '#8a1e1a')
    y0 = -0.07 * s
    glyph(n + '_mast', 'The Tingen Herald', (0, y0, H * 0.4), 0.24 * s, ink, font='serif')
    box(n + '_ml1', (0, y0 + 0.02, H * 0.31), (W * 0.92, 0.005, 0.012 * s), ink)
    box(n + '_ml2', (0, y0 + 0.02, H * 0.285), (W * 0.92, 0.005, 0.006 * s), ink)
    glyph(n + '_date', 'No. 1349  ·  CHARITY  ·  ONE PENNY', (0, y0, H * 0.3 - 0.012 * s), 0.05 * s, ink, font='serif')
    glyph(n + '_sec', '慈善版', (-W * 0.36, y0, H * 0.2), 0.13 * s, red, font='cjkb')
    glyph(n + '_hl', '德维尔爵士再捐巨款', (0.12 * s, y0, H * 0.2), 0.2 * s, ink, font='cjkb')
    glyph(n + '_hl2', '新孤儿院落成  救济粮发放全城', (0.12 * s, y0, H * 0.105), 0.095 * s, ink, font='cjk')
    # 版画插图（左）：孤儿院立面线刻
    px, pz, pw, ph = -W * 0.26, -H * 0.12, W * 0.38, H * 0.42
    box(n + '_pic', (px, y0 + 0.01, pz), (pw, 0.004, ph), emis('np_pic', '#d4ccb6'))
    for (dx, dz, ww, hh) in ((0, -0.1, 0.8, 0.5), (0, 0.22, 0.95, 0.04), (0, 0.32, 0.4, 0.2)):
        box('%s_pb%.2f' % (n, dz), (px + dx * s, y0, pz + dz * s), (ww * s, 0.004, hh * s), emis('np_inkl', '#3a342e'))
    for q in range(5): box('%s_pw%d' % (n, q), (px + (-0.3 + q * 0.15) * s, y0 - 0.002, pz - 0.08 * s), (0.07 * s, 0.004, 0.14 * s), emis('np_pic', '#d4ccb6'))
    for q in range(9): box('%s_ph%d' % (n, q), (px, y0 + 0.004, pz - ph / 2 + 0.02 * s + q * 0.02 * s), (pw * 0.95, 0.003, 0.004 * s), emis('np_hatch', '#b8b09a'))
    glyph(n + '_cap', '爵士与孤儿们（版画）', (px, y0, pz - ph / 2 - 0.05 * s), 0.05 * s, ink, font='cjk')
    # 正文栏（右）：灰条模拟铅字 + 小标题
    for c_ in range(3):
        cx = W * (0.02 + c_ * 0.16) + 0.02 * s
        box('%s_col%d' % (n, c_), (cx + 0.075 * s, y0 + 0.01, -H * 0.12), (0.003 * s, 0.004, H * 0.5), grey)
        for r in range(22):
            if r in (0, 11):
                box('%s_sub%d_%d' % (n, c_, r), (cx, y0, H * 0.12 - r * 0.026 * s), (0.12 * s, 0.004, 0.016 * s), ink); continue
            ww = 0.135 * s if r % 7 != 6 else 0.07 * s
            box('%s_ln%d_%d' % (n, c_, r), (cx - (0.135 * s - ww) / 2, y0, H * 0.12 - r * 0.026 * s), (ww, 0.004, 0.008 * s), grey)
    box(n + '_fold', (0, y0 + 0.02, -H * 0.42), (W * 0.96, 0.004, 0.004 * s), emis('np_fold', '#a8a08a'))
    glyph(n + '_quote', '“他的善行足以立一座圣人庙”', (0, y0, -H * 0.46), 0.07 * s, ink, font='cjk')

def pocket_watch_geo(n, s=1.0, open_lid=True, chain=True):
    """金怀表（朝 -y）：表壳 + 白珐琅盘 + 罗马数字 + 指针 + 表冠/表环 + 开盖 + 表链"""
    mg = m_gold('#e0b040'); R = 0.5 * s
    lathe(n + '_case', (0, 0, 0), [(0.0, -0.08 * s), (R * 0.9, -0.07 * s), (R, -0.02 * s), (R, 0.03 * s), (R * 0.9, 0.07 * s), (0.0, 0.08 * s)], mg, seg=40)
    OBJS[-1].rotation_euler = (D(90), 0, 0)
    disc(n + '_dial', (0, -0.082 * s, 0), R * 0.86, toon('dial', '#f6f0e0', hthr=1, thr=0.3), seg=40, rot=(D(90), 0, 0))
    torus(n + '_bez', (0, -0.085 * s, 0), R * 0.9, 0.025 * s, mg, seg=40, rs=6, rot=(D(90), 0, 0))
    ink = emis('pw_ink', '#1a1614')
    for k, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = math.pi / 2 - 2 * math.pi * k / 12
        glyph('%s_n%d' % (n, k), t, (R * 0.68 * math.cos(a), -0.09 * s, R * 0.68 * math.sin(a)), 0.085 * s, ink, font='serif')
    for k in range(60):
        a = 2 * math.pi * k / 60; L = 0.04 if k % 5 == 0 else 0.018
        box('%s_tk%d' % (n, k), (0, 0, 0), (0.008 * s, 0.002, L * s), ink); ob = OBJS[-1]; ob.rotation_euler = (0, math.pi / 2 - a, 0); ob.location = (R * 0.82 * math.cos(a), -0.088 * s, R * 0.82 * math.sin(a))
    for (nm, ang, L, w) in (('h', D(-60), 0.28, 0.03), ('m', D(110), 0.4, 0.02)):
        box('%s_%s' % (n, nm), (0, -0.095 * s, 0), (w * s, 0.004, L * s), emis('pw_hand', '#1a2440'))
        ob = OBJS[-1]; ob.data.transform(Matrix.Translation((0, 0, L * s / 2))); ob.rotation_euler = (0, ang, 0)
    disc(n + '_sub', (0, -0.087 * s, -R * 0.42), R * 0.16, toon('dial2', '#ece4d0', hthr=1), seg=24, rot=(D(90), 0, 0))
    sphere(n + '_pin', (0, -0.1 * s, 0), 0.025 * s, mg, sub=1)
    cyl(n + '_stem', (0, 0, R), (0, 0, R + 0.1 * s), 0.04 * s, 0.04 * s, mg, seg=10)
    cyl(n + '_crown', (0, 0, R + 0.1 * s), (0, 0, R + 0.18 * s), 0.07 * s, 0.07 * s, mg, seg=14)
    torus(n + '_bow', (0, 0, R + 0.3 * s), 0.14 * s, 0.025 * s, mg, seg=24, rs=6, rot=(D(90), 0, 0))
    if open_lid:
        lathe(n + '_lid', (0, 0, 0), [(0.0, 0), (R * 0.98, 0.0), (R, 0.04 * s), (0, 0.05 * s)], mg, seg=40)
        OBJS[-1].rotation_euler = (D(90), 0, D(-70)); OBJS[-1].location = (-R * 1.0, 0.25 * s, 0)
        torus(n + '_lidr', (0, 0, 0), R * 0.7, 0.012 * s, toon('engr', '#b88a2a'), seg=32, rs=4, rot=(D(90), 0, D(-70))); OBJS[-1].location = (-R * 1.0, 0.2 * s, 0)
    if chain:
        for k in range(22):
            t = k / 21; p = V((R * 0.15 + t * 1.3 * s, 0, R + 0.4 * s - 0.9 * s * math.sin(math.pi * t * 0.9) * 0.6 - t * 0.3 * s))
            torus('%s_ch%d' % (n, k), p, 0.035 * s, 0.01 * s, mg, seg=10, rs=4, rot=(D(90) if k % 2 else 0, 0, D(30)))
        sphere(n + '_fob', V((R * 0.15 + 1.3 * s, 0, R + 0.1 * s)), 0.07 * s, mg, sub=2)

def p_newspaper():
    pcam(2.6, 0, tilt=4, lens=50)
    newspaper_geo('np', 1.0)

def p_pocket_watch():
    pcam(1.6, 0.25, tilt=6, lens=50, cx=0.25)
    pocket_watch_geo('pw', 0.85)

def p_money_bag():
    """装满零钞的粗布钱袋：鼓胀袋身 + 束口麻绳 + 袋口露出的镑钞与硬币"""
    pcam(1.9, 0.72, tilt=14)
    mc = toon('sackc', '#b8a07a', nz=0.25, nsc=2.5, hthr=1, thr=0.44)
    lathe('mb_body', (0, 0, 0), [(0.0, 0), (0.55, 0.02), (0.72, 0.18), (0.7, 0.45), (0.55, 0.75), (0.3, 1.0), (0.17, 1.1), (0.0, 1.1)], mc, seg=32, sy=0.85)
    ob = OBJS[-1]; md = ob.modifiers.new('ss', 'SUBSURF'); md.levels = md.render_levels = 1
    md = ob.modifiers.new('dp', 'DISPLACE'); tx = bpy.data.textures.new('mbtx', 'CLOUDS'); tx.noise_scale = 0.22; md.texture = tx; md.strength = 0.14; md.mid_level = 0.5
    for k in range(9):  # 束口褶
        a = 2 * math.pi * k / 9
        cyl('mb_fold%d' % k, (0.12 * math.cos(a), 0.12 * math.sin(a), 1.02), (0.3 * math.cos(a), 0.3 * math.sin(a), 1.38), 0.05, 0.08, mc, seg=6)
    lathe('mb_neck', (0, 0, 1.06), [(0.16, 0), (0.0, 0.02)], mc, seg=16)
    torus('mb_rope', (0, 0, 1.15), 0.2, 0.035, toon('rope', '#8a7050'), seg=24, rs=6)
    ribbon('mb_rt', [V((0.18, -0.1, 1.15)), V((0.32, -0.18, 1.0)), V((0.38, -0.2, 0.78))], 0.05, toon('rope', '#8a7050'), taper=False)
    mn = toon('note', '#d8d0a8', hthr=1, nz=0.05); mn2 = toon('note2', '#a8b898', hthr=1)
    for k in range(6):
        a = -0.6 + k * 0.24
        box('mb_n%d' % k, (0.08 * math.sin(k * 2), 0.03 * math.cos(k), 1.38 + 0.04 * k), (0.32, 0.01, 0.2), (mn, mn2)[k % 2], rot=0)
        piv(OBJS[-1]).rotation_euler = (D(10 * k), D(a * 30), D(20 * k))
    mg = m_gold('#d8b040'); ms = toon('silver', '#c8c8cc', hthr=0.75)
    for k in range(7):
        cyl('mb_c%d' % k, (-0.55 + 0.18 * k, -0.45 + 0.05 * (k % 3), 0.0), (-0.55 + 0.18 * k, -0.45 + 0.05 * (k % 3), 0.025), 0.07, 0.07, (mg, ms)[k % 2], seg=20)
    for k, (x, z) in enumerate(((-0.2, 0.4), (0.15, 0.62), (0.3, 0.25))):
        box('mb_patch%d' % k, (x, -0.62 + 0.05 * abs(x), z), (0.16, 0.02, 0.12), toon('mbp', '#9a805a'), rot=0.1 * k)

def p_cash_pile():
    """零钞堆：成捆镑钞 + 苏勒/便士硬币摞（金/银/铜）"""
    pcam(1.6, 0.3, tilt=30)
    mn = toon('note', '#d8d0a8', hthr=1, nz=0.05); mb = toon('band', '#8a2a1e')
    for k, (x, y, z, r) in enumerate(((-0.35, 0.1, 0, 0.1), (0.2, 0.15, 0, -0.15), (-0.1, 0.05, 0.12, 0.3), (0.35, -0.2, 0, 0.5))):
        box('cp_bd%d' % k, (x, y, z + 0.06), (0.6, 0.3, 0.12), mn, rot=r)
        box('cp_bb%d' % k, (x, y, z + 0.06), (0.08, 0.32, 0.125), mb, rot=r)
        glyph('cp_bl%d' % k, '£1', (x - 0.18 * math.cos(r), y - 0.18 * math.sin(r), z + 0.13), 0.07, emis('cp_ink', '#3a4a2a'), rot=(0, 0, r), font='serif')
    mg, ms, mc = m_gold('#d8b040'), toon('silver', '#c8c8cc', hthr=0.75), toon('copper', '#b86a3a', hthr=0.8)
    for k, (x, y, n, m) in enumerate(((-0.55, -0.3, 6, mg), (-0.3, -0.38, 9, ms), (0.0, -0.4, 5, mc), (0.6, 0.2, 7, ms), (0.15, -0.55, 3, mg))):
        for q in range(n): cyl('cp_s%d_%d' % (k, q), (x + 0.006 * math.sin(q * 3), y, q * 0.022), (x + 0.006 * math.sin(q * 3), y, q * 0.022 + 0.02), 0.075, 0.075, m, seg=20)
    for k in range(10):
        rr = random.Random(k); x_, y_ = rr.uniform(-0.8, 0.8), rr.uniform(-0.75, -0.45); cyl('cp_l%d' % k, (x_, y_, 0), (x_, y_, 0.02), 0.07, 0.07, (mg, ms, mc)[k % 3], seg=18)

def p_revolver():
    """维多利亚左轮（侧面，枪口朝右）：八角枪管 + 凹槽转轮 + 击锤 + 扳机护圈 + 胡桃木握把"""
    pcam(1.9, 0.05, tilt=0, lens=50, cx=0.3)
    mst = toon('gunsteel', '#3a3e48', hthr=0.72, thr=0.42); mbl = toon('gunblue', '#2a2e38', hthr=0.75)
    lathe('rv_bar', (0, 0, 0), [(0.06, 0), (0.055, 0.85), (0.0, 0.85)], mst, seg=8, smooth=False); OBJS[-1].rotation_euler = (0, D(90), 0); OBJS[-1].location = (0.28, 0, 0.18)
    box('rv_rib', (0.7, 0, 0.245), (0.86, 0.03, 0.03), mst)
    box('rv_sight', (1.1, 0, 0.27), (0.03, 0.02, 0.05), mst)
    cyl('rv_rod', (0.32, 0, 0.09), (0.9, 0, 0.09), 0.025, 0.025, mst, seg=8)
    cyl('rv_cyl', (0.0, 0, 0.12), (0.3, 0, 0.12), 0.16, 0.16, mbl, seg=18)
    for k in range(3): box('rv_fl%d' % k, (0.15, -0.16, 0.06 + k * 0.06), (0.22, 0.02, 0.025), toon('gunfl', '#1a1c22'))
    box('rv_frame', (0.0, 0, 0.12), (0.42, 0.12, 0.36), mst, bevel=0.03)
    box('rv_top', (0.05, 0, 0.3), (0.5, 0.1, 0.06), mst)
    vs = [V((-0.32, 0, 0.0)), V((-0.12, 0, 0.0)), V((-0.32, 0, -0.55)), V((-0.55, 0, -0.5))]
    ob = mkobj('rv_grip', [v + V((0, -0.07, 0)) for v in vs] + [v + V((0, 0.07, 0)) for v in vs], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
               toon('walnut', '#6a3a1e', lines=('Z', 14, 0.08, 0.4)))
    ob.modifiers.new('bv', 'BEVEL').width = 0.03
    box('rv_back', (-0.2, 0, 0.12), (0.16, 0.11, 0.3), mst)
    lathe('rv_ham', (0, 0, 0), [(0.03, 0), (0.025, 0.12), (0.05, 0.15), (0.0, 0.16)], mst, seg=8); OBJS[-1].rotation_euler = (0, D(-40), 0); OBJS[-1].location = (-0.25, 0, 0.28)
    torus('rv_guard', (-0.05, 0, -0.08), 0.12, 0.018, mst, seg=24, rs=4, rot=(D(90), 0, 0)); piv(OBJS[-1]).scale = (1.2, 1, 0.9)
    cyl('rv_trig', (-0.05, 0, 0.0), (-0.1, 0, -0.12), 0.018, 0.012, mst, seg=6)
    for k in range(2): sphere('rv_scr%d' % k, (-0.32 + 0.08 * k, -0.075, -0.2 - 0.15 * k), 0.02, m_gold('#c8a040'), sub=1)

def p_mirror_frame():
    """镜框特写（椭圆镀金框，镜面暗冷蓝，中央留空给鬼影 fx）"""
    pcam(2.9, 0, tilt=0, lens=50)
    wall_mirror('mf', (0, 0, 0), rx=1.0, rz=1.3, frame='#c8962e', glass='#2e3a54')

def p_cheval_mirror():
    pcam(2.4, 1.05, tilt=6)
    cheval('cm', (0, 0, 0), h=2.1, w=0.9)

def p_porcelain_plate():
    pcam(1.4, 0.3, tilt=35)
    plate_stack('pp_s', (-0.3, 0.15, 0), n=7, r=0.3)
    plate('pp_p', (0.38, -0.05, 0.35), 0.34, rot=(D(70), 0, D(-10)), rim='#2a4a8a')
    for k in range(3):
        torus('pp_flw%d' % k, (0.38 + (k - 1) * 0.1, -0.13 + (k - 1) * 0.0, 0.38 + 0.05 * (k % 2)), 0.04, 0.012, emis('pdeco_#2a4a8a', '#2a4a8a'), seg=12, rs=4, rot=(D(-20), 0, 0))

def p_glaze_bucket():
    pcam(1.4, 0.35, tilt=22)
    bucket('gb', (0, 0, 0), r=0.38, h=0.55, col='#7a6a58', fill='#efe6cc')
    for k in range(2): torus('gb_hp%d' % k, (0, 0, 0.12 + 0.3 * k), 0.36 + 0.03 * k, 0.018, m_iron(), seg=24, rs=4)
    cyl('gb_ld', (0.15, 0.05, 0.4), (0.45, -0.15, 0.95), 0.025, 0.025, m_wood('#6a4a30'), seg=6)
    lathe('gb_ldc', (0.12, 0.07, 0.36), [(0.0, 0), (0.1, 0.02), (0.12, 0.08), (0.0, 0.08)], toon('tin', '#8a8a88', hthr=0.8), seg=12)
    for k in range(3): sphere('gb_drip%d' % k, (0.38 * math.cos(-1 + k * 0.4), 0.38 * math.sin(-1 + k * 0.4) - 0.0, 0.5 - 0.06 * k), 0.04, toon('fill_#efe6cc', '#efe6cc', hthr=0.9, nz=0.05), sc=(0.6, 0.6, 1.6), sub=1)

def p_lead_bucket():
    """铅白粉桶：木桶满装白粉 + 铁勺 + 「WHITE LEAD」烙字 + 地上洒粉"""
    pcam(1.7, 0.5, tilt=20)
    barrel('lb', (0, 0, 0), r=0.48, h=1.0, col='#7a6448', top='#f4f4ee')
    glyph('lb_t', 'WHITE LEAD', (0, -0.5, 0.55), 0.1, emis('lb_ink', '#2a1a10'), font='serif')
    glyph('lb_t2', 'No. 1  Pb', (0, -0.5, 0.4), 0.08, emis('lb_ink', '#2a1a10'), font='serif')
    lathe('lb_scoop', (0.25, -0.1, 1.0), [(0.0, 0), (0.12, 0.02), (0.14, 0.12), (0.0, 0.1)], toon('tin', '#8a8a88', hthr=0.8), seg=12)
    cyl('lb_sh', (0.3, -0.1, 1.08), (0.55, -0.25, 1.3), 0.02, 0.02, m_wood('#5a3a22'), seg=6)
    for k in range(4): sphere('lb_sp%d' % k, (-0.5 + 0.3 * k, -0.55 - 0.05 * k, 0), 0.14, toon('powder', '#f4f4f0', hthr=1, nz=0.1), sc=(1.4, 1, 0.25), sub=2, disp=0.2, seed=k)

def p_black_bread():
    pcam(1.0, 0.1, tilt=28)
    box('bb_board', (0.05, 0, -0.03), (1.3, 0.75, 0.05), m_wood('#8a6a48'))
    bread('bb', (-0.15, 0.08, 0), 1.25, rot=0.2)
    for k in range(2):
        box('bb_sl%d' % k, (0.38 + 0.16 * k, -0.12 - 0.05 * k, 0.016 + 0.03 * k), (0.2, 0.3, 0.03), toon('bb_crumb', '#7a5a3e', nz=0.2, nsc=8), rot=0.3 + 0.2 * k, bevel=0.01)
        box('bb_cr%d' % k, (0.38 + 0.16 * k, -0.12 - 0.05 * k, 0.012 + 0.03 * k), (0.22, 0.32, 0.026), toon('bread_#4a2e1e', '#4a2e1e'), rot=0.3 + 0.2 * k)
    for k in range(5): sphere('bb_crumbs%d' % k, (0.1 + 0.08 * k, -0.3 + 0.03 * (k % 2), 0.0), 0.015, toon('bb_crumb', '#7a5a3e'), sub=1)

def p_carriage():
    """豪华马车侧面整体（车门白鸽纹章、双马、车夫）：宽幅，可平移 fg 道具。车头朝右。"""
    camera((1.3, -16, 1.6), (1.3, 0, 1.6), lens=50)
    carriage('cr', (-0.3, 0, 0), s=1.0)

def p_dove_crest():
    pcam(2.6, 0, tilt=0, lens=50)
    dove_crest('dc', (0, 0, 0), 1.0)
    for sd in (-1, 1):  # 月桂枝（盾两侧下半圈）
        for k in range(7):
            a = D(-100 - k * 16) if sd < 0 else D(-80 + k * 16)
            p_ = V((math.cos(a) * 1.08, -0.02, math.sin(a) * 1.08))
            sphere('dc_lf%d_%d' % (sd, k), (0, 0, 0), 0.09, toon('laurel', '#c8a040', thr=0.4), sc=(1.6, 0.3, 0.6), sub=1); ob = OBJS[-1]; ob.rotation_euler = (0, -a + math.pi / 2, 0); ob.location = p_

def p_sickbed():
    pcam(2.7, 0.5, tilt=16)
    j = grp()
    mi = toon('enamel', '#e8e8e4', hthr=0.9)
    for i in (-1, 1):
        for jj in (-1, 1): cyl('sb_p%d%d' % (i, jj), (i * 0.5, jj * 1.05, 0), (i * 0.5, jj * 1.05, 1.1 if jj > 0 else 0.8), 0.03, 0.03, mi, seg=6)
    for jj in (-1, 1):
        cyl('sb_t%d' % jj, (-0.5, jj * 1.05, 1.1 if jj > 0 else 0.8), (0.5, jj * 1.05, 1.1 if jj > 0 else 0.8), 0.03, 0.03, mi, seg=6)
        for q in range(5): cyl('sb_s%d%d' % (jj, q), (-0.33 + q * 0.165, jj * 1.05, 0.45), (-0.33 + q * 0.165, jj * 1.05, 1.1 if jj > 0 else 0.8), 0.014, 0.014, mi, seg=4, smooth=False)
    box('sb_m', (0, 0, 0.55), (1.0, 2.0, 0.18), toon('sheet_#f0eee8', '#f0eee8', hthr=0.9), bevel=0.04)
    box('sb_bl', (0, -0.3, 0.66), (1.06, 1.3, 0.06), toon('clbl', '#c8ccd0'), bevel=0.02)
    sphere('sb_pl', (0, 0.72, 0.7), 0.3, toon('sheet_#f0eee8', '#f0eee8', hthr=0.9), sc=(1.4, 0.7, 0.4), sub=2)
    grp_xf(j, Matrix.Rotation(D(-60), 4, 'Z'))

def p_crutch():
    pcam(2.2, 1.0, tilt=4)
    mw = m_wood('#8a6440')
    for sd in (-1, 1): cyl('cu_r%d' % sd, (0, 0, 0.6), (sd * 0.13, 0, 1.85), 0.025, 0.025, mw, seg=8)
    cyl('cu_l', (0, 0, 0.0), (0, 0, 0.62), 0.03, 0.028, mw, seg=8)
    cyl('cu_tip', (0, 0, -0.05), (0, 0, 0.05), 0.04, 0.035, toon('rubber', '#1a1a1a'), seg=8)
    cyl('cu_top', (-0.18, 0, 1.88), (0.18, 0, 1.88), 0.05, 0.05, toon('cutop', '#5a3a22'), seg=10); OBJS[-1].rotation_euler = (0, 0, 0)
    sphere('cu_pad', (0, 0, 1.92), 0.1, toon('rag', '#8a7a6a', nz=0.3), sc=(2.2, 0.8, 0.6), sub=2)
    cyl('cu_hd', (-0.12, 0, 1.15), (0.12, 0, 1.15), 0.025, 0.025, mw, seg=8)
    sphere('cu_rag', (0, -0.03, 1.15), 0.06, toon('rag', '#8a7a6a', nz=0.3), sc=(1.2, 1, 1.4), sub=2)

def p_excel_screen():
    """显示器 + Excel 表格（人名 / 岗位 / 年薪 / 赔付 300；末行「你 ？？？」红框高亮）"""
    camera((0, -7.0, 1.25), (0, 0, 1.25), lens=50)
    box('xs_mon', (0, 0.06, 1.3), (4.3, 0.12, 2.55), toon('omon', '#1a1c22', hthr=0.85))
    spreadsheet('xs', (0, -0.02, 1.32), w=4.0, h=2.25, hl_row=5)
    cyl('xs_neck', (0, 0.2, 0.0), (0, 0.2, 0.2), 0.12, 0.12, toon('omon', '#1a1c22'), seg=12)
    box('xs_base', (0, 0.2, -0.02), (1.2, 0.6, 0.05), toon('omon', '#1a1c22'))
    sphere('xs_led', (1.9, -0.01, 0.1), 0.02, emis('led', '#3aff8a'), sub=1)

def p_excel_sheet():
    """全屏 Excel 表格（无显示器边框，16:9 宽幅）"""
    camera((0, -10.0, 0), (0, 0, 0), lens=50)
    spreadsheet('xf', (0, 0, 0), w=6.4, h=3.6, hl_row=5)

def p_gas_lamp():
    pcam(4.6, 2.1, tilt=4)
    gaslamp('pg', (0, 0, 0), h=3.8, lit=True, glow_r=1.0, alpha=0.3)

def p_orphan_bread_basket():
    pcam(1.2, 0.2, tilt=26)
    lathe('ob_bsk', (0, 0, 0), [(0.32, 0), (0.48, 0.3), (0.0, 0.3)], toon('basket', '#a07a48', lines=('Z', 14, 0.18, 0.5)), seg=24)
    torus('ob_rim', (0, 0, 0.3), 0.48, 0.03, toon('basket2', '#8a6438'), seg=24, rs=5)
    for q in range(5): bread('ob_br%d' % q, (-0.2 + 0.1 * q, (-1) ** q * 0.12, 0.25 + 0.05 * (q % 2)), 0.8, rot=q * 0.7)


# ---------------- 第二批：按 D/asset_needs.json props key 补齐 ----------------
def _paper(n, W, H, col='#ece2c8', curl=0.04):
    nx, ny = 10, 12; vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5; v = j / ny - 0.5
            vs.append(V((u * W, curl * math.sin(v * 3 + 0.5) + 0.5 * curl * (2 * u) ** 2, v * H)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mkobj(n, vs, f, toon('paper_' + col, col, shade=cmul(col, '#a89a80', 0.9), thr=0.3, hthr=1, nz=0.05, nsc=3), smooth=True, recalc=False)

def _textlines(n, x0, x1, z0, nrow, dz, y=-0.08, col='#7a7466', w=0.01, seed=0):
    rr = random.Random(seed); m = emis('tl_' + col, col)
    for r in range(nrow):
        L = (x1 - x0) * (rr.uniform(0.55, 1.0) if r % 5 == 4 else 1.0)
        box('%s_%d' % (n, r), (x0 + L / 2, y, z0 - r * dz), (L, 0.004, w), m)

def p_contract():
    """十苏勒卖身契：雇佣契约（标题、条款灰线、周薪十苏勒红圈、手印/叉签名、火漆印）"""
    pcam(2.4, 0, tilt=2, lens=50)
    _paper('ct_p', 1.6, 2.1, col='#e8dcbc')
    ink = emis('ct_ink', '#1e1814'); red = emis('ct_red', '#9a1e1a')
    glyph('ct_t', '雇佣契约', (0, -0.09, 0.8), 0.22, ink, font='cjkb')
    glyph('ct_t2', 'DEWELL & CO.  ·  CONTRACT OF SERVICE', (0, -0.09, 0.66), 0.045, ink, font='serif')
    _textlines('ct_l1', -0.62, 0.62, 0.5, 6, 0.06, seed=1)
    glyph('ct_w', '周薪：十苏勒', (-0.2, -0.09, 0.05), 0.15, ink, font='cjkb')
    torus('ct_ring', (-0.25, -0.1, 0.05), 1.0, 0.012, red, seg=40, rs=4, rot=(D(90), 0, 0)); piv(OBJS[-1]).scale = (0.55, 1, 0.14)
    glyph('ct_r', '严重头疼者须离岗，当日不计薪', (0, -0.09, -0.12), 0.06, ink, font='cjk')
    _textlines('ct_l2', -0.62, 0.62, -0.25, 6, 0.06, seed=2)
    glyph('ct_sg', '立约人：', (-0.45, -0.09, -0.72), 0.06, ink, font='cjk')
    for s_ in (-1, 1): cyl('ct_x%d' % s_, (-0.15, -0.09, -0.64 + s_ * 0.06), (0.05, -0.09, -0.64 - s_ * 0.06), 0.008, 0.008, ink, seg=4, smooth=False)
    box('ct_sl', (-0.05, -0.085, -0.76), (0.4, 0.004, 0.006), ink)
    lathe('ct_seal', (0, 0, 0), [(0.0, 0), (0.13, 0.0), (0.15, 0.02), (0.12, 0.04), (0.0, 0.05)], toon('wax', '#a01c1c', hthr=0.85), seg=18); ob = OBJS[-1]; ob.rotation_euler = (D(90), 0, 0); ob.location = (0.48, -0.06, -0.7)
    sphere('ct_thumb', (0.15, -0.085, -0.68), 0.05, emis('ct_thumbc', '#a83a30', alpha=0.6), sc=(0.8, 0.1, 1.1), sub=2, nofs=True)

def _book(n, lt, rt, ll, rl):
    mb = toon('bookcv', '#4a2418', hthr=0.9)
    box(n + '_cv', (0, 0.05, 0), (2.5, 0.06, 1.7), mb, bevel=0.03)
    for s_ in (-1, 1):
        nx = 10; vs = []; f = []
        for j in range(2):
            for i in range(nx + 1):
                u = i / nx; x = s_ * u * 1.18; y = -0.05 - 0.12 * math.sin(math.pi * (1 - u) * 0.5) * (1 - u) + 0.02 * u
                vs.append(V((x, y, -0.8 + 1.6 * j)))
        f = [(i, i + 1, nx + 2 + i, nx + 1 + i) for i in range(nx)]
        mkobj('%s_pg%d' % (n, s_), vs, f, toon('page', '#efe6cc', shade='#c8b890', thr=0.3, hthr=1), smooth=True, recalc=False)
    ink = emis('bk_ink', '#2a2018')
    glyph(n + '_lt', lt, (-0.6, -0.1, 0.6), 0.16, ink, font='cjkb'); glyph(n + '_rt', rt, (0.6, -0.1, 0.6), 0.16, ink, font='cjkb')
    for side, lines in ((-1, ll), (1, rl)):
        for r, (a, b) in enumerate(lines):
            glyph('%s_a%d_%d' % (n, side, r), a, (side * 0.6 - 0.46, -0.1, 0.38 - r * 0.17), 0.1, ink, font='cjk', align='LEFT')
            glyph('%s_b%d_%d' % (n, side, r), b, (side * 0.6 + 0.46, -0.1, 0.38 - r * 0.17), 0.1, emis('bk_red', '#8a1e1a') if ('300' in b or '=' in b) else ink, font='cjk', align='RIGHT')
            box('%s_rl%d_%d' % (n, side, r), (side * 0.6, -0.095, 0.3 - r * 0.17), (0.96, 0.003, 0.004), emis('bk_rule', '#b8a888'))
    box(n + '_rib', (0.05, -0.11, -0.3), (0.03, 0.004, 1.0), toon('ribbon', '#8a1e1a'))

def p_charity_ledger():
    pcam(2.1, 0, tilt=8, lens=50)
    _book('cl', '慈善基金', '支出', [('孤儿院', '200 镑'), ('救济粮', '80 镑'), ('报纸鸣谢', '15 镑'), ('工人医疗', '0 镑'), ('防尘设备', '——')],
          [('安葬费垫付', '3 镑'), ('海莉叶家属', '300 镑'), ('', ''), ('合计', '598 镑')])

def p_ledger():
    pcam(2.1, 0, tilt=8, lens=50)
    _book('lg', '赔偿核算', '海莉叶', [('年薪', '26 镑'), ('× 年限', '10 年'), ('小计', '260 镑'), ('凑整', '= 300 镑')], [('工龄', '2 年'), ('岗位', '上釉'), ('死因', '头疼'), ('结清', '300 镑')])

def p_banknotes():
    """扇形镑钞（鲁恩镑）：纸币扇开 + 纸带捆"""
    pcam(1.6, 0.2, tilt=10)
    for k in range(9):
        a = D(-40 + k * 10)
        j = grp()
        box('bn_%d' % k, (0, 0, 0.42), (0.56, 0.01, 0.84), toon('bn_' + ('a' if k % 2 else 'b'), ('#d8d0a8', '#c8d4b0')[k % 2], hthr=1, nz=0.05))
        box('bn_f%d' % k, (0, -0.007, 0.42), (0.46, 0.004, 0.74), emis('bn_fr', '#7a8a5a'))
        box('bn_i%d' % k, (0, -0.009, 0.42), (0.42, 0.004, 0.7), emis('bn_in', '#d0d4b0'))
        glyph('bn_t%d' % k, '£1', (0, -0.012, 0.66), 0.09, emis('bn_ink', '#3a4a2a'), font='serif')
        disc('bn_o%d' % k, (0, -0.012, 0.36), 0.1, emis('bn_ov', '#8a9a6a'), seg=20, rot=(D(90), 0, 0))
        glyph('bn_b%d' % k, 'BANK OF LOEN', (0, -0.012, 0.16), 0.04, emis('bn_ink', '#3a4a2a'), font='serif')
        grp_xf(j, Matrix.Translation((0, k * 0.008, 0)) @ Matrix.Rotation(a, 4, 'Y'))
    box('bn_band', (0, -0.05, 0.12), (0.2, 0.06, 0.08), toon('band', '#8a2a1e'))

def _coin(n, c, r, mat, face=True, txt=None, up=True):
    c = V(c)
    cyl(n, c, c + V((0, 0, 0.025 * r / 0.08)), r, r, mat, seg=28)
    torus(n + '_rim', c + V((0, 0, 0.026 * r / 0.08)), r * 0.9, r * 0.05, mat, seg=28, rs=4)
    if face: sphere(n + '_bust', c + V((0, 0, 0.026 * r / 0.08)), r * 0.42, mat, sc=(0.8, 1, 0.12), sub=2)

def p_coins():
    pcam(1.4, 0.15, tilt=38)
    mg = m_gold('#d8b040'); ms = toon('silver', '#c8c8cc', hthr=0.75); mc = toon('copper', '#b86a3a', hthr=0.8)
    rr = random.Random(5)
    for k, (x, y, n, m) in enumerate(((-0.35, 0.1, 8, mg), (0.0, 0.2, 12, mg), (0.3, 0.05, 6, ms), (-0.1, -0.15, 4, mg))):
        for q in range(n): cyl('co_s%d_%d' % (k, q), (x + 0.008 * math.sin(q * 3), y, q * 0.022), (x + 0.008 * math.sin(q * 3), y, q * 0.022 + 0.02), 0.08, 0.08, m, seg=24)
    for k in range(14):
        _coin('co_l%d' % k, (rr.uniform(-0.65, 0.65), rr.uniform(-0.5, -0.2), 0), 0.08, (mg, mg, ms, mc)[k % 4])

def p_pound_coin():
    """金镑特写：正面头像 + 铭文"""
    pcam(1.3, 0, tilt=0, lens=50)
    mg = m_gold('#e0b848')
    cyl('pc', (0, 0.06, 0), (0, -0.06, 0), 0.6, 0.6, mg, seg=48)
    torus('pc_rim', (0, -0.06, 0), 0.56, 0.035, mg, seg=48, rs=6, rot=(D(90), 0, 0))
    sphere('pc_bust', (0, -0.07, 0.05), 0.26, toon('gold2', '#c89a30', thr=0.4, hthr=0.8), sc=(0.75, 0.15, 1.0), sub=3)
    sphere('pc_neck', (0, -0.065, -0.25), 0.22, toon('gold2', '#c89a30', thr=0.4, hthr=0.8), sc=(1.1, 0.12, 0.5), sub=2)
    for k, ch in enumerate('LOEN · ONE POUND · '):
        a = math.pi * 0.95 - 2 * math.pi * k / 19
        glyph('pc_t%d' % k, ch, (0.46 * math.cos(a), -0.075, 0.46 * math.sin(a)), 0.07, toon('gold3', '#9a7420', glow=False), rot=(D(90), -(a - math.pi / 2), 0), font='serif')

def p_soli_coins():
    """苏勒（银）+ 便士（铜）零钱：十苏勒 = 一周工资"""
    pcam(1.2, 0.1, tilt=40)
    ms = toon('silver', '#c8c8cc', hthr=0.75); mc = toon('copper', '#b86a3a', hthr=0.8)
    for q in range(6): cyl('sc_s%d' % q, (-0.2 + 0.006 * math.sin(q * 3), 0.1, q * 0.02), (-0.2 + 0.006 * math.sin(q * 3), 0.1, q * 0.02 + 0.018), 0.07, 0.07, ms, seg=24)
    rr = random.Random(3)
    for k in range(4): _coin('sc_l%d' % k, (0.1 + 0.15 * k, rr.uniform(-0.2, 0.15), 0), 0.07, ms)
    for k in range(5): _coin('sc_c%d' % k, (rr.uniform(-0.5, 0.5), rr.uniform(-0.45, -0.25), 0), 0.055, mc, face=False)
    glyph('sc_tx', '10 S', (-0.2, 0.1, 0.13), 0.06, toon('silv2', '#7a7a80', glow=False), rot=(0, 0, 0), font='serif')

def p_cane():
    pcam(2.4, 1.0, tilt=4)
    cyl('cn_s', (0, 0, 0.0), (0.05, 0, 1.85), 0.03, 0.035, toon('ebony', '#1a1416', hthr=0.75), seg=10)
    cyl('cn_f', (0, 0, -0.02), (0, 0, 0.06), 0.035, 0.035, m_gold('#c8a040'), seg=10)
    lathe('cn_k', (0.05, 0, 1.85), [(0.04, 0), (0.06, 0.04), (0.09, 0.12), (0.08, 0.2), (0.0, 0.24)], toon('silverk', '#d0d0d8', hthr=0.7), seg=14)
    cyl('cn_band', (0.048, 0, 1.78), (0.05, 0, 1.85), 0.04, 0.04, toon('silverk', '#d0d0d8', hthr=0.7), seg=12)

def p_apron():
    pcam(2.2, 0, tilt=2)
    mc = toon('apron', '#c8bca4', nz=0.2, nsc=2, hthr=1, lines=('X', 4, 0.1, 0.25))
    drape('ap_sk', -0.6, 0.6, 0.0, -0.95, 0, mc, folds=7)
    drape('ap_bib', -0.3, 0.3, 0.6, 0.0, -0.01, mc, folds=3)
    box('ap_wb', (0, -0.04, 0.0), (1.25, 0.03, 0.08), toon('apron2', '#a89a80'))
    for s_ in (-1, 1):
        ribbon('ap_st%d' % s_, [V((s_ * 0.28, -0.03, 0.6)), V((s_ * 0.33, -0.02, 0.8)), V((s_ * 0.2, 0.0, 1.0))], 0.05, toon('apron2', '#a89a80'), taper=False)
        ribbon('ap_tie%d' % s_, [V((s_ * 0.62, -0.03, 0.0)), V((s_ * 0.78, -0.05, -0.15)), V((s_ * 0.72, -0.06, -0.4))], 0.05, toon('apron2', '#a89a80'))
    box('ap_pk', (0.25, -0.06, -0.3), (0.32, 0.02, 0.28), toon('apron3', '#b8ac94'))
    for k, (x, z, r) in enumerate(((-0.2, -0.5, 0.09), (0.1, 0.25, 0.06), (0.35, -0.7, 0.07))):
        sphere('ap_stain%d' % k, (x, -0.04, z), r, emis('stain', '#d8d4c8', alpha=0.7), sc=(1.3, 0.1, 1), sub=2, nofs=True)
    box('ap_patch', (-0.3, -0.05, -0.2), (0.2, 0.02, 0.18), toon('patch_#8a7a5a', '#8a7a5a'))

def p_door():
    """豪宅大门（双扇实木 + 门楣扇窗 + 白鸽纹章）"""
    pcam(5.6, 2.6, tilt=0)
    mw = m_wood('#3a2014')
    box('dr_fr', (0, 0.05, 1.9), (3.0, 0.2, 3.8), toon('mh_dfr', '#e8e2d4'))
    for s_ in (-1, 1):
        box('dr_l%d' % s_, (s_ * 0.66, -0.06, 1.75), (1.28, 0.1, 3.4), mw)
        for k in range(3): box('dr_p%d%d' % (s_, k), (s_ * 0.66, -0.13, 0.7 + k * 1.05), (0.9, 0.04, 0.8), toon('mh_dpn', '#4a2a1a'))
        torus('dr_kn%d' % s_, (s_ * 0.3, -0.16, 1.8), 0.1, 0.018, m_gold(), seg=20, rs=4, rot=(D(90), 0, 0))
        for k in range(3): box('dr_st%d%d' % (s_, k), (0, -0.3 - 0.3 * k, -0.07 - 0.12 * k), (3.6 + 0.4 * k, 0.3, 0.12), toon('step', '#9a968c'))
    box('dr_fan', (0, -0.02, 3.95), (2.6, 0.05, 0.5), emis('mh_sky', '#c8ccd4'))
    box('dr_ped', (0, -0.1, 4.45), (3.4, 0.35, 0.3), toon('mh_dfr', '#e8e2d4'))
    j = grp(); dove_crest('dr_crest', (0, 0, 0), 0.5); grp_xf(j, Matrix.Translation((0, -0.32, 5.1)))

def p_factory_sign():
    """工厂招牌：铸铁框黑底金字（宽幅）"""
    camera((0, -9.0, 0), (0, 0, 0), lens=50)
    box('fs_b', (0, 0, 0), (5.6, 0.15, 1.9), toon('fs_bg', '#1e2420', hthr=0.9), bevel=0.04)
    for (x, z, w_, h_) in ((0, 0.95, 5.7, 0.08), (0, -0.95, 5.7, 0.08), (-2.83, 0, 0.08, 1.98), (2.83, 0, 0.08, 1.98)): box('fs_f%.1f%.1f' % (x, z), (x, -0.08, z), (w_, 0.08, h_), m_iron())
    gt = toon('fs_gold', '#d8b050', thr=0.4, glow=False)
    glyph('fs_t1', 'DEWELL & CO.', (0, -0.1, 0.45), 0.5, gt, font='serif')
    glyph('fs_t2', 'WHITE LEAD  &  PORCELAIN  WORKS', (0, -0.1, -0.12), 0.25, gt, font='serif')
    glyph('fs_t3', '德维尔铅白与瓷器工厂', (0, -0.1, -0.55), 0.26, gt, font='cjkb')
    for s_ in (-1, 1): j = grp(); dove_crest('fs_cr%d' % s_, (0, 0, 0), 0.32); grp_xf(j, Matrix.Translation((s_ * 2.35, -0.12, 0.1)))

def p_rule_board():
    """工厂守则木牌"""
    pcam(2.6, 0, tilt=0, lens=50)
    box('rb_b', (0, 0, 0), (1.9, 0.08, 2.3), toon('rb_wd', '#6a4a2e', hthr=1, lines=('Z', 6, 0.05, 0.35)), bevel=0.03)
    box('rb_pp', (0, -0.05, -0.05), (1.6, 0.02, 1.85), toon('paper_#e8dcbc', '#e8dcbc', hthr=1))
    ink = emis('ct_ink', '#1e1814'); red = emis('ct_red', '#9a1e1a')
    glyph('rb_t', '工厂守则', (0, -0.07, 0.7), 0.26, ink, font='cjkb')
    for k, t in enumerate(('一、严重头疼者必须离岗', '二、离岗当日不计工钱', '三、迟到一刻钟扣半日', '四、不得私带工料出厂')):
        glyph('rb_l%d' % k, t, (-0.72, -0.07, 0.36 - k * 0.26), 0.12, red if k == 0 else ink, font='cjk', align='LEFT')
    glyph('rb_s', '—— 德维尔工厂 ——', (0.2, -0.07, -0.75), 0.07, ink, font='cjk')
    for s_ in (-1, 1): sphere('rb_n%d' % s_, (s_ * 0.85, -0.06, 1.05), 0.04, m_iron(), sub=1)
    cyl('rb_cord', (-0.85, -0.04, 1.05), (0, -0.04, 1.45), 0.012, 0.012, toon('rope', '#8a7050'), seg=4); cyl('rb_cord2', (0.85, -0.04, 1.05), (0, -0.04, 1.45), 0.012, 0.012, toon('rope', '#8a7050'), seg=4)

def p_glaze_brush():
    pcam(1.6, 0.0, tilt=10)
    j = grp()
    cyl('gb_h', (0, 0, -0.75), (0, 0, 0.25), 0.035, 0.04, m_wood('#8a6440'), seg=10)
    cyl('gb_fr', (0, 0, 0.25), (0, 0, 0.38), 0.05, 0.055, toon('tin', '#8a8a88', hthr=0.8), seg=12)
    lathe('gb_br', (0, 0, 0.38), [(0.055, 0), (0.07, 0.12), (0.05, 0.26), (0.0, 0.3)], toon('bristle', '#c8b894', lines=('X', 30, 0.2, 0.3)), seg=14)
    lathe('gb_gl', (0, 0, 0.5), [(0.065, 0), (0.06, 0.1), (0.0, 0.2)], toon('fill_#efe6cc', '#efe6cc', hthr=0.9, nz=0.05), seg=14)
    grp_xf(j, Matrix.Rotation(D(-35), 4, 'Y'))
    sphere('gb_drop', (0.42, -0.02, 0.32), 0.03, toon('fill_#efe6cc', '#efe6cc', hthr=0.9), sc=(0.7, 0.7, 1.4), sub=1)

def p_grave_cross():
    pcam(2.4, 0.9, tilt=8)
    mw = toon('crosswd', '#6a5a48', lines=('Z', 8, 0.06, 0.35), nz=0.1)
    box('gc_v', (0, 0, 0.9), (0.14, 0.1, 1.9), mw); box('gc_h', (0, 0, 1.45), (0.9, 0.1, 0.14), mw)
    glyph('gc_n', 'HARRIET', (0, -0.06, 1.45), 0.09, emis('gc_ink', '#2a2018'), font='serif')
    glyph('gc_a', '17', (0, -0.06, 1.15), 0.08, emis('gc_ink', '#2a2018'), font='serif')
    sphere('gc_m', (0, 0.2, -0.05), 0.95, toon('mound', '#5a4a38', nz=0.25, nsc=2), sc=(1.0, 0.7, 0.25), sub=3, disp=0.1, seed=2)
    grass('gc_g', (0, 0.1, 0.05), (0.9, 0.4), 40, 0.25, '#6a6a4a', seed=5)
    for k in range(3): sphere('gc_fl%d' % k, (-0.3 + 0.2 * k, -0.35, 0.18), 0.05, toon('wfl', '#e8e4d8'), sub=1)

def p_saint_statue():
    """「能立圣人庙」：白大理石德维尔立像（右手赐福、头顶金色光环）+ 基座铭文"""
    pcam(3.4, 1.55, tilt=4)
    mm = toon('marble', '#ece8e0', nz=0.06, hthr=0.92, thr=0.42)
    box('ss_ped', (0, 0, 0.35), (1.1, 1.1, 0.7), m_stone('#c8c4ba', w=0.6, h=0.35)); box('ss_pt', (0, 0, 0.74), (1.25, 1.25, 0.08), mm)
    glyph('ss_tx', 'SIR DEWELL', (0, -0.56, 0.4), 0.1, emis('ss_ink', '#5a5448'), font='serif')
    glyph('ss_tx2', '慈善之光', (0, -0.56, 0.22), 0.09, emis('ss_ink', '#5a5448'), font='cjkb')
    lathe('ss_coat', (0, 0, 0.78), [(0.38, 0), (0.34, 0.6), (0.3, 1.0), (0.34, 1.3), (0.2, 1.45), (0.0, 1.5)], mm, seg=20, sy=0.7)
    sphere('ss_belly', (0, -0.08, 1.75), 0.3, mm, sc=(1, 0.8, 1.1), sub=2)
    sphere('ss_head', (0, 0, 2.48), 0.2, mm, sc=(0.9, 0.95, 1.1), sub=3)
    sphere('ss_beard', (0, -0.1, 2.33), 0.13, mm, sc=(1, 0.6, 0.8), sub=2)
    cyl('ss_arml', (-0.3, 0, 2.05), (-0.4, -0.05, 1.5), 0.08, 0.07, mm, seg=10)
    cyl('ss_armr', (0.3, 0, 2.05), (0.55, -0.15, 2.45), 0.08, 0.07, mm, seg=10)
    sphere('ss_hand', (0.58, -0.17, 2.55), 0.07, mm, sc=(0.6, 0.4, 1.2), sub=2)
    torus('ss_halo', (0, 0.15, 2.75), 0.3, 0.03, emis('halo_g', '#ffd860'), seg=36, rs=6, rot=(D(80), 0, 0))
    halo('ss_hh', (0, 0.1, 2.7), 0.8, '#ffe08a', 0.35, 2.0)

def p_thermometer():
    pcam(2.0, 0, tilt=0, lens=50)
    box('th_b', (0, 0, 0), (0.42, 0.06, 1.7), m_wood('#6a3a22'), bevel=0.03)
    box('th_s', (0, -0.035, 0.02), (0.32, 0.01, 1.5), toon('th_sc', '#ece4cc', hthr=1))
    cyl('th_t', (0, -0.06, -0.55), (0, -0.06, 0.7), 0.025, 0.025, emis('th_gl', '#d8e4ec', alpha=0.6), seg=10, nofs=True)
    sphere('th_bulb', (0, -0.06, -0.62), 0.05, emis('th_red', '#c81e1e'), sub=2)
    cyl('th_hg', (0, -0.065, -0.6), (0, -0.065, -0.32), 0.012, 0.012, emis('th_red', '#c81e1e'), seg=8)
    ink = emis('ct_ink', '#1e1814')
    for k in range(13):
        z = -0.5 + k * 0.1; box('th_k%d' % k, (-0.08, -0.042, z), (0.08 if k % 2 == 0 else 0.04, 0.003, 0.008), ink)
        if k % 2 == 0: glyph('th_n%d' % k, str(k * 10), (0.1, -0.042, z), 0.045, ink, font='serif')
    glyph('th_u', '°F', (0, -0.042, 0.78), 0.07, ink, font='serif')
    box('th_frost', (0, -0.05, -0.68), (0.34, 0.004, 0.18), emis('frost', '#e8f2ff', alpha=0.5), nofs=True)

def p_white_sheet():
    """白布盖着的人形（停尸）"""
    pcam(1.6, 0.2, tilt=32)
    def zf(x, y):
        inb = 1 if -0.9 < x < 0.78 else math.exp(-((min(abs(x + 0.9), abs(x - 0.78))) / 0.08) ** 2)
        body = 0.34 * math.exp(-(abs(y) / 0.3) ** 3) * inb
        chest = 0.08 * math.exp(-(((x - 0.35) / 0.28) ** 2)) * math.exp(-(y / 0.25) ** 2)
        head = 0.32 * math.exp(-(((x - 0.95) / 0.15) ** 2 + (y / 0.14) ** 2))
        feet = 0.4 * math.exp(-(((x + 0.95) / 0.09) ** 2 + ((abs(y) - 0.12) / 0.08) ** 2))
        hang = -0.25 * max(0, abs(y) - 0.42) / 0.18
        fold = 0.025 * math.sin(x * 14 + y * 3) * (abs(y) > 0.3)
        return max(body + chest, head, feet) + hang + fold + 0.015 * noise.noise(V((x * 4, y * 4, 0)))
    grid('ws', -1.2, 1.2, -0.6, 0.6, 60, 30, zf, toon('sheetw', '#eceae4', hthr=0.95, thr=0.42, lines=('Y', 2.4, 0.05, 0.2)), smooth=True)

def p_worn_boots():
    """磨破的女式短靴一双（一只立、一只歪倒），鞋尖破洞、泥点"""
    pcam(1.1, 0.2, tilt=14)
    ml = toon('leather', '#4a3426', nz=0.15, nsc=4, hthr=0.9); ms = toon('sole', '#1e1814')
    for k, (x, rz, tip) in enumerate(((-0.28, D(75), 0), (0.3, D(-105), 1))):
        j = grp()
        box('wb_sole%d' % k, (0, 0.0, 0.02), (0.14, 0.4, 0.04), ms, bevel=0.02)
        box('wb_heel%d' % k, (0, 0.14, 0.05), (0.12, 0.1, 0.08), ms, bevel=0.01)
        sphere('wb_toe%d' % k, (0, -0.05, 0.07), 0.11, ml, sc=(0.62, 1.55, 0.55), sub=2, disp=0.08, seed=k)
        cyl('wb_shaft%d' % k, (0, 0.1, 0.05), (0.0, 0.12, 0.42), 0.08, 0.075, ml, seg=14)
        sphere('wb_inst%d' % k, (0, 0.04, 0.14), 0.09, ml, sc=(0.85, 1.2, 0.9), sub=2)
        torus('wb_top%d' % k, (0, 0.12, 0.42), 0.075, 0.012, ml, seg=16, rs=4)
        for q in range(5): box('wb_lace%d%d' % (k, q), (0, 0.04 + 0.02 * q, 0.17 + 0.05 * q), (0.09, 0.006, 0.01), toon('lace', '#8a7a64'))
        sphere('wb_hole%d' % k, (0.05, -0.17, 0.07), 0.025, toon('hole', '#d8c8a8'), sub=1)
        M = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(rz, 4, 'Z')
        if tip: M = M @ Matrix.Translation((0.08, 0, 0.0)) @ Matrix.Rotation(D(80), 4, 'Y')
        grp_xf(j, M)
    for k in range(3): sphere('wb_mud%d' % k, (-0.2 + 0.2 * k, -0.2, 0.0), 0.06, toon('mud', '#5a4a38'), sc=(1.4, 1, 0.2), sub=1)

PROPS = dict(newspaper=p_newspaper, pocketwatch=p_pocket_watch, money_bag=p_money_bag, cash_pile=p_cash_pile, revolver=p_revolver, mirror_frame=p_mirror_frame,
             cheval_mirror=p_cheval_mirror, porcelain_plate=p_porcelain_plate, glaze_bucket=p_glaze_bucket, lead_bucket=p_lead_bucket, black_bread=p_black_bread,
             carriage=p_carriage, dove_crest=p_dove_crest, sickbed=p_sickbed, crutch=p_crutch, excel_screen=p_excel_screen, excel_sheet=p_excel_sheet,
             gas_lamp=p_gas_lamp, bread=p_orphan_bread_basket, contract=p_contract, charity_ledger=p_charity_ledger, ledger=p_ledger, banknotes=p_banknotes,
             coins=p_coins, pound_coin=p_pound_coin, soli_coins=p_soli_coins, cane=p_cane, apron=p_apron, door=p_door, factory_sign=p_factory_sign,
             rule_board=p_rule_board, glaze_brush=p_glaze_brush, grave_cross=p_grave_cross, saint_statue=p_saint_statue, thermometer=p_thermometer,
             white_sheet=p_white_sheet, worn_boots=p_worn_boots)

def build_prop(k):
    random.seed(2); PROPS[k]()

# ======================= 诡秘之主 gm2 道具（同 toon 着色 + Freestyle，透明底；pcam(h) 使画面宽≈1.2h） =======================
def arch_pts(w, h, n=14):
    """哥特尖拱轮廓（xz），底边两点 + 右弧 + 左弧，点数恒定 = 2n+3"""
    R = w * 0.95; h0 = h - math.sqrt(R ** 2 - (R - w / 2) ** 2); a1 = math.acos((R - w / 2) / R)
    right = [(w / 2 - R + R * math.cos(a1 * i / n), h0 + R * math.sin(a1 * i / n)) for i in range(n + 1)]
    left = [(-x, z) for x, z in right]
    return [(-w / 2, 0), (w / 2, 0)] + right + left[::-1][1:]

def _flat(nm, pts, y, mat, z0=0.0, x0=0.0):
    vs = [V((x0 + x, y, z0 + z)) for x, z in pts]
    return mkobj(nm, vs, [tuple(range(len(vs)))], mat, recalc=False)

def _fig(n, x, zb, s, coat, hat=None, woman=False, sit=False, face='#d8c4a0', y=-0.012):
    """老照片里的人：平涂剪影（外套/裙、白领、脸、帽），zb=脚底高度"""
    H = 1.0 * s; mc = emis('ph_' + coat, coat); mf = emis('ph_face', face); mw = emis('ph_col', '#e8dcc0'); md = emis('ph_dark', '#2a2018')
    if woman:
        _flat(n + '_sk', [(-0.24 * s, 0), (0.24 * s, 0), (0.1 * s, 0.5 * H), (-0.1 * s, 0.5 * H)], y, mc, zb, x)
        _flat(n + '_tor', [(-0.11 * s, 0.48 * H), (0.11 * s, 0.48 * H), (0.13 * s, 0.78 * H), (-0.13 * s, 0.78 * H)], y, mc, zb, x)
    elif sit:
        _flat(n + '_leg', [(-0.17 * s, 0), (0.17 * s, 0), (0.17 * s, 0.38 * H), (-0.17 * s, 0.38 * H)], y, emis('ph_leg', cmix(coat, '#000000', 0.25)), zb, x)
        _flat(n + '_tor', [(-0.2 * s, 0.3 * H), (0.2 * s, 0.3 * H), (0.17 * s, 0.75 * H), (-0.17 * s, 0.75 * H)], y - 0.001, mc, zb, x)
    else:
        _flat(n + '_leg', [(-0.12 * s, 0), (0.12 * s, 0), (0.11 * s, 0.45 * H), (-0.11 * s, 0.45 * H)], y, emis('ph_leg', cmix(coat, '#000000', 0.25)), zb, x)
        _flat(n + '_tor', [(-0.19 * s, 0.25 * H), (0.19 * s, 0.25 * H), (0.17 * s, 0.78 * H), (-0.17 * s, 0.78 * H)], y - 0.001, mc, zb, x)
    _flat(n + '_col', [(-0.06 * s, 0.7 * H), (0.06 * s, 0.7 * H), (0.0, 0.78 * H)], y - 0.002, mw, zb, x)
    disc(n + '_hd', (x, y - 0.002, zb + 0.87 * H), 0.085 * s, mf, seg=20, rot=(D(90), 0, 0), nofs=True); piv(OBJS[-1]).scale = (1, 1, 1.18)
    for sd in (-1, 1): disc('%s_e%d' % (n, sd), (x + sd * 0.03 * s, y - 0.003, zb + 0.89 * H), 0.009 * s, md, seg=8, rot=(D(90), 0, 0), nofs=True)
    if hat == 'top':
        _flat(n + '_hb', [(-0.13 * s, 0.94 * H), (0.13 * s, 0.94 * H), (0.13 * s, 0.96 * H), (-0.13 * s, 0.96 * H)], y - 0.003, md, zb, x)
        _flat(n + '_ht', [(-0.08 * s, 0.95 * H), (0.08 * s, 0.95 * H), (0.085 * s, 1.15 * H), (-0.085 * s, 1.15 * H)], y - 0.003, md, zb, x)
    elif hat == 'bowler':
        _flat(n + '_hb', [(-0.12 * s, 0.94 * H), (0.12 * s, 0.94 * H), (0.12 * s, 0.955 * H), (-0.12 * s, 0.955 * H)], y - 0.003, md, zb, x)
        disc(n + '_ht', (x, y - 0.003, zb + 0.95 * H), 0.085 * s, md, seg=20, rot=(D(90), 0, 0), nofs=True); piv(OBJS[-1]).scale = (1, 1, 0.8)
    elif hat == 'hair':
        disc(n + '_ht', (x, y - 0.0025, zb + 0.95 * H), 0.088 * s, md, seg=20, rot=(D(90), 0, 0), nofs=True); piv(OBJS[-1]).scale = (1.05, 1, 0.6)
    elif hat == 'bonnet':
        disc(n + '_ht', (x, y - 0.0015, zb + 0.9 * H), 0.11 * s, md, seg=20, rot=(D(90), 0, 0), nofs=True); piv(OBJS[-1]).scale = (1, 1, 1.1)

def p_group_photo():
    """十人值夜者小队合影（泛黄老照片）：卡纸裱框 + 褐调相片（后排 6 人站、前排 4 人坐，中央队长邓恩）+ 暗角 + 划痕折角 + 题字 NIGHTHAWKS · TINGEN"""
    pcam(2.2, 0, tilt=0, lens=50)
    W, Hh = 2.1, 1.47
    box('gp_mount', (0, 0.02, 0), (W, 0.02, Hh), toon('gp_mountc', '#e4d8bc', hthr=1, nz=0.08, nsc=4, thr=0.3))
    box('gp_line', (0, 0.0, -0.02), (W - 0.16, 0.004, Hh - 0.3), emis('gp_gold', '#a8884a'))
    pw, ph = W - 0.24, Hh - 0.42; pz = 0.04
    box('gp_photo0', (0, 0.0, pz), (pw, 0.004, ph), emis('gp_sep0', '#6a5236'))
    box('gp_photo', (0, -0.002, pz), (pw - 0.08, 0.004, ph - 0.08), emis('gp_sep', '#b49a72'))
    box('gp_wall', (0, -0.004, pz + 0.12), (pw - 0.08, 0.004, ph * 0.62), emis('gp_sepw', '#a08660'))
    box('gp_curt', (-pw * 0.38, -0.006, pz + 0.12), (pw * 0.18, 0.004, ph * 0.62), emis('gp_sepc', '#8a7050'))
    zb0 = pz - ph / 2 + 0.04
    back = [(-0.72, 'top', '#4a3a2a', False), (-0.44, 'hair', '#3a2c20', False), (-0.16, 'bowler', '#2e2218', False), (0.12, 'hair', '#3e3024', False), (0.40, 'top', '#4a3a2a', False), (0.68, 'bonnet', '#5a4632', True)]
    for k, (x, hat, col, wm) in enumerate(back):
        _fig('gpb%d' % k, x, zb0 + 0.18, 0.66 + 0.04 * (k % 2), col, hat=hat, woman=wm, y=-0.01)
    front = [(-0.58, 'hair', '#3a2c20', False, False), (-0.2, 'bowler', '#241a12', False, True), (0.2, 'hair', '#3a2c20', False, True), (0.58, 'bonnet', '#4a3a2a', True, False)]
    for k, (x, hat, col, wm, st) in enumerate(front):
        _fig('gpf%d' % k, x, zb0, 0.6 if st else 0.62, col, hat=hat, woman=wm, sit=st, y=-0.016)
    rnd = random.Random(7)
    for k in range(9):
        x = rnd.uniform(-pw / 2, pw / 2); z = pz + rnd.uniform(-ph / 2, ph / 2); L = rnd.uniform(0.1, 0.5)
        box('gp_scr%d' % k, (x, -0.024, z), (0.004, 0.002, L), emis('gp_scrc', '#e8dcc0', alpha=0.6), nofs=True); piv(OBJS[-1]).rotation_euler = (0, rnd.uniform(-0.3, 0.3), 0)
    _flat('gp_crease', [(-0.02, 0), (0.02, 0), (0.008, ph), (-0.008, ph)], -0.025, emis('gp_cr', '#cfbf98', alpha=0.5), z0=pz - ph / 2, x0=0.32)
    _flat('gp_dog', [(0, 0), (0.18, 0), (0, 0.18)], -0.03, toon('gp_dogc', '#c8bc9e', hthr=1), z0=-Hh / 2, x0=-W / 2)
    glyph('gp_cap', 'NIGHTHAWKS  ·  TINGEN  ·  1349', (0, -0.012, -Hh / 2 + 0.1), 0.06, emis('gp_capc', '#5a4428'), font='serif')

def p_monocle():
    """金丝单片眼镜：细金框 + 淡冷玻璃 + 细链弧垂"""
    pcam(1.0, 0.05, tilt=8, lens=50)
    mg = m_gold('#d8b04a')
    torus('mo_rim', (0, 0, 0.12), 0.22, 0.018, mg, seg=48, rs=6, rot=(D(90), 0, 0))
    disc('mo_glass', (0, 0.005, 0.12), 0.21, emis('mo_gl', '#cfe0f0', alpha=0.28), seg=40, rot=(D(90), 0, 0), nofs=True)
    mkobj('mo_sheen', [V((-0.12, -0.01, 0.02)), V((-0.06, -0.01, 0.02)), V((0.04, -0.01, 0.26)), V((-0.02, -0.01, 0.26))], [(0, 1, 2, 3)], emis('mo_sh', '#ffffff', alpha=0.35), nofs=True, recalc=False)
    torus('mo_eye', (0.23, 0, 0.12), 0.025, 0.008, mg, seg=12, rs=4, rot=(0, 0, 0))
    pts = [V((0.25 + 0.3 * t, 0, 0.12 - 0.42 * math.sin(math.pi * t * 0.8))) for t in [i / 16 for i in range(17)]]
    for i in range(16): cyl('mo_ch%d' % i, pts[i], pts[i + 1], 0.006, 0.006, mg, seg=4, smooth=False)

def p_deerstalker():
    """猎鹿帽：花呢格（褐灰）帽冠 + 前后双檐 + 两侧护耳在顶部系结"""
    pcam(1.2, 0.15, tilt=22, lens=50)
    i0 = grp()
    mt = toon('tweed', '#7a6a50', nz=0.25, nsc=14, hthr=1, patch=('#8a7c62', 9.0, 0.5))
    mt2 = toon('tweed2', '#6a5a44', nz=0.25, nsc=14, hthr=1, patch=('#7a6c56', 9.0, 0.5))
    lathe('ds_crown', (0, 0, 0), [(0.3, 0), (0.31, 0.08), (0.29, 0.2), (0.21, 0.3), (0.1, 0.35), (0.0, 0.36)], mt, seg=32, sy=1.08)
    for sd in (-1, 1):
        vs = []; f = []; n = 12
        for i in range(n + 1):
            a = math.pi * i / n
            vs += [V((0.3 * math.cos(a), sd * 0.3 * math.sin(a) * 1.08, 0.03)), V((0.3 * math.cos(a) * 0.92, sd * (0.32 * math.sin(a) * 1.08 + 0.2 * math.sin(a)), -0.02))]
        f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
        mkobj('ds_brim%d' % sd, vs, f, mt2, smooth=True, recalc=False)
        sphere('ds_flap%d' % sd, (sd * 0.27, 0, 0.24), 0.15, mt2, sc=(0.25, 0.8, 0.85), sub=2)
    torus('ds_bow', (0, 0, 0.42), 0.05, 0.02, toon('ds_tie', '#4a3a28'), seg=16, rs=4, rot=(D(90), 0, 0))
    for sd in (-1, 1): sphere('ds_bowl%d' % sd, (sd * 0.07, 0, 0.42), 0.05, toon('ds_tie', '#4a3a28'), sc=(1.2, 0.4, 0.6), sub=1)
    sphere('ds_btn', (0, 0, 0.4), 0.03, mt2, sub=1)
    for k in range(6): box('ds_seam%d' % k, (0, 0, 0.18), (0.006, 0.006, 0.006), mt2)
    grp_xf(i0, Matrix.Rotation(D(62), 4, 'Z'))

def _flash(n, c, s=1.0, dirx=1):
    """枪口火光：多层星芒（白芯→黄→橙）+ 光晕，自发光不描边"""
    c = V(c)
    for k, (col, sc_) in enumerate((('#ff7a20', 1.0), ('#ffc040', 0.72), ('#fff4c0', 0.45), ('#ffffff', 0.25))):
        pts = []; nsp = 9
        for i in range(nsp * 2):
            a = math.pi * i / nsp; r = (0.55 if i % 2 == 0 else 0.18) * s * sc_ * (1.6 if i % 2 == 0 and abs(math.cos(a)) > 0.8 else 1.0)
            pts.append((r * math.cos(a) * (1.5 if math.cos(a) * dirx > 0 else 0.7), r * math.sin(a)))
        vs = [c + V((0, -0.01 * k, 0))] + [c + V((x, -0.01 * k, z)) for x, z in pts]
        f = [(0, 1 + i, 1 + (i + 1) % len(pts)) for i in range(len(pts))]
        mkobj('%s_%d' % (n, k), vs, f, emis('fl_' + col, col), nofs=True, recalc=False)
    halo(n + '_h', c + V((0, -0.06, 0)), 1.1 * s, '#ffb050', 0.45, 2.0)
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3; p = c + V((math.cos(a) * 0.75 * s, -0.05, math.sin(a) * 0.5 * s))
        sphere('%s_sp%d' % (n, k), p, 0.025 * s, emis('fl_#ffc040', '#ffc040'), sub=1, nofs=True)

def p_muzzle_flash():
    pcam(1.4, 0, tilt=0, lens=50)
    _flash('mf', (0, 0, 0), s=0.9)

def p_revolver_fire():
    """左轮开火：枪口朝右 + 枪口火光 + 硝烟"""
    p_revolver()
    _flash('rf', (1.5, -0.05, 0.18), s=0.5)
    pcam(2.9, 0.0, tilt=0, lens=50, cx=0.6)

def p_wine_glass():
    """高脚红酒杯（半杯红酒，晃出一道酒痕）"""
    pcam(1.1, 0.42, tilt=10, lens=50)
    mg = emis('wg_glass', '#e8eef4', alpha=0.32)
    lathe('wg_cup', (0, 0, 0), [(0.0, 0.0), (0.18, 0.0), (0.02, 0.06), (0.018, 0.42), (0.12, 0.5), (0.2, 0.64), (0.21, 0.78), (0.19, 0.9), (0.185, 0.9)], mg, seg=32)
    lathe('wg_wine', (0, 0, 0), [(0.0, 0.47), (0.12, 0.51), (0.19, 0.62), (0.2, 0.68), (0.0, 0.68)], toon('wine', '#7a0e1a', thr=0.4, hthr=1), seg=32)
    disc('wg_surf', (0, 0, 0.682), 0.198, toon('winesurf', '#9a1a26', hthr=1), seg=32)
    mkobj('wg_trail', [V((0.1, -0.2, 0.7)), V((0.16, -0.2, 0.7)), V((0.17, -0.18, 0.8)), V((0.13, -0.18, 0.82))], [(0, 1, 2, 3)], emis('wg_tr', '#8a1420', alpha=0.5), nofs=True, recalc=False)
    mkobj('wg_sheen', [V((-0.15, -0.21, 0.55)), V((-0.12, -0.21, 0.55)), V((-0.11, -0.2, 0.86)), V((-0.14, -0.2, 0.86))], [(0, 1, 2, 3)], emis('wg_sh', '#ffffff', alpha=0.45), nofs=True, recalc=False)

def p_puppet_strings():
    """傀儡线：十字木操纵杆 + 六根下垂发光细线（下端渐隐），给罗萨戈指尖/0-08 提线木偶用"""
    pcam(1.5, 0.05, tilt=4, lens=50)
    mw = m_wood('#3a2416')
    box('ps_bar', (0, 0, 0.55), (0.9, 0.06, 0.06), mw); box('ps_bar2', (0, 0, 0.55), (0.06, 0.5, 0.06), mw)
    box('ps_bar3', (0, 0, 0.62), (0.06, 0.06, 0.2), mw)
    ends = [(-0.42, 0, 0.55), (0.42, 0, 0.55), (0, 0.22, 0.55), (0, -0.22, 0.55), (-0.2, 0, 0.55), (0.2, 0, 0.55)]
    for k, e in enumerate(ends):
        e = V(e); b = V((e.x * 0.7 + 0.03 * math.sin(k), e.y, -0.6 + 0.08 * (k % 3)))
        for q in range(6):
            p0 = e.lerp(b, q / 6); p1 = e.lerp(b, (q + 1) / 6)
            cyl('ps_s%d_%d' % (k, q), p0, p1, 0.004, 0.004, emis('ps_str%d' % q, '#ece8ff', alpha=max(0.1, 0.9 - q * 0.14)), seg=4, smooth=False, nofs=True)
        sphere('ps_knot%d' % k, e, 0.012, emis('ps_knotc', '#ffffff'), sub=1, nofs=True)
        halo('ps_gl%d' % k, b + V((0, -0.05, 0)), 0.08, '#c8c0ff', 0.25, 2.0)

def p_potion_bottle():
    """魔药瓶：圆底烧瓶 + 软木塞火漆 + 发光暗红药液 + 气泡 + 手写标签"""
    pcam(1.0, 0.36, tilt=10, lens=50)
    lathe('pb_glass', (0, 0, 0), [(0.0, 0.0), (0.15, 0.03), (0.26, 0.18), (0.27, 0.3), (0.2, 0.46), (0.07, 0.54), (0.06, 0.78), (0.075, 0.8), (0.0, 0.8)], emis('pb_gl', '#e0e8f0', alpha=0.3), seg=32)
    lathe('pb_liq', (0, 0, 0), [(0.0, 0.02), (0.14, 0.04), (0.24, 0.18), (0.25, 0.3), (0.22, 0.38), (0.0, 0.38)], emis('pb_liqc', '#b8203a'), seg=32)
    disc('pb_top', (0, 0, 0.38), 0.22, emis('pb_liqt', '#e04860'), seg=32)
    for k in range(6): sphere('pb_bub%d' % k, (0.12 * math.cos(k * 1.7), -0.18, 0.12 + 0.04 * k), 0.012 + 0.004 * (k % 2), emis('pb_bubc', '#ffb0c0'), sub=1, nofs=True)
    cyl('pb_cork', (0, 0, 0.78), (0, 0, 0.9), 0.06, 0.065, toon('cork', '#a08050', hthr=1), seg=14)
    lathe('pb_wax', (0, 0, 0.86), [(0.08, 0), (0.085, 0.04), (0.0, 0.08)], toon('wax', '#3a1a3a', hthr=0.85), seg=14)
    halo('pb_glow', (0, -0.35, 0.22), 0.55, '#ff4060', 0.35, 2.0)
    box('pb_label', (0, -0.262, 0.24), (0.22, 0.004, 0.12), toon('pb_lab', '#e8dcb8', hthr=1))
    glyph('pb_labt', '?', (0, -0.27, 0.24), 0.08, emis('pb_ink', '#3a2418'), font='serif')

def _glove(n, c, rot, col='#a8141c'):
    i0 = grp(); m = toon('glove_' + col, col, nz=0.08, nsc=3, hthr=1, thr=0.4); mk = toon('glovek_' + col, cmix(col, '#000000', 0.25), hthr=1)
    sphere(n + '_palm', (0, 0, 0), 0.16, m, sc=(1.0, 1.25, 0.32), sub=2)
    for f in range(4):
        x = -0.11 + f * 0.072; L = (0.22, 0.26, 0.25, 0.2)[f]
        cyl('%s_f%d' % (n, f), (x, 0.17, 0), (x * 1.08, 0.17 + L, 0), 0.032, 0.028, m, seg=8)
        sphere('%s_ft%d' % (n, f), (x * 1.08, 0.17 + L, 0), 0.028, m, sub=1)
    cyl(n + '_th', (0.15, 0.02, 0), (0.3, 0.17, 0), 0.036, 0.03, m, seg=8)
    cyl(n + '_cuff', (0, -0.18, 0), (0, -0.42, 0), 0.15, 0.19, mk, seg=16)
    box(n + '_seam', (0, 0.05, 0.052), (0.004, 0.18, 0.004), emis('glseam', cmix(col, '#000000', 0.45)), nofs=True)
    grp_xf(i0, M_at(c, rot))

def p_red_gloves():
    """红手套：一副暗红皮手套（交叠平放，翻边袖口）"""
    pcam(1.3, 0, tilt=70, lens=50)
    _glove('rgl', (-0.18, 0, 0), D(18)); _glove('rgr', (0.2, 0.05, 0.05), D(-24))

def p_iron_chain():
    """铁链（横向下垂一段 + 两端铁环/镣铐），倒吊人/祭坛用"""
    pcam(2.6, 0, tilt=0, lens=50)
    chain('ic', (-1.1, 0, 0.3), (1.1, 0, 0.3), link=0.2, r=0.025, col='#2e2c30', sag=0.35)
    for sd in (-1, 1): torus('ic_ring%d' % sd, (sd * 1.16, 0, 0.3), 0.09, 0.025, toon('chain_#2e2c30', '#2e2c30', hthr=0.8), seg=20, rs=4, rot=(0, D(90), 0))
    torus('ic_cuff', (0.0, 0, -0.27), 0.12, 0.035, toon('chain_#2e2c30', '#2e2c30', hthr=0.8), seg=24, rs=6, rot=(D(90), 0, 0))
    chain('ic_dr', (0, 0, -0.05), (0, 0, -0.15), link=0.1, r=0.018, col='#2e2c30')

def p_bread_loaf():
    """掉落的黑面包（掰开半块 + 碎屑，沾泥）"""
    pcam(1.0, 0.05, tilt=18, lens=50)
    bread('bl', (-0.08, 0, 0), s=1.4, col='#4a2e1e', rot=0.3)
    sphere('bl_half', (0.32, -0.05, 0.08), 0.14, toon('bread_in', '#8a6a46', nz=0.3, nsc=6, hthr=1), sc=(0.6, 0.9, 0.6), sub=2, disp=0.12, seed=4)
    rnd = random.Random(3)
    for k in range(9): sphere('bl_cr%d' % k, (rnd.uniform(-0.4, 0.5), rnd.uniform(-0.3, 0.1), 0.01), rnd.uniform(0.015, 0.03), toon('crumb', '#9a7650', hthr=1), sub=1)
    for k in range(3): sphere('bl_mud%d' % k, (-0.3 + 0.25 * k, -0.15, 0.06), 0.05, toon('mud', '#5a4a38', hthr=1), sc=(1.4, 1, 0.3), sub=1)

def p_straw():
    """秸秆：一束干秸秆（麻绳捆）+ 散落几根"""
    pcam(1.3, 0.1, tilt=12, lens=50)
    rnd = random.Random(5); m = toon('straw_p', '#c8b070', nz=0.15, nsc=6, hthr=1, thr=0.38); m2 = toon('straw_p2', '#a89058', nz=0.15, hthr=1)
    for k in range(34):
        a = rnd.uniform(-0.08, 0.08); yy = rnd.uniform(-0.06, 0.06); z0 = rnd.uniform(-0.03, 0.03)
        p0 = V((-0.48, yy, z0)); p1 = V((0.5, yy + rnd.uniform(-0.05, 0.05), z0 + 0.5 * math.sin(a) + rnd.uniform(-0.08, 0.12) * (1 + k % 3)))
        cyl('st_%d' % k, p0, p1.lerp(p0, -0.0), 0.009, 0.006, (m, m2)[k % 2], seg=5, smooth=False)
    for sd in (-0.12, 0.1): torus('st_tie%.2f' % sd, (sd, 0, 0.01), 0.07, 0.012, toon('twine', '#7a5a34', hthr=1), seg=16, rs=4, rot=(0, D(90), 0))
    for k in range(5):
        p0 = V((rnd.uniform(-0.5, 0.3), rnd.uniform(-0.35, -0.2), -0.08)); a = rnd.uniform(0, math.pi)
        cyl('st_l%d' % k, p0, p0 + V((math.cos(a) * 0.4, math.sin(a) * 0.1, 0)), 0.008, 0.006, m, seg=5, smooth=False)

def p_rosselle_diary():
    """罗塞尔大帝的日记：摊开的旧皮面日记本（中文手写体，左页标题+日期，右页几行字 + 墨渍 + 小插画），丝带书签"""
    pcam(2.3, 0, tilt=8, lens=50)
    mb = toon('dcv', '#4a2a1a', hthr=1, nz=0.15, nsc=3)
    box('rd_cv', (0, 0.05, 0), (2.5, 0.06, 1.7), mb, bevel=0.03)
    for s_ in (-1, 1):
        nx = 10; vs = []
        for j in range(2):
            for i in range(nx + 1):
                u = i / nx; x = s_ * u * 1.18; y = -0.05 - 0.12 * math.sin(math.pi * (1 - u) * 0.5) * (1 - u) + 0.02 * u
                vs.append(V((x, y, -0.8 + 1.6 * j)))
        f = [(i, i + 1, nx + 2 + i, nx + 1 + i) for i in range(nx)]
        mkobj('rd_pg%d' % s_, vs, f, toon('dpage', '#ecdcb4', shade='#c4ae84', thr=0.3, hthr=1), smooth=True, recalc=False)
    ink = emis('rd_ink', '#2a1c12')
    glyph('rd_t', '罗塞尔日记', (-0.62, -0.2, 0.55), 0.17, ink, font='brush')
    glyph('rd_d', '某年某月某日  雾', (-0.62, -0.2, 0.33), 0.085, ink, font='brush')
    L = ['今天又被他们叫做天才', '可这些东西', '在我老家人人都知道', '蒸汽 齿轮 还有扑克', '我只是想回家']
    for r, t in enumerate(L): glyph('rd_l%d' % r, t, (0.64, -0.2, 0.52 - r * 0.2), 0.085, ink, font='brush')
    for r in range(3): glyph('rd_ll%d' % r, ('别相信神', '也别相信我', '……')[r], (-0.62, -0.2, 0.08 - r * 0.2), 0.09, ink, font='brush')
    disc('rd_blot', (0.9, -0.16, -0.6), 0.06, emis('rd_blotc', '#2a1c12', alpha=0.7), seg=16, rot=(D(90), 0, 0), nofs=True); piv(OBJS[-1]).scale = (1.4, 1, 1)
    box('rd_rib', (0.05, -0.12, -0.35), (0.035, 0.004, 1.0), toon('ribbon', '#6a1e2a', hthr=1))

def p_banknote_1000():
    """1000 镑巨钞（鲁恩王国银行）：米金底 + 雕版边框 + 椭圆人像 + £1000 + ONE THOUSAND POUNDS + 编号"""
    pcam(2.1, 0, tilt=6, lens=50)
    _paper('bk_p', 1.9, 1.0, col='#e4d6a8', curl=0.03)
    g = emis('bk_g', '#7a5a2a'); g2 = emis('bk_g2', '#a8864a'); r = emis('bk_r', '#8a1e1a')
    for (w, h, m_) in ((1.78, 0.88, g), (1.7, 0.8, g2)):
        for sd in (-1, 1):
            box('bk_fh%.2f%d' % (w, sd), (0, -0.07, sd * h / 2), (w, 0.004, 0.012), m_); box('bk_fv%.2f%d' % (w, sd), (sd * w / 2, -0.07, 0), (0.012, 0.004, h), m_)
    disc('bk_ov', (-0.5, -0.072, 0.0), 0.25, emis('bk_ovc', '#cdbb88'), seg=32, rot=(D(90), 0, 0)); piv(OBJS[-1]).scale = (0.8, 1, 1)
    torus('bk_ovr', (-0.5, -0.074, 0.0), 0.25, 0.01, g, seg=40, rs=3, rot=(D(90), 0, 0)); piv(OBJS[-1]).scale = (0.8, 1, 1)
    disc('bk_face', (-0.5, -0.076, 0.06), 0.07, emis('bk_fc', '#8a7040'), seg=20, rot=(D(90), 0, 0)); piv(OBJS[-1]).scale = (0.85, 1, 1.15)
    _flat('bk_bust', [(-0.14, 0), (0.14, 0), (0.08, 0.14), (-0.08, 0.14)], -0.076, emis('bk_fc', '#8a7040'), z0=-0.17, x0=-0.5)
    glyph('bk_bank', 'BANK OF LOEN', (0.25, -0.075, 0.27), 0.085, g, font='serif')
    glyph('bk_amt', '£1000', (0.3, -0.075, 0.03), 0.22, r, font='serif')
    glyph('bk_wd', 'ONE THOUSAND POUNDS', (0.28, -0.075, -0.17), 0.06, g, font='serif')
    glyph('bk_no', 'No. A 015 1349', (0.5, -0.075, -0.33), 0.04, r, font='serif')
    for sd in (-1, 1): glyph('bk_c%d' % sd, '1000', (sd * 0.72, -0.075, sd * 0.3), 0.06, g, font='serif')

def p_train_window():
    """火车车窗：黄铜圆角窗框 + 皮质拉带 + 窗台，玻璃透明（窗外风景由工程滚动/叠景）"""
    pcam(1.85, 0, tilt=0, lens=50)
    mg = m_gold('#c8a050'); mw = toon('tw_wood', '#5a2a1a', hthr=1, lines=('Z', 3, 0.03, 0.4))
    W, H, t = 1.2, 0.9, 0.08
    for sd in (-1, 1):
        box('tw_v%d' % sd, (sd * (W / 2 + t / 2), 0, 0), (t, 0.06, H + 2 * t), mg)
        box('tw_h%d' % sd, (0, 0, sd * (H / 2 + t / 2)), (W + 2 * t, 0.06, t), mg)
        box('tw_pv%d' % sd, (sd * (W / 2 + t + 0.08), 0.02, 0), (0.16, 0.05, H + 0.5), mw)
        box('tw_ph%d' % sd, (0, 0.02, sd * (H / 2 + t + 0.08)), (W + 0.5, 0.05, 0.16), mw)
    box('tw_mid', (0, -0.01, 0.15), (W, 0.03, 0.03), mg)
    box('tw_sill', (0, -0.12, -H / 2 - t - 0.02), (W + 0.4, 0.26, 0.05), mw)
    box('tw_strap', (0, -0.04, H / 2 - 0.05), (0.08, 0.02, 0.35), toon('tw_leather', '#4a2a18', hthr=1))
    for k, (x0, ww) in enumerate(((-0.4, 0.1), (-0.22, 0.04))):
        mkobj('tw_sh%d' % k, [V((x0, -0.01, -H / 2)), V((x0 + ww, -0.01, -H / 2)), V((x0 + ww + 0.35, -0.01, H / 2)), V((x0 + 0.35, -0.01, H / 2))], [(0, 1, 2, 3)], emis('tw_shc', '#ffffff', alpha=0.12), nofs=True, recalc=False)

def p_train_ticket():
    """火车票：LOEN RAILWAY · TINGEN → BACKLUND · FIRST CLASS（硬纸票 + 打孔）"""
    pcam(1.1, 0, tilt=10, lens=50)
    _paper('tk_p', 0.9, 0.5, col='#d8c89a', curl=0.02)
    ink = emis('tk_ink', '#2a1e14'); red = emis('tk_red', '#8a1e1a')
    glyph('tk_1', 'LOEN RAILWAY', (0, -0.07, 0.15), 0.06, ink, font='serif')
    glyph('tk_2', 'TINGEN  to  BACKLUND', (0, -0.07, 0.03), 0.06, red, font='serif')
    glyph('tk_3', 'FIRST CLASS  ·  SINGLE', (0, -0.07, -0.08), 0.04, ink, font='serif')
    glyph('tk_4', 'No 0622', (0.3, -0.07, -0.18), 0.03, ink, font='serif')
    disc('tk_hole', (-0.33, -0.08, -0.14), 0.035, toon('tk_hl', '#3a3028', hthr=1), seg=16, rot=(D(90), 0, 0))

def p_gothic_mirror():
    """哥特尖拱镜框（黑檀描金，镜面全透明留给莎伦浮现 fx；框四周小尖饰）"""
    pcam(2.4, 1.0, tilt=0, lens=50)
    outer = arch_pts(1.7, 2.2); inner = arch_pts(1.4, 1.95); n = len(outer)
    for nm, (po, pi_, y, mat) in (('gm_eb', (outer, inner, 0.0, toon('gp_ebony', '#1a1216', hthr=0.9))), ('gm_gilt', (arch_pts(1.48, 2.02), inner, -0.02, m_gold('#9a7a3a')))):
        vs = [V((x, y, z)) for x, z in po] + [V((x, y, z + 0.12)) for x, z in pi_]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        mkobj(nm, vs, f, mat, recalc=False)
    for k in range(3): lathe('gm_fin%d' % k, ((k - 1) * 0.6, 0, 2.2 - 0.6 * abs(k - 1)), [(0.06, 0), (0.03, 0.12), (0.05, 0.18), (0.0, 0.32)], m_gold('#9a7a3a'), seg=8)
    box('gm_base', (0, 0, -0.08), (1.9, 0.12, 0.16), toon('gp_ebony', '#1a1216', hthr=0.9))


def p_red_glove():
    """红手套（单只，摊开掌面朝上，翻边袖口）"""
    pcam(0.95, 0, tilt=70, lens=50)
    _glove('rg1', (0, -0.05, 0), D(8))

def p_lace_glove():
    """黑蕾丝长手套（莎伦）：长袖筒 + 网眼蕾丝花边（镂空点阵）"""
    pcam(1.2, 0, tilt=70, lens=50)
    i0 = grp(); m = toon('lace_bk', '#16121a', nz=0.06, hthr=1, thr=0.42)
    _glove('lg1', (0, 0.25, 0), 0, col='#16121a')
    cyl('lg_long', (0, -0.15, 0), (0, -0.62, 0), 0.19, 0.22, m, seg=18)
    for r in range(3):
        for q in range(9):
            a = math.pi * (0.15 + 0.7 * q / 8)
            disc('lg_hole%d_%d' % (r, q), (0.2 * math.cos(a) - 0.1, -0.22 - r * 0.12, 0.21 * math.sin(a) * 0.6 + 0.05), 0.018, emis('lace_holec', '#5a4a66'), seg=8, nofs=True)
    torus('lg_frill', (0, -0.62, 0), 0.23, 0.035, toon('lace_fr', '#2a2230', hthr=1, lines=('X', 30, 0.3, 0.5)), seg=40, rs=4, rot=(D(90), 0, 0))

def p_bullet_shell():
    """弹壳：一枚躺倒（硝烟淡缕）+ 一枚竖立，黄铜"""
    pcam(0.7, 0.05, tilt=16, lens=50)
    mb = toon('brass_sh', '#c8a050', thr=0.42, hthr=1, nz=0.05); mbd = toon('brass_shd', '#9a7838', hthr=1)
    lathe('bs1', (0.12, 0, 0), [(0.0, 0), (0.07, 0), (0.07, 0.015), (0.06, 0.025), (0.06, 0.3), (0.055, 0.32), (0.0, 0.32)], mb, seg=24)
    disc('bs1_p', (0.12, 0, 0.322), 0.02, mbd, seg=12)
    j = grp(); lathe('bs2', (0, 0, 0), [(0.0, 0), (0.07, 0), (0.07, 0.015), (0.06, 0.025), (0.06, 0.3), (0.055, 0.32), (0.0, 0.32)], mb, seg=24)
    disc('bs2_m', (0, 0, 0.322), 0.04, emis('bs_dark', '#1a1410'), seg=16, nofs=True)
    grp_xf(j, Matrix.Translation((-0.18, -0.05, 0.06)) @ Matrix.Rotation(D(90), 4, 'Y') @ Matrix.Rotation(D(25), 4, 'X'))
    for k in range(3): sphere('bs_sm%d' % k, (-0.33 - 0.05 * k, -0.08, 0.1 + 0.08 * k), 0.04 + 0.02 * k, emis('bs_smoke', '#c8c4bc', alpha=0.4), sub=2, disp=0.3, seed=k, nofs=True)

def p_clown_mask():
    """小丑面具（占卜家途径·序列8）：白瓷半脸面具、上扬的红色笑唇、菱形泪痕眼妆、金边"""
    pcam(1.0, 0.0, tilt=2, lens=50)
    mw = toon('mask_w', '#f2eee6', shade='#c8c4c8', thr=0.38, hthr=1, nz=0.02)
    sphere('cm_face', (0, 0.0, 0), 0.38, mw, sc=(0.82, 0.38, 1.0), sub=4)
    for sd in (-1, 1):
        sphere('cm_eye%d' % sd, (sd * 0.13, -0.13, 0.1), 0.06, emis('cm_hole', '#120e10'), sc=(1.3, 0.3, 0.75), sub=2, nofs=True)
        vs = [V((sd * 0.13, -0.135, -0.0)), V((sd * 0.16, -0.13, -0.08)), V((sd * 0.13, -0.12, -0.16)), V((sd * 0.1, -0.13, -0.08))]
        mkobj('cm_tear%d' % sd, vs, [(0, 1, 2, 3)], emis('cm_blue', '#2a4a9a'), nofs=True, recalc=False)
        ribbon('cm_brow%d' % sd, [V((sd * (0.06 + 0.07 * t), -0.14, 0.2 + 0.03 * math.sin(math.pi * t))) for t in [i / 6 for i in range(7)]], 0.012, emis('cm_ink', '#1a1418'), nofs=True)
    pts = [V((0.17 * (2 * t - 1), -0.14 + 0.02 * abs(2 * t - 1), -0.16 + 0.08 * (2 * t - 1) ** 2)) for t in [i / 12 for i in range(13)]]
    ribbon('cm_smile', pts, 0.035, emis('cm_red', '#b01a24'), taper=False, nofs=True)
    disc('cm_nose', (0, -0.15, -0.03), 0.035, emis('cm_red', '#b01a24'), seg=16, rot=(D(90), 0, 0), nofs=True)
    torus('cm_rim', (0, 0.03, 0), 1.0, 0.02, m_gold('#c8a040'), seg=48, rs=4, rot=(D(90), 0, 0)); piv(OBJS[-1], V((0, 0.03, 0))).scale = (0.31, 1, 0.38)
    cyl('cm_ribl', (-0.3, 0.05, 0.05), (-0.5, 0.1, -0.15), 0.012, 0.01, toon('cm_rib', '#2a1a2a', hthr=1), seg=5)
    cyl('cm_ribr', (0.3, 0.05, 0.05), (0.5, 0.1, -0.15), 0.012, 0.01, toon('cm_rib', '#2a1a2a', hthr=1), seg=5)

def p_drum():
    """军鼓（急促鼓点）：红漆鼓身 + 金色绳扣 V 纹 + 白鼓皮 + 交叉鼓槌"""
    pcam(1.2, 0.15, tilt=18, lens=50)
    mr = toon('drum_r', '#8a1a1e', hthr=1, thr=0.42); mg = m_gold('#c8a040'); mh = toon('drum_h', '#ece4d0', hthr=1)
    cyl('dr_body', (0, 0, 0), (0, 0, 0.42), 0.42, 0.42, mr, seg=40)
    for z in (0.0, 0.42): torus('dr_hoop%.2f' % z, (0, 0, z), 0.43, 0.03, toon('drum_hp', '#2a2a30', hthr=1), seg=40, rs=4)
    disc('dr_head', (0, 0, 0.425), 0.41, mh, seg=40)
    for k in range(10):
        a0 = 2 * math.pi * k / 10; a1 = a0 + math.pi / 10; a2 = a0 + 2 * math.pi / 10
        for (aa, z0_, ab, z1_) in ((a0, 0.03, a1, 0.39), (a1, 0.39, a2, 0.03)):
            cyl('dr_v%d_%.2f' % (k, z0_), (0.44 * math.cos(aa), 0.44 * math.sin(aa), z0_), (0.44 * math.cos(ab), 0.44 * math.sin(ab), z1_), 0.008, 0.008, mg, seg=4, smooth=False)
    for sd in (-1, 1):
        cyl('dr_stick%d' % sd, (sd * 0.35, -0.3, 0.46), (-sd * 0.25, 0.25, 0.62), 0.018, 0.012, m_wood('#c89a60', grain=False), seg=8)
        sphere('dr_tip%d' % sd, (-sd * 0.25, 0.25, 0.62), 0.025, m_wood('#c89a60', grain=False), sub=1)

def p_film_reel():
    """胶片盘：金属片盘（五孔）+ 一段拖出的胶片（齿孔 + 画格）"""
    pcam(1.3, 0.1, tilt=10, lens=50)
    mm = toon('reel_m', '#8a8c94', thr=0.42, hthr=1, nz=0.04)
    cyl('fr_disc', (0, -0.02, 0.15), (0, 0.02, 0.15), 0.42, 0.42, mm, seg=40)
    cyl('fr_film', (0, -0.03, 0.15), (0, 0.03, 0.15), 0.32, 0.32, toon('fr_filmc', '#2a1e14', hthr=1), seg=40)
    cyl('fr_hub', (0, -0.05, 0.15), (0, 0.05, 0.15), 0.08, 0.08, mm, seg=16)
    for q in range(5):
        a = 2 * math.pi * q / 5 + 0.3; disc('fr_h%d' % q, (0.2 * math.cos(a), -0.035, 0.15 + 0.2 * math.sin(a)), 0.07, emis('fr_hole', '#141210'), seg=16, rot=(D(90), 0, 0), nofs=True)
    vs = []; f = []; pts = [V((0.3 + 0.5 * t, -0.04 - 0.1 * t, -0.17 - 0.12 * math.sin(math.pi * t))) for t in [i / 10 for i in range(11)]]
    ribbon('fr_strip', pts, 0.12, toon('fr_strc', '#3a2a1a', hthr=1), taper=False)
    for k in range(10):
        p = pts[k].lerp(pts[k + 1], 0.5)
        box('fr_frame%d' % k, p + V((0, -0.006, 0)), (0.045, 0.002, 0.065), emis('fr_frc', '#b8a070', alpha=0.8), nofs=True)

def p_gramophone():
    """留声机：木箱底座 + 黑胶唱片 + 铜唱臂 + 大喇叭花筒"""
    pcam(1.4, 0.45, tilt=12, lens=50)
    mw = m_wood('#5a2e18'); mg = m_gold('#c8a040')
    box('gr_base', (0, 0, 0.12), (0.7, 0.6, 0.24), mw, bevel=0.02)
    cyl('gr_rec', (0, 0, 0.245), (0, 0, 0.26), 0.27, 0.27, toon('gr_vinyl', '#141216', hthr=1, lines=('X', 60, 0.15, 0.4)), seg=40)
    disc('gr_lab', (0, 0, 0.262), 0.08, toon('gr_labc', '#a01a1e', hthr=1), seg=24)
    cyl('gr_arm', (0.28, 0.18, 0.26), (0.28, 0.18, 0.5), 0.025, 0.025, mg, seg=8)
    cyl('gr_arm2', (0.28, 0.18, 0.5), (0.05, -0.05, 0.42), 0.025, 0.02, mg, seg=8)
    lathe('gr_horn', (0, 0, 0), [(0.03, 0), (0.05, 0.25), (0.1, 0.45), (0.2, 0.6), (0.38, 0.7), (0.4, 0.72), (0.0, 0.72)], toon('gr_hornc', '#c8a050', thr=0.42, hthr=1), seg=10, smooth=False)
    ob = OBJS[-1]; ob.rotation_euler = (D(-55), 0, D(-20)); ob.location = (0.28, 0.18, 0.5)
    disc('gr_hornin', (0, 0, 0), 0.36, toon('gr_hin', '#5a3a1a', hthr=1), seg=10); ob2 = OBJS[-1]; ob2.parent = ob; ob2.location = (0, 0, 0.715)
    cyl('gr_crank', (-0.35, 0.0, 0.12), (-0.48, 0.0, 0.12), 0.015, 0.015, mg, seg=6)

def p_gravestone():
    """黑色墓碑：刻「克莱恩·莫雷蒂」+ 生卒年，碑前枯花一束，碑脚湿土"""
    pcam(1.7, 0.6, tilt=6, lens=50)
    m = toon('gs_black', '#2a2c32', shade='#16181e', nz=0.12, nsc=2, hthr=1, thr=0.42)
    box('gs_s', (0, 0, 0.55), (0.9, 0.18, 1.1), m)
    cyl('gs_t', (0, -0.09, 1.1), (0, 0.09, 1.1), 0.45, 0.45, m, seg=28, smooth=False)
    box('gs_b', (0, -0.02, 0.06), (1.2, 0.4, 0.12), m)
    g = toon('gs_gild', '#c8c0a8', glow=False, hthr=1)
    glyph('gs_n', '克莱恩·莫雷蒂', (0, -0.1, 0.95), 0.12, g, font='cjkb')
    glyph('gs_y', '1323 — 1349', (0, -0.1, 0.75), 0.075, g, font='serif')
    glyph('gs_e', 'IN MEMORIAM', (0, -0.1, 1.25), 0.06, g, font='serif')
    box('gs_soil', (0, -0.5, 0.03), (1.3, 0.6, 0.06), toon('gs_soilc', '#3a3028', nz=0.3, nsc=4, hthr=1))
    for k in range(5):
        cyl('gs_stem%d' % k, (0.1 + 0.03 * k, -0.35, 0.06), (0.25 + 0.06 * k, -0.42, 0.14), 0.006, 0.006, toon('gs_stemc', '#3a3a24', hthr=1), seg=4, smooth=False)
        sphere('gs_fl%d' % k, (0.25 + 0.06 * k, -0.42, 0.15), 0.03, toon('gs_flc', '#e8e4dc', hthr=1), sub=1, disp=0.3, seed=k)

def p_map():
    """鲁恩王国旧地图：泛黄羊皮纸 + 海岸线 + 河流 + 红色虚线航线 TINGEN → BACKLUND + 罗盘玫瑰"""
    pcam(2.0, 0, tilt=6, lens=50)
    _paper('mp_p', 1.8, 1.25, col='#e0cc9c', curl=0.04)
    ink = emis('mp_ink', '#4a3420'); red = emis('mp_red', '#9a1e1a'); sea = emis('mp_sea', '#a8b49a')
    rnd = random.Random(3); n = 40; cpts = []
    for i in range(n):
        a = 2 * math.pi * i / n; r = 0.5 + 0.08 * noise.noise(V((math.cos(a) * 2, math.sin(a) * 2, 0.5))) + 0.05 * noise.noise(V((math.cos(a) * 6, math.sin(a) * 6, 1.2)))
        cpts.append((0.05 + r * math.cos(a) * 1.25, r * math.sin(a) * 0.9))
    box('mp_sea', (0, -0.075, 0), (1.62, 0.002, 1.08), sea)
    mkobj('mp_land', [V((x, -0.08, z)) for x, z in cpts], [tuple(range(n))], emis('mp_landc', '#e4d2a4'), nofs=True, recalc=False)
    for i in range(n): cyl('mp_cl%d' % i, V((cpts[i][0], -0.085, cpts[i][1])), V((cpts[(i + 1) % n][0], -0.085, cpts[(i + 1) % n][1])), 0.005, 0.005, ink, seg=3, smooth=False, nofs=True)
    rv = [V((0.1 + 0.3 * t + 0.05 * math.sin(t * 9), -0.086, 0.3 - 0.5 * t)) for t in [i / 10 for i in range(11)]]
    for i in range(10): cyl('mp_rv%d' % i, rv[i], rv[i + 1], 0.004, 0.004, emis('mp_riv', '#6a8a9a'), seg=3, smooth=False, nofs=True)
    A_, B_ = V((-0.3, -0.088, 0.22)), V((0.38, -0.088, -0.18))
    for k in range(12):
        if k % 2: continue
        cyl('mp_rt%d' % k, A_.lerp(B_, k / 12) + V((0, 0, 0.06 * math.sin(math.pi * k / 12))), A_.lerp(B_, (k + 1) / 12) + V((0, 0, 0.06 * math.sin(math.pi * (k + 1) / 12))), 0.008, 0.008, red, seg=4, smooth=False, nofs=True)
    for (p, t, sz) in ((A_, 'TINGEN', 0.05), (B_, 'BACKLUND', 0.06)):
        disc('mp_dot' + t, p + V((0, -0.002, 0)), 0.022, red, seg=12, rot=(D(90), 0, 0), nofs=True)
        glyph('mp_t' + t, t, p + V((0, -0.004, 0.06)), sz, ink, font='serif')
    glyph('mp_title', 'KINGDOM OF LOEN', (0, -0.09, 0.5), 0.07, ink, font='serif')
    c = V((-0.62, -0.09, -0.36))
    for k in range(8):
        a = k * math.pi / 4; L = 0.12 if k % 2 == 0 else 0.07
        vs = [c, c + V((math.cos(a + 0.25) * L * 0.3, 0, math.sin(a + 0.25) * L * 0.3)), c + V((math.cos(a) * L, 0, math.sin(a) * L)), c + V((math.cos(a - 0.25) * L * 0.3, 0, math.sin(a - 0.25) * L * 0.3))]
        mkobj('mp_cr%d' % k, vs, [(0, 1, 2, 3)], red if k == 2 else ink, nofs=True, recalc=False)

def p_projector():
    """老式放映机：铁灰机身 + 前后双片盘 + 黄铜镜头 + 手摇柄 + 三脚架"""
    pcam(1.5, 0.75, tilt=8, lens=50)
    mp = toon('fc_proj', '#2a2a2e', hthr=1); mm = m_gold('#9a8050')
    box('pj_body', (0, 0, 0.75), (0.8, 0.4, 0.55), mp, bevel=0.03)
    cyl('pj_lens', (-0.4, 0, 0.78), (-0.72, 0, 0.78), 0.1, 0.12, mm, seg=18)
    disc('pj_glass', (-0.725, 0, 0.78), 0.09, emis('pj_gl', '#d8e4f0'), seg=18, rot=(0, D(-90), 0), nofs=True)
    for k, dx in enumerate((-0.28, 0.32)):
        cyl('pj_reel%d' % k, (dx, -0.05, 1.42), (dx, 0.05, 1.42), 0.4, 0.4, mp, seg=28)
        for q in range(5):
            a = 2 * math.pi * q / 5; disc('pj_rh%d_%d' % (k, q), (dx + 0.21 * math.cos(a), -0.06, 1.42 + 0.21 * math.sin(a)), 0.075, emis('fc_rhc', '#0a0908'), seg=12, rot=(D(90), 0, 0), nofs=True)
        cyl('pj_arm%d' % k, (dx * 0.6, 0, 1.0), (dx, 0, 1.42), 0.03, 0.03, mm, seg=6)
    cyl('pj_crank', (0.42, -0.1, 0.7), (0.58, -0.28, 0.62), 0.025, 0.025, mm, seg=6)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5; cyl('pj_leg%d' % k, (0, 0, 0.48), (0.4 * math.cos(a), 0.3 * math.sin(a), 0), 0.025, 0.02, m_wood('#3a2416', grain=False), seg=6)

def p_script_page():
    """0-08 剧本页：打字机稿（标题 SCRIPT 0-08、角色台词行）+ 红墨水批注圈改 + 回形针"""
    pcam(2.2, 0, tilt=3, lens=50)
    _paper('sp_p', 1.5, 2.0, col='#ece4cc', curl=0.03)
    ink = emis('sp_ink', '#1e1a16'); red = emis('sp_red', '#a01a1a')
    glyph('sp_t', 'SCRIPT  No. 0-08', (0, -0.09, 0.82), 0.1, ink, font='serif')
    glyph('sp_t2', '第一幕 · 王子与魔女', (0, -0.09, 0.66), 0.09, ink, font='cjkb')
    _textlines('sp_l1', -0.6, 0.6, 0.5, 7, 0.07, seed=4, col='#4a4436')
    glyph('sp_h1', '王子 爱上了她', (-0.25, -0.095, -0.08), 0.085, red, font='brush')
    torus('sp_ring', (-0.25, -0.1, -0.08), 1.0, 0.008, red, seg=40, rs=4, rot=(D(90), 0, 0)); piv(OBJS[-1], V((-0.25, -0.1, -0.08))).scale = (0.36, 1, 0.09)
    _textlines('sp_l2', -0.6, 0.6, -0.25, 6, 0.07, seed=5, col='#4a4436')
    glyph('sp_h2', '一切按剧本进行', (0.2, -0.095, -0.75), 0.075, red, font='brush')
    torus('sp_clip', (0.55, -0.1, 0.9), 0.06, 0.008, toon('sp_clipc', '#9aa0a8', hthr=1), seg=20, rs=4, rot=(D(90), 0, 0)); piv(OBJS[-1], V((0.55, -0.1, 0.9))).scale = (0.6, 1, 1.8)

PROPS.update(squad_photo_3d=p_group_photo, monocle=p_monocle, deerstalker=p_deerstalker, muzzle_flash=p_muzzle_flash, revolver_fire=p_revolver_fire,
             wine_glass=p_wine_glass, puppet_strings=p_puppet_strings, potion=p_potion_bottle, red_glove=p_red_glove, red_gloves=p_red_gloves, chain=p_iron_chain,
             bread=p_bread_loaf, straw=p_straw, rosselle_diary=p_rosselle_diary, banknote_1000=p_banknote_1000, train_window=p_train_window,
             train_ticket=p_train_ticket, mirror_frame=p_gothic_mirror, lace_glove=p_lace_glove, bullet_shell=p_bullet_shell, clown_mask=p_clown_mask,
             drum=p_drum, film_reel=p_film_reel, gramophone=p_gramophone, gravestone=p_gravestone, map=p_map, projector=p_projector, script_page=p_script_page)
