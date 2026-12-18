# xs_scene_sets.py — 12 景布景（由 xs_scene.py exec 载入，共享其全局函数）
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

# ======================= 12 景 =======================
def sc_battlefield():
    camera((0, -15, 2.2), (0, 20, 2.6), lens=28)
    layer('far')
    mtn_layers('bfm', [(320, 60, '#3a2030', 11, -500, 500), (200, 34, '#2a1626', 12, -320, 320), (120, 16, '#22101e', 13, -200, 200)])
    for k, (x, y, s) in enumerate(((-60, 140, 5), (-25, 130, 4), (30, 150, 6), (70, 120, 4), (105, 160, 5), (-95, 170, 5))):
        flame('bff%d' % k, (x, y, 2), s, s * 0.5, seed=k, halo_r=s * 3.5, halo_col='#ff6a2a')
        cloud('bfsm%d' % k, (x + 8, y + 10, s + 22), 9 + s, toon('smoke', '#3a2430', nz=0.25, nsc=0.05, thr=0.6, hthr=1), seed=k, n=6, flat=1.4, spread=0.7)
    cloud('bfcl0', (-60, 260, 70), 40, toon('cl_bf', '#5a2a3a', nz=0.2, nsc=0.03, thr=0.58, hthr=1), seed=3, n=9, flat=0.35)
    cloud('bfcl1', (90, 280, 85), 50, toon('cl_bf', '#5a2a3a'), seed=4, n=9, flat=0.35)
    layer('mid')
    ground('bfg', '#4a3036', amp=0.8)
    for k in range(10):
        x = random.Random(k).uniform(-30, 30); y = random.Random(k + 50).uniform(10, 60)
        if abs(x) < 4 and y < 15: x += 8
        spear('bfsp%d' % k, (x, y, 0), (random.Random(k).uniform(-0.6, 0.6), random.Random(k + 1).uniform(-0.3, 0.3), 1), random.Random(k).uniform(2.2, 3.2))
    for k in range(7):
        rr = random.Random(k + 9); rock('bfr%d' % k, (rr.uniform(-28, 28), rr.uniform(6, 50), 0), rr.uniform(0.6, 1.6), toon('bfrock', '#5a4a52', thr=0.45), seed=k)
    # 燃烧的残寨
    palisade('bfpal', (6, 20, 0), (22, 26, 0), 3.0, col='#3a2620', n=14, seed=2)
    flame('bfbig', (12, 22, 0), 6.5, 3.4, seed=7, halo_r=11, lean=0.6)
    flame('bfbig2', (18, 25, 0), 4.5, 2.4, seed=8, halo_r=8)
    banner('bfban0', (-9, 14, 0), 4.5, 1.2, 2.0, '#8a2a2a', seed=1)
    banner('bfban1', (-14, 30, 0), 5, 1.3, 2.2, '#2a2a3a', seed=2)
    ob = OBJS[-1]; ob.rotation_euler = (0, D(24), 0)
    dead_tree('bfdt', (-20, 26, 0), 9, 3, col='#2a1a20')
    flame('bfmid', (-6, 30, 0), 2.5, 1.2, seed=11)
    grass('bfgr', (0, 8, 0), (14, 3), 160, 0.6, '#5a3a30', seed=1)
    layer('fg')
    y = -7.5
    rock('bffr0', (edge(-0.95, y), y, -0.8), 2.0, toon('bfrockfg', '#3a2a30', thr=0.5, glow=False), seed=21)
    spear('bffsp0', (edge(-0.82, y), y - 0.3, 0), (0.35, 0.1, 1), 5.2)
    spear('bffsp1', (edge(-0.68, y), y - 0.5, 0), (-0.25, -0.1, 1), 4.4)
    banner('bffban', (edge(-0.98, y), y + 0.2, 0), 6.5, 1.0, 1.8, '#5a1a1a', seed=9)
    grass('bffgr', (edge(-0.8, y), y, 0), (1.6, 0.6), 60, 1.2, '#2a1a1c', seed=3, lean=0.4)
    flame('bfffl', (edge(0.86, y), y, 0), 1.7, 0.55, seed=31, halo_r=2.4)
    torus('bffwheel', (edge(0.72, y), y + 0.4, 0.6), 0.65, 0.08, toon('log', '#5a3a26'), seg=24, rs=6, rot=(D(80), D(20), 0))
    for k in range(6):
        cyl('bffsk%d' % k, (edge(0.72, y), y + 0.4, 0.6), (edge(0.72, y) + math.cos(k * 1.047) * 0.6, y + 0.4, 0.6 + math.sin(k * 1.047) * 0.6), 0.05, 0.05, toon('log', '#5a3a26'), seg=5, smooth=False)

