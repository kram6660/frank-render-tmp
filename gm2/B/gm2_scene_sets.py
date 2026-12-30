# gm2_scene_sets.py — 诡秘之主 gm2 场景（sets_helpers+sets_new_helpers 拷自 sxc；sets_vic.py 维多利亚 helpers；sets_gm1.py gm1 16 景原样；sets_gm2.py 本篇 13 新景）
# 约定：相机在 -Y 看 +Y；人物站位 y≈0、x∈[-3,3] 留空；far=天空+远景，mid=人物所在地面与主体，fg=画面两侧/底部前景框（中央留空）

def ground(name, col, x=(-120, 120), y=(-12, 260), amp=0.5, freq=0.05, nx=60, ny=60, flat_center=True, mat=None, z0=0.0, nofs=True, lines=None):
    def zf(xx, yy):
        z = amp * noise.noise(V((xx * freq, yy * freq, 0.3))) + amp * 0.4 * noise.noise(V((xx * freq * 3, yy * freq * 3, 1.7)))
        if flat_center:
            k = min(1, (abs(xx) / 8) ** 2 + max(0, (yy - 8) / 30) ** 2); z *= k
        return z0 + z
    m = mat or toon('gr_' + col, col, nz=0.22, nsc=0.08, thr=0.4, hthr=1, lines=lines, patch=(cmix(AMB, '#ffffff', 0.5), 0.05, 0.56))
    return grid(name, x[0], x[1], y[0], y[1], nx, ny, zf, m, smooth=True, nofs=nofs)

def hall(name, c, W, Dp, H, tile='#3a6a8a', ridge='#2a4a60', pillar='#b03a2a', wall='#d8c8a8', base='#e8e4dc', beam='#2a7a7a',
         tiers=2, ncol=6, plat_h=1.0, lift=0.55, gold='#e8c050'):
    c = V(c)
    mt, mr_, mp, mw, mb, mbe = (toon(name + 't', tile, lines=('X', 3.0, 0.18, 0.55), thr=0.42), toon(name + 'r', ridge), toon(name + 'p', pillar, nz=0.1),
                                 toon(name + 'w', wall, lines=('X', 2.2, 0.12, 0.6)), toon(name + 'b', base, nz=0.12), toon(name + 'be', beam, lines=('Z', 6, 0.2, 0.4)))
    box(name + '_plat', c + V((0, 0, plat_h / 2)), (2 * W + 2.4, 2 * Dp + 2.4, plat_h), mb)
    box(name + '_plat2', c + V((0, -0.2, plat_h + 0.12)), (2 * W + 1.6, 2 * Dp + 1.4, 0.24), mb)
    z0 = plat_h + 0.24
    for i in range(ncol):
        x = -W + 2 * W * i / (ncol - 1)
        for yy in (-Dp + 0.3,):
            p = c + V((x, yy, z0)); cyl('%s_col%d' % (name, i), p, p + V((0, 0, H)), 0.32, 0.29, mp, seg=12)
            cyl('%s_cb%d' % (name, i), p, p + V((0, 0, 0.22)), 0.48, 0.44, mb, seg=12)
    box(name + '_wall', c + V((0, 0.6, z0 + H / 2)), (2 * W - 0.4, 2 * Dp - 1.2, H), mw)
    # 门扇
    md = toon(name + 'door', cmix(pillar, '#000000', 0.25), lines=('X', 4, 0.25, 0.7))
    for i in range(ncol - 1):
        x = -W + 2 * W * (i + 0.5) / (ncol - 1)
        box('%s_door%d' % (name, i), c + V((x, -Dp + 1.15, z0 + H * 0.45)), (2 * W / (ncol - 1) - 0.9, 0.12, H * 0.82), md)
    box(name + '_beam', c + V((0, -Dp + 0.3, z0 + H + 0.3)), (2 * W + 0.8, 0.5, 0.6), mbe)
    box(name + '_beam2', c + V((0, 0, z0 + H + 0.75)), (2 * W + 0.6, 2 * Dp + 0.2, 0.3), mp)
    zr = z0 + H + 0.9
    if tiers >= 2:
        roof_hip(name + '_r1', c + V((0, 0, zr)), W + 1.2, Dp + 1.2, 1.3, mt, lift=lift * 0.8, over=1.12, conc=1.3, thick=0.2)
        box(name + '_u', c + V((0, 0, zr + 1.3 + 0.9)), (2 * W * 0.78, 2 * Dp * 0.7, 2.0), mw)
        box(name + '_ub', c + V((0, -Dp * 0.7 - 0.05, zr + 1.3 + 1.7)), (2 * W * 0.8, 0.4, 0.5), mbe)
        zr += 1.3 + 2.0
        roof_hip(name + '_r2', c + V((0, 0, zr)), W * 0.95, Dp * 0.8, 3.2, mt, lift=lift, over=1.25, conc=1.6, thick=0.22, ridge_mat=toon(name + 'gold', gold, thr=0.4))
    else:
        roof_hip(name + '_r2', c + V((0, 0, zr)), W + 0.6, Dp + 0.4, 3.4, mt, lift=lift, over=1.22, conc=1.6, thick=0.22, ridge_mat=toon(name + 'gold', gold, thr=0.4))
    # 匾额
    box(name + '_plaque', c + V((0, -Dp - 0.1, z0 + H + 0.2)), (2.2, 0.12, 0.9), toon(name + 'pl', '#2a3a6a'))
    box(name + '_plaqueb', c + V((0, -Dp - 0.12, z0 + H + 0.2)), (2.5, 0.08, 1.15), toon(name + 'gold', gold, thr=0.4))

def pavilion(name, c, n, rad, h, tile='#3a4a5a', pillar='#a83a2a', base='#c8c0b0', missing=None, gold='#d8b050'):
    c = V(c); mp = toon(name + 'p', pillar, nz=0.1); mb = toon(name + 'b', base)
    lathe(name + '_base', c, [(rad * 1.35, 0), (rad * 1.35, 0.5), (rad * 1.25, 0.6), (0, 0.6)], mb, seg=n, smooth=False, rot=math.pi / n)
    for i in range(n):
        a = 2 * math.pi * i / n; p = c + V((rad * math.cos(a), rad * math.sin(a), 0.6))
        hh = h if missing is None or i != missing else h * 0.45
        cyl('%s_c%d' % (name, i), p, p + V((0, 0, hh)), 0.16, 0.14, mp, seg=10)
        if missing is not None and i == missing:  # 断柱：斜截碎口
            sphere('%s_brk' % name, p + V((0, 0, hh)), 0.19, mb, sc=(1, 1, 0.5), sub=1, smooth=False, disp=0.6, seed=3)
    # 檐枋 + 美人靠
    for i in range(n):
        if missing is not None and (i == missing or (i + 1) % n == missing): continue
        a = 2 * math.pi * i / n; b = 2 * math.pi * (i + 1) / n
        p = c + V((rad * math.cos(a), rad * math.sin(a), 0.6 + h - 0.25)); q = c + V((rad * math.cos(b), rad * math.sin(b), 0.6 + h - 0.25))
        cyl('%s_bm%d' % (name, i), p, q, 0.12, 0.12, mp, seg=6, smooth=False)
        if i != 3 % n:
            p2 = p - V((0, 0, h - 0.8)); q2 = q - V((0, 0, h - 0.8)); cyl('%s_bn%d' % (name, i), p2, q2, 0.07, 0.07, mp, seg=6)
    ob = roof_poly(name + '_roof', c + V((0, 0, 0.6 + h - 0.1)), n, rad * 1.55, rad * 1.2, toon(name + 't', tile, lines=('Z', 5, 0.14, 0.5)), lift=0.55, conc=1.8,
                   rot=0.0, finial_mat=toon(name + 'g', gold, thr=0.4))
    if missing is not None:
        # 删掉缺角那一扇区的瓦面 → 「一缺」
        me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
        a0 = 2 * math.pi * missing / n; kill = []
        for f in bm.faces:
            cc = f.calc_center_median() - (c + V((0, 0, 0)))
            ang = math.atan2(cc.y, cc.x); dd = math.atan2(math.sin(ang - a0), math.cos(ang - a0))
            r = math.hypot(cc.x, cc.y)
            if abs(dd) < math.pi / n * 0.9 and r > rad * 0.45 + 0.6 * noise.noise(V((ang * 3, 0, 0))): kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
        # 断椽
        for k in range(4):
            aa = a0 + (k - 1.5) * 0.12; p = c + V((rad * 0.5 * math.cos(aa), rad * 0.5 * math.sin(aa), 0.6 + h + 0.6))
            cyl('%s_rf%d' % (name, k), p, p + V((math.cos(aa) * rad * (0.9 + 0.2 * k % 2), math.sin(aa) * rad, -0.5 - 0.1 * k)), 0.05, 0.04, mp, seg=5, smooth=False)

def tower(name, c, tiers=7, r0=3.2, th=3.0, body='#d8ccb8', tile='#2a3a5a', pillar='#8a2a2a', gold='#e0b850', top_glow='#9ac8ff'):
    c = V(c); z = 0.0; n = 8
    mb = toon(name + 'b', body, lines=('Z', 2.0, 0.08, 0.5)); mt = toon(name + 't', tile, lines=('Z', 4, 0.14, 0.5)); mp = toon(name + 'p', pillar)
    lathe(name + '_base', c, [(r0 * 1.8, 0), (r0 * 1.8, 1.5), (r0 * 1.5, 1.6), (r0 * 1.5, 2.4), (0, 2.4)], toon(name + 'st', '#b8b0a8'), seg=8, smooth=False, rot=math.pi / 8)
    z = 2.4
    for k in range(tiers):
        r = r0 * (1 - 0.075 * k); hh = th * (1 - 0.05 * k)
        lathe('%s_body%d' % (name, k), c + V((0, 0, z)), [(r, 0), (r, hh), (0, hh)], mb, seg=n, smooth=False, rot=math.pi / 8)
        for i in range(n):  # 角柱
            a = 2 * math.pi * i / n + math.pi / 8; p = c + V((r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), z))
            cyl('%s_cl%d_%d' % (name, k, i), p, p + V((0, 0, hh)), 0.14, 0.14, mp, seg=6, smooth=False)
        # 窗：朝前那面一个发光窗
        box('%s_win%d' % (name, k), c + V((0, -r * 0.93, z + hh * 0.5)), (r * 0.45, 0.1, hh * 0.45), emis('twin', '#ffd890'))
        roof_poly('%s_roof%d' % (name, k), c + V((0, 0, z + hh)), n, r * 1.45, 1.1, mt, lift=0.5, conc=1.3, rot=math.pi / 8, rings=6, thick=0.18)
        z += hh + 0.55
    # 塔刹 + 浑天仪
    lathe(name + '_spire', c + V((0, 0, z)), [(0.6, 0), (0.5, 0.6), (0.25, 0.8), (0.3, 1.6), (0.15, 2.0), (0.06, 4.0), (0, 4.2)], toon(name + 'g', gold, thr=0.4), seg=12)
    mg = toon(name + 'arm', gold, thr=0.4)
    for k, rot in enumerate(((0, 0, 0), (D(90), 0, 0), (D(90), 0, D(60)), (D(66), 0, D(-30)))):
        torus('%s_arm%d' % (name, k), c + V((0, 0, z + 2.0)), 1.6 + 0.15 * k, 0.06, mg, seg=64, rs=6, rot=rot)
    sphere(name + '_orb', c + V((0, 0, z + 2.0)), 0.55, emis('orb', '#e8f4ff'))
    halo(name + '_orbh', c + V((0, -1, z + 2.0)), 5.5, top_glow, 0.55, 2.4)
    return z

def palisade(name, p0, p1, h, col='#6a4a32', n=20, seed=0, r=0.18):
    p0, p1 = V(p0), V(p1); rnd = random.Random(seed); m = toon('pal_' + col, col, lines=('Z', 3, 0.12, 0.4))
    for i in range(n):
        p = p0.lerp(p1, (i + rnd.uniform(-0.2, 0.2)) / (n - 1)); hh = h * rnd.uniform(0.8, 1.15); lean = V((rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), 0))
        cyl('%s%d' % (name, i), p, p + V((0, 0, hh)) + lean, r, r * 0.9, m, seg=7, smooth=False)
        lathe('%st%d' % (name, i), p + V((0, 0, hh)) + lean, [(r * 0.9, 0), (0, h * 0.18)], m, seg=7, smooth=False)
    mr = toon('rope', '#8a7050')
    for zz in (0.3, 0.75):
        cyl(name + 'rope%.1f' % zz, p0 + V((0, -0.2, h * zz)), p1 + V((0, -0.2, h * zz)), 0.06, 0.06, mr, seg=6)

def tent(name, c, r, h, col='#8a6a4a', stripe='#5a3a2a', seed=0):
    c = V(c); rnd = random.Random(seed)
    m = toon('tent_' + col, col, nz=0.25, nsc=1.5, lines=('Z', 1.6, 0.18, 0.5))
    prof = [(r, 0), (r * 0.92, h * 0.25), (r * 0.6, h * 0.65), (r * 0.12, h * 0.98), (0, h)]
    lathe(name, c, prof, m, seg=9, smooth=False, rot=rnd.uniform(0, 1))
    mp = toon('tpole', '#4a3020')
    for k in range(4):
        a = k * 1.6 + seed; cyl('%s_p%d' % (name, k), c + V((0, 0, h * 0.85)), c + V((math.cos(a) * 0.5, math.sin(a) * 0.5, h * 1.35)), 0.05, 0.04, mp, seg=5, smooth=False)
    # 门帘（暗三角）
    box(name + '_door', c + V((0, -r * 0.88, h * 0.22)), (r * 0.5, 0.1, h * 0.42), toon('tdoor', '#2a1a18', glow=False))
    # 毛皮挂片
    sphere(name + '_fur', c + V((r * 0.5, -r * 0.6, h * 0.45)), r * 0.25, toon('fur', '#c8b090', nz=0.3), sc=(1, 0.3, 0.8), sub=1, smooth=False, disp=0.3, seed=seed)

def cage(name, c, w, d, h, col='#5a3a26', seed=0):
    c = V(c); m = toon('cage_' + col, col, lines=('Z', 3, 0.12, 0.4))
    for zz in (0.1, h):
        for (a, b) in (((-w, -d), (w, -d)), ((w, -d), (w, d)), ((w, d), (-w, d)), ((-w, d), (-w, -d))):
            cyl('%s_f%.1f%d%d' % (name, zz, a[0], a[1]), c + V((a[0], a[1], zz)), c + V((b[0], b[1], zz)), 0.1, 0.1, m, seg=6, smooth=False)
    nb = int(w * 4)
    for i in range(nb + 1):
        x = -w + 2 * w * i / nb
        for yy in (-d, d):
            cyl('%s_b%d%d' % (name, i, yy), c + V((x, yy, 0)), c + V((x + 0.05 * math.sin(i * 3), yy, h + 0.15)), 0.06, 0.055, m, seg=6, smooth=False)
    for j in range(int(d * 4) + 1):
        y = -d + 2 * d * j / int(d * 4)
        for xx in (-w, w):
            cyl('%s_s%d%d' % (name, j, xx), c + V((xx, y, 0)), c + V((xx, y, h + 0.15)), 0.06, 0.055, m, seg=6, smooth=False)

def campfire(name, c, s=1.0, seed=0):
    c = V(c); ml = toon('log', '#5a3a26', lines=('X', 2, 0.15, 0.5))
    for k in range(6):
        a = k * math.pi / 3 + 0.3; cyl('%s_log%d' % (name, k), c + V((math.cos(a) * 0.9 * s, math.sin(a) * 0.9 * s, 0.05)), c + V((math.cos(a) * 0.15 * s, math.sin(a) * 0.15 * s, 0.7 * s)), 0.1 * s, 0.08 * s, ml, seg=6, smooth=False)
    ms = toon('fstone', '#6a6070')
    for k in range(9):
        a = k * 2 * math.pi / 9; rock('%s_st%d' % (name, k), c + V((math.cos(a) * 1.25 * s, math.sin(a) * 1.25 * s, 0)), 0.28 * s, ms, seed=seed + k)
    flame(name + '_fl', c + V((0, 0, 0.15 * s)), 1.9 * s, 0.7 * s, seed=seed, halo_r=3.2 * s)

def spear(name, p, d, L, col='#4a3a2a', tip='#9aa0b0'):
    p = V(p); d = V(d).normalized(); q = p + d * L
    cyl(name, p, q, 0.04, 0.035, toon('spear_' + col, col), seg=6, smooth=False)
    lathe(name + '_t', q, [(0.0, -0.02), (0.09, 0.0), (0.0, 0.42)], toon('steel', tip, hthr=0.7), seg=4, smooth=False)
    ob = OBJS[-1]; ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); ob.location = q
    ob.data.transform(Matrix.Translation(-q)); ob.location = q

def mtn_layers(prefix, specs):
    """specs: [(y, h, col, seed, x0, x1)] 远山多层（雾自动淡出）"""
    for k, (y, h, col, seed, x0, x1) in enumerate(specs):
        ridge('%s%d' % (prefix, k), x0, x1, y, h, toon('%s_m%d' % (prefix, k), col, nz=0.15, nsc=0.05, thr=0.48, hthr=0.9), seed=seed)

def light_beam(name, top, bottom, w, col, alpha=0.18):
    top, bottom = V(top), V(bottom)
    vs = [top + V((-w * 0.5, 0, 0)), top + V((w * 0.5, 0, 0)), bottom + V((w, 0, 0)), bottom + V((-w, 0, 0))]
    return mkobj(name, vs, [(0, 1, 2, 3)], emis('beam_%s_%.2f' % (col, alpha), col, alpha=alpha), nofs=True, recalc=False)

