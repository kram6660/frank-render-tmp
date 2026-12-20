# sxc_scene_props.py — 商心慈篇道具（ribbon/curve_pts 拷自星宿篇；同 toon 着色 + Freestyle，透明底 PNG）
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
def p_wanted_poster():
    pcam(3.2, 0, tilt=0)
    nx, ny = 8, 12; vs = []; f = []; W, H = 2.2, 3.0
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5; v = j / ny - 0.5
            vs.append(V((u * W, 0.06 * math.sin(v * 3.0 + 0.4) + 0.04 * (u * 2) ** 2 + (0.12 * (v + 0.5) ** 4 if u > 0.35 else 0), v * H)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    mkobj('wp_paper', vs, f, toon('wp_paper', '#ecdcae', shade='#bca878', thr=0.3, hthr=1, nz=0.06, nsc=3), smooth=True, recalc=False)
    mi = toon('wp_ink', INK, glow=False); me = emis('wp_inke', INK)
    glyph('wp_t', '通缉', (0, -0.12, 1.18), 0.5, mi, spacing=1.1)
    box('wp_frame', (0, -0.08, 0.15), (1.45, 0.01, 1.6), toon('wp_fr', '#e4d2a0', thr=0.3, hthr=1, glow=False))
    for (x, z, w_, h_) in ((0, 0.95, 1.5, 0.03), (0, -0.65, 1.5, 0.03), (-0.75, 0.15, 0.03, 1.63), (0.75, 0.15, 0.03, 1.63)):
        box('wp_fl%.2f%.2f' % (x, z), (x, -0.1, z), (w_, 0.01, h_), me)
    # 墨线人像：脸廓、发、眉眼、鼻、唇、衣领
    torus('wp_face', (0, 0, 0), 0.3, 0.014, me, seg=32, rs=4, rot=(D(90), 0, 0)); OBJS[-1].scale = (0.82, 1, 1.12); OBJS[-1].location = (0, -0.11, 0.3)
    sphere('wp_hair', (0, -0.1, 0.56), 0.33, me, sc=(0.95, 0.05, 0.42), sub=2)
    for sd in (-1, 1):
        cyl('wp_hs%d' % sd, (sd * 0.24, -0.11, 0.5), (sd * 0.3, -0.11, 0.05), 0.03, 0.01, me, seg=4, smooth=False)
        box('wp_br%d' % sd, (sd * 0.11, -0.12, 0.38), (0.12, 0.005, 0.022), me, rot=0); OBJS[-1].rotation_euler = (0, D(-sd * 12), 0)
        box('wp_ey%d' % sd, (sd * 0.11, -0.12, 0.31), (0.09, 0.005, 0.018), me)
        cyl('wp_col%d' % sd, (sd * 0.12, -0.11, -0.05), (sd * 0.5, -0.11, -0.55), 0.014, 0.014, me, seg=4, smooth=False)
    cyl('wp_nose', (0.01, -0.12, 0.27), (0.02, -0.12, 0.18), 0.008, 0.008, me, seg=4, smooth=False)
    box('wp_lip', (0, -0.12, 0.08), (0.08, 0.005, 0.012), me)
    cyl('wp_colc', (-0.12, -0.11, -0.05), (0.08, -0.11, -0.35), 0.012, 0.012, me, seg=4, smooth=False)
    glyph('wp_n', '古月方源', (0, -0.1, -0.88), 0.3, mi, spacing=1.05)
    glyph('wp_r', '赏', (-0.82, -0.1, -1.25), 0.2, mi)
    box('wp_seal', (0.72, -0.11, -1.25), (0.3, 0.01, 0.3), emis('wp_seal', '#b81e24'))
    glyph('wp_sealg', '令', (0.72, -0.13, -1.25), 0.2, toon('wp_sealg', '#f0d8c0', glow=False))

def p_yuanshi_purse():
    pcam(2.2, 0.6, tilt=22)
    lathe('yp_bag', (-0.35, 0, 0), [(0.0, 0), (0.55, 0.1), (0.72, 0.45), (0.6, 0.85), (0.22, 1.08), (0.18, 1.18), (0.34, 1.35), (0.0, 1.4)], toon('yp_bag', '#a8402a', hi='#e07a5a', thr=0.45, hthr=0.86, nz=0.2, nsc=1.5, lines=('Z', 6, 0.12, 0.55)), seg=16, sx=1.0, sy=0.85)
    torus('yp_tie', (-0.35, 0, 1.13), 0.2, 0.035, toon('yp_cord', '#e0b040', thr=0.4), seg=20, rs=5)
    cyl('yp_tail', (-0.15, -0.1, 1.12), (0.1, -0.25, 0.75), 0.025, 0.02, toon('yp_cord', '#e0b040'), seg=5)
    disc('yp_mouth', (-0.35, 0, 1.38), 0.32, toon('yp_in', '#3a1a12'), seg=16)
    mst = toon('yp_stone', '#d8f0ff', shade='#8ab0d0', hi='#ffffff', thr=0.42, hthr=0.78, nz=0.05)
    rnd = random.Random(5)
    for k, (x, y, z, s) in enumerate(((0.55, -0.2, 0.12, 0.2), (0.85, 0.0, 0.1, 0.17), (0.7, -0.45, 0.09, 0.15), (0.35, -0.55, 0.08, 0.13), (0.95, -0.35, 0.08, 0.13), (0.62, -0.15, 0.36, 0.15), (-0.32, -0.05, 1.5, 0.12))):
        sphere('yp_s%d' % k, (x, y, z), s, mst, sc=(1, 0.9, 0.75), sub=1, smooth=False, disp=0.25, seed=k)
        halo('yp_sh%d' % k, (x, y - 0.25, z), s * 2.4, '#b8e0ff', 0.35, 2.0)

def p_auction_gu():
    pcam(2.0, 0.45, tilt=28)
    mj = toon('ag_jade', '#5aa888', hi='#c8f0d8', thr=0.42, hthr=0.82, nz=0.1, nsc=2)
    box('ag_box', (0, 0, 0.25), (1.6, 1.1, 0.5), mj, bevel=0.04)
    box('ag_in', (0, 0, 0.47), (1.4, 0.9, 0.06), toon('ag_silk', '#c02030', hi='#ff7a7a', thr=0.42, hthr=0.8))
    lid = box('ag_lid', (0, 0, 0), (1.6, 1.1, 0.14), mj, bevel=0.03); lid.rotation_euler = (D(-70), 0, 0); lid.location = (0, 0.62, 0.95)
    for k in range(4): box('ag_gold%d' % k, ((-0.8 if k < 2 else 0.8), (-0.55 if k % 2 == 0 else 0.55), 0.25), (0.06, 0.06, 0.5), toon('ag_g', '#e0b040', thr=0.4))
    mb = toon('ag_body', '#e8b030', hi='#fff0a0', thr=0.42, hthr=0.78, nz=0.05)
    for k in range(4): sphere('ag_seg%d' % k, (0, -0.05 - k * 0.16 + 0.2, 0.62), 0.12 - 0.015 * k, mb, sc=(1, 0.9, 0.7), sub=2)
    sphere('ag_head', (0, 0.32, 0.64), 0.09, mb, sub=2)
    for sd in (-1, 1):
        for k in range(3): cyl('ag_leg%d%d' % (sd, k), (sd * 0.08, 0.15 - k * 0.12, 0.6), (sd * 0.26, 0.2 - k * 0.15, 0.52), 0.015, 0.01, toon('ag_leg', '#7a4a1a'), seg=4, smooth=False)
        cyl('ag_ant%d' % sd, (sd * 0.04, 0.38, 0.68), (sd * 0.2, 0.55, 0.85), 0.01, 0.006, toon('ag_leg', '#7a4a1a'), seg=4)
        vs = [V((sd * 0.05, 0.15, 0.7)), V((sd * 0.45, 0.25, 0.85)), V((sd * 0.55, -0.15, 0.78)), V((sd * 0.12, -0.25, 0.7))]
        mkobj('ag_wing%d' % sd, vs, [(0, 1, 2, 3)], emis('ag_wing', '#fff0c0', alpha=0.75), nofs=True, recalc=False)
    halo('ag_h', (0, -0.3, 0.7), 1.0, '#ffe080', 0.4, 2.0)

def p_red_candles():
    pcam(1.9, 0.75, tilt=8)
    for sd in (-1, 1): candle('rc_c%d' % sd, (sd * 0.45, 0, 0.15), h=1.0, r=0.13, col='#d01c20', seed=sd + 3, halo_r=0.9, xi=True)
    for sd in (-1, 1):  # 龙凤金纹（简化：螺旋金带）
        pts = [V((sd * 0.45 + 0.14 * math.cos(t * 0.6), 0.14 * math.sin(t * 0.6) - 0.0, 0.25 + t * 0.06)) for t in range(14)]
        ribbon('rc_d%d' % sd, pts, 0.05, toon('rc_gold', '#e8b840', thr=0.4), taper=False)

def p_thunder_bolt():
    pcam(4.0, 0, tilt=0, lens=50)
    bolt('tb', (0.3, 0, 1.9), (-0.4, 0, -1.9), seed=7, w=0.16, branches=4, jag=0.14)

def p_abacus():
    pcam(1.8, 0.2, tilt=35)
    mw = toon('ab_wood', '#5a3420', hi='#9a6a40', thr=0.45, hthr=0.86)
    for sd in (-1, 1):
        box('ab_s%d' % sd, (sd * 0.8, 0, 0.06), (0.08, 0.7, 0.12), mw); box('ab_e%d' % sd, (0, sd * 0.35, 0.06), (1.68, 0.08, 0.12), mw)
    box('ab_bar', (0, 0.12, 0.06), (1.6, 0.04, 0.1), mw)
    mb = toon('ab_bead', '#3a2014', hi='#8a5a3a', thr=0.45, hthr=0.82)
    for i in range(9):
        x = -0.7 + i * 0.175; cyl('ab_r%d' % i, (x, -0.33, 0.06), (x, 0.33, 0.06), 0.008, 0.008, toon('ab_rod', '#c8b080'), seg=4, smooth=False)
        rr = random.Random(i)
        for k in range(2): sphere('ab_ub%d%d' % (i, k), (x, 0.2 + k * 0.07 if rr.random() < 0.6 else 0.14 + k * 0.07, 0.06), 0.06, mb, sc=(1, 0.5, 0.9), sub=1, smooth=False)
        for k in range(5): sphere('ab_lb%d%d' % (i, k), (x, -0.3 + k * 0.07 + (0.06 if k >= rr.randint(2, 5) else 0), 0.06), 0.06, mb, sc=(1, 0.5, 0.9), sub=1, smooth=False)

def _flag(prefix, col, gl_col, h=3.0, w=1.1, ln=1.5, txt='商', tassel=True):
    p = V((-0.75, 0, -h / 2))
    banner(prefix, p, h, w, ln, col, seed=3, tatter=False)
    glyph(prefix + '_g', txt, p + V((ln * 0.48, -0.15, h - w * 0.55 - ln * 0.07)), w * 0.6, toon(prefix + 'gl', gl_col, glow=False))
    lathe(prefix + '_tip', p + V((0, 0, h)), [(0.08, 0), (0.0, 0.25)], toon('ag_g', '#e0b040', thr=0.4), seg=8)
    if tassel:
        for k in range(4): cyl('%s_ts%d' % (prefix, k), p + V((0.1 + k * ln / 3.2, 0, h - w - k * ln * 0.05)), p + V((0.1 + k * ln / 3.2, 0, h - w - 0.25 - k * ln * 0.05)), 0.03, 0.01, toon('ag_g', '#e0b040'), seg=4)

def p_banner_shang(): pcam(3.4, 0, tilt=0); _flag('bs', '#d8a838', '#7a2410')
def p_shang_banner(): pcam(3.4, 0, tilt=0); _flag('sb', '#c42420', '#f4d060', h=3.2, w=1.3, ln=1.7)

def p_beast_silhouettes():
    camera((0, -26, 4), (0, 2, 1.6), lens=50)
    for k in range(16):
        rr = random.Random(k + 31); x = -6.5 + (k % 6) * 2.4 + rr.uniform(-0.6, 0.6) + (k // 6) * 1.1; y = (k // 6) * 2.6 + rr.uniform(-0.5, 0.5)
        beast('bsx%d' % k, (x, y, 0), rr.uniform(0.9, 1.3), '#4a2e24', seed=k, face=-1, mat=toon('bsx', '#4a2e24', nz=0, thr=0.5, hthr=1))
    cloud('bsxdust', (0, 9, 0.5), 3, toon('bpdust2', '#c8946a', shade='#8a5e48', nz=0.25, nsc=0.2, thr=0.5, hthr=1), seed=3, n=12, flat=0.5, spread=2.5)

def p_bowl():
    pcam(1.2, 0.2, tilt=30)
    lathe('bw', (0, 0, 0), [(0.18, 0), (0.2, 0.05), (0.42, 0.22), (0.5, 0.4), (0.46, 0.4), (0.38, 0.26), (0.0, 0.1)], toon('bw', '#d8ccb0', hi='#fff8e8', thr=0.42, hthr=0.84), seg=24)
    box('bw_chip', (0.48, -0.12, 0.39), (0.12, 0.1, 0.06), toon('bw_chip', '#a89880'))
    torus('bw_line', (0, 0, 0.34), 0.45, 0.012, toon('bw_l', '#4a6a9a'), seg=32, rs=4)

def p_bun():
    pcam(1.1, 0.25, tilt=25)
    mb = toon('bun', '#f6f0e0', shade='#d0c4a8', hi='#ffffff', thr=0.42, hthr=0.82)
    sphere('bun', (0, 0, 0.25), 0.45, mb, sc=(1, 1, 0.62), sub=3)
    for k in range(10):
        a = k * 0.628; cyl('bun_p%d' % k, (math.cos(a) * 0.08, math.sin(a) * 0.08, 0.53), (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.45), 0.012, 0.006, toon('bun_l', '#c8b898'), seg=4)
    for k in range(3): halo('bun_st%d' % k, ((k - 1) * 0.15, -0.3, 0.8 + k * 0.12), 0.18, '#ffffff', 0.3, 1.5)

def p_burning_carts():
    pcam(4.0, 1.2, tilt=12)
    wagon('bc', (0, 0, 0), rot=D(15), cargo='#6a5040', wreck=True)
    flame('bcf', (0, 0.4, 0.3), 2.6, 1.6, seed=5, halo_r=3.0, lean=0.25)

def p_candle():
    pcam(1.3, 0.45, tilt=10)
    candle('cd', (0, 0, 0.2), h=0.6, r=0.1, col='#f0e8d4', seed=9, halo_r=0.8)

def p_cart(): pcam(4.2, 1.2, tilt=14); wagon('ct', (0, 0, 0), rot=D(25), cargo='#c8a870')

def p_clan_seal():
    pcam(1.4, 0.45, tilt=20)
    mj = toon('cs_jade', '#e8dcb8', hi='#fffaf0', thr=0.42, hthr=0.84, nz=0.1, nsc=2)
    box('cs_base', (0, 0, 0.25), (0.7, 0.7, 0.5), mj, bevel=0.03)
    box('cs_ink', (0, 0, 0.015), (0.7, 0.7, 0.03), emis('cs_ink', '#c01c22'))
    sphere('cs_knob', (0, 0, 0.72), 0.26, mj, sc=(1.1, 0.85, 0.8), sub=2)
    sphere('cs_head', (0, -0.2, 0.85), 0.13, mj, sub=2)
    torus('cs_ring', (0, 0, 0.6), 0.2, 0.03, toon('ag_g', '#e0b040'), seg=20, rs=4)
    cyl('cs_cord', (0.15, 0, 0.6), (0.45, -0.1, 0.1), 0.02, 0.02, toon('cs_cord', '#c02028'), seg=4)
    glyph('cs_g', '商', (0, -0.36, 0.25), 0.36, toon('cs_g', '#a8402a', glow=False))

def person_sil(name, c, s, col, seed=0):
    c = V(c); rnd = random.Random(seed); m = emis('psil_' + col, col)
    lathe(name, c, [(0.32 * s, 0), (0.22 * s, 0.9 * s), (0.18 * s, 1.35 * s), (0.0, 1.42 * s)], m, seg=8, sx=1.0, sy=0.6)
    sphere(name + '_h', c + V((0, 0, 1.58 * s)), 0.15 * s, m, sub=1)
    if rnd.random() < 0.5: lathe(name + '_hat', c + V((0, 0, 1.68 * s)), [(0.3 * s, 0), (0.0, 0.14 * s)], m, seg=8)

def p_crowd_silhouettes():
    camera((0, -15, 1.6), (0, 2, 1.1), lens=50)
    for row in range(3):
        for k in range(9):
            rr = random.Random(row * 50 + k); x = -4.6 + k * 1.15 + rr.uniform(-0.25, 0.25) + row * 0.5
            person_sil('cr%d_%d' % (row, k), (x, row * 1.6, 0), rr.uniform(0.95, 1.15), ('#2a1e24', '#3a2c34', '#4a3a44')[row], seed=k + row)

def p_dream_shards():
    pcam(2.4, 0, tilt=0)
    rnd = random.Random(4)
    for k in range(14):
        c = V((rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3), rnd.uniform(-1, 1))); n = rnd.randint(3, 5); vs = []
        for i in range(n):
            a = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3); r = rnd.uniform(0.12, 0.3)
            vs.append(c + Euler((rnd.uniform(-0.6, 0.6), 0, rnd.uniform(0, 3))).to_matrix() @ V((math.cos(a) * r, 0, math.sin(a) * r)))
        mkobj('ds%d' % k, vs, [tuple(range(n))], toon('ds_' + str(k % 3), ('#ffd0e0', '#ffe8b0', '#e8d0ff')[k % 3], hi='#ffffff', thr=0.4, hthr=0.7, nz=0), recalc=False)
        halo('dsh%d' % k, c - V((0, 0.3, 0)), 0.35, ('#ffb0d0', '#ffe080', '#c8a8ff')[k % 3], 0.35, 2)

def p_fangyuan_token():
    pcam(1.8, 0.1, tilt=5)
    mj = toon('ft_jade', '#2a3a3a', hi='#6a9a8a', thr=0.45, hthr=0.82, nz=0.1, nsc=2)
    box('ft', (0, 0, 0.1), (0.7, 0.12, 1.1), mj, bevel=0.06)
    box('ft_rim', (0, -0.05, 0.1), (0.62, 0.04, 1.0), toon('ft_rim', '#c8a040', thr=0.4), bevel=0.02)
    box('ft_in', (0, -0.075, 0.1), (0.54, 0.02, 0.92), mj)
    glyph('ft_g', '方', (0, -0.1, 0.32), 0.32, toon('ft_g', '#f0c860', glow=False)); glyph('ft_g2', '源', (0, -0.1, -0.08), 0.32, toon('ft_g', '#f0c860', glow=False))
    torus('ft_ring', (0, 0, 0.75), 0.08, 0.025, toon('ft_rim', '#c8a040'), seg=16, rs=4, rot=(D(90), 0, 0))
    cyl('ft_cord', (0, 0, 0.83), (0, 0, 0.95), 0.015, 0.015, toon('cs_cord', '#c02028'), seg=4)
    lathe('ft_tas', (0, 0, -0.95), [(0.0, 0), (0.12, 0.08), (0.05, 0.45), (0, 0.47)], toon('cs_cord', '#c02028'), seg=8)
    cyl('ft_tc', (0, 0, -0.48), (0, 0, -0.45), 0.02, 0.02, toon('cs_cord', '#c02028'), seg=4)
    halo('ft_h', (0, -0.4, 0.1), 1.0, '#ffb060', 0.25, 2)

def p_flames(): pcam(2.6, 1.1, tilt=0); flame('fl', (0, 0, 0), 2.2, 1.2, seed=12, halo_r=2.4, lean=0.15)

def p_furnace():
    pcam(4.0, 1.9, tilt=8)
    mbz = toon('rfbronze', '#8a6a3a', hi='#d8b070', thr=0.45, hthr=0.85, nz=0.15, lines=('Z', 3, 0.06, 0.7))
    lathe('fn', (0, 0, 0), [(1.3, 0), (1.4, 0.2), (1.15, 0.4), (1.3, 1.6), (1.1, 2.2), (0.6, 2.7), (0.45, 3.3), (0.55, 3.45), (0, 3.45)], mbz, seg=10, smooth=False)
    for k in range(3): torus('fnr%d' % k, (0, 0, 0.7 + k * 0.55), 1.28 - 0.02 * k, 0.05, toon('rfgold', '#c8a050', thr=0.4), seg=40, rs=6)
    box('fnm', (0, -1.22, 0.85), (0.9, 0.1, 0.6), emis('rfmouth', '#ffb040'))
    flame('fnf', (0, -1.3, 0.6), 0.45, 0.35, seed=3, halo_r=1.2, tongues=3)
    for k in range(3): lathe('fnleg%d' % k, (math.cos(k * 2.09) * 1.0, math.sin(k * 2.09) * 1.0, -0.4), [(0.18, 0), (0.12, 0.4), (0, 0.4)], mbz, seg=6, smooth=False)

def p_gu_worm():
    pcam(1.6, 0.2, tilt=30)
    mg = toon('gw', '#7ac860', hi='#d8ff9a', thr=0.42, hthr=0.8, nz=0.05)
    for k in range(9):
        t = k / 8; sphere('gw%d' % k, (-0.6 + t * 1.2, 0.15 * math.sin(t * 6), 0.12 + 0.08 * math.sin(t * 3.14)), 0.13 * (1 - 0.35 * abs(t - 0.35)), mg, sc=(0.8, 1, 0.9), sub=2)
    sphere('gw_e0', (-0.66, -0.08, 0.2), 0.03, emis('gw_e', '#1a1a1a'), sub=1); sphere('gw_e1', (-0.66, 0.08, 0.2), 0.03, emis('gw_e', '#1a1a1a'), sub=1)
    halo('gw_h', (0, -0.4, 0.2), 0.9, '#9aff7a', 0.3, 2)

def p_hairpin():
    pcam(1.8, 0.0, tilt=0)
    mg = toon('hp_g', '#e0b040', hi='#fff0a0', thr=0.4, hthr=0.8)
    cyl('hp_s', (-0.75, 0, -0.55), (0.45, 0, 0.35), 0.025, 0.008, mg, seg=8)
    c = V((0.5, -0.02, 0.4))
    for k in range(5):
        a = k * 1.2566; sphere('hp_p%d' % k, c + V((math.cos(a) * 0.12, 0, math.sin(a) * 0.12)), 0.1, toon('hp_jade', '#e8f4ff', hi='#ffffff', thr=0.42, hthr=0.8), sc=(1, 0.35, 1), sub=2)
    sphere('hp_c', c - V((0, 0.04, 0)), 0.06, mg, sub=2)
    for k in range(3): cyl('hp_t%d' % k, c + V((0.05 * (k - 1), 0, -0.1)), c + V((0.08 * (k - 1), 0, -0.45 - 0.05 * k)), 0.006, 0.006, mg, seg=4)
    for k in range(3): sphere('hp_tb%d' % k, c + V((0.08 * (k - 1), 0, -0.47 - 0.05 * k)), 0.03, toon('hp_pearl', '#ffd0d8', thr=0.4), sub=1)

def p_immortal_eye():
    pcam(2.6, 0, tilt=0)
    n = 32; vs = []
    for i in range(n):
        t = i / n * 2 * math.pi; vs.append(V((math.cos(t) * 1.2, 0, math.sin(t) * 0.55 * abs(math.sin(t)) ** 0.25 * (1 if math.sin(t) >= 0 else 0.85))))
    mkobj('ie_white', vs, [tuple(range(n))], emis('ie_w', '#fff8f0'), recalc=False)
    disc('ie_iris', (0, -0.02, 0), 0.42, emis('ie_i', '#e8a060'), seg=40, rot=(D(90), 0, 0)); disc('ie_iris2', (0, -0.03, 0), 0.3, emis('ie_i2', '#c86a8a'), seg=40, rot=(D(90), 0, 0), nofs=True)
    disc('ie_pupil', (0, -0.04, 0), 0.15, emis('ie_p', '#2a1020'), seg=32, rot=(D(90), 0, 0), nofs=True)
    disc('ie_hl', (0.12, -0.05, 0.12), 0.06, emis('ie_hl', '#ffffff'), seg=16, rot=(D(90), 0, 0), nofs=True)
    for k in range(9):
        t = math.pi * (0.15 + 0.7 * k / 8); p = V((math.cos(t) * 1.2, -0.01, math.sin(t) * 0.55 * abs(math.sin(t)) ** 0.25))
        cyl('ie_lash%d' % k, p, p + V((math.cos(t) * 0.18, 0, 0.22)), 0.02, 0.005, emis('ie_lash', '#3a1a2a'), seg=4, smooth=False)
    halo('ie_h', (0, -0.2, 0), 2.2, '#ffd0e0', 0.45, 1.6)

def p_jade_token():
    pcam(1.6, 0.05, tilt=0)
    mj = toon('jt', '#8ad0a8', hi='#e0fff0', thr=0.42, hthr=0.8, nz=0.1, nsc=3)
    torus('jt_r', (0, 0, 0.1), 0.38, 0.11, mj, seg=40, rs=12, rot=(D(90), 0, 0))
    disc('jt_c', (0, -0.02, 0.1), 0.2, mj, seg=24, rot=(D(90), 0, 0))
    glyph('jt_g', '商', (0, -0.05, 0.1), 0.22, toon('jt_g', '#2a6a4a', glow=False))
    cyl('jt_cord', (0, 0, 0.6), (0, 0, 0.95), 0.015, 0.015, toon('cs_cord', '#c02028'), seg=4)
    lathe('jt_tas', (0, 0, -0.85), [(0.0, 0), (0.1, 0.08), (0.04, 0.5), (0, 0.52)], toon('cs_cord', '#c02028'), seg=8)

def p_ledger():
    pcam(1.8, 0.1, tilt=50)
    mp = toon('lg_p', '#f0e6c8', shade='#c8b890', thr=0.3, hthr=1, nz=0.03)
    for sd in (-1, 1):
        nx = 8; vs = []; f = []
        for j in range(2):
            for i in range(nx + 1):
                u = i / nx; x = sd * u * 0.7; z = 0.12 * math.sin(u * math.pi * 0.5) * (1 - u) + 0.05
                vs.append(V((x, -0.5 + j, z)))
        f = [(i, i + 1, nx + 2 + i, nx + 1 + i) if sd > 0 else (i, nx + 1 + i, nx + 2 + i, i + 1) for i in range(nx)]
        mkobj('lg_pg%d' % sd, vs, f, mp, smooth=True, recalc=False)
        for k in range(6):
            x = sd * (0.12 + k * 0.09); box('lg_col%d%d' % (sd, k), (x, 0, 0.16 - 0.02 * k * (1 if sd else 0)), (0.012, 0.8, 0.004), emis('lg_l', '#b04030'))
            glyph('lg_t%d%d' % (sd, k), '元石百', (x - sd * 0.045, 0.0, 0.17), 0.06, toon('lg_ink', INK, glow=False), rot=(0, 0, D(-90)))
    box('lg_cov', (0, 0, 0.0), (1.5, 1.08, 0.04), toon('lg_cov', '#3a4a6a'))

def p_lotus_seal():
    pcam(2.0, 0.3, tilt=30)
    for ring, (n, L_, z, col) in enumerate(((10, 0.85, 0.0, '#f0c050'), (8, 0.65, 0.12, '#ffd870'), (6, 0.42, 0.26, '#fff0b0'))):
        for k in range(n):
            a = 2 * math.pi * k / n + ring * 0.3; vs = [V((0, 0, z))]
            for j in range(7):
                t = j / 6; r = L_ * t; w = L_ * 0.32 * math.sin(math.pi * t); up = L_ * 0.5 * t * t
                vs.append(V((math.cos(a) * r - math.sin(a) * w, math.sin(a) * r + math.cos(a) * w, z + up)))
            for j in range(6, -1, -1):
                t = j / 6; r = L_ * t; w = L_ * 0.32 * math.sin(math.pi * t); up = L_ * 0.5 * t * t
                vs.append(V((math.cos(a) * r + math.sin(a) * w, math.sin(a) * r - math.cos(a) * w, z + up)))
            nn = len(vs); mkobj('ls%d_%d' % (ring, k), vs, [(0, i, i + 1) for i in range(1, nn - 1)], toon('ls_' + col, col, hi='#fffbe8', thr=0.4, hthr=0.8), recalc=True)
    sphere('ls_c', (0, 0, 0.3), 0.14, emis('ls_c', '#fff8d0'), sub=2)
    halo('ls_h', (0, -0.5, 0.3), 1.6, '#ffe080', 0.4, 1.8)

def p_love_gu():
    pcam(1.8, 0.0, tilt=0)
    mb = toon('lv_b', '#f07aa0', hi='#ffd0e0', thr=0.42, hthr=0.8)
    for k in range(3): sphere('lv_bd%d' % k, (0, 0, 0.18 - k * 0.2), 0.1 - 0.015 * k, mb, sc=(0.8, 0.8, 1.1), sub=2)
    for sd in (-1, 1):
        for up in (1, -1):
            n = 20; vs = [V((sd * 0.06, -0.02, 0.05 * up))]
            for i in range(n + 1):
                t = i / n * math.pi; r = (0.75 if up > 0 else 0.45) * (math.sin(t) ** 0.8)
                ang = (D(20) + t * 0.55) * up
                vs.append(V((sd * (0.06 + r * math.cos(ang - D(10) * up)), -0.02, 0.05 * up + r * math.sin(ang) * (1 if up > 0 else 1))))
            mkobj('lv_w%d%d' % (sd, up), vs, [(0, i, i + 1) if sd > 0 else (0, i + 1, i) for i in range(1, len(vs) - 1)], toon('lv_w', '#ff9ac0', hi='#ffe8f0', thr=0.4, hthr=0.75, nz=0), recalc=False)
        cyl('lv_ant%d' % sd, (sd * 0.03, 0, 0.26), (sd * 0.22, 0, 0.55), 0.012, 0.008, toon('lv_a', '#a03a5a'), seg=4)
        sphere('lv_antb%d' % sd, (sd * 0.22, 0, 0.56), 0.035, emis('lv_heart', '#ff4a7a'), sub=1)
    # 翅心
    for sd in (-1, 1): sphere('lv_hrt%d' % sd, (sd * 0.42, -0.05, 0.3), 0.08, emis('lv_heart', '#ff4a7a'), sc=(1, 0.3, 1), sub=2)
    halo('lv_h', (0, -0.3, 0.1), 1.3, '#ff90b8', 0.4, 1.8)

def p_lure_powder():
    pcam(1.5, 0.15, tilt=35)
    lathe('lp_bot', (0.3, 0.1, 0), [(0.12, 0), (0.22, 0.1), (0.24, 0.35), (0.08, 0.5), (0.07, 0.6), (0.1, 0.62), (0, 0.62)], toon('lp_bot', '#e8ecf0', hi='#ffffff', thr=0.42, hthr=0.82, lines=('Z', 12, 0.05, 0.6)), seg=14)
    cyl('lp_cork', (0.3, 0.1, 0.62), (0.3, 0.1, 0.7), 0.07, 0.06, toon('lp_cork', '#a06a3a'), seg=8)
    vs = [V((-0.55, -0.2, 0.01)), V((0.05, -0.35, 0.01)), V((0.15, 0.2, 0.01)), V((-0.45, 0.35, 0.01))]
    mkobj('lp_paper', vs, [(0, 1, 2, 3)], toon('lp_paper', '#d8c89a', thr=0.3, hthr=1), recalc=False)
    sphere('lp_pile', (-0.2, 0.0, 0.02), 0.25, toon('lp_pow', '#9a5a8a', hi='#d8a8c8', thr=0.4, hthr=0.85, nz=0.2, nsc=4), sc=(1.2, 1, 0.35), sub=2, smooth=False, disp=0.2, seed=2)
    halo('lp_h', (-0.2, -0.3, 0.2), 0.6, '#c87ab8', 0.3, 2)

def p_maze_gate():
    pcam(4.0, 1.6, tilt=6)
    mwm = toon('mzwall', '#d08a80', hi='#ffd0c0', thr=0.46, hthr=0.86, nz=0.18, nsc=0.3, lines=('Z', 0.9, 0.05, 0.85))
    torus('mg_arch', (0, 0, 2.0), 1.4, 0.4, mwm, seg=40, rs=10, rot=(D(90), 0, 0))
    for sd in (-1, 1): box('mg_p%d' % sd, (sd * 1.4, 0, 1.0), (0.85, 0.85, 2.0), mwm, bevel=0.3)
    disc('mg_in', (0, 0.1, 1.8), 1.0, emis('mg_in', '#fff0d8'), seg=32, rot=(D(90), 0, 0), nofs=True)
    box('mg_inb', (0, 0.1, 0.9), (2.0, 0.02, 1.8), emis('mg_in', '#fff0d8'), nofs=True)
    rune_ring('mg_lotus', (0, -0.42, 2.0), 1.4, 0.18, '#ffd070', n=16, rot=(D(90), 0, 0), seed=3)
    halo('mg_h', (0, -0.6, 1.6), 2.4, '#ffe0b0', 0.35, 1.8)

def p_nine_dragon_coffin():
    camera((-3.5, -17, 3.0), (-3.5, 0, 1.6), lens=40)
    mbz = toon('ndc_b', '#6a6040', hi='#b8a870', thr=0.45, hthr=0.86, nz=0.15, lines=('X', 2.0, 0.05, 0.6))
    box('ndc', (2.2, 0, 0.6), (4.4, 2.0, 1.2), mbz, bevel=0.1); box('ndc_lid', (2.2, 0, 1.32), (4.6, 2.2, 0.25), mbz, bevel=0.06)
    md = toon('ndc_d', '#3a3a30', hi='#8a8a68', thr=0.46, hthr=0.86, nz=0.1)
    for k in range(9):
        dy = (k % 3 - 1) * 1.3; dz = (k // 3 - 1) * 1.3
        p0 = V((-0.2, dy * 0.3, 0.7 + dz * 0.25)); p1 = V((-9.5, dy, 2.0 + dz * 1.4)); pts = []
        for i in range(16):
            t = i / 15; pts.append(p0.lerp(p1, t) + V((0, 0.15 * math.sin(t * 7 + k), 0.45 * math.sin(t * 8 + k * 0.7))))
        for i in range(15):
            r0 = 0.26 * (1 - 0.55 * i / 15); cyl('ndc_s%d_%d' % (k, i), pts[i], pts[i + 1], r0, r0 * 0.94, md, seg=8)
        hd = pts[-1]; sphere('ndc_h%d' % k, hd + V((-0.2, 0, 0)), 0.3, md, sc=(1.4, 0.9, 0.8), sub=2)
        for sd in (-1, 1): cyl('ndc_hn%d%d' % (k, sd), hd + V((0, sd * 0.12, 0.2)), hd + V((0.35, sd * 0.3, 0.75)), 0.06, 0.01, toon('ndc_hn', '#d8c8a0'), seg=5)
        cyl('ndc_ch%d' % k, V((0.0, dy * 0.3, 0.8 + dz * 0.2)), pts[0], 0.03, 0.03, toon('dmchain', '#4a4048'), seg=4)

def p_price_tag():
    pcam(1.6, 0.1, tilt=0)
    vs = [V((-0.3, 0, 0.5)), V((0.3, 0, 0.5)), V((0.3, 0, -0.6)), V((0, 0, -0.75)), V((-0.3, 0, -0.6))]
    ob = mkobj('pt', vs, [(0, 4, 3, 2, 1)], toon('pt', '#c8a070', hi='#e8c898', thr=0.42, hthr=0.86, lines=('Z', 6, 0.08, 0.7)), recalc=False)
    md = ob.modifiers.new('so', 'SOLIDIFY'); md.thickness = 0.04
    torus('pt_h', (0, -0.03, 0.4), 0.05, 0.015, toon('pt_h', '#3a2a1a'), seg=12, rs=4, rot=(D(90), 0, 0))
    cyl('pt_str', (0, -0.03, 0.45), (0.2, -0.03, 0.85), 0.01, 0.01, toon('cs_cord', '#c02028'), seg=4)
    glyph('pt_g', '价', (0, -0.05, 0.1), 0.3, toon('pt_ink', INK, glow=False)); glyph('pt_g2', '翻倍', (0, -0.05, -0.3), 0.18, toon('pt_red', '#b81e24', glow=False))

def _map(prefix, W, H, roll=True, tokens=False):
    mp = toon(prefix + 'p', '#e8d8a8', shade='#c0aa78', thr=0.3, hthr=1, nz=0.05)
    nx, ny = 12, 8; vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx - 0.5; v = j / ny - 0.5; vs.append(V((u * W, v * H, 0.03 * math.sin(u * 7) + 0.02)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    mkobj(prefix, vs, f, mp, smooth=True, recalc=False)
    if roll:
        for sd in (-1, 1):
            cyl(prefix + '_r%d' % sd, (sd * W / 2, -H / 2 - 0.1, 0.08), (sd * W / 2, H / 2 + 0.1, 0.08), 0.08, 0.08, toon('rfwood', '#5a3a28'), seg=10)
    me = emis(prefix + 'ink', '#5a4a3a')
    rnd = random.Random(len(prefix))
    for k in range(7):
        x = rnd.uniform(-W * 0.4, W * 0.4); y = rnd.uniform(-H * 0.35, H * 0.35)
        for j in range(3): lathe('%s_m%d_%d' % (prefix, k, j), (x + j * 0.12 - 0.12, y, 0.05), [(0.08, 0), (0.0, 0.1 + 0.04 * (j == 1))], toon(prefix + 'mt', '#8a7a5a'), seg=4, smooth=False)
    pts = [V((-W * 0.4 + W * 0.8 * t, H * 0.25 * math.sin(t * 5), 0.06)) for t in [i / 14 for i in range(15)]]
    for i in range(14):
        if i % 2 == 0: cyl('%s_rt%d' % (prefix, i), pts[i], pts[i + 1], 0.015, 0.015, emis(prefix + 'route', '#c02028'), seg=4, smooth=False, nofs=True)
    glyph(prefix + '_city', '商', (W * 0.4, H * 0.25 * math.sin(5), 0.07), 0.22, toon(prefix + 'g', '#b81e24', glow=False), rot=(0, 0, 0))
    if tokens:
        for k in range(6):
            x = rnd.uniform(-W * 0.4, W * 0.4); y = rnd.uniform(-H * 0.35, H * 0.35)
            lathe('%s_tk%d' % (prefix, k), (x, y, 0.04), [(0.07, 0), (0.06, 0.12), (0.03, 0.18), (0, 0.18)], toon('tk_' + str(k % 2), ('#2a2a3a', '#e8e0d0')[k % 2], thr=0.4), seg=10)

def p_route_map(): pcam(2.8, 0, tilt=55); _map('rm', 2.6, 1.6)
def p_strategy_map(): pcam(2.8, 0, tilt=45); _map('sm', 2.4, 1.8, roll=False, tokens=True)

def p_sancha_pillar():
    pcam(6.0, 2.6, tilt=5)
    ms = toon('sp_rock', '#7a7a8a', hi='#c8c8d8', thr=0.48, hthr=0.86, nz=0.25, nsc=0.6, lines=('Z', 1.2, 0.06, 0.7))
    for k, (x, h) in enumerate(((-0.9, 3.8), (0, 5.2), (0.9, 3.4))):
        lathe('sp%d' % k, (x, 0, 0), [(0.7, 0), (0.55, h * 0.5), (0.3, h * 0.85), (0.05, h)], ms, seg=7, smooth=False, rot=k)
    lathe('sp_base', (0, 0, -0.4), [(2.0, 0), (1.6, 0.8), (0, 0.8)], ms, seg=9, smooth=False)
    light_beam('sp_beam', (0, -0.6, 9), (0, -0.6, 5.0), 0.3, '#fff0c0', 0.3)
    halo('sp_h', (0, -1.2, 5.2), 1.6, '#fff0c0', 0.5, 2)

def p_shangji_eagle(): camera((0, -40, 0), (0, 0, 0), lens=50); eagle('se', (0, 0, 0), 2.0, col='#3a4460', wing_up=0.3)

def p_veil():
    pcam(2.4, 0.2, tilt=0)
    drape('vl', -0.9, 0.9, 1.0, -0.9, 0, toon('vl', '#d01c24', hi='#ff6a6a', thr=0.42, hthr=0.86, lines=('X', 3, 0.08, 0.6)), nx=16, ny=12, folds=7)
    for k in range(9):
        x = -0.88 + k * 0.22; cyl('vl_t%d' % k, (x, 0.05, -0.9), (x, 0.05, -1.08), 0.02, 0.008, toon('ag_g', '#e0b040'), seg=4)
        sphere('vl_b%d' % k, (x, 0.05, -1.1), 0.03, toon('ag_g', '#e0b040'), sub=1)
    glyph('vl_g', '喜', (0, -0.15, 0.1), 0.6, toon('vl_g', '#f0c040', glow=False))

def p_willow_branch():
    pcam(2.2, 0.0, tilt=0)
    mw = toon('wb', '#7a9a4a', hi='#b8d880', thr=0.45, hthr=0.85, nz=0.05)
    pts = curve_pts((-0.9, 0, 0.8), (0.7, 0, -0.9), (0.4, 0, 0.3), n=14)
    for i in range(13): cyl('wb_s%d' % i, pts[i], pts[i + 1], 0.025 * (1 - i / 14) + 0.006, 0.025 * (1 - (i + 1) / 14) + 0.006, toon('wb_bark', '#6a5a3a'), seg=5)
    vs = []; f = []
    for i in range(1, 14):
        q = pts[i]; sd = (-1) ** i; ll = 0.22
        b = len(vs); vs += [q, q + V((sd * ll * 0.3, -0.01, -ll * 0.3)), q + V((sd * ll * 0.45, -0.01, -ll)), q + V((sd * ll * 0.05, -0.01, -ll * 0.55))]; f.append((b, b + 1, b + 2, b + 3))
    mkobj('wb_l', vs, f, mw, recalc=False)

def p_zhangzhu_spear():
    pcam(4.4, 0, tilt=0)
    cyl('zs_shaft', (0, 0, -2.0), (0, 0, 1.6), 0.05, 0.045, toon('zs_s', '#6a4a30', lines=('Z', 6, 0.06, 0.7)), seg=8)
    lathe('zs_tip', (0, 0, 1.6), [(0.07, 0), (0.12, 0.1), (0.1, 0.35), (0.0, 0.62)], toon('zs_tip', '#c8ccd8', hi='#ffffff', thr=0.42, hthr=0.8), seg=4, sx=1.0, sy=0.25)
    lathe('zs_tas', (0, 0, 1.28), [(0.04, 0.32), (0.2, 0.1), (0.0, 0)], toon('zs_red', '#c02028', lines=('Z', 10, 0.2, 0.5)), seg=10)
    cyl('zs_butt', (0, 0, -2.0), (0, 0, -2.15), 0.055, 0.03, toon('zs_tip', '#c8ccd8'), seg=8)

def p_xi_papercut():
    pcam(1.8, 0, tilt=0)
    disc('xp_bg', (0, 0.02, 0), 0.85, toon('xp_bg', '#d81820', thr=0.3, hthr=1, glow=False), seg=48, rot=(D(90), 0, 0))
    shuangxi('xp', (0, -0.02, 0), 0.9, toon('xp_g', '#f6d060', glow=False))
    for k in range(16):
        a = 2 * math.pi * k / 16; disc('xp_sc%d' % k, (math.cos(a) * 0.78, -0.02, math.sin(a) * 0.78), 0.05, toon('xp_g', '#f6d060', glow=False), seg=12, rot=(D(90), 0, 0), nofs=True)

PROPS = dict(wanted_poster=p_wanted_poster, yuanshi_purse=p_yuanshi_purse, auction_gu=p_auction_gu, red_candles=p_red_candles, thunder_bolt=p_thunder_bolt,
             abacus=p_abacus, banner_shang=p_banner_shang, shang_banner=p_shang_banner, beast_silhouettes=p_beast_silhouettes, bowl=p_bowl, bun=p_bun,
             burning_carts=p_burning_carts, candle=p_candle, cart=p_cart, clan_seal=p_clan_seal, crowd_silhouettes=p_crowd_silhouettes, dream_shards=p_dream_shards,
             fangyuan_token=p_fangyuan_token, flames=p_flames, furnace=p_furnace, gu_worm=p_gu_worm, hairpin=p_hairpin, immortal_eye=p_immortal_eye,
             jade_token=p_jade_token, ledger=p_ledger, lotus_seal=p_lotus_seal, love_gu=p_love_gu, lure_powder=p_lure_powder, maze_gate=p_maze_gate,
             nine_dragon_coffin=p_nine_dragon_coffin, price_tag=p_price_tag, route_map=p_route_map, strategy_map=p_strategy_map, sancha_pillar=p_sancha_pillar,
             shangji_eagle=p_shangji_eagle, veil=p_veil, willow_branch=p_willow_branch, zhangzhu_spear=p_zhangzhu_spear, xi_papercut=p_xi_papercut)

def build_prop(k):
    random.seed(2); PROPS[k]()