def sc_camp():
    camera((0, -14, 1.9), (0, 20, 2.4), lens=28)
    layer('far')
    mtn_layers('cpm', [(340, 70, '#3a3a6a', 21, -500, 500), (180, 26, '#2a2a52', 22, -300, 300), (100, 9, '#22224a', 23, -180, 180)])
    for k, (x, y) in enumerate(((-70, 90), (-40, 110), (55, 95), (90, 120))):
        flame('cpff%d' % k, (x, y, 0.5), 2.2, 1.0, seed=k + 40, halo_r=6, halo_col='#ff8a3a')
    for k in range(3):
        cloud('cpcl%d' % k, (-120 + k * 120, 300, 70 + k * 10), 30, toon('cl_cp', '#3a3a70', nz=0.2, nsc=0.03, thr=0.55, hthr=0.95), seed=k + 30, n=8, flat=0.3)
    layer('mid')
    ground('cpg', '#4a4a6a', amp=0.6)
    palisade('cppal', (-30, 34, 0), (30, 34, 0), 3.6, col='#4a3a30', n=48, seed=4)
    for k, (x, y, r, h) in enumerate(((-11, 18, 2.6, 4.4), (-17, 26, 2.2, 3.8), (10.5, 20, 2.8, 4.8), (18, 28, 2.4, 4.0), (-4, 30, 2.0, 3.4), (6, 32, 2.0, 3.6))):
        tent('cpt%d' % k, (x, y, 0), r, h, col=('#8a6a4a', '#7a5a44', '#9a7a5a')[k % 3], seed=k)
    campfire('cpfire', (4.5, 3.0, 0), 1.0, seed=3)
    cage('cpcage0', (-7.5, 9, 0), 1.4, 1.1, 2.2, seed=1)
    cage('cpcage1', (-10.5, 12, 0), 1.2, 1.0, 2.0, seed=2)
    # 图腾柱 + 兽骨
    mt = toon('totem', '#6a4a32', lines=('Z', 1.2, 0.2, 0.5))
    cyl('cptot', (8.5, 9, 0), (8.5, 9, 5.2), 0.3, 0.26, mt, seg=8, smooth=False)
    sphere('cpskull', (8.5, 8.8, 5.4), 0.45, toon('bone', '#e8dcc8', thr=0.45), sc=(0.9, 1, 0.8), sub=2)
    for s in (-1, 1):
        cyl('cphorn%d' % s, (8.5 + s * 0.3, 8.8, 5.6), (8.5 + s * 1.4, 8.8, 6.6), 0.12, 0.03, toon('bone', '#e8dcc8'), seg=8)
    banner('cpban', (12.5, 12, 0), 5.0, 1.1, 1.8, '#6a2a2a', seed=4)
    grass('cpgr', (0, 10, 0), (16, 5), 160, 0.5, '#4a4a5a', seed=2)
    for k in range(5):
        rr = random.Random(k + 70); rock('cpr%d' % k, (rr.uniform(-16, 16), rr.uniform(4, 25), 0), rr.uniform(0.4, 0.9), toon('cprock', '#5a5a72'), seed=k)
    layer('fg')
    y = -7.5; mt = toon('totem', '#6a4a32', lines=('Z', 1.2, 0.2, 0.5))
    mcb = toon('cage_fg', '#3a2a22', lines=('Z', 3, 0.12, 0.4))
    for i in range(3):
        x = edge(-0.98 + i * 0.13, y); cyl('cpfb%d' % i, (x, y, -1), (x + 0.05 * math.sin(i), y, 9), 0.14, 0.12, mcb, seg=8, smooth=False)
    cyl('cpfbh', (edge(-1.05, y), y - 0.1, 4.6), (edge(-0.68, y), y - 0.1, 4.5), 0.13, 0.13, mcb, seg=8, smooth=False)
    cyl('cpfbh2', (edge(-1.05, y), y - 0.1, 0.3), (edge(-0.68, y), y - 0.1, 0.4), 0.13, 0.13, mcb, seg=8, smooth=False)
    cyl('cprope0', (edge(-0.98, y), y - 0.2, 4.4), (edge(-0.86, y), y - 0.2, 4.7), 0.06, 0.06, toon('rope', '#8a7050'), seg=6)
    cyl('cpfst', (edge(0.93, y), y, -0.5), (edge(0.93, y) + 0.15, y, 1.6), 0.16, 0.13, mt, seg=8, smooth=False)
    sphere('cpfsk', (edge(0.93, y) + 0.15, y - 0.1, 1.75), 0.22, toon('bone', '#e8dcc8'), sc=(0.9, 1, 0.8), sub=2)
    grass('cpfgr', (edge(0.85, y), y, 0), (1.6, 0.6), 90, 0.7, '#2e2e40', seed=5, lean=0.5)
    grass('cpfgl', (edge(-0.7, y), y, 0), (1.2, 0.5), 50, 0.5, '#2e2e40', seed=6, lean=0.5)

def sc_lecture():
    camera((0, -11, 1.7), (0, 10, 2.4), lens=26)
    layer('far')
    # 后墙 + 大窗（窗外竹影光）
    mwall = toon('lwall', '#d8c4a0', nz=0.15, nsc=0.3)
    box('lwall', (0, 16, 4.5), (40, 0.4, 9), mwall)
    for k, x in enumerate((-12, -6, 6, 12)):
        box('lwin%d' % k, (x, 15.75, 4.6), (4.2, 0.1, 4.2), emis('lwinl', '#fff6dc'))
        cloud('lbam%d' % k, (x + 1.5, 16.6, 4.0), 1.4, emis('lbamboo', '#c8c8a0'), seed=k, n=5, flat=1.6, spread=0.5)
        ml = toon('lattice', '#6a4428')
        for i in range(7):
            u = -2.1 + 4.2 * i / 6; box('lwlv%d_%d' % (k, i), (x + u, 15.6, 4.6), (0.1, 0.12, 4.3), ml); box('lwlh%d_%d' % (k, i), (x, 15.6, 2.5 + 4.2 * i / 6), (4.3, 0.12, 0.1), ml)
        for (fx, fz, sx_, sz_) in ((0, 2.35, 4.7, 0.3), (0, 6.85, 4.7, 0.3), (-2.3, 4.6, 0.3, 4.7), (2.3, 4.6, 0.3, 4.7)):
            box('lwfr%d_%s_%s' % (k, fx, fz), (x + fx, 15.55, fz), (sx_, 0.16, sz_), ml)
    # 中堂挂轴（山水）+ 书架
    box('lscroll', (0, 15.7, 4.8), (2.6, 0.06, 4.6), toon('lsc', '#f4ecd8', thr=0.3, hthr=1))
    ridge('lscm', -1.0, 1.0, 15.6, 1.2, toon('lscink', '#5a6a70', thr=0.3, hthr=1), seed=5, depth=0.01, nx=20, base=3.0)
    OBJS[-1].scale = (1, 1, 1)
    for s in (-1, 1):
        box('lshelf%d' % s, (s * 3.0, 15.4, 3.6), (2.2, 0.8, 6.4), toon('lshelf', '#7a4a2a', lines=('Z', 0.8, 0.1, 0.6)))
        for r in range(5):
            for q in range(5):
                rr = random.Random(r * 7 + q + s); col = ('#d8c8a0', '#8a3a2a', '#3a5a7a', '#c8b080')[rr.randint(0, 3)]
                cyl('lbk%d%d%d' % (s, r, q), (s * 3.0 - 0.8 + q * 0.4, 14.95, 1.0 + r * 1.2), (s * 3.0 - 0.8 + q * 0.4, 14.95, 1.0 + r * 1.2 + 0.18), 0.15, 0.15, toon('lbk' + col, col), seg=8)
                OBJS[-1].rotation_euler = (0, 0, 0)
    box('lceil', (0, 4, 9.2), (40, 30, 0.4), toon('lceil', '#6a4430', lines=('Y', 0.5, 0.12, 0.6)))
    layer('mid')
    box('lfloor', (0, 4, -0.1), (40, 30, 0.2), toon('lfloor', '#b88a5a', lines=('X', 0.9, 0.05, 0.7), nz=0.08), nofs=True)
    # 讲台
    box('lplat', (0, 11, 0.3), (8, 4, 0.6), toon('lplat', '#8a5434', lines=('X', 0.8, 0.06, 0.6)))
    box('ltdesk', (0, 10.8, 1.0), (3.0, 1.0, 0.2), toon('ldesk', '#5a3020'))
    for s in (-1, 1):
        box('ltdl%d' % s, (s * 1.3, 10.8, 0.75), (0.15, 0.9, 0.35), toon('ldesk', '#5a3020'))
    cyl('lincense', (1.0, 10.7, 1.1), (1.0, 10.7, 1.4), 0.12, 0.16, toon('lbronze', '#8a7a4a'), seg=10)
    # 学案行列
    for r in range(3):
        for q in range(4):
            x = (-7.5, -4.2, 4.2, 7.5)[q]; y = 1 + r * 3
            box('lsd%d%d' % (r, q), (x, y, 0.45), (2.2, 0.8, 0.12), toon('ldesk2', '#6a3a24'))
            for s in (-1, 1): box('lsdl%d%d%d' % (r, q, s), (x + s * 0.95, y, 0.2), (0.12, 0.7, 0.4), toon('ldesk2', '#6a3a24'))
            cyl('lcush%d%d' % (r, q), (x, y - 0.9, 0.0), (x, y - 0.9, 0.16), 0.45, 0.42, toon('lcush', '#8a3a3a'), seg=12)
            box('lbook%d%d' % (r, q), (x - 0.3, y, 0.55), (0.6, 0.45, 0.06), toon('lsc', '#f4ecd8'))
    mp = toon('lpil', '#a8342a', nz=0.1)
    for x in (-10, 10):
        for y in (2, 9):
            cyl('lpil%d%d' % (x, y), (x, y, 0), (x, y, 9), 0.42, 0.4, mp, seg=14)
    for k, x in enumerate((-12, -6, 6, 12)):
        light_beam('lbeam%d' % k, (x, 15.4, 6.5), (x - 3, 2, 0.02), 2.0, '#fff4d0', 0.14)
    layer('fg')
    y = -5.5; mp = toon('lpil', '#a8342a', nz=0.1)
    cyl('lfpil', (edge(-0.9, y), y, -1), (edge(-0.9, y), y, 10), 0.55, 0.55, mp, seg=16)
    for s in (-1, 1):  # 帷幔
        nx, ny = 10, 14; vs = []; f = []
        for j in range(ny + 1):
            for i in range(nx + 1):
                u = i / nx; v = j / ny; x = s * (edge(1.08, y) - edge(0.5, y) * u * (0.25 + 0.75 * (1 - v) ** 1.5)); z = 7.2 - 8.5 * v
                vs.append(V((x, y + 0.6 + 0.2 * math.sin(u * 14), z)))
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
        mkobj('lcurt%d' % s, vs, f, toon('lcurt', '#b8443a', lines=('X', 2.0, 0.2, 0.35)), smooth=True)
    yd = -6.5
    box('lfdesk', (edge(0.7, yd), yd, -0.1), (2.4, 1.0, 0.14), toon('ldesk', '#5a3020'))
    cyl('lfbrush', (edge(0.58, yd), yd - 0.2, 0.02), (edge(0.75, yd), yd + 0.1, 0.0), 0.035, 0.025, toon('lbrush', '#3a2a1a'), seg=6)
    box('lfink', (edge(0.82, yd), yd, 0.03), (0.5, 0.35, 0.08), toon('link', '#222230'))
    box('lfpaper', (edge(0.66, yd), yd + 0.1, -0.02), (0.9, 0.6, 0.02), toon('lsc', '#f4ecd8'))