def water(name, c, sx, sy, cols, lines_freq=1.2, wid=0.22, nofs=True):
    """水面：平涂 + 横向浪纹条带（透视自动压缩）"""
    m = bpy.data.materials.new(name); nt, N, L = _nodes(m)
    o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission')
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # 远近渐变底色
    mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -sy; mr.inputs[2].default_value = sy; L.new(sep.outputs['Y'], mr.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'LINEAR'
    cr.elements[0].color = hx(cols[0]); cr.elements[1].color = hx(cols[1]); L.new(mr.outputs[0], ramp.inputs[0])
    col = ramp.outputs[0]
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = lines_freq
    wv.inputs['Distortion'].default_value = 6; wv.inputs['Detail'].default_value = 2; wv.inputs['Detail Scale'].default_value = 1.5
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = (0.15, 1.0, 1.0); L.new(tc.outputs['Object'], vm.inputs[0])
    L.new(vm.outputs[0], wv.inputs['Vector'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 1 - wid; L.new(wv.outputs['Fac'], gt.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(gt.outputs[0], mx.inputs['Factor']); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = hx(cols[2])
    col = mx.outputs[2]
    if len(cols) > 3:
        lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = wid * 0.6; L.new(wv.outputs['Fac'], lt.inputs[0])
        mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; L.new(lt.outputs[0], mx2.inputs['Factor']); L.new(col, mx2.inputs[6]); mx2.inputs[7].default_value = hx(cols[3])
        col = mx2.outputs[2]
    col = _fog(nt, N, L, col, True)
    L.new(col, e.inputs['Color']); L.new(e.outputs[0], o.inputs[0])
    return grid(name, c[0] - sx, c[0] + sx, c[1] - sy, c[1] + sy, 8, 8, lambda x, y: c[2], m, smooth=False, nofs=nofs)

def glints(name, x_of_y, y0, y1, n, col, seed=0, w=1.2):
    """水面金光碎片：沿反射柱的横向短条"""
    rnd = random.Random(seed); vs = []; f = []
    for k in range(n):
        t = rnd.random() ** 1.6; y = y0 + (y1 - y0) * t; x = x_of_y(y) + rnd.gauss(0, 1) * (0.6 + y * 0.035)
        ww = w * (0.4 + y * 0.03) * rnd.uniform(0.4, 1.4); hh = 0.05 + y * 0.004
        b = len(vs); vs += [V((x - ww, y - hh, 0.02)), V((x + ww, y - hh, 0.02)), V((x + ww, y + hh, 0.02)), V((x - ww, y + hh, 0.02))]; f.append((b, b + 1, b + 2, b + 3))
    return mkobj(name, vs, f, emis('gl_' + col, col), nofs=True, recalc=False)

def rune_ring(name, c, R, w, col, n=36, rot=(0, 0, 0), alpha=1.0, seed=0):
    """符文环：内外两道细环 + 均布刻符小块（发光）"""
    m = emis('rr_%s' % col, col)
    disc(name + '_o', c, R, m, seg=128, rot=rot, r_in=R - w * 0.12, nofs=True)
    disc(name + '_i', c, R - w * 0.88, m, seg=128, rot=rot, r_in=R - w, nofs=True)
    M = Euler(rot).to_matrix(); rnd = random.Random(seed); vs = []; f = []
    for i in range(n):
        a = 2 * math.pi * i / n; rr = R - w * 0.5
        for k in range(rnd.randint(2, 4)):
            u = rnd.uniform(-0.3, 0.3) * w; v = rnd.uniform(-0.25, 0.25) * w; s = w * rnd.uniform(0.06, 0.16); t = w * rnd.uniform(0.02, 0.05)
            ca, sa = math.cos(a), math.sin(a); horiz = rnd.random() < 0.5
            dx, dy = (s, t) if horiz else (t, s)
            loc = [(-dx, -dy), (dx, -dy), (dx, dy), (-dx, dy)]
            b = len(vs)
            for (px, py) in loc:
                rx = rr + v + py; tx = u + px
                vs.append(V(c) + M @ V((rx * ca - tx * sa, rx * sa + tx * ca, 0.01)))
            f.append((b, b + 1, b + 2, b + 3))
    mkobj(name + '_runes', vs, f, m, nofs=True, recalc=False)

def stones_on_board(prefix, c, cell, cols, n, seed, r=0.42, rot=(0, 0, 0), size=19):
    rnd = random.Random(seed); used = set()
    M = Euler(rot).to_matrix()
    for k in range(n):
        while True:
            i, j = rnd.randint(0, size - 1), rnd.randint(0, size - 1)
            if (i, j) not in used: used.add((i, j)); break
        p = V(c) + M @ V(((i - (size - 1) / 2) * cell, (j - (size - 1) / 2) * cell, r * 0.35))
        col = cols[k % 2]
        sphere('%s%d' % (prefix, k), p, r, toon('stone_' + col, col, hi=cmix(col, '#ffffff', 0.55), hthr=0.8, thr=0.45), sc=(1, 1, 0.45), sub=2)

def board(name, c, size_m, cells=19, base='#1a2050', line='#8ab8ff', rim='#c8a860', rot=(0, 0, 0), glow_pts=True):
    """星盘棋局：方盘网格（发光线）+ 外环星宿刻度"""
    c = V(c); M = Euler(rot).to_matrix(); hs = size_m / 2
    box(name + '_slab', c + M @ V((0, 0, -0.4)), (size_m * 1.12, size_m * 1.12, 0.8), toon(name + 'b', base, nz=0.2, nsc=0.2))
    ml = emis(name + 'ln', line); vs = []; f = []; w = size_m * 0.0035
    for k in range(cells):
        t = -hs + size_m * k / (cells - 1)
        for (a, b) in (((t - w, -hs), (t + w, hs)), ((-hs, t - w), (hs, t + w))):
            bb = len(vs); vs += [c + M @ V((a[0], a[1], 0.02)), c + M @ V((b[0], a[1], 0.02)), c + M @ V((b[0], b[1], 0.02)), c + M @ V((a[0], b[1], 0.02))]; f.append((bb, bb + 1, bb + 2, bb + 3))
    mkobj(name + '_grid', vs, f, ml, nofs=True, recalc=False)
    if glow_pts:
        for (i, j) in ((3, 3), (3, 9), (3, 15), (9, 3), (9, 9), (9, 15), (15, 3), (15, 9), (15, 15)):
            p = c + M @ V(((i - 9) * size_m / 18, (j - 9) * size_m / 18, 0.03)); disc('%s_star%d%d' % (name, i, j), p, size_m * 0.012, ml, seg=16, rot=rot, nofs=True)
    rune_ring(name + '_ring', c + M @ V((0, 0, 0.01)), size_m * 0.78, size_m * 0.08, rim, n=28, rot=rot, seed=5)


# ======================= 商心慈篇新增 helpers =======================
FONT = {}
FONTF = dict(brush='MaShanZheng-Regular.ttf', serif='OldStandard-Bold.ttf', display='PlayfairDisplay.ttf', cjk='NotoSansSC-sub.otf', cjkb='NotoSansSCB-sub.otf')
def glyph(name, ch, loc, size, mat, rot=(D(90), 0, 0), extrude=0.0, spacing=1.0, font='brush', align='CENTER'):
    fp = os.path.join(_here, FONTF.get(font, font))
    if not os.path.exists(fp): print('NOFONT', fp); return None
    if font not in FONT: FONT[font] = bpy.data.fonts.load(fp)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = ch; cu.font = FONT[font]; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.space_character = spacing
    cu.materials.append(mat); ob = bpy.data.objects.new(name, cu); S.collection.objects.link(ob); tag(ob, nofs=True)
    ob.location = loc; ob.rotation_euler = rot
    return ob

def shuangxi(name, loc, size, mat):
    """囍（字体缺字）= 两个「喜」并排紧贴"""
    x, y, z = loc
    glyph(name + 'a', '喜', (x - size * 0.31, y, z), size, mat, spacing=1.0)
    glyph(name + 'b', '喜', (x + size * 0.31, y, z), size, mat, spacing=1.0)

def wall_tiled(name, p0, p1, h, col='#b8b4ac', tile='#3a3e48', th=0.5):
    p0, p1 = V(p0), V(p1); d = p1 - p0; L = d.length; ang = math.atan2(d.y, d.x); c = (p0 + p1) / 2
    box(name, c + V((0, 0, h / 2)), (L, th, h), toon('wt_' + col, col, nz=0.25, nsc=0.25, lines=('Z', 1.6, 0.05, 0.75)), rot=ang)
    box(name + '_cap', c + V((0, 0, h + 0.12)), (L + 0.4, th + 0.8, 0.24), toon('wtt_' + tile, tile, lines=('X', 4, 0.22, 0.5)), rot=ang)
    box(name + '_rg', c + V((0, 0, h + 0.34)), (L + 0.5, 0.32, 0.22), toon('wtr_' + tile, cmix(tile, '#000000', 0.25)), rot=ang)

def wheel(name, c, r, rot_z, mat, axis='y'):
    c = V(c); R = Matrix.Rotation(rot_z, 3, 'Z')
    torus(name, c, r, r * 0.09, mat, seg=28, rs=6, rot=(D(90), 0, rot_z))
    for k in range(8):
        a = k * math.pi / 4; p = c + R @ V((math.cos(a) * r, 0, math.sin(a) * r))
        cyl('%s_s%d' % (name, k), c, p, r * 0.04, r * 0.04, mat, seg=5, smooth=False)
    cyl(name + '_hub', c + R @ V((0, -r * 0.15, 0)), c + R @ V((0, r * 0.15, 0)), r * 0.14, r * 0.14, mat, seg=10)

def wagon(name, c, rot=0.0, cargo='#b89a6a', wood='#6a4a30', crates=False, wreck=False, scale=1.0):
    """货车：车床+侧板+双轮+车辕+货物（盖布包/木箱）。wreck=翻倒散架。"""
    c = V(c); s = scale; R = Matrix.Rotation(rot, 3, 'Z')
    mw = toon('wg_' + wood, wood, lines=('X', 2.5 / s, 0.1, 0.6))
    def P(x, y, z): return c + R @ V((x * s, y * s, z * s))
    if wreck:
        bed = box(name + '_bed', (0, 0, 0), (3.2 * s, 1.6 * s, 0.25 * s), mw)
        bed.rotation_euler = (D(55), 0, rot); bed.location = P(0, 0.3, 0.8)
        box(name + '_sd', P(0.2, -0.9, 0.12), (3.0 * s, 0.1 * s, 0.45 * s), mw, rot=rot + 0.3)
        wheel(name + '_w0', P(-1.2, 1.0, 0.62), 0.62 * s, rot, mw)
        torus(name + '_wflat', P(1.4, -0.9, 0.06), 0.62 * s, 0.06 * s, mw, seg=28, rs=6, rot=(0, 0, 0))
        for k in range(4):
            rr = random.Random(k + len(name)); box('%s_cr%d' % (name, k), P(rr.uniform(-1.8, 1.8), rr.uniform(-1.6, -0.6), 0.25), (0.5 * s, 0.5 * s, 0.5 * s),
                                                    toon('crate', '#8a6a40', lines=('X', 3, 0.1, 0.5)), rot=rr.uniform(0, 3))
        sphere(name + '_cloth', P(0.3, -1.4, 0.1), 0.9 * s, toon('cargo_' + cargo, cargo, nz=0.3, nsc=1.2), sc=(1.4, 0.8, 0.25), sub=2, smooth=False, disp=0.3, seed=3)
        return
    box(name + '_bed', P(0, 0, 1.0), (3.2 * s, 1.6 * s, 0.25 * s), mw, rot=rot)
    for sd in (-1, 1): box('%s_sd%d' % (name, sd), P(0, sd * 0.8, 1.3), (3.2 * s, 0.08 * s, 0.45 * s), mw, rot=rot)
    box(name + '_bk', P(-1.6, 0, 1.3), (0.08 * s, 1.6 * s, 0.45 * s), mw, rot=rot)
    for sd in (-1, 1):
        wheel('%s_w%d' % (name, sd), P(-0.2, sd * 0.95, 0.62), 0.62 * s, rot, mw)
        cyl('%s_sh%d' % (name, sd), P(1.6, sd * 0.55, 1.0), P(3.6, sd * 0.45, 0.55), 0.06 * s, 0.05 * s, mw, seg=6)
    if crates:
        for k, (x, y, z, sz) in enumerate(((-0.8, -0.35, 1.45, 0.65), (-0.8, 0.35, 1.45, 0.65), (0.1, 0, 1.45, 0.7), (-0.8, 0, 2.05, 0.55), (0.9, -0.3, 1.35, 0.45))):
            box('%s_cr%d' % (name, k), P(x, y, z), (sz * s, sz * s, sz * s), toon('crate', '#8a6a40', lines=('X', 3, 0.1, 0.5)), rot=rot + 0.05 * k)
    else:
        sphere(name + '_cargo', P(-0.2, 0, 1.55), 1.0 * s, toon('cargo_' + cargo, cargo, nz=0.25, nsc=1.0, lines=('Z', 1.4 / s, 0.12, 0.55)), sc=(1.45, 0.78, 0.6), sub=3, smooth=True, disp=0.08, seed=2)
        mr = toon('rope', '#8a7050')
        for k in (-0.8, 0.4):
            torus('%s_rp%.1f' % (name, k), P(k - 0.2, 0, 1.55), 0.86 * s, 0.035 * s, mr, seg=24, rs=5, rot=(0, D(90), rot))

def lantern(name, c, r=0.45, col='#e0302a', gold='#d8a840', cord=1.2, halo_col='#ffb060', halo_r=None):
    c = V(c)
    lathe(name, c, [(0.0, -r * 0.95), (r * 0.62, -r * 0.82), (r, -r * 0.35), (r, r * 0.35), (r * 0.62, r * 0.82), (0.0, r * 0.95)], emis('lan_' + col, col), seg=16)
    mg = toon('lang_' + gold, gold, thr=0.4)
    cyl(name + '_t', c + V((0, 0, r * 0.85)), c + V((0, 0, r * 1.05)), r * 0.45, r * 0.45, mg, seg=12)
    cyl(name + '_b', c - V((0, 0, r * 0.85)), c - V((0, 0, r * 1.05)), r * 0.45, r * 0.45, mg, seg=12)
    cyl(name + '_ts', c - V((0, 0, r * 1.05)), c - V((0, 0, r * 1.9)), r * 0.08, r * 0.02, toon('lan_tas', '#c02020'), seg=6)
    if cord: cyl(name + '_cd', c + V((0, 0, r * 1.05)), c + V((0, 0, r * 1.05 + cord)), 0.02, 0.02, toon('cord', '#2a1a10'), seg=4, smooth=False)
    halo(name + '_h', c + V((0, -r * 1.2, 0)), halo_r or r * 3.2, halo_col, 0.3, 2.2)

def candle(name, c, h=0.5, r=0.07, col='#d02828', gold='#c89a3a', seed=0, halo_r=None, xi=False):
    c = V(c)
    lathe(name + '_hd', c - V((0, 0, 0.14)), [(r * 2.6, 0), (r * 2.8, 0.03), (r * 1.2, 0.07), (r * 1.0, 0.11), (r * 2.0, 0.13), (r * 1.8, 0.15)], toon('cdh_' + gold, gold, thr=0.4), seg=14)
    cyl(name, c, c + V((0, 0, h)), r, r * 0.97, toon('cdl_' + col, col, thr=0.38, hthr=0.85), seg=14)
    if xi: glyph(name + '_xi', '喜', c + V((0, -r * 1.02, h * 0.55)), r * 1.3, toon('cdx', '#e8b840', glow=False))
    flame(name + '_f', c + V((0, 0, h)), max(0.12, h * 0.32), max(0.05, h * 0.11), seed=seed, halo_r=halo_r or h * 1.6, halo_col='#ffb050', tongues=1)

def beast(name, c, s, col, seed=0, face=1, mat=None):
    """兽群剪影：躯干+头+角+四腿+背刺"""
    c = V(c); rnd = random.Random(seed); m = mat or toon('beast_' + col, col, nz=0.2, nsc=0.6, thr=0.5, hthr=1)
    sphere(name + '_bd', c + V((0, 0, 1.25 * s)), s, m, sc=(1.45, 0.7, 0.72), sub=2, smooth=False, disp=0.18, seed=seed)
    hd = c + V((face * 1.45 * s, 0, 1.45 * s + rnd.uniform(-0.3, 0.1) * s))
    sphere(name + '_hd', hd, 0.5 * s, m, sc=(1.2, 0.8, 0.8), sub=2, smooth=False, disp=0.15, seed=seed + 1)
    for sd in (-1, 1):
        cyl('%s_hn%d' % (name, sd), hd + V((0, sd * 0.25 * s, 0.25 * s)), hd + V((face * 0.5 * s, sd * 0.4 * s, 0.95 * s)), 0.12 * s, 0.01, m, seg=5, smooth=False)
    for k, (lx, ly) in enumerate(((0.85, -0.3), (0.85, 0.3), (-0.85, -0.3), (-0.85, 0.3))):
        ph = rnd.uniform(-0.45, 0.45)
        cyl('%s_lg%d' % (name, k), c + V((face * lx * s, ly * s, 1.0 * s)), c + V((face * (lx + ph) * s, ly * s, 0)), 0.2 * s, 0.13 * s, m, seg=5, smooth=False)
    for k in range(4):
        x = (0.6 - 0.4 * k) * s * face
        lathe('%s_sp%d' % (name, k), c + V((x, 0, 1.85 * s)), [(0.16 * s, 0), (0, rnd.uniform(0.3, 0.55) * s)], m, seg=5, smooth=False)

def bolt(name, p0, p1, seed=0, w=0.5, col='#eef4ff', core='#ffffff', branches=3, jag=0.16, depth=1):
    """闪电：折线带（朝相机），外层色 + 内芯白 + 分叉"""
    rnd = random.Random(seed); p0, p1 = V(p0), V(p1)
    def strip(nm, a, b, ww, lv):
        L_ = (b - a).length; d = (b - a).normalized(); side = d.cross(V((0, -1, 0)))
        if side.length < 1e-3: side = V((1, 0, 0))
        side.normalize(); n = 10; pts = []
        for i in range(n + 1):
            t = i / n; off = 0 if i in (0, n) else rnd.uniform(-1, 1) * jag * L_
            pts.append(a.lerp(b, t) + side * off)
        for k, (cc, wk) in enumerate(((col, 1.0), (core, 0.38))):
            vs = []; f = []
            for i, p in enumerate(pts):
                tw = ww * wk * (1 - 0.6 * i / n); vs += [p - side * tw - V((0, k * 0.05, 0)), p + side * tw - V((0, k * 0.05, 0))]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
            mkobj('%s_%d' % (nm, k), vs, f, emis('bolt_' + cc, cc), nofs=True, recalc=False)
        if lv > 0:
            for j in range(branches):
                i = rnd.randint(2, n - 3); q = pts[i]; dd = (d + side * rnd.uniform(-1.2, 1.2)).normalized()
                strip('%s_b%d' % (nm, j), q, q + dd * L_ * rnd.uniform(0.2, 0.4), ww * 0.5, lv - 1)
    strip(name, p0, p1, w, depth)
    halo(name + '_h', p0.lerp(p1, 0.5) - V((0, 1.0, 0)), (p1 - p0).length * 0.55, col, 0.22, 2.0)

def cliff(name, x0, side, y0, y1, z0, z1, mat, seed=0, amp=2.0, ny=36, nz=28, lean=0.0, strata=2.4):
    """竖直岩壁：side=-1 左壁（面朝 +x），+1 右壁（面朝 -x）。噪声起伏 + 层理台阶。"""
    vs = []; f = []
    for j in range(nz + 1):
        for i in range(ny + 1):
            y = y0 + (y1 - y0) * i / ny; z = z0 + (z1 - z0) * j / nz
            n = noise.noise(V((y * 0.06 + seed, z * 0.06, seed))) * amp + noise.noise(V((y * 0.25, z * 0.25, seed + 3))) * amp * 0.35
            stp = (z / strata) % 1.0; n += amp * 0.25 * stp
            x = x0 - side * (n + lean * (z - z0))
            vs.append(V((x, y, z)))
    for j in range(nz):
        for i in range(ny):
            a = j * (ny + 1) + i
            f.append((a, a + 1, a + ny + 2, a + ny + 1) if side < 0 else (a, a + ny + 1, a + ny + 2, a + 1))
    return mkobj(name, vs, f, mat, smooth=False, recalc=False)

def drape(name, x0, x1, ztop, zbot, y, mat, sag=0.6, nx=14, ny=10, folds=10, side_gather=0.0):
    """垂幔/帘：顶边 x0..x1，向下垂，带褶（y 方向正弦）。side_gather>0 往一侧收束成三角帘。"""
    vs = []; f = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx; v = j / ny
            x = x0 + (x1 - x0) * u
            if side_gather: x = x0 + (x1 - x0) * u * (1 - side_gather * v ** 1.2)
            z = ztop - (ztop - zbot) * v - sag * math.sin(math.pi * u) * (1 - v) * 0
            vs.append(V((x, y + 0.12 * math.sin(u * folds * math.pi), z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mkobj(name, vs, f, mat, smooth=True, recalc=False)

def swag(name, p0, p1, sag, w, mat, n=16):
    """垂挂彩绸：两点间下垂的带"""
    p0, p1 = V(p0), V(p1); vs = []; f = []
    for i in range(n + 1):
        t = i / n; p = p0.lerp(p1, t) - V((0, 0, sag * 4 * t * (1 - t)))
        vs += [p + V((0, 0, w * 0.5)), p - V((0, 0, w * 0.5))]
    f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)]
    return mkobj(name, vs, f, mat, smooth=True, recalc=False)

def willow(name, c, h, seed=0, trunk='#5a4a3a', leaf='#7a9a5a', n=26, spread=3.2):
    """垂柳：粗干 + 冠顶球 + 垂丝（细枝+两侧小叶）"""
    c = V(c); rnd = random.Random(seed)
    top = c + V((rnd.uniform(-0.4, 0.4), 0, h))
    cyl(name + '_t', c, top, 0.35, 0.18, toon('bark_' + trunk, trunk, nz=0.15, lines=('Z', 3, 0.1, 0.6)), seg=9, smooth=False)
    ml = toon('wil_' + leaf, leaf, nz=0.15, nsc=1.0, thr=0.46)
    cloud(name + '_c', top + V((0, 0, 0.3)), h * 0.3, ml, seed=seed, n=7, flat=0.45, spread=1.0)
    vs = []; f = []
    for k in range(n):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(0.3, 1.0) * spread
        p0 = top + V((math.cos(a) * r0, math.sin(a) * r0 * 0.5, rnd.uniform(-0.2, 0.5))); ln = rnd.uniform(0.45, 0.85) * h
        p1 = p0 + V((rnd.uniform(-0.3, 0.3), 0, -ln))
        for j in range(12):
            q = p0.lerp(p1, (j + 0.5) / 12); sd = (-1) ** j; ll = 0.42
            b = len(vs); vs += [q, q + V((sd * ll * 0.35, -0.02, -ll * 0.3)), q + V((sd * ll * 0.3, -0.02, -ll)), q + V((sd * ll * 0.05, -0.02, -ll * 0.55))]
            f.append((b, b + 1, b + 2, b + 3))
        cyl('%s_st%d' % (name, k), p0, p1, 0.025, 0.012, ml, seg=4, smooth=False, nofs=True)
    mkobj(name + '_dr', vs, f, ml, recalc=False, nofs=True)

def ghoul(name, c, s, col='#1a1418', seed=0):
    """远景僵尸剪影：躯干+头+前伸双臂+拖步腿"""
    c = V(c); rnd = random.Random(seed); m = emis('ghoul_' + col, col)
    lean = rnd.uniform(-0.15, 0.25)
    cyl(name + '_b', c + V((0, 0, 0.9 * s)), c + V((lean * s, 0, 1.7 * s)), 0.28 * s, 0.24 * s, m, seg=6, smooth=False)
    sphere(name + '_h', c + V((lean * s + 0.05 * s, 0, 1.95 * s)), 0.2 * s, m, sub=1, smooth=False)
    for sd in (-1, 1):
        cyl('%s_a%d' % (name, sd), c + V((lean * s + sd * 0.25 * s, 0, 1.6 * s)), c + V((lean * s + sd * 0.35 * s + 0.55 * s, -0.1 * s, 1.55 * s + rnd.uniform(-0.2, 0.15) * s)), 0.07 * s, 0.05 * s, m, seg=5, smooth=False)
        cyl('%s_l%d' % (name, sd), c + V((sd * 0.12 * s, 0, 0.95 * s)), c + V((sd * 0.18 * s + rnd.uniform(-0.25, 0.25) * s, 0, 0)), 0.1 * s, 0.08 * s, m, seg=5, smooth=False)

def stack_logs(name, c, n=9, L=1.6, r=0.14, col='#7a5a3a'):
    c = V(c); m = toon('log_' + col, col, nz=0.1)
    k = 0
    for row in range(3):
        for i in range(n // 3 - row + (1 if row == 0 else 0)):
            x = (i - (n // 3 - row) / 2) * r * 2.05
            cyl('%s%d' % (name, k), c + V((x, -L / 2, r + row * r * 1.75)), c + V((x, L / 2, r + row * r * 1.75)), r, r, m, seg=8, smooth=False); k += 1

def bowl_set(name, c, seed=0, food=('#d8a040', '#c84a2a', '#8ab04a')):
    c = V(c); rnd = random.Random(seed)
    for k in range(3):
        p = c + V((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.2, 0.2), 0))
        lathe('%s_bw%d' % (name, k), p, [(0.08, 0), (0.18, 0.08), (0.22, 0.14), (0.0, 0.14)], toon('bowl', '#f0ece0', thr=0.4), seg=12)
        sphere('%s_fd%d' % (name, k), p + V((0, 0, 0.14)), 0.15, toon('food_' + food[k % 3], food[k % 3], thr=0.4), sc=(1, 1, 0.45), sub=1, smooth=False)
    p = c + V((0.62, 0.05, 0))
    lathe(name + '_jug', p, [(0.08, 0), (0.14, 0.12), (0.12, 0.28), (0.04, 0.36), (0.05, 0.42), (0, 0.42)], toon('jug', '#4a6a8a', thr=0.4), seg=12)

# ======================= 诡秘之主 gm1：维多利亚/蒸汽时代 helpers =======================
# 约定同 sxc：相机在 -Y 看 +Y；人物站位 y≈0、|x|≤3 留空；局部建模（立面朝 -Y，地面 z=0）后用 grp_xf 整组摆放/旋转。

def grp():
    return len(OBJS)

def grp_xf(i0, M):
    bpy.context.view_layer.update()
    for ob in OBJS[i0:]:
        ob.matrix_world = M @ ob.matrix_world

def M_at(c, rotz=0.0, s=1.0):
    return Matrix.Translation(V(c)) @ Matrix.Rotation(rotz, 4, 'Z') @ Matrix.Scale(s, 4)

def piv(ob, p=None):
    """把网格原点移到 p（默认包围盒中心），之后旋转/缩放绕自身转"""
    if p is None:
        vs = [x.co for x in ob.data.vertices]; p = sum(vs, V((0, 0, 0))) / max(1, len(vs))
    p = V(p); ob.data.transform(Matrix.Translation(-p)); ob.location = ob.location + p
    return ob

IRON = '#23262e'
def m_iron(): return toon('iron', IRON, hthr=0.82, nz=0.05)
def m_gold(col='#d8a83a'): return toon('gold_' + col, col, thr=0.4, hthr=0.78, nz=0.05)
def m_wood(col='#4a2c1c', grain=True): return toon('wood_' + col, col, nz=0.08, hthr=0.97, lines=('Z', 7, 0.06, 0.35) if grain else None)
def m_brick(col='#7a3a2e', ax='XZ', name=None, var=0.86):
    return toon(name or ('brk_%s_%s' % (col, ax)), col, nz=0.1, nsc=0.3, brick=dict(ax=ax, scale=1.0, w=0.44, h=0.15, mortar=0.012, var=var, mc=0.72))
def m_stone(col='#a8a49c', ax='XZ', w=1.1, h=0.55, name=None):
    return toon(name or ('stn_%s_%s_%.2f' % (col, ax, w)), col, nz=0.08, brick=dict(ax=ax, scale=1.0, w=w, h=h, mortar=0.01, var=0.9, mc=0.7))
def m_paper(col, stripe=None, ax='X', freq=2.4, zg=None, name=None):
    """墙纸：竖条纹 + 顶部分级压暗"""
    return toon(name or ('pap_%s_%s_%s' % (col, ax, stripe)), col, nz=0.06, nsc=0.4, hthr=1, lines=(ax, freq, 0.22, stripe if stripe is not None else 0.35), zgrad=zg)
def m_floor(col='#5a3a26', ax='YX', w=1.8, h=0.2, name=None):
    return toon(name or ('flr_%s_%s' % (col, ax)), col, nz=0.06, thr=0.4, hthr=1, brick=dict(ax=ax, scale=1.0, w=w, h=h, mortar=0.008, var=0.88, mc=0.55, offset=0.37, freq=1))
def m_cobble(col='#5a5c62', name=None, w=0.34, h=0.22):
    return toon(name or ('cob_' + col), col, nz=0.12, nsc=0.5, thr=0.4, hthr=1, brick=dict(ax='XY', scale=1.0, w=w, h=h, mortar=0.03, var=0.84, mc=0.55))

def window(name, w, h, glass, frame='#e4ddd0', panes=(2, 3), sill='#b8b2a6', lintel='#c8c0b0', depth=0.14, arch=False, glass_fog=True, sash='#3a3430'):
    """立面窗（局部：窗中心在原点，墙面 y=0，朝 -Y）。glass='#hex' 自发光玻璃（亮窗暖黄/暗窗蓝灰）。"""
    mg = emis('gl_%s_%d' % (glass, glass_fog), glass, fog=glass_fog)
    mf = toon('wf_' + frame, frame, nz=0.05); t = 0.09
    box(name + '_gl', (0, -0.02, 0), (w, 0.02, h), mg)
    for s_ in (-1, 1):
        box('%s_fs%d' % (name, s_), (s_ * (w / 2 + t / 2), -depth / 2, 0), (t, depth, h + 2 * t), mf)
    box(name + '_ft', (0, -depth / 2, h / 2 + t / 2), (w + 2 * t, depth, t), mf)
    box(name + '_fb', (0, -depth / 2, -h / 2 - t / 2), (w + 2 * t, depth, t), mf)
    ms = toon('sash_' + sash, sash)
    nx, nz = panes
    for i in range(1, nx):
        box('%s_mv%d' % (name, i), (-w / 2 + w * i / nx, -0.045, 0), (0.035, 0.03, h), ms)
    for j in range(1, nz):
        box('%s_mh%d' % (name, j), (0, -0.045, -h / 2 + h * j / nz), (w, 0.04, 0.035 if j != nz // 2 or nz < 2 else 0.06), ms)
    if sill: box(name + '_sill', (0, -0.14, -h / 2 - t - 0.05), (w + 0.4, 0.3, 0.1), toon('sill_' + sill, sill))
    if lintel:
        if arch:
            disc(name + '_arch', (0, -0.04, h / 2 + t), w / 2 + t, toon('arch_' + lintel, lintel), seg=24, rot=(D(90), 0, 0))
            disc(name + '_archg', (0, -0.05, h / 2 + t), w / 2 - 0.02, mg, seg=24, rot=(D(90), 0, 0))
        else:
            box(name + '_lin', (0, -0.07, h / 2 + t + 0.13), (w + 0.36, 0.16, 0.26), toon('lin_' + lintel, lintel))
            box(name + '_key', (0, -0.1, h / 2 + t + 0.15), (0.22, 0.18, 0.34), toon('lin_' + lintel, lintel))

def gable_roof(name, w, d, H, rh, mat, over=0.35):
    """坡屋顶（脊平行 x）"""
    x0, x1 = -w / 2 - 0.12, w / 2 + 0.12
    vs = [V((x0, -over, H)), V((x1, -over, H)), V((x1, d / 2, H + rh)), V((x0, d / 2, H + rh)), V((x1, d + over, H)), V((x0, d + over, H))]
    f = [(0, 1, 2, 3), (3, 2, 4, 5), (0, 3, 5), (1, 4, 2)]
    return mkobj(name, vs, f, mat, recalc=True)

def mansard(name, w, d, H, rh, mat, inset=0.9):
    vs = [V((-w / 2 - 0.1, -0.2, H)), V((w / 2 + 0.1, -0.2, H)), V((w / 2 - inset * 0.4, inset, H + rh)), V((-w / 2 + inset * 0.4, inset, H + rh)),
          V((w / 2 - inset * 0.4, d - inset, H + rh)), V((-w / 2 + inset * 0.4, d - inset, H + rh)), V((w / 2 + 0.1, d, H)), V((-w / 2 - 0.1, d, H))]
    f = [(0, 1, 2, 3), (3, 2, 4, 5), (1, 6, 4, 2), (0, 3, 5, 7)]
    return mkobj(name, vs, f, mat)

def chimney(name, c, h=2.2, w=0.9, col='#6a3428', pots=3):
    c = V(c); mb = m_brick(col, ax='XZ')
    box(name, c + V((0, 0, h / 2)), (w, 0.6, h), mb)
    box(name + '_cap', c + V((0, 0, h + 0.08)), (w + 0.16, 0.76, 0.16), toon('chcap', '#8a8478'))
    mp = toon('chpot', '#a8603a')
    for k in range(pots):
        x = -w / 2 + w * (k + 0.5) / pots
        lathe('%s_p%d' % (name, k), c + V((x, 0, h + 0.16)), [(0.1, 0), (0.08, 0.35), (0.11, 0.42), (0.0, 0.42)], mp, seg=10)

def townhouse(name, c, w=7.0, floors=3, fh=3.1, col='#7a3a2e', trim='#d8d0c0', roof='#3a3e4a', d=7.0, rotz=0.0, lit=(), dark='#2c3446', litc='#ffc870',
              shop=None, shopc='#2a3a34', door=True, roof_kind='gable', win_cols=None, seed=0, stucco=False, chimneys=2, glass_fog=True, sign=None, sign_font='serif'):
    """维多利亚连排楼（立面朝 -Y）：砖/灰泥墙、腰线、檐口、窗、门廊/店面、坡顶/孟莎顶、烟囱+烟囱帽、落水管。"""
    i0 = grp(); rnd = random.Random(seed); H = floors * fh
    mw = toon('stucco_' + col, col, nz=0.1, nsc=0.4, lines=('Z', 1.2, 0.03, 0.6)) if stucco else m_brick(col)
    mt = toon('trim_' + trim, trim, nz=0.05)
    box(name + '_body', (0, d / 2, H / 2), (w, d, H), mw)
    box(name + '_plinth', (0, -0.06, 0.4), (w + 0.06, 0.18, 0.8), m_stone('#7a786e', w=0.9, h=0.4))
    for f in range(1, floors):
        box('%s_sc%d' % (name, f), (0, -0.07, f * fh), (w + 0.08, 0.16, 0.18), mt)
    box(name + '_corn', (0, -0.22, H + 0.12), (w + 0.5, 0.56, 0.26), mt)
    box(name + '_corn2', (0, -0.12, H - 0.12), (w + 0.25, 0.3, 0.2), mt)
    for k in range(int(w / 0.45)):
        box('%s_dt%d' % (name, k), (-w / 2 + 0.2 + k * 0.45, -0.28, H - 0.3), (0.16, 0.14, 0.16), mt)
    for s_ in (-1, 1):  # 角隅石
        for k in range(int(H / 0.6)):
            ww = 0.5 if k % 2 else 0.34
            box('%s_q%d_%d' % (name, s_, k), (s_ * (w / 2 - ww / 2 + 0.02), -0.03, 0.9 + k * 0.6), (ww, 0.1, 0.5), mt)
    ncol = win_cols or max(2, int(w / 2.1))
    for f in range(floors):
        for i in range(ncol):
            if f == 0 and (shop or (door and i == ncol // 2)): continue
            x = -w / 2 + w * (i + 0.5) / ncol; z = f * fh + fh * (0.5 if f else 0.56)
            g = litc if (f, i) in lit or ('all' in lit) or (rnd.random() < (lit[0] if lit and isinstance(lit[0], float) else 0)) else dark
            j = grp(); window('%s_w%d_%d' % (name, f, i), 1.05, fh * 0.5, g, frame=trim, arch=(f == floors - 1 and roof_kind != 'mansard'), glass_fog=glass_fog)
            grp_xf(j, Matrix.Translation((x, 0, z)))
    if shop:  # 一层店面：大玻璃 + 招牌 + 雨篷
        box(name + '_shopfr', (0, -0.1, 1.5), (w - 0.6, 0.2, 2.9), toon('shopfr_' + shopc, shopc))
        for k in range(3):
            box('%s_shg%d' % (name, k), (-w / 2 + 0.6 + (w - 1.2) * (k + 0.5) / 3, -0.22, 1.45), ((w - 1.6) / 3, 0.04, 1.8), emis('shopgl_' + shop, shop, fog=True))
        box(name + '_fascia', (0, -0.25, 2.75), (w - 0.4, 0.12, 0.55), toon('fascia_' + shopc, shopc))
        if sign: glyph(name + '_sign', sign, (0, -0.33, 2.75), 0.36, toon('signtxt', '#e8d090', glow=False), font=sign_font)
        aw = mkobj(name + '_awn', [V((-w / 2 + 0.3, -0.3, 3.0)), V((w / 2 - 0.3, -0.3, 3.0)), V((w / 2 - 0.3, -1.6, 2.45)), V((-w / 2 + 0.3, -1.6, 2.45))], [(0, 1, 2, 3)],
                   toon('awn_%s' % shopc, cmix(shopc, '#c8b8a0', 0.25), lines=('X', 2.2, 0.5, 0.25)), recalc=False)
    elif door:
        xd = -w / 2 + w * (ncol // 2 + 0.5) / ncol
        box(name + '_door', (xd, -0.02, 1.35), (1.1, 0.1, 2.3), toon('door_' + shopc, cmix(shopc, '#101010', 0.3), lines=('X', 3, 0.1, 0.5)))
        box(name + '_fan', (xd, -0.03, 2.72), (1.1, 0.06, 0.42), emis('fan_' + litc, litc if lit else dark, fog=True))
        for s_ in (-1, 1): box('%s_pil%d' % (name, s_), (xd + s_ * 0.75, -0.12, 1.5), (0.24, 0.26, 3.0), mt)
        box(name + '_pent', (xd, -0.2, 3.1), (1.9, 0.44, 0.24), mt)
        for k in range(3): box('%s_st%d' % (name, k), (xd, -0.35 - k * 0.3, 0.27 - k * 0.09), (1.6 + k * 0.2, 0.32, 0.12), toon('step', '#9a968c'))
        cyl(name + '_knob', (xd + 0.35, -0.1, 1.3), (xd + 0.35, -0.16, 1.3), 0.04, 0.04, m_gold(), seg=8)
    mr = toon('roof_' + roof, roof, lines=('X', 3.5, 0.12, 0.45), nz=0.08)
    if roof_kind == 'mansard':
        mansard(name + '_roof', w, d, H + 0.25, 2.4, mr)
        for i in range(ncol):
            x = -w / 2 + w * (i + 0.5) / ncol; j = grp()
            box('%s_dor%d' % (name, i), (0, 0.55, 1.0), (1.0, 1.0, 1.4), toon('dorm_' + trim, trim))
            box('%s_dorr%d' % (name, i), (0, 0.5, 1.8), (1.2, 1.2, 0.2), mr)
            box('%s_dorg%d' % (name, i), (0, 0.04, 0.95), (0.6, 0.05, 0.85), emis('gl_%s_%d' % (dark, glass_fog), dark, fog=glass_fog))
            grp_xf(j, Matrix.Translation((x, 0, H + 0.4)))
    else:
        gable_roof(name + '_roof', w, d, H + 0.25, 2.2, mr)
    for k in range(chimneys):
        x = (-w / 2 + 0.6) if k == 0 else (w / 2 - 0.6)
        chimney('%s_ch%d' % (name, k), (x, d * 0.5, H + 1.2), h=1.6 + rnd.uniform(0, 0.8), col=cmix(col, '#3a2018', 0.2) if not stucco else '#6a3a2c', pots=rnd.choice((2, 3)))
    sd = rnd.choice((-1, 1))
    cyl(name + '_drain', (sd * (w / 2 - 0.12), -0.12, 0.1), (sd * (w / 2 - 0.12), -0.12, H - 0.1), 0.06, 0.06, m_iron(), seg=8)
    grp_xf(i0, M_at(c, rotz))

def gaslamp(name, c, h=3.6, lit=True, glow_r=2.4, glow_col='#ffc86a', glass='#ffe2a0', alpha=0.42):
    c = V(c); mi = m_iron()
    lathe(name + '_post', c, [(0.17, 0), (0.17, 0.25), (0.12, 0.35), (0.12, 0.7), (0.07, 0.85), (0.055, h - 0.55), (0.08, h - 0.48), (0.05, h - 0.42), (0.0, h - 0.42)], mi, seg=12)
    cyl(name + '_bar', c + V((-0.38, 0, h - 0.95)), c + V((0.38, 0, h - 0.95)), 0.025, 0.025, mi, seg=6, smooth=False)
    lathe(name + '_base', c + V((0, 0, h - 0.42)), [(0.1, 0), (0.16, 0.06), (0.0, 0.06)], mi, seg=4, smooth=False, rot=D(45))
    mg = emis('lampgl_' + glass, glass) if lit else toon('lampglo', '#7a8494', hthr=0.7)
    lathe(name + '_gl', c + V((0, 0, h - 0.36)), [(0.12, 0), (0.2, 0.5), (0.0, 0.5)], mg, seg=4, smooth=False, rot=D(45))
    for k in range(4):
        a = D(45) + k * math.pi / 2
        cyl('%s_m%d' % (name, k), c + V((0.12 * math.cos(a), 0.12 * math.sin(a), h - 0.36)), c + V((0.2 * math.cos(a), 0.2 * math.sin(a), h + 0.14)), 0.014, 0.014, mi, seg=4, smooth=False)
    lathe(name + '_cap', c + V((0, 0, h + 0.13)), [(0.27, 0), (0.24, 0.05), (0.0, 0.3)], mi, seg=4, smooth=False, rot=D(45))
    sphere(name + '_fin', c + V((0, 0, h + 0.48)), 0.06, mi, sub=1)
    if lit and glow_r: halo(name + '_h', c + V((0, -0.35, h - 0.1)), glow_r, glow_col, alpha, 2.2)

def railing_iron(name, p0, p1, h=1.1, n=None, spikes=True):
    p0, p1 = V(p0), V(p1); mi = m_iron(); L = (p1 - p0).length; n = n or max(2, int(L / 0.16))
    for i in range(n + 1):
        p = p0.lerp(p1, i / n)
        cyl('%s_b%d' % (name, i), p, p + V((0, 0, h)), 0.018, 0.018, mi, seg=4, smooth=False)
        if spikes: lathe('%s_s%d' % (name, i), p + V((0, 0, h)), [(0.04, 0), (0.0, 0.12)], mi, seg=4, smooth=False)
    for zz in (0.12, h - 0.15):
        cyl('%s_r%.2f' % (name, zz), p0 + V((0, 0, zz)), p1 + V((0, 0, zz)), 0.025, 0.025, mi, seg=4, smooth=False)

def barrel(name, c, r=0.42, h=1.0, col='#7a5a3a', hoop='#3a3a40', top=None, lid=False):
    c = V(c)
    lathe(name, c, [(r * 0.86, 0), (r, h * 0.5), (r * 0.86, h), (0, h) if lid or not top else (r * 0.8, h)], toon('brl_' + col, col, lines=('X', 9, 0.08, 0.5) if False else None, nz=0.1), seg=18)
    for z in (0.12, 0.35, 0.65, 0.88):
        rr = r * (0.86 + 0.14 * math.sin(math.pi * z)) + 0.012
        torus('%s_hp%.2f' % (name, z), c + V((0, 0, h * z)), rr, 0.022, toon('hoop_' + hoop, hoop), seg=24, rs=4)
    if top:
        sphere(name + '_top', c + V((0, 0, h * 0.94)), r * 0.82, toon('pow_' + top, top, nz=0.15, nsc=2.0, hthr=1), sc=(1, 1, 0.32), sub=2, smooth=False, disp=0.15, seed=len(name))

def bucket(name, c, r=0.3, h=0.42, col='#8a8a8c', fill=None, handle=True):
    c = V(c); m = toon('bkt_' + col, col, hthr=0.8)
    lathe(name, c, [(r * 0.8, 0), (r, h), (r * 0.94, h), (r * 0.74, 0.03), (0, 0.03)], m, seg=18, smooth=True)
    torus(name + '_rim', c + V((0, 0, h)), r, 0.02, m, seg=24, rs=4)
    if fill: disc(name + '_fill', c + V((0, 0, h * 0.86)), r * 0.95, toon('fill_' + fill, fill, hthr=0.9, nz=0.05), seg=24)
    if handle: torus(name + '_hd', c + V((0, 0, h)), r * 0.98, 0.012, m_iron(), seg=24, rs=4, rot=(D(90), 0, D(15)))

def pipe(name, pts, r=0.16, col='#5a5048', flange=True):
    pts = [V(p) for p in pts]; m = toon('pipe_' + col, col, hthr=0.75, nz=0.05)
    for i in range(len(pts) - 1):
        cyl('%s_%d' % (name, i), pts[i], pts[i + 1], r, r, m, seg=12)
        if flange:
            d = (pts[i + 1] - pts[i]); L = d.length
            for t in (0.0, 1.0) if L < 3 else (0.0, 0.5, 1.0):
                p = pts[i] + d * t; q = d.normalized()
                cyl('%s_f%d_%.1f' % (name, i, t), p - q * 0.05, p + q * 0.05, r * 1.45, r * 1.45, m, seg=12)
    for i in range(1, len(pts) - 1): sphere('%s_el%d' % (name, i), pts[i], r * 1.15, m, sub=2)

def plate(name, c, r=0.24, col='#f2f0ea', rim='#3a5a9a', rot=(0, 0, 0), deco=True):
    lathe(name, (0, 0, 0), [(r * 0.5, 0), (r * 0.62, 0.012), (r * 0.9, 0.03), (r, 0.05), (r * 0.97, 0.055), (0, 0.04)], toon('plate_' + col, col, hthr=0.82, nz=0.02), seg=28)
    ob = OBJS[-1]; ob.location = c; ob.rotation_euler = rot
    if deco:
        md = emis('pdeco_' + rim, rim)
        for (nm, rr0, rr1) in (('_r', 0.8, 0.9), ('_r2', 0.6, 0.63)):
            disc(name + nm, (0, 0, 0), r * rr1, md, seg=40, r_in=r * rr0); o2 = OBJS[-1]; o2.parent = ob; o2.location = (0, 0, 0.058 if nm == '_r' else 0.045)
        for k in range(6):
            a = k * math.pi / 3
            disc('%s_pt%d' % (name, k), (0, 0, 0), r * 0.09, md, seg=12); o2 = OBJS[-1]; o2.parent = ob; o2.location = (math.cos(a) * r * 0.22, math.sin(a) * r * 0.22, 0.043); o2.scale = (1.6, 0.8, 1); o2.rotation_euler = (0, 0, a)
        disc(name + '_pc', (0, 0, 0), r * 0.08, md, seg=12); o2 = OBJS[-1]; o2.parent = ob; o2.location = (0, 0, 0.044)

def plate_stack(name, c, n=8, r=0.22, col='#f2f0ea', rim='#3a5a9a'):
    c = V(c)
    for k in range(n): plate('%s%d' % (name, k), c + V((0.004 * math.sin(k * 2.1), 0, k * 0.035)), r, col, rim, deco=(k == n - 1))

def bread(name, c, s=1.0, col='#4a2e1e', rot=0.0):
    c = V(c)
    sphere(name, c + V((0, 0, 0.09 * s)), 0.22 * s, toon('bread_' + col, col, nz=0.25, nsc=3, hthr=0.9), sc=(1.25, 0.8, 0.5), sub=3, disp=0.06, seed=3)
    piv(OBJS[-1]).rotation_euler = (0, 0, rot)
    for k in range(3):
        box('%s_cut%d' % (name, k), c + V(((k - 1) * 0.11 * s, 0, 0.192 * s)), (0.022 * s, 0.17 * s, 0.012 * s), toon('crumb', '#9a7650'), rot=rot + 0.4)

def bed4(name, c, rotz=0.0, w=2.1, l=2.4, wood='#3a2218', sheet='#dcd8d0', quilt='#4a5a7a', drape_col='#3a4462', post_h=2.7, canopy=True, curtains=True):
    """四柱床（局部：床头在 +y，床尾朝相机 -y）"""
    i0 = grp(); mw = m_wood(wood)
    box(name + '_frame', (0, 0, 0.42), (w, l, 0.32), mw)
    box(name + '_mat', (0, 0.02, 0.7), (w - 0.12, l - 0.1, 0.26), toon('sheet_' + sheet, sheet, hthr=0.9), bevel=0.06)
    box(name + '_quilt', (0, -0.28, 0.86), (w + 0.06, l * 0.72, 0.1), toon('quilt_' + quilt, quilt, lines=('X', 2.4, 0.1, 0.55)), bevel=0.03)
    box(name + '_fold', (0, l * 0.08, 0.92), (w + 0.04, 0.32, 0.1), toon('sheet_' + sheet, sheet, hthr=0.9), bevel=0.03)
    for s_ in (-1, 1):
        sphere('%s_pil%d' % (name, s_), (s_ * w * 0.24, l / 2 - 0.4, 0.98), 0.34, toon('sheet_' + sheet, sheet, hthr=0.9), sc=(1.25, 0.65, 0.4), sub=2)
    box(name + '_head', (0, l / 2 + 0.05, 1.25), (w + 0.12, 0.12, 1.7), mw)
    for k in range(3): box('%s_hp%d' % (name, k), (-w / 3 + k * w / 3, l / 2 - 0.02, 1.4), (w / 3 - 0.18, 0.04, 1.0), toon('woodp_' + wood, cmix(wood, '#000000', 0.2)))
    box(name + '_foot', (0, -l / 2 - 0.04, 0.75), (w + 0.12, 0.1, 0.7), mw)
    for i in (-1, 1):
        for j in (-1, 1):
            p = V((i * (w / 2 + 0.02), j * (l / 2 + 0.04), 0))
            lathe('%s_post%d%d' % (name, i, j), p, [(0.08, 0), (0.08, 0.5), (0.11, 0.58), (0.06, 0.7), (0.06, post_h - 0.2), (0.08, post_h - 0.1), (0.0, post_h + 0.05)], mw, seg=10)
    if canopy:
        box(name + '_can', (0, 0, post_h), (w + 0.3, l + 0.3, 0.18), mw)
        md = toon('drape_' + drape_col, drape_col, lines=('X', 3.4, 0.18, 0.5), nz=0.1)
        drape(name + '_val', -w / 2 - 0.15, w / 2 + 0.15, post_h - 0.05, post_h - 0.55, -l / 2 - 0.2, md, folds=14)
        if curtains:
            for s_ in (-1, 1):
                j = grp(); drape('%s_cur%d' % (name, s_), -0.55, 0.55, post_h - 0.1, 0.1, 0, md, side_gather=0.55 if s_ > 0 else -0.0, folds=6)
                grp_xf(j, Matrix.Translation((s_ * (w / 2 + 0.12), -l / 2 + 0.1, 0)) @ Matrix.Rotation(D(90), 4, 'Z') @ Matrix.Scale(-1 if s_ < 0 else 1, 4, V((1, 0, 0))))
            drape(name + '_back', -w / 2, w / 2, post_h - 0.1, 0.8, l / 2 + 0.12, md, folds=10)
    grp_xf(i0, M_at(c, rotz))

def cheval(name, c, rotz=0.0, h=2.0, w=0.85, wood='#3a2014', glass='#4e5c78', gilt=None):
    """立镜（穿衣镜）：两立柱 + 弯脚 + 椭圆镜框 + 镜面（冷反光斜条）"""
    i0 = grp(); mw = m_gold(gilt) if gilt else m_wood(wood)
    for s_ in (-1, 1):
        x = s_ * (w / 2 + 0.12)
        lathe('%s_up%d' % (name, s_), (x, 0, 0.12), [(0.05, 0), (0.05, h - 0.2), (0.08, h - 0.12), (0, h)], mw, seg=10)
        cyl('%s_ft%d' % (name, s_), (x, -0.35, 0.05), (x, 0.35, 0.05), 0.06, 0.06, mw, seg=8)
        sphere('%s_kn%d' % (name, s_), (x, 0, h * 0.55), 0.07, mw, sub=1)
    cyl(name + '_stretch', (-w / 2 - 0.12, 0, 0.35), (w / 2 + 0.12, 0, 0.35), 0.035, 0.035, mw, seg=8)
    cz = h * 0.56; rx, rz = w / 2, h * 0.42
    torus(name + '_fr', (0, 0, 0), 1.0, 0.07, mw, seg=48, rs=8, rot=(D(90), 0, 0)); fr = OBJS[-1]; fr.scale = (rx, 1, rz); fr.location = (0, 0, cz)
    disc(name + '_gl', (0, 0, 0), 1.0, toon('mirgl_' + glass, glass, hthr=0.9, nz=0.0, thr=0.3), seg=48, rot=(D(90), 0, 0)); g = OBJS[-1]; g.scale = (rx, 1, rz); g.location = (0, 0.01, cz)
    for k, (dx, ww) in enumerate(((-0.12, 0.09), (0.08, 0.04))):
        mkobj('%s_sh%d' % (name, k), [V((dx * rx * 4 - ww, -0.02, cz - rz * 0.5)), V((dx * rx * 4 + ww, -0.02, cz - rz * 0.5)), V((dx * rx * 4 + ww + 0.3, -0.02, cz + rz * 0.5)), V((dx * rx * 4 - ww + 0.3, -0.02, cz + rz * 0.5))],
              [(0, 1, 2, 3)], emis('mirsheen', '#c8d8f0', alpha=0.12), nofs=True, recalc=False)
    grp_xf(i0, M_at(c, rotz))

def wall_mirror(name, c, rx=0.7, rz=0.95, frame='#c8962e', glass='#4a5670', rotz=0.0, crest=True):
    """壁挂椭圆镜（镀金框 + 顶部卷饰）"""
    i0 = grp(); mg = m_gold(frame)
    torus(name + '_fr', (0, 0, 0), 1.0, 0.075, mg, seg=48, rs=8, rot=(D(90), 0, 0)); o = OBJS[-1]; o.scale = (rx, 1, rz)
    torus(name + '_fr2', (0, 0, 0), 1.0, 0.03, mg, seg=48, rs=6, rot=(D(90), 0, 0)); o = OBJS[-1]; o.scale = (rx * 0.9, 1, rz * 0.92); o.location = (0, -0.03, 0)
    disc(name + '_gl', (0, 0, 0), 1.0, toon('mirgl_' + glass, glass, hthr=0.9, nz=0.0, thr=0.3), seg=48, rot=(D(90), 0, 0)); g = OBJS[-1]; g.scale = (rx * 0.97, 1, rz * 0.97); g.location = (0, 0.02, 0)
    if crest:
        sphere(name + '_cr', (0, -0.02, rz + 0.12), 0.18, mg, sc=(1.4, 0.4, 0.8), sub=2)
        for s_ in (-1, 1): sphere('%s_crl%d' % (name, s_), (s_ * 0.26, -0.02, rz + 0.04), 0.1, mg, sc=(1.4, 0.4, 0.7), sub=1)
    for k, (x0, ww) in enumerate(((-0.55, 0.12), (-0.3, 0.04))):
        mkobj('%s_sh%d' % (name, k), [V((rx * x0, -0.03, -rz * 0.55)), V((rx * (x0 + ww), -0.03, -rz * 0.55)), V((rx * (x0 + ww + 0.4), -0.03, rz * 0.55)), V((rx * (x0 + 0.4), -0.03, rz * 0.55))], [(0, 1, 2, 3)], emis('mirsheen2', '#c8d8f0', alpha=0.1), nofs=True, recalc=False)
    for k in range(28):
        a = 2 * math.pi * k / 28
        sphere('%s_bd%d' % (name, k), (rx * 1.06 * math.cos(a), -0.06, rz * 1.06 * math.sin(a)), 0.045 * (1.6 if k % 7 == 0 else 1), mg, sub=1)
    grp_xf(i0, M_at(c, rotz))

def fireplace(name, c, w=2.2, h=1.5, stone='#e0d8c8', lit=True, rotz=0.0, mantel_items=True):
    i0 = grp(); ms = toon('fp_' + stone, stone, nz=0.06, hthr=0.9); dark = toon('fpin', '#14100e', glow=False)
    box(name + '_hearth', (0, -0.35, 0.05), (w + 0.6, 0.8, 0.1), m_stone('#7a6e66', ax='XY', w=0.8, h=0.4))
    for s_ in (-1, 1): box('%s_pil%d' % (name, s_), (s_ * (w / 2 - 0.18), -0.05, h / 2), (0.36, 0.3, h), ms)
    box(name + '_lin', (0, -0.05, h - 0.15), (w, 0.3, 0.3), ms)
    box(name + '_shelf', (0, -0.12, h + 0.06), (w + 0.35, 0.48, 0.12), ms)
    box(name + '_back', (0, 0.18, h / 2), (w - 0.5, 0.2, h - 0.3), dark)
    box(name + '_iron', (0, 0.05, (h - 0.3) / 2), (w - 0.6, 0.1, h - 0.3), toon('fpcast', '#2a2624'))
    box(name + '_hole', (0, -0.0, 0.5), (w - 0.95, 0.2, 0.85), dark)
    cyl(name + '_grate', (-0.45, -0.1, 0.2), (0.45, -0.1, 0.2), 0.03, 0.03, m_iron(), seg=6)
    if lit:
        flame(name + '_fl', (0, -0.05, 0.18), 0.6, 0.55, seed=5, halo_r=1.8, halo_col='#ff9a40')
        for k in range(3): cyl('%s_log%d' % (name, k), (-0.4, -0.05 + k * 0.05, 0.16 + 0.04 * k), (0.4, -0.08, 0.16), 0.07, 0.07, toon('log', '#3a2418'), seg=6)
    else:
        for k in range(4): rock('%s_ash%d' % (name, k), (-0.3 + k * 0.2, -0.05, 0.12), 0.08, toon('ash', '#4a4644'), seed=k)
    if mantel_items:
        lathe(name + '_clk', (0, -0.15, h + 0.12), [(0.22, 0), (0.22, 0.32), (0.16, 0.45), (0.0, 0.5)], m_gold(), seg=8, rot=D(22.5))
        disc(name + '_clkf', (0, -0.38, h + 0.36), 0.12, toon('clkf', '#f0ead8'), seg=20, rot=(D(90), 0, 0))
        for s_ in (-1, 1):
            lathe('%s_cdl%d' % (name, s_), (s_ * (w / 2 - 0.15), -0.12, h + 0.12), [(0.08, 0), (0.03, 0.05), (0.025, 0.3), (0.06, 0.32), (0.0, 0.34)], m_gold(), seg=8)
    grp_xf(i0, M_at(c, rotz))

def chandelier(name, c, r=0.9, tiers=2, lit=True, gold='#d0a040'):
    c = V(c); mg = m_gold(gold)
    cyl(name + '_ch', c + V((0, 0, 0.5)), c + V((0, 0, 3.0)), 0.02, 0.02, mg, seg=4, smooth=False)
    lathe(name + '_body', c, [(0.0, -0.4), (0.12, -0.3), (0.08, 0.0), (0.16, 0.12), (0.05, 0.5), (0.0, 0.52)], mg, seg=12)
    for t in range(tiers):
        rr = r * (1 - 0.35 * t); z = -0.1 + 0.4 * t; n = 8 - 2 * t
        torus('%s_ring%d' % (name, t), c + V((0, 0, z)), rr, 0.025, mg, seg=32, rs=4)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * t) / n; p = c + V((rr * math.cos(a), rr * math.sin(a), z))
            lathe('%s_cup%d_%d' % (name, t, k), p, [(0.04, 0), (0.07, 0.04), (0.0, 0.04)], mg, seg=8)
            cyl('%s_cd%d_%d' % (name, t, k), p + V((0, 0, 0.04)), p + V((0, 0, 0.2)), 0.02, 0.02, toon('cdlw', '#f4eedc'), seg=6)
            if lit:
                sphere('%s_fl%d_%d' % (name, t, k), p + V((0, 0, 0.26)), 0.04, emis('chfl', '#fff0b0'), sc=(1, 1, 1.8), sub=1, nofs=True)
            for q in range(2):
                sphere('%s_cr%d_%d_%d' % (name, t, k, q), p + V((0, 0, -0.1 - 0.08 * q)), 0.025, emis('crys', '#f8f4e8'), sub=1, nofs=True)
    if lit: halo(name + '_h', c + V((0, -1.0, 0.2)), r * 2.4, '#ffd890', 0.2, 2.2)

def sofa(name, c, rotz=0.0, w=2.3, col='#7a1a20', wood='#3a1c10', tufted=True, gilt='#c8a040'):
    """切斯特菲尔德式沙发（局部：靠背在 +y，朝 -y）"""
    i0 = grp(); m = toon('vel_' + col, col, nz=0.1, nsc=2, hthr=0.86, lines=('X', 4.5, 0.06, 0.6) if tufted else None)
    box(name + '_seat', (0, 0, 0.45), (w, 0.9, 0.32), m, bevel=0.06)
    box(name + '_cush', (0, -0.05, 0.66), (w - 0.5, 0.8, 0.14), m, bevel=0.05)
    box(name + '_back', (0, 0.38, 0.95), (w, 0.22, 0.85), m, bevel=0.06)
    cyl(name + '_bt', (-w / 2, 0.38, 1.36), (w / 2, 0.38, 1.36), 0.14, 0.14, m, seg=12)
    for s_ in (-1, 1):
        box('%s_arm%d' % (name, s_), (s_ * (w / 2 - 0.12), 0, 0.72), (0.26, 0.9, 0.42), m, bevel=0.05)
        cyl('%s_roll%d' % (name, s_), (s_ * (w / 2 - 0.08), -0.47, 0.95), (s_ * (w / 2 - 0.08), 0.45, 0.95), 0.16, 0.16, m, seg=12)
        for j in (-1, 1): lathe('%s_leg%d%d' % (name, s_, j), (s_ * (w / 2 - 0.15), j * 0.35, 0), [(0.04, 0), (0.06, 0.15), (0.05, 0.29), (0.0, 0.29)], m_gold(gilt) if gilt else m_wood(wood), seg=8)
    box(name + '_skirt', (0, -0.46, 0.33), (w - 0.1, 0.03, 0.08), m_gold(gilt) if gilt else m_wood(wood))
    grp_xf(i0, M_at(c, rotz))

def armchair(name, c, rotz=0.0, col='#7a1a20', gilt='#c8a040'):
    sofa(name, c, rotz, w=1.15, col=col, gilt=gilt)

def side_table(name, c, r=0.45, h=0.75, wood='#3a2014', top=None):
    c = V(c); mw = m_wood(wood)
    cyl(name + '_top', c + V((0, 0, h - 0.04)), c + V((0, 0, h)), r, r, mw, seg=24)
    lathe(name + '_ped', c, [(0.28, 0), (0.06, 0.12), (0.05, h * 0.5), (0.09, h * 0.6), (0.05, h - 0.04), (0, h - 0.04)], mw, seg=12)
    if top: disc(name + '_cl', c + V((0, 0, h + 0.005)), r * 1.08, toon('cloth_' + top, top), seg=24)

def portrait(name, c, w=1.0, h=1.3, frame='#c8962e', bg='#2a2420', face='#c8a080', coat='#1a1a22', rotz=0.0):
    i0 = grp(); mg = m_gold(frame)
    box(name + '_fr', (0, 0, 0), (w + 0.2, 0.08, h + 0.2), mg, bevel=0.03)
    box(name + '_cv', (0, -0.05, 0), (w, 0.02, h), toon('cv_' + bg, bg, hthr=1))
    sphere(name + '_face', (0, -0.07, h * 0.12), w * 0.16, toon('pf_' + face, face, hthr=1), sc=(0.85, 0.1, 1.05), sub=2)
    sphere(name + '_body', (0, -0.065, -h * 0.4), w * 0.42, toon('pb_' + coat, coat, hthr=1), sc=(1.0, 0.1, 0.55), sub=2)
    grp_xf(i0, M_at(c, rotz))

def rug(name, c, w, l, field='#6a1a1e', border='#c8963a', inner='#2a1a3a'):
    c = V(c)
    box(name + '_b', c + V((0, 0, 0.01)), (w, l, 0.02), toon('rugb_' + border, border, hthr=1))
    box(name + '_f', c + V((0, 0, 0.022)), (w - 0.4, l - 0.4, 0.02), toon('rugf_' + field, field, hthr=1, lines=('X', 1.2, 0.08, 0.5)))
    box(name + '_i', c + V((0, 0, 0.034)), (w * 0.35, l * 0.35, 0.02), toon('rugi_' + inner, inner, hthr=1), rot=D(45))

def palm(name, c, h=1.8, pot='#8a5a3a', leaf='#3a5a3a'):
    c = V(c)
    lathe(name + '_pot', c, [(0.22, 0), (0.3, 0.45), (0.34, 0.5), (0.0, 0.5)], toon('pot_' + pot, pot), seg=14)
    ml = toon('palm_' + leaf, leaf, nz=0.1)
    rnd = random.Random(len(name))
    for k in range(9):
        a = 2 * math.pi * k / 9 + rnd.uniform(-0.2, 0.2); L = h * rnd.uniform(0.6, 0.9)
        pts = [c + V((math.cos(a) * L * t, math.sin(a) * L * t * 0.6, 0.5 + h * 0.6 * math.sin(math.pi * t * 0.75))) for t in [i / 9 for i in range(10)]]
        ribbon('%s_l%d' % (name, k), pts, 0.22, ml)

def curtain_window(name, c, w=1.6, h=2.6, glass='#5a6a90', drape_col='#6a1a24', gilt='#c8963a', frame='#e8e0d0', rotz=0.0, panes=(2, 4), valance=True, frost=False):
    """室内高窗 + 两侧束帘 + 帘头盒（局部：墙面 y=0，朝 -y）"""
    i0 = grp()
    window(name + '_w', w, h, glass, frame=frame, panes=panes, sill='#d8d0c0', lintel=None, glass_fog=False)
    if frost:
        for k in range(3):
            disc('%s_fr%d' % (name, k), (0, -0.02, 0), 1.0, emis('frost', '#e8f2ff', alpha=0.5), seg=20, rot=(D(90), 0, 0), nofs=True)
            o = OBJS[-1]; o.scale = (w * 0.3, 1, h * 0.12); o.location = ((-0.3 + 0.3 * k) * w, -0.03, -h / 2 + 0.1 + 0.05 * k)
    md = toon('cdr_' + drape_col, drape_col, lines=('X', 3.6, 0.2, 0.5), nz=0.1)
    drape(name + '_l', -w / 2 - 0.65, -w / 2 + 0.25, h / 2 + 0.4, -h / 2 - 0.7, -0.25, md, side_gather=0.55, folds=8)
    j = grp(); drape(name + '_r', -0.45, 0.45, h / 2 + 0.4, -h / 2 - 0.7, -0.25, md, side_gather=0.55, folds=8)
    grp_xf(j, Matrix.Translation((w / 2 + 0.2, 0, 0)) @ Matrix.Scale(-1, 4, V((1, 0, 0))))
    for s_ in (-1, 1): torus('%s_tb%d' % (name, s_), (s_ * (w / 2 + 0.1), -0.3, -0.25), 0.12, 0.03, m_gold(gilt), seg=16, rs=4, rot=(D(90), 0, 0))
    if valance:
        box(name + '_pel', (0, -0.25, h / 2 + 0.5), (w + 1.4, 0.3, 0.35), m_gold(gilt))
        swag(name + '_sw', (-w / 2 - 0.6, -0.42, h / 2 + 0.3), (w / 2 + 0.6, -0.42, h / 2 + 0.3), 0.35, 0.3, md)
    grp_xf(i0, M_at(c, rotz))

def room(pref, W=7.5, Y1=6.0, Y0=-12, H=4.6, paper='#3a4a5a', stripe=0.3, dado='#2a2018', floor='#4a3020', ceil='#2a2a32', cornice='#d8d0c0',
         floor_m=None, side=True, dado_h=1.0, paper_far=True):
    """维多利亚室内壳：后墙(far)、侧墙/地板/天花(mid)。墙纸竖条 + 护墙板(带板框) + 腰线 + 挂画线 + 顶角线 + 踢脚。"""
    layer('far' if paper_far else 'mid')
    mpb = m_paper(paper, stripe, 'X', zg=(H * 0.55, H, 0.55))
    box(pref + '_bw', (0, Y1 + 0.15, H / 2), (2 * W + 2, 0.3, H), mpb)
    md = toon('dado_' + dado, dado, nz=0.06, hthr=0.9)
    box(pref + '_bdado', (0, Y1 - 0.02, dado_h / 2), (2 * W + 2, 0.06, dado_h), md)
    npn = int(2 * W / 1.3)
    for k in range(npn):
        x = -W + (k + 0.5) * 2 * W / npn
        box('%s_bpn%d' % (pref, k), (x, Y1 - 0.06, dado_h * 0.48), (2 * W / npn - 0.28, 0.03, dado_h * 0.6), toon('dadop_' + dado, cmix(dado, '#ffffff', 0.08)))
    mc = toon('corn_' + cornice, cornice, nz=0.04)
    box(pref + '_brail', (0, Y1 - 0.06, dado_h), (2 * W + 2, 0.1, 0.08), mc)
    box(pref + '_bpic', (0, Y1 - 0.03, H - 0.55), (2 * W + 2, 0.05, 0.05), mc)
    box(pref + '_bcor', (0, Y1 - 0.1, H - 0.12), (2 * W + 2, 0.22, 0.24), mc)
    box(pref + '_bsk', (0, Y1 - 0.05, 0.1), (2 * W + 2, 0.1, 0.2), toon('skirt', cmix(dado, '#000000', 0.25)))
    layer('mid')
    box(pref + '_floor', ((0, (Y0 + Y1) / 2, -0.1)), (2 * W + 6, Y1 - Y0, 0.2), floor_m or m_floor(floor), nofs=True)
    box(pref + '_ceil', ((0, (Y0 + Y1) / 2, H + 0.1)), (2 * W + 6, Y1 - Y0, 0.2), toon('ceil_' + ceil, ceil, lines=('X', 0.3, 0.06, 0.5)))
    if side:
        mps = m_paper(paper, stripe, 'Y', zg=(H * 0.55, H, 0.55))
        for s_ in (-1, 1):
            box('%s_sw%d' % (pref, s_), (s_ * (W + 0.15), (Y0 + Y1) / 2, H / 2), (0.3, Y1 - Y0, H), mps)
            box('%s_sd%d' % (pref, s_), (s_ * (W - 0.02), (Y0 + Y1) / 2, dado_h / 2), (0.06, Y1 - Y0, dado_h), md)
            box('%s_sr%d' % (pref, s_), (s_ * (W - 0.06), (Y0 + Y1) / 2, dado_h), (0.1, Y1 - Y0, 0.08), mc)
            box('%s_sc%d' % (pref, s_), (s_ * (W - 0.1), (Y0 + Y1) / 2, H - 0.12), (0.22, Y1 - Y0, 0.24), mc)

def skyline(name, x0, x1, y, hmin, hmax, col, seed=0, chim=0.5, lit=None, litc='#ffc870', step=None):
    """远景城市剪影：楼块 + 坡顶 + 烟囱/尖塔，少量亮窗"""
    rnd = random.Random(seed); x = x0; m = toon('sky_' + col + str(seed), col, nz=0.05, hthr=1, thr=0.3)
    k = 0
    while x < x1:
        w = rnd.uniform(3, 7) if step is None else step; h = rnd.uniform(hmin, hmax)
        box('%s_b%d' % (name, k), (x + w / 2, y + rnd.uniform(-1, 1), h / 2), (w, 3, h), m)
        if rnd.random() < 0.6:
            mkobj('%s_r%d' % (name, k), [V((x, y - 1.5, h)), V((x + w, y - 1.5, h)), V((x + w / 2, y - 1.5, h + rnd.uniform(0.8, 2.0)))], [(0, 1, 2)], m, recalc=False)
        if rnd.random() < chim:
            cx = x + rnd.uniform(0.5, w - 0.5); ch = rnd.uniform(1.2, 3.0)
            box('%s_c%d' % (name, k), (cx, y - 1.4, h + ch / 2), (0.5, 0.4, ch), m)
        if lit:
            for q in range(rnd.randint(0, 3)):
                if rnd.random() < lit:
                    box('%s_l%d_%d' % (name, k, q), (x + rnd.uniform(0.6, w - 0.6), y - 1.6, rnd.uniform(1.5, h - 1)), (0.5, 0.05, 0.7), emis('skl_' + litc, litc, fog=True))
        x += w + rnd.uniform(-0.3, 0.4); k += 1

def factory_chimney(name, c, h=26, r=1.3, col='#5a3a30', smoke='#5a5a62', band='#2a2a30'):
    c = V(c)
    lathe(name, c, [(r * 1.3, 0), (r, h * 0.15), (r * 0.72, h), (r * 0.85, h + 0.6), (r * 0.6, h + 0.6), (0.0, h + 0.6)], m_brick(col, ax='XZ', name='fcb_' + col), seg=16)
    for z in (0.3, 0.6, 0.85): torus('%s_bd%.1f' % (name, z), c + V((0, 0, h * z)), r * (1 - 0.28 * z) + 0.05, 0.12, toon('fcbd', band), seg=24, rs=4)
    if smoke:
        for k in range(5):
            sphere('%s_sm%d' % (name, k), c + V((k * 2.4 + 1.5, 0.5, h + 2 + k * 1.6)), 1.6 + k * 0.7, toon('smoke_' + smoke, smoke, nz=0.2, nsc=1.2, hthr=1, thr=0.4), sc=(1.4, 0.7, 0.8), sub=2, disp=0.25, seed=k)

def horse(name, c, s=1.0, col='#2a1e1a', mane='#120c0a', stride=0.0, face=1):
    """侧面马（简化体块，朝 +x）"""
    c = V(c); m = toon('horse_' + col, col, nz=0.08, hthr=0.82); mm = toon('mane_' + mane, mane)
    def P(x, z): return c + V((face * x * s, 0, z * s))
    sphere(name + '_body', P(0, 1.45), 0.62 * s, m, sc=(1.75, 0.72, 0.8), sub=3)
    sphere(name + '_chest', P(0.75, 1.5), 0.48 * s, m, sub=2)
    sphere(name + '_rump', P(-0.75, 1.52), 0.5 * s, m, sub=2)
    cyl(name + '_neck', P(0.85, 1.6), P(1.35, 2.35), 0.36 * s, 0.22 * s, m, seg=12)
    sphere(name + '_head', P(1.6, 2.2), 0.3 * s, m, sc=(1.75, 0.75, 0.8), sub=2); piv(OBJS[-1]).rotation_euler = (0, D(face * 35), 0)
    for k in range(2):
        lathe('%s_ear%d' % (name, k), P(1.3 + 0.05 * k, 2.55), [(0.05 * s, 0), (0.0, 0.18 * s)], m, seg=5)
    ribbon(name + '_mane', [P(0.8 + 0.06 * t, 1.85 + 0.65 * t / 9) + V((0, -0.05, 0)) for t in range(0, 10)], 0.22 * s, mm)
    ribbon(name + '_tail', [P(-1.05 - 0.08 * t, 1.6 - 0.12 * t) for t in range(9)], 0.22 * s, mm, taper=True)
    for k, (x, ph) in enumerate(((0.7, 0), (0.55, 1.6), (-0.7, 3.1), (-0.85, 4.6))):
        sw = 0.18 * math.sin(stride + ph)
        y = -0.18 if k % 2 == 0 else 0.18
        p0 = P(x, 1.15) + V((0, y * s, 0)); knee = P(x + sw * 0.5, 0.6) + V((0, y * s, 0)); foot = P(x + sw, 0.06) + V((0, y * s, 0))
        cyl('%s_lu%d' % (name, k), p0, knee, 0.16 * s, 0.09 * s, m, seg=8); sphere('%s_kn%d' % (name, k), knee, 0.09 * s, m, sub=1); cyl('%s_ll%d' % (name, k), knee, foot, 0.08 * s, 0.07 * s, m, seg=8)
        cyl('%s_hf%d' % (name, k), foot, foot + V((0, 0, 0.1 * s)), 0.08 * s, 0.07 * s, toon('hoof', '#121010'), seg=8)
    # 挽具
    mh = toon('harn', '#140e0c')
    torus(name + '_collar', P(0.9, 1.75), 0.28 * s, 0.07 * s, mh, seg=20, rs=5, rot=(D(90), D(face * -35), 0))
    cyl(name + '_strap', P(0.9, 1.4), P(-0.6, 1.45), 0.03 * s, 0.03 * s, mh, seg=4, smooth=False)
    sphere(name + '_plume', P(1.35, 2.75), 0.1 * s, toon('plume', '#e8e4dc'), sc=(0.6, 0.6, 1.4), sub=1)

def carriage(name, c, s=1.0, body='#14161c', trim='#c8a040', wheel_col='#1a1614', crest=True, horses=2, coachman=True, lamps_lit=True, face=1):
    """豪华四轮马车（侧面朝 -y，车头朝 +x）：漆黑车厢 + 金线 + 车门白鸽纹章 + 大小轮 + 车夫台 + 双马。"""
    c = V(c); i0 = grp()
    mb = toon('car_' + body, body, hthr=0.8, nz=0.03); mt = m_gold(trim)
    # 车厢：圆角箱体（侧面梯形 + 前窗）
    prof = [(-1.25, 0.95), (1.05, 0.95), (1.25, 1.4), (1.2, 2.55), (-1.2, 2.55), (-1.35, 1.5)]
    vs = [V((x, -0.75, z)) for x, z in prof] + [V((x, 0.75, z)) for x, z in prof]; n = len(prof)
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mkobj(name + '_box', vs, f, mb)
    box(name + '_roof', (0, 0, 2.62), (2.6, 1.6, 0.14), mb, bevel=0.04)
    box(name + '_roofr', (0, 0, 2.72), (2.3, 1.3, 0.08), mt)
    for z in (1.0, 2.5): box('%s_tl%.1f' % (name, z), (0, -0.77, z), (2.4, 0.02, 0.04), mt)
    box(name + '_door', (0.0, -0.77, 1.7), (0.95, 0.03, 1.4), toon('cardoor_' + body, cmix(body, '#2a2a3a', 0.3)))
    for (x, z, w_, h_) in ((0, 2.4, 1.0, 0.04), (0, 1.0, 1.0, 0.04), (-0.5, 1.7, 0.04, 1.44), (0.5, 1.7, 0.04, 1.44)): box('%s_dt%.1f%.1f' % (name, x, z), (x, -0.79, z), (w_, 0.02, h_), mt)
    box(name + '_win', (0.0, -0.78, 2.1), (0.7, 0.02, 0.5), emis('carwin', '#3a4458', fog=True))
    box(name + '_win2', (-0.85, -0.78, 2.05), (0.45, 0.02, 0.55), emis('carwin', '#3a4458', fog=True))
    cyl(name + '_hnd', (0.38, -0.82, 1.55), (0.38, -0.86, 1.55), 0.03, 0.03, mt, seg=6)
    if crest:
        j = grp(); dove_crest(name + '_crest', (0, 0, 0), 0.28)
        grp_xf(j, Matrix.Translation((0.0, -0.81, 1.48)))
    # 底盘/弹簧/踏板
    box(name + '_ch', (0.2, 0, 0.88), (3.6, 0.5, 0.12), mb)
    for x in (-1.3, 1.3): lathe('%s_spr%.1f' % (name, x), (x, -0.5, 0.78), [(0.0, 0), (0.25, 0.06), (0.0, 0.14)], mt, seg=10, sx=1, sy=0.4)
    box(name + '_step', (0, -0.95, 0.62), (0.4, 0.25, 0.04), mt)
    # 车夫台
    box(name + '_seatb', (1.75, 0, 1.65), (0.7, 1.2, 0.12), mb)
    box(name + '_seatbk', (1.4, 0, 1.95), (0.12, 1.3, 0.5), mb)
    box(name + '_dash', (2.2, 0, 1.25), (0.08, 1.2, 0.9), mb)
    cyl(name + '_pole', (2.2, 0, 0.95), (4.4 if horses else 2.6, 0, 1.1), 0.05, 0.05, mb, seg=6)
    for sd in (-1, 1):  # 车灯
        p = V((1.35, sd * 0.82, 2.2))
        lathe('%s_lamp%d' % (name, sd), p, [(0.07, 0), (0.12, 0.08), (0.12, 0.32), (0.0, 0.42)], mt, seg=6)
        if lamps_lit: sphere('%s_lg%d' % (name, sd), p + V((0, -0.08 * (sd < 0), 0.2)), 0.08, emis('carlamp', '#ffe2a0'), sub=1, nofs=True)
    mw = toon('cwh_' + wheel_col, wheel_col); mt2 = mt
    for x, r in ((-1.0, 0.85), (1.5, 0.62)):
        for sd in (-1, 1):
            wheel('%s_wh%.1f%d' % (name, x, sd), (x, sd * 0.82, r), r, 0, mw)
            torus('%s_wr%.1f%d' % (name, x, sd), (x, sd * 0.86, r), r * 0.25, 0.025, mt2, seg=16, rs=4, rot=(D(90), 0, 0))
    if coachman:
        mc = toon('coachm', '#1a1c22')
        box(name + '_cmb', (1.75, 0, 2.15), (0.42, 0.5, 0.85), mc, bevel=0.1)
        sphere(name + '_cmh', (1.78, 0, 2.75), 0.17, toon('cmface', '#c8a088'), sub=2)
        cyl(name + '_hat', (1.78, 0, 2.85), (1.78, 0, 3.2), 0.15, 0.16, mc, seg=12)
        cyl(name + '_brim', (1.78, 0, 2.85), (1.78, 0, 2.88), 0.26, 0.26, mc, seg=16)
        cyl(name + '_whip', (1.95, -0.2, 2.3), (2.9, -0.2, 3.6), 0.012, 0.008, mc, seg=4, smooth=False)
    for k in range(horses):
        horse('%s_hr%d' % (name, k), (3.6, -0.35 + 0.7 * k, 0), s=1.0, stride=k * 1.3, col=('#1e1614', '#2a1e18')[k % 2])
    grp_xf(i0, M_at(c, 0 if face > 0 else math.pi, s))

def dove_crest(name, c, s=1.0, field='#1e2a5a', gold='#d8b04a', dove='#f4f2ea'):
    """白鸽展翅纹章（盾形，朝 -y）"""
    c = V(c); mg = m_gold(gold)
    sh = [(-0.8, 0.9), (0.8, 0.9), (0.8, 0.0), (0.55, -0.6), (0.0, -1.0), (-0.55, -0.6), (-0.8, 0.0)]
    def plate_(nm, pts, sc, dy, mat):
        vs = [c + V((x * s * sc, dy, z * s * sc)) for x, z in pts]
        return mkobj(nm, vs, [tuple(range(len(pts)))], mat, recalc=False)
    plate_(name + '_rim', sh, 1.12, 0.01, mg)
    plate_(name + '_fld', sh, 1.0, -0.005, toon('cf_' + field, field, hthr=1))
    md = toon('dove_' + dove, dove, hthr=1, thr=0.3)
    sphere(name + '_db', c + V((0, -0.03, -0.05 * s)), 0.2 * s, md, sc=(0.7, 0.2, 1.3), sub=2)
    sphere(name + '_dh', c + V((0, -0.03, 0.27 * s)), 0.1 * s, md, sc=(1, 0.3, 1), sub=2)
    lathe(name + '_dk', c + V((0, -0.04, 0.27 * s)), [(0.03 * s, 0), (0.0, 0.08 * s)], mg, seg=4); piv(OBJS[-1], c + V((0, -0.04, 0.27 * s))).rotation_euler = (D(-90), 0, 0)
    for sd in (-1, 1):
        for k in range(5):  # 展翅羽片
            a = D(20 + k * 14); L = (0.62 - k * 0.07) * s
            p0 = c + V((sd * 0.1 * s, -0.035, 0.05 * s)); p1 = p0 + V((sd * math.cos(a) * L, 0, math.sin(a) * L))
            ribbon('%s_w%d_%d' % (name, sd, k), [p0.lerp(p1, t / 5) for t in range(6)], 0.15 * s, md, taper=True)
    for k in range(4):
        lathe('%s_tl%d' % (name, k), c + V(((k - 1.5) * 0.06 * s, -0.035, -0.28 * s)), [(0.04 * s, 0), (0.0, -0.3 * s)], md, seg=4)
    torus(name + '_lr', c + V((0, -0.02, -0.1 * s)), 0.98 * s, 0.025 * s, mg, seg=40, rs=4, rot=(D(90), 0, 0)); OBJS[-1].scale = (1, 1, 1)

def office_desk(name, c, rotz=0.0, monitor=True, scr='#bfe0ff', excel=False):
    i0 = grp()
    box(name + '_top', (0, 0, 0.74), (1.6, 0.8, 0.05), toon('odesk', '#d8d4cc', hthr=0.9))
    for s_ in (-1, 1): box('%s_leg%d' % (name, s_), (s_ * 0.75, 0, 0.36), (0.05, 0.7, 0.72), toon('oleg', '#6a6e78'))
    box(name + '_part', (0, 0.45, 1.0), (1.7, 0.06, 0.6), toon('opart', '#7a8a9a', lines=('X', 6, 0.04, 0.7)))
    if monitor:
        box(name + '_mon', (0, 0.1, 1.15), (0.62, 0.04, 0.38), toon('omon', '#1a1c22'))
        box(name + '_scr', (0, 0.075, 1.16), (0.57, 0.01, 0.32), emis('oscr_' + scr, scr, fog=True))
        cyl(name + '_ms', (0, 0.12, 0.76), (0, 0.12, 0.96), 0.03, 0.03, toon('omon', '#1a1c22'), seg=6)
        box(name + '_kb', (0, -0.15, 0.775), (0.45, 0.15, 0.02), toon('okb', '#2a2c32'))
    lathe(name + '_chair', (0.1, -0.7, 0), [(0.3, 0), (0.05, 0.05), (0.04, 0.45), (0.26, 0.48), (0.25, 0.55), (0.0, 0.55)], toon('ochair', '#2a2e38'), seg=12)
    box(name + '_chb', (0.1, -0.95, 0.85), (0.48, 0.08, 0.6), toon('ochair', '#2a2e38'), bevel=0.05)
    grp_xf(i0, M_at(c, rotz))

def spreadsheet(name, c, w=4.0, h=2.25, rows=None, header=('姓名', '工号', '工龄', '赔偿金（镑）'), hl_row=None, font='cjk'):
    """Excel 表格屏（平面，朝 -y）：标题栏 + 列头 + 行号 + 网格 + 文字；hl_row 高亮最后一行（红框）"""
    c = V(c)
    box(name + '_bg', c + V((0, 0.01, 0)), (w, 0.01, h), emis('xl_bg', '#ffffff'), nofs=True)
    box(name + '_bar', c + V((0, -0.0, h / 2 - h * 0.05)), (w, 0.012, h * 0.1), emis('xl_bar', '#1f7a46'), nofs=True)
    glyph(name + '_tt', '赔偿核算表.xlsx  -  Excel', c + V((0, -0.012, h / 2 - h * 0.05)), h * 0.045, emis('xl_wt', '#ffffff'), font=font)
    box(name + '_rib', c + V((0, -0.0, h / 2 - h * 0.14)), (w, 0.012, h * 0.08), emis('xl_rib', '#f0f0f0'), nofs=True)
    for k, t in enumerate(('文件', '开始', '插入', '公式', '数据')):
        glyph('%s_mn%d' % (name, k), t, c + V((-w / 2 + w * (0.07 + k * 0.1), -0.014, h / 2 - h * 0.14)), h * 0.035, emis('xl_mt', '#333333'), font=font)
    rows = rows or [('海莉叶', 'No.0417', '2 年', '300'), ('夏绿蒂', 'No.0388', '3 年', '300'), ('玛莉', 'No.0402', '1 年', '300'), ('拉佛缇', 'No.0395', '2 年', '300'), ('你', 'No.????', '? 年', '？？？')]
    top = h / 2 - h * 0.27; colw = [0.18, 0.28, 0.28, 0.12, 0.14]; rh = h * 0.1
    xs = [-w / 2]; [xs.append(xs[-1] + cw * w) for cw in colw]
    nrow = len(rows) + 2
    for r in range(nrow + 1):
        z = top - r * rh
        box('%s_hl%d' % (name, r), c + V((0, -0.008, z)), (w, 0.006, 0.008), emis('xl_grid', '#d4d4d4'), nofs=True)
    for xx in xs:
        box('%s_vl%.2f' % (name, xx), c + V((xx, -0.008, top - nrow * rh / 2)), (0.008, 0.006, nrow * rh), emis('xl_grid', '#d4d4d4'), nofs=True)
    box(name + '_colh', c + V((0, -0.004, top - rh / 2)), (w, 0.006, rh), emis('xl_colh', '#e8eef0'), nofs=True)
    box(name + '_rowh', c + V((xs[0] + colw[0] * w / 2, -0.004, top - nrow * rh / 2)), (colw[0] * w, 0.006, nrow * rh), emis('xl_colh', '#e8eef0'), nofs=True)
    for i, L in enumerate('ABCD'):
        glyph('%s_cl%d' % (name, i), L, c + V(((xs[i + 1] + xs[i + 2]) / 2, -0.014, top - rh / 2)), rh * 0.45, emis('xl_mt', '#333333'), font=font)
    for r in range(nrow - 1):
        glyph('%s_rn%d' % (name, r), str(r + 1), c + V(((xs[0] + xs[1]) / 2, -0.014, top - (r + 1.5) * rh)), rh * 0.45, emis('xl_mt', '#333333'), font=font)
    allrows = [header] + list(rows)
    for r, row in enumerate(allrows):
        for i, txt in enumerate(row):
            mat = emis('xl_hd', '#1f5a36') if r == 0 else (emis('xl_red', '#c81e1e') if (hl_row is not None and r == hl_row) else emis('xl_tx', '#111111'))
            glyph('%s_t%d_%d' % (name, r, i), txt, c + V(((xs[i + 1] + xs[i + 2]) / 2, -0.016, top - (r + 1.5) * rh)), rh * 0.62, mat, font='cjkb' if r == 0 else font)
    if hl_row is not None:
        z = top - (hl_row + 1.5) * rh
        for (dx, dz, ww, hh) in ((0, rh / 2, w - colw[0] * w, 0.02), (0, -rh / 2, w - colw[0] * w, 0.02)):
            box('%s_hb%.2f' % (name, dz), c + V((colw[0] * w / 2 + dx, -0.018, z + dz)), (ww, 0.006, hh), emis('xl_red', '#c81e1e'), nofs=True)
        box(name + '_sel', c + V((xs[4] + colw[4] * w / 2, -0.02, z)), (colw[4] * w, 0.006, rh), emis('xl_sel', '#c81e1e', alpha=0.18), nofs=True)
    glyph(name + '_fx', 'fx   =年薪×10 → 凑整 300', c + V((-w / 2 + w * 0.03, -0.014, h / 2 - h * 0.225)), rh * 0.36, emis('xl_mt', '#333333'), font=font, align='LEFT')


def checker_floor(name, x0, x1, y0, y1, size, c1='#e8e4dc', c2='#1e1c20', z=0.0):
    """黑白大理石棋盘地（两套面片，平涂，不描边）"""
    nx, ny = int((x1 - x0) / size), int((y1 - y0) / size)
    for par, col in ((0, c1), (1, c2)):
        vs = []; f = []
        for j in range(ny):
            for i in range(nx):
                if (i + j) % 2 != par: continue
                xa, ya = x0 + i * size, y0 + j * size; b = len(vs)
                vs += [V((xa, ya, z)), V((xa + size, ya, z)), V((xa + size, ya + size, z)), V((xa, ya + size, z))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('%s_%d' % (name, par), vs, f, toon('marb_' + col, col, nz=0.12, nsc=1.5, hthr=0.92, thr=0.4), nofs=True, recalc=False)

def column(name, c, h=5.0, r=0.35, col='#e4ded2', gold=None):
    c = V(c); m = toon('col_' + col, col, nz=0.05, lines=('X', 14, 0.12, 0.25))
    box(name + '_pl', c + V((0, 0, 0.2)), (r * 3, r * 3, 0.4), toon('colb_' + col, col))
    lathe(name + '_base', c + V((0, 0, 0.4)), [(r * 1.35, 0), (r * 1.35, 0.12), (r * 1.15, 0.2), (r * 1.2, 0.28), (r, 0.36), (0, 0.36)], toon('colb_' + col, col), seg=20)
    cyl(name + '_sh', c + V((0, 0, 0.76)), c + V((0, 0, h - 0.6)), r, r * 0.9, m, seg=20)
    lathe(name + '_cap', c + V((0, 0, h - 0.6)), [(r * 0.9, 0), (r * 1.05, 0.12), (r * 1.4, 0.4), (0, 0.4)], m_gold(gold) if gold else toon('colb_' + col, col), seg=20)
    box(name + '_ab', c + V((0, 0, h - 0.1)), (r * 3.1, r * 3.1, 0.2), toon('colb_' + col, col))

def grandfather_clock(name, c, rotz=0.0, wood='#3a1e10'):
    i0 = grp(); mw = m_wood(wood)
    box(name + '_b', (0, 0, 0.35), (0.7, 0.45, 0.7), mw)
    box(name + '_w', (0, 0, 1.25), (0.5, 0.35, 1.1), mw)
    box(name + '_wd', (0, -0.18, 1.25), (0.32, 0.02, 0.8), emis('gclk_gl', '#3a2a1a'))
    cyl(name + '_pend', (0, -0.2, 1.6), (0, -0.2, 1.0), 0.012, 0.012, m_gold(), seg=6); sphere(name + '_pb', (0, -0.2, 0.98), 0.08, m_gold(), sc=(1, 0.3, 1), sub=2)
    box(name + '_h', (0, 0, 2.1), (0.68, 0.42, 0.7), mw)
    disc(name + '_f', (0, -0.215, 2.1), 0.26, toon('dial', '#f6f0e0', hthr=1, thr=0.3), seg=28, rot=(D(90), 0, 0))
    torus(name + '_fr', (0, -0.22, 2.1), 0.27, 0.02, m_gold(), seg=28, rs=4, rot=(D(90), 0, 0))
    for (nm, a, L) in (('h', D(-50), 0.14), ('m', D(100), 0.2)):
        box('%s_%s' % (name, nm), (0, -0.23, 0), (0.02, 0.005, L), emis('pw_hand', '#1a2440')); ob = OBJS[-1]; ob.data.transform(Matrix.Translation((0, 0, L / 2))); ob.rotation_euler = (0, a, 0); ob.location = (0, 0, 2.1)
    lathe(name + '_top', (0, 0, 2.45), [(0.38, 0), (0.3, 0.12), (0.0, 0.35)], mw, seg=4, rot=D(45), sx=1.0, sy=0.6)
    grp_xf(i0, M_at(c, rotz))

def hat_stand(name, c):
    c = V(c); mw = m_wood('#3a2416')
    for k in range(3):
        a = 2 * math.pi * k / 3; cyl('%s_ft%d' % (name, k), c + V((0, 0, 0.3)), c + V((0.35 * math.cos(a), 0.35 * math.sin(a), 0)), 0.03, 0.03, mw, seg=6)
    cyl(name + '_p', c, c + V((0, 0, 1.85)), 0.035, 0.03, mw, seg=8)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4; cyl('%s_hk%d' % (name, k), c + V((0, 0, 1.65)), c + V((0.22 * math.cos(a), 0.22 * math.sin(a), 1.8)), 0.02, 0.015, mw, seg=5)
    cyl(name + '_hat', c + V((0.2, 0.0, 1.82)), c + V((0.2, 0.0, 2.05)), 0.12, 0.13, toon('tophat', '#141418'), seg=12)
    cyl(name + '_brim', c + V((0.2, 0, 1.82)), c + V((0.2, 0, 1.84)), 0.2, 0.2, toon('tophat', '#141418'), seg=14)
    sphere(name + '_coat', c + V((-0.12, 0.0, 1.25)), 0.3, toon('coat', '#2a2a34', nz=0.15), sc=(0.6, 0.5, 1.4), sub=2)

def broken_chair(name, c, rotz=0.0):
    i0 = grp(); mw = m_wood('#5a4230')
    box(name + '_seat', (0, 0, 0.45), (0.45, 0.45, 0.05), mw)
    for i, j, hh in ((-1, -1, 0.45), (1, -1, 0.3), (-1, 1, 1.0), (1, 1, 1.0)):
        box('%s_l%d%d' % (name, i, j), (i * 0.19, j * 0.19, hh / 2), (0.045, 0.045, hh), mw)
    for k in range(2): box('%s_bk%d' % (name, k), (0, 0.19, 0.7 + 0.2 * k), (0.4, 0.04, 0.06), mw)
    grp_xf(i0, M_at(c, rotz) @ Matrix.Rotation(D(6), 4, 'Y'))

# ======================= 诡秘之主 gm1 场景（由 gm1_scene.py exec 载入） =======================
# 人物站位：mid 层 y≈0、|x|≤3 留空（相机在 -Y 看 +Y）；相机高 1.5–1.8、lens 24–30 与 sxc 一致 → rig2 人物比例/地平线同 sxc。

def street_ground(pref, y0=-14, y1=140, road_w=7.0, walk_w=4.5, cob='#4a4c54', flag='#6a6a6c', curb='#8a8880', x_span=60):
    """纵深街道：中央石子路 + 两侧路缘石 + 石板人行道 + 排水沟"""
    box(pref + '_road', (0, (y0 + y1) / 2, -0.06), (road_w, y1 - y0, 0.12), m_cobble(cob), nofs=True)
    for s_ in (-1, 1):
        box('%s_curb%d' % (pref, s_), (s_ * (road_w / 2 + 0.15), (y0 + y1) / 2, 0.05), (0.3, y1 - y0, 0.22), m_stone(curb, ax='YZ', w=1.4, h=1.0), nofs=False)
        box('%s_walk%d' % (pref, s_), (s_ * (road_w / 2 + 0.3 + walk_w / 2), (y0 + y1) / 2, 0.06), (walk_w, y1 - y0, 0.2),
            toon('walk_' + flag, flag, nz=0.08, thr=0.4, hthr=1, brick=dict(ax='YX', scale=1.0, w=1.2, h=1.05, mortar=0.012, var=0.9, mc=0.62)), nofs=True)
        box('%s_gut%d' % (pref, s_), (s_ * (road_w / 2 - 0.2), (y0 + y1) / 2, 0.005), (0.35, y1 - y0, 0.02), toon('gutter', cmix(cob, '#000000', 0.35), hthr=1), nofs=True)

def sc_tingen_street():
    """廷根夜街：纵深石子路、两侧红砖/灰泥连排楼（亮窗）、煤气路灯列、远处钟楼与烟囱剪影、雾。"""
    camera((0, -12, 1.7), (0, 30, 2.6), lens=26)
    layer('far')
    skyline('tsky', -60, 60, 120, 8, 18, '#3c4458', seed=11, chim=0.7, lit=0.35)
    skyline('tsky2', -70, 70, 160, 10, 24, '#46506a', seed=12, chim=0.8)
    c = V((6, 105, 0)); mt = toon('ctower', '#3a4054', hthr=1)
    box('clk_b', c + V((0, 0, 11)), (4, 4, 22), mt); lathe('clk_sp', c + V((0, 0, 22)), [(3.0, 0), (0.0, 7)], mt, seg=4, smooth=False, rot=D(45))
    disc('clk_f', c + V((0, -2.05, 18.5)), 1.3, emis('clkf', '#e8d49a', fog=True), seg=24, rot=(D(90), 0, 0))
    layer('mid')
    street_ground('ts')
    cols = ['#6e3428', '#5a4a44', '#7a4030', '#8a7a68', '#5e3026', '#6a5a50']
    k = 0
    for s_ in (-1, 1):
        y = -9 + (2.5 if s_ > 0 else 0)
        while y < 95:
            w = 6.2 + (k % 3) * 0.9; fl = 3 + (k % 2); col = cols[k % len(cols)]
            townhouse('th%d' % k, (s_ * 8.3, y + w / 2, 0), w=w, floors=fl, col=col, rotz=D(-90 * s_), d=6,
                      lit=(0.38,), seed=k * 7, stucco=col in ('#8a7a68', '#5a4a44', '#6a5a50'), shop=('#ffc06a' if (k % 3 == 1) else None), shopc=('#2a3a30', '#3a2a2a')[k % 2],
                      sign=(('CAFE', 'TAILOR', 'BOOKS', 'TOBACCO')[k % 4] if k % 3 == 1 else None), roof_kind='mansard' if k % 4 == 2 else 'gable')
            y += w; k += 1
    for j in range(8):
        for s_ in (-1, 1):
            if j == 0 and s_ < 0: continue
            gaslamp('gl%d_%d' % (j, s_), (s_ * 4.3, -2 + j * 12 + (6 if s_ > 0 else 0), 0.16), lit=True, glow_r=2.6 if j < 3 else 3.2)
    railing_iron('trail', (-4.5, 2.0, 0.16), (-4.5, 8.0, 0.16), h=0.9)
    for k in range(2): barrel('tbar%d' % k, (5.2 + k * 0.7, 5.0 - k * 0.4, 0.16), r=0.35, h=0.85, col='#5a4030')
    layer('fg')
    yf = -7.5
    gaslamp('fgl', (edge(-0.82, yf), yf, -0.2), h=4.4, lit=True, glow_r=2.4, alpha=0.5)
    railing_iron('fgr', (edge(0.55, yf), yf, -0.3), (edge(1.2, yf), yf + 0.5, -0.3), h=1.2)
    for k in range(3): box('fgcr%d' % k, (edge(0.78, yf) + k * 0.25, yf + 0.6 + k * 0.1, -0.1 + k * 0.6 if k < 2 else 0.5), (0.7, 0.7, 0.6), toon('crate', '#5a4428', lines=('X', 3, 0.1, 0.5)), rot=0.1 * k)

def sc_newspaper():
    """晨间早餐桌俯拍：木桌 + 摊开的《廷根先驱报》慈善版 + 茶杯碟 + 方糖 + 金怀表 + 黄油刀。"""
    camera((0, -1.9, 3.05), (0, 0.55, 0.72), lens=30)
    layer('far')
    box('np_floor', (0, 4, -1.0), (20, 20, 0.2), m_floor('#3a2418', ax='YX'))
    layer('mid')
    box('np_table', (0, 0.6, 0.65), (6.5, 4.6, 0.1), toon('nptable', '#5a3420', nz=0.06, brick=dict(ax='XY', scale=1.0, w=6.0, h=0.45, mortar=0.004, var=0.9, mc=0.5)))
    box('np_cloth', (0, 1.6, 0.705), (6.6, 1.6, 0.01), toon('npcloth', '#e8e2d4', lines=('Y', 4, 0.1, 0.25), hthr=1))
    j = grp(); newspaper_geo('npp', 1.0)
    grp_xf(j, Matrix.Translation((-0.15, 0.55, 0.72)) @ Matrix.Rotation(D(-90), 4, 'X') @ Matrix.Rotation(D(4), 4, 'Y'))
    layer('fg')
    cx = V((1.4, 0.05, 0.71))
    lathe('np_saucer', cx, [(0.0, 0), (0.25, 0.01), (0.34, 0.04), (0.0, 0.03)], toon('china', '#f4f2ec', hthr=0.85), seg=28)
    lathe('np_cup', cx + V((0, 0, 0.03)), [(0.08, 0), (0.17, 0.08), (0.2, 0.2), (0.19, 0.2), (0.0, 0.18)], toon('china', '#f4f2ec', hthr=0.85), seg=28)
    disc('np_tea', cx + V((0, 0, 0.215)), 0.18, toon('tea', '#7a3a1a', hthr=0.9), seg=24)
    torus('np_hdl', cx + V((0.22, 0, 0.14)), 0.06, 0.015, toon('china', '#f4f2ec', hthr=0.85), seg=16, rs=4, rot=(D(90), 0, 0))
    torus('np_band', cx + V((0, 0, 0.18)), 0.195, 0.008, m_gold(), seg=28, rs=4)
    j = grp(); pocket_watch_geo('npw', 0.5, open_lid=False)
    grp_xf(j, Matrix.Translation((-1.35, -0.15, 0.73)) @ Matrix.Rotation(D(-80), 4, 'X') @ Matrix.Rotation(D(20), 4, 'Y'))
    box('np_knife', (1.1, -0.4, 0.715), (0.7, 0.05, 0.01), toon('steel', '#b8bcc4', hthr=0.7), rot=D(20))
    for k in range(3): box('np_sugar%d' % k, (1.7 + 0.1 * k, 0.75 + 0.08 * k, 0.74), (0.08, 0.08, 0.08), toon('sugar', '#f8f6f0', hthr=1), rot=0.3 * k)

def sc_orphanage():
    """廷根孤儿院门口（阴天白日）：红砖两层楼 + 山墙招牌、铁栏+门、门前长桌发救济粮（黑面包筐/粥桶）。"""
    camera((0, -12, 1.6), (0, 20, 3.0), lens=27)
    layer('far')
    skyline('osk', -60, 60, 70, 7, 14, '#7a808e', seed=21, chim=0.7)
    for k in range(3): factory_chimney('ofc%d' % k, (-28 + k * 22, 90, 0), h=20 + k * 3, smoke='#8a8c94')
    layer('mid')
    box('o_ground', (0, 40, -0.1), (160, 120, 0.2), m_cobble('#5a5c62'), nofs=True)
    box('o_walk', (0, 6, 0.02), (40, 6, 0.1), toon('owalk', '#7a7a78', thr=0.4, hthr=1, brick=dict(ax='XY', scale=1.0, w=1.2, h=1.0, mortar=0.012, var=0.9, mc=0.62)), nofs=True)
    townhouse('orph', (0, 11.5, 0), w=16, floors=3, col='#7a3a2c', d=8, lit=(), win_cols=6, roof_kind='gable', chimneys=2, seed=3, shopc='#2a3a2a')
    mt = toon('trim_#d8d0c0', '#d8d0c0', nz=0.05)
    mkobj('o_gable', [V((-3, 11.2, 9.55)), V((3, 11.2, 9.55)), V((0, 11.2, 12.2))], [(0, 1, 2)], m_brick('#7a3a2c'), recalc=False)
    box('o_sign', (0, 11.15, 10.2), (4.2, 0.1, 0.8), toon('osign', '#1e2a22'))
    glyph('o_signt', 'TINGEN ORPHANAGE', (0, 11.05, 10.2), 0.42, toon('osignt', '#e8d090', glow=False), font='serif')
    box('o_plq', (-0.25, 11.44, 2.0), (0.95, 0.04, 0.55), m_gold('#b8903a'))
    glyph('o_plqt', '德维尔爵士 捐建', (-0.25, 11.41, 2.0), 0.13, emis('o_plqi', '#3a2a10'), font='cjkb')
    for s_ in (-1, 1): townhouse('onb%d' % s_, (s_ * 15.5, 13.5, 0), w=8, floors=3, col='#5a4a44' if s_ < 0 else '#6a5a50', d=6, stucco=True, seed=40 + s_, door=False)
    railing_iron('o_r1', (-8.5, 9.0, 0.07), (-1.4, 9.0, 0.07), h=1.3); railing_iron('o_r2', (1.4, 9.0, 0.07), (8.5, 9.0, 0.07), h=1.3)
    for s_ in (-1, 1): box('o_gp%d' % s_, (s_ * 1.4, 9.0, 0.8), (0.3, 0.3, 1.6), m_stone('#8a8478'))
    # 救济粮长桌（左后，中央留人）
    tc = V((-5.0, 4.5, 0))
    box('o_table', tc + V((0, 0, 0.8)), (3.2, 1.0, 0.08), m_wood('#6a4a30'))
    for i in (-1, 1):
        for jj in (-1, 1): box('o_tl%d%d' % (i, jj), tc + V((i * 1.45, jj * 0.4, 0.4)), (0.08, 0.08, 0.8), m_wood('#6a4a30'))
    box('o_tcloth', tc + V((0, -0.5, 0.65)), (3.3, 0.02, 0.35), toon('ocloth', '#d8d0c0'))
    for k in range(2):
        b = tc + V((-0.8 + k * 1.1, 0.05, 0.84))
        lathe('o_bsk%d' % k, b, [(0.32, 0), (0.42, 0.25), (0.0, 0.25)], toon('basket', '#a07a48', lines=('Z', 14, 0.18, 0.5)), seg=20)
        for q in range(4): bread('o_br%d_%d' % (k, q), b + V((-0.15 + 0.1 * q, (-1) ** q * 0.08, 0.22 + 0.04 * (q % 2))), 0.6, rot=q * 0.7)
    lathe('o_pot', tc + V((1.1, 0.05, 0.84)), [(0.3, 0), (0.34, 0.4), (0.36, 0.42), (0.0, 0.42)], toon('pot', '#4a4a50', hthr=0.8), seg=16)
    for k in range(3): lathe('o_sack%d' % k, tc + V((-2.0 - 0.6 * k, 0.6, 0)), [(0.3, 0), (0.36, 0.4), (0.25, 0.75), (0.1, 0.85), (0.0, 0.85)], toon('sack', '#b8a07a', nz=0.2), seg=12)
    layer('fg')
    yf = -7.0
    gaslamp('ofl', (edge(0.84, yf), yf, -0.3), h=4.6, lit=False)
    for k in range(2): lathe('ofsk%d' % k, (edge(-0.97, yf) + 0.45 * k, yf + 0.3 * k, -0.55), [(0.26, 0), (0.32, 0.4), (0.22, 0.75), (0.09, 0.82), (0.0, 0.82)], toon('sack', '#b8a07a', nz=0.2), seg=12)

def _bedroom(pref, paper, dado, floor, bedpos, bedrot, quilt, drape_col, win_x, win_glass, view, mirror_x=0.9, fire=False, frost=True, wardrobe_x=None, extra=None, Y1=6.0, fire_x=-3.5):
    camera((0, -7.6, 1.6), (0, 10, 1.85), lens=24)
    room(pref, W=7.0, Y1=Y1, paper=paper, dado=dado, floor=floor, ceil='#1e222c', cornice='#c8c4bc')
    layer('far')
    j = grp(); curtain_window(pref + '_win', (0, 0, 0), w=1.7, h=2.6, glass=win_glass, drape_col=drape_col, frost=frost)
    grp_xf(j, Matrix.Translation((win_x, Y1, 2.3)))
    if view: view()
    for k, (x, z) in enumerate(((-4.8, 3.0), (-3.0, 3.2))):
        portrait('%s_pt%d' % (pref, k), (x, Y1 - 0.06, z), w=0.8 if k else 1.0, h=1.0 if k else 1.3, bg=('#2a3428', '#3a2a24')[k], coat=('#1a1a22', '#4a2a3a')[k])
    layer('mid')
    rug(pref + '_rug', (0.3, 1.0, 0), 6.0, 4.2, field=cmix(quilt, '#000000', 0.35), border='#8a6a3a', inner=cmix(drape_col, '#000000', 0.2))
    bed4(pref + '_bed', bedpos, rotz=bedrot, quilt=quilt, drape_col=drape_col)
    cheval(pref + '_mir', (mirror_x, 4.6, 0), rotz=D(-8), h=2.1, w=0.9)
    side_table(pref + '_nt', (bedpos[0] - 1.7 * (1 if bedpos[0] > 0 else -1), bedpos[1] + 0.9, 0), r=0.35, h=0.7)
    lathe(pref + '_cdl', (bedpos[0] - 1.7 * (1 if bedpos[0] > 0 else -1), bedpos[1] + 0.9, 0.7), [(0.12, 0), (0.04, 0.04), (0.035, 0.12), (0.0, 0.12)], m_gold('#b8903a'), seg=10)
    cyl(pref + '_cdlw', (bedpos[0] - 1.7 * (1 if bedpos[0] > 0 else -1), bedpos[1] + 0.9, 0.82), (bedpos[0] - 1.7 * (1 if bedpos[0] > 0 else -1), bedpos[1] + 0.9, 1.0), 0.03, 0.03, toon('cdlw', '#f4eedc'), seg=8)
    if wardrobe_x is not None:
        wx = wardrobe_x; mw = m_wood('#2e1a12')
        box(pref + '_wd', (wx, 5.3, 1.25), (1.8, 0.7, 2.5), mw)
        box(pref + '_wdt', (wx, 5.25, 2.6), (2.0, 0.8, 0.2), mw)
        for s_ in (-1, 1): box('%s_wdd%d' % (pref, s_), (wx + s_ * 0.44, 4.93, 1.3), (0.78, 0.04, 2.0), toon('wdp', '#3a2218', lines=('Z', 6, 0.05, 0.35)))
    if fire:
        fireplace(pref + '_fp', (fire_x, 5.85, 0), w=2.0, h=1.4, stone='#b8b0a4', lit=False)
    if extra: extra()
    layer('fg')
    yf = -5.5
    md = toon('cdr_' + drape_col, drape_col, lines=('X', 3.6, 0.2, 0.5), nz=0.1)
    drape(pref + '_fdr', edge(0.62, yf), edge(1.15, yf), 4.6, -0.4, yf, md, side_gather=0.6, folds=8)
    xf = edge(-0.8, yf)
    side_table(pref + '_fst', (xf, yf, -0.25), r=0.42, h=0.95, top='#2a3040')
    lathe(pref + '_fcs', (xf + 0.1, yf, 0.71), [(0.13, 0), (0.05, 0.05), (0.04, 0.22), (0.1, 0.25), (0.0, 0.26)], m_gold('#9a7a3a'), seg=12)
    cyl(pref + '_fcw', (xf + 0.1, yf, 0.97), (xf + 0.1, yf, 1.15), 0.035, 0.035, toon('cdlw', '#f4eedc'), seg=8)
    flame(pref + '_fcf', (xf + 0.1, yf, 1.16), 0.12, 0.05, seed=4, halo_r=0.8, halo_col='#ffb060', tongues=1)
    for k in range(2): box('%s_fbk%d' % (pref, k), (xf - 0.15, yf + 0.05 * k, 0.74 + 0.06 * k), (0.4, 0.3, 0.06), toon('book_%d' % k, ('#3a1a1a', '#1a2a3a')[k]), rot=0.2 * k)

def sc_bedroom():
    """德维尔爵士卧室（廷根）：深蓝绿条纹墙纸、四柱床（右）、立镜（中后，人物身后）、结霜高窗月光、冷壁炉、衣柜。阴冷蓝。"""
    def view():
        disc('bv_moon', (3.0, 6.6, 3.3), 0.3, emis('moon', '#eef4ff'), seg=24, rot=(D(90), 0, 0), nofs=True)
        skyline('bv_sk', -2, 8, 30, 3, 7, '#1a2234', seed=5, chim=0.8)
    _bedroom('bd', '#2a3c48', '#1e1a18', '#3a2418', (4.4, 3.4, 0), D(0), '#3a4a6a', '#2a3450', 2.2, '#4a5c84', view, mirror_x=-0.2, fire=True, wardrobe_x=-6.0)

def sc_villa_bedroom():
    """乡下别墅卧室：浅色碎花墙纸、白漆护墙板、床在左、立镜在右后、窗外月下田野与树、壁炉。冷月蓝。"""
    def view():
        disc('vv_moon', (-2.0, 6.7, 3.4), 0.28, emis('moon', '#eef4ff'), seg=24, rot=(D(90), 0, 0), nofs=True)
        for k in range(4): sphere('vv_tree%d' % k, (-3.6 + k * 0.9, 9 + k, 1.6 + 0.3 * k), 0.8, toon('vtree', '#1e2a2e', hthr=1), sc=(1, 0.5, 1.2), sub=2, disp=0.2, seed=k)
        box('vv_field', (-1.5, 10, 0.8), (8, 6, 0.2), toon('vfield', '#2a3438', hthr=1))
    _bedroom('vb', '#6a7a86', '#c8c4b8', '#6a4a30', (-4.3, 3.4, 0), D(0), '#6a7aa0', '#8a7a9a', -1.2, '#4a5c84', view, mirror_x=0.9, fire=True, fire_x=3.9, wardrobe_x=6.1)

def sc_backlund_bedroom():
    """贝克兰德卧室：深酒红墙纸、床居左中、立镜右后，窗外工业烟囱+烟（远处炉火映红）。"""
    def view():
        for k in range(5): factory_chimney('bbf%d' % k, (-1 + k * 2.2, 30 + k * 4, -4), h=10 + 3 * (k % 2), r=0.5, col='#2a2228', smoke='#4a3e44')
        box('bb_glow', (2, 40, 0), (30, 1, 6), emis('bbglow', '#7a3a2a', fog=False))
    _bedroom('bb', '#4a1e24', '#1a1210', '#3a2418', (-3.8, 3.4, 0), D(0), '#5a2a30', '#3a2a38', 2.4, '#3a3448', view, mirror_x=0.4, fire=False, wardrobe_x=5.8)

def sc_mirror():
    """镜子特写：深色墙纸前的大立镜（镀金椭圆框），镜面暗冷蓝、中央大面积留空给鬼影 fx；左侧烛台、右侧帷幔边。"""
    camera((0, -4.2, 1.55), (0, 1, 1.55), lens=32)
    layer('far')
    box('mr_wall', (0, 1.6, 2.5), (12, 0.2, 5), m_paper('#24323e', 0.3, 'X', zg=(2.6, 5.0, 0.5)))
    box('mr_dado', (0, 1.48, 0.5), (12, 0.06, 1.0), toon('dado_#1e1a18', '#1e1a18'))
    box('mr_rail', (0, 1.44, 1.0), (12, 0.1, 0.08), toon('corn_#c8c4bc', '#c8c4bc'))
    layer('mid')
    box('mr_floor', (0, 0, -0.1), (12, 8, 0.2), m_floor('#3a2418'), nofs=True)
    j = grp(); wall_mirror('mr_m', (0, 0, 0), rx=1.05, rz=1.38, frame='#b8902e', glass='#3a4a66', crest=True)
    grp_xf(j, Matrix.Translation((0, 1.3, 1.85)))
    box('mr_cons', (0, 1.25, 0.42), (2.6, 0.55, 0.08), m_wood('#2a1810'))
    for s_ in (-1, 1): lathe('mr_cl%d' % s_, (s_ * 1.1, 1.25, 0), [(0.06, 0), (0.08, 0.2), (0.04, 0.38), (0.0, 0.38)], m_wood('#2a1810'), seg=8)
    layer('fg')
    lathe('mr_cdl', (-1.25, -1.6, 0.6), [(0.16, 0), (0.05, 0.06), (0.04, 0.5), (0.1, 0.55), (0.0, 0.57)], m_gold('#b8903a'), seg=12)
    cyl('mr_cdlw', (-1.25, -1.6, 1.17), (-1.25, -1.6, 1.42), 0.04, 0.04, toon('cdlw', '#f4eedc'), seg=8)
    flame('mr_cf', (-1.25, -1.6, 1.43), 0.13, 0.05, seed=2, halo_r=0.9, halo_col='#ffb060', tongues=1)
    md = toon('cdr_#2a3450', '#2a3450', lines=('X', 3.6, 0.2, 0.5), nz=0.1)
    drape('mr_dr', 1.2, 2.0, 3.4, -0.5, -1.4, md, side_gather=0.5, folds=8)

def sc_dreamfog():
    """梦境灰雾：无边灰白雾海、雾中浮现的模糊工厂烟囱剪影、地面雾层、远处一缕冷光。"""
    camera((0, -10, 1.7), (0, 20, 2.4), lens=26)
    layer('far')
    for k in range(4): factory_chimney('dfc%d' % k, (-22 + k * 15, 70 + k * 8, -2), h=18 + k * 4, r=1.0, col='#9a9ca4', band='#8a8c94', smoke=None)
    mc = toon('dfc_cl', '#c8cad0', nz=0.15, nsc=0.6, hthr=1, thr=0.38)
    for k in range(7): cloud('dfcf%d' % k, (-36 + k * 12, 40 + (k % 3) * 6, 1 + (k % 2) * 3), 5 + (k % 3), mc, seed=k + 300, n=7, flat=0.5)
    layer('mid')
    box('df_floor', (0, 40, -0.2), (200, 120, 0.2), toon('df_fl', '#9a9ca6', nz=0.2, nsc=0.08, hthr=1, thr=0.42), nofs=True)
    mcm = toon('dfc_cm', '#b8bac2', nz=0.15, nsc=0.8, hthr=1, thr=0.4)
    for k, (x, y, s) in enumerate(((-9, 8, 2.4), (9, 9, 2.6), (-14, 16, 3.2), (14, 18, 3.4), (-5, 22, 2.6), (6, 26, 2.8))):
        cloud('dfm%d' % k, (x, y, 0.2), s, mcm, seed=k + 320, n=6, flat=0.4)
    for ob in OBJS:
        if ob.type == 'META' and ob.name not in NOFS.objects: NOFS.objects.link(ob)
    layer('fg')
    yf = -6.5; mfg = toon('dfc_fg', '#a8aab2', nz=0.15, nsc=0.8, hthr=1, thr=0.4)
    for k, (fx, z, s) in enumerate(((-0.95, -1.6, 2.2), (0.95, -1.8, 2.4), (-0.6, -2.4, 1.6), (0.65, -2.5, 1.5))):
        cloud('dff%d' % k, (edge(fx, yf), yf, z), s, mfg, seed=k + 340, n=7, flat=0.45); NOFS.objects.link(OBJS[-1])

def sc_factory():
    """铅白工厂车间：高大砖墙+铸铁桁架天窗、后部瓶形窑炉、铅白缸/桶、长工作台与白粉堆、蒸汽管道、天轴皮带、悬链。灰白粉尘。"""
    camera((0, -11, 1.7), (0, 20, 3.0), lens=24)
    layer('far')
    mb = m_brick('#8a8278', ax='XZ', name='fbrk', var=0.92)
    box('f_bw', (0, 22.2, 6), (40, 0.4, 12), mb)
    for k in range(5):
        j = grp(); window('f_bwin%d' % k, 2.2, 4.0, '#e8ecee', frame='#6a6a6a', panes=(4, 6), sill='#9a948a', lintel='#9a948a', arch=True)
        grp_xf(j, Matrix.Translation((-12 + k * 6, 22.0, 6.5)))
    c = V((0, 18.5, 0))
    lathe('f_kiln', c, [(4.2, 0), (4.3, 2.5), (3.9, 5.0), (2.8, 7.5), (1.4, 9.5), (1.3, 13.0), (1.5, 13.4), (0.0, 13.4)], m_brick('#9a7e6a', ax='XZ', name='kbrk'), seg=28)
    for z in (1.2, 3.0, 4.8, 6.5): torus('f_kb%.1f' % z, c + V((0, 0, z)), 4.3 - max(0, z - 2.5) * 0.36 + 0.05, 0.08, m_iron(), seg=40, rs=4)
    box('f_kdoor', c + V((0, -4.25, 1.1)), (1.4, 0.3, 2.2), emis('kfire', '#ffb060', fog=True))
    box('f_kdf', c + V((0, -4.35, 1.1)), (1.8, 0.2, 2.6), m_brick('#6a5a50', ax='XZ', name='kdbrk'))
    layer('mid')
    box('f_floor', (0, 6, -0.1), (60, 36, 0.2), toon('f_floor', '#8a8680', nz=0.1, nsc=0.3, hthr=1, thr=0.4, brick=dict(ax='XY', scale=1.0, w=1.6, h=1.6, mortar=0.006, var=0.92, mc=0.7)), nofs=True)
    for s_ in (-1, 1):
        box('f_sw%d' % s_, (s_ * 13, 6, 6), (0.4, 36, 12), m_brick('#8a8278', ax='YZ', name='fbrky'))
        for k in range(4):
            j = grp(); window('f_sws%d_%d' % (s_, k), 2.0, 3.6, '#e4e8ea', frame='#6a6a6a', panes=(3, 5), sill='#9a948a', lintel='#9a948a', arch=True)
            grp_xf(j, Matrix.Translation((s_ * 12.8, 2 + k * 5, 6.0)) @ Matrix.Rotation(D(-90 * s_), 4, 'Z'))
    mi = m_iron()
    for k in range(5):  # 屋架桁架
        y = -2 + k * 5.5
        cyl('f_tb%d' % k, (-13, y, 10), (13, y, 10), 0.12, 0.12, mi, seg=6, smooth=False)
        for s_ in (-1, 1):
            cyl('f_tr%d%d' % (k, s_), (s_ * 13, y, 10), (0, y, 13.5), 0.12, 0.12, mi, seg=6, smooth=False)
            for q in range(1, 4):
                x = s_ * 13 * (1 - q / 4)
                cyl('f_tv%d%d%d' % (k, s_, q), (x, y, 10), (x, y, 10 + 3.5 * q / 4), 0.05, 0.05, mi, seg=4, smooth=False)
                cyl('f_td%d%d%d' % (k, s_, q), (x, y, 10), (s_ * 13 * (1 - (q + 1) / 4), y, 10 + 3.5 * (q + 1) / 4), 0.04, 0.04, mi, seg=4, smooth=False)
    for k in range(3): box('f_sky%d' % k, (0, 1 + k * 7, 12.6), (4, 3, 0.05), emis('fsky', '#f4f6f8'), rot=0)
    # 天轴 + 皮带轮
    cyl('f_shaft', (-9, -4, 8.2), (-9, 20, 8.2), 0.09, 0.09, mi, seg=8)
    for k in range(4):
        y = -1 + k * 5.5
        cyl('f_pul%d' % k, (-9, y - 0.12, 8.2), (-9, y + 0.12, 8.2), 0.55, 0.55, mi, seg=16)
        box('f_belt%d' % k, (-8.6, y, 5.1), (0.04, 0.2, 6.2), toon('belt', '#3a2a20'), rot=0)
        box('f_belt%db' % k, (-9.4, y, 5.1), (0.04, 0.2, 6.2), toon('belt', '#3a2a20'), rot=0)
    # 铅白缸（左后）、桶阵、工作台（右）
    for k in range(4):
        barrel('f_vat%d' % k, (-8.5 + (k % 2) * 1.6, 9 + (k // 2) * 2.2, 0), r=0.7, h=1.2, col='#6a5a4a', top='#eeeee8')
    for k in range(6):
        barrel('f_brl%d' % k, (-4.8 + (k % 3) * 0.95, 13 + (k // 3) * 1.0, 0), r=0.42, h=0.95, col='#7a6448', top='#f2f2ec' if k % 2 == 0 else None, lid=(k % 2 == 1))
    mw = m_wood('#6a5a48')
    for t in range(2):
        tc = V((6.0, 3.0 + t * 5.0, 0))
        box('f_bench%d' % t, tc + V((0, 0, 0.9)), (4.5, 1.2, 0.12), mw)
        for i in (-1, 1):
            for jj in (-1, 1): box('f_bl%d%d%d' % (t, i, jj), tc + V((i * 2.1, jj * 0.5, 0.45)), (0.12, 0.12, 0.9), mw)
        for q in range(3):
            sphere('f_pile%d%d' % (t, q), tc + V((-1.4 + q * 1.3, 0, 0.96)), 0.35, toon('powder', '#f4f4f0', hthr=1, nz=0.1), sc=(1.2, 0.9, 0.45), sub=2, disp=0.15, seed=q + t)
            bucket('f_bk%d%d' % (t, q), tc + V((-1.6 + q * 1.5, -0.95, 0)), r=0.26, h=0.38, col='#7a7a78', fill='#eeeee8')
    pipe('f_p1', [(-12.6, -6, 4.5), (-12.6, 18, 4.5)], r=0.22, col='#6a5e52')
    pipe('f_p2', [(12.6, -6, 3.6), (12.6, 15, 3.6), (8, 15, 3.6), (8, 15, 9.8)], r=0.2, col='#6a5e52')
    pipe('f_p3', [(-5.5, 15.5, 0), (-5.5, 15.5, 6.5), (-3.5, 15.5, 8.2)], r=0.25, col='#5a4e44')
    for k in range(3): cyl('f_chain%d' % k, (3 + k * 2.5, 6 + k * 3, 10), (3 + k * 2.5, 6 + k * 3, 6.5 - k * 0.5), 0.03, 0.03, mi, seg=4, smooth=False)
    for k in range(4): halo('f_haze%d' % k, (-6 + k * 4, 8 + k * 2.5, 3.0), 6.0, '#f4f2ea', 0.18, 1.6)
    layer('fg')
    yf = -6.8
    for k in range(3): barrel('f_fb%d' % k, (edge(-0.92, yf) + k * 0.9, yf + (k % 2) * 0.6, -0.8), r=0.55, h=1.4, col='#6a5a44', top='#f2f2ec' if k != 1 else None, lid=(k == 1))
    pipe('f_fp', [(edge(1.1, yf), yf + 0.5, 3.4), (edge(0.9, yf), yf + 0.5, 3.4), (edge(0.9, yf), yf + 0.5, -2)], r=0.16, col='#5a4e44')
    bucket('f_fbk', (edge(0.86, yf), yf - 0.2, -0.6), r=0.4, h=0.55, col='#7a7a78', fill='#eeeee8')

def sc_glaze():
    """瓷器上釉工坊：长工作台（中前留出坐位）、成摞瓷盘、釉桶、靠墙盘架（立盘）、晾坯木架、左侧高窗冷光柱、吊灯。"""
    camera((0, -9, 1.6), (0, 10, 2.1), lens=25)
    room('gz', W=8.0, Y1=6.5, paper='#7a7e78', stripe=0.15, dado='#5a4e40', floor='#6a5a48', ceil='#4a4a48', cornice='#9a968c',
         floor_m=toon('gz_fl', '#6e665c', nz=0.1, hthr=1, thr=0.4, brick=dict(ax='XY', scale=1.0, w=1.0, h=1.0, mortar=0.01, var=0.9, mc=0.65)))
    layer('far')
    mw = m_wood('#5a4632')
    for r in range(4):  # 后墙盘架
        box('gz_sh%d' % r, (2.5, 6.2, 0.8 + r * 0.75), (7.5, 0.5, 0.06), mw)
        for k in range(14):
            plate('gz_wp%d_%d' % (r, k), (-1.0 + k * 0.5, 6.25, 1.06 + r * 0.75), 0.22, rot=(D(80), 0, 0), rim=('#3a5a9a', '#2a4a8a', '#6a7a9a')[k % 3])
    for s_ in (-1, 1): box('gz_shs%d' % s_, (2.5 + s_ * 3.75, 6.2, 1.9), (0.08, 0.55, 3.2), mw)
    j = grp(); window('gz_bwin', 1.8, 2.4, '#dfe6ea', frame='#8a8678', panes=(3, 4), sill='#9a948a', lintel=None)
    grp_xf(j, Matrix.Translation((-4.4, 6.5, 2.6)))
    layer('mid')
    for k in range(2):
        j = grp(); window('gz_lw%d' % k, 1.6, 2.6, '#e8eef0', frame='#8a8678', panes=(3, 4), sill='#9a948a', lintel=None)
        grp_xf(j, Matrix.Translation((-8.0, -1 + k * 4.5, 2.4)) @ Matrix.Rotation(D(90), 4, 'Z'))
        light_beam('gz_beam%d' % k, (-7.6, -1 + k * 4.5, 3.5), V((-3.0, -1 + k * 4.5 + 1.5, 0.02)), 1.6, '#eef4f8', 0.12)
    # 长桌两条：左右分列，中央留人
    for s_ in (-1, 1):
        tc = V((s_ * 4.3, 1.5, 0))
        box('gz_t%d' % s_, tc + V((0, 0, 0.85)), (3.6, 1.3, 0.1), m_wood('#7a6248'))
        for i in (-1, 1):
            for jj in (-1, 1): box('gz_tl%d%d%d' % (s_, i, jj), tc + V((i * 1.65, jj * 0.55, 0.42)), (0.1, 0.1, 0.84), m_wood('#7a6248'))
        for q in range(3): plate_stack('gz_ps%d%d' % (s_, q), tc + V((-1.2 + q * 1.1, 0.25, 0.9)), n=6 + q * 2, r=0.2)
        bucket('gz_gb%d' % s_, tc + V((s_ * -1.2, -0.25, 0.9)), r=0.22, h=0.3, col='#8a8a88', fill='#e8e0c8', handle=False)
        for q in range(2): lathe('gz_vase%d%d' % (s_, q), tc + V((0.6 + 0.4 * q, -0.3, 0.9)), [(0.06, 0), (0.12, 0.12), (0.08, 0.28), (0.05, 0.34), (0.07, 0.4), (0.0, 0.4)], toon('bisque', '#e8e0d4', hthr=0.9), seg=16)
        cyl('gz_stool%d' % s_, tc + V((s_ * -0.6, -1.1, 0)), tc + V((s_ * -0.6, -1.1, 0.55)), 0.22, 0.22, m_wood('#5a4632'), seg=10)
    for k in range(3): bucket('gz_fb%d' % k, (6.2 + 0.7 * k, 4.6 - 0.3 * k, 0), r=0.33, h=0.5, col='#6a6460', fill=('#e8e0c8', '#c8d0d8', '#e8e0c8')[k])
    for k in range(2):  # 晾坯架
        x = -6.5 + k * 1.4
        for z in range(5): box('gz_rk%d_%d' % (k, z), (x, 4.6, 0.4 + z * 0.45), (1.2, 0.6, 0.04), mw)
        for s_ in (-1, 1): box('gz_rkp%d%d' % (k, s_), (x + s_ * 0.58, 4.6, 1.2), (0.05, 0.6, 2.4), mw)
    for s_ in (-1, 1):
        cyl('gz_lc%d' % s_, (s_ * 3, 2, 4.6), (s_ * 3, 2, 3.3), 0.015, 0.015, m_iron(), seg=4, smooth=False)
        lathe('gz_lamp%d' % s_, (s_ * 3, 2, 3.0), [(0.4, 0), (0.12, 0.3), (0.0, 0.32)], toon('lshade', '#3a4a3a', hthr=0.8), seg=16)
        sphere('gz_lb%d' % s_, (s_ * 3, 2, 3.02), 0.1, emis('lbulb', '#ffe0a0'), sub=1, nofs=True)
    layer('fg')
    yf = -5.5
    j = grp(); plate_stack('gz_fps', (0, 0, 0), n=12, r=0.32)
    grp_xf(j, Matrix.Translation((edge(-0.82, yf), yf, -0.2)))
    box('gz_fbox', (edge(-0.82, yf), yf + 0.1, -0.6), (1.4, 1.0, 0.8), m_wood('#5a4632'))
    bucket('gz_fbk', (edge(0.84, yf), yf, -0.5), r=0.45, h=0.6, col='#7a7a78', fill='#e8e0c8')

def sc_harriet_home():
    """海莉叶家·贫民窟破屋（夜，一盏油灯）：灰泥剥落露砖、左铁床（哥哥躺处）+补丁被、右小木摇床、漏风破窗（木板+破布塞）、小铁炉+烟管、旧桌黑面包、晾衣绳破衣、接漏水桶。"""
    camera((0, -8, 1.5), (0, 8, 1.9), lens=24)
    layer('far')
    mpl = toon('slplaster', '#8a8478', nz=0.2, nsc=0.5, hthr=1, zgrad=(2.2, 4.2, 0.6))
    box('sl_bw', (0, 5.15, 2.2), (20, 0.3, 4.4), mpl)
    for k, (x, z, w_, h_) in enumerate(((-4.8, 3.2, 1.6, 1.0), (2.0, 1.0, 1.2, 0.8), (5.8, 3.4, 1.0, 1.3), (-1.5, 3.7, 0.9, 0.5))):
        box('sl_brk%d' % k, (x, 5.0, z), (w_, 0.04, h_), m_brick('#6a3a2e', name='slbrk'))
    for k in range(5):
        x = -6 + k * 3.1; cyl('sl_crack%d' % k, (x, 4.98, 3.8), (x + 0.4, 4.98, 2.6), 0.012, 0.008, toon('crack', '#3a3630'), seg=4, smooth=False)
    wc = V((3.2, 5.0, 2.4))
    box('sl_win', wc, (1.4, 0.05, 1.1), emis('slwin', '#3a4660'))
    ml = m_wood('#4a3a2c')
    for (dx, dz, w_, h_) in ((0, 0.6, 1.7, 0.1), (0, -0.6, 1.7, 0.1), (-0.75, 0, 0.1, 1.3), (0.75, 0, 0.1, 1.3), (0, 0, 0.05, 1.1), (0, 0.05, 1.4, 0.05)):
        box('sl_wf%.2f%.2f' % (dx, dz), wc + V((dx, -0.06, dz)), (w_, 0.06, h_), ml)
    box('sl_board', wc + V((0.3, -0.1, 0.25)), (0.75, 0.05, 0.22), m_wood('#6a5440'), rot=0)
    piv(OBJS[-1]).rotation_euler = (0, D(12), 0)
    sphere('sl_rag', wc + V((-0.35, -0.1, -0.25)), 0.22, toon('rag', '#8a7a6a', nz=0.3), sc=(1, 0.4, 0.8), sub=2, disp=0.3, seed=2)
    box('sl_ceil', (0, 0, 4.2), (20, 14, 0.2), toon('slceil', '#3a342c', lines=('Y', 1.2, 0.12, 0.5)))
    for k in range(3): cyl('sl_beam%d' % k, (-10, -2 + k * 3, 4.0), (10, -2 + k * 3, 4.0), 0.14, 0.12, m_wood('#3a2a1e'), seg=7, smooth=False)
    layer('mid')
    box('sl_floor', (0, 0, -0.1), (20, 14, 0.2), m_floor('#4a3c30', ax='YX', w=2.2, h=0.25), nofs=True)
    for s_ in (-1, 1): box('sl_side%d' % s_, (s_ * 7.3, 0, 2.2), (0.3, 14, 4.4), mpl)
    # 铁床（左）
    bc = V((-4.6, 3.0, 0)); mi = m_iron()
    for i in (-1, 1):
        for jj in (-1, 1): cyl('sl_bp%d%d' % (i, jj), bc + V((i * 1.0, jj * 1.1, 0)), bc + V((i * 1.0, jj * 1.1, 1.0 if jj > 0 else 0.75)), 0.035, 0.035, mi, seg=6)
    for jj in (-1, 1):
        cyl('sl_bt%d' % jj, bc + V((-1.0, jj * 1.1, 1.0 if jj > 0 else 0.75)), bc + V((1.0, jj * 1.1, 1.0 if jj > 0 else 0.75)), 0.03, 0.03, mi, seg=6)
        for q in range(5): cyl('sl_bs%d%d' % (jj, q), bc + V((-0.66 + q * 0.33, jj * 1.1, 0.45)), bc + V((-0.66 + q * 0.33, jj * 1.1, 1.0 if jj > 0 else 0.75)), 0.015, 0.015, mi, seg=4, smooth=False)
    box('sl_mat', bc + V((0, 0, 0.5)), (1.9, 2.1, 0.2), toon('straw', '#a8946a', nz=0.2, lines=('X', 6, 0.1, 0.5)), bevel=0.05)
    box('sl_blk', bc + V((0, -0.35, 0.64)), (2.0, 1.4, 0.1), toon('quilt_sl', '#6a6a5a', nz=0.25, nsc=2), bevel=0.03)
    for k, (dx, dy, col) in enumerate(((-0.4, -0.5, '#8a5a3a'), (0.4, -0.1, '#5a6a7a'), (0.1, -0.8, '#7a6a4a'))):
        box('sl_patch%d' % k, bc + V((dx, dy, 0.7)), (0.4, 0.35, 0.02), toon('patch_' + col, col))
    sphere('sl_pil', bc + V((0, 0.75, 0.72)), 0.3, toon('pill', '#c8c0a8'), sc=(1.4, 0.7, 0.4), sub=2)
    # 小摇床（右）
    cc = V((4.6, 2.6, 0)); mw = m_wood('#6a5038')
    box('sl_crib', cc + V((0, 0, 0.55)), (1.2, 0.7, 0.08), mw)
    for i in (-1, 1):
        box('sl_cribe%d' % i, cc + V((i * 0.62, 0, 0.6)), (0.06, 0.8, 0.6), mw)
        for q in range(7): cyl('sl_crs%d%d' % (i, q), cc + V((-0.5 + q * 0.166, i * 0.35, 0.55)), cc + V((-0.5 + q * 0.166, i * 0.35, 0.95)), 0.018, 0.018, mw, seg=4, smooth=False)
        torus('sl_rock%d' % i, cc + V((i * 0.62, 0, 0.35)), 0.4, 0.03, mw, seg=16, rs=4, rot=(D(90), 0, D(90))); piv(OBJS[-1]).scale = (1, 1, 0.5)
    sphere('sl_cribb', cc + V((0, 0, 0.66)), 0.5, toon('rag', '#8a7a6a', nz=0.3), sc=(1.0, 0.55, 0.2), sub=2)
    # 铁炉 + 烟管、桌子、黑面包
    sc = V((1.2, 4.3, 0))
    box('sl_stove', sc + V((0, 0, 0.45)), (0.8, 0.6, 0.9), toon('stove', '#2a2826', hthr=0.8))
    box('sl_stdr', sc + V((0, -0.31, 0.4)), (0.4, 0.02, 0.3), emis('embr', '#c8642a'))
    cyl('sl_stp', sc + V((0, 0, 0.9)), sc + V((0, 0, 3.4)), 0.09, 0.09, m_iron(), seg=8)
    cyl('sl_stp2', sc + V((0, 0, 3.4)), sc + V((0, 0.8, 3.4)), 0.09, 0.09, m_iron(), seg=8)
    tc = V((-1.6, 3.8, 0))
    box('sl_tab', tc + V((0, 0, 0.75)), (1.3, 0.8, 0.06), mw)
    for i in (-1, 1):
        for jj in (-1, 1): box('sl_tl%d%d' % (i, jj), tc + V((i * 0.58, jj * 0.33, 0.37)), (0.07, 0.07, 0.75), mw)
    lathe('sl_bsk', tc + V((-0.25, 0, 0.78)), [(0.15, 0), (0.24, 0.14), (0.2, 0.14), (0.12, 0.03), (0.0, 0.03)], toon('basket', '#a07a48', lines=('Z', 14, 0.18, 0.5)), seg=18)
    lathe('sl_cup', tc + V((0.35, 0.1, 0.78)), [(0.05, 0), (0.07, 0.14), (0.0, 0.12)], toon('tin', '#8a8a88', hthr=0.8), seg=10)
    lathe('sl_lamp', tc + V((0.2, 0.15, 0.78)), [(0.07, 0), (0.1, 0.04), (0.035, 0.08), (0.035, 0.16), (0.09, 0.2), (0.06, 0.32), (0.05, 0.36), (0.0, 0.36)], toon('bronze', '#7a6a40', thr=0.45), seg=12)
    flame('sl_lampf', tc + V((0.2, 0.15, 1.2)), 0.12, 0.04, seed=6, halo_r=1.6, halo_col='#ffb050', tongues=1)
    cyl('sl_line', (-6, 1.0, 2.8), (6, 1.5, 2.9), 0.01, 0.01, toon('rope', '#8a7050'), seg=4, smooth=False)
    for k, (x, col) in enumerate(((-3.2, '#7a6a58'), (-2.4, '#5a6470'), (2.6, '#8a7a64'))):
        drape('sl_cl%d' % k, x - 0.3, x + 0.3, 2.82 + 0.004 * x, 2.0 + 0.1 * k, 1.0 + 0.04 * (x + 6), toon('rag_' + col, col, nz=0.2), folds=4)
    bucket('sl_drip', (2.6, 1.6, 0), r=0.24, h=0.32, col='#6a6a68', fill='#4a5058')
    layer('fg')
    yf = -4.2
    broken_chair('sl_fch', (edge(-0.82, yf), yf + 0.3, -0.55), rotz=D(25))
    drape('sl_fcur', edge(0.55, yf), edge(1.1, yf), 3.9, 0.0, yf + 0.3, toon('slcurt', '#7a7262', lines=('X', 2.5, 0.2, 0.45), nz=0.2), side_gather=0.6)
    for k, (dz, col) in enumerate(((2.6, '#8a5a3a'), (1.5, '#5a6a7a'), (0.6, '#7a6a4a'))):
        box('sl_fpt%d' % k, (edge(0.72 + 0.05 * k, yf), yf + 0.15, dz), (0.35, 0.02, 0.3), toon('patch_' + col, col))

def sc_road():
    """上班长路·郊外晨雾：车辙土路伸向远方、两侧干石墙+木栅、枯树、灌木篱、远处城镇烟囱剪影；晨雾逆光。"""
    camera((0, -12, 1.7), (0, 40, 2.4), lens=26)
    layer('far')
    skyline('rd_town', -40, 40, 190, 5, 10, '#8a8a96', seed=31, chim=0.9)
    for k in range(5): factory_chimney('rd_fc%d' % k, (-30 + k * 14, 200, 0), h=16 + k % 2 * 6, r=0.9, col='#7a7a86', band='#6a6a76', smoke='#9a9aa4')
    mtn_layers('rd_h', [(120, 6, '#9a9ca8', 3, -200, 200), (80, 4, '#8a8e98', 5, -160, 160)])
    layer('mid')
    ground('rd_g', '#6a6a58', amp=0.4, nx=50, ny=50)
    pts = []
    vs = []; f = []
    for i in range(41):
        y = -14 + i * 4.5; x = 1.5 * math.sin(y * 0.03); w = 2.6
        vs += [V((x - w, y, 0.03)), V((x + w, y, 0.03))]
        if i: f.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    mkobj('rd_path', vs, f, toon('rd_path', '#8a7a64', nz=0.15, nsc=0.6, hthr=1, thr=0.4, lines=('X', 0.7, 0.05, 0.18)), nofs=True, recalc=False)
    ms = toon('drystone', '#7a7670', nz=0.2)
    for s_ in (-1, 1):
        for i in range(36):
            y = -6 + i * 3.2; x = s_ * 5.2 + 1.5 * math.sin(y * 0.03)
            for q in range(3): rock('rd_w%d_%d_%d' % (s_, i, q), (x + random.uniform(-0.2, 0.2), y + q * 1.0, 0.15 * (q % 2)), 0.55, ms, seed=i * 3 + q + (s_ > 0) * 100, rough=0.25, flatten=0.55)
    for k in range(10):
        y = -4 + k * 9
        dead_tree('rd_tr%d' % k, ((-1) ** k * (8 + (k % 3)), y, 0), 5 + (k % 3), seed=k + 60, col='#3a3634')
    for k in range(8):
        cloud('rd_hd%d' % k, ((-1) ** k * 7.5, 6 + k * 7, 0.3), 1.3, toon('hedge', '#4a5444', nz=0.2, nsc=1.2), seed=k + 70, n=6, flat=0.6)
    for k in range(12):
        x = 6.6 + 1.5 * math.sin((k * 3.0) * 0.03); cyl('rd_fp%d' % k, (x, -2 + k * 3, 0), (x, -2 + k * 3, 1.2), 0.07, 0.06, m_wood('#4a3a2c'), seg=6, smooth=False)
    cyl('rd_frl', (6.6, -2, 1.0), (6.6, 31, 1.0), 0.04, 0.04, m_wood('#4a3a2c'), seg=5)
    layer('fg')
    yf = -7
    grass('rd_fg1', (edge(-0.85, yf), yf, -0.6), (1.4, 0.4), 60, 1.2, '#6a6a4a', seed=3)
    grass('rd_fg2', (edge(0.88, yf), yf, -0.6), (1.4, 0.4), 60, 1.3, '#5a5a42', seed=4)
    rock('rd_frk', (edge(0.75, yf), yf + 0.5, -0.8), 0.9, ms, seed=9)

def sc_roadside():
    """街边倒地处（清晨）：近景石板人行道（中央留出倒地位），路缘外横向石子马路（马车道具从此横穿），对街连排店铺+熄灭的煤气灯，晨雾。"""
    camera((0, -8, 2.6), (0, 20, 1.9), lens=24)
    layer('far')
    skyline('sf_sk', -60, 60, 60, 10, 18, '#7a8090', seed=41, chim=0.8)
    layer('mid')
    box('sf_walk', (0, -4, 0.06), (80, 12, 0.2), toon('walk_sf', '#6e6e70', nz=0.08, thr=0.4, hthr=1, brick=dict(ax='XY', scale=1.0, w=1.25, h=1.1, mortar=0.012, var=0.9, mc=0.62)), nofs=True)
    box('sf_curb', (0, 2.1, 0.05), (80, 0.3, 0.22), m_stone('#8a8880', ax='XZ', w=1.4, h=1.0))
    box('sf_gut', (0, 2.45, 0.005), (80, 0.4, 0.02), toon('gutter', '#2a2c32', hthr=1), nofs=True)
    box('sf_road', (0, 5.8, -0.06), (80, 7.0, 0.12), m_cobble('#525460'), nofs=True)
    box('sf_curb2', (0, 9.4, 0.05), (80, 0.3, 0.22), m_stone('#8a8880', ax='XZ', w=1.4, h=1.0))
    box('sf_walk2', (0, 11.0, 0.06), (80, 3.0, 0.2), toon('walk_sf', '#6e6e70', nz=0.08, thr=0.4, hthr=1, brick=dict(ax='XY', scale=1.0, w=1.25, h=1.1, mortar=0.012, var=0.9, mc=0.62)), nofs=True)
    cols = ['#6e3428', '#8a7a68', '#5e3026', '#6a5a50', '#7a4030']
    x = -24; k = 0
    while x < 24:
        w = 6.5 + (k % 3) * 0.7
        townhouse('sfh%d' % k, (x + w / 2, 12.6, 0), w=w, floors=3 + (k % 2), col=cols[k % 5], stucco=(k % 2 == 1), d=6, seed=80 + k, lit=(),
                  shop=('#b8c0c8' if k % 2 == 0 else None), shopc=('#2a3a30', '#3a2a2a', '#2a2e3a')[k % 3], sign=(('BAKERY', 'TAILOR', 'PHARMACY')[k % 3] if k % 2 == 0 else None))
        x += w; k += 1
    for k in range(4): gaslamp('sfgl%d' % k, (-15 + k * 10, 10.4, 0.16), lit=False)
    gaslamp('sfnl', (-6.5, 1.4, 0.16), h=3.8, lit=False)
    for k in range(3): bucket('sf_bk%d' % k, (7.5 + 0.6 * k, 0.8, 0.16), r=0.25, h=0.4, col='#6a6a68')
    lathe('sf_post', (5.5, 1.6, 0.16), [(0.14, 0), (0.12, 0.9), (0.16, 0.95), (0.0, 1.05)], m_iron(), seg=10)
    layer('fg')
    yf = -6.5
    railing_iron('sf_fr', (edge(-1.2, yf), yf, -0.4), (edge(-0.55, yf), yf + 0.2, -0.4), h=1.3)
    for k in range(2): box('sf_fcr%d' % k, (edge(0.95, yf) + 0.3 * k, yf + 0.3 * k, -0.4 + 0.5 * k), (0.6, 0.6, 0.5), toon('crate', '#5a4428', lines=('X', 3, 0.1, 0.5)), rot=0.15 * k)

def sc_parlor():
    """德维尔豪宅客厅：金红锦缎墙纸、白大理石壁炉（燃）+其上镀金大镜、水晶吊灯、两侧金帘高窗、对放红丝绒沙发、油画、棕榈盆栽、大地毯。中央留人。"""
    camera((0, -9.5, 1.6), (0, 10, 2.3), lens=24)
    room('dr', W=8.0, Y1=6.5, H=5.2, paper='#7a1a1e', stripe=0.28, dado='#3a1a12', floor='#4a2818', ceil='#3a2418', cornice='#d8b860')
    layer('far')
    fireplace('dr_fp', (0, 6.3, 0), w=2.6, h=1.6, stone='#ece6da', lit=True)
    j = grp(); wall_mirror('dr_mir', (0, 0, 0), rx=0.95, rz=1.15, frame='#d0a03a', glass='#5a4a46')
    grp_xf(j, Matrix.Translation((0, 6.4, 3.25)))
    for s_ in (-1, 1):
        j = grp(); curtain_window('dr_win%d' % s_, (0, 0, 0), w=1.8, h=3.0, glass='#2a3450', drape_col='#c8902e', gilt='#d8b050')
        grp_xf(j, Matrix.Translation((s_ * 4.6, 6.5, 2.4)))
        portrait('dr_pt%d' % s_, (s_ * 2.4, 6.43, 3.4), w=0.9, h=1.2, bg='#2a2018', coat=('#1a1a22', '#5a1a2a')[s_ > 0])
        lathe('dr_vase%d' % s_, (s_ * 1.0, 6.18, 1.72), [(0.08, 0), (0.15, 0.15), (0.1, 0.35), (0.12, 0.42), (0.0, 0.42)], toon('vase', '#2a3a7a', hthr=0.85), seg=14)
    layer('mid')
    rug('dr_rug', (0, 2.0, 0), 9.0, 6.0, field='#5a1418', border='#c8963a', inner='#1e2a4a')
    for s_ in (-1, 1):
        sofa('dr_sofa%d' % s_, (s_ * 5.2, 2.0, 0), rotz=D(-90 * s_), w=2.6, col='#8a1a22')
        armchair('dr_arm%d' % s_, (s_ * 3.4, 5.0, 0), rotz=D(-30 * s_ + 180 if False else -30 * s_), col='#7a1820')
        side_table('dr_st%d' % s_, (s_ * 6.6, 4.6, 0), r=0.4, h=0.75)
        palm('dr_palm%d' % s_, (s_ * 7.0, 5.6, 0), h=2.2)
        cyl('dr_lamp%d' % s_, (s_ * 6.6, 4.6, 0.75), (s_ * 6.6, 4.6, 1.3), 0.03, 0.03, m_gold(), seg=6)
        lathe('dr_lsh%d' % s_, (s_ * 6.6, 4.6, 1.25), [(0.32, 0), (0.18, 0.35), (0.0, 0.35)], emis('lshade_w', '#f8d8a0', fog=False), seg=16)
    chandelier('dr_ch', (0, 2.5, 4.3), r=1.0, tiers=2)
    grandfather_clock('dr_gclk', (-3.3, 6.0, 0))
    side_table('dr_ct', (0, 3.6, 0), r=0.55, h=0.5, top=None)
    layer('fg')
    yf = -5.8
    md = toon('cdr_#c8902e', '#c8902e', lines=('X', 3.6, 0.2, 0.5), nz=0.1)
    drape('dr_fdl', edge(-1.15, yf), edge(-0.62, yf), 5.0, -0.4, yf, md, side_gather=0.6, folds=8)
    j = grp(); drape('dr_fdr', -0.5, 0.5, 5.0, -0.4, 0, md, side_gather=0.6, folds=8)
    grp_xf(j, Matrix.Translation((edge(0.88, yf), yf, 0)) @ Matrix.Scale(-1, 4, V((1, 0, 0))))

def sc_clinic():
    """诊所：淡灰绿墙、白铁病床（右）、药柜玻璃瓶、医生书桌+台灯+听诊器、折叠屏风、窗（冷白）。"""
    camera((0, -7.4, 1.6), (0, 10, 1.9), lens=24)
    room('cl', W=7.0, Y1=6.0, paper='#8a9a8e', stripe=0.12, dado='#5a6a60', floor='#5a5048', ceil='#6a6e6a', cornice='#d8d8d0',
         floor_m=toon('cl_fl', '#6a6458', nz=0.08, hthr=1, thr=0.4, brick=dict(ax='XY', scale=1.0, w=0.6, h=0.6, mortar=0.008, var=0.88, mc=0.7)))
    layer('far')
    j = grp(); window('cl_win', 1.8, 2.4, '#7a8690', frame='#c8c8be', panes=(2, 4), sill='#d8d8d0', lintel=None, glass_fog=False)
    grp_xf(j, Matrix.Translation((-2.6, 6.0, 2.4)))
    for k, (x, z, w_, h_) in enumerate(((-5.2, 3.4, 1.4, 0.9), (0.2, 3.9, 1.0, 0.5), (4.8, 2.6, 1.2, 1.1))):
        box('cl_peel%d' % k, (x, 5.83, z), (w_, 0.04, h_), m_brick('#6a3a2e', name='slbrk'))
    mw = m_wood('#4a3a2a')
    box('cl_cab', (2.0, 5.6, 1.3), (2.4, 0.6, 2.6), mw)
    for r in range(3):
        box('cl_cgl%d' % r, (2.0, 5.28, 1.2 + r * 0.6), (2.2, 0.02, 0.02), mw)
        for q in range(7):
            lathe('cl_bot%d_%d' % (r, q), (1.1 + q * 0.3, 5.5, 0.95 + r * 0.6), [(0.08, 0), (0.08, 0.22), (0.03, 0.3), (0.03, 0.36), (0.0, 0.36)],
                  toon('bot_' + ('#6a8a5a', '#7a4a2a', '#4a6a8a', '#d8d0c0')[(q + r) % 4], ('#6a8a5a', '#7a4a2a', '#4a6a8a', '#d8d0c0')[(q + r) % 4], hthr=0.8), seg=10)
    box('cl_cabg', (2.0, 5.28, 1.7), (2.3, 0.02, 1.9), emis('clglass', '#c8d8e0', alpha=0.15), nofs=True)
    layer('mid')
    bc = V((4.8, 2.8, 0)); mi = toon('enamel', '#e8e8e4', hthr=0.9)
    for i in (-1, 1):
        for jj in (-1, 1): cyl('cl_bp%d%d' % (i, jj), bc + V((i * 0.5, jj * 1.05, 0)), bc + V((i * 0.5, jj * 1.05, 1.1 if jj > 0 else 0.8)), 0.03, 0.03, mi, seg=6)
    for jj in (-1, 1): cyl('cl_bt%d' % jj, bc + V((-0.5, jj * 1.05, 1.1 if jj > 0 else 0.8)), bc + V((0.5, jj * 1.05, 1.1 if jj > 0 else 0.8)), 0.03, 0.03, mi, seg=6)
    box('cl_bm', bc + V((0, 0, 0.55)), (1.0, 2.0, 0.18), toon('sheet_#f0eee8', '#f0eee8', hthr=0.9), bevel=0.04)
    box('cl_bbl', bc + V((0, -0.3, 0.66)), (1.06, 1.3, 0.06), toon('clbl', '#c8ccd0'), bevel=0.02)
    dc = V((-4.6, 3.0, 0))
    box('cl_desk', dc + V((0, 0, 0.78)), (2.0, 1.0, 0.08), mw)
    for s_ in (-1, 1): box('cl_dped%d' % s_, dc + V((s_ * 0.7, 0, 0.38)), (0.55, 0.9, 0.76), mw)
    lathe('cl_lamp', dc + V((0.5, 0.2, 0.82)), [(0.09, 0), (0.12, 0.05), (0.04, 0.1), (0.04, 0.2), (0.1, 0.24), (0.0, 0.25)], toon('bronze', '#7a6a40', thr=0.45), seg=12)
    lathe('cl_lampg', dc + V((0.5, 0.2, 1.07)), [(0.07, 0), (0.1, 0.12), (0.05, 0.3), (0.0, 0.3)], emis('lampchim', '#ffe0a0', alpha=0.6), seg=12, nofs=True)
    flame('cl_lampf', dc + V((0.5, 0.2, 1.1)), 0.12, 0.04, seed=3, halo_r=1.8, halo_col='#ffb050', tongues=1)
    for k in range(3): box('cl_book%d' % k, dc + V((-0.6, 0.25, 0.86 + 0.06 * k)), (0.45, 0.32, 0.06), toon('book_%d' % k, ('#5a1a1a', '#1a3a2a', '#3a2a1a')[k]), rot=0.1 * k)
    torus('cl_steth', dc + V((-0.1, -0.15, 0.83)), 0.18, 0.012, toon('rubber', '#1a1a1a'), seg=20, rs=4)
    for k in range(3):
        box('cl_scr%d' % k, (2.0 + k * 0.62, 1.6, 0.95), (0.6, 0.05, 1.8), toon('clscr', '#d8d4c4', lines=('Z', 3, 0.06, 0.6)), rot=0.25 if k % 2 else -0.25)
    layer('fg')
    yf = -5.4
    drape('cl_fcur', edge(0.62, yf), edge(1.15, yf), 4.6, -0.4, yf, toon('clcurt', '#e4e2da', lines=('X', 3.2, 0.2, 0.3), nz=0.05), side_gather=0.6, folds=8)
    cyl('cl_frail', (edge(0.4, yf), yf, 4.62), (edge(1.2, yf), yf, 4.62), 0.03, 0.03, toon('steel', '#b8bcc4', hthr=0.7), seg=6)

def sc_office():
    """结尾·现代办公室（夜）：玻璃幕墙外城市灯窗、吸顶长条灯、隔断工位成排、右前大显示器亮着 Excel 表格（人名/赔付 300）。"""
    camera((0, -9, 1.55), (0, 10, 1.9), lens=26)
    layer('far')
    for k in range(9):
        x = -32 + k * 8; h = 14 + (k % 3) * 8
        box('of_bld%d' % k, (x, 40 + (k % 2) * 8, h / 2), (6, 4, h), toon('ofbld', '#1a2236', hthr=1))
        rnd = random.Random(k)
        for r in range(int(h / 1.4)):
            for q in range(4):
                if rnd.random() < 0.45: box('of_bw%d_%d_%d' % (k, r, q), (x - 2.2 + q * 1.45, 37.9 + (k % 2) * 8, 1 + r * 1.4), (0.8, 0.05, 0.6), emis('ofbw', ('#ffd890', '#bfe0ff')[rnd.random() < 0.4], fog=True))
    box('of_gl', (0, 6.5, 2.0), (30, 0.05, 4.0), emis('ofglass', '#2a3a5a', alpha=0.25), nofs=True)
    for k in range(13): box('of_mul%d' % k, (-12 + k * 2, 6.5, 2.0), (0.08, 0.1, 4.0), toon('mul', '#4a5060'))
    box('of_mulh', (0, 6.5, 0.9), (30, 0.1, 0.08), toon('mul', '#4a5060'))
    layer('mid')
    box('of_floor', (0, 0, -0.1), (30, 20, 0.2), toon('carpet', '#4a5060', nz=0.12, nsc=4, hthr=1, brick=dict(ax='XY', scale=1.0, w=0.6, h=0.6, mortar=0.004, var=0.9, mc=0.85)), nofs=True)
    box('of_ceil', (0, 0, 3.6), (30, 20, 0.2), toon('ofceil', '#3a3e48', brick=dict(ax='XY', scale=1.0, w=0.6, h=0.6, mortar=0.01, offset=0.0, var=1.0, mc=0.7)))
    for r in range(4):
        for q in range(-2, 3):
            box('of_lt%d_%d' % (r, q), (q * 3.0, -4 + r * 3, 3.49), (1.2, 0.3, 0.02), emis('oflt', '#f4f8ff'))
    for r in range(3):
        for q in range(-3, 4):
            if r == 0 and abs(q) <= 1: continue
            office_desk('of_d%d_%d' % (r, q), (q * 2.1, 1.0 + r * 1.9, 0), monitor=True, scr=('#bfe0ff', '#d8ecd8', '#cfd8ff')[(r + q) % 3])
    # 右前大显示器：Excel（mid 层，保持清晰）
    mc = V((1.75, -4.2, 0))
    box('of_fdesk', mc + V((0.2, 0.2, 0.74)), (3.0, 1.3, 0.06), toon('odesk', '#d8d4cc', hthr=0.9))
    box('of_fmon', mc + V((0, 0.4, 1.38)), (1.56, 0.06, 0.95), toon('omon', '#1a1c22'))
    spreadsheet('of_xl', mc + V((0, 0.36, 1.38)), w=1.46, h=0.84, hl_row=5)
    cyl('of_fms', mc + V((0, 0.5, 0.77)), mc + V((0, 0.5, 0.92)), 0.04, 0.04, toon('omon', '#1a1c22'), seg=8)
    box('of_fmb', mc + V((0, 0.5, 0.78)), (0.4, 0.25, 0.02), toon('omon', '#1a1c22'))
    box('of_fkb', mc + V((-0.1, -0.1, 0.78)), (0.7, 0.2, 0.02), toon('okb', '#2a2c32'))
    lathe('of_fmug', mc + V((0.85, -0.05, 0.77)), [(0.06, 0), (0.065, 0.16), (0.0, 0.15)], toon('mug', '#e8e4dc'), seg=12)
    halo('of_fglow', mc + V((0, 0.2, 1.38)), 1.6, '#bfe0ff', 0.25, 2.0)
    layer('fg')
    yf = -6.0
    lathe('of_fplant', (edge(-1.0, yf), yf, -0.6), [(0.3, 0), (0.36, 0.7), (0.0, 0.7)], toon('opot', '#e8e4dc'), seg=14)
    palm('of_fpalm', (edge(-1.0, yf), yf, -0.1), h=1.1, leaf='#2a4a3a')
    box('of_fkb2', (edge(0.85, yf), yf + 0.3, -0.35), (0.9, 0.3, 0.05), toon('okb', '#2a2c32'))
    lathe('of_fcup', (edge(0.62, yf), yf + 0.2, -0.33), [(0.09, 0), (0.1, 0.24), (0.0, 0.22)], toon('mug', '#e8e4dc'), seg=12)

def sc_mansion_hall():
    """德维尔豪宅门厅：黑白大理石棋盘地、正中高大双扇门（门楣白鸽纹章、扇形窗透灰天）、右侧大楼梯+栏杆上二层回廊、左侧罗马柱+衣帽架、水晶吊灯；前景罗马柱。"""
    camera((0, -9, 1.6), (0, 10, 2.4), lens=24)
    room('mh', W=7.5, Y1=7.0, H=7.0, paper='#d8cfc0', stripe=0.12, dado='#5a4030', floor='#e8e4dc', ceil='#c8c0b0', cornice='#e8e2d4', dado_h=1.1,
         floor_m=toon('mh_fl0', '#d8d4cc', hthr=1))
    layer('far')
    dc = V((0, 6.95, 0)); mw = m_wood('#3a2014')
    box('mh_dfr', dc + V((0, -0.05, 1.9)), (3.0, 0.2, 3.8), toon('mh_dfr', '#e8e2d4'))
    for s_ in (-1, 1):
        box('mh_door%d' % s_, dc + V((s_ * 0.66, -0.16, 1.75)), (1.28, 0.1, 3.4), mw)
        for k in range(3): box('mh_dp%d%d' % (s_, k), dc + V((s_ * 0.66, -0.23, 0.7 + k * 1.05)), (0.9, 0.04, 0.8), toon('mh_dpn', '#4a2a1a'))
        sphere('mh_knob%d' % s_, dc + V((s_ * 0.12, -0.26, 1.6)), 0.06, m_gold(), sub=1)
    box('mh_fan', dc + V((0, -0.12, 3.95)), (2.6, 0.05, 0.5), emis('mh_sky', '#c8ccd4'))
    for k in range(5): box('mh_fanm%d' % k, dc + V((-1.0 + k * 0.5, -0.16, 3.95)), (0.04, 0.04, 0.5), toon('mh_dfr', '#e8e2d4'))
    box('mh_ped', dc + V((0, -0.2, 4.45)), (3.4, 0.35, 0.3), toon('mh_dfr', '#e8e2d4'))
    j = grp(); dove_crest('mh_crest', (0, 0, 0), 0.5); grp_xf(j, Matrix.Translation(dc + V((0, -0.42, 5.1))))
    for s_ in (-1, 1):
        j = grp(); window('mh_win%d' % s_, 1.0, 2.8, '#b8c0cc', frame='#e8e2d4', panes=(2, 5), sill='#d8d0c0', lintel='#d8d0c0', arch=True, glass_fog=False)
        grp_xf(j, Matrix.Translation((s_ * 3.2, 7.0, 2.2)))
    # 二层回廊
    box('mh_gal', (5.4, 5.9, 4.6), (4.4, 2.2, 0.3), toon('mh_gal', '#e0d8c8'))
    railing('mh_galr', (3.2, 4.85, 4.75), (3.2, 6.9, 4.75), 0.9, m_wood('#3a2014'), n=6, r=0.035)
    layer('mid')
    checker_floor('mh_chk', -8, 8, -10, 7, 1.0, z=0.01)
    # 右侧大楼梯：沿右墙向后上升到回廊
    mst = toon('mh_step', '#e8e2d6', hthr=0.95)
    for k in range(16):
        y = -1.0 + k * 0.38; z = k * 0.3
        box('mh_st%d' % k, (5.6, y, z / 2 + 0.15), (2.4, 0.38, z + 0.3), mst)
        box('mh_stc%d' % k, (5.6, y - 0.17, z + 0.31), (2.4, 0.06, 0.04), toon('mh_carpet', '#7a1a22'))
    box('mh_runner', (5.6, 2.0, 2.3), (1.2, 6.4, 0.02), toon('mh_carpet', '#7a1a22'), rot=0); piv(OBJS[-1]).rotation_euler = (D(38.3), 0, 0)
    railing('mh_strr', (4.3, -1.2, 0.9), (4.3, 4.9, 5.4), 0.9, m_wood('#3a2014'), n=18, r=0.035)
    lathe('mh_newel', (4.3, -1.3, 0), [(0.15, 0), (0.12, 0.2), (0.08, 1.0), (0.14, 1.1), (0.0, 1.25)], m_wood('#3a2014'), seg=10)
    for k in range(2): column('mh_col%d' % k, (-5.0, -1.0 + k * 4.5, 0), h=7.0, r=0.32)
    hat_stand('mh_hats', (-3.3, 4.6, 0))
    box('mh_bench', (-5.6, 5.8, 0.4), (1.6, 0.5, 0.1), mw)
    for s_ in (-1, 1): box('mh_bl%d' % s_, (-5.6 + s_ * 0.7, 5.8, 0.2), (0.08, 0.45, 0.4), mw)
    side_table('mh_tab', (2.6, 5.6, 0), r=0.45, h=0.85)
    lathe('mh_vase', (2.6, 5.6, 0.85), [(0.1, 0), (0.2, 0.25), (0.1, 0.5), (0.14, 0.6), (0.0, 0.6)], toon('vase', '#2a3a7a', hthr=0.85), seg=14)
    chandelier('mh_ch', (0, 1.5, 5.6), r=1.1, tiers=2)
    rug('mh_rug', (0, 2.5, 0), 3.0, 7.0, field='#6a1a20', border='#c8963a', inner='#2a1a3a')
    layer('fg')
    yf = -6.2
    column('mh_fcl', (edge(-0.96, yf), yf, -1.5), h=9.0, r=0.6)
    column('mh_fcr', (edge(0.98, yf), yf, -1.5), h=9.0, r=0.6)

SCENES = dict(tingen_street=sc_tingen_street, newspaper=sc_newspaper, orphanage=sc_orphanage, bedroom=sc_bedroom, villa_bedroom=sc_villa_bedroom,
              backlund_bedroom=sc_backlund_bedroom, mirror=sc_mirror, dreamfog=sc_dreamfog, factory=sc_factory, glaze=sc_glaze, harriet_home=sc_harriet_home,
              road=sc_road, roadside=sc_roadside, parlor=sc_parlor, mansion_hall=sc_mansion_hall, clinic=sc_clinic, office=sc_office)
def build_scene(key):
    random.seed(1); SCENES[key]()

# ======================= 诡秘之主 gm2（622PV 解析 · 无面人篇）新景（由 gm2_scene.py exec 载入；gm1 的 sets/helpers 原样在前） =======================
# 约定同 gm1：相机在 -Y 看 +Y；人物站位 mid 层 y≈0、|x|≤3 留空；相机高 1.5–1.8、lens 24–28。
# 出血：所有景按 2400×1350 渲（SceneLayers 以 1.25× 铺 1920 宽），四周天然余量 12.5%；fg 再 ×1.06。鼓点震动 ±12px/缩放 1.5% 不会露边。

FONTF['cjk'] = 'NotoSansSC-gm2.otf'; FONTF['cjkb'] = 'NotoSansSC-gm2.otf'  # 本篇 CJK 子集（克莱恩·莫雷蒂 等），Noto Sans SC OFL
# 无高光斑：gm2 渲染里 toon 默认不出高光带（hthr=1）；只有显式给 hthr 的（金/铁小件）保留
_toon_gm1 = toon
def toon(*a, **kw):
    if len(a) < 6: kw.setdefault('hthr', 1.0)
    return _toon_gm1(*a, **kw)
# ---------- gm2 helpers ----------
def chain(name, p0, p1, link=0.28, r=0.035, col='#2a2a30', sag=0.0, mat=None):
    """铁链：沿 p0→p1（可下垂）交替正交的椭圆环"""
    p0, p1 = V(p0), V(p1); m = mat or toon('chain_' + col, col, hthr=0.8, nz=0.05)
    L = (p1 - p0).length; n = max(2, int(L / (link * 0.78)))
    pts = [p0.lerp(p1, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    vs = []; f = []
    for i in range(n):
        a, b = pts[i], pts[i + 1]; d = (b - a).normalized(); c = (a + b) / 2
        q = d.to_track_quat('X', 'Z'); M = q.to_matrix() @ Matrix.Rotation(D(90) * (i % 2), 3, 'X')
        seg, rs = 12, 4; base = len(vs)
        for s in range(seg):
            t = 2 * math.pi * s / seg
            for k in range(rs):
                u = 2 * math.pi * k / rs
                R = (link * 0.5 + r * math.cos(u)); Rz = (link * 0.26 + r * math.cos(u))
                vs.append(c + M @ V((R * math.cos(t), r * math.sin(u), Rz * math.sin(t))))
        for s in range(seg):
            for k in range(rs):
                a_ = base + s * rs + k; b_ = base + s * rs + (k + 1) % rs; c_ = base + ((s + 1) % seg) * rs + (k + 1) % rs; d_ = base + ((s + 1) % seg) * rs + k
                f.append((a_, b_, c_, d_))
    return mkobj(name, vs, f, m, smooth=True, recalc=False)

def gear(name, c, R, teeth=16, th=0.25, mat=None, col='#b87a3a', hole=0.25, spokes=5, rot=0.0, tooth_h=None, face=(0, -1, 0), hub_col=None):
    """齿轮（立面朝 -Y）：齿廓挤出 + 轮毂 + 轮辐窗（深色盘模拟镂空）"""
    m = mat or toon('gear_' + col, col, thr=0.42, hthr=0.84, nz=0.06)
    th_ = tooth_h or R * 0.12; n = teeth * 4; out = []
    for i in range(n):
        a = 2 * math.pi * i / n + rot; ph = i % 4
        rr = R + (th_ if ph in (1, 2) else 0)
        out.append((rr * math.cos(a), rr * math.sin(a)))
    vs = [V((x, -th / 2, z)) for x, z in out] + [V((x, th / 2, z)) for x, z in out] + [V((0, -th / 2, 0)), V((0, th / 2, 0))]
    cf, cb = 2 * n, 2 * n + 1; f = []
    for i in range(n):
        j = (i + 1) % n
        f.append((cf, j, i)); f.append((cb, n + i, n + j)); f.append((i, j, n + j, n + i))
    ob = mkobj(name, vs, f, m, recalc=True)
    M = V(face).to_track_quat('-Y', 'Z').to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation(V(c)) @ M
    hm = toon('gearh_' + (hub_col or col), cmix(hub_col or col, '#000000', 0.15), thr=0.42, hthr=0.84)
    cyl(name + '_hub', V(c) + M.to_3x3() @ V((0, -th * 0.9, 0)), V(c) + M.to_3x3() @ V((0, th * 0.9, 0)), R * hole, R * hole, hm, seg=20)
    cyl(name + '_ax', V(c) + M.to_3x3() @ V((0, -th * 1.2, 0)), V(c) + M.to_3x3() @ V((0, th, 0)), R * hole * 0.35, R * hole * 0.35, toon('gearax', '#2a2624', hthr=0.8), seg=12)
    torus(name + '_rim', V(c) + M.to_3x3() @ V((0, -th * 0.52, 0)), R * 0.8, R * 0.05, hm, seg=48, rs=4, rot=V(face).to_track_quat('-Y', 'Z').to_euler() if face != (0, -1, 0) else (D(90), 0, 0))
    if spokes:
        dk = emis('gearwin', cmix(SP['amb'], '#000000', 0.35), fog=True)
        for k in range(spokes):
            a = 2 * math.pi * (k + 0.5) / spokes + rot; rm = R * (0.52 + hole * 0.5)
            p = V(c) + M.to_3x3() @ V((rm * math.cos(a), -th * 0.51, rm * math.sin(a)))
            disc('%s_win%d' % (name, k), p, R * (0.75 - hole) * 0.5, dk, seg=20, rot=V(face).to_track_quat('-Y', 'Z').to_euler() if face != (0, -1, 0) else (D(90), 0, 0), nofs=True)
    return ob

def headstone(name, c, w=0.7, h=1.0, col='#8a8c90', rotz=0.0, text=None, tilt=0.0, kind='round'):
    i0 = grp(); m = toon('hs_' + col, col, nz=0.15, nsc=1.5, hthr=1, thr=0.42)
    if kind == 'cross':
        box(name + '_v', (0, 0, h / 2), (0.16, 0.14, h), m); box(name + '_h', (0, 0, h * 0.72), (w * 0.8, 0.14, 0.16), m)
        box(name + '_b', (0, 0, 0.08), (w * 0.6, 0.4, 0.16), m)
    else:
        box(name + '_s', (0, 0, (h - w / 2) / 2), (w, 0.16, h - w / 2), m)
        cyl(name + '_t', (0, -0.08, h - w / 2), (0, 0.08, h - w / 2), w / 2, w / 2, m, seg=20, smooth=False)
        box(name + '_b', (0, 0, 0.06), (w + 0.2, 0.36, 0.12), m)
        if text: glyph(name + '_tx', text, (0, -0.09, h * 0.5), w * 0.13, toon('hstx', cmix(col, '#000000', 0.55), glow=False), font='serif')
    grp_xf(i0, M_at(c, rotz) @ Matrix.Rotation(tilt, 4, 'Y'))

def angel_statue(name, c, s=1.0, col='#a8a8a6'):
    c = V(c); m = toon('ang_' + col, col, nz=0.1, hthr=1, thr=0.42)
    box(name + '_ped', c + V((0, 0, 0.6 * s)), (0.9 * s, 0.9 * s, 1.2 * s), m_stone(col, ax='XZ', w=0.9, h=0.4))
    lathe(name + '_robe', c + V((0, 0, 1.2 * s)), [(0.38 * s, 0), (0.3 * s, 0.6 * s), (0.2 * s, 1.1 * s), (0.16 * s, 1.35 * s), (0.0, 1.4 * s)], m, seg=16)
    sphere(name + '_head', c + V((0, 0, 2.75 * s)), 0.17 * s, m, sub=2)
    for sd in (-1, 1):
        pts = [c + V((sd * (0.12 + 0.12 * t) * s, 0.16 * s, (2.45 + 0.5 * math.sin(math.pi * t * 0.9) - 0.9 * t * t) * s)) for t in [i / 8 for i in range(9)]]
        ribbon('%s_wing%d' % (name, sd), pts, 0.55 * s, m, taper=True)
    sphere(name + '_hands', c + V((0, -0.2 * s, 2.3 * s)), 0.1 * s, m, sc=(1, 0.8, 1.4), sub=1)

def locomotive(name, c, s=1.0, body='#1e2228', trim='#9a2a22', brass='#c8a050'):
    """蒸汽机车（车头朝 -Y 对着相机，局部原点=车头缓冲梁中心地面）"""
    i0 = grp(); mb = toon('loco_' + body, body, hthr=0.82, nz=0.05); mr = toon('locor_' + trim, trim, hthr=0.9); mg = m_gold(brass); mi = m_iron()
    box(name + '_frame', (0, 6, 1.0), (2.4, 12, 0.5), mb)
    box(name + '_beam', (0, -0.2, 1.05), (2.9, 0.3, 0.6), mr)
    for sd in (-1, 1):
        cyl('%s_buf%d' % (name, sd), (sd * 1.0, -0.35, 1.05), (sd * 1.0, -0.85, 1.05), 0.12, 0.12, mi, seg=10)
        disc('%s_bufp%d' % (name, sd), (sd * 1.0, -0.86, 1.05), 0.22, mi, seg=16, rot=(D(90), 0, 0))
    cyl(name + '_boiler', (0, 0.3, 2.35), (0, 8, 2.35), 1.15, 1.15, mb, seg=28)
    cyl(name + '_smoke', (0, -0.05, 2.35), (0, 0.4, 2.35), 1.22, 1.22, mb, seg=28)
    disc(name + '_door', (0, -0.07, 2.35), 1.0, toon('locod', '#2a2e36', hthr=0.8), seg=28, rot=(D(90), 0, 0))
    for k in range(4): torus('%s_band%d' % (name, k), (0, 1.8 + k * 1.7, 2.35), 1.17, 0.035, mg, seg=36, rs=4, rot=(D(90), 0, 0))
    lathe(name + '_chim', (0, 0.6, 3.4), [(0.32, 0), (0.28, 0.5), (0.3, 1.2), (0.42, 1.35), (0.42, 1.45), (0.0, 1.45)], mb, seg=18)
    lathe(name + '_dome', (0, 3.8, 3.4), [(0.45, 0), (0.42, 0.25), (0.2, 0.55), (0.0, 0.6)], mg, seg=18)
    lathe(name + '_whis', (0.3, 6.2, 3.45), [(0.06, 0), (0.06, 0.35), (0.1, 0.45), (0.0, 0.5)], mg, seg=10)
    box(name + '_cab', (0, 9.2, 2.9), (2.6, 2.6, 2.6), mr)
    box(name + '_cabr', (0, 9.2, 4.28), (2.9, 2.9, 0.18), mb)
    for sd in (-1, 1):
        j = grp(); window('%s_cw%d' % (name, sd), 0.6, 0.7, '#ffd890', frame=brass, panes=(1, 1), sill=None, lintel=None, glass_fog=True)
        grp_xf(j, Matrix.Translation((sd * 0.75, 7.88, 3.4)))
    lathe(name + '_lamp', (0.0, -0.1, 3.55), [(0.18, 0), (0.2, 0.3), (0.12, 0.42), (0.0, 0.44)], mb, seg=12)
    disc(name + '_lampg', (0, -0.29, 3.7), 0.13, emis('locolamp', '#fff0c0'), seg=16, rot=(D(90), 0, 0))
    halo(name + '_lh', (0, -0.6, 3.7), 1.4, '#ffe0a0', 0.4, 2.2)
    for sd in (-1, 1):
        for k, y in enumerate((1.2, 3.6, 6.0, 8.4)):
            r = 0.55 if k == 0 else 0.95
            cyl('%s_wh%d_%d' % (name, sd, k), (sd * 1.15, y, r), (sd * 1.3, y, r), r, r, toon('locowh', '#7a1e1a', hthr=0.9), seg=24)
            torus('%s_tyre%d_%d' % (name, sd, k), (sd * 1.32, y, r), r, 0.05, mi, seg=28, rs=4, rot=(0, D(90), 0))
            disc('%s_hub%d_%d' % (name, sd, k), (sd * 1.33, y, r), r * 0.2, mg, seg=12, rot=(0, D(90), 0))
        cyl('%s_rod%d' % (name, sd), (sd * 1.4, 3.6, 0.95), (sd * 1.4, 8.4, 0.95), 0.06, 0.06, mi, seg=6)
        cyl('%s_cyl%d' % (name, sd), (sd * 1.35, 0.2, 1.0), (sd * 1.35, 1.8, 1.0), 0.32, 0.32, mb, seg=16)
        box('%s_run%d' % (name, sd), (sd * 1.4, 4.5, 1.55), (0.5, 7.5, 0.06), mb)
    box(name + '_tender', (0, 12.2, 1.9), (2.6, 3.4, 2.2), mb)
    sphere(name + '_coal', (0, 12.2, 3.0), 1.1, toon('coal', '#141416', nz=0.3, nsc=4, hthr=1), sc=(1.1, 1.4, 0.35), sub=2, disp=0.2, seed=4)
    grp_xf(i0, M_at(c, 0, s))

def carriage_car(name, c, L=12, col='#4a1a1a', trim='#c8a050', lit=True):
    i0 = grp(); m = toon('car_' + col, col, hthr=0.95, lines=('Y', 1.2, 0.04, 0.5)); mi = m_iron()
    box(name + '_body', (0, L / 2, 2.3), (2.7, L, 2.4), m)
    sphere(name + '_roof', (0, L / 2, 3.5), 1.0, toon('carr', '#2a2a2e', hthr=1), sc=(1.45, L / 2, 0.35), sub=3)
    box(name + '_base', (0, L / 2, 0.95), (2.4, L - 0.6, 0.3), mi)
    for k in range(int(L / 1.6)):
        for sd in (-1, 1):
            y = 0.9 + k * 1.6
            box('%s_w%d_%d' % (name, k, sd), (sd * 1.36, y, 2.6), (0.04, 0.85, 0.75), emis('carw_%d' % lit, '#ffd890' if lit else '#5a6070', fog=True))
    for sd in (-1, 1):
        for y in (1.4, L - 1.4):
            cyl('%s_wh%.0f%d' % (name, y, sd), (sd * 1.1, y, 0.5), (sd * 1.25, y, 0.5), 0.5, 0.5, toon('carwh', '#2a2624'), seg=18)
    box(name + '_trim', (0, L / 2, 1.2), (2.74, L, 0.08), toon('cart_' + trim, trim))
    grp_xf(i0, M_at(c))

def vault(name, x0, x1, y0, y1, zspring, mat, n=18):
    """半圆筒拱顶（沿 y），内表面朝下"""
    R = (x1 - x0) / 2; cx = (x0 + x1) / 2; vs = []; f = []
    for j in range(2):
        y = (y0, y1)[j]
        for i in range(n + 1):
            a = math.pi * i / n; vs.append(V((cx + R * math.cos(a), y, zspring + R * math.sin(a))))
    for i in range(n): f.append((i, i + 1, n + 2 + i, n + 1 + i))
    return mkobj(name, vs, f, mat, smooth=False, recalc=False)

def poster(name, c, w, h, bg, lines, ink='#1a1612', rotz=0.0, font='serif'):
    i0 = grp()
    box(name, (0, 0, 0), (w, 0.01, h), toon('post_' + bg, bg, hthr=1, nz=0.15, nsc=3))
    for k, (txt, sz, dz) in enumerate(lines): glyph('%s_t%d' % (name, k), txt, (0, -0.012, dz), sz, toon('postink_' + ink, ink, glow=False), font=font)
    grp_xf(i0, M_at(c, rotz))

def straw_scatter(name, c, area, n, col='#c8b070', seed=0, L=0.5):
    """散落秸秆：细长扁条（单网格）"""
    rnd = random.Random(seed); vs = []; f = []
    for k in range(n):
        p = V(c) + V((rnd.uniform(-area[0], area[0]), rnd.uniform(-area[1], area[1]), 0.02))
        a = rnd.uniform(0, math.pi); l = L * rnd.uniform(0.4, 1.2); w = 0.025
        d = V((math.cos(a), math.sin(a), 0)) * l / 2; nrm = V((-math.sin(a), math.cos(a), 0)) * w
        b = len(vs); vs += [p - d - nrm, p + d - nrm, p + d + nrm, p - d + nrm]; f.append((b, b + 1, b + 2, b + 3))
    return mkobj(name, vs, f, toon('strw_' + col, col, nz=0.2, nsc=4, hthr=1, thr=0.38), recalc=False)

def puddle(name, c, rx, ry, col='#3a3a2c', hi='#7a7a62', seed=0):
    """污水塘：不规则平盘（噪声边） + 浮油/反光细条"""
    c = V(c); n = 40; vs = [c + V((0, 0, 0.015))]; rnd = random.Random(seed)
    for i in range(n):
        a = 2 * math.pi * i / n; k = 1 + 0.22 * noise.noise(V((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, 0.3)))
        vs.append(c + V((rx * k * math.cos(a), ry * k * math.sin(a), 0.015)))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    mkobj(name, vs, f, emis('pud_' + col, col, fog=True), nofs=False, recalc=False)
    for k in range(5):
        y = c.y + rnd.uniform(-0.5, 0.5) * ry; x = c.x + rnd.uniform(-0.5, 0.4) * rx; w = rx * rnd.uniform(0.15, 0.4)
        box('%s_gl%d' % (name, k), (x, y, 0.02), (w, 0.03, 0.005), emis('pudhi_' + hi, hi, fog=True), nofs=True)
    for k in range(4): rock('%s_st%d' % (name, k), c + V((rnd.uniform(-1, 1) * rx * 1.05, rnd.uniform(-1, 1) * ry * 1.05, -0.05)), 0.12, toon('pudst', '#4a463c', hthr=1), seed=k + seed)

def crate(name, c, s=0.6, rot=0.0, col='#5a4428'):
    return box(name, (c[0], c[1], c[2] + s / 2), (s, s, s), toon('crate_' + col, col, lines=('X', 3 / s * 0.6, 0.1, 0.5), hthr=1), rot=rot)


def checker_flat(name, x0, x1, y0, y1, size, c1='#e8e4dc', c2='#1e1c20', z=0.0):
    """棋盘大理石地（无高光带，纯平涂两色）"""
    nx, ny = int((x1 - x0) / size), int((y1 - y0) / size)
    for par, col in ((0, c1), (1, c2)):
        vs = []; f = []
        for j in range(ny):
            for i in range(nx):
                if (i + j) % 2 != par: continue
                xa, ya = x0 + i * size, y0 + j * size; b = len(vs)
                vs += [V((xa, ya, z)), V((xa + size, ya, z)), V((xa + size, ya + size, z)), V((xa, ya + size, z))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('%s_%d' % (name, par), vs, f, toon('marbf_' + col, col, nz=0.04, nsc=1.5, hthr=1, thr=0.4), nofs=True, recalc=False)

def city_block(name, x, y, z0, w, d, h, col, roof, seed=0, lit=0.12, litc='#e8c078', dark='#3a3a38', mansard_=False):
    """远景连排楼（轻量）：楼身 + 坡顶 + 烟囱 + 窗格（合并为两块网格），立面朝 -Y"""
    rnd = random.Random(seed); i0 = grp()
    box(name + '_b', (0, d / 2, h / 2), (w, d, h), toon('cb_' + col, col, nz=0.1, nsc=0.3, hthr=1, thr=0.4, lines=('Z', 1.0 / 3.0, 0.04, 0.5)))
    mr = toon('cbr_' + roof, roof, lines=('X', 3.5, 0.12, 0.45), nz=0.08, hthr=1)
    if mansard_: mansard(name + '_r', w, d, h + 0.1, 2.0, mr)
    else: gable_roof(name + '_r', w, d, h + 0.1, 2.0, mr)
    for k in range(2):
        cx = (-w / 2 + 0.7) if k == 0 else (w / 2 - 0.7); ch = 1.4 + rnd.uniform(0, 1.0)
        box('%s_c%d' % (name, k), (cx, d * 0.5, h + 1.1 + ch / 2), (0.9, 0.6, ch), toon('cbc_' + col, cmix(col, '#2a1a14', 0.25), hthr=1))
        for q in range(rnd.choice((2, 3))): cyl('%s_cp%d_%d' % (name, k, q), (cx - 0.3 + q * 0.3, d * 0.5, h + 1.1 + ch), (cx - 0.3 + q * 0.3, d * 0.5, h + 1.5 + ch), 0.09, 0.08, toon('chpot', '#8a5a3a', hthr=1), seg=6, smooth=False)
    nf = max(2, int(h / 3.0)); nc = max(2, int(w / 2.0)); L = ([], [])
    for f_ in range(nf):
        for i in range(nc):
            xx = -w / 2 + w * (i + 0.5) / nc; zz = f_ * h / nf + h / nf * 0.55
            L[0 if rnd.random() < lit else 1].append((xx, zz))
    for li, pts in enumerate(L):
        if not pts: continue
        vs = []; f = []
        for (xx, zz) in pts:
            b = len(vs); vs += [V((xx - 0.45, -0.03, zz - 0.65)), V((xx + 0.45, -0.03, zz - 0.65)), V((xx + 0.45, -0.03, zz + 0.65)), V((xx - 0.45, -0.03, zz + 0.65))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('%s_w%d' % (name, li), vs, f, emis('cbw_' + (litc if li == 0 else dark), litc if li == 0 else dark, fog=True), nofs=True, recalc=False)
    grp_xf(i0, Matrix.Translation((x, y, z0)))

def marionette(name, c, s=1.0, col='#8a6a4a', cloth='#5a1a1e', tilt=0.0, top=None):
    """悬挂木偶（关节木偶 + 提线），局部原点=头顶"""
    i0 = grp(); mw = toon('mar_' + col, col, hthr=1, thr=0.42); mc = toon('marc_' + cloth, cloth, hthr=1)
    sphere(name + '_h', (0, 0, -0.12 * s), 0.12 * s, mw, sub=2)
    box(name + '_t', (0, 0, -0.45 * s), (0.26 * s, 0.14 * s, 0.38 * s), mc, bevel=0.02 * s)
    for sd in (-1, 1):
        cyl('%s_a%d' % (name, sd), (sd * 0.16 * s, 0, -0.3 * s), (sd * 0.22 * s, 0, -0.62 * s), 0.035 * s, 0.03 * s, mw, seg=6)
        cyl('%s_l%d' % (name, sd), (sd * 0.07 * s, 0, -0.64 * s), (sd * 0.09 * s, 0, -1.05 * s), 0.04 * s, 0.035 * s, mw, seg=6)
        sphere('%s_j%d' % (name, sd), (sd * 0.22 * s, 0, -0.63 * s), 0.035 * s, mw, sub=1)
    for (px, pz) in ((0, 0), (-0.22, -0.62), (0.22, -0.62)):
        cyl('%s_s%.2f' % (name, px), (px * s, 0, pz * s), (px * s * 0.4, 0, (top or 3.0) * s), 0.004, 0.004, emis('mar_str', '#d8d0c0', alpha=0.7), seg=4, smooth=False, nofs=True)
    grp_xf(i0, Matrix.Translation(V(c)) @ Matrix.Rotation(tilt, 4, 'Y'))

# ======================= 场景 =======================
def sc_slum_street():
    """贝克兰德东区贫民窟街（大雾霾）：熏黑砖楼两侧逼仄、晾衣绳破布横跨、泥泞石子路中央污水塘、满地秸秆、破推车/木箱/烂桶，远处工厂烟囱林立吐黄烟。左侧门阶留给坐街边的穷人。"""
    camera((0, -11, 1.6), (0, 30, 2.5), lens=25)
    layer('far')
    skyline('bs_sk', -70, 70, 90, 8, 16, '#6a5e48', seed=21, chim=0.9)
    skyline('bs_sk2', -80, 80, 130, 10, 22, '#7a6c52', seed=22, chim=0.9)
    for k in range(6): factory_chimney('bs_fc%d' % k, (-30 + k * 12 + (k % 2) * 3, 110 + (k % 3) * 12, 0), h=24 + (k % 3) * 5, r=1.1, col='#4a3a30', smoke='#8a7a5a', band='#2a2420')
    layer('mid')
    box('bs_road', (0, 40, -0.06), (6.0, 120, 0.12), m_cobble('#4a463c', w=0.36, h=0.24), nofs=True)
    box('bs_mud', (0, 6, -0.005), (5.4, 40, 0.02), toon('mud_bs', '#5a5040', nz=0.35, nsc=0.6, hthr=1, thr=0.4, patch=('#7a6a50', 0.25, 0.6)), nofs=True)
    for s_ in (-1, 1):
        box('bs_walk%d' % s_, (s_ * 4.8, 40, 0.05), (3.6, 120, 0.18), toon('bswalk', '#5e5a50', nz=0.12, thr=0.4, hthr=1, brick=dict(ax='YX', scale=1.0, w=1.1, h=0.9, mortar=0.012, var=0.86, mc=0.6)), nofs=True)
    cols = ['#4a3428', '#5a4636', '#3e3028', '#56483c', '#4c3a2e']
    k = 0
    for s_ in (-1, 1):
        y = -8 + (1.8 if s_ > 0 else 0)
        while y < 80:
            w = 5.4 + (k % 3) * 0.8
            townhouse('bsh%d' % k, (s_ * 6.6, y + w / 2, 0), w=w, floors=3 + (k % 2), fh=2.8, col=cols[k % 5], trim='#8a8270', roof='#2e2c2a', rotz=D(-90 * s_), d=5,
                      lit=(0.12,), dark='#2a2a28', litc='#d8a860', seed=k * 5 + 1, stucco=(k % 3 == 2), chimneys=2, shopc=('#2a2620', '#30281e')[k % 2])
            y += w; k += 1
    # 晾衣绳 + 破布
    for q, (y, z) in enumerate(((6, 5.6), (14, 6.2), (24, 5.9), (36, 6.4))):
        cyl('bs_line%d' % q, (-5.4, y, z), (5.4, y + 0.6, z + 0.2), 0.012, 0.012, toon('rope', '#6a5a44'), seg=4, smooth=False)
        rnd = random.Random(q + 9)
        for p in range(4):
            x = -4 + p * 2.4 + rnd.uniform(-0.4, 0.4); col = rnd.choice(('#7a6a58', '#5a5a4e', '#8a7a60', '#6a5a50', '#4e5a5e'))
            drape('bs_rag%d_%d' % (q, p), x - 0.35, x + 0.35, z - 0.02 + 0.02 * x, z - 0.9 - rnd.uniform(0, 0.5), y + 0.3 + 0.03 * x, toon('rag_' + col, col, nz=0.3, nsc=2, hthr=1), folds=4)
    # 污水塘（右前）、秸秆
    puddle('bs_pud', (1.8, 1.4, 0), 1.7, 0.9, col='#34342a', hi='#8a8468', seed=3)
    puddle('bs_pud2', (-1.2, 9.0, 0), 1.2, 0.6, col='#38382e', hi='#7a7660', seed=7)
    straw_scatter('bs_straw', (0, 4, 0), (3.2, 6), 140, seed=5)
    straw_scatter('bs_straw2', (0, 18, 0), (3.0, 8), 90, seed=6, L=0.6)
    for k, (x, y) in enumerate(((-3.6, 3.0), (3.7, 6.5), (-3.4, 12.0))):
        grass('bs_sb%d' % k, (x, y, 0.1), (0.5, 0.3), 46, 0.6, '#b8a068', seed=40 + k, lean=0.6)
    # 门阶（左：坐街边位，x≈-3.4 y≈0.6）+ 破桶木箱
    for k in range(2): box('bs_step%d' % k, (-5.85 - 0.25 * k, 0.6, 0.2 + 0.24 * k), (1.4 - 0.5 * k, 1.8, 0.24), m_stone('#6a665c', ax='YZ', w=0.8, h=0.24))
    wagon('bs_cart', (4.0, 10.0, 0), rot=D(70), cargo='#8a7a5a', wood='#4a3a2a', wreck=True, scale=0.8)
    barrel('bs_brl', (3.9, 3.2, 0.14), r=0.34, h=0.8, col='#4a3a2a')
    bucket('bs_bkt', (3.3, 2.4, 0.14), r=0.22, h=0.3, col='#5a5a56', handle=False)
    OBJS[-1].rotation_euler = (D(80), 0, D(20))
    for k in range(3): crate('bs_cr%d' % k, (-4.0 + 0.5 * k, 5.5 + 0.8 * k, 0.14 + (0.55 if k == 2 else 0)), 0.55, rot=0.2 * k, col='#4e3c28')
    for k in range(3): gaslamp('bs_gl%d' % k, ((-1) ** k * 3.2, 14 + k * 14, 0.14), lit=False)
    layer('fg')
    yf = -6.0
    for k in range(3): crate('bs_fcr%d' % k, (edge(0.82, yf) + 0.4 * k, yf + 0.3 * k, -0.6 + (0.62 if k == 2 else 0)), 0.65, rot=0.15 * k)
    drape('bs_frag', edge(-1.15, yf), edge(-0.7, yf), 4.2, 0.6, yf, toon('rag_f', '#6a5e4c', nz=0.3, nsc=2, hthr=1, lines=('X', 2.4, 0.15, 0.4)), side_gather=0.5, folds=6)
    sphere('bs_fsack', (edge(0.62, yf), yf - 0.2, -0.55), 0.5, toon('sack', '#8a7a5a', nz=0.3, nsc=3, hthr=1, lines=('Z', 6, 0.08, 0.6)), sc=(1.3, 0.9, 0.7), sub=2, disp=0.2, seed=8)
    grass('bs_fstr', (edge(0.0, yf), yf, -0.75), (1.4, 0.3), 70, 0.5, '#c0a868', seed=77, lean=1.0)
    straw_scatter('bs_fstr2', (edge(0.1, yf), yf + 0.3, -0.75), (2.0, 0.6), 50, seed=78)

def sc_backlund_city():
    """贝克兰德大都会远景（500 万人口）：高处俯瞰连绵屋顶与烟囱帽，远处烟囱林立吐黄烟、钟塔与皇宫圆顶剪影，昏日在雾霾里。前景屋脊 + 烟囱管（人物可立于前景屋脊后侧看城）。"""
    camera((0, -10, 13.5), (0, 90, 9.0), lens=26)
    layer('far')
    skyline('bc_s1', -160, 160, 260, 10, 24, '#7e7058', seed=31, chim=0.95)
    skyline('bc_s2', -200, 200, 340, 14, 30, '#8a7c62', seed=32, chim=0.9)
    for k in range(16):
        x = -110 + k * 14 + (k % 3) * 4; y = 180 + (k % 4) * 30
        factory_chimney('bc_fc%d' % k, (x, y, 0), h=30 + (k % 5) * 6, r=1.6, col='#4a3a30', smoke='#9a8a66', band='#2a2420')
    c = V((-30, 230, 0)); mt = toon('bc_tw', '#5a5242', hthr=1)
    box('bc_clk', c + V((0, 0, 30)), (8, 8, 60), mt); lathe('bc_clksp', c + V((0, 0, 60)), [(5.5, 0), (0.0, 18)], mt, seg=4, smooth=False, rot=D(45))
    disc('bc_clkf', c + V((0, -4.1, 50)), 3.0, emis('bc_clkface', '#d8c898', fog=True), seg=28, rot=(D(90), 0, 0))
    d = V((40, 270, 0))
    box('bc_cath', d + V((0, 0, 14)), (34, 20, 28), mt)
    lathe('bc_dome', d + V((0, 0, 28)), [(11, 0), (11, 4), (10, 9), (7, 14), (3, 17), (1.2, 18), (1.2, 22), (0, 23)], mt, seg=24)
    for k in range(2): lathe('bc_twr%d' % k, d + V((-14 + 28 * k, -6, 28)), [(3, 0), (3, 10), (0, 18)], mt, seg=8)
    layer('mid')
    box('bc_ground', (0, 120, -4.0), (500, 280, 0.2), toon('bc_gnd', '#3a362e', hthr=1), nofs=True)
    rows = [(22, 0.0), (34, 3.5), (48, -2.0), (64, 2.5), (82, -1.0), (102, 1.5)]
    k = 0
    for r, (y, off) in enumerate(rows):
        x = -64 - r * 6 + off
        while x < 64 + r * 6:
            w = 6 + (k % 3) * 1.2; h = 9 + (k % 2) * 3
            city_block('bct%d' % k, x + w / 2, y + (k % 2) * 1.5, -1 - r * 0.8, w, 7, h, ('#5e4030', '#6a5a48', '#4e3a2e', '#7a6a56')[k % 4], ('#3a3a3e', '#4a4440', '#34383e')[k % 3], seed=k + 300, mansard_=(k % 5 == 2))
            x += w + 0.2; k += 1
    for k in range(5): factory_chimney('bc_mfc%d' % k, (-40 + k * 20 + (k % 2) * 6, 60 + (k % 3) * 14, -2), h=22 + (k % 3) * 4, r=1.1, col='#4e3a30', smoke='#7a6c54', band='#2a2420')
    layer('fg')
    yf = -5.5
    box('bc_ridge', (0, yf + 1.2, 11.45), (40, 2.0, 0.5), toon('bc_roof_fg', '#3a3a3e', lines=('X', 3.5, 0.12, 0.45), hthr=1))
    railing_iron('bc_rail', (edge(-1.2, yf + 1), yf + 0.8, 11.7), (edge(-0.55, yf + 1), yf + 0.8, 11.7), h=0.6)
    chimney('bc_fch', (edge(0.92, yf), yf + 1.0, 11.6), h=1.6, w=0.8, col='#5a3a2c', pots=3)

def sc_station():
    """廷根蒸汽火车站台（开往首都贝克兰德）：铸铁柱 + 拱形玻璃穹顶棚、右侧轨道上冒蒸汽的机车车头与后续车厢、站台长椅/行李箱/站牌 TINGEN、煤气灯、远端出口雾。站台中央留人。"""
    camera((0, -10, 1.7), (0.6, 30, 3.0), lens=24)
    layer('far')
    box('tp_endwall', (0, 70, 9), (40, 0.5, 18), toon('tp_endw', '#6a6660', hthr=1, brick=dict(ax='XZ', scale=1.0, w=0.44, h=0.15, mortar=0.012, var=0.9, mc=0.72)))
    box('tp_open', (0.5, 69.6, 4.5), (17, 0.2, 9), emis('tp_opening', '#c4c0b2', fog=True))
    for k in range(4): factory_chimney('tp_fc%d' % k, (-14 + k * 10, 110, 0), h=14 + k * 3, r=0.8, col='#8a8478', smoke='#a8a49a', band='#7a766e')
    skyline('tp_sk', -40, 40, 100, 6, 14, '#9a968a', seed=51, chim=0.8)
    layer('mid')
    box('tp_plat', (-5.5, 25, -0.15), (13, 80, 0.3), toon('tp_platf', '#7a7670', nz=0.08, thr=0.4, hthr=1, brick=dict(ax='YX', scale=1.0, w=1.2, h=1.2, mortar=0.01, var=0.9, mc=0.6)), nofs=True)
    box('tp_edge', (1.15, 25, -0.04), (0.35, 80, 0.12), toon('tp_edgec', '#c8b860', hthr=1))
    box('tp_pwall', (1.3, 25, -0.65), (0.1, 80, 1.1), m_stone('#6a665e', ax='YZ', w=1.0, h=0.4))
    box('tp_bed', (5.5, 25, -1.2), (9, 80, 0.2), toon('tp_ballast', '#4a4642', nz=0.3, nsc=3, hthr=1), nofs=True)
    for sd in (-1, 1): box('tp_rail%d' % sd, (4.6 + sd * 0.75, 25, -1.0), (0.08, 80, 0.14), toon('rail', '#5a5a5e', hthr=0.8))
    for k in range(60): box('tp_sl%d' % k, (4.6, -5 + k * 1.2, -1.08), (2.4, 0.25, 0.1), toon('sleeper', '#3a2e24', hthr=1))
    locomotive('tp_loco', (4.6, 6.0, -1.1), s=1.0)
    for k in range(3): carriage_car('tp_car%d' % k, (4.6, 20.5 + k * 12.6, -1.1), L=12, col=('#4a1a1a', '#1e2a3a', '#4a1a1a')[k])
    ms = toon('steam', '#dcdad4', shade='#b4b2ae', nz=0.12, nsc=0.6, hthr=1, thr=0.3)
    for k, (x, y, z, s) in enumerate(((4.6, 6.6, 4.4, 0.8), (4.4, 7.4, 5.3, 1.1), (3.8, 8.6, 6.0, 1.4), (6.4, 5.4, -0.4, 0.8), (2.9, 5.6, -0.5, 0.7), (6.8, 8.5, -0.3, 0.9))):
        cloud('tp_st%d' % k, (x, y, z), s, ms, seed=k + 500, n=6, flat=0.7)
    mi = m_iron()
    for k in range(9):
        y = -2 + k * 7
        for x in (-8.5, 0.2):
            cyl('tp_col%d_%.0f' % (k, x), (x, y, 0), (x, y, 6.5), 0.16, 0.14, mi, seg=10)
            lathe('tp_colb%d_%.0f' % (k, x), (x, y, 0), [(0.3, 0), (0.3, 0.3), (0.16, 0.5), (0, 0.5)], mi, seg=10)
            lathe('tp_colc%d_%.0f' % (k, x), (x, y, 6.2), [(0.16, 0), (0.4, 0.3), (0, 0.32)], mi, seg=10)
        a0, R = 0, 9.5; cx = 0.5
        pts = [V((cx + R * math.cos(math.pi * i / 16), y, 6.5 + R * 0.55 * math.sin(math.pi * i / 16))) for i in range(17)]
        for i in range(16): cyl('tp_arch%d_%d' % (k, i), pts[i], pts[i + 1], 0.09, 0.09, mi, seg=5, smooth=False)
        cyl('tp_tie%d' % k, (cx - R, y, 6.5), (cx + R, y, 6.5), 0.05, 0.05, mi, seg=4, smooth=False)
    # 玻璃顶（半透明灰白面）
    vs = []; f = []
    for i in range(17):
        a = math.pi * i / 16
        for y in (-4, 58): vs.append(V((0.5 + 9.5 * math.cos(a), y, 6.55 + 9.5 * 0.55 * math.sin(a))))
    for i in range(16): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    mkobj('tp_glass', vs, f, emis('tp_gl', '#d8d6ce', alpha=0.55, fog=True), nofs=True, recalc=False)
    for k in range(3):
        bx = V((-6.5, 2 + k * 9, 0))
        box('tp_bench%d' % k, bx + V((0, 0, 0.45)), (0.5, 2.0, 0.08), m_wood('#5a3a24'))
        box('tp_benchb%d' % k, bx + V((-0.25, 0, 0.8)), (0.06, 2.0, 0.5), m_wood('#5a3a24'))
        for sd in (-1, 1): box('tp_benchl%d%d' % (k, sd), bx + V((0, sd * 0.85, 0.22)), (0.5, 0.06, 0.45), mi)
    for k, (x, y, sz) in enumerate(((-3.6, 3.2, 0.55), (-3.2, 3.5, 0.4), (-3.9, 4.0, 0.45))):
        box('tp_trunk%d' % k, (x, y, sz * 0.4 + (0.45 if k == 1 else 0)), (sz * 1.5, sz, sz * 0.8), toon('trunk%d' % k, ('#5a3a22', '#3a2a22', '#6a4a2a')[k], hthr=1, lines=('Z', 2.5, 0.06, 0.5)))
    j = grp()
    box('tp_sign', (0, 0, 0), (3.6, 0.1, 0.8), toon('tp_signb', '#1e2a3a', hthr=1))
    glyph('tp_signt', 'TINGEN', (0, -0.07, 0), 0.5, toon('tp_signtx', '#f0e8d0', glow=False), font='serif')
    grp_xf(j, Matrix.Translation((-4.2, 12, 4.6)))
    for sd in (-1, 1): cyl('tp_sgh%d' % sd, (-4.2 + sd * 1.4, 12, 5.0), (-4.2 + sd * 1.4, 12, 6.4), 0.02, 0.02, mi, seg=4, smooth=False)
    j = grp()
    disc('tp_clk', (0, 0, 0), 0.5, toon('tp_clkf', '#f2ecd8', hthr=1), seg=28, rot=(D(90), 0, 0))
    torus('tp_clkr', (0, 0, 0), 0.52, 0.05, mi, seg=28, rs=4, rot=(D(90), 0, 0))
    for (a, L) in ((D(-60), 0.3), (D(80), 0.42)):
        box('tp_clkh%.1f' % a, (0, -0.03, 0), (0.035, 0.01, L), emis('tp_hand', '#1a1a1a')); ob = OBJS[-1]; ob.data.transform(Matrix.Translation((0, 0, L / 2))); ob.rotation_euler = (0, a, 0)
    grp_xf(j, Matrix.Translation((0.2, 18, 5.2)))
    for k in range(4): gaslamp('tp_gl%d' % k, (-1.0, 5 + k * 9, 0), h=3.4, lit=True, glow_r=1.8)
    poster('tp_post', (-8.3, 8, 2.0), 1.0, 1.4, '#d8ccaa', [('LOEN RAILWAY', 0.11, 0.45), ('TINGEN', 0.16, 0.15), ('— to —', 0.08, -0.05), ('BACKLUND', 0.16, -0.28)], rotz=D(90))
    layer('fg')
    yf = -6.0
    cyl('tp_fcol', (edge(-0.9, yf), yf, -1), (edge(-0.9, yf), yf, 9), 0.3, 0.28, mi, seg=12)
    box('tp_ftrunk', (edge(-0.62, yf), yf + 0.4, -0.55), (1.1, 0.7, 0.75), toon('trunkf', '#4a3020', hthr=1, lines=('Z', 2.5, 0.06, 0.5)))
    j = grp()
    box('tp_fsign', (0, 0, 0), (2.6, 0.08, 0.6), toon('tp_signb', '#1e2a3a', hthr=1))
    glyph('tp_fsignt', 'TINGEN', (0, -0.05, 0), 0.36, toon('tp_signtx', '#f0e8d0', glow=False), font='serif')
    for sd in (-1, 1): cyl('tp_fsh%d' % sd, (sd * 1.0, 0, 0.3), (sd * 1.0, 0, 1.6), 0.02, 0.02, mi, seg=4, smooth=False)
    grp_xf(j, Matrix.Translation((edge(-0.55, yf), yf, 4.2)))

def sc_train():
    """火车头等车厢（开往贝克兰德）：深红丝绒对座长椅（后）、桃木护墙板、黄铜行李架、右侧大车窗外雾中原野/电线杆/远山（far 层）、车窗流苏帘、顶灯。中央走道留人（坐/站）。"""
    camera((-0.2, -3.6, 1.45), (0.2, 3, 1.35), lens=22)
    layer('far')
    ground('tc_field', '#7a8270', x=(0, 300), y=(-60, 300), amp=1.2, freq=0.03, flat_center=False, nofs=True, z0=-0.5)
    for k in range(5): ridge('tc_hill%d' % k, 20, 300, 60 + k * 40, 10 + k * 4, toon('tc_hl%d' % k, cmix('#6a7266', '#a8aaa4', k * 0.2), hthr=1, thr=0.4), seed=k + 70)
    for k in range(6):
        x = 9 + k * 7; cyl('tc_pole%d' % k, (x, 6 + k * 3, -0.5), (x, 6 + k * 3, 7), 0.12, 0.1, m_wood('#3a3028'), seg=6)
        box('tc_polex%d' % k, (x, 6 + k * 3, 6.5), (0.08, 1.4, 0.08), m_wood('#3a3028'))
    for k in range(4): factory_chimney('tc_fc%d' % k, (40 + k * 16, 90 + k * 20, -0.5), h=16 + k * 3, r=1.0, col='#6a625a', smoke='#9a9890', band='#5a5450')
    for k in range(5): dead_tree('tc_tr%d' % k, (16 + k * 11, 30 + k * 9, -0.5), 5 + (k % 3), seed=k + 80, col='#4a4e4a', depth=3)
    layer('mid')
    mw = toon('tc_panel', '#5a2a1a', nz=0.05, hthr=1, lines=('Z', 3, 0.03, 0.4)); mv = toon('tc_velvet', '#6a1a22', nz=0.1, nsc=3, hthr=1, lines=('Z', 4, 0.05, 0.5))
    box('tc_floor', (0, 0, -0.05), (6, 12, 0.1), toon('tc_carpet', '#3a2a3a', hthr=1, lines=('Y', 2, 0.1, 0.5)), nofs=True)
    box('tc_back', (0, 3.2, 1.4), (6, 0.12, 2.8), mw)
    box('tc_ceil', (0, 0, 2.9), (6, 12, 0.12), toon('tc_ceilc', '#d8ccb0', hthr=1, lines=('X', 1.2, 0.05, 0.3)))
    box('tc_left', (-2.3, 0, 1.4), (0.12, 12, 2.8), mw)
    # 右侧：窗洞（y -1.6..2.2, z 0.9..2.3）四周墙块
    X = 2.3
    box('tc_rlow', (X, 0, 0.45), (0.12, 12, 0.9), mw)
    box('tc_rtop', (X, 0, 2.6), (0.12, 12, 0.6), mw)
    box('tc_rfront', (X, -3.9, 1.6), (0.12, 4.6, 1.4), mw)
    box('tc_rback', (X, 2.7, 1.6), (0.12, 1.0, 1.4), mw)
    mg = m_gold('#c8a050')
    for dy in (-1.6, 2.2): box('tc_wf%.1f' % dy, (X - 0.05, dy, 1.6), (0.1, 0.08, 1.45), mg)
    for dz in (0.9, 2.3): box('tc_wfz%.1f' % dz, (X - 0.05, 0.3, dz), (0.1, 3.9, 0.08), mg)
    box('tc_wmid', (X - 0.04, 0.3, 1.95), (0.05, 3.85, 0.04), mg)
    drape('tc_cur', -1.85, -1.0, 2.35, 0.95, X - 0.16, toon('tc_curt', '#7a5a2a', hthr=1, lines=('X', 3.6, 0.2, 0.5)), side_gather=0.5, folds=6)
    OBJS[-1].data.transform(Matrix.Translation((-X + 0.16, 0, 0))); OBJS[-1].data.transform(Matrix.Rotation(D(90), 4, 'Z')); OBJS[-1].location = (X - 0.16, 0, 0)
    # 对座长椅（后墙）+ 左侧单座
    box('tc_seat', (0, 2.6, 0.45), (4.4, 0.9, 0.3), mv, bevel=0.05)
    box('tc_seatb', (0, 3.05, 1.15), (4.4, 0.2, 1.1), mv, bevel=0.05)
    for k in range(3): box('tc_seatbt%d' % k, (-1.5 + 1.5 * k, 2.93, 1.15), (0.04, 0.02, 0.9), toon('tc_vdk', '#4a1018', hthr=1))
    for sd in (-1, 1): box('tc_arm%d' % sd, (sd * 2.1, 2.6, 0.75), (0.2, 0.9, 0.35), mw)
    box('tc_lseat', (-1.85, -0.5, 0.45), (0.8, 1.8, 0.3), mv, bevel=0.05)
    box('tc_lseatb', (-2.15, -0.5, 1.1), (0.2, 1.8, 1.0), mv, bevel=0.05)
    # 行李架
    for zz in (2.25, 2.4):
        cyl('tc_rack%.2f' % zz, (-2.0, 3.0, zz), (2.0, 3.0, zz), 0.025, 0.025, mg, seg=6)
        cyl('tc_rackf%.2f' % zz, (-2.0, 2.6, zz), (2.0, 2.6, zz), 0.025, 0.025, mg, seg=6)
    box('tc_case', (-0.9, 2.8, 2.6), (0.9, 0.45, 0.35), toon('tc_casec', '#4a3020', hthr=1))
    box('tc_hatbox', (0.9, 2.8, 2.58), (0.5, 0.45, 0.3), toon('tc_hb', '#2a2a30', hthr=1))
    lathe('tc_lamp', (0, 0.5, 2.84), [(0.0, -0.3), (0.18, -0.26), (0.2, -0.12), (0.14, 0), (0, 0)], emis('tc_lampg', '#ffe8b8'), seg=14)
    halo('tc_lh', (0, 0.2, 2.5), 1.2, '#ffe0a0', 0.25, 2.2)
    box('tc_table', (1.75, 0.9, 0.75), (0.7, 0.9, 0.05), m_wood('#4a2416'))
    cyl('tc_tleg', (1.75, 0.9, 0.0), (1.75, 0.9, 0.75), 0.04, 0.04, mg, seg=8)
    layer('fg')
    yf = -2.6
    box('tc_fdoor', (edge(-0.95, yf), yf, 1.4), (0.5, 0.12, 3.2), mw)
    drape('tc_fcur', edge(0.7, yf), edge(1.1, yf), 2.8, 0.2, yf, toon('tc_curt', '#7a5a2a', hthr=1, lines=('X', 3.6, 0.2, 0.5)), side_gather=0.5, folds=5)

def sc_fog_street():
    """雾中石板侦探街（贝克兰德·明斯克街）：灰泥连排楼（亮窗）、湿石板路、煤气灯在黄灰浓雾里成团、街角铜牌「15 MINSK ST.」与侦探事务所门牌、邮筒、远处钟楼剪影隐没。中央留侦探行走。"""
    camera((0.6, -10, 1.6), (0, 30, 2.2), lens=26)
    layer('far')
    skyline('fs_sk', -60, 60, 80, 8, 16, '#5a5244', seed=61, chim=0.8, lit=0.25, litc='#d8b070')
    c = V((-8, 95, 0)); mt = toon('fs_tw', '#4a443a', hthr=1)
    box('fs_clk', c + V((0, 0, 12)), (4, 4, 24), mt); lathe('fs_clksp', c + V((0, 0, 24)), [(3.0, 0), (0.0, 8)], mt, seg=4, smooth=False, rot=D(45))
    disc('fs_clkf', c + V((0, -2.05, 20)), 1.3, emis('fs_clkface', '#c8b080', fog=True), seg=24, rot=(D(90), 0, 0))
    layer('mid')
    street_ground('fs', road_w=6.0, walk_w=3.5, cob='#3e3c38', flag='#5a5852', curb='#7a7870')
    cols = ['#8a8070', '#6e6658', '#7a6e5e', '#5e4a3c', '#8e8474', '#6a5a4a']
    k = 0
    for s_ in (-1, 1):
        y = -9 + (2.2 if s_ > 0 else 0)
        while y < 90:
            w = 6.0 + (k % 3) * 0.8
            townhouse('fsh%d' % k, (s_ * 7.3, y + w / 2, 0), w=w, floors=3 + (k % 2), col=cols[k % 6], trim='#c8c0ac', roof='#34363c', rotz=D(-90 * s_), d=6,
                      lit=(0.3,), litc='#ffc870', seed=k * 11 + 3, stucco=(k % 3 != 1), shop=('#e8b868' if k % 4 == 2 else None), shopc=('#2a3028', '#3a2a24')[k % 2],
                      sign=(('TAILOR', 'PUB', 'PRINTER', 'CHEMIST')[k % 4] if k % 4 == 2 else None), roof_kind='mansard' if k % 3 == 0 else 'gable')
            y += w; k += 1
    for j in range(7):
        for s_ in (-1, 1):
            if j == 0 and s_ > 0: continue
            gaslamp('fsgl%d_%d' % (j, s_), (s_ * 3.8, -1 + j * 10 + (5 if s_ > 0 else 0), 0.16), lit=True, glow_r=2.8 if j < 2 else 3.4, alpha=0.5)
    # 街牌 + 事务所铜牌（左侧近处楼墙 x=-5.25 面朝 +x）
    j = grp()
    box('fs_stsign', (0, 0, 0), (1.6, 0.06, 0.4), toon('fs_stb', '#e8e4d8', hthr=1))
    glyph('fs_stt', 'MINSK STREET', (0, -0.04, 0), 0.17, toon('fs_sttx', '#1a1a1a', glow=False), font='serif')
    grp_xf(j, Matrix.Translation((-7.15, 4.0, 3.4)) @ Matrix.Rotation(D(90), 4, 'Z'))
    j = grp()
    box('fs_plq', (0, 0, 0), (0.7, 0.04, 0.5), m_gold('#b8903a'))
    glyph('fs_plq1', 'No. 15', (0, -0.03, 0.12), 0.1, toon('fs_plqtx', '#2a1e10', glow=False), font='serif')
    glyph('fs_plq2', 'S. MORIARTY', (0, -0.03, -0.02), 0.075, toon('fs_plqtx', '#2a1e10', glow=False), font='serif')
    glyph('fs_plq3', 'PRIVATE DETECTIVE', (0, -0.03, -0.14), 0.05, toon('fs_plqtx', '#2a1e10', glow=False), font='serif')
    grp_xf(j, Matrix.Translation((-7.15, 6.3, 1.6)) @ Matrix.Rotation(D(90), 4, 'Z'))
    lathe('fs_post', (4.1, 3.5, 0.16), [(0.24, 0), (0.24, 1.1), (0.3, 1.15), (0.22, 1.3), (0.0, 1.38)], toon('fs_pbox', '#8a1e1a', hthr=0.9), seg=16)
    box('fs_pslot', (4.1, 3.25, 1.0), (0.25, 0.02, 0.04), emis('fs_slot', '#0a0a0a'))
    layer('fg')
    yf = -7.0
    gaslamp('fs_fgl', (edge(0.85, yf), yf, -0.3), h=4.6, lit=True, glow_r=2.6, alpha=0.55)
    railing_iron('fs_fr', (edge(-1.2, yf), yf, -0.3), (edge(-0.6, yf), yf + 0.4, -0.3), h=1.2)

def sc_aurora_altar():
    """极光会邪恶祭坛（地下神殿·降临仪式）：黑石柱厅、三级石阶上的血色祭坛（发光符文环）、四方巨大铁链自穹顶垂下汇于祭坛上方（中上方留出倒吊人剪影位 ≈ 画面 x 0.5 / y 0.28）、顶部红光柱、两侧暗红兜帽旗幡、满地红烛。前景铁链与烛丛。"""
    camera((0, -9, 1.6), (0, 10, 3.4), lens=24)
    layer('far')
    ms = m_stone('#2e2628', ax='XZ', w=1.2, h=0.6, name='aa_stone')
    box('aa_bw', (0, 11, 7), (30, 0.5, 14), ms)
    for k in range(2):  # 两侧墙上邪眼浮雕（暗红发光环 + 竖瞳）
        x = (-1) ** k * 7.0
        eye = [(math.cos(math.pi * i / 16) * 1.3, math.sin(math.pi * i / 16) * 0.55 * (1 if i <= 16 else -1)) for i in range(17)] + [(math.cos(math.pi * i / 16) * 1.3, -math.sin(math.pi * i / 16) * 0.55) for i in range(15, 0, -1)]
        vs = [V((x + ex, 10.68, 6.2 + ez)) for ex, ez in eye]; mkobj('aa_eye%d' % k, vs, [tuple(range(len(vs)))], emis('aa_eyec', '#c8281c'), nofs=True, recalc=False)
        vs = [V((x + ex * 0.86, 10.66, 6.2 + ez * 0.78)) for ex, ez in eye]; mkobj('aa_eyei%d' % k, vs, [tuple(range(len(vs)))], toon('aa_eyest', '#2a1416', hthr=1), nofs=True, recalc=False)
        disc('aa_eyep%d' % k, (x, 10.64, 6.2), 0.3, emis('aa_eyec', '#c8281c'), seg=24, rot=(D(90), 0, 0), nofs=True)
        disc('aa_eyepp%d' % k, (x, 10.63, 6.2), 0.12, emis('aa_eyeblk', '#0a0204'), seg=16, rot=(D(90), 0, 0), nofs=True)
    for k in range(2):  # 暗红兜帽旗幡（极光会）
        x = (-1) ** k * 3.6
        drape('aa_ban%d' % k, x - 0.8, x + 0.8, 10.5, 3.0, 10.6, toon('aa_banc', '#5a0e14', hthr=1, lines=('X', 2.0, 0.1, 0.5)), folds=5)
        disc('aa_sym%d' % k, (x, 10.4, 8.2), 0.45, emis('aa_symc', '#ff5a3a'), seg=24, rot=(D(90), 0, 0), r_in=0.36, nofs=True)
        for q in range(8):
            a = q * math.pi / 4; p = V((x + 0.6 * math.cos(a), 10.4, 8.2 + 0.6 * math.sin(a)))
            box('aa_ray%d_%d' % (k, q), p, (0.05, 0.02, 0.3), emis('aa_symc', '#ff5a3a'), nofs=True); piv(OBJS[-1]).rotation_euler = (0, -a + D(90), 0)
    layer('mid')
    box('aa_floor', (0, 2, -0.1), (40, 30, 0.2), m_stone('#241e20', ax='XY', w=1.4, h=1.4, name='aa_flr'), nofs=True)
    for sd in (-1, 1):
        box('aa_sw%d' % sd, (sd * 12, 2, 7), (0.5, 30, 14), m_stone('#2a2224', ax='YZ', w=1.2, h=0.6, name='aa_swst'))
        for k in range(4):
            column('aa_col%d_%d' % (sd, k), (sd * (5.5 + 0.6 * k), -1 + k * 3.3, 0), h=9.5, r=0.45, col='#3a3034')
    for k in range(3): box('aa_step%d' % k, (0, 7.0 - k * 0.6, 0.18 + 0.36 * k), (7.6 - k * 1.6, 3.6 - k * 0.8, 0.36), m_stone('#3a2e30', ax='XZ', w=1.0, h=0.36, name='aa_stp'))
    box('aa_altar', (0, 7.0, 1.45), (2.6, 1.3, 0.9), m_stone('#4a3436', ax='XZ', w=0.7, h=0.3, name='aa_alt'))
    box('aa_altop', (0, 7.0, 1.95), (2.9, 1.5, 0.12), toon('aa_altt', '#2a1416', hthr=1))
    disc('aa_blood', (0, 7.0, 2.02), 0.55, emis('aa_bl', '#8a0a0e'), seg=24, nofs=True)
    rune_ring('aa_rr', (0, 2.2, 0.02), 2.8, 0.5, '#ff3a22', n=40, seed=7)
    rune_ring('aa_rr2', (0, 2.2, 0.02), 1.6, 0.25, '#c82018', n=24, seed=8)
    light_beam('aa_beam', (0, 7.0, 14), (0, 7.0, 2.0), 1.6, '#ff4a2a', alpha=0.22)
    light_beam('aa_beam2', (0, 7.0, 14), (0, 7.0, 2.0), 0.7, '#ff8a6a', alpha=0.2)
    halo('aa_redh', (0, 6.0, 6.0), 5.5, '#ff2a18', 0.3, 1.8)
    # 四方巨链：从高处墙角汇聚到 (0, 7, 7.6) 附近（中央留空给倒吊人剪影）
    hub = V((0, 7.0, 6.2))
    for k, p in enumerate(((-9, 10, 13), (9, 10, 13), (-8, 3, 12.5), (8, 3, 12.5))):
        q = hub + (V(p) - hub).normalized() * 1.2
        chain('aa_ch%d' % k, p, q, link=0.55, r=0.07, col='#2a2426', sag=0.6)
    chain('aa_chtop', (0, 7.0, 14), (0, 7.0, 7.7), link=0.55, r=0.07, col='#2a2426')
    torus('aa_shackle', hub + V((0, 0, 1.4)), 0.35, 0.06, toon('chain_#2a2426', '#2a2426', hthr=0.8), seg=24, rs=4, rot=(D(90), 0, 0))
    rnd = random.Random(3)
    for k in range(18):
        a = 2 * math.pi * k / 18; r = 3.4 + rnd.uniform(-0.2, 0.3)
        candle('aa_cd%d' % k, (r * math.cos(a), 2.2 + r * 0.55 * math.sin(a), 0.14), h=rnd.uniform(0.25, 0.55), r=0.05, col='#6a1014', gold='#3a2a24', seed=k, halo_r=0.6)
    for k in range(6): candle('aa_acd%d' % k, (-1.2 + k * 0.48, 7.4, 2.15), h=0.35, r=0.045, col='#5a0c10', gold='#3a2a24', seed=k + 30, halo_r=0.5)
    layer('fg')
    yf = -6.5
    chain('aa_fch', (edge(-1.0, yf), yf, 6.5), (edge(-0.75, yf), yf, -1.0), link=0.5, r=0.06, col='#1e1a1c', sag=0.4)
    chain('aa_fch2', (edge(1.05, yf), yf, 7.0), (edge(0.7, yf), yf - 0.2, -1.0), link=0.5, r=0.06, col='#1e1a1c', sag=0.5)
    for k in range(5): candle('aa_fcd%d' % k, (edge(0.72, yf) + 0.3 * k, yf + 0.3 * (k % 2), -0.8), h=0.5 + 0.2 * (k % 3), r=0.08, col='#5a0c10', gold='#3a2a24', seed=k + 50, halo_r=0.9)

def sc_palace_hall():
    """宫廷宴会厅（埃德萨克王子）：奶金墙面、两列白金柯林斯柱、三盏水晶大吊灯、后墙高拱窗金帘 + 王室纹章、两侧长宴桌（白桌布、烛台、酒杯）、中央长红毯留人。前景金帘+柱。"""
    camera((0, -10, 1.7), (0, 12, 3.4), lens=24)
    room('ph', W=10.0, Y1=13.0, Y0=-14, H=8.5, paper='#d8c8a0', stripe=0.12, dado='#c8b488', floor='#5a3a24', ceil='#e0d2b0', cornice='#d8b050', dado_h=1.3)
    layer('far')
    for k in range(3):
        j = grp(); curtain_window('ph_win%d' % k, (0, 0, 0), w=2.0, h=4.6, glass='#3a4a6a', drape_col='#c8902e', gilt='#d8b050', frame='#f0e8d4', panes=(3, 6))
        grp_xf(j, Matrix.Translation(((k - 1) * 6.2, 12.95, 3.6)))
    j = grp(); dove_crest('ph_crest', (0, 0, 0), 1.3, field='#7a1420', gold='#e0b850', dove='#f4f0e4'); grp_xf(j, Matrix.Translation((0, 12.7, 7.0)))
    for sd in (-1, 1): portrait('ph_pt%d' % sd, (sd * 3.1, 12.9, 4.0), w=1.2, h=1.6, bg='#2a2018', coat=('#1a1a2a', '#5a1a2a')[sd > 0])
    layer('mid')
    checker_flat('ph_chk', -12, 12, -14, 13, 1.5, c1='#e8e0cc', c2='#8a6a4a', z=0.005)
    box('ph_rug', (0, 1, 0.02), (3.0, 24, 0.02), toon('ph_rugc', '#8a1420', hthr=1, lines=('X', 0.8, 0.05, 0.4)))
    for sd in (-1, 1):
        box('ph_rugb%d' % sd, (sd * 1.55, 1, 0.03), (0.12, 24, 0.02), toon('ph_rugg', '#d0a040', hthr=1))
        for k in range(5): column('ph_col%d_%d' % (sd, k), (sd * 7.4, -6 + k * 4.4, 0), h=8.3, r=0.42, col='#f0eadc', gold='#d8b050')
        tc = V((sd * 4.3, 3.5, 0))
        box('ph_table%d' % sd, tc + V((0, 0, 0.75)), (1.4, 14, 0.08), toon('ph_cloth', '#f4f0e6', hthr=1))
        box('ph_clothd%d' % sd, tc + V((-sd * 0.72, 0, 0.45)), (0.03, 14, 0.62), toon('ph_cloth', '#f4f0e6', hthr=1))
        for q in range(6):
            p = tc + V((0, -5.5 + q * 2.2, 0.79))
            lathe('ph_cdb%d_%d' % (sd, q), p, [(0.12, 0), (0.04, 0.05), (0.03, 0.4), (0.0, 0.4)], m_gold('#d8b050'), seg=10)
            for a in (-1, 0, 1):
                cyl('ph_cdc%d_%d_%d' % (sd, q, a), p + V((0.0, a * 0.18, 0.4 + 0.1 * (a == 0))), p + V((0, a * 0.18, 0.62 + 0.1 * (a == 0))), 0.02, 0.02, toon('cdlw', '#f4eedc'), seg=6)
                sphere('ph_cdf%d_%d_%d' % (sd, q, a), p + V((0, a * 0.18, 0.67 + 0.1 * (a == 0))), 0.025, emis('chfl', '#fff0b0'), sc=(1, 1, 1.8), sub=1, nofs=True)
            for g in (-0.6, 0.6):
                lathe('ph_gl%d_%d_%.1f' % (sd, q, g), p + V((sd * -0.4, g, 0)), [(0.04, 0), (0.008, 0.02), (0.008, 0.1), (0.04, 0.14), (0.045, 0.22), (0.0, 0.18)], emis('ph_glass', '#e8dcc8', alpha=0.6), seg=10)
                disc('ph_plate%d_%d_%.1f' % (sd, q, g), p + V((sd * 0.25, g, 0.005)), 0.16, toon('plate_#f2f0ea', '#f2f0ea', hthr=1), seg=20)
    for k, y in enumerate((-2.0, 4.0, 10.0)): chandelier('ph_ch%d' % k, (0, y, 6.6), r=1.3, tiers=3)
    layer('fg')
    yf = -7.0
    md = toon('cdr_#c8902e', '#c8902e', lines=('X', 3.6, 0.2, 0.5), nz=0.1, hthr=1)
    drape('ph_fdl', edge(-1.15, yf), edge(-0.66, yf), 6.0, -0.6, yf, md, side_gather=0.6, folds=8)
    column('ph_fcr', (edge(1.02, yf), yf, -1.5), h=10.0, r=0.65, col='#f0eadc', gold='#d8b050')
    p = V((edge(0.7, yf), yf + 0.3, -0.4)); mg = m_gold('#d8b050')
    lathe('ph_fcdb', p, [(0.3, 0), (0.08, 0.15), (0.06, 1.4), (0.12, 1.5), (0.0, 1.55)], mg, seg=12)
    for a in (-1, 0, 1):
        q = p + V((a * 0.35, 0, 1.55 + 0.15 * (a == 0)))
        if a: cyl('ph_fca%d' % a, p + V((0, 0, 1.45)), q, 0.025, 0.025, mg, seg=5, smooth=False)
        candle('ph_fcd%d' % a, q, h=0.35, r=0.045, col='#f4eedc', gold='#d8b050', seed=60 + a, halo_r=0.9)

def sc_gothic_parlor():
    """哥特客厅（莎伦小姐）：紫黑墙纸 + 尖拱护墙、正中落地哥特尖拱大镜（黑檀描金框，镜面冷紫，中央留浮现位 ≈ 画面 x 0.5 / y 0.45）、两侧高脚枝形烛台、黑丝绒高背椅、枯玫瑰花瓶、侧墙尖拱彩窗月光。前景黑帷幔+烛。"""
    camera((0, -6.8, 1.6), (0, 6, 2.1), lens=26)
    room('gp', W=6.5, Y1=5.8, Y0=-10, H=5.2, paper='#2a1e30', stripe=0.35, dado='#140e14', floor='#1e1418', ceil='#140e14', cornice='#6a5a6a', dado_h=1.1)
    layer('far')
    # 尖拱镜：外框 + 镜面（尖拱轮廓）
    def arch_pts(w, h, n=14):
        pts = [(-w / 2, 0), (w / 2, 0)]
        R = w * 0.95
        for i in range(n + 1):
            t = i / n; a = math.acos(1 - (w / 2) / R * 2 * 0 - 0) if False else None
        # 右弧：圆心 (w/2 - R, h0)，从右侧竖边顶到尖
        h0 = h - math.sqrt(R ** 2 - (R - w / 2) ** 2)
        right = []; left = []
        a0 = 0.0; a1 = math.acos((R - w / 2) / R)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            right.append((w / 2 - R + R * math.cos(a), h0 + R * math.sin(a)))
            left.append((-(w / 2 - R + R * math.cos(a)), h0 + R * math.sin(a)))
        return [(-w / 2, 0), (w / 2, 0)] + right + left[::-1][1:]
    def flat_poly(nm, pts, y, z0, mat):
        vs = [V((x, y, z0 + z)) for x, z in pts]
        return mkobj(nm, vs, [tuple(range(len(vs)))], mat, recalc=False)
    mg = m_gold('#8a6a3a'); mf = toon('gp_ebony', '#1a1216', hthr=0.9)
    flat_poly('gp_mframe', arch_pts(3.4, 4.6), 5.55, 0.3, mf)
    flat_poly('gp_mgilt', arch_pts(3.1, 4.3), 5.52, 0.45, mg)
    flat_poly('gp_mglass', arch_pts(2.8, 4.0), 5.5, 0.6, toon('gp_glass', '#3a3452', hthr=1, nz=0.0, thr=0.3))
    for k, (x0, ww) in enumerate(((-0.9, 0.18), (-0.5, 0.06))):
        mkobj('gp_msh%d' % k, [V((x0, 5.48, 1.0)), V((x0 + ww, 5.48, 1.0)), V((x0 + ww + 0.7, 5.48, 3.8)), V((x0 + 0.7, 5.48, 3.8))], [(0, 1, 2, 3)], emis('mirsheen3', '#b8b0e0', alpha=0.08), nofs=True, recalc=False)
    lathe('gp_mfin', (0, 5.5, 4.95), [(0.12, 0), (0.06, 0.2), (0.1, 0.3), (0.0, 0.55)], mg, seg=8)
    for sd in (-1, 1):
        j = grp()
        flat_poly('gp_win%d' % sd, arch_pts(1.0, 2.6), 0, 0, emis('gp_winc', '#3a3a6a'))
        flat_poly('gp_winf%d' % sd, arch_pts(1.2, 2.8), 0.02, -0.1, toon('gp_winfr', '#2a2026', hthr=1))
        for q in range(3): box('gp_wl%d_%d' % (sd, q), (0, -0.02, 0.6 + q * 0.6), (1.0, 0.02, 0.03), toon('gp_lead', '#141014', hthr=1))
        box('gp_wv%d' % sd, (0, -0.02, 1.2), (0.03, 0.02, 2.4), toon('gp_lead', '#141014', hthr=1))
        grp_xf(j, Matrix.Translation((sd * 4.0, 5.62, 1.6)))
    layer('mid')
    rug('gp_rug', (0, 1.5, 0), 6.0, 5.0, field='#2a0e18', border='#5a4a3a', inner='#140a10')
    for sd in (-1, 1):
        c = V((sd * 2.6, 3.8, 0))
        lathe('gp_cst%d' % sd, c, [(0.3, 0), (0.08, 0.1), (0.05, 1.7), (0.1, 1.8), (0.0, 1.85)], toon('gp_iron', '#1e1a1c', hthr=0.85), seg=12)
        for a in (-1, 0, 1):
            p = c + V((a * 0.28, 0, 1.85 + 0.12 * (a == 0)))
            if a: cyl('gp_carm%d%d' % (sd, a), c + V((0, 0, 1.78)), p, 0.02, 0.02, toon('gp_iron', '#1e1a1c'), seg=5, smooth=False)
            candle('gp_cd%d%d' % (sd, a), p, h=0.3, r=0.035, col='#e8e0cc', gold='#2a2224', seed=sd * 3 + a, halo_r=0.8)
        j = grp()
        box('gp_chs%d' % sd, (0, 0, 0.45), (0.8, 0.8, 0.12), toon('gp_vel', '#1a1218', hthr=1, nz=0.1))
        box('gp_chb%d' % sd, (0, 0.38, 1.25), (0.8, 0.1, 1.6), toon('gp_vel', '#1a1218', hthr=1, nz=0.1))
        lathe('gp_chtop%d' % sd, (0, 0.38, 2.05), [(0.4, 0), (0.0, 0.45)], toon('gp_ebony', '#1a1216'), seg=4, rot=D(45), sy=0.2)
        for i in (-1, 1):
            for jj in (-1, 1): box('gp_chl%d%d%d' % (sd, i, jj), (i * 0.35, jj * 0.35, 0.2), (0.06, 0.06, 0.4), toon('gp_ebony', '#1a1216'))
        grp_xf(j, M_at((sd * 4.4, 2.6, 0), D(-25 * sd)))
    side_table('gp_st', (-4.6, 4.6, 0), r=0.4, h=0.8, wood='#1a1216')
    lathe('gp_vase', (-4.6, 4.6, 0.8), [(0.08, 0), (0.15, 0.2), (0.07, 0.4), (0.1, 0.48), (0.0, 0.48)], toon('gp_vasec', '#3a3050', hthr=0.9), seg=12)
    for q in range(3):
        p = V((-4.6 + 0.08 * (q - 1), 4.6, 1.28)); cyl('gp_stem%d' % q, p, p + V((0.12 * (q - 1), 0, 0.4)), 0.01, 0.01, toon('gp_stemc', '#2a2a1a'), seg=4, smooth=False)
        sphere('gp_rose%d' % q, p + V((0.12 * (q - 1), 0, 0.44)), 0.06, toon('gp_rosec', '#4a0e18', hthr=1), sub=1, disp=0.3, seed=q)
    layer('fg')
    yf = -5.2
    md = toon('gp_drape', '#1a1020', lines=('X', 3.6, 0.2, 0.5), nz=0.1, hthr=1)
    drape('gp_fdl', edge(-1.15, yf), edge(-0.68, yf), 5.0, -0.5, yf, md, side_gather=0.6, folds=8)
    j = grp(); drape('gp_fdr', -0.45, 0.45, 5.0, -0.5, 0, md, side_gather=0.6, folds=8)
    grp_xf(j, Matrix.Translation((edge(0.9, yf), yf, 0)) @ Matrix.Scale(-1, 4, V((1, 0, 0))))
    candle('gp_fcd', (edge(0.62, yf), yf + 0.2, 0.2), h=0.6, r=0.09, col='#e8e0cc', gold='#2a2224', seed=90, halo_r=1.2)

def sc_redglove_cellar():
    """红手套地下室（伦纳德喝魔药）：粗石筒拱、后墙铁门（小铁栅窗）、右前木桌（煤油灯亮、魔药瓶、配方纸、一副红手套）、左墙武器架（左轮/长刀/银弹盒）、架上封存物罐、墙挂暗红布幡、地面排水沟。中央留人。"""
    camera((0, -7.5, 1.6), (0, 8, 2.0), lens=24)
    layer('far')
    box('rg_bw', (0, 8.2, 4), (12, 0.4, 8), m_stone('#4a4648', ax='XZ', w=0.9, h=0.45, name='rg_st'))
    j = grp()
    box('rg_door', (0, 0, 1.25), (1.6, 0.12, 2.5), toon('rg_doorc', '#2a2a2e', hthr=0.9, lines=('Z', 2.5, 0.05, 0.5)))
    for q in range(4): cyl('rg_dbar%d' % q, (-0.3 + q * 0.2, -0.08, 1.75), (-0.3 + q * 0.2, -0.08, 2.15), 0.02, 0.02, m_iron(), seg=5)
    box('rg_dwin', (0, -0.05, 1.95), (0.75, 0.02, 0.45), emis('rg_dwinc', '#3a3020'))
    for z in (0.5, 2.0): box('rg_dstrap%.1f' % z, (0, -0.08, z), (1.62, 0.03, 0.12), m_iron())
    grp_xf(j, Matrix.Translation((0, 7.95, 0)))
    drape('rg_ban', -3.4, -2.2, 4.2, 1.8, 7.9, toon('rg_banc', '#6a1418', hthr=1, lines=('X', 2.0, 0.1, 0.5)), folds=4)
    sphere('rg_glove_sym', (-2.8, 7.75, 3.2), 0.22, emis('rg_gs', '#c82820'), sc=(0.8, 0.1, 1.0), sub=2, nofs=True)
    layer('mid')
    box('rg_floor', (0, 0, -0.1), (14, 20, 0.2), m_stone('#3a3638', ax='XY', w=1.0, h=1.0, name='rg_fl'), nofs=True)
    box('rg_drain', (-2.6, 1, 0.005), (0.18, 14, 0.02), toon('rg_drc', '#2a2626', hthr=1), nofs=True)
    for sd in (-1, 1): box('rg_sw%d' % sd, (sd * 4.6, 0, 1.4), (0.4, 20, 2.8), m_stone('#45403e', ax='YZ', w=0.9, h=0.45, name='rg_sws'))
    vault('rg_vault', -4.4, 4.4, -10, 8.2, 2.8, m_stone('#3e3a3a', ax='XY', w=0.9, h=0.45, name='rg_vs'))
    for k in range(4):
        y = -6 + k * 4.4; pts = [V((4.4 * math.cos(math.pi * i / 14), y, 2.8 + 4.4 * math.sin(math.pi * i / 14))) for i in range(15)]
        for i in range(14): cyl('rg_rib%d_%d' % (k, i), pts[i], pts[i + 1], 0.16, 0.16, toon('rg_ribc', '#2e2a2a', hthr=1), seg=6, smooth=False)
    # 武器架（左墙）
    mw = m_wood('#3a2618')
    box('rg_rack', (-4.3, 3.5, 1.8), (0.1, 2.4, 1.6), mw)
    for q in range(3):
        cyl('rg_sword%d' % q, (-4.15, 2.7 + 0.8 * q, 1.1), (-4.15, 2.7 + 0.8 * q, 2.5), 0.025, 0.012, toon('rg_steel', '#9aa0a8', hthr=0.8), seg=5)
        box('rg_hilt%d' % q, (-4.15, 2.7 + 0.8 * q, 1.2), (0.06, 0.25, 0.04), m_gold('#8a6a3a'))
    for q in range(3): box('rg_shelf%d' % q, (-4.2, 6.2, 0.8 + q * 0.7), (0.4, 2.0, 0.05), mw)
    rnd = random.Random(5)
    for q in range(3):
        for p in range(4):
            lathe('rg_jar%d_%d' % (q, p), (-4.2, 5.5 + p * 0.45, 0.83 + q * 0.7), [(0.1, 0), (0.12, 0.2), (0.08, 0.28), (0.0, 0.3)], toon('rg_jarc%d' % ((q + p) % 3), ('#4a5a4a', '#5a4a3a', '#3a3a4a')[(q + p) % 3], hthr=0.9), seg=10)
    # 木桌（右前）+ 灯 + 魔药 + 红手套
    tc = V((1.8, 1.8, 0))
    box('rg_table', tc + V((0, 0, 0.82)), (2.0, 1.0, 0.08), m_wood('#4a3020'))
    for i in (-1, 1):
        for jj in (-1, 1): box('rg_tl%d%d' % (i, jj), tc + V((i * 0.9, jj * 0.4, 0.4)), (0.08, 0.08, 0.8), m_wood('#4a3020'))
    lathe('rg_lamp', tc + V((-0.2, 0.15, 0.86)), [(0.09, 0), (0.11, 0.04), (0.04, 0.1), (0.04, 0.2), (0.09, 0.24), (0.06, 0.36), (0.0, 0.38)], toon('brass', '#9a7a40', thr=0.45, hthr=0.9), seg=12)
    flame('rg_lampf', tc + V((-0.2, 0.15, 1.24)), 0.11, 0.035, seed=11, halo_r=1.6, halo_col='#ffb050', tongues=1)
    for k, (dx, col) in enumerate(((0.35, '#a82a3a'), (0.55, '#3a8a5a'), (0.7, '#6a4aa8'))):
        lathe('rg_pot%d' % k, tc + V((dx, 0.2 - 0.1 * k, 0.86)), [(0.06, 0), (0.07, 0.12), (0.02, 0.18), (0.02, 0.24), (0.03, 0.25), (0.0, 0.25)], emis('rg_potc' + col, col, alpha=0.9), seg=12)
        cyl('rg_cork%d' % k, tc + V((dx, 0.2 - 0.1 * k, 1.1)), tc + V((dx, 0.2 - 0.1 * k, 1.14)), 0.022, 0.022, toon('cork', '#a08050'), seg=8)
    box('rg_paper', tc + V((-0.55, -0.15, 0.865)), (0.5, 0.36, 0.005), toon('rg_pap', '#e0d4b4', hthr=1), rot=0.2)
    for sd in (-1, 1):
        sphere('rg_glove%d' % sd, tc + V((0.05 + 0.25 * sd, -0.25, 0.9)), 0.1, toon('rg_red', '#a8141c', hthr=1), sc=(1.2, 0.6, 0.3), sub=2)
        for f in range(4): cyl('rg_gf%d%d' % (sd, f), tc + V((0.05 + 0.25 * sd - 0.07 + 0.045 * f, -0.32, 0.9)), tc + V((0.05 + 0.25 * sd - 0.08 + 0.05 * f, -0.46, 0.9)), 0.022, 0.018, toon('rg_red', '#a8141c', hthr=1), seg=6)
    box('rg_stool', (2.4, 0.6, 0.25), (0.45, 0.45, 0.5), m_wood('#3a2618'))
    layer('fg')
    yf = -5.5
    mi = m_iron()
    for sd in (-1, 1):  # 近景铁门栅（两侧）
        x0 = edge(sd * 0.64, yf)
        for q in range(4): cyl('rg_fbar%d_%d' % (sd, q), (x0 + sd * q * 0.32, yf, -1.0), (x0 + sd * q * 0.32, yf, 5.0), 0.05, 0.05, mi, seg=8)
        for z in (0.2, 3.4): box('rg_fbh%d_%.1f' % (sd, z), (x0 + sd * 0.5, yf, z), (1.2, 0.08, 0.12), mi)
    barrel('rg_fb0', (edge(-0.62, yf), yf + 0.6, -0.6), r=0.5, h=1.2, col='#4a3424')

def sc_cemetery():
    """墓园（拉斐尔墓园·阴天冷雾，戴莉凄楚）：起伏枯草地、碎石小径通向远处铁门与小礼拜堂剪影、成排墓碑十字、石天使像、枯树乌鸦、新坟（DUNN SMITH 墓碑 + 白花圈，在右侧 x≈2.6 y≈2.5）。中央留人。"""
    camera((0, -10, 1.6), (0, 30, 2.3), lens=26)
    layer('far')
    c = V((6, 70, 0)); mt = toon('cm_ch', '#5a6068', hthr=1)
    box('cm_chap', c + V((0, 0, 4)), (8, 6, 8), mt)
    mkobj('cm_chroof', [c + V((-4.3, -3.2, 8)), c + V((4.3, -3.2, 8)), c + V((0, -3.2, 12))], [(0, 1, 2)], mt, recalc=False)
    box('cm_chtw', c + V((-2.5, -1, 9)), (2.2, 2.2, 18), mt); lathe('cm_chsp', c + V((-2.5, -1, 18)), [(1.6, 0), (0, 6)], mt, seg=4, smooth=False, rot=D(45))
    for k in range(4): dead_tree('cm_ft%d' % k, (-30 + k * 16, 60 + k * 5, 0), 10 + k, seed=k + 600, col='#4a4e56')
    ridge('cm_hill', -120, 120, 110, 8, toon('cm_hillc', '#6a7078', hthr=1, thr=0.4), seed=61)
    layer('mid')
    ground('cm_gr', '#5e6658', x=(-80, 80), y=(-14, 120), amp=0.6, freq=0.06, flat_center=True)
    box('cm_path', (0, 20, 0.02), (2.2, 70, 0.04), toon('cm_gravel', '#6a6a66', nz=0.3, nsc=3, hthr=1, thr=0.4), nofs=True)
    rnd = random.Random(12)
    for row in range(7):
        y = 2 + row * 4.5
        for sd in (-1, 1):
            for q in range(3):
                x = sd * (2.8 + q * 2.3 + rnd.uniform(-0.3, 0.3))
                if row == 0 and sd > 0 and q == 0: continue
                headstone('cm_hs%d_%d_%d' % (row, sd, q), (x, y + rnd.uniform(-0.6, 0.6), 0), w=rnd.uniform(0.55, 0.8), h=rnd.uniform(0.8, 1.3),
                          col=rnd.choice(('#2e3036', '#3a3c42', '#26282e')), kind='cross' if rnd.random() < 0.3 else 'round', tilt=D(rnd.uniform(-6, 6)), rotz=D(rnd.uniform(-8, 8)))
    headstone('cm_klein', (2.6, 2.6, 0), w=1.0, h=1.5, col='#2a2c32', text=None)
    glyph('cm_kln', '克莱恩·莫雷蒂', (2.6, 2.5, 1.0), 0.15, toon('cm_gild', '#c8c0a8', glow=False, hthr=1), font='cjkb')
    glyph('cm_kly', '1323 — 1349', (2.6, 2.5, 0.78), 0.1, toon('cm_gild', '#c8c0a8', glow=False, hthr=1), font='serif')
    box('cm_fresh', (2.6, 1.6, 0.06), (1.0, 1.9, 0.14), toon('cm_soil', '#4a3e34', nz=0.3, nsc=3, hthr=1), bevel=0.05)
    torus('cm_wreath', (2.6, 2.1, 0.2), 0.3, 0.07, toon('cm_wr', '#3a4a36', nz=0.3, nsc=8, hthr=1), seg=24, rs=6, rot=(D(65), 0, 0))
    for q in range(8):
        a = 2 * math.pi * q / 8; sphere('cm_fl%d' % q, (2.6 + 0.3 * math.cos(a), 2.05, 0.2 + 0.3 * math.sin(a) * 0.45), 0.06, toon('cm_flw', '#f0eee8', hthr=1), sub=1)
    angel_statue('cm_angel', (-4.2, 9.0, 0), s=1.0)
    for k in range(3): dead_tree('cm_tr%d' % k, ((-1) ** k * (8 + k), 6 + k * 8, 0), 6 + k, seed=k + 610, col='#3a3a3e')
    railing_iron('cm_fence', (-14, 34, 0), (-1.4, 34, 0), h=1.6)
    railing_iron('cm_fence2', (1.4, 34, 0), (14, 34, 0), h=1.6)
    for sd in (-1, 1): box('cm_gp%d' % sd, (sd * 1.4, 34, 1.2), (0.4, 0.4, 2.4), m_stone('#6a6a6e', ax='XZ', w=0.6, h=0.3))
    layer('fg')
    yf = -6.5
    headstone('cm_fhs', (edge(-0.85, yf), yf + 0.5, -0.8), w=1.0, h=1.6, col='#2e3036', kind='cross', tilt=D(5))
    railing_iron('cm_frail', (edge(0.55, yf), yf + 0.2, -0.9), (edge(1.2, yf), yf + 0.5, -0.9), h=1.5)
    dead_tree('cm_ftr', (edge(1.0, yf), yf + 0.6, -1.0), 7.5, seed=700, col='#2a2a2e')
    grass('cm_fgr', (edge(0.0, yf), yf, -0.9), (2.4, 0.4), 80, 0.7, '#5a5e48', seed=701, lean=0.4)

def sc_duel_fog():
    """对决灰雾场（越级反杀·灵性碰撞，真实造物主呓语）：无边灰雾海、远处巨大隐约竖瞳巨眼 + 竖立符文环（暗红）、两侧浮空碎石与断柱、地面龟裂透暗红光；中央空地留双方对峙（左右各一）。前景雾团。"""
    camera((0, -10, 1.7), (0, 20, 2.6), lens=26)
    layer('far')
    mc = toon('df_cl3', '#5e5862', shade='#3e3842', nz=0.15, nsc=0.6, hthr=1, thr=0.38)
    for k in range(8): cloud('dfcl%d' % k, (-40 + k * 11.5, 45 + (k % 3) * 7, 2 + (k % 2) * 4), 6 + (k % 3), mc, seed=k + 800, n=7, flat=0.5)
    ec = V((0, 70, 18)); eye = [(math.cos(math.pi * i / 20) * 14, math.sin(math.pi * i / 20) * 5.0) for i in range(21)] + [(math.cos(math.pi * i / 20) * 14, -math.sin(math.pi * i / 20) * 5.0) for i in range(19, 0, -1)]
    mkobj('df_eye', [ec + V((x, 0, z)) for x, z in eye], [tuple(range(len(eye)))], emis('df_eyec', '#8a7e86', alpha=0.35, fog=False), nofs=True, recalc=False)
    mkobj('df_eyei', [ec + V((x * 0.95, -0.2, z * 0.86)) for x, z in eye], [tuple(range(len(eye)))], emis('df_eyed', '#3a3038', alpha=0.4), nofs=True, recalc=False)
    vs = [ec + V((x * 0.18, -0.4, z * 0.95)) for x, z in eye]; mkobj('df_pupil', vs, [tuple(range(len(vs)))], emis('df_pup', '#a83a2e', alpha=0.55), nofs=True, recalc=False)
    rune_ring('df_rr', ec + V((0, 0.5, 0)), 17, 1.6, '#8a2a22', n=48, rot=(D(90), 0, 0), seed=11)
    rune_ring('df_rr2', ec + V((0, 0.6, 0)), 21, 0.9, '#6a2a26', n=36, rot=(D(90), 0, 0), seed=12)
    for k, p in enumerate(((-22, 40, 7), (-12, 48, 11), (14, 44, 9), (24, 40, 6))):
        rock('df_float%d' % k, p, 1.2 + (k % 3) * 0.6, toon('df_rk', '#2e2a30', hthr=1, thr=0.42), seed=k + 820, rough=0.5, flatten=0.6)
    layer('mid')
    box('df_floor2', (0, 40, -0.2), (200, 120, 0.2), toon('df_fl3', '#3e3a42', nz=0.2, nsc=0.08, hthr=1, thr=0.42), nofs=True)
    rnd = random.Random(9); vs = []; f = []
    for k in range(30):
        p = V((rnd.uniform(-10, 10), rnd.uniform(-2, 18), 0.01)); a = rnd.uniform(0, math.pi); L = rnd.uniform(0.8, 2.6)
        d = V((math.cos(a), math.sin(a), 0)) * L / 2; n_ = V((-math.sin(a), math.cos(a), 0)) * 0.04
        b = len(vs); vs += [p - d, p - n_, p + d, p + n_]; f.append((b, b + 1, b + 2, b + 3))
    mkobj('df_cracks', vs, f, emis('df_crk2', '#d8503a'), nofs=True, recalc=False)
    for k, (x, y, h) in enumerate(((-7.5, 8, 3.5), (8, 10, 2.4), (-11, 16, 5.0), (12, 18, 4.2))):
        column('df_col%d' % k, (x, y, 0), h=h, r=0.5, col='#4a4650')
        rock('df_rub%d' % k, (x + 0.8, y - 0.6, 0), 0.5, toon('df_rk', '#2e2a30', hthr=1, thr=0.42), seed=k + 840)
    mcm = toon('df_cm3', '#6a6470', shade='#48424c', nz=0.15, nsc=0.8, hthr=1, thr=0.38)
    for k, (x, y, s) in enumerate(((-10, 6, 2.4), (10, 7, 2.6), (-15, 14, 3.2), (15, 15, 3.4))):
        cloud('dfm2%d' % k, (x, y, 0.2), s, mcm, seed=k + 860, n=6, flat=0.4)
    for ob in OBJS:
        if ob.type == 'META' and ob.name not in NOFS.objects: NOFS.objects.link(ob)
    layer('fg')
    yf = -6.5; mfg = toon('df_fg3', '#4e4852', shade='#36323a', nz=0.15, nsc=0.8, hthr=1, thr=0.38)
    for k, (fx, z, s) in enumerate(((-0.95, -1.6, 2.2), (0.95, -1.8, 2.4), (-0.6, -2.4, 1.6), (0.65, -2.5, 1.5))):
        cloud('dff2%d' % k, (edge(fx, yf), yf, z), s, mfg, seed=k + 880, n=7, flat=0.45); NOFS.objects.link(OBJS[-1])

def sc_logo_bg():
    """Logo 砸屏底（正视）：far = 无边灰雾 + 远处巨大灰色齿轮剪影 + 隐约无面人面具轮廓；mid = 四周层叠黄铜/铜/铁齿轮与压力表、中央空心大齿环（Logo 放画面中心 x0.5 y0.48，环内留空）；fg = 两下角蒸汽管口 + 喷汽。"""
    camera((0, -9, 0), (0, 0, 0), lens=18)
    layer('far')
    for k, (x, z, R) in enumerate(((-16, 6, 7), (17, -5, 8), (0, 12, 6))):
        gear('lg_fg%d' % k, (x, 22, z), R, teeth=24, th=0.6, col='#4e525c', rot=0.2 * k, spokes=6)
    mk = [(math.sin(math.pi * i / 24) * 4.2 * (1 - 0.18 * max(0, -math.cos(math.pi * i / 24))), 5.6 * math.cos(math.pi * i / 24)) for i in range(48)]
    mkobj('lg_mask', [V((x, 14, z + 0.4)) for x, z in mk], [tuple(range(len(mk)))], emis('lg_maskc', '#8a8e98', alpha=0.18), nofs=True, recalc=False)
    for sd in (-1, 1):
        eye = [(sd * 1.6 + 1.1 * math.cos(math.pi * i / 10), 1.4 + 0.42 * math.sin(math.pi * i / 10) * (1 if i <= 10 else -1)) for i in range(11)] + [(sd * 1.6 + 1.1 * math.cos(math.pi * i / 10), 1.4 - 0.42 * math.sin(math.pi * i / 10)) for i in range(9, 0, -1)]
        mkobj('lg_meye%d' % sd, [V((x, 13.9, z)) for x, z in eye], [tuple(range(len(eye)))], emis('lg_meyec', '#3a3e48', alpha=0.3), nofs=True, recalc=False)
    layer('mid')
    big = [(-9.5, 4.8, 3.2, 26, '#9a6a34'), (9.8, -4.6, 3.6, 28, '#a87a3a'), (-8.4, -5.6, 2.2, 18, '#6a6a70'), (8.6, 5.4, 2.0, 16, '#7a5a3a'), (-13, 0, 2.6, 20, '#5a5a62'), (13.5, 1.4, 2.4, 18, '#8a5a30')]
    for k, (x, z, R, t, col) in enumerate(big): gear('lg_g%d' % k, (x, 2.6, z), R, teeth=t, th=0.3, col=col, rot=0.1 * k, spokes=6)
    for k, (x, z, R) in enumerate(((-5.6, 6.6, 1.2), (5.4, -6.8, 1.4), (-5.0, -6.4, 1.0), (5.8, 6.8, 1.0), (-11.5, -3.5, 1.1), (11.6, 3.0, 0.9))):
        gear('lg_s%d' % k, (x, 2.3, z), R, teeth=10, th=0.25, col=('#c8a050', '#b88a40', '#9a9aa0')[k % 3], rot=0.3 * k, spokes=4)
    pipe('lg_p1', [(-15, 2.4, 2.2), (-6.5, 2.4, 2.2), (-6.5, 2.4, 8.5)], r=0.28, col='#7a5a3a')
    pipe('lg_p2', [(15, 2.4, -2.4), (6.6, 2.4, -2.4), (6.6, 2.4, -8.5)], r=0.28, col='#7a5a3a')
    for k, (x, z) in enumerate(((-6.5, 3.6), (6.6, -3.8))):
        cyl('lg_gauge%d' % k, (x, 2.2, z), (x, 2.0, z), 0.7, 0.7, m_gold('#c8a050'), seg=28)
        disc('lg_gface%d' % k, (x, 1.98, z), 0.58, toon('lg_gf', '#f0e8d0', hthr=1), seg=28, rot=(D(90), 0, 0))
        box('lg_gneedle%d' % k, (x, 1.95, z), (0.04, 0.01, 0.5), emis('lg_needle', '#8a1a1a')); piv(OBJS[-1], V((x, 1.95, z))).rotation_euler = (0, D(40 - 80 * k), 0)
    vs = []; f = []; n = 30 * 4; R0, R1 = 3.4, 4.0
    for i in range(n):
        a = 2 * math.pi * i / n; rr = R1 + (0.35 if i % 4 in (1, 2) else 0)
        for (r_, y) in ((R0, 2.2), (rr, 2.2), (R0, 2.6), (rr, 2.6)): vs.append(V((r_ * math.cos(a), y, r_ * math.sin(a))))
    for i in range(n):
        j = (i + 1) % n; a, b = 4 * i, 4 * j
        f += [(a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3), (a + 1, a + 3, b + 3, b + 1), (a, b, b + 2, a + 2)]
    mkobj('lg_ring', vs, f, toon('lg_ringc', '#8a6a3a', thr=0.42, hthr=1, nz=0.06), recalc=True)
    torus('lg_ringin', (0, 2.15, 0), 3.4, 0.08, m_gold('#c8a050'), seg=64, rs=4, rot=(D(90), 0, 0))
    mfog = toon('lg_fog', '#7a7e88', shade='#5a5e68', nz=0.15, nsc=0.6, hthr=1, thr=0.38)
    for k, (x, z, s) in enumerate(((-6, -6.2, 2.4), (6, -6.4, 2.6), (-11, -5.2, 2.2), (11, -5.6, 2.4))):
        cloud('lg_fc%d' % k, (x, 1.0, z), s, mfog, seed=k + 900, n=7, flat=0.5); NOFS.objects.link(OBJS[-1])
    layer('fg')
    for sd in (-1, 1):
        pipe('lg_fpipe%d' % sd, [(sd * 6.5, -3.5, -3.8), (sd * 4.8, -3.5, -2.0), (sd * 4.3, -3.2, -2.0)], r=0.32, col='#6a4a2a')
        cyl('lg_fmouth%d' % sd, (sd * 4.35, -3.25, -2.0), (sd * 4.05, -3.1, -2.0), 0.45, 0.5, toon('pipe_#6a4a2a', '#6a4a2a', hthr=1), seg=16)
        disc('lg_fhole%d' % sd, (sd * 4.03, -3.09, -2.0), 0.38, emis('lg_fhc', '#140e0a'), seg=20, rot=(0, D(90 * sd), 0), nofs=True)
        mst = toon('lg_steam', '#c8cad0', shade='#9a9ca4', nz=0.12, nsc=0.6, hthr=1, thr=0.3)
        for q in range(3): cloud('lg_fst%d_%d' % (sd, q), (sd * (3.7 - 0.6 * q), -3.0, -1.8 + 0.35 * q), 0.4 + 0.2 * q, mst, seed=q + 940 + sd, n=5, flat=0.7); NOFS.objects.link(OBJS[-1])

def sc_tingen_room():
    """克莱恩廷根旧屋（夜）：左侧书桌（台灯亮、摊开笔记、立着的合影相框、墨水羽毛笔）、后墙书架与小窗（窗外廷根夜雾）、右侧衣帽架挂风衣礼帽、窄床一角。人物站位中央偏右 y≈0；前景左下椅背。"""
    camera((0, -6.2, 1.55), (0, 4, 1.45), lens=26)
    room('tr', W=4.6, Y1=3.6, Y0=-8, H=3.3, paper='#4a4a3a', stripe=0.3, dado='#3a2a1e', floor='#3a2a1e', ceil='#2a2620', cornice='#b8ae98', dado_h=0.9)
    layer('far')
    j = grp(); curtain_window('tr_win', (0, 0, 0), w=1.0, h=1.3, glass='#2a3a58', drape_col='#5a4a3a', gilt='#7a6a4a', frame='#c8c0b0', panes=(2, 2), valance=False, frost=False)
    grp_xf(j, Matrix.Translation((0.6, 3.58, 1.95)))
    for k in range(2): halo('tr_fogw%d' % k, (0.6 + 0.3 * k, 3.5, 1.9), 0.5, '#8a9ab8', 0.25, 1.6)
    bc = V((-1.6, 3.2, 0)); mw = m_wood('#3a2618')
    box('tr_shf', bc + V((0, 0, 1.1)), (1.4, 0.4, 2.2), mw)
    rnd = random.Random(4)
    for sh in range(4):
        z = 0.3 + sh * 0.5; x = -0.6
        box('tr_shb%d' % sh, bc + V((0, -0.05, z - 0.04)), (1.3, 0.36, 0.04), toon('wood_dk', '#2a1a10', hthr=1))
        while x < 0.55:
            w = rnd.uniform(0.05, 0.11); h = rnd.uniform(0.28, 0.42); ci = rnd.randint(0, 4)
            box('tr_bk%d_%.2f' % (sh, x), bc + V((x + w / 2, -0.12, z + h / 2)), (w, 0.26, h), toon('book_%d' % ci, ('#5a2a22', '#2a3a4a', '#4a4a2a', '#6a5a3a', '#3a2a3a')[ci], hthr=1))
            x += w + 0.01
    portrait('tr_pt', (2.2, 3.52, 2.0), w=0.45, h=0.56, bg='#3a3428', coat='#2a2a2a')
    layer('mid')
    dc = V((-2.6, 1.4, 0)); md = m_wood('#4a2e1c')
    box('tr_desk', dc + V((0, 0, 0.76)), (1.7, 0.9, 0.07), toon('desktop', '#4a2e1c', nz=0.06, hthr=1, lines=('X', 4, 0.04, 0.3)))
    box('tr_drw', dc + V((0.45, -0.02, 0.55)), (0.7, 0.85, 0.36), md)
    box('tr_drwf', dc + V((0.45, -0.45, 0.55)), (0.62, 0.02, 0.28), toon('woodp', '#3a2214', hthr=1))
    for i in (-1, 1): box('tr_leg%d' % i, dc + V((i * 0.78, -0.38, 0.36)), (0.07, 0.07, 0.72), md)
    lathe('tr_lamp', dc + V((-0.45, 0.2, 0.8)), [(0.11, 0), (0.13, 0.04), (0.05, 0.08), (0.04, 0.28), (0.1, 0.32), (0.12, 0.4), (0.08, 0.46), (0.0, 0.46)], toon('brass', '#9a7a40', thr=0.45, hthr=1), seg=14)
    lathe('tr_lampg', dc + V((-0.45, 0.2, 1.26)), [(0.08, 0), (0.1, 0.1), (0.06, 0.26), (0.0, 0.28)], emis('tr_lampglass', '#ffe0a0', alpha=0.85), seg=14)
    flame('tr_lampf', dc + V((-0.45, 0.2, 1.28)), 0.08, 0.03, seed=8, halo_r=1.4, halo_col='#ffb860', tongues=1)
    for sd in (-1, 1):
        mkobj('tr_note%d' % sd, [dc + V((0.1 + 0.26 * (sd > 0) - 0.26, -0.25, 0.805)), dc + V((0.1 + 0.26 * (sd > 0), -0.25, 0.805)), dc + V((0.1 + 0.26 * (sd > 0), 0.08, 0.805)), dc + V((0.1 + 0.26 * (sd > 0) - 0.26, 0.08, 0.805))],
              [(0, 1, 2, 3)], toon('notep', '#e8dcc0', hthr=1), recalc=False)
    j = grp()  # 立着的合影相框
    box('tr_frame', (0, 0, 0.13), (0.34, 0.03, 0.26), m_wood('#2a1a10'))
    box('tr_photo', (0, -0.017, 0.13), (0.28, 0.005, 0.2), emis('tr_ph', '#a88e66'))
    for q in range(5): disc('tr_phh%d' % q, (-0.1 + 0.05 * q, -0.021, 0.17 + 0.01 * (q % 2)), 0.012, emis('tr_phd', '#4a3a28'), seg=8, rot=(D(90), 0, 0), nofs=True)
    box('tr_phb', (0, -0.021, 0.1), (0.24, 0.002, 0.08), emis('tr_phd', '#4a3a28'))
    grp_xf(j, M_at(dc + V((0.45, 0.2, 0.8)), D(-12)))
    lathe('tr_ink', dc + V((0.7, 0.25, 0.8)), [(0.04, 0), (0.05, 0.05), (0.025, 0.08), (0.0, 0.09)], toon('inkw', '#1a1e2a', hthr=1), seg=10)
    ribbon('tr_quill', [dc + V((0.7 + 0.03 * t, 0.25 + 0.02 * t, 0.85 + 0.25 * t)) for t in [i / 6 for i in range(7)]], 0.045, toon('quill', '#e8e0d0', hthr=1))
    for k in range(3): box('tr_book%d' % k, dc + V((-0.1, 0.25, 0.83 + 0.06 * k)), (0.4 - 0.03 * k, 0.3, 0.055), toon('tdb_%d' % k, ('#5a2a22', '#2a3a4a', '#6a5a3a')[k], hthr=1), rot=0.1 * k)
    hat_stand('tr_hat', (3.0, 1.6, 0))
    box('tr_bed', (3.6, 3.0, 0.4), (1.2, 2.0, 0.3), toon('td_bedq', '#5a5a4a', nz=0.2, hthr=1, lines=('X', 2.0, 0.1, 0.5)), bevel=0.05)
    rug('tr_rug', (0.4, 0.8, 0), 3.2, 2.4, field='#4a2a22', border='#8a6a3a', inner='#2a2a3a')
    layer('fg')
    yf = -4.4; mw2 = m_wood('#3a2416')
    j = grp()
    box('tr_cb', (0, 0, 1.0), (0.9, 0.08, 0.7), mw2)
    for sd in (-1, 1): box('tr_cp%d' % sd, (sd * 0.42, 0, 0.5), (0.08, 0.08, 1.5), mw2)
    for q in range(3): box('tr_cs%d' % q, (-0.25 + 0.25 * q, 0, 0.45), (0.05, 0.05, 0.4), mw2)
    grp_xf(j, M_at((edge(-0.72, yf), yf, -0.9), D(14)))

def sc_altar_top():
    """祭坛上方（仰视）：四方巨链自黑暗穹顶垂下汇于中央镣环，倒吊人剪影悬于画面中上（≈ x0.5 / y0.38），红光自下逆照、光柱上冲，浮灰余烬。前景近景巨链环。"""
    camera((0, 0.5, 1.0), (0, 7.0, 6.6), lens=24)
    layer('far')
    ms = m_stone('#2e2628', ax='XZ', w=1.2, h=0.6, name='at_stone')
    box('at_bw', (0, 11, 9), (30, 0.5, 18), ms)
    box('at_ceil', (0, 4, 16), (30, 20, 0.5), m_stone('#241e20', ax='XY', w=1.2, h=1.2, name='at_ceilst'))
    for sd in (-1, 1): box('at_sw%d' % sd, (sd * 10, 4, 9), (0.5, 20, 18), m_stone('#2a2224', ax='YZ', w=1.2, h=0.6, name='at_swst'))
    for k in range(5):
        y = 0 + k * 2.5; pts = [V((9.8 * math.cos(math.pi * i / 14), y, 9 + 6.5 * math.sin(math.pi * i / 14))) for i in range(15)]
        for i in range(14): cyl('at_rib%d_%d' % (k, i), pts[i], pts[i + 1], 0.22, 0.22, toon('at_ribc', '#1e1618', hthr=1), seg=6, smooth=False)
    layer('mid')
    hub = V((0, 7.0, 6.2))
    for k, p in enumerate(((-9, 10, 15), (9, 10, 15), (-9, 2, 14.5), (9, 2, 14.5), (-5, 11, 16), (5, 11, 16))):
        q = hub + (V(p) - hub).normalized() * 1.0
        chain('at_ch%d' % k, p, q, link=0.6, r=0.08, col='#2a2426', sag=0.5)
    chain('at_chtop', (0, 7.0, 16), (0, 7.0, 7.7), link=0.6, r=0.08, col='#2a2426')
    torus('at_shackle', hub + V((0, 0, 1.4)), 0.35, 0.07, toon('chain_#2a2426', '#2a2426', hthr=1), seg=24, rs=4, rot=(D(90), 0, 0))
    torus('at_hubring', hub + V((0, 0, 1.0)), 0.9, 0.09, toon('chain_#2a2426', '#2a2426', hthr=1), seg=36, rs=5, rot=(0, 0, 0))
    light_beam('at_beam', (0, 7.2, 2.0), (0, 7.2, 15), 1.0, '#ff5a3a', alpha=0.2)
    light_beam('at_beam2', (0, 7.2, 2.0), (0, 7.2, 15), 0.45, '#ffa080', alpha=0.18)
    halo('at_redh', (0, 6.5, 4.5), 6.5, '#ff2a18', 0.32, 1.6)
    box('at_altop', (0, 7.0, 1.9), (2.9, 1.5, 0.12), toon('aa_altt', '#2a1416', hthr=1))
    for k in range(6): candle('at_cd%d' % k, (-1.2 + k * 0.48, 7.4, 1.96), h=0.35, r=0.045, col='#5a0c10', gold='#3a2a24', seed=k + 30, halo_r=0.5)
    layer('fg')
    yf = 1.8
    chain('at_fch', (edge(-1.05, yf + 1.5), yf + 1.5, 7.5), (edge(-0.55, yf + 1.5), yf + 1.5, 1.0), link=0.5, r=0.07, col='#1a1416', sag=0.6)
    chain('at_fch2', (edge(1.1, yf + 2), yf + 2, 8.5), (edge(0.7, yf + 2), yf + 2, 0.6), link=0.5, r=0.07, col='#1a1416', sag=0.4)

def sc_puppet_theatre():
    """罗萨戈傀儡剧场：观众席通道看向小舞台——暗红天鹅绒大幕与垂幔、金色台口、台上横梁悬挂一排关节木偶（提线）、顶光一束打在台中，两侧暗红座椅排。中央通道留双方对峙/倒地位。前景台口雕花金柱 + 顶垂幔。"""
    camera((0, -9, 1.7), (0, 8, 2.5), lens=24)
    layer('far')
    box('pt_bw', (0, 12, 5), (24, 0.4, 10), toon('pt_bwc', '#140608', hthr=1))
    md = toon('pt_vel', '#5a0c14', lines=('X', 3.6, 0.2, 0.55), nz=0.1, hthr=1)
    drape('pt_back', -5.5, 5.5, 6.5, 1.2, 10.5, toon('pt_velb', '#3a080c', lines=('X', 3.0, 0.2, 0.55), hthr=1), folds=18)
    layer('mid')
    box('pt_floor', (0, 0, -0.1), (30, 30, 0.2), m_floor('#2a1a14', ax='YX', w=2.0, h=0.25), nofs=True)
    box('pt_stage', (0, 8.5, 0.6), (12, 4.5, 1.2), m_floor('#4a2c1a', ax='XY', w=1.8, h=0.2))
    box('pt_stagef', (0, 6.22, 0.6), (12, 0.06, 1.2), toon('pt_apron', '#2a1210', hthr=1, lines=('X', 2, 0.06, 0.5)))
    mg = m_gold('#b8903a')
    for sd in (-1, 1):
        box('pt_pros%d' % sd, (sd * 5.6, 6.3, 3.6), (1.0, 0.5, 7.2), toon('pt_prc', '#3a1a14', hthr=1))
        for q in range(5): sphere('pt_orn%d_%d' % (sd, q), (sd * 5.6, 6.0, 1.6 + q * 1.2), 0.22, mg, sc=(1.2, 0.4, 1.0), sub=1)
        drape('pt_cur%d' % sd, sd * 5.4, sd * 2.8, 6.6, 1.2, 6.5, md, side_gather=0.55, folds=8)
    box('pt_prtop', (0, 6.3, 7.0), (12.2, 0.5, 1.0), toon('pt_prc', '#3a1a14', hthr=1))
    for q in range(9): sphere('pt_ornt%d' % q, (-4.8 + q * 1.2, 6.02, 7.0), 0.2, mg, sc=(1.3, 0.4, 0.8), sub=1)
    swag('pt_swag', (-5.2, 6.0, 6.5), (5.2, 6.0, 6.5), 0.9, 0.7, md)
    for k in range(2): box('pt_beam%d' % k, (0, 8.0 + 1.6 * k, 5.6 + 0.3 * k), (10, 0.25, 0.25), m_wood('#2a1a10'))
    cols = ['#5a1a1e', '#1e2a3a', '#4a3a1a', '#2a2a2a', '#5a1a1e', '#3a1a3a', '#1e2a3a']
    for k in range(7):
        marionette('pt_mar%d' % k, (-3.6 + k * 1.2, 8.0 + (k % 2) * 1.6, 4.6 - 0.25 * (k % 3)), s=0.9 + 0.1 * (k % 2), col='#a88a64', cloth=cols[k], tilt=D(8 * ((k % 3) - 1)), top=1.1)
    light_beam('pt_spot', (0, 7.5, 9.5), (0, 8.2, 1.25), 1.8, '#ffe0b0', alpha=0.16)
    disc('pt_spotf', (0, 8.2, 1.21), 1.6, emis('pt_spotc', '#c89070', alpha=0.35), seg=32, nofs=True)
    for sd in (-1, 1):
        for r in range(4):
            for q in range(4):
                x = sd * (2.2 + q * 0.75); y = -3.0 + r * 1.5
                j = grp()
                box('pt_seat%d_%d_%d' % (sd, r, q), (0, 0, 0.45), (0.6, 0.55, 0.12), toon('pt_seatc', '#6a1018', hthr=1))
                box('pt_seatb%d_%d_%d' % (sd, r, q), (0, 0.27, 0.8), (0.6, 0.08, 0.7), toon('pt_seatc', '#6a1018', hthr=1))
                grp_xf(j, Matrix.Translation((x, y, 0)))
    layer('fg')
    yf = -6.0
    for sd in (-1, 1):
        x = edge(sd * 1.0, yf)
        box('pt_fcol%d' % sd, (x, yf, 3.0), (0.9, 0.5, 9.0), toon('pt_prc', '#3a1a14', hthr=1))
        for q in range(6): sphere('pt_forn%d_%d' % (sd, q), (x - sd * 0.45, yf - 0.1, -0.5 + q * 1.1), 0.24, mg, sc=(0.5, 0.5, 1.1), sub=1)
    swag('pt_fswag', (edge(-1.2, yf), yf, 4.6), (edge(1.2, yf), yf, 4.6), 0.8, 0.9, md)

def sc_dark_alley():
    """贝克兰德暗巷（血肉怪物异变）：两侧熏黑湿砖高墙夹窄巷、墙上铁管落水管与小铁窗、中央排水沟积水反光、杂物（破木箱/垃圾桶/麻袋）、巷尾雾中一盏昏黄壁灯逆光。中央留人。前景破箱。"""
    camera((0, -7.5, 1.6), (0, 20, 2.0), lens=24)
    layer('far')
    box('da_endw', (0, 24, 6), (12, 0.4, 12), m_brick('#3a2a24', name='da_brk_end'))
    box('da_endgap', (0.6, 23.7, 2.4), (2.0, 0.1, 4.8), emis('da_gapc', '#6a5444', fog=True))
    layer('mid')
    box('da_floor', (0, 8, -0.06), (4.2, 40, 0.12), m_cobble('#2e2a26', w=0.32, h=0.22), nofs=True)
    box('da_gutter', (0, 8, 0.002), (0.3, 40, 0.01), toon('da_gut', '#201c1a'), nofs=True)
    for k in range(3): puddle('da_pud%d' % k, ((-1) ** k * 0.5, 2 + k * 5, 0), 0.6, 0.9, col='#3a302a', hi='#8a6a50', seed=k + 20)
    for sd in (-1, 1):
        box('da_wall%d' % sd, (sd * 2.3, 8, 6), (0.4, 40, 12), m_brick(('#3a2a24', '#34262a')[sd > 0], ax='YZ', name='da_brk%d' % sd))
        for k in range(3):
            j = grp(); window('da_win%d_%d' % (sd, k), 0.7, 0.9, ('#2a2420', '#6a4a30')[k == 1 and sd > 0], frame='#4a4440', panes=(2, 2), sill='#3a3632', lintel='#3a3632', glass_fog=True)
            grp_xf(j, Matrix.Translation((sd * 2.08, 3 + k * 6, 3.2 + (k % 2) * 2.6)) @ Matrix.Rotation(D(90 * sd), 4, 'Z'))
        pipe('da_pipe%d' % sd, [(sd * 2.0, 2 + 5 * (sd > 0), 9), (sd * 2.0, 2 + 5 * (sd > 0), 0.3), (sd * 1.8, 2 + 5 * (sd > 0), 0.1)], r=0.08, col='#2a2a2c', flange=False)
    for k in range(6): cyl('da_line%d' % k, (-2.1, 4 + k * 3, 6 + (k % 2)), (2.1, 4.4 + k * 3, 6.3 + (k % 2)), 0.01, 0.01, toon('rope', '#4a4038'), seg=4, smooth=False)
    for k, (x, y, s) in enumerate(((-1.5, 4.5, 0.6), (-1.6, 5.1, 0.45), (1.5, 9.0, 0.55), (1.4, 14.0, 0.5))): crate('da_cr%d' % k, (x, y, 0), s, rot=0.3 * k, col='#3a2c20')
    lathe('da_bin', (1.5, 3.0, 0), [(0.3, 0), (0.34, 0.8), (0.36, 0.82), (0.0, 0.84)], toon('da_binc', '#3a3c3a', hthr=1, lines=('Z', 6, 0.05, 0.5)), seg=16)
    sphere('da_sack', (-1.4, 8.0, 0.25), 0.35, toon('sack', '#5a4a3a', nz=0.3, hthr=1), sc=(1.3, 0.9, 0.7), sub=2, disp=0.2, seed=8)
    lc = V((1.45, 16, 3.6))
    cyl('da_brk', (2.1, 16, 4.0), lc + V((0, 0, 0.4)), 0.03, 0.03, m_iron(), seg=6)
    lathe('da_lampg', lc, [(0.1, 0), (0.18, 0.35), (0.0, 0.35)], emis('da_lampgl', '#ffc890'), seg=4, smooth=False, rot=D(45))
    lathe('da_lampc', lc + V((0, 0, 0.34)), [(0.24, 0), (0.0, 0.2)], m_iron(), seg=4, smooth=False, rot=D(45))
    halo('da_lamph', lc + V((0, -0.4, 0.15)), 2.4, '#ffa060', 0.5, 2.2)
    for k in range(3): halo('da_fogh%d' % k, (0.4, 14 + k * 3, 2.5 + k * 0.4), 4.5, '#b07a5a', 0.2, 1.6)
    halo('da_endglow', (0.6, 23.4, 3.0), 5.0, '#c08a64', 0.3, 1.5)
    layer('fg')
    yf = -5.0
    for k in range(3): crate('da_fcr%d' % k, (edge(-0.8, yf) + 0.5 * k, yf + 0.3 * k, -0.6 + (0.65 if k == 2 else 0)), 0.7, rot=0.2 * k, col='#2e2418')
    box('da_fplank', (edge(0.9, yf), yf, -0.2), (0.14, 0.08, 1.6), m_wood('#3a2a1c'), rot=0.0)
    piv(OBJS[-1]).rotation_euler = (0, D(-14), 0)

def sc_film_card():
    """老放映室 / 胶片字幕卡底：黑暗房间、右侧台上老式放映机（双片盘）射出斜向光束（掠过画面上方）、左下桌角摞胶片盘与片盒、后墙暗幕；中央大块留黑放插入道具/字卡。前景片门框（圆角暗边 + 两侧齿孔条）。"""
    camera((0, -6, 1.5), (0, 4, 1.4), lens=30)
    layer('far')
    box('fc_bw', (0, 5, 3), (20, 0.3, 8), toon('fc_curt', '#100e0c', lines=('X', 2.5, 0.25, 0.6), hthr=1))
    box('fc_scr', (-2.4, 4.8, 2.4), (2.6, 0.05, 1.7), emis('fc_scrc', '#2a2620'))
    layer('mid')
    box('fc_floor', (0, 0, -0.1), (20, 14, 0.2), m_floor('#14100c', ax='YX'), nofs=True)
    tc = V((2.5, 1.6, 0)); mw = m_wood('#2a1a10')
    box('fc_tab', tc + V((0, 0, 0.8)), (1.6, 1.0, 0.07), mw)
    for i in (-1, 1):
        for jj in (-1, 1): box('fc_tl%d%d' % (i, jj), tc + V((i * 0.7, jj * 0.4, 0.4)), (0.07, 0.07, 0.8), mw)
    mp = toon('fc_proj', '#2a2a2e', hthr=0.9); mm = m_gold('#9a8050')
    box('fc_pbody', tc + V((0, 0, 1.15)), (0.8, 0.4, 0.6), mp, bevel=0.03)
    cyl('fc_plens', tc + V((-0.4, 0, 1.2)), tc + V((-0.75, 0, 1.2)), 0.1, 0.12, mp, seg=16)
    disc('fc_pglass', tc + V((-0.76, 0, 1.2)), 0.1, emis('fc_pgl', '#fff4d0'), seg=20, rot=(0, D(-90), 0), nofs=True)
    for k, dx in enumerate((-0.3, 0.35)):
        cyl('fc_reel%d' % k, tc + V((dx, -0.05, 1.85)), tc + V((dx, 0.05, 1.85)), 0.42, 0.42, mp, seg=28)
        for q in range(5):
            a = 2 * math.pi * q / 5; disc('fc_rh%d_%d' % (k, q), tc + V((dx + 0.22 * math.cos(a), -0.06, 1.85 + 0.22 * math.sin(a))), 0.08, emis('fc_rhc', '#0a0908'), seg=12, rot=(D(90), 0, 0), nofs=True)
        cyl('fc_arm%d' % k, tc + V((dx * 0.6, 0, 1.45)), tc + V((dx, 0, 1.85)), 0.03, 0.03, mm, seg=6)
    cyl('fc_crank', tc + V((0.42, -0.1, 1.1)), tc + V((0.6, -0.25, 1.0)), 0.025, 0.025, mm, seg=6)
    light_beam('fc_beam', tc + V((-0.8, 0, 1.2)), (-2.4, 4.7, 2.4), 0.9, '#fff0c8', alpha=0.1)
    light_beam('fc_beam2', tc + V((-0.8, 0, 1.2)), (-2.4, 4.7, 2.4), 0.4, '#fff8e0', alpha=0.1)
    halo('fc_ph', tc + V((-0.9, -0.2, 1.2)), 0.8, '#fff0c8', 0.35, 2.0)
    rc = V((-3.4, 0.8, 0))
    box('fc_tab2', rc + V((0, 0, 0.75)), (1.4, 0.9, 0.07), mw)
    for k in range(4): cyl('fc_can%d' % k, rc + V((0.1 * (k % 2), 0, 0.79 + 0.07 * k)), rc + V((0.1 * (k % 2), 0, 0.85 + 0.07 * k)), 0.34, 0.34, toon('fc_canc', ('#3a3a3e', '#5a3a22')[k % 2], hthr=0.9), seg=24)
    cyl('fc_reelx', rc + V((-0.45, 0.25, 0.79)), rc + V((-0.45, 0.25, 0.83)), 0.28, 0.28, toon('fc_film', '#2a1e14', hthr=1, lines=('X', 30, 0.2, 0.4)), seg=24)
    layer('fg')
    yf = -4.6
    hv = edge(1.0, yf) * 0.8; vv = hv * 0.5625; zc = 1.49
    for sd in (-1, 1):
        box('fc_gate%d' % sd, (sd * hv * 1.05, yf, zc), (hv * 0.5, 0.05, vv * 3.0), toon('fc_gatec', '#0a0908', hthr=1))
        for q in range(9): box('fc_sp%d_%d' % (sd, q), (sd * hv * 0.89, yf - 0.03, zc - vv * 0.92 + q * vv * 0.23), (hv * 0.045, 0.02, vv * 0.1), emis('fc_spc', '#3a342a'), nofs=True)
        box('fc_gateh%d' % sd, (0, yf, zc + sd * vv * 1.08), (hv * 2.6, 0.05, vv * 0.3), toon('fc_gatec', '#0a0908', hthr=1))

SCENES.update(slum_street=sc_slum_street, backlund_city=sc_backlund_city, tingen_room=sc_tingen_room, station=sc_station, train=sc_train,
              fog_street=sc_fog_street, dark_alley=sc_dark_alley, aurora_altar=sc_aurora_altar, altar_top=sc_altar_top, palace_hall=sc_palace_hall,
              puppet_theatre=sc_puppet_theatre, gothic_parlor=sc_gothic_parlor, redglove_cellar=sc_redglove_cellar, cemetery=sc_cemetery, duel_fog=sc_duel_fog,
              logo_bg=sc_logo_bg, film_card=sc_film_card)
