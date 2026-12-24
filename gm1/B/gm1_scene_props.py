# gm1_scene_props.py — 诡秘之主 gm1 道具（ribbon/curve_pts 拷自 sxc；props_gm1.py）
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