def sc_eastsea():
    camera((0, -12, 2.4), (0, 30, 2.6), lens=28)
    layer('far')
    water('eswat', (0, 600, 0), 1400, 590, ['#8a6a8a', '#ffb880', '#ffd8a8', '#6a5a8a'], lines_freq=0.35, wid=0.2)
    # 海上落日金光柱
    sx = (SP['sun']['x'] - 0.5) * 2
    glints('esgl', lambda y: sx * (y + 12) * 18 / 28 * 0.98, 30, 900, 520, '#fff0c0', seed=3, w=1.5)
    mtn_layers('esm', [(520, 22, '#6a5a8a', 41, -900, -150), (480, 16, '#7a5a7a', 42, 260, 900), (260, 7, '#5a4a6a', 43, -400, -120)])
    for k, (x, y, z, s) in enumerate(((-260, 700, 70, 60), (120, 760, 110, 70), (420, 720, 60, 50), (-500, 800, 130, 80), (40, 500, 40, 28))):
        cloud('escl%d' % k, (x, y, z), s, toon('cl_es', '#f0a8a0', hi='#ffe8c0', nz=0.2, nsc=0.02, thr=0.5, hthr=0.8), seed=k + 60, n=9, flat=0.3)
    layer('mid')
    water('eswat2', (0, 15, -0.02), 200, 25, ['#5a4a7a', '#8a6a8a', '#f0c0a0', '#3a3a6a'], lines_freq=1.4, wid=0.22)
    glints('esgl2', lambda y: sx * (y + 12) * 18 / 28 * 0.98, -5, 40, 120, '#ffe8b0', seed=4, w=0.9)
    grid('essand', -60, 60, -14, -1, 30, 6, lambda x, y: 0.3 + 0.08 * math.sin(x * 0.4) - 0.04 * (y + 1), toon('sand', '#d8b8a0', nz=0.15, nsc=0.3, thr=0.4), nofs=True)
    for k, (x, y, s) in enumerate(((-14, 8, 3.2), (-10, 14, 2.0), (13, 10, 3.6), (19, 18, 2.6), (-24, 22, 3.0))):
        rock('esr%d' % k, (x, y, -1.2), s, toon('esrock', '#6a5a72', thr=0.5, hthr=0.9), seed=k + 3, rough=0.45)
    # 浪沫条
    for k in range(5):  # 岸边浪沫：细弯白条
        rr = random.Random(k + 20); x0 = rr.uniform(-26, 18); y0 = rr.uniform(0.5, 4); L_ = rr.uniform(4, 9); vs = []; f = []
        for i in range(13):
            u = i / 12; x = x0 + u * L_; y = y0 + 0.4 * math.sin(u * 6 + k); w_ = 0.12 * math.sin(math.pi * u)
            vs += [V((x, y - w_, 0.03)), V((x, y + w_, 0.03))]
        f = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)]
        mkobj('esfoam%d' % k, vs, f, emis('foam', '#fff0e0'), nofs=True, recalc=False)
    for k in range(0):
        rr = random.Random(k); x = rr.uniform(-30, 30); y = rr.uniform(0, 8)
        box('esfoam%d' % k, (x, y, 0.03), (rr.uniform(3, 8), 0.25, 0.05), emis('foam', '#fff0e0'), nofs=True)
    layer('fg')
    y = -7
    rock('esfr', (edge(-0.95, y), y, -2.0), 2.8, toon('esrockfg', '#4a3a5a', thr=0.5), seed=9, rough=0.5)
    rock('esfr2', (edge(0.98, y), y, -1.6), 2.0, toon('esrockfg', '#4a3a5a'), seed=12, rough=0.45)
    grass('esfgr', (edge(-0.9, y), y, 0.5), (1.4, 0.6), 50, 1.1, '#4a3a50', seed=8, lean=0.6)
    for k in range(0):
        sphere('esspr%d' % k, (edge(0.82, y) + k * 0.35, y - 0.3, 0.6 + (k % 2) * 0.4), 0.35, emis('foam', '#fff0e0'), sc=(1.4, 1, 0.6), sub=1, smooth=False, disp=0.4, seed=k)

def sc_heaven():
    camera((0, -16, 2.6), (0, 24, 6.0), lens=26)
    layer('far')
    mcl = toon('cl_hv', '#ffffff', shade='#c8cef0', hi='#fffbea', nz=0.2, nsc=0.03, thr=0.5, hthr=0.8)
    for k in range(16):
        rr = random.Random(k + 100); x = -260 + k * 34 + rr.uniform(-10, 10); y = rr.uniform(90, 260)
        cloud('hvsea%d' % k, (x, y, -6 + rr.uniform(-2, 4)), rr.uniform(16, 28), mcl, seed=k, n=8, flat=0.32)
    for k, (x, y, s) in enumerate(((-70, 140, 0.9), (60, 170, 1.1), (-140, 230, 1.3), (150, 210, 1.0))):
        hall('hvfar%d' % k, (x, y, 4), 7 * s, 4 * s, 5 * s, tile='#d8a840', ridge='#b88a30', pillar='#c04a3a', wall='#f0e8dc', base='#f4f4f4', tiers=2, ncol=5)
        cloud('hvfc%d' % k, (x, y - 4, 2), 10 * s, mcl, seed=k + 200, n=7, flat=0.3)
    mtn_layers('hvm', [(420, 90, '#b8c8ec', 81, -600, 600)])
    layer('mid')
    # 白玉广场 + 栏杆 + 台阶 + 主殿
    mj = toon('jade', '#f0f0f4', nz=0.12, nsc=0.2, thr=0.4, lines=('Y', 0.33, 0.04, 0.8))
    box('hvplaza', (0, 14, -0.3), (40, 46, 0.6), mj)
    railing('hvrl', (-19.5, -8, 0), (-19.5, 36, 0), 1.1, toon('jade2', '#e8e8f0'), n=16)
    railing('hvrr', (19.5, -8, 0), (19.5, 36, 0), 1.1, toon('jade2', '#e8e8f0'), n=16)
    for k in range(6):
        box('hvst%d' % k, (0, 26 + k * 0.5, 0.25 + k * 0.5), (12 - k * 0.3, 1.0, 0.5), toon('jade2', '#e8e8f0'))
    box('hvstc', (0, 27.5, 1.6), (2.4, 3.4, 0.3), toon('hvroute', '#d8c8a0', nz=0.3, nsc=2))
    OBJS[-1].rotation_euler = (D(-40), 0, 0)
    hall('hvmain', (0, 38, 3.0), 13, 6, 6.5, tile='#e0b040', ridge='#c08a20', pillar='#c03a2a', wall='#f4ecdc', base='#f6f6fa', beam='#2a8a8a', tiers=2, ncol=8, plat_h=1.2)
    for s in (-1, 1):
        cyl('hvhb%d' % s, (s * 9, 18, 0), (s * 9, 18, 7.5), 0.5, 0.45, toon('huabiao', '#f0f0f4', thr=0.4), seg=12)
        box('hvhbp%d' % s, (s * 9, 18, 6.6), (2.4, 0.4, 0.5), toon('huabiao', '#f0f0f4')); OBJS[-1].rotation_euler = (0, D(s * 8), 0)
        sphere('hvhbt%d' % s, (s * 9, 18, 7.9), 0.6, toon('gold', '#e8c050', thr=0.4), sc=(1, 1, 0.8), sub=2)
        # 铜鼎
        lathe('hvding%d' % s, (s * 5.5, 16, 0), [(0.9, 0), (1.3, 0.6), (1.4, 1.6), (1.2, 1.9), (0, 1.9)], toon('bronze', '#8a8a5a', thr=0.45), seg=16)
        halo('hvdingsm%d' % s, (s * 5.5, 15.5, 3.4), 1.6, '#ffffff', 0.25, 1.5)
    # 星盘广场图案
    rune_ring('hvsr', (0, 8, 0.02), 6.0, 0.8, '#e0b860', n=28, seed=2)
    layer('fg')
    y = -8; mcl = toon('cl_hv', '#ffffff')
    for k, (fx, z, s) in enumerate(((-0.95, -2.6, 2.6), (0.95, -3.0, 3.0), (-0.6, -3.6, 1.8), (0.62, -3.7, 1.6))):
        cloud('hvfg%d' % k, (edge(fx, y), y, z), s, mcl, seed=k + 300, n=7, flat=0.45)
    x = edge(0.92, y)
    cyl('hvfgp', (x, y, -1), (x, y, 14), 0.6, 0.6, toon('lpil', '#c03a2a'), seg=16)
    lathe('hvbell', (x - 1.1, y - 0.2, 6.0), [(0.0, 0), (0.4, 0.05), (0.3, 0.65), (0.08, 0.9), (0, 0.95)], toon('bronze', '#8a8a5a'), seg=12)
    cyl('hvbellr', (x - 1.1, y - 0.2, 6.9), (x, y - 0.2, 8.2), 0.04, 0.04, toon('bronze', '#8a8a5a'), seg=6)

def sc_tower():
    camera((0, -18, 1.4), (1.0, 20, 13.5), lens=22)
    layer('far')
    mcl = toon('cl_tw', '#5a6aa8', hi='#9aaad8', nz=0.2, nsc=0.03, thr=0.55, hthr=0.86)
    for k in range(10):
        rr = random.Random(k + 400); cloud('twsea%d' % k, (-300 + k * 66, rr.uniform(180, 300), rr.uniform(-10, 0)), rr.uniform(18, 30), mcl, seed=k, n=8, flat=0.3)
    mtn_layers('twm', [(420, 120, '#2a3a74', 51, -600, 600), (260, 55, '#22306a', 52, -400, 400)])
    layer('mid')
    # 悬崖平台 + 塔
    grid('twcliff', -40, 40, -10, 60, 40, 30, lambda x, y: (0 if y < 30 else -(y - 30) * 0.6) + 0.3 * noise.noise(V((x * 0.1, y * 0.1, 0))) - (0 if abs(x) < 26 else (abs(x) - 26) * 0.9),
         toon('twrock', '#4a4a6a', nz=0.2, nsc=0.2, thr=0.45, patch=('#8a8ab0', 0.15, 0.56)), smooth=False, nofs=True)
    box('twterr', (0, 8, 0.15), (22, 18, 0.3), toon('twstone', '#8a88a0', lines=('X', 0.5, 0.05, 0.7)))
    railing('twrl', (-11, -1, 0.3), (-11, 17, 0.3), 1.0, toon('twrail', '#9a98b0'), n=10)
    zt = tower('twtower', (3, 22, 0), tiers=8, r0=3.4, th=3.2)
    for k in range(4):
        rock('twr%d' % k, ((-16, -13, 15, 19)[k], (10, 24, 6, 28)[k], 0), (2.2, 3.4, 1.8, 3.0)[k], toon('twrock2', '#3a3a5a', thr=0.5), seed=k + 6)
    # 观星碑
    box('twstele', (-6, 10, 1.8), (1.4, 0.5, 3.0), toon('twst', '#7a7894', thr=0.45))
    disc('twsteleg', (-6, 9.74, 2.6), 0.45, emis('twglyph', '#9ac8ff'), seg=24, rot=(D(90), 0, 0), nofs=True)
    layer('fg')
    y = -7
    pine('twpine', (edge(-1.12, y), y, -1), 8, 7, leaf='#1e2a48', trunk='#1a1a2a')
    railing('twfrl', (edge(0.62, y), y - 1, -0.6), (edge(1.1, y + 3), y + 3, -0.6), 1.3, toon('twrail', '#6a6890'), n=5, r=0.08)

def sc_chess():
    camera((0, -15, 5.5), (0, 14, 0.5), lens=26)
    layer('far')
    mrk = toon('chrock', '#3a3a7a', hi='#8a9ad8', nz=0.2, thr=0.5, hthr=0.86)
    for k in range(9):
        rr = random.Random(k + 500); x = rr.uniform(-160, 160); y = rr.uniform(120, 300); z = rr.uniform(-30, 60); s = rr.uniform(6, 18)
        rock('chisl%d' % k, (x, y, z), s, mrk, seed=k, rough=0.5, flatten=0.5)
        lathe('chisb%d' % k, (x, y, z + s * 0.2), [(0, -s * 1.6), (s * 0.7, -s * 0.2), (s * 0.95, 0.0)], mrk, seg=9, smooth=False)
    for k in range(5):
        rune_ring('chfr%d' % k, (random.Random(k).uniform(-200, 200), 400 + k * 40, random.Random(k + 1).uniform(20, 140)), 30 + k * 6, 3, '#5a6ad0', n=24, rot=(D(70 + k * 4), D(k * 9), 0), seed=k)
    layer('mid')
    board('chb', (0, 12, 0), 26, rot=(0, 0, 0))
    stones_on_board('chs', (0, 12, 0), 26 / 18, ('#14142a', '#f4f4ff'), 34, seed=7, r=0.55)
    for k in range(3):
        torus('chring%d' % k, (0, 16, 9 + k * 3.5), 20 + k * 4, 0.04, emis('chrg', '#8ab0ff'), seg=128, rs=6, rot=(D(8 + k * 5), D(-6 + k * 7), 0), nofs=True)
    layer('fg')
    y = -6
    sphere('chfs0', (edge(-0.85, y), y, 0.8), 1.5, toon('stone_#14142a', '#14142a', hi='#8a8ab8', hthr=0.8), sc=(1, 1, 0.45), sub=3)
    sphere('chfs1', (edge(0.85, y), y + 1, 0.6), 1.3, toon('stone_#f4f4ff', '#f4f4ff', hi='#ffffff', hthr=0.8), sc=(1, 1, 0.45), sub=3)

def sc_lake():
    camera((0, -13, 1.8), (0, 30, 2.2), lens=28)
    layer('far')
    water('lkwat', (0, 500, 0), 1200, 490, ['#b8c4d8', '#d0d8e6', '#e8eef4', '#a8b4c8'], lines_freq=0.25, wid=0.1)
    mtn_layers('lkm', [(600, 150, '#7a8cb0', 61, -900, 900), (380, 85, '#5a6e94', 62, -700, 700), (230, 42, '#4a5e80', 63, -500, 500), (140, 14, '#3e5070', 64, -260, 60)])
    # 水中倒影：山体翻转复制（淡）
    for k in range(4):
        src = bpy.data.objects.get('lkm%d' % k)
        if src:
            cp = src.copy(); cp.data = src.data.copy(); S.collection.objects.link(cp); cp.scale = (1, 1, -0.6); cp['L'] = 'far'; OBJS.append(cp)
            cp.data.materials[0] = emis('lkrefl%d' % k, cmix(['#7a8cb0', '#5a6e94', '#4a5e80', '#3e5070'][k], '#c8d4e4', 0.5), fog=True)
            NOFS.objects.link(cp)
    layer('mid')
    water('lkwat2', (0, 20, -0.05), 200, 35, ['#a8b8cc', '#c4d0e0', '#e4ecf4', '#94a4bc'], lines_freq=0.9, wid=0.12)
    grid('lkshore', -50, 50, -14, 2, 30, 8, lambda x, y: 0.25 - 0.1 * (y + 2) * 0 + 0.15 * noise.noise(V((x * 0.2, y * 0.3, 0))) - (0.4 if y > 0 else 0), toon('lkbank', '#8a9a88', nz=0.2, nsc=0.3, thr=0.42, patch=('#c8d0b8', 0.35, 0.6)), nofs=True)
    # 栈桥 + 小舟
    mw = toon('lkwood', '#7a6a5a', lines=('X', 1.5, 0.1, 0.6))
    box('lkpier', (6, 8, 0.35), (2.0, 18, 0.18), mw)
    for k in range(6):
        for s in (-1, 1): cyl('lkpp%d%d' % (k, s), (6 + s * 0.9, 0 + k * 3, -1), (6 + s * 0.9, 0 + k * 3, 0.8), 0.1, 0.1, mw, seg=6, smooth=False)
    lathe('lkboat', (10.5, 22, 0.05), [(0.0, 0), (0.6, 0.15), (0.75, 0.45), (0, 0.45)], toon('lkboat', '#6a5a4a'), seg=16, sx=3.6, sy=1.0)
    for k in range(14):
        rr = random.Random(k + 600); x = rr.uniform(-22, 20); y = rr.uniform(4, 30)
        if abs(x) < 4: continue
        disc('lklotus%d' % k, (x, y, 0.03), rr.uniform(0.5, 1.0), toon('lotus', '#6a9a7a', nz=0.1), seg=14, rot=(0, 0, rr.uniform(0, 6)))
    sphere('lkflower', (-7, 9, 0.35), 0.3, toon('lkpink', '#f0b8c8', thr=0.4), sc=(1, 1, 0.8), sub=2)
    tree_round('lkwil', (-17, 10, 0), 8, 5, leaf='#7a9a7a', trunk='#5a4a42', size=1.2)
    layer('fg')
    y = -6.5
    grass('lkreed', (edge(-0.88, y), y, 0), (1.2, 0.6), 110, 1.5, '#6a7a68', seed=9, lean=0.3)
    grass('lkreed2', (edge(0.9, y), y, 0), (1.0, 0.5), 80, 1.2, '#6a7a68', seed=10, lean=0.3)
    mw2 = toon('lkwood', '#7a6a5a'); x = edge(-0.72, y)
    cyl('lkpost', (x, y + 0.5, -0.5), (x + 0.05, y + 0.5, 1.5), 0.13, 0.11, mw2, seg=8, smooth=False)
    cyl('lkrope', (x - 0.15, y + 0.4, 1.2), (x + 0.18, y + 0.4, 1.25), 0.05, 0.05, toon('rope', '#8a7050'), seg=6)
    # 上方垂柳：几枝细枝 + 稀疏长叶
    mwl = toon('willow', '#6a8a6a', nz=0.1); top = 1.8 + (y + 13) * math.tan(D(18)) * 0.95
    rr = random.Random(42)
    for k in range(7):
        x0 = edge(0.55 + k * 0.07, y); ln = rr.uniform(1.2, 2.6)
        p0 = V((x0, y, top + 0.3)); p1 = V((x0 + rr.uniform(-0.2, 0.3), y - 0.05, top + 0.3 - ln))
        cyl('lkwb%d' % k, p0, p1, 0.02, 0.01, mwl, seg=4, smooth=False)
        vs = []; f = []
        for j in range(8):
            q = p0.lerp(p1, (j + 1) / 9 + rr.uniform(-0.03, 0.03)); sd = (-1) ** j; ll = rr.uniform(0.14, 0.22)
            b = len(vs); vs += [q, q + V((sd * ll * 0.25, -0.02, -ll * 0.35)), q + V((sd * ll * 0.35, -0.02, -ll)), q + V((sd * ll * 0.05, -0.02, -ll * 0.5))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('lkwl%d' % k, vs, f, mwl, recalc=False)
    mwl = toon('willow', '#6a8a6a', nz=0.1); top = 1.8 + (y + 13) * math.tan(D(18)) * 0.95
    for k in range(0):
        fx = -1.0 + k * 0.045 if k < 8 else 0.62 + (k - 8) * 0.05
        x = edge(fx, y); ln = random.Random(k).uniform(1.8, 3.6)
        p0 = V((x, y, top + 0.5)); p1 = V((x + 0.3, y - 0.1, top + 0.5 - ln))
        cyl('lkwb%d' % k, p0, p1, 0.03, 0.015, mwl, seg=5, smooth=False)
        vs = []; f = []
        for j in range(14):  # 柳叶：沿枝条两侧的细长菱形
            q = p0.lerp(p1, (j + 1) / 15); sd = (-1) ** j; ll = 0.22
            b = len(vs); vs += [q, q + V((sd * ll * 0.5, -0.02, -ll * 0.3)), q + V((sd * ll, -0.02, -ll * 0.9)), q + V((sd * ll * 0.35, -0.02, -ll * 0.6))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('lkwl%d' % k, vs, f, mwl, recalc=False)

def sc_pavilion():
    camera((0, -11, 1.8), (1, 20, 4.4), lens=30)
    layer('far')
    mtn_layers('pvm', [(420, 70, '#b890a8', 71, -600, 600), (240, 34, '#a07890', 72, -400, 400)])
    for k in range(4):
        cloud('pvcl%d' % k, (-200 + k * 140, 400, 60 + k * 12), 32, toon('cl_pv', '#f4c0a8', hi='#ffe0c0', nz=0.2, nsc=0.03, thr=0.5, hthr=0.82), seed=k + 70, n=8, flat=0.3)
    layer('mid')
    grid('pvhill', -60, 60, -12, 80, 50, 40, lambda x, y: 3.2 * math.exp(-((x - 2) ** 2) / 260 - ((y - 18) ** 2) / 220) + 0.3 * noise.noise(V((x * 0.1, y * 0.1, 0))),
         toon('pvgr', '#a8945a', nz=0.25, nsc=0.12, thr=0.42, patch=('#d8a088', 0.08, 0.55)), nofs=True)
    pavilion('pvpav', (2, 18, 2.9), 6, 3.0, 3.6, tile='#3a4058', pillar='#9a3428', base='#bcb4a8', missing=5)
    # 石径
    for k in range(9):
        t = k / 8; x = 0.5 + 1.8 * math.sin(t * 2.4); y = -2 + t * 16
        disc('pvstep%d' % k, (x, y, 0.06 + 2.9 * math.exp(-((x - 2) ** 2) / 260 - ((y - 18) ** 2) / 220) * 0.98 + 0.05), 0.8, toon('pvst', '#c8c0b4'), seg=9, rot=(0, 0, k))
    mm = '#c8402a'
    tree_round('pvmap0', (-11, 22, 0.6), 7, 1, leaf=mm, trunk='#4a3028', size=1.1)
    tree_round('pvmap1', (13, 26, 0.6), 6, 2, leaf='#e07030', trunk='#4a3028')
    tree_round('pvmap2', (-20, 34, 0), 6.5, 3, leaf='#b83a2a', trunk='#4a3028')
    for k in range(5):
        rr = random.Random(k + 800); rock('pvr%d' % k, (rr.uniform(-12, 12), rr.uniform(6, 14), 0.3), rr.uniform(0.5, 1.2), toon('pvrock', '#8a8090'), seed=k)
    # 落叶
    vs = []; f = []
    for k in range(160):
        rr = random.Random(k + 900); x = rr.uniform(-16, 16); y = rr.uniform(-4, 22); z = 0.04 + 3.0 * math.exp(-((x - 2) ** 2) / 260 - ((y - 18) ** 2) / 220)
        s = 0.12; b = len(vs); vs += [V((x - s, y, z)), V((x, y - s, z)), V((x + s, y, z)), V((x, y + s, z))]; f.append((b, b + 1, b + 2, b + 3))
    mkobj('pvleaves', vs, f, toon('pvleaf', '#d8502a', nz=0), nofs=True, recalc=False)
    layer('fg')
    y = -6.5; top = 1.6 + (y + 14) * math.tan(D(16)) * 0.9
    ml = toon('pvmapfg', '#c8402a', hi='#f07a4a', nz=0.3, nsc=1.2, thr=0.5, hthr=0.86)
    cyl('pvfgbr', (edge(-1.1, y), y, top + 0.6), (edge(-0.45, y), y - 0.1, top - 0.4), 0.14, 0.05, toon('bark_#4a3028', '#4a3028'), seg=6, smooth=False)
    for k in range(5):
        cloud('pvfgl%d' % k, (edge(-1.02 + k * 0.09, y), y - 0.2, top - 0.15 + (k % 2) * 0.25 - k * 0.06), 0.45, ml, seed=k + 950, n=5, flat=0.55, spread=0.7)
    rock('pvfr', (edge(0.92, y), y, -1.2), 1.8, toon('pvrockfg', '#6a5a6a', thr=0.5), seed=77)
    grass('pvfgr', (edge(0.8, y), y, 0.0), (1.2, 0.5), 40, 0.9, '#8a6a3a', seed=11)

def sc_formation():
    camera((0, -16, 4.0), (0, 14, 2.6), lens=26)
    layer('far')
    # 无穷连环：一排排递远的符环
    for k in range(9):
        for s in (-1, 1):
            rune_ring('fmfar%d%d' % (k, s), (s * (24 + k * 8), 80 + k * 50, 10 + k * 6), 12 + k * 3, 1.2 + k * 0.2, '#3aa8c8', n=18, rot=(D(90), 0, D(s * (20 + k * 3))), seed=k)
    for k in range(5):
        torus('fmsky%d' % k, (0, 160 + k * 70, 40 + k * 20), 50 + k * 18, 0.6 + k * 0.1, emis('fmsk', '#2a7a9a'), seg=128, rs=6, rot=(D(80), D(k * 12 - 24), 0), nofs=True)
    layer('mid')
    box('fmfloor', (0, 30, -0.4), (300, 120, 0.6), toon('fmstone', '#2a3a58', nz=0.25, nsc=0.3, thr=0.45, lines=('X', 0.25, 0.04, 0.6)), nofs=True)
    for k in range(9):  # 九环同心
        rune_ring('fmr%d' % k, (0, 10, 0.02 + k * 0.001), 2.2 + k * 2.0, 0.7, ('#6ae8ff', '#ffe08a')[k % 2], n=12 + k * 6, seed=k)
    for k in range(9):  # 九柱
        a = 2 * math.pi * k / 9 + math.pi / 2; p = V((18 * math.cos(a), 10 + 12 * math.sin(a), 0))
        if p.y < 0: continue
        cyl('fmpil%d' % k, p, p + V((0, 0, 7)), 0.7, 0.6, toon('fmpil', '#3a4a6a', thr=0.45, lines=('Z', 1.2, 0.08, 0.5)), seg=8, smooth=False)
        sphere('fmorb%d' % k, p + V((0, 0, 7.8)), 0.6, emis('fmorb', '#bff6ff'))
        halo('fmorbh%d' % k, p + V((0, -0.8, 7.8)), 2.4, '#6ae8ff', 0.5, 2.2)
        light_beam('fmbeam%d' % k, p + V((0, -0.5, 40)), p + V((0, -0.5, 7.8)), 0.4, '#6ae8ff', 0.16)
    for k, rot in enumerate(((D(90), 0, 0), (D(90), 0, D(60)), (D(90), 0, D(-60)))):
        torus('fmvr%d' % k, (0, 10, 9), 9, 0.12, emis('fmv', '#ffe08a'), seg=128, rs=6, rot=rot, nofs=True)
    layer('fg')
    y = -7
    torus('fmfgring', (0, y, 1.5), edge(0.95, y), 0.12, toon('fmfgr', '#c8a860', hi='#ffe8a0', thr=0.45, hthr=0.8), seg=160, rs=10, rot=(D(90), 0, 0))
    for k in range(6):
        rr = random.Random(k + 1000); s = 1 if k % 2 else -1
        box('fmshard%d' % k, (edge(s * rr.uniform(0.6, 0.85), y), y, rr.uniform(0, 5)), (rr.uniform(0.2, 0.5), 0.08, rr.uniform(0.4, 0.9)), emis('fmsh', '#6ae8ff'), rot=rr.uniform(0, 3), nofs=True)

def sc_cave():
    camera((0, -10, 1.7), (0, 20, 2.6), lens=24)
    layer('far')
    # 洞口外：元境紫雾 + 远处悬浮岩
    for k in range(6):
        rr = random.Random(k + 1100); rock('cvfr%d' % k, (rr.uniform(-60, 60), rr.uniform(120, 220), rr.uniform(0, 50)), rr.uniform(5, 14), toon('cvfar', '#5a3a7a', thr=0.5), seed=k, flatten=0.6)
    for k in range(5):
        cloud('cvmist%d' % k, (-80 + k * 40, 180, 10 + k * 6), 22, toon('cvmist', '#8a5aa8', nz=0.2, nsc=0.03, thr=0.5, hthr=1), seed=k + 1150, n=8, flat=0.3)
    # 洞壁（远段）
    mr = toon('cvwall', '#54406a', nz=0.3, nsc=0.15, thr=0.48, hthr=0.9)
    for k in range(10):
        rr = random.Random(k + 1200); s = 1 if k % 2 else -1
        rock('cvwf%d' % k, (s * rr.uniform(10, 16), rr.uniform(30, 50), rr.uniform(-2, 10)), rr.uniform(6, 10), mr, seed=k + 20, rough=0.5, flatten=1.4)
    rock('cvroof', (0, 40, 22), 22, mr, seed=31, rough=0.4, flatten=0.35)
    layer('mid')
    grid('cvfloor', -30, 30, -8, 45, 40, 30, lambda x, y: 0.4 * noise.noise(V((x * 0.25, y * 0.25, 0))) * min(1, (abs(x) / 5) ** 2 + 0.2) + max(0, abs(x) - 9) * 0.5,
         toon('cvfl', '#4e4060', nz=0.25, nsc=0.3, thr=0.45, patch=('#9a8ab8', 0.2, 0.56)), smooth=False, nofs=True)
    for k in range(14):
        rr = random.Random(k + 1300); s = 1 if k % 2 else -1
        rock('cvwm%d' % k, (s * rr.uniform(8, 13), rr.uniform(0, 30), rr.uniform(-1, 6)), rr.uniform(3, 6), mr, seed=k + 40, rough=0.5, flatten=1.3)
    mst = toon('cvstal', '#4a3a58', thr=0.48)
    for k in range(16):
        rr = random.Random(k + 1400); x = rr.uniform(-10, 10); y = rr.uniform(4, 32)
        lathe('cvstl%d' % k, (x, y, 9 + rr.uniform(0, 3)), [(0, -rr.uniform(1.5, 4)), (rr.uniform(0.3, 0.7), 0), (0.0, 0.2)], mst, seg=7, smooth=False)
        if k % 3 == 0: lathe('cvstg%d' % k, (x + 0.3, y, 0), [(rr.uniform(0.4, 0.8), 0), (0, rr.uniform(1, 2.6))], mst, seg=7, smooth=False)
    # 紫晶簇
    mc = toon('cvcrys', '#a070ff', hi='#e0c8ff', thr=0.42, hthr=0.75, nz=0)
    for k in range(5):
        rr = random.Random(k + 1500); c = V((rr.choice([-1, 1]) * rr.uniform(5, 8), rr.uniform(8, 24), 0))
        for j in range(4):
            d = V((rr.uniform(-0.6, 0.6), rr.uniform(-0.4, 0.4), 1)).normalized(); L_ = rr.uniform(0.8, 2.0)
            lathe('cvcr%d_%d' % (k, j), c, [(0.25, 0), (0.25, L_ * 0.75), (0, L_)], mc, seg=6, smooth=False)
            ob = OBJS[-1]; ob.data.transform(Matrix.Translation(-c)); ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); ob.location = c
        halo('cvcrh%d' % k, c + V((0, -0.5, 1)), 2.2, '#8a5aff', 0.35, 2)
    # 磷火鬼火
    for k, p in enumerate(((-5, 14, 2.5), (6, 20, 3), (-2, 26, 4), (3, 9, 1.8), (-7, 22, 5))):
        flame('cvwisp%d' % k, p, 0.9, 0.35, seed=k + 60, cols=('#2a9a7a', '#4affb0', '#c8ffe8'), halo_r=1.8, halo_col='#4affb0')
    # 骸骨
    for k in range(3):
        rr = random.Random(k + 1600); sphere('cvskull%d' % k, (rr.uniform(-7, 7), rr.uniform(4, 12), 0.25), 0.3, toon('bone', '#c8c0b0'), sc=(0.9, 1.1, 0.8), sub=2)
    layer('fg')
    y = -4.5; mrf = toon('cvwallfg', '#3a2a4a', nz=0.3, nsc=0.2, thr=0.5, hthr=0.95)
    rock('cvfl0', (edge(-1.25, y), y, 1.0), 2.4, mrf, seed=81, rough=0.5, flatten=1.6)
    rock('cvfr0', (edge(1.25, y), y, 0.6), 2.2, mrf, seed=82, rough=0.5, flatten=1.5)
    top = 1.7 + (y + 10) * math.tan(D(18)) * 0.9
    for k in range(7):
        rr = random.Random(k + 1700); x = edge(rr.choice([-1, 1]) * rr.uniform(0.35, 0.95), y)
        lathe('cvfst%d' % k, (x, y, top + 0.6), [(0, -rr.uniform(0.8, 2.0)), (rr.uniform(0.25, 0.5), 0), (0.0, 0.3)], toon('cvstalfg', '#2a2036', thr=0.5), seg=7, smooth=False)

def sc_heavendao():
    camera((0, -14, 1.2), (0, 30, 7.0), lens=24)
    layer('far')
    # 天道巨轮：同心星环 + 辐条
    c = V((0, 300, 70))
    for k in range(5):
        rune_ring('hdw%d' % k, c, 40 + k * 14, 3 + k * 0.6, ('#ffe8b0', '#c8b8ff')[k % 2], n=24 + k * 8, rot=(D(90), 0, D(k * 7)), seed=k)
    torus('hdwt', c, 112, 0.6, emis('hdwt', '#ffe8b0'), seg=160, rs=6, rot=(D(90), 0, 0), nofs=True)
    sphere('hdcore', c, 12, emis('hdcore', '#fff6e0'))
    halo('hdcoreh', c + V((0, -14, 0)), 60, '#ffe8b0', 0.5, 2.2)
    for k in range(12):
        a = 2 * math.pi * k / 12; p = c + V((math.cos(a) * 112, 0, math.sin(a) * 112))
        cyl('hdspk%d' % k, c, p, 0.25, 0.25, emis('hdspk', '#e8d8ff'), seg=6, smooth=False, nofs=True)
    for k in range(8):
        rr = random.Random(k + 1800); rock('hdisl%d' % k, (rr.uniform(-180, 180), rr.uniform(140, 260), rr.uniform(-40, 30)), rr.uniform(4, 10), toon('hdrock', '#3a3070', hi='#9a8ad8', thr=0.5, hthr=0.85), seed=k, flatten=0.5)
    layer('mid')
    # 浮空石台 + 通天光阶
    mst = toon('hdst', '#5a5090', hi='#c8b8ff', thr=0.45, hthr=0.85, nz=0.2, nsc=0.4)
    lathe('hdplat', (0, 4, -0.6), [(0, -6), (4, -4.5), (9, -1.6), (11, -0.4), (11.5, 0), (11.5, 0.6), (0, 0.6)], mst, seg=12, smooth=False)
    rune_ring('hdpr', (0, 4, 0.02), 9, 1.0, '#ffe8b0', n=30, seed=9)
    for k in range(26):
        z = 0.6 + k * 0.55; y = 14 + k * 1.8
        box('hdstair%d' % k, (0, y, z), (4.4 - k * 0.05, 1.4, 0.18), emis('hdstep', '#e8dcff'), nofs=False)
        halo('hdsth%d' % k, (0, y - 0.8, z + 0.2), 3.0 - k * 0.05, '#c8b8ff', 0.22, 2.0)
    layer('fg')
    y = -6
    for k, (fx, z, s) in enumerate(((-0.9, -0.8, 1.6), (0.85, 4.2, 0.8), (0.95, -1.2, 1.3))):
        rock('hdfr%d' % k, (edge(fx, y), y, z), s, toon('hdrockfg', '#2a2460', hi='#7a6ad8', thr=0.5, hthr=0.85), seed=k + 90, flatten=0.7)

SCENES = dict(battlefield=sc_battlefield, camp=sc_camp, lecture=sc_lecture, eastsea=sc_eastsea, heaven=sc_heaven, tower=sc_tower,
              chess=sc_chess, lake=sc_lake, pavilion=sc_pavilion, formation=sc_formation, cave=sc_cave, heavendao=sc_heavendao)
def build_scene(key):
    random.seed(1); SCENES[key]()
