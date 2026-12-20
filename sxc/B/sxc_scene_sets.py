# sxc_scene_sets.py — 商心慈篇 16 景（helpers 拷自星宿篇 xs_scene_sets.py；由 sxc_scene.py exec 载入）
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
FONT = [None]
def glyph(name, ch, loc, size, mat, rot=(D(90), 0, 0), extrude=0.0, spacing=1.0):
    fp = os.path.join(_here, 'MaShanZheng-Regular.ttf')
    if not os.path.exists(fp): return None
    if FONT[0] is None: FONT[0] = bpy.data.fonts.load(fp)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = ch; cu.font = FONT[0]; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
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

# ======================= 16 景（上） =======================
def sc_zhangyard():
    """张家宅院·阴雨：高墙夹逼、灰瓦正屋、井、柴垛、洗衣盆、枯树。压抑。"""
    camera((0, -13, 1.8), (0, 20, 3.2), lens=28)
    layer('far')
    mtn_layers('zym', [(300, 40, '#6a7080', 1, -400, 400)])
    for k, (x, y, s) in enumerate(((-30, 60, 1.0), (24, 70, 1.1), (-6, 80, 0.9), (48, 90, 1.0), (-55, 85, 1.0))):
        hall('zyfar%d' % k, (x, y, 0), 6 * s, 3 * s, 3.8 * s, tile='#3e424c', ridge='#2e323a', pillar='#4a3a34', wall='#8a8a88', base='#7a7a7a', beam='#4a4e56', tiers=1, ncol=5, plat_h=0.6, lift=0.4)
    for k in range(3):
        dead_tree('zyfdt%d' % k, (-40 + k * 38, 50 + k * 8, 0), 10 + k * 2, k + 5, col='#3a3c44')
    for k in range(4):
        cloud('zycl%d' % k, (-150 + k * 100, 320, 60 + 8 * k), 40, toon('cl_zy', '#8a909c', shade='#6a707c', nz=0.2, nsc=0.03, thr=0.55, hthr=1), seed=k + 11, n=9, flat=0.3)
    layer('mid')
    ground('zyg', '#6e6a62', amp=0.3, mat=toon('zyground', '#6e6a62', nz=0.25, nsc=0.1, thr=0.42, hthr=1, patch=('#dcd6cc', 0.12, 0.6)))
    for k, (x, y, r) in enumerate(((-4.5, 2.5, 1.1), (3.8, 6, 1.6), (-1.5, 9, 0.9), (6, 13, 1.3))):
        disc('zypud%d' % k, (0, 0, 0.03), r, emis('puddle', '#8e96a4'), seg=20, nofs=True)
        OBJS[-1].scale = (1.6, 0.7, 1); OBJS[-1].location = (x, y, 0)
    hall('zyhouse', (0, 27, 0), 10, 4, 4.4, tile='#3a3e48', ridge='#2a2e36', pillar='#5a3a30', wall='#a8a298', base='#888480', beam='#4a5058', tiers=1, ncol=6, plat_h=0.8, lift=0.45, gold='#7a7a70')
    for sd in (-1, 1):
        wall_tiled('zywall%d' % sd, (sd * 13, -6, 0), (sd * 13, 23, 0), 4.6, col='#a29c92', tile='#3a3e48')
    wall_tiled('zywallb0', (-13, 23, 0), (-10.5, 23, 0), 4.6, col='#a29c92'); wall_tiled('zywallb1', (10.5, 23, 0), (13, 23, 0), 4.6, col='#a29c92')
    # 偏房（下人房，矮，左）
    box('zyshed', (-10.6, 12, 1.6), (4, 6, 3.2), toon('zyshedw', '#8a8478', lines=('X', 1.4, 0.06, 0.7)))
    b = box('zyshedr', (0, 0, 0), (5, 7, 0.25), toon('zyshedt', '#40444c', lines=('Y', 4, 0.2, 0.5)))
    b.rotation_euler = (0, D(-14), 0); b.location = (-10.4, 12, 3.55)
    box('zysheddoor', (-8.58, 11, 1.1), (0.1, 1.2, 2.2), toon('zydoor', '#3a2a24'))
    # 井
    lathe('zywell', (6.5, 8, 0), [(1.0, 0), (1.0, 0.9), (0.8, 0.9), (0.8, 0.2), (0, 0.2)], toon('zywellst', '#8a8a84', lines=('Z', 3, 0.1, 0.6)), seg=12, smooth=False)
    mw = toon('zywood', '#5a4232', lines=('Z', 2, 0.1, 0.6))
    for sd in (-1, 1): cyl('zywp%d' % sd, (6.5 + sd * 1.0, 8, 0), (6.5 + sd * 1.0, 8, 2.6), 0.09, 0.08, mw, seg=6, smooth=False)
    cyl('zywbar', (5.3, 8, 2.2), (7.7, 8, 2.2), 0.1, 0.1, mw, seg=8)
    lathe('zybucket', (6.5, 8, 1.25), [(0.22, 0), (0.28, 0.4), (0, 0.4)], mw, seg=10)
    cyl('zywrope', (6.5, 8, 1.65), (6.5, 8, 2.2), 0.02, 0.02, toon('rope', '#8a7050'), seg=4)
    # 柴垛 + 洗衣盆 + 晾衣杆
    stack_logs('zylog', (-7, 6, 0), n=12, L=2.0, r=0.16, col='#6a5038')
    lathe('zytub', (-4, 4.5, 0), [(0.6, 0), (0.8, 0.45), (0.7, 0.45), (0, 0.1)], toon('zytub', '#7a5a40', lines=('Z', 6, 0.1, 0.6)), seg=16)
    disc('zytubw', (-4, 4.5, 0.38), 0.68, emis('puddle', '#8e96a4'), seg=16, nofs=True)
    cyl('zylinep0', (-9, 15, 0), (-9, 15, 3.2), 0.07, 0.06, mw, seg=6); cyl('zylinep1', (-3, 17, 0), (-3, 17, 3.2), 0.07, 0.06, mw, seg=6)
    cyl('zyline', (-9, 15, 3.0), (-3, 17, 3.0), 0.02, 0.02, toon('rope', '#8a7050'), seg=4)
    for k, col in enumerate(('#7a8a9a', '#8a7a6a', '#9a9a90')):
        p = V((-9, 15, 3.0)).lerp(V((-3, 17, 3.0)), 0.2 + 0.3 * k)
        box('zycloth%d' % k, p - V((0, 0, 0.7)), (1.1, 0.04, 1.4), toon('cloth_' + col, col, lines=('Z', 4, 0.12, 0.6)), rot=math.atan2(2, 6))
    dead_tree('zydt', (10, 17, 0), 8, 7, col='#3a3634')
    lathe('zyvat', (9.5, 4.5, 0), [(0.7, 0), (1.0, 0.5), (1.05, 1.0), (0.95, 1.25), (0, 1.25)], toon('zyvat', '#4a4e52', thr=0.45, lines=('Z', 4, 0.06, 0.7)), seg=16)
    disc('zyvatw', (9.5, 4.5, 1.2), 0.9, emis('puddle', '#8e96a4'), seg=16, nofs=True)
    for k in range(3): box('zystep%d' % k, (0, 21.6 - k * 0.6, 0.15 + 0.0 * k), (6 - k * 0.0, 0.6, 0.3 + 0.3 * (2 - k)), toon('zystep', '#8a8884', lines=('X', 1.5, 0.05, 0.7)))
    grass('zygr', (0, 12, 0), (10, 4), 60, 0.35, '#5a6050', seed=3)
    layer('fg')
    y = -6.5; top = 1.8 + (y + 13) * math.tan(D(16)) * 0.9
    mt = toon('zyfgt', '#363a44', lines=('X', 5, 0.22, 0.5))
    b = box('zyfeave', (0, 0, 0), (6.5, 3.0, 0.3), mt); b.rotation_euler = (D(-18), 0, D(-8)); b.location = (edge(-0.78, y), y, top + 0.6)
    box('zyfbeam', (edge(-0.8, y), y + 0.3, top + 0.15), (6.0, 0.3, 0.3), toon('zyfbm', '#3a2a22'), rot=D(-8))
    cyl('zyfpost', (edge(-0.98, y), y, -1), (edge(-0.98, y), y, top + 0.5), 0.22, 0.2, toon('zyfpost', '#4a3228'), seg=8, smooth=False)
    xb = edge(0.86, y)
    cyl('zybroom', (xb, y, 0), (xb - 0.5, y, 2.4), 0.04, 0.04, mw, seg=6)
    lathe('zybroomh', (xb + 0.02, y, -0.05), [(0.35, 0), (0.12, 0.6), (0.05, 0.75)], toon('zystraw', '#a08a5a', lines=('Z', 8, 0.2, 0.6)), seg=10, smooth=False)
    lathe('zyfbucket', (xb + 0.8, y + 0.3, -0.2), [(0.35, 0), (0.42, 0.6), (0, 0.6)], toon('zytub', '#7a5a40', lines=('Z', 6, 0.1, 0.6)), seg=12)
    grass('zyfgr', (edge(0.75, y), y, 0), (1.2, 0.5), 40, 0.5, '#4a5044', seed=7, lean=0.4)

def sc_mtnroad():
    """商队山路·晴：绿山层叠、蜿蜒土路、松林、货车队。"""
    camera((0, -14, 2.2), (0, 30, 3.2), lens=28)
    layer('far')
    mtn_layers('mrm', [(620, 150, '#9ab4d8', 31, -900, 900), (400, 90, '#7aa4b8', 32, -700, 700), (240, 46, '#6a9a80', 33, -500, 500), (150, 18, '#5a8a5e', 34, -300, 300)])
    for k in range(18):
        rr = random.Random(k + 400); x = rr.uniform(-140, 140); y = rr.uniform(90, 140)
        pine('mrfp%d' % k, (x, y, 0), rr.uniform(6, 10), k, leaf='#3e6a50')
    mcl = toon('cl_mr', '#ffffff', shade='#c8d8f0', hi='#ffffff', nz=0.2, nsc=0.03, thr=0.5, hthr=0.85)
    for k, (x, y, z, s) in enumerate(((-260, 700, 160, 60), (80, 760, 200, 70), (380, 700, 150, 55), (-520, 800, 220, 80))):
        cloud('mrcl%d' % k, (x, y, z), s, mcl, seed=k + 410, n=9, flat=0.35)
    layer('mid')
    ground('mrg', '#7a9a58', amp=0.7, mat=toon('mrground', '#7a9a58', nz=0.25, nsc=0.08, thr=0.42, hthr=1, patch=('#c8c07a', 0.06, 0.56)))
    def rx(y): return 3.5 * math.sin(y * 0.05 + 0.6) + 2.5
    vs = []; f = []; ny = 60
    for j in range(ny + 1):
        y = -14 + 130 * (j / ny) ** 1.4; w = 2.2 * (1 + 0.0 * y)
        vs += [V((rx(y) - w, y, 0.04)), V((rx(y) + w, y, 0.04))]
    f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(ny)]
    mkobj('mrroad', vs, f, toon('mrroad', '#c8a878', nz=0.25, nsc=0.4, thr=0.42, hthr=1, patch=('#e0c898', 0.3, 0.6)), nofs=True, recalc=False)
    wagon('mrwag0', (rx(7) + 0.5, 7, 0), rot=D(80), cargo='#c8a870', scale=0.95)
    wagon('mrwag1', (rx(15) + 0.3, 15, 0), rot=D(75), cargo='#8a6a9a', crates=True, scale=0.95)
    wagon('mrwag2', (rx(25), 25, 0), rot=D(70), cargo='#a85a4a', scale=0.95)
    banner('mrban', (rx(7) + 2.2, 6, 0), 3.8, 0.8, 1.3, '#c8a040', seed=3)
    glyph('mrbang', '商', (rx(7) + 2.85, 5.75, 3.45), 0.5, toon('mrbang', '#7a2a1a', glow=False))
    for k in range(16):
        rr = random.Random(k + 420); s = 1 if k % 2 else -1; x = s * rr.uniform(10, 26); y = rr.uniform(6, 50)
        pine('mrp%d' % k, (x, y, 0), rr.uniform(5, 9), k + 20, leaf='#3a6a4a')
    for k in range(4):
        rr = random.Random(k + 430); tree_round('mrtr%d' % k, (rr.choice([-1, 1]) * rr.uniform(8, 14), rr.uniform(10, 30), 0), rr.uniform(4, 6), k + 30, leaf='#6a9a4a', trunk='#5a4030')
    for k in range(8):
        rr = random.Random(k + 440); x = rr.uniform(-12, 14); y = rr.uniform(3, 20)
        if abs(x - rx(y)) < 3.5 or abs(x) < 3.5: continue
        rock('mrr%d' % k, (x, y, 0), rr.uniform(0.4, 1.1), toon('mrrock', '#9a9890', thr=0.45), seed=k)
    cyl('mrsign', (-5.5, 5, 0), (-5.5, 5, 2.0), 0.08, 0.07, toon('zywood', '#5a4232'), seg=6)
    box('mrsignb', (-5.2, 4.95, 1.75), (1.0, 0.08, 0.3), toon('mrsignb', '#8a6a48'), rot=0.2)
    grass('mrgr', (0, 10, 0), (14, 5), 160, 0.5, '#6a8a48', seed=4)
    layer('fg')
    y = -7; top = 2.2 + (y + 14) * math.tan(D(16)) * 0.9
    cyl('mrftrunk', (edge(-0.96, y), y, -1), (edge(-0.92, y), y, top + 2), 0.38, 0.3, toon('bark_#4a3226', '#4a3226', lines=('Z', 2.5, 0.12, 0.6)), seg=9, smooth=False)
    mp = toon('pine_fg', '#2e5a3e', nz=0.2, nsc=1.2, thr=0.5)
    for k in range(4):
        sphere('mrfbr%d' % k, (edge(-0.82 + k * 0.07, y), y - 0.2, top + 0.2 - k * 0.25), 1.1 - k * 0.15, mp, sc=(1.6, 0.6, 0.3), sub=2, smooth=False, disp=0.3, seed=k + 50)
    rock('mrfr', (edge(0.95, y), y, -1.0), 1.7, toon('mrrockfg', '#7a7870', thr=0.5), seed=55)
    grass('mrfgr', (edge(0.78, y), y, 0), (1.4, 0.5), 70, 0.8, '#4a6a3a', seed=8, lean=0.4)
    for k in range(6):
        rr = random.Random(k + 460); sphere('mrflw%d' % k, (edge(0.7 + rr.uniform(0, 0.2), y), y - 0.2, rr.uniform(0.4, 0.8)), 0.07, toon('flw', '#f0d040', thr=0.4), sub=1, smooth=False)

def sc_beastplain():
    """兽潮荒原·黄尘：台地、滚滚尘墙中奔来的兽群剪影、龟裂地、兽骨、翻倒货车。"""
    camera((0, -14, 1.8), (0, 30, 3.6), lens=28)
    layer('far')
    for k, (y, h, col, sd, x0, x1) in enumerate(((520, 70, '#b88a66', 51, -900, 900), (330, 38, '#9a6c4e', 52, -500, 500))):
        ridge('bpm%d' % k, x0, x1, y, h, toon('bpm%d' % k, col, nz=0.15, nsc=0.05, thr=0.48, hthr=1), seed=sd, sharp=0.4)
    mdust = toon('bpdust', '#c8946a', shade='#8a5e48', hi='#f0c898', nz=0.25, nsc=0.04, thr=0.5, hthr=0.85)
    for k in range(9):
        rr = random.Random(k + 500)
        cloud('bpdw%d' % k, (-160 + k * 40, 170 + rr.uniform(-10, 10), 8 + rr.uniform(0, 8)), rr.uniform(18, 26), mdust, seed=k + 500, n=8, flat=0.6)
    mb = toon('bpbeastfar', '#4a2e24', nz=0, thr=0.5, hthr=1)
    for k in range(34):
        rr = random.Random(k + 520); x = rr.uniform(-110, 110); y = rr.uniform(110, 150)
        beast('bpbf%d' % k, (x, y, 0), rr.uniform(1.6, 2.6), '#4a2e24', seed=k, face=-1 if x > 0 else 1, mat=mb)
    layer('mid')
    ground('bpg', '#b88a58', amp=0.6, mat=toon('bpground', '#b88a58', nz=0.25, nsc=0.08, thr=0.42, hthr=1, patch=('#d8c0a0', 0.3, 0.62)))
    mcr = toon('bpcrack', '#6a4a30', glow=False)
    rnd = random.Random(7); vs = []; f = []
    for k in range(40):  # 龟裂纹：折线细条贴地
        p = V((rnd.uniform(-20, 20), rnd.uniform(-2, 30), 0.03)); a = rnd.uniform(0, 6.28)
        for j in range(4):
            a += rnd.uniform(-0.8, 0.8); q = p + V((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.6, 1.6); d = (q - p).normalized(); n_ = V((-d.y, d.x, 0)) * 0.05
            b = len(vs); vs += [p - n_, p + n_, q + n_, q - n_]; f.append((b, b + 1, b + 2, b + 3)); p = q
    mkobj('bpcracks', vs, f, mcr, nofs=True, recalc=False)
    wagon('bpwreck', (-9, 12, 0), rot=D(20), cargo='#9a7a5a', wreck=True)
    mbone = toon('bone', '#e8dcc8', thr=0.45)
    for k, (x, y) in enumerate(((7, 9), (-5, 20), (12, 22))):
        sphere('bpsk%d' % k, (x, y, 0.3), 0.45, mbone, sc=(1.3, 0.9, 0.7), sub=2)
        for j in range(5):
            cyl('bprib%d_%d' % (k, j), (x + 0.6 + j * 0.3, y + 0.3, 0.05), (x + 0.7 + j * 0.3, y - 0.4, 0.7), 0.05, 0.04, mbone, seg=5)
    for k in range(4):
        rr = random.Random(k + 540); dead_tree('bpdt%d' % k, (rr.choice([-1, 1]) * rr.uniform(9, 20), rr.uniform(14, 40), 0), rr.uniform(5, 8), k + 3, col='#4a3424', depth=3)
    for k in range(10):
        rr = random.Random(k + 550); x = rr.uniform(-22, 22); y = rr.uniform(4, 40)
        if abs(x) < 4 and y < 10: continue
        rock('bpr%d' % k, (x, y, 0), rr.uniform(0.5, 1.6), toon('bprock', '#8a6a52', thr=0.45), seed=k + 9)
    for k in range(5):  # 中景几只冲来的大兽
        rr = random.Random(k + 560); x = rr.choice([-1, 1]) * rr.uniform(14, 30); beast('bpbm%d' % k, (x, rr.uniform(45, 70), 0), rr.uniform(2.6, 3.4), '#5a3a2a', seed=k + 60, face=-1 if x > 0 else 1)
    grass('bpgr', (0, 10, 0), (16, 6), 70, 0.4, '#a08050', seed=5)
    layer('fg')
    y = -6.5
    xs = edge(-0.82, y)
    sphere('bpfsk', (xs, y, 0.4), 0.8, mbone, sc=(1.4, 1.0, 0.75), sub=2)
    for sd in (-1, 1): cyl('bpfhn%d' % sd, (xs + sd * 0.6, y, 0.8), (xs + sd * 1.6, y - 0.2, 2.0), 0.18, 0.02, mbone, seg=8)
    grass('bpfgr', (edge(-0.9, y), y, 0), (1.4, 0.5), 60, 0.9, '#7a5a34', seed=9, lean=0.5)
    dead_tree('bpfdt', (edge(0.92, y), y, -0.3), 4.5, 11, col='#3a2618', depth=3)
    rock('bpfr', (edge(0.98, y), y, -1.2), 1.6, toon('bprockfg', '#6a4a36', thr=0.5), seed=21)

def sc_zombiefire():
    """夜·僵尸围攻：黑松林剪影、火墙、翻倒燃烧的货车、远处僵尸影、绿冷月。"""
    camera((0, -13, 1.9), (0, 22, 2.8), lens=28)
    layer('far')
    for k in range(40):
        rr = random.Random(k + 600); pine('zffp%d' % k, (rr.uniform(-120, 120), rr.uniform(70, 110), 0), rr.uniform(9, 15), k + 1, trunk='#0a1012', leaf='#0e1a1e')
    for k, (x, y, s) in enumerate(((-34, 48, 9), (-14, 52, 11), (8, 46, 8), (28, 55, 12), (50, 50, 9), (-55, 56, 10))):
        flame('zffw%d' % k, (x, y, 0), s, s * 0.6, seed=k + 600, halo_r=s * 2.5, halo_col='#ff5a1a', lean=0.2)
    msm = toon('zfsmoke', '#3a2420', shade='#1a1214', nz=0.25, nsc=0.04, thr=0.6, hthr=1)
    for k in range(7):
        cloud('zfsm%d' % k, (-90 + k * 30, 70, 28 + 6 * (k % 3)), 16 + 3 * (k % 2), msm, seed=k + 610, n=7, flat=0.8, spread=0.8)
    for k in range(16):
        rr = random.Random(k + 620); x = rr.uniform(-40, 40)
        if abs(x) < 6: x += 12 * (1 if x >= 0 else -1)
        ghoul('zfgh%d' % k, (x, rr.uniform(34, 42), 0), rr.uniform(1.3, 1.7), '#120a0c', seed=k)
    layer('mid')
    ground('zfg', '#2e3a3c', amp=0.5, mat=toon('zfground', '#2e3a3c', nz=0.25, nsc=0.1, thr=0.42, hthr=1, patch=('#b8a8a0', 0.15, 0.6)))
    for k, (x, y, rot, s) in enumerate(((-8.5, 11, D(30), 1.0), (9, 9, D(-25), 1.0), (-15, 22, D(10), 1.1), (14, 21, D(60), 1.1))):
        wagon('zfwag%d' % k, (x, y, 0), rot=rot, cargo='#6a5040', wreck=True, scale=s)
        flame('zfwf%d' % k, (x, y + 0.5, 0.3), 3.2 * s, 1.7 * s, seed=k + 640, halo_r=6, halo_col='#ff7a2a', lean=0.3)
    for k in range(8):
        rr = random.Random(k + 650); x = rr.uniform(-14, 14); y = rr.uniform(4, 18)
        if abs(x) < 3.5: continue
        box('zfcr%d' % k, (x, y, 0.3), (0.6, 0.6, 0.6), toon('crate_dk', '#4a3424', lines=('X', 3, 0.1, 0.5)), rot=rr.uniform(0, 3))
        if k % 3 == 0: flame('zfcrf%d' % k, (x, y, 0.6), 1.0, 0.4, seed=k + 660, halo_r=2.2)
    for k, (x, y) in enumerate(((-22, 30), (19, 34), (-30, 40), (27, 26))):
        dead_tree('zfbt%d' % k, (x, y, 0), 7, k + 40, col='#1a1214', depth=3)
        flame('zfbtf%d' % k, (x, y, 3.0), 4.5, 2.4, seed=k + 690, halo_r=7, halo_col='#ff6a2a')
    banner('zfban', (-5.5, 15, 0), 4.0, 0.9, 1.4, '#7a2a20', seed=6)
    ob = OBJS[-1]; ob.rotation_euler = (0, D(-28), 0)
    for k in range(6):
        rr = random.Random(k + 670); spear('zfsp%d' % k, (rr.uniform(-12, 12), rr.uniform(5, 20), 0), (rr.uniform(-0.6, 0.6), 0, 1), rr.uniform(1.8, 2.6))
    grass('zfgr', (0, 10, 0), (14, 5), 80, 0.4, '#24302e', seed=6)
    layer('fg')
    y = -6.5
    box('zffcr', (edge(0.86, y), y, 0.0), (1.2, 1.0, 1.0), toon('crate_dk', '#4a3424', lines=('X', 3, 0.1, 0.5)), rot=0.4)
    flame('zfffl', (edge(0.86, y), y - 0.2, 0.5), 2.0, 0.8, seed=681, halo_r=3.0, halo_col='#ff6a2a', lean=0.3)
    wheel('zffwh', (edge(-0.8, y), y, 0.55), 0.75, D(15), toon('wg_#4a3020', '#4a3020'))
    spear('zffsp', (edge(-0.95, y), y, 0), (0.3, 0, 1), 4.5)
    grass('zffgr', (edge(-0.88, y), y, 0), (1.3, 0.5), 50, 0.7, '#1a2422', seed=12, lean=0.5)

def sc_shangcity():
    """商家城远景：山头俯瞰，护城河、长城墙+城门楼、城内层层殿宇与高塔、商字旗。"""
    camera((0, -16, 8.0), (0, 100, -3.0), lens=30)
    layer('far')
    mtn_layers('scm', [(700, 140, '#a8b4d8', 71, -900, 900), (480, 70, '#8a9ec0', 72, -700, 700)])
    water('scriver', (0, 125, -6), 400, 10, ['#8aa0c0', '#b8c8e0', '#e8f0ff', '#7a90b0'], lines_freq=0.6, wid=0.15)
    box('scland', (0, 165, -6.5), (900, 300, 1.0), toon('scland', '#8aa070', nz=0.2, nsc=0.03, thr=0.42, hthr=1, patch=('#c8c0a0', 0.02, 0.56)), nofs=True)
    mwal = toon('scwall', '#c8bca8', nz=0.15, nsc=0.2, lines=('Z', 0.8, 0.05, 0.75))
    box('scwall', (0, 140, 0), (260, 6, 12), mwal)
    for k in range(64):
        box('sccren%d' % k, (-128 + k * 4.06, 137.2, 6.6), (2.0, 0.6, 1.2), mwal)
    for x in (-130, -65, 65, 130):
        box('sctw%d' % x, (x, 139, 2), (10, 9, 16), mwal)
        hall('sctwh%d' % x, (x, 139, 10), 4.5, 3.6, 3.0, tile='#5a4a3a', ridge='#3a2e24', pillar='#9a3a2a', wall='#e8dcc8', base='#c8bca8', tiers=1, ncol=4, plat_h=0.2)
    hall('scgate', (0, 139, 6), 12, 5, 5, tile='#c89a3a', ridge='#9a7a2a', pillar='#b03a2a', wall='#f0e4cc', base='#c8bca8', beam='#2a6a6a', tiers=2, ncol=6, plat_h=0.3)
    box('scgatedoor', (0, 136.8, 2.6), (6, 0.4, 5.2), toon('scdoor', '#3a2a20'))
    for k, (x, y, s, t) in enumerate(((-60, 175, 1.2, 2), (40, 185, 1.4, 2), (-20, 215, 1.8, 2), (90, 220, 1.2, 1), (-110, 205, 1.1, 1), (10, 260, 2.4, 2),
                                    (-80, 250, 1.3, 1), (120, 260, 1.4, 2), (-150, 240, 1.0, 1), (60, 235, 1.0, 1))):
        hall('schall%d' % k, (x, y, 0), 7 * s, 4 * s, 4 * s, tile=('#c89a3a', '#3a5a6a', '#7a3a2a')[k % 3], ridge='#5a4a2a', pillar='#b03a2a', wall='#f4ead8', base='#d8d0c0', tiers=t, ncol=5)
    tower('sctower', (-40, 230, 0), tiers=7, r0=4.0, th=4.0, body='#e8dcc8', tile='#3a4a5a', pillar='#9a2a2a', gold='#e0b850')
    for k, x in enumerate((-100, -40, 40, 100)):
        banner('scban%d' % k, (x, 137, 6.6), 9, 2.4, 4.0, '#c8302a', seed=k)
        glyph('scbg%d' % k, '商', (x + 2.0, 136.5, 14.3), 2.0, toon('scglyph', '#f8e0a0', glow=False))
    for k in range(5):
        cloud('sccl%d' % k, (-300 + k * 150, 500, 90 + 20 * (k % 2)), 50, toon('cl_sc', '#ffffff', shade='#d0d8f0', nz=0.2, nsc=0.03, thr=0.5, hthr=0.9), seed=k + 710, n=9, flat=0.3)
    layer('mid')
    grid('schill', -40, 40, -16, 30, 40, 30, lambda x, y: 3.2 - max(0, y - 2) ** 1.5 * 0.6 + 0.4 * noise.noise(V((x * 0.15, y * 0.15, 0))) - 0.01 * x * x * (1 if y > 5 else 0),
         toon('scgr', '#8aa060', nz=0.25, nsc=0.12, thr=0.42, hthr=1, patch=('#b8b070', 0.1, 0.56)), smooth=True, nofs=True)
    for k in range(6):
        rr = random.Random(k + 720); x = rr.uniform(-14, 14)
        if abs(x) < 4: continue
        rock('scr%d' % k, (x, rr.uniform(1, 6), 3.0), rr.uniform(0.5, 1.2), toon('scrock', '#9a9488', thr=0.45), seed=k)
    pine('scpine', (11, 4, 3), 7, 3, leaf='#3a6a4a')
    grass('scgr2', (0, 2, 3.2), (12, 3), 120, 0.5, '#6a8a48', seed=5)
    layer('fg')
    y = -7.5; top = 5 + (y + 16) * math.tan(D(10)) * 0.5
    mp = toon('pine_fg2', '#2e5a3e', nz=0.2, nsc=1.2, thr=0.5)
    for k in range(5):
        sphere('scfbr%d' % k, (edge(-0.95 + k * 0.08, y), y - 0.2, top + 2.4 - k * 0.2), 1.4 - k * 0.15, mp, sc=(1.6, 0.6, 0.32), sub=2, smooth=False, disp=0.3, seed=k + 730)
    cyl('scfbrb', (edge(-1.1, y), y, top + 2.8), (edge(-0.55, y), y - 0.1, top + 1.9), 0.18, 0.07, toon('bark_#4a3226', '#4a3226'), seg=6, smooth=False)
    rock('scfr', (edge(0.95, y), y, 2.0), 2.0, toon('scrockfg', '#7a7468', thr=0.5), seed=33)

def sc_banquet():
    """商家家宴大厅：朱漆柱、两列宴案、红灯笼、金屏风+商字匾、中间红毯通主座。"""
    camera((0, -11, 1.8), (0, 12, 2.5), lens=26)
    layer('far')
    box('bqwall', (0, 19, 5), (50, 0.4, 10), toon('bqwall', '#7a2a24', nz=0.15, nsc=0.3, lines=('Z', 0.6, 0.04, 0.8)))
    box('bqceil', (0, 4, 9.6), (50, 32, 0.4), toon('bqceil', '#3a1a14', lines=('Y', 0.5, 0.15, 0.55)))
    for k in range(7):
        box('bqbeam%d' % k, (0, -6 + k * 4, 9.2), (50, 0.4, 0.5), toon('bqbeam', '#2a6a5a', lines=('X', 2, 0.15, 0.5)))
    # 金屏风（五扇）+ 主座台
    mgs = toon('bqscreen', '#d8a848', nz=0.1, lines=('Z', 0.9, 0.06, 0.7))
    for k in range(5):
        box('bqscr%d' % k, (-5 + k * 2.5, 18.2, 3.0), (2.4, 0.15, 5.2), mgs, rot=(0.12 if k % 2 else -0.12))
    ridge('bqscrm', -5.5, 5.5, 18.0, 1.6, toon('bqscrink', '#8a5a2a', thr=0.3, hthr=1, glow=False), seed=8, depth=0.01, nx=40, base=1.5)
    box('bqdais', (0, 16.5, 0.4), (12, 4, 0.8), toon('bqdais', '#5a1a16', lines=('X', 1.0, 0.06, 0.7)))
    for k in range(3): box('bqdst%d' % k, (0, 14.2 - k * 0.4, 0.13 + k * 0.0), (4, 0.4, 0.8 - k * 0.26), toon('bqdais', '#5a1a16'))
    box('bqhtable', (0, 16, 1.25), (4.2, 1.2, 0.18), toon('bqtable', '#3a1210'))
    bowl_set('bqhbw', (-0.6, 16, 1.34), seed=1)
    box('bqplq', (0, 18.7, 7.4), (5, 0.2, 1.8), toon('bqplq', '#2a1a40')); box('bqplqb', (0, 18.75, 7.4), (5.5, 0.15, 2.2), toon('bqgold', '#e0b048', thr=0.4))
    glyph('bqglyph', '商', (0, 18.55, 7.4), 1.5, toon('bqglyph', '#f0c860', glow=False))
    for x in (-11, -7.5, 7.5, 11):
        lantern('bqlanb%d' % x, (x, 17, 6.4), 0.6, cord=2.4)
    layer('mid')
    box('bqfloor', (0, 4, -0.1), (50, 32, 0.2), toon('bqfloor', '#6a2a1e', lines=('X', 1.0, 0.04, 0.75), nz=0.08, hthr=1), nofs=True)
    box('bqcarpet', (0, 6, 0.01), (3.2, 20, 0.02), toon('bqcarpet', '#b8282a', nz=0.05, hthr=1), nofs=True)
    for sd in (-1, 1): box('bqcarpe%d' % sd, (sd * 1.65, 6, 0.02), (0.18, 20, 0.02), toon('bqgold', '#e0b048', thr=0.4), nofs=True)
    for sd in (-1, 1):
        for k in range(4):
            x = sd * 6.2; y = 2 + k * 3.4
            box('bqt%d%d' % (sd, k), (x, y, 0.5), (2.6, 1.1, 0.12), toon('bqtable', '#3a1210'))
            for q in (-1, 1): box('bqtl%d%d%d' % (sd, k, q), (x + q * 1.1, y, 0.22), (0.12, 1.0, 0.44), toon('bqtable', '#3a1210'))
            bowl_set('bqbw%d%d' % (sd, k), (x - 0.4, y, 0.56), seed=k + (sd + 1) * 5)
            cyl('bqcu%d%d' % (sd, k), (x - sd * 1.0, y, 0), (x - sd * 1.0, y, 0.16), 0.45, 0.42, toon('bqcush', '#d8a848'), seg=12)
        for k in range(3):
            cyl('bqpil%d%d' % (sd, k), (sd * 10, 2 + k * 6, 0), (sd * 10, 2 + k * 6, 9.2), 0.45, 0.42, toon('bqpil', '#b02a22', nz=0.1), seg=14)
            cyl('bqpib%d%d' % (sd, k), (sd * 10, 2 + k * 6, 0), (sd * 10, 2 + k * 6, 0.3), 0.65, 0.6, toon('bqgold', '#e0b048', thr=0.4), seg=14)
    for k in range(4):
        for sd in (-1, 1): lantern('bqlan%d%d' % (sd, k), (sd * 4.2, 1 + k * 4, 6.2 + 0.3 * (k % 2)), 0.5, cord=2.8)
    layer('fg')
    y = -5.5
    cyl('bqfpil', (edge(-0.92, y), y, -1), (edge(-0.92, y), y, 11), 0.6, 0.6, toon('bqpil', '#b02a22', nz=0.1), seg=16)
    drape('bqfdr', edge(-1.1, y), edge(-0.55, y), 8.5, 3.0, y + 0.6, toon('bqdrape', '#d8a040', lines=('X', 2.0, 0.2, 0.4)), side_gather=0.8)
    yd = -6.2; xd = edge(0.75, yd)
    box('bqftable', (xd, yd, -0.2), (3.0, 1.2, 0.14), toon('bqtable', '#3a1210'))
    lathe('bqfjug', (xd - 0.6, yd, -0.13), [(0.12, 0), (0.22, 0.2), (0.18, 0.46), (0.06, 0.58), (0.08, 0.66), (0, 0.66)], toon('jug', '#4a6a8a', thr=0.4), seg=14)
    lathe('bqfplate', (xd + 0.4, yd, -0.13), [(0.15, 0), (0.45, 0.06), (0.0, 0.06)], toon('bowl', '#f0ece0', thr=0.4), seg=16)
    for k in range(5):
        sphere('bqffr%d' % k, (xd + 0.3 + 0.13 * (k % 3), yd - 0.05 * (k // 3), -0.0 + 0.1 * (k // 3)), 0.12, toon('peach', '#f0a080', hi='#ffd8c0', thr=0.4, hthr=0.8), sub=2)

def sc_auction():
    """拍卖会场：暗紫大厅、两层包厢、圆台+玉座光罩+顶聚光、弧形席位。"""
    camera((0, -12, 3.2), (0, 14, 2.2), lens=26)
    layer('far')
    box('acwall', (0, 24, 6), (60, 0.4, 14), toon('acwall', '#2e2244', nz=0.15, nsc=0.3, lines=('Z', 0.7, 0.04, 0.8)))
    mbx = toon('acbox', '#4a2a3a', lines=('X', 1.2, 0.06, 0.7)); mcur = toon('accurt', '#7a2a5a', lines=('X', 3.0, 0.2, 0.45))
    for lv in range(2):
        z = 4.2 + lv * 4.0
        box('acbal%d' % lv, (0, 22.6, z - 0.6), (52, 2.4, 0.4), mbx)
        for k in range(9):
            x = -20 + k * 5
            box('acbw%d%d' % (lv, k), (x, 23.6, z + 1.0), (3.6, 0.2, 2.6), emis('acwin', '#ffcf8a'))
            box('acbc%d%d' % (lv, k), (x - 1.3, 23.4, z + 1.0), (1.0, 0.2, 2.8), mcur); box('acbc2%d%d' % (lv, k), (x + 1.3, 23.4, z + 1.0), (1.0, 0.2, 2.8), mcur)
            box('acbr%d%d' % (lv, k), (x, 21.5, z - 0.1), (4.6, 0.12, 0.7), toon('acrail', '#c8a050', thr=0.4))
    box('acceil', (0, 6, 12.8), (60, 40, 0.4), toon('acceil', '#1a1228'))
    for k, x in enumerate((-14, 14)):
        box('acban%d' % k, (x, 23.0, 2.4), (2.4, 0.1, 4.4), toon('acbanner', '#5a1a4a', lines=('Z', 2, 0.2, 0.5)))
        glyph('acbg%d' % k, '拍' if k == 0 else '卖', (x, 22.9, 2.8), 1.4, toon('acglyph', '#f0d080', glow=False))
    layer('mid')
    box('acfloor', (0, 4, -0.1), (60, 40, 0.2), toon('acfloor', '#2a1e34', lines=('X', 1.2, 0.04, 0.8), hthr=1), nofs=True)
    # 圆台 + 展台光罩
    lathe('acstage', (0, 14, 0), [(5.5, 0), (5.5, 0.8), (5.2, 0.9), (0, 0.9)], toon('acstage', '#5a3a6a', lines=('Z', 3, 0.08, 0.6)), seg=40, smooth=False)
    torus('acstrim', (0, 14, 0.9), 5.3, 0.08, toon('acrail', '#c8a050', thr=0.4), seg=64, rs=6)
    lathe('acped', (0, 14, 0.9), [(0.8, 0), (0.55, 0.3), (0.4, 1.0), (0.7, 1.2), (0, 1.2)], toon('acjade', '#8ad0b0', hi='#e0fff0', thr=0.42, hthr=0.8), seg=16)
    sphere('acglass', (0, 14, 2.9), 0.75, emis('acglass', '#e8d8ff'), sc=(1, 1, 1.1), sub=3)
    halo('acglassh', (0, 13.0, 2.9), 3.0, '#d0b0ff', 0.5, 2.2)
    light_beam('acspot', (0, 13.6, 13), (0, 13.6, 0.9), 2.2, '#f0e0ff', 0.12)
    disc('acspotf', (0, 14, 0.92), 3.2, emis('acspotf', '#7a5a8a'), seg=40, nofs=True)
    box('aclect', (3.8, 13, 1.5), (0.9, 0.6, 1.2), toon('aclect', '#3a1a2a'))
    # 弧形席位
    mch = toon('acchair', '#3a1a2a', lines=('Z', 3, 0.1, 0.5)); mcs = toon('acseat', '#7a2a4a')
    for r_ in range(3):
        R = 9 + r_ * 2.6
        for k in range(15):
            a = math.radians(200 + k * 10); x = math.cos(a) * R; y = 14 + math.sin(a) * R
            if abs(x) < 3.6 and y < 6: continue
            rot = a + math.pi / 2
            box('acs%d_%d' % (r_, k), (x, y, 0.45), (0.8, 0.7, 0.12), mcs, rot=rot)
            bb = V((math.cos(a), math.sin(a), 0)) * 0.35
            box('acsb%d_%d' % (r_, k), (x + bb.x, y + bb.y, 0.95), (0.8, 0.1, 1.0), mch, rot=rot)
    for sd in (-1, 1):
        for k in range(3): lantern('aclan%d%d' % (sd, k), (sd * (10 + k * 3), 8 + k * 4, 7.0), 0.5, col='#b040a0', halo_col='#d070d0', cord=4)
    layer('fg')
    y = -6.5
    box('acfchair', (edge(-0.78, y), y, 0.8), (1.8, 0.25, 2.4), toon('acchairfg', '#2a1020', lines=('Z', 3, 0.1, 0.5)))
    cyl('acfchtop', (edge(-0.78, y) - 1.1, y - 0.15, 2.05), (edge(-0.78, y) + 1.1, y - 0.15, 2.15), 0.1, 0.1, toon('acrail', '#c8a050', thr=0.4), seg=8)
    drape('acfdr', edge(0.55, y), edge(1.1, y), 9.5, 1.0, y + 0.6, toon('accurtfg', '#6a1a4a', lines=('X', 2.0, 0.2, 0.4)), side_gather=0.75)
    yd = -6.0; xd = edge(0.62, yd)
    box('acftab', (xd, yd, -0.15), (1.6, 0.9, 0.12), toon('acchair', '#3a1a2a'))
    cyl('acfpad', (xd - 0.2, yd, -0.1), (xd - 0.25, yd - 0.1, 0.6), 0.03, 0.03, toon('zywood', '#5a4232'), seg=6)
    box('acfpadb', (xd - 0.26, yd - 0.12, 0.8), (0.45, 0.05, 0.4), toon('acpad', '#e8d8b0'))
    glyph('acfpadg', '叁', (xd - 0.26, yd - 0.16, 0.8), 0.3, toon('acpadg', '#2a1a1a', glow=False))

# ======================= 16 景（下） =======================
def sc_lordhall():
    """商家大殿：纵深长殿、金柱两列、高窗斜光、宝座台阶、商字巨匾、铜鼎香烟。"""
    camera((0, -12, 1.8), (0, 20, 3.8), lens=24)
    layer('far')
    box('lhwall', (0, 34, 7), (40, 0.4, 14), toon('lhwall', '#6a4a2a', nz=0.15, nsc=0.3, lines=('Z', 0.7, 0.04, 0.8)))
    box('lhscreen', (0, 33.6, 5.2), (12, 0.2, 7.5), toon('lhscreen', '#2a1e18'))
    ridge('lhscm', -5.6, 5.6, 33.4, 2.6, toon('lhscmtn', '#d8a848', thr=0.3, hthr=1, glow=False), seed=12, depth=0.01, nx=60, base=1.6)
    disc('lhsun', (3.5, 33.45, 7.4), 0.9, toon('lhsun', '#e85a2a', glow=False), seg=24, rot=(D(90), 0, 0), nofs=True)
    for k in range(5): box('lhdst%d' % k, (0, 29.5 - k * 0.7, 0.25 + k * 0.0), (9 - k * 0.0, 0.7, 0.5 + 0.5 * (4 - k)), toon('lhstep', '#c8b8a0', lines=('X', 2, 0.05, 0.7)))
    box('lhdais', (0, 31.5, 1.25), (10, 4, 2.5), toon('lhstep', '#c8b8a0'))
    mg = toon('lhgold', '#e0b048', hi='#fff0b0', thr=0.4, hthr=0.82)
    box('lhthrone', (0, 31.8, 3.4), (2.6, 1.4, 1.8), mg); box('lhthb', (0, 32.4, 4.6), (3.0, 0.3, 2.6), mg)
    for sd in (-1, 1): box('lhtha%d' % sd, (sd * 1.4, 31.7, 3.9), (0.3, 1.4, 0.9), mg)
    box('lhplq', (0, 33.4, 11.0), (7, 0.25, 2.4), toon('lhplq', '#1e2a4a')); box('lhplqb', (0, 33.45, 11.0), (7.6, 0.2, 3.0), mg)
    glyph('lhglyph', '商', (0, 33.2, 11.0), 2.0, toon('lhglyph', '#f8d870', glow=False))
    box('lhceil', (0, 10, 14), (40, 50, 0.4), toon('lhceil', '#3a2414', lines=('Y', 0.4, 0.12, 0.5)))
    for k in range(10): box('lhbeam%d' % k, (0, -6 + k * 4, 13.5), (40, 0.5, 0.6), toon('lhbeam', '#2a5a5a', lines=('X', 1.5, 0.15, 0.5)))
    layer('mid')
    box('lhfloor', (0, 10, -0.1), (40, 50, 0.2), toon('lhfloor', '#a89070', lines=('X', 0.5, 0.04, 0.7), nz=0.1, hthr=1), nofs=True)
    box('lhcarpet', (0, 12, 0.01), (3.6, 34, 0.02), toon('lhcarpet', '#9a2a22', lines=('Y', 1.2, 0.05, 0.6), hthr=1), nofs=True)
    for sd in (-1, 1):
        for k in range(5):
            y = 2 + k * 6; x = sd * 6.5
            cyl('lhpil%d%d' % (sd, k), (x, y, 0), (x, y, 13.5), 0.6, 0.55, mg, seg=16)
            torus('lhpilr%d%d' % (sd, k), (x, y, 10), 0.62, 0.1, toon('lhred', '#b02a22'), seg=24, rs=6)
            cyl('lhpib%d%d' % (sd, k), (x, y, 0), (x, y, 0.5), 0.9, 0.85, toon('lhstep', '#c8b8a0'), seg=12)
        # 侧高窗 + 斜光
        for k in range(4):
            y = 5 + k * 6
            box('lhwin%d%d' % (sd, k), (sd * 12, y, 9), (0.2, 2.6, 3.0), emis('lhwin', '#fff4d8') if sd < 0 else toon('lhwind', '#4a3420'))
            if sd < 0: light_beam('lhbeam%d' % k, (-11.8, y, 9.5), (-2 + k * 0.5, y - 3, 0.02), 1.6, '#fff0c8', 0.13)
        box('lhside%d' % sd, (sd * 12.2, 12, 7), (0.4, 50, 14), toon('lhwall', '#6a4a2a'))
    for sd in (-1, 1):
        lathe('lhding%d' % sd, (sd * 3.6, 22, 0), [(0.7, 0), (1.0, 0.5), (1.1, 1.3), (0.9, 1.55), (0, 1.55)], toon('bronze', '#8a7a4a', thr=0.45), seg=16)
        halo('lhsm%d' % sd, (sd * 3.6, 21.5, 3.0), 1.4, '#ffffff', 0.18, 1.5)
    for sd in (-1, 1):  # 两侧席位
        for k in range(4):
            x, y_ = sd * 4.4, 4 + k * 5.5
            box('lhseat%d%d' % (sd, k), (x, y_, 0.42), (1.6, 1.0, 0.12), toon('lhdesk', '#4a2a1a'))
            for q in (-1, 1): box('lhsl%d%d%d' % (sd, k, q), (x + q * 0.7, y_, 0.2), (0.1, 0.9, 0.4), toon('lhdesk', '#4a2a1a'))
            cyl('lhcu%d%d' % (sd, k), (x + sd * 0.9, y_, 0), (x + sd * 0.9, y_, 0.15), 0.42, 0.4, toon('lhcush', '#9a2a22'), seg=12)
    layer('fg')
    y = -5.5
    cyl('lhfpil', (edge(-0.9, y), y, -1), (edge(-0.9, y), y, 12), 0.75, 0.72, mg, seg=18)
    torus('lhfpr', (edge(-0.9, y), y, 6.5), 0.78, 0.12, toon('lhred', '#b02a22'), seg=24, rs=6)
    box('lhfban', (edge(-0.7, y), y + 0.4, 5.0), (0.9, 0.08, 5.5), toon('lhfban', '#9a2a22', lines=('Z', 2, 0.15, 0.5)))
    lathe('lhfding', (edge(0.88, y), y, -1.0), [(0.6, 0), (0.85, 0.45), (0.95, 1.1), (0.75, 1.3), (0, 1.3)], toon('bronze', '#8a7a4a', thr=0.45), seg=16)

def sc_pavilion10():
    """城外十里长亭·黄昏：长方长亭+美人靠、垂柳、古道远去、远城剪影、十里亭碑。"""
    camera((0, -12, 1.8), (0, 30, 3.4), lens=28)
    layer('far')
    mtn_layers('p10m', [(520, 60, '#a888b0', 91, -800, 800), (320, 28, '#8a7098', 92, -500, 500)])
    mct = toon('p10city', '#6a5078', nz=0, thr=0.5, hthr=1)
    box('p10cw', (-90, 260, 2), (70, 3, 4), mct)
    for k in range(6): hall('p10ch%d' % k, (-120 + k * 12, 262 + (k % 2) * 6, 3), 4, 2.4, 2.6, tile='#5a4068', ridge='#4a3058', pillar='#5a4068', wall='#6a5078', base='#6a5078', tiers=1 + k % 2, ncol=3, plat_h=0.2)
    for k in range(4):
        cloud('p10cl%d' % k, (-160 + k * 120, 420, 40 + 14 * k), 34, toon('cl_p10', '#ffb890', shade='#c890a8', hi='#ffe0b0', nz=0.2, nsc=0.03, thr=0.5, hthr=0.8), seed=k + 900, n=8, flat=0.28)
    layer('mid')
    ground('p10g', '#b89a5a', amp=0.5, mat=toon('p10ground', '#b89a5a', nz=0.25, nsc=0.08, thr=0.42, hthr=1, patch=('#d8b870', 0.06, 0.58)))
    def rx(y): return -0.4 * y - 1.0 + 1.5 * math.sin(y * 0.04)
    vs = []; f = []; ny = 50
    for j in range(ny + 1):
        y = -14 + 300 * (j / ny) ** 1.8; w = 2.6
        vs += [V((rx(y) - w, y, 0.04)), V((rx(y) + w, y, 0.04))]
    f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(ny)]
    mkobj('p10road', vs, f, toon('p10road', '#d8b080', nz=0.2, nsc=0.4, thr=0.42, hthr=1), nofs=True, recalc=False)
    # 长亭（4×2 柱，庑殿顶）
    c = V((8.5, 13, 0)); mp = toon('p10pil', '#9a3428', nz=0.1); mb = toon('p10base', '#b8ae9c')
    box('p10plat', c + V((0, 0, 0.3)), (9.4, 4.4, 0.6), mb)
    for i in range(4):
        for j in (-1, 1):
            p = c + V((-3.9 + i * 2.6, j * 1.8, 0.6)); cyl('p10c%d%d' % (i, j), p, p + V((0, 0, 3.2)), 0.16, 0.14, mp, seg=10)
    for j in (-1, 1):
        cyl('p10bm%d' % j, c + V((-4.1, j * 1.8, 3.6)), c + V((4.1, j * 1.8, 3.6)), 0.14, 0.14, mp, seg=6, smooth=False)
        cyl('p10bn%d' % j, c + V((-3.9, j * 1.8, 1.1)), c + V((3.9, j * 1.8, 1.1)), 0.08, 0.08, mp, seg=6)
        box('p10seat%d' % j, c + V((0, j * 1.6, 0.95)), (7.8, 0.5, 0.1), toon('p10seat', '#6a3a2a'))
    roof_hip('p10roof', c + V((0, 0, 3.75)), 5.0, 2.4, 1.6, toon('p10tile', '#3a3a52', lines=('X', 4, 0.18, 0.5)), lift=0.5, over=1.2, thick=0.18, ridge_mat=toon('p10ridge', '#2a2a3e'))
    box('p10plq', c + V((0, -2.3, 3.4)), (1.8, 0.1, 0.55), toon('bqplq', '#2a1a40'))
    glyph('p10plqg', '十里亭', c + V((0, -2.37, 3.4)), 0.38, toon('p10gl', '#f0d080', glow=False))
    # 碑
    box('p10stele', (-5.2, 9, 1.1), (1.0, 0.35, 2.2), toon('p10stele', '#8a8a90', thr=0.45, lines=('Z', 3, 0.05, 0.7)))
    lathe('p10stb', (-5.2, 9, 0), [(0.7, 0), (0.7, 0.2), (0, 0.2)], toon('p10stele', '#8a8a90'), seg=4, smooth=False, rot=math.pi / 4)
    glyph('p10stg', '十', (-5.2, 8.8, 1.6), 0.5, toon('p10stink', '#3a3040', glow=False)); glyph('p10stg2', '里', (-5.2, 8.8, 1.0), 0.5, toon('p10stink', '#3a3040', glow=False))
    willow('p10wil0', (13.5, 18, 0), 8, seed=1, leaf='#8a9a4a', trunk='#5a4632')
    willow('p10wil1', (-11, 16, 0), 7.5, seed=2, leaf='#7a8a48', trunk='#5a4632')
    willow('p10wil2', (-20, 30, 0), 7, seed=3, leaf='#7a8a48', trunk='#5a4632')
    for k in range(5):
        rr = random.Random(k + 910); x = rr.uniform(-16, 16); y = rr.uniform(4, 20)
        if abs(x) < 4 or abs(x - rx(y)) < 3: continue
        rock('p10r%d' % k, (x, y, 0), rr.uniform(0.4, 0.9), toon('p10rock', '#8a7a80'), seed=k)
    grass('p10gr', (0, 10, 0), (16, 6), 150, 0.55, '#a08848', seed=9)
    layer('fg')
    y = -6.5; top = 1.8 + (y + 12) * math.tan(D(16)) * 0.95
    mwl = toon('willowfg', '#6a7a40', nz=0.1); rr = random.Random(77)
    for k in range(10):
        x0 = edge(0.42 + k * 0.065, y); ln = rr.uniform(1.6, 3.2)
        p0 = V((x0, y, top + 0.4)); p1 = V((x0 + rr.uniform(-0.3, 0.2), y - 0.05, top + 0.4 - ln))
        cyl('p10fwb%d' % k, p0, p1, 0.02, 0.01, mwl, seg=4, smooth=False)
        vs = []; f = []
        for j in range(10):
            q = p0.lerp(p1, (j + 1) / 11); sd = (-1) ** j; ll = rr.uniform(0.26, 0.36)
            b = len(vs); vs += [q, q + V((sd * ll * 0.25, -0.02, -ll * 0.35)), q + V((sd * ll * 0.35, -0.02, -ll)), q + V((sd * ll * 0.05, -0.02, -ll * 0.5))]; f.append((b, b + 1, b + 2, b + 3))
        mkobj('p10fwl%d' % k, vs, f, mwl, recalc=False, nofs=True)
    grass('p10fgr', (edge(-0.85, y), y, 0), (1.5, 0.6), 80, 1.0, '#7a6a38', seed=13, lean=0.5)
    rock('p10fr', (edge(-0.98, y), y, -1.3), 1.6, toon('p10rockfg', '#5a4a5a', thr=0.5), seed=31)

def sc_boudoir():
    """深夜闺房：圆月窗冷光竹影、帐幔床、书案烛台、墙上通缉令画像、屏风。"""
    camera((0, -9, 1.6), (0, 10, 2.1), lens=26)
    layer('far')
    box('bdwall', (0, 7.5, 3.5), (30, 0.3, 7), toon('bdwall', '#4a4258', nz=0.15, nsc=0.3, lines=('Z', 0.5, 0.03, 0.85)))
    box('bdceil', (0, 0, 6.2), (30, 20, 0.3), toon('bdceil', '#1e1a28', lines=('Y', 0.6, 0.12, 0.5)))
    # 圆月窗（右）
    c = V((4.2, 7.3, 3.2))
    disc('bdmoonw', c + V((0, 0.05, 0)), 1.7, emis('bdmoon', '#6a88c8'), seg=48, rot=(D(90), 0, 0), nofs=True)
    disc('bdmoonin', c + V((0.5, 0.0, 0.5)), 0.4, emis('bdmoondisc', '#e8f0ff'), seg=24, rot=(D(90), 0, 0), nofs=True)
    torus('bdmoonf', c - V((0, 0.05, 0)), 1.75, 0.14, toon('bdwood', '#3a2420'), seg=48, rs=6, rot=(D(90), 0, 0))
    ml = toon('bdlat', '#2a1a18')
    for i in range(5):
        u = -1.2 + i * 0.6; hh = math.sqrt(max(0, 1.7 ** 2 - u ** 2))
        box('bdlv%d' % i, c + V((u, -0.08, 0)), (0.05, 0.05, 2 * hh), ml); box('bdlh%d' % i, c + V((0, -0.08, u)), (2 * hh, 0.05, 0.05), ml)
    for k in range(4):  # 竹影
        cyl('bdbam%d' % k, c + V((-1.0 + k * 0.5, 0.02, -1.6)), c + V((-0.8 + k * 0.5, 0.02, 1.6)), 0.04, 0.04, emis('bdbam', '#2a3858'), seg=4, smooth=False, nofs=True)
        for j in range(3):
            q = c + V((-0.9 + k * 0.5 + 0.05 * j, 0.01, -0.6 + j * 0.7)); b = box('bdbl%d%d' % (k, j), q, (0.45, 0.02, 0.08), emis('bdbam', '#2a3858'), rot=0, nofs=True)
    # 通缉令（左墙）
    pc = V((-3.0, 7.3, 3.6))
    box('bdpost', pc, (1.3, 0.04, 1.9), toon('bdpaper', '#e8d8a8', shade='#a08a60', thr=0.3, hthr=1, nz=0.05))
    glyph('bdpg', '通缉', pc + V((0, -0.04, 0.72)), 0.28, toon('bdink', '#1a1418', glow=False))
    mink = emis('bdinkf', '#2a2024')
    torus('bdface', (0, 0, 0), 0.26, 0.018, mink, seg=24, rs=4, rot=(D(90), 0, 0), nofs=True); OBJS[-1].scale = (0.8, 1, 1.1); OBJS[-1].location = pc + V((0, -0.04, 0.12))
    sphere('bdhair', pc + V((0, -0.03, 0.34)), 0.27, mink, sc=(0.95, 0.1, 0.45), sub=2)
    for sd in (-1, 1):
        box('bdeye%d' % sd, pc + V((sd * 0.09, -0.05, 0.13)), (0.08, 0.01, 0.015), mink)
        cyl('bdsh%d' % sd, pc + V((sd * 0.12, -0.04, -0.17)), pc + V((sd * 0.42, -0.04, -0.5)), 0.015, 0.015, mink, seg=4, smooth=False, nofs=True)
    box('bdseal', pc + V((0.42, -0.04, -0.72)), (0.2, 0.01, 0.2), emis('bdseal', '#b02024'))
    # 屏风（中后）
    for k in range(4):
        box('bdscr%d' % k, (-0.9 + k * 0.9, 6.2, 1.5), (0.86, 0.08, 3.0), toon('bdscreen', '#c8b8a0', lines=('Z', 1.4, 0.05, 0.7)), rot=(0.15 if k % 2 else -0.15))
    ridge('bdscrm', -1.3, 1.3, 6.1, 0.7, toon('bdscrink', '#6a6a7a', thr=0.3, hthr=1, glow=False), seed=4, depth=0.01, nx=24, base=1.2)
    layer('mid')
    box('bdfloor', (0, 0, -0.1), (30, 20, 0.2), toon('bdfloor', '#3a2a28', lines=('X', 0.6, 0.04, 0.7)), nofs=True)
    disc('bdmoonfl', (0, 0, 0.01), 1.6, emis('bdmoonfl', '#3a4468'), seg=32, nofs=True); OBJS[-1].scale = (1, 1.6, 1); OBJS[-1].location = (3.2, 3.5, 0)
    # 床（右）
    mwd = toon('bdwood', '#3a2420')
    box('bdbed', (6.0, 4.5, 0.45), (3.4, 2.2, 0.5), mwd); box('bdbedm', (6.0, 4.5, 0.75), (3.2, 2.0, 0.15), toon('bdquilt', '#a85a7a', lines=('X', 2, 0.1, 0.6)))
    for i in (-1, 1):
        for j in (-1, 1): cyl('bdbp%d%d' % (i, j), (6 + i * 1.65, 4.5 + j * 1.05, 0), (6 + i * 1.65, 4.5 + j * 1.05, 4.0), 0.07, 0.07, mwd, seg=6)
    box('bdcanopy', (6.0, 4.5, 4.05), (3.6, 2.4, 0.2), mwd)
    mgz = toon('bdgauze', '#c890b0', lines=('X', 3.0, 0.15, 0.5))
    drape('bdbcl', 4.3, 5.2, 3.95, 0.2, 3.4, mgz, side_gather=0.5); drape('bdbcr', 6.8, 7.7, 3.95, 0.2, 3.4, mgz, side_gather=0.0)
    # 书案 + 烛台 + 铜镜 + 书
    dc = V((-4.6, 2.6, 0))
    box('bddesk', dc + V((0, 0, 0.8)), (2.4, 1.0, 0.1), mwd)
    for i in (-1, 1):
        for j in (-1, 1): box('bddl%d%d' % (i, j), dc + V((i * 1.1, j * 0.42, 0.4)), (0.1, 0.1, 0.8), mwd)
    candle('bdcdl', dc + V((0.6, 0, 1.0)), h=0.4, r=0.06, col='#f0e8d0', seed=3, halo_r=1.6)
    box('bdbook', dc + V((-0.5, 0, 0.88)), (0.6, 0.45, 0.06), toon('bdbook', '#e8dcc0'))
    lathe('bdmirror', dc + V((-0.1, 0.3, 0.85)), [(0.1, 0), (0.06, 0.2), (0, 0.2)], toon('bronze', '#8a7a4a'), seg=8)
    disc('bdmir', dc + V((-0.1, 0.28, 1.35)), 0.3, toon('bdmirf', '#c8b880', thr=0.4), seg=24, rot=(D(80), 0, 0))
    cyl('bdstool', dc + V((0.2, -0.9, 0)), dc + V((0.2, -0.9, 0.45)), 0.3, 0.3, mwd, seg=10)
    for sd in (-1, 1): drape('bdwcur%d' % sd, 4.2 + sd * 1.8 - 0.4, 4.2 + sd * 1.8 + 0.4, 5.6, 1.2, 6.9, toon('bdcurt', '#5a3a5a', lines=('X', 3, 0.15, 0.5)))
    layer('fg')
    y = -5.0
    xc = edge(-0.86, y)
    cyl('bdfstand', (xc, y, -1), (xc, y, 1.3), 0.05, 0.05, toon('bronze', '#8a7a4a'), seg=8)
    candle('bdfcdl', (xc, y, 1.4), h=0.5, r=0.09, col='#d02828', seed=7, halo_r=2.2)
    drape('bdfgz', edge(0.6, y), edge(1.1, y), 4.8, -0.5, y + 0.5, mgz, side_gather=0.7)
    cyl('bdftas', (edge(0.15, y), y, 4.8), (edge(0.15, y), y, 3.8), 0.02, 0.02, toon('cord', '#2a1a10'), seg=4)
    lathe('bdftasl', (edge(0.15, y), y, 3.2), [(0.0, 0), (0.12, 0.1), (0.05, 0.6), (0, 0.62)], toon('lan_tas2', '#a02030'), seg=8)

def sc_gully():
    """南疆地沟·云端：两侧赭红层理峭壁、一线天上方亮云层+光束、蕨与垂藤、溪石。"""
    camera((0, -12, 1.6), (0, 20, 8.5), lens=24)
    layer('far')
    mcf = toon('gycliff_far', '#a07068', nz=0.2, nsc=0.08, thr=0.48, hthr=1, lines=('Z', 0.5, 0.08, 0.75))
    for sd in (-1, 1):
        cliff('gyfc%d' % sd, sd * 16, sd, 40, 220, -2, 70, mcf, seed=sd + 5, amp=4.0, lean=-0.1)
    mcl = toon('cl_gy', '#ffffff', shade='#d8d0e0', hi='#fffaf0', nz=0.2, nsc=0.03, thr=0.5, hthr=0.82)
    for k in range(10):
        rr = random.Random(k + 1000); cloud('gycl%d' % k, (-60 + k * 13, rr.uniform(90, 140), rr.uniform(55, 75)), rr.uniform(14, 22), mcl, seed=k + 1000, n=8, flat=0.35)
    halo('gyhalo', (0, 90, 70), 40, '#fff8e0', 0.45, 2.0)
    for k in range(4):
        light_beam('gybeam%d' % k, (-12 + k * 8, 80, 70), (-5 + k * 3.5, 20, 0), 3.0, '#fff6e0', 0.12)
    layer('mid')
    mc = toon('gycliff', '#8a5a4a', nz=0.25, nsc=0.12, thr=0.48, hthr=0.9, lines=('Z', 0.4, 0.08, 0.7), patch=('#6a7a4a', 0.12, 0.66))
    for sd in (-1, 1):
        cliff('gyc%d' % sd, sd * 8.5, sd, -14, 44, -2, 46, mc, seed=sd + 1, amp=2.6, lean=-0.06 if sd < 0 else -0.04)
    grid('gyfloor', -12, 12, -14, 44, 30, 40, lambda x, y: 0.4 * noise.noise(V((x * 0.3, y * 0.3, 0))) + max(0, abs(x) - 5) * 0.4,
         toon('gyfl', '#6a5048', nz=0.25, nsc=0.3, thr=0.45, hthr=1, patch=('#5a6a44', 0.15, 0.6)), smooth=False, nofs=True)
    vs = []; f = []
    for j in range(31):
        y = 5 + 40 * j / 30; x = 3.0 * math.sin(y * 0.15) + 4.5; w = 0.45
        vs += [V((x - w, y, 0.06)), V((x + w, y, 0.06))]
    mkobj('gystream', vs, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(30)], emis('gystream', '#8aa0b4'), nofs=True, recalc=False)
    for k in range(14):
        rr = random.Random(k + 1010); x = rr.uniform(-7, 7); y = rr.uniform(2, 40)
        if abs(x) < 3.5 and y < 6: continue
        rock('gyr%d' % k, (x, y, 0), rr.uniform(0.4, 1.3), toon('gyrock', '#7a5e56', thr=0.45), seed=k)
    mv = toon('gyvine', '#4a7a3a', nz=0.1)
    for k in range(18):
        rr = random.Random(k + 1020); sd = 1 if k % 2 else -1; y = rr.uniform(2, 36); z0 = rr.uniform(8, 24); x = sd * (7.2 - 0.06 * z0)
        cyl('gyvn%d' % k, (x, y, z0), (x - sd * 0.2, y - 0.1, z0 - rr.uniform(3, 8)), 0.05, 0.03, mv, seg=4, smooth=False)
        grass('gyfern%d' % k, (sd * rr.uniform(4.5, 6.5), y, 0), (0.8, 0.5), 14, 0.9, '#5a8a4a', seed=k, lean=0.6)
    layer('fg')
    y = -5.5
    mrf = toon('gyrockfg', '#5a3a34', nz=0.3, nsc=0.2, thr=0.5, hthr=0.95)
    rock('gyfl0', (edge(-1.15, y), y, 1.5), 2.6, mrf, seed=81, rough=0.5, flatten=1.8)
    rock('gyfr0', (edge(1.15, y), y, 1.0), 2.2, mrf, seed=82, rough=0.5, flatten=1.6)
    top = 1.6 + (y + 12) * math.tan(D(22)) * 0.9
    for k in range(9):
        rr = random.Random(k + 1030); x = edge(rr.choice([-1, 1]) * rr.uniform(0.55, 1.0), y)
        cyl('gyfvn%d' % k, (x, y, top + 2), (x + rr.uniform(-0.2, 0.2), y, top + 2 - rr.uniform(1.5, 3.5)), 0.04, 0.025, mv, seg=4, smooth=False)
    grass('gyffern', (edge(0.85, y), y, 0), (1.4, 0.5), 50, 1.2, '#3a6a32', seed=21, lean=0.6)

def sc_maze():
    """胎土迷宫（梦境）：粉陶色圆润迷宫墙层层递远、拱门、金色光花、浮空土岛、远处温润光茧。"""
    camera((0, -12, 4.4), (0, 20, 1.8), lens=26)
    layer('far')
    sphere('mzcoc', (0, 160, 24), 16, emis('mzcoc', '#fff0d8'), sc=(0.8, 0.8, 1.05), sub=3)
    halo('mzcoch', (0, 140, 24), 70, '#ffe0b0', 0.55, 1.8)
    mw = toon('mzwall_far', '#d89a90', hi='#ffd8c8', thr=0.48, hthr=0.86, nz=0.15)
    for k in range(40):
        rr = random.Random(k + 1100); x = rr.uniform(-120, 120); y = rr.uniform(50, 130)
        if abs(x) < 8 and y < 100: continue
        box('mzfw%d' % k, (x, y, 2.5), (rr.uniform(6, 16), 2.0, 5), mw, rot=(0 if k % 2 else math.pi / 2), bevel=0.6)
    for k in range(7):
        rr = random.Random(k + 1110); rock('mzisl%d' % k, (rr.uniform(-90, 90), rr.uniform(90, 160), rr.uniform(18, 45)), rr.uniform(4, 8), toon('mzisl', '#c88a80', hi='#ffd0c0', thr=0.5, hthr=0.85), seed=k, flatten=0.5)
    layer('mid')
    box('mzfloor', (0, 30, -0.2), (300, 120, 0.4), toon('mzfloor', '#e8b8a8', nz=0.2, nsc=0.2, thr=0.42, hthr=1), nofs=True)
    mwm = toon('mzwall', '#d08a80', hi='#ffd0c0', thr=0.46, hthr=0.86, nz=0.18, nsc=0.3, lines=('Z', 0.9, 0.05, 0.85))
    walls = [(-8, 11, 6, 0), (8.5, 9, 5, 0), (-10.5, 14, 6, 1), (10.5, 12, 6, 1), (-3, 18, 6, 0), (8, 20, 7, 0), (-12, 24, 8, 0), (2, 28, 10, 0), (13, 30, 6, 1), (-6, 34, 8, 1),
             (-16, 10, 10, 1), (16, 16, 10, 1), (-20, 30, 10, 0), (20, 34, 10, 0)]
    mwm2 = toon('mzwall2', '#c07a78', hi='#f0c0b0', thr=0.46, hthr=0.88, nz=0.22, nsc=0.25)
    mwm3 = toon('mzwall3', '#dca090', hi='#ffe0d0', thr=0.46, hthr=0.86, nz=0.22, nsc=0.25)
    for k, (x, y, L_, vert) in enumerate(walls):
        hh = (4.4, 6.2, 5.2, 7.0)[k % 4]; mm = (mwm2, mwm3, mwm2, mwm3)[k % 4]
        box('mzw%d' % k, (x, y, hh / 2), (L_, 1.6, hh) if not vert else (1.6, L_, hh), mm, bevel=0.75)
        sphere('mzwc%d' % k, (x, y, hh), 0.9, mm, sc=((L_ / 2 if not vert else 0.9), (0.9 if not vert else L_ / 2), 0.35), sub=2)
        for zz in (1.4,):
            box('mzv%d_%.1f' % (k, zz), (x, y - (0.82 if not vert else 0), zz), (L_ * 0.9, 0.04, 0.08) if not vert else (0.04 + 1.64, L_ * 0.9, 0.08), emis('mzvein', '#ffd070'), nofs=True)
    # 拱门（中后）
    # 佛光莲纹（陆畏因）：地面金色莲花曼陀罗
    rune_ring('mzlotus_r', (0, 16, 0.02), 5.5, 0.5, '#ffd070', n=24, seed=3)
    ml_ = emis('mzlotus', '#ffe08a')
    for k in range(12):
        a = 2 * math.pi * k / 12; vs = [V((0, 16, 0.03))]
        for j in range(9):
            t = j / 8; r = 4.6 * t; w = 0.9 * math.sin(math.pi * t)
            vs.append(V((math.cos(a) * r - math.sin(a) * w, 16 + math.sin(a) * r + math.cos(a) * w, 0.03)))
        for j in range(8, -1, -1):
            t = j / 8; r = 4.6 * t; w = 0.9 * math.sin(math.pi * t)
            vs.append(V((math.cos(a) * r + math.sin(a) * w, 16 + math.sin(a) * r - math.cos(a) * w, 0.03)))
        n_ = len(vs); f_ = [(0, i, i + 1) for i in range(1, n_ - 1)]
        vs2 = []; f2 = []
        for (i0, i1, i2) in f_: pass
        # 只描花瓣外缘：细线条
        for i in range(1, n_ - 1):
            p, q = vs[i], vs[i + 1]; d = (q - p); d.z = 0
            if d.length < 1e-4: continue
            nn = V((-d.y, d.x, 0)).normalized() * 0.12
            bb = len(vs2); vs2 += [p - nn, p + nn, q + nn, q - nn]; f2.append((bb, bb + 1, bb + 2, bb + 3))
        mkobj('mzpetal%d' % k, vs2, f2, ml_, nofs=True, recalc=False)
    torus('mzarch', (0, 22, 2.6), 2.2, 0.45, mwm, seg=40, rs=10, rot=(D(90), 0, 0))
    for sd in (-1, 1): box('mzarchp%d' % sd, (sd * 2.2, 22, 1.3), (0.9, 0.9, 2.6), mwm, bevel=0.3)
    mfl = toon('mzflw', '#ffd060', hi='#fff4c0', thr=0.4, hthr=0.8, glow=False)
    for k in range(16):
        rr = random.Random(k + 1120); x = rr.uniform(-12, 12); y = rr.uniform(2, 26)
        if abs(x) < 3.5 and y < 8: continue
        cyl('mzst%d' % k, (x, y, 0), (x, y, 0.7), 0.03, 0.03, toon('mzstem', '#a8b878'), seg=4)
        for j in range(5):
            a = j * 1.2566; sphere('mzpt%d_%d' % (k, j), (x + 0.12 * math.cos(a), y, 0.75 + 0.12 * math.sin(a)), 0.09, mfl, sc=(1, 0.4, 1), sub=1, smooth=False)
        halo('mzflh%d' % k, (x, y - 0.3, 0.75), 0.6, '#ffe080', 0.4, 2.0)
    layer('fg')
    y = -6.0
    mwf = toon('mzwallfg', '#b87068', hi='#e8a898', thr=0.48, hthr=0.9, nz=0.18)
    box('mzfw_l', (edge(-0.95, y), y + 0.5, 1.8), (2.0, 1.6, 5.0), mwf, bevel=0.6)
    box('mzfw_r', (edge(0.98, y), y + 0.8, 1.2), (1.6, 2.2, 3.4), mwf, bevel=0.6)
    for k in range(5):
        rr = random.Random(k + 1130); sphere('mzfp%d' % k, (edge(rr.choice([-1, 1]) * rr.uniform(0.5, 0.9), y), y - 0.2, rr.uniform(1, 4)), 0.08, toon('mzpetal', '#ffc0d0', glow=False), sc=(1, 0.3, 0.6), sub=1, smooth=False)

def sc_bridal():
    """洞房花烛（梦境一世）：深红内室、窗上双喜剪纸、大红帐床、案上一对红烛、彩绸垂挂。"""
    camera((0, -9, 1.6), (0, 10, 2.1), lens=26)
    layer('far')
    box('brwall', (0, 7.5, 3.5), (30, 0.3, 7), toon('brwall', '#7a1a1e', nz=0.15, nsc=0.3, lines=('Z', 0.5, 0.03, 0.85)))
    box('brceil', (0, 0, 6.2), (30, 20, 0.3), toon('brceil', '#2a0a0c', lines=('Y', 0.6, 0.12, 0.5)))
    # 中间格窗 + 双喜
    wc = V((0, 7.3, 3.4))
    box('brwin', wc + V((0, 0.05, 0)), (3.2, 0.06, 2.6), emis('brwinl', '#f0c8a0'))
    ml = toon('brlat', '#4a1010')
    for i in range(7):
        u = -1.6 + i * 3.2 / 6; box('brlv%d' % i, wc + V((u, -0.02, 0)), (0.06, 0.06, 2.6), ml)
    for i in range(6):
        u = -1.3 + i * 2.6 / 5; box('brlh%d' % i, wc + V((0, -0.02, u)), (3.2, 0.06, 0.06), ml)
    box('brwinf', wc - V((0, 0.06, 0)), (3.6, 0.04, 3.0), ml); box('brwinf2', wc - V((0, 0.02, 0)), (3.3, 0.04, 2.7), emis('brwinl', '#f0c8a0'))
    shuangxi('brxi', (0, 7.18, 3.4), 1.3, toon('brxi', '#d81820', glow=False))
    for sd in (-1, 1):
        drape('brwc%d' % sd, sd * 1.8 - 0.5, sd * 1.8 + 0.5, 5.4, 1.4, 7.1, toon('brcurt', '#b8202a', lines=('X', 3, 0.15, 0.5)), side_gather=0.6)
        shuangxi('brxs%d' % sd, (sd * 5.5, 7.3, 3.6), 0.9, toon('brxi2', '#e8b040', glow=False))
    layer('mid')
    box('brfloor', (0, 0, -0.1), (30, 20, 0.2), toon('brfloor', '#4a1a1a', lines=('X', 0.6, 0.04, 0.7)), nofs=True)
    box('brrug', (0, 2.5, 0.01), (6, 4, 0.02), toon('brrug', '#a81c24', nz=0.05, hthr=1), nofs=True)
    # 婚床（右，大红帐）
    mwd = toon('brwood', '#5a1810'); mgold = toon('brgold', '#e0a838', thr=0.4)
    box('brbed', (6.2, 4.8, 0.5), (3.6, 2.4, 0.6), mwd); box('brquilt', (6.2, 4.8, 0.88), (3.4, 2.2, 0.2), toon('brquilt', '#d82830', lines=('X', 2.5, 0.08, 0.7)))
    for i in (-1, 1):
        for j in (-1, 1): cyl('brbp%d%d' % (i, j), (6.2 + i * 1.75, 4.8 + j * 1.15, 0), (6.2 + i * 1.75, 4.8 + j * 1.15, 4.4), 0.09, 0.09, mwd, seg=6)
    box('brcanopy', (6.2, 4.8, 4.45), (3.9, 2.7, 0.3), mgold)
    mcurt = toon('brbedc', '#c81c28', lines=('X', 3.0, 0.15, 0.5))
    drape('brbcl', 4.3, 5.3, 4.3, 0.1, 3.4, mcurt, side_gather=0.55); drape('brbcr', 7.1, 8.2, 4.3, 0.1, 3.4, mcurt)
    for k in range(4): swag('brbsw%d' % k, (4.3 + k * 0.95, 3.35, 4.3), (5.25 + k * 0.95, 3.35, 4.3), 0.35, 0.2, mgold)
    # 案 + 红烛一对
    tc = V((0, 5.2, 0))
    box('brtable', tc + V((0, 0, 0.9)), (6.4, 1.0, 0.12), mwd)
    for i in (-1, 1):
        for j in (-1, 1): box('brtl%d%d' % (i, j), tc + V((i * 3.0, j * 0.4, 0.45)), (0.12, 0.12, 0.9), mwd)
    box('brtcloth', tc + V((0, -0.52, 0.7)), (6.4, 0.04, 0.45), toon('brtcl', '#d02028', lines=('X', 4, 0.1, 0.6)))
    for sd in (-1, 1): candle('brcd%d' % sd, tc + V((sd * 2.6, 0, 1.12)), h=0.8, r=0.1, col='#d81c20', seed=sd + 5, halo_r=2.0, xi=True)
    for k, x in enumerate((-1.2, -0.7, 0.7, 1.2)):
        lathe('brcup%d' % k, tc + V((x, 0, 0.96)), [(0.03, 0), (0.06, 0.04), (0.09, 0.14), (0, 0.14)], mgold, seg=10)
    lathe('brwjug', tc + V((0, 0.1, 0.96)), [(0.1, 0), (0.18, 0.15), (0.15, 0.4), (0.05, 0.5), (0.06, 0.58), (0, 0.58)], toon('brjug', '#e8e0d0', thr=0.4), seg=12)
    bowl_set('brfruit', tc + V((1.8, 0.1, 0.96)), seed=4, food=('#e85a3a', '#f0c040', '#d84a6a'))
    for k in range(3): swag('brsw%d' % k, (-7 + k * 4.6, 6.5, 6.0), (-2.4 + k * 4.6, 6.5, 6.0), 0.8, 0.35, toon('brsilk', '#e02a30', lines=('X', 3, 0.1, 0.6)))
    for k in range(4): sphere('brflw%d' % k, (-6.9 + k * 4.6, 6.4, 5.95), 0.35, toon('brflw', '#e02a30', hi='#ff8a8a', thr=0.45, hthr=0.8), sc=(1, 0.7, 1), sub=2, smooth=False, disp=0.3, seed=k)
    layer('fg')
    y = -5.0
    drape('brfcl', edge(-1.1, y), edge(-0.55, y), 5.0, -0.5, y + 0.5, toon('brcurtfg', '#a01420', lines=('X', 2.0, 0.2, 0.4)), side_gather=0.7)
    swag('brfsw', (edge(-1.0, y), y + 0.3, 5.2), (edge(1.0, y), y + 0.3, 5.2), 0.6, 0.4, toon('brsilk', '#e02a30', lines=('X', 3, 0.1, 0.6)))
    cyl('brftas', (edge(0.86, y), y, 4.6), (edge(0.86, y), y, 3.2), 0.025, 0.025, mgold, seg=4)
    lathe('brftasl', (edge(0.86, y), y, 2.4), [(0.0, 0), (0.16, 0.12), (0.06, 0.8), (0, 0.82)], toon('lan_tas2', '#a02030'), seg=8)

def sc_demonmanor():
    """魔头府（梦境二世）：黑石大殿、血月圆窗、骷髅宝座、垂挂血旗、火盆、尖刺柱与铁链。"""
    camera((0, -12, 1.8), (0, 18, 3.6), lens=26)
    layer('far')
    box('dmwall', (0, 24, 7), (50, 0.4, 14), toon('dmwall', '#241a20', nz=0.25, nsc=0.3, lines=('Z', 1.2, 0.06, 0.7)))
    c = V((0, 23.6, 8.6))
    disc('dmmoonw', c, 3.4, emis('dmsky', '#3a0a14'), seg=48, rot=(D(90), 0, 0), nofs=True)
    disc('dmmoon', c - V((0, 0.05, -0.4)), 1.8, emis('dmmoon', '#e02a2a'), seg=48, rot=(D(90), 0, 0), nofs=True)
    halo('dmmoonh', c - V((0, 0.3, -0.4)), 5.0, '#ff3a2a', 0.4, 2.0)
    torus('dmmoonf', c - V((0, 0.1, 0)), 3.5, 0.3, toon('dmstone', '#3a2a30', thr=0.48), seg=48, rs=8, rot=(D(90), 0, 0))
    for k in range(12):
        a = k * math.pi / 6; cyl('dmmsp%d' % k, c + V((math.cos(a) * 3.6, -0.2, math.sin(a) * 3.6)), c + V((math.cos(a) * 4.6, -0.2, math.sin(a) * 4.6)), 0.2, 0.0, toon('dmstone', '#3a2a30'), seg=5, smooth=False)
    for sd in (-1, 1):
        for k in range(2):
            x = sd * (7 + k * 6)
            box('dmban%d%d' % (sd, k), (x, 23.5, 7), (2.0, 0.1, 8), toon('dmban', '#8a1018', lines=('Z', 1.5, 0.2, 0.5)))
            glyph('dmbg%d%d' % (sd, k), '魔', (x, 23.4, 8.5), 1.2, toon('dmglyph', '#1a0608', glow=False))
    box('dmdais', (0, 21, 0.7), (10, 4, 1.4), toon('dmstone', '#3a2a30', lines=('X', 1.5, 0.05, 0.7)))
    for k in range(3): box('dmdst%d' % k, (0, 18.6 - k * 0.5, 0.23 + 0 * k), (5, 0.5, 1.4 - k * 0.45), toon('dmstone', '#3a2a30'))
    mbone = toon('dmbone', '#c8b8a0', thr=0.45, hthr=0.9)
    box('dmthrone', (0, 21.5, 2.3), (2.6, 1.6, 1.8), toon('dmthr', '#1a1014')); box('dmthb', (0, 22.2, 3.9), (3.0, 0.4, 3.4), toon('dmthr', '#1a1014'))
    for k in range(5):
        sphere('dmsk%d' % k, (-1.2 + k * 0.6, 22.0, 5.4 + 0.3 * (k == 2)), 0.32, mbone, sc=(0.85, 1, 1), sub=2)
    for sd in (-1, 1): cyl('dmthhn%d' % sd, (sd * 1.5, 22.1, 5.2), (sd * 2.6, 22.1, 6.8), 0.22, 0.02, mbone, seg=8)
    box('dmceil', (0, 6, 14), (50, 40, 0.4), toon('dmceil', '#120a0e'))
    layer('mid')
    box('dmfloor', (0, 6, -0.1), (50, 40, 0.2), toon('dmfloor', '#2a2024', lines=('X', 1.6, 0.05, 0.7), nz=0.2, patch=('#c89090', 0.2, 0.62)), nofs=True)
    box('dmcarpet', (0, 9, 0.01), (2.8, 20, 0.02), toon('dmcarpet', '#5a0a10'), nofs=True)
    mpil = toon('dmpil', '#2e2228', thr=0.48, hthr=1, lines=('Z', 1.0, 0.08, 0.6))
    for sd in (-1, 1):
        for k in range(3):
            x, y = sd * 8, 4 + k * 6
            lathe('dmpil%d%d' % (sd, k), (x, y, 0), [(1.0, 0), (0.9, 0.6), (0.6, 0.8), (0.55, 12), (0.9, 12.6), (0, 12.6)], mpil, seg=8, smooth=False)
            for j in range(4):
                a = j * math.pi / 2 + 0.4; cyl('dmspk%d%d%d' % (sd, k, j), (x + math.cos(a) * 0.55, y + math.sin(a) * 0.55, 5 + j), (x + math.cos(a) * 1.3, y + math.sin(a) * 1.3, 5.4 + j), 0.14, 0.0, mpil, seg=5, smooth=False)
        x = sd * 5.5
        lathe('dmbraz%d' % sd, (x, 6, 0), [(0.25, 0), (0.15, 0.9), (0.7, 1.2), (0.75, 1.5), (0, 1.5)], toon('dmiron', '#3a3036', thr=0.45), seg=10)
        flame('dmbf%d' % sd, (x, 6, 1.45), 1.6, 0.6, seed=sd + 20, cols=('#7a0a0a', '#d0201a', '#ff6a3a', '#ffd0a0'), halo_r=3.2, halo_col='#ff2a1a')
    for k in range(6):
        rr = random.Random(k + 1200); x = rr.uniform(-10, 10); y = rr.uniform(4, 16)
        if abs(x) < 3.5: continue
        sphere('dmbsk%d' % k, (x, y, 0.2), 0.25, mbone, sc=(0.9, 1.1, 0.8), sub=2)
    mch = toon('dmchain', '#4a4048', thr=0.45)
    for sd in (-1, 1):
        for j in range(14):
            t = j / 13; p = V((sd * 8, 4, 10)).lerp(V((sd * 3.5, 12, 12.5)), t) - V((0, 0, 2.2 * 4 * t * (1 - t)))
            torus('dmcl%d%d' % (sd, j), p, 0.18, 0.05, mch, seg=10, rs=4, rot=(0, D(90) * (j % 2), math.atan2(8, sd * -4.5)))
    layer('fg')
    y = -5.5
    x = edge(-0.82, y)
    lathe('dmfbraz', (x, y, -0.4), [(0.3, 0), (0.2, 1.0), (0.9, 1.35), (0.95, 1.7), (0, 1.7)], toon('dmiron', '#3a3036', thr=0.45), seg=10)
    flame('dmfbf', (x, y, 1.25), 2.2, 0.9, seed=31, cols=('#7a0a0a', '#d0201a', '#ff6a3a', '#ffd0a0'), halo_r=3.6, halo_col='#ff2a1a')
    xr = edge(0.94, y)
    lathe('dmfpil', (xr, y, -1), [(1.0, 0), (0.75, 12), (0, 12)], mpil, seg=8, smooth=False)
    for j in range(3): cyl('dmfspk%d' % j, (xr - 0.6, y - 0.2, 2 + j * 1.6), (xr - 1.6, y - 0.4, 2.5 + j * 1.6), 0.18, 0.0, mpil, seg=5, smooth=False)

def sc_refinery():
    """炼道工坊：后部巨型青铜炼炉（炉口火光）、材料架与罐、铁砧、冒泡丹鼎、悬链与管道。"""
    camera((0, -11, 1.8), (0, 12, 2.8), lens=26)
    layer('far')
    box('rfwall', (0, 18, 6), (40, 0.4, 12), toon('rfwall', '#3a4442', nz=0.25, nsc=0.3, lines=('Z', 0.9, 0.06, 0.7)))
    mbz = toon('rfbronze', '#8a6a3a', hi='#d8b070', thr=0.45, hthr=0.85, nz=0.15, lines=('Z', 1.2, 0.06, 0.7))
    fc = V((0, 14, 0))
    lathe('rffurn', fc, [(3.6, 0), (3.8, 0.6), (3.2, 1.0), (3.6, 4.5), (3.0, 6.0), (1.6, 7.2), (1.2, 9.0), (1.5, 9.4), (0, 9.4)], mbz, seg=10, smooth=False)
    for k in range(3): torus('rffr%d' % k, fc + V((0, 0, 1.8 + k * 1.6)), 3.55 - 0.05 * k, 0.12, toon('rfgold', '#c8a050', thr=0.4), seg=40, rs=6)
    box('rfmouth', fc + V((0, -3.45, 2.1)), (2.6, 0.2, 1.8), emis('rfmouth', '#ffb040'))
    halo('rfmh', fc + V((0, -4.2, 2.1)), 4.5, '#ff8a2a', 0.5, 2.0)
    flame('rfmf', fc + V((0, -3.6, 1.3)), 1.2, 1.0, seed=3, halo=False, tongues=3)
    for sd in (-1, 1):
        cyl('rfpipe%d' % sd, fc + V((sd * 1.3, 0, 8.8)), fc + V((sd * 7, 1.5, 11.5)), 0.4, 0.4, toon('rfiron', '#3a3a3a', thr=0.45), seg=10)
        # 材料架
        x = sd * 10
        for lv in range(4):
            box('rfsh%d%d' % (sd, lv), (x, 17.2, 1.2 + lv * 2.0), (6, 1.2, 0.15), toon('rfwood', '#5a3a28'))
            for q in range(6):
                rr = random.Random(lv * 10 + q + sd); col = ('#6a8a7a', '#8a5a3a', '#c8b890', '#5a6a8a', '#9a4a3a')[rr.randint(0, 4)]
                lathe('rfjar%d%d%d' % (sd, lv, q), (x - 2.5 + q, 17.2, 1.28 + lv * 2.0), [(0.18, 0), (0.3, 0.3), (0.25, 0.6), (0.12, 0.75), (0.15, 0.85), (0, 0.85)], toon('jar_' + col, col, thr=0.42), seg=10)
        for sdd in (-1, 1): box('rfshp%d%d' % (sd, sdd), (x + sdd * 3, 17.2, 4), (0.2, 1.2, 8), toon('rfwood', '#5a3a28'))
    box('rfceil', (0, 4, 12), (40, 30, 0.4), toon('rfceil', '#1a1e1e', lines=('Y', 0.6, 0.15, 0.5)))
    layer('mid')
    box('rffloor', (0, 4, -0.1), (40, 30, 0.2), toon('rffloor', '#4a4a46', nz=0.25, nsc=0.2, thr=0.42, hthr=1, lines=('X', 0.5, 0.05, 0.75), patch=('#c8c0b8', 0.2, 0.62)), nofs=True)
    disc('rfglowfl', (0, 0, 0.01), 3.5, emis('rfglowfl', '#6a4a2a'), seg=32, nofs=True); OBJS[-1].scale = (1.6, 1, 1); OBJS[-1].location = (0, 9.5, 0)
    # 铁砧（右）
    mi = toon('rfiron', '#3a3a3a', thr=0.45, hthr=0.85)
    ac = V((5.5, 5, 0))
    box('rfanb', ac + V((0, 0, 0.4)), (0.8, 0.8, 0.8), toon('rfwood', '#5a3a28', lines=('Z', 4, 0.1, 0.6)))
    box('rfan', ac + V((0, 0, 1.0)), (1.4, 0.5, 0.4), mi)
    lathe('rfhorn', ac + V((0.7, 0, 1.0)), [(0.22, 0), (0.0, 0.7)], mi, seg=8); OBJS[-1].rotation_euler = (0, D(90), 0); OBJS[-1].data.transform(Matrix.Translation(-(ac + V((0.7, 0, 1.0))))); OBJS[-1].location = ac + V((0.7, 0, 1.0))
    cyl('rfham', ac + V((-0.3, -0.1, 1.25)), ac + V((0.4, -0.4, 1.3)), 0.04, 0.04, toon('rfwood', '#5a3a28'), seg=6)
    box('rfhamh', ac + V((-0.35, -0.08, 1.28)), (0.18, 0.18, 0.3), mi, rot=0.4)
    # 丹鼎（左，冒泡）
    dc = V((-5.5, 6, 0))
    lathe('rfcaul', dc, [(0.6, 0), (1.1, 0.4), (1.3, 1.1), (1.15, 1.4), (0, 1.4)], mbz, seg=14)
    disc('rfbrew', dc + V((0, 0, 1.38)), 1.1, emis('rfbrew', '#7affc0'), seg=24, nofs=True)
    for k in range(5):
        rr = random.Random(k + 1300); sphere('rfbub%d' % k, dc + V((rr.uniform(-0.6, 0.6), rr.uniform(-0.5, 0.5), 1.45)), rr.uniform(0.08, 0.16), emis('rfbub', '#c8ffe8'), sub=1)
    halo('rfbrewh', dc + V((0, -1, 1.8)), 2.4, '#5affb0', 0.35, 2)
    for sd in (-1, 1): cyl('rfcleg%d' % sd, dc + V((sd * 0.7, 0, 0)), dc + V((sd * 0.9, 0, -0.1)), 0.12, 0.12, mbz, seg=6)
    # 工作台（左后）+ 发光材料
    box('rfbench', (-8, 10, 1.0), (3.6, 1.2, 0.15), toon('rfwood', '#5a3a28'))
    for sd in (-1, 1): box('rfbl%d' % sd, (-8 + sd * 1.6, 10, 0.5), (0.15, 1.0, 1.0), toon('rfwood', '#5a3a28'))
    for k, (col, g) in enumerate((('#ffd060', '#ffd060'), ('#8ac8ff', '#8ac8ff'), ('#ff7aa0', '#ff7aa0'))):
        sphere('rfmat%d' % k, (-9 + k * 0.9, 10, 1.25), 0.15, emis('rfmat_' + col, col), sub=2); halo('rfmath%d' % k, (-9 + k * 0.9, 9.7, 1.25), 0.6, g, 0.4, 2)
    rune_ring('rfrune', (0, 6, 0.02), 4.2, 0.6, '#ffb060', n=24, seed=11)
    for k in range(5):
        rr = random.Random(k + 1310); x = rr.uniform(-10, 10); y = rr.uniform(3, 12)
        if abs(x) < 3.5: continue
        rock('rfore%d' % k, (x, y, 0), rr.uniform(0.25, 0.5), toon('rfore', '#5a6a7a', hi='#a8c8e0', thr=0.45, hthr=0.8), seed=k)
    for sd in (-1, 1):
        for j in range(16):
            torus('rfch%d_%d' % (sd, j), (sd * 3.2, 7, 11.6 - j * 0.32), 0.14, 0.04, toon('rfiron', '#3a3a3a'), seg=10, rs=4, rot=(0, D(90) * (j % 2), 0))
        cyl('rfhook%d' % sd, (sd * 3.2, 7, 6.5), (sd * 3.2 + 0.2, 7, 6.1), 0.05, 0.03, toon('rfiron', '#3a3a3a'), seg=6)
    layer('fg')
    y = -5.0
    x = edge(-0.82, y)
    for j in range(18):
        torus('rffch%d' % j, (x, y, 6.5 - j * 0.38), 0.17, 0.05, toon('rfiron', '#3a3a3a'), seg=10, rs=4, rot=(0, D(90) * (j % 2), 0))
    torus('rffhook', (x, y, -0.4), 0.3, 0.06, toon('rfiron', '#3a3a3a'), seg=16, rs=4, rot=(D(90), 0, 0))
    xr = edge(0.86, y)
    box('rffsh', (xr, y + 0.4, 1.0), (2.0, 0.8, 0.12), toon('rfwood', '#5a3a28'))
    for q in range(3):
        lathe('rffjar%d' % q, (xr - 0.6 + q * 0.6, y + 0.4, 1.06), [(0.15, 0), (0.25, 0.25), (0.2, 0.5), (0.1, 0.62), (0, 0.62)], toon('jar_#6a8a7a', '#6a8a7a', thr=0.42), seg=10)

def sc_tribulation():
    """六转渡劫·雷云：头顶漩涡雷云（同心云环）、多道落雷、群峰剪影、孤峰石台。"""
    camera((0, -14, 1.2), (0, 30, 10.0), lens=24)
    layer('far')
    mcl = [toon('trcl%d' % k, c, shade=cmix(c, '#000000', 0.35), hi=cmix(c, '#c8d0ff', 0.3), nz=0.25, nsc=0.03, thr=0.5, hthr=0.86) for k, c in enumerate(('#4a4078', '#3a3268', '#2a2456'))]
    cen = V((0, 120, 70))
    for ring in range(4):
        R = 25 + ring * 28; n = 8 + ring * 4
        for k in range(n):
            a = 2 * math.pi * k / n + ring * 0.4; p = cen + V((math.cos(a) * R, math.sin(a) * R * 0.4 + ring * 8, -ring * 6))
            cloud('trc%d_%d' % (ring, k), p, 10 + ring * 3, mcl[ring % 3], seed=ring * 50 + k, n=6, flat=0.35, spread=1.2)
    halo('treye', cen + V((0, -10, 0)), 22, '#c8d8ff', 0.55, 1.8)
    sphere('treyec', cen, 6, emis('treyec', '#e8f0ff'))
    for k, (x0, x1, y, z0, z1) in enumerate(((-6, -20, 90, 64, 0), (14, 30, 100, 62, 2), (-30, -50, 140, 70, 6), (40, 62, 150, 68, 8))):
        bolt('trbolt%d' % k, (x0, y, z0), (x1, y, z1), seed=k + 3, w=0.9 + 0.2 * (k < 2), branches=3)
    mtn_layers('trm', [(260, 60, '#2a2448', 101, -500, 500), (160, 36, '#201c3c', 102, -300, 300)])
    layer('mid')
    mst = toon('trrock', '#3a3654', hi='#6a6a9a', thr=0.46, hthr=0.93, nz=0.25, nsc=0.4)
    lathe('trpeak', (0, 6, -0.4), [(0, -30), (6, -18), (11, -6), (14, -1.2), (15, -0.4), (15, 0.4), (0, 0.4)], toon('trtop', '#34304e', thr=0.46, hthr=1, nz=0.25, nsc=0.4, patch=('#8a86b0', 0.25, 0.62)), seg=11, smooth=False)
    rune_ring('trring', (0, 6, 0.42), 6.5, 0.6, '#a8c8ff', n=24, seed=7)
    for k in range(10):
        rr = random.Random(k + 1400); a = rr.uniform(0, 6.28); r = rr.uniform(7, 13)
        x, y = math.cos(a) * r, 6 + math.sin(a) * r
        if abs(x) < 3.5 and y < 6: continue
        rock('trr%d' % k, (x, y, 0.3), rr.uniform(0.5, 1.4), mst, seed=k + 5)
    for k in range(4):
        rr = random.Random(k + 1410); sphere('trscorch%d' % k, (rr.uniform(-8, 8), rr.uniform(3, 12), 0.42), 0.8, emis('trscorch', '#1a1830'), sc=(1.4, 1.0, 0.05), sub=1)
    for k in range(6):
        rr = random.Random(k + 1420); x = rr.choice([-1, 1]) * rr.uniform(20, 40); rock('trsp%d' % k, (x, rr.uniform(30, 60), -6), rr.uniform(4, 8), toon('trspire', '#2a2648', thr=0.5), seed=k + 30, flatten=2.4)
    layer('fg')
    y = -6.5
    mrf = toon('trrockfg', '#24203c', nz=0.3, nsc=0.2, thr=0.5, hthr=0.95)
    rock('trfl', (edge(-1.0, y), y, -0.5), 1.8, mrf, seed=41, rough=0.5, flatten=1.2)
    rock('trfr', (edge(1.05, y), y, -0.8), 2.0, mrf, seed=42, rough=0.5, flatten=1.0)
    dead_tree('trfdt', (edge(0.86, y), y, 0.8), 4.5, 13, col='#1a1428', depth=3)
    bolt('trfbolt', (edge(0.92, y) + 0.8, y - 0.3, 9), (edge(0.86, y), y - 0.3, 3.5), seed=19, w=0.12, branches=2, jag=0.12)


# ======================= D 路补齐 3 景：hut / caravancamp / cloud =======================
def eagle(name, c, s, col='#3a4458', wing_up=0.25):
    """上极天鹰剪影：躯干+头喙+展翼（指状飞羽）+扇尾，面向相机略俯"""
    c = V(c); m = toon('eagle_' + col, col, shade=cmix(col, '#000000', 0.3), hi=cmix(col, '#c8d8ff', 0.25), thr=0.48, hthr=0.88, nz=0.15)
    sphere(name + '_bd', c, s, m, sc=(0.55, 0.5, 1.2), sub=2, smooth=True)
    sphere(name + '_hd', c + V((0, -0.2 * s, 1.15 * s)), 0.42 * s, m, sc=(0.9, 1.0, 1.0), sub=2)
    lathe(name + '_bk', c + V((0, -0.55 * s, 1.1 * s)), [(0.14 * s, 0), (0.0, 0.4 * s)], toon('eaglebk', '#e0b040', thr=0.4), seg=8)
    OBJS[-1].rotation_euler = (D(100), 0, 0); OBJS[-1].data.transform(Matrix.Translation(-(c + V((0, -0.55 * s, 1.1 * s))))); OBJS[-1].location = c + V((0, -0.55 * s, 1.1 * s))
    for sd in (-1, 1):
        vs = [c + V((sd * 0.3 * s, 0, 0.6 * s)), c + V((sd * 0.3 * s, 0, -0.2 * s))]
        span = 4.2 * s
        pts = []
        for i in range(9):
            t = i / 8; x = sd * (0.3 * s + span * t); z = (0.6 * s + wing_up * span * math.sin(math.pi * t * 0.8)) - 0.25 * s * t
            pts.append((x, z))
        top = [c + V((x, 0.1 * s * abs(x) / span, z)) for (x, z) in pts]
        bot = []
        for i in range(9):
            t = i / 8; x = sd * (0.3 * s + span * t); zt = pts[i][1]
            depth = (1.1 - 0.5 * t) * s + (0.6 * s if (i >= 5 and i % 2 == 0) else 0)
            bot.append(c + V((x, 0.1 * s * abs(x) / span, zt - depth)))
        vv = top + bot[::-1]; ff = []
        for i in range(8): ff.append((i, 17 - i, 17 - (i + 1), i + 1) if sd > 0 else (i, i + 1, 17 - (i + 1), 17 - i))
        mkobj('%s_w%d' % (name, sd), vv, ff, m, smooth=False, recalc=False)
    vs = [c + V((0, 0.1 * s, -0.8 * s))]
    for i in range(7):
        a = D(-40 + i * 13.3); vs.append(c + V((math.sin(a) * 1.4 * s, 0.1 * s, -0.8 * s - math.cos(a) * 1.6 * s)))
    mkobj(name + '_tail', vs, [(0, i, i + 1) for i in range(1, 7)], m, smooth=False, recalc=False)

def sc_hut():
    """母女陋室：低矮柴房、木板墙漏光缝、破窗斜光、土炕草席补丁被、旧桌油灯、挂干草、柴堆。"""
    camera((0, -8, 1.5), (0, 8, 1.9), lens=24)
    layer('far')
    mpl = toon('hutplank', '#5a4230', nz=0.25, nsc=0.6, hthr=1, lines=('X', 2.2, 0.06, 0.6))
    box('hutwall', (0, 5.2, 2.5), (20, 0.3, 5), mpl)
    for k in range(9):
        rr = random.Random(k + 1500); x = -7 + k * 1.75 + rr.uniform(-0.3, 0.3)
        box('hutleak%d' % k, (x, 5.0, rr.uniform(1.6, 3.2)), (0.04, 0.05, rr.uniform(0.6, 1.6)), emis('hutleak', '#ffe0a0'), nofs=True)
    box('hutceil', (0, 0, 4.4), (20, 14, 0.2), toon('hutceil', '#3a2a1e', lines=('Y', 1.4, 0.15, 0.55)))
    for k in range(4): cyl('hutbeam%d' % k, (-10, -3 + k * 2.6, 4.1), (10, -3 + k * 2.6, 4.1), 0.16, 0.14, toon('hutbm', '#4a3424'), seg=7, smooth=False)
    # 破窗（右后）
    wc = V((3.6, 5.0, 2.6))
    box('hutwin', wc, (1.6, 0.06, 1.2), emis('hutwinl', '#fff0c8'))
    ml = toon('hutlat', '#3a2a1c')
    for i in range(4): box('hutwv%d' % i, wc + V((-0.6 + i * 0.4, -0.06, 0)), (0.06, 0.06, 1.2 if i != 2 else 0.6), ml)
    for i in range(3): box('hutwh%d' % i, wc + V((0, -0.06, -0.4 + i * 0.4)), (1.6, 0.06, 0.06), ml)
    box('hutwfr', wc - V((0, 0.03, 0)), (1.9, 0.04, 1.5), ml)
    light_beam('hutbeam', wc + V((0, -0.2, 0.1)), V((1.6, 0.5, 0.02)), 1.1, '#fff0c8', 0.16)
    for k in range(5):  # 墙上挂干草/蒜串
        x = -6 + k * 0.6; cyl('hutherb%d' % k, (x, 5.0, 3.6), (x + 0.05, 4.95, 2.7), 0.02, 0.02, toon('rope', '#8a7050'), seg=4)
        grass('hutherbg%d' % k, (x + 0.05, 4.95, 2.5), (0.1, 0.04), 10, 0.4, '#8a8a4a', seed=k)
    layer('mid')
    box('hutfloor', (0, 0, -0.1), (20, 14, 0.2), toon('hutfloor', '#5a4636', nz=0.25, nsc=0.3, thr=0.42, hthr=1, patch=('#e0d4c4', 0.2, 0.62)), nofs=True)
    disc('hutsun', (0, 0, 0.01), 0.9, emis('hutsunf', '#9a7a52'), seg=20, nofs=True); OBJS[-1].scale = (1.3, 0.8, 1); OBJS[-1].location = (1.6, 0.6, 0)
    for sd in (-1, 1): box('hutside%d' % sd, (sd * 7.5, 0, 2.5), (0.3, 14, 5), mpl)
    # 土炕（左后）
    kc = V((-3.8, 3.4, 0))
    box('hutkang', kc + V((0, 0, 0.4)), (4.2, 2.6, 0.8), toon('hutkang', '#8a6a4e', nz=0.2, nsc=0.5, lines=('X', 1.5, 0.05, 0.7)))
    box('hutmat', kc + V((0, 0, 0.82)), (3.8, 2.3, 0.05), toon('hutmat', '#c8a868', lines=('X', 6, 0.18, 0.6)))
    for k, (dx, dy, col) in enumerate(((-0.6, 0.2, '#6a7a8a'), (0.3, 0.3, '#8a5a4a'), (0.9, 0.0, '#7a7a5a'))):
        box('hutquilt%d' % k, kc + V((dx, dy, 0.95)), (1.1, 1.4, 0.18), toon('quilt_' + col, col, nz=0.2))
    # 旧桌 + 油灯 + 碗
    tc = V((3.2, 2.2, 0))
    box('huttable', tc + V((0, 0, 0.78)), (1.6, 0.9, 0.08), toon('hutwood', '#6a4a30', lines=('X', 3, 0.08, 0.6)))
    for i in (-1, 1):
        for j in (-1, 1): box('huttl%d%d' % (i, j), tc + V((i * 0.7, j * 0.36, 0.38)), (0.08, 0.08, 0.78), toon('hutwood', '#6a4a30'))
    lathe('hutlamp', tc + V((0, 0, 0.82)), [(0.06, 0), (0.12, 0.05), (0.04, 0.1), (0.04, 0.22), (0.14, 0.26), (0.12, 0.3), (0, 0.3)], toon('bronze', '#7a6a40', thr=0.45), seg=12)
    flame('hutlampf', tc + V((0.08, 0, 1.12)), 0.18, 0.06, seed=4, halo_r=1.2, halo_col='#ffb050', tongues=1)
    lathe('hutbowl', tc + V((-0.45, 0.1, 0.82)), [(0.06, 0), (0.15, 0.06), (0.18, 0.12), (0, 0.12)], toon('hutbowl', '#b8a890', thr=0.4), seg=12)
    cyl('hutstool', tc + V((-0.3, -0.9, 0)), tc + V((-0.3, -0.9, 0.42)), 0.25, 0.25, toon('hutwood', '#6a4a30'), seg=8, smooth=False)
    for k in range(3):
        lathe('hutjar%d' % k, (6.2 - k * 0.7, 4.2, 0), [(0.2, 0), (0.32, 0.3), (0.26, 0.6), (0.14, 0.7), (0, 0.7)], toon('jar_hut', '#6a5a4a', thr=0.42), seg=10)
    layer('fg')
    y = -4.2
    stack_logs('hutflog', (edge(-0.8, y), y, -0.3), n=12, L=1.6, r=0.15, col='#5a4030')
    drape('hutfcur', edge(0.55, y), edge(1.1, y), 3.9, 0.0, y + 0.3, toon('hutcurt', '#8a7a64', lines=('X', 2.5, 0.2, 0.45), nz=0.2), side_gather=0.6)
    for k in range(3):  # 帘破洞：几条撕开的布条
        x = edge(0.6 + k * 0.08, y); cyl('hutrag%d' % k, (x, y - 0.05, 1.0), (x + 0.05, y - 0.05, 0.1), 0.05, 0.03, toon('hutcurt', '#8a7a64'), seg=4, smooth=False)

def sc_caravancamp():
    """商队营地·傍晚：落日紫橙天、群山剪影、货车围成车阵、帐篷、中间篝火、木箱与拴马桩。"""
    camera((0, -13, 2.0), (0, 22, 2.6), lens=28)
    layer('far')
    mtn_layers('ccm', [(420, 80, '#7a5a88', 121, -700, 700), (260, 40, '#5a4470', 122, -500, 500), (150, 16, '#3e3258', 123, -300, 300)])
    for k in range(24):
        rr = random.Random(k + 1600); pine('ccfp%d' % k, (rr.uniform(-110, 110), rr.uniform(70, 100), 0), rr.uniform(6, 10), k + 3, trunk='#2a2030', leaf='#2e2840')
    for k in range(4):
        cloud('cccl%d' % k, (-200 + k * 130, 420, 50 + 15 * k), 32, toon('cl_cc', '#f0a088', shade='#9a7098', hi='#ffd8a0', nz=0.2, nsc=0.03, thr=0.5, hthr=0.8), seed=k + 1610, n=8, flat=0.28)
    layer('mid')
    ground('ccg', '#8a7462', amp=0.5, mat=toon('ccground', '#8a7462', nz=0.25, nsc=0.08, thr=0.42, hthr=1, patch=('#d8c0a8', 0.08, 0.6)))
    cen = V((0, 11, 0))
    for k in range(9):
        a = math.radians(20 + k * 17.5); p = cen + V((math.cos(a) * 9.5, math.sin(a) * 7.0, 0))
        wagon('ccw%d' % k, p, rot=a + math.pi / 2, cargo=('#b89a6a', '#8a6a9a', '#a85a4a')[k % 3], crates=(k % 3 == 1), scale=0.9)
    for sd in (-1, 1):
        wagon('ccws%d' % sd, cen + V((sd * 10.5, -3.5, 0)), rot=sd * D(100), cargo='#b89a6a', scale=0.9)
    for k, (x, y, r, h) in enumerate(((-4.5, 15, 1.8, 3.0), (4.0, 16.5, 2.0, 3.2), (0.5, 19, 1.6, 2.8))):
        tent('cct%d' % k, (x, y, 0), r, h, col=('#c8a878', '#b89868', '#a88a5a')[k], seed=k)
    campfire('ccfire', (0, 9, 0), 1.1, seed=5)
    for k in range(6):
        rr = random.Random(k + 1620); a = rr.uniform(0, 6.28); r = rr.uniform(2.2, 3.0)
        cyl('cclog%d' % k, (math.cos(a) * r, 9 + math.sin(a) * r, 0.2), (math.cos(a) * r + math.cos(a + 1.5) * 1.0, 9 + math.sin(a) * r + math.sin(a + 1.5) * 1.0, 0.2), 0.2, 0.2, toon('log_#6a5038', '#6a5038'), seg=8, smooth=False)
    for k in range(6):
        rr = random.Random(k + 1630); x = rr.uniform(-8, 8); y = rr.uniform(4, 14)
        if abs(x) < 3.5 and y < 8: continue
        if abs(x) < 2.2: continue
        box('cccr%d' % k, (x, y, 0.3), (0.6, 0.6, 0.6), toon('crate', '#8a6a40', lines=('X', 3, 0.1, 0.5)), rot=rr.uniform(0, 3))
    for sd in (-1, 1):
        cyl('ccpost%d' % sd, (sd * 6.5, 5, 0), (sd * 6.5, 5, 1.6), 0.1, 0.09, toon('zywood', '#5a4232'), seg=6)
        lantern('cclan%d' % sd, (sd * 6.5 + sd * 0.4, 5, 1.4), 0.22, col='#ffb050', halo_col='#ffb060', cord=0.2)
    banner('ccban', (-8.5, 9, 0), 5.0, 0.9, 1.5, '#c8a040', seed=7)
    glyph('ccbang', '商', (-7.8, 8.75, 4.45), 0.55, toon('mrbang', '#7a2a1a', glow=False))
    grass('ccgr', (0, 10, 0), (14, 5), 120, 0.45, '#6a6050', seed=8)
    layer('fg')
    y = -6.5
    wheel('ccfwh', (edge(0.86, y), y, 0.7), 0.9, D(-20), toon('wg_#6a4a30', '#6a4a30'))
    box('ccfcr', (edge(-0.85, y), y, 0.0), (1.2, 1.0, 1.0), toon('crate', '#8a6a40', lines=('X', 3, 0.1, 0.5)), rot=0.3)
    box('ccfcr2', (edge(-0.8, y) + 0.3, y + 0.2, 0.95), (0.8, 0.7, 0.7), toon('crate', '#8a6a40', lines=('X', 3, 0.1, 0.5)), rot=0.6)
    grass('ccfgr', (edge(0.75, y), y, 0), (1.2, 0.5), 50, 0.6, '#4a4040', seed=13, lean=0.4)

def sc_cloud():
    """云端：脚下云台、远方翻涌云海与破云群峰、天边上极天鹰巨影；高空冷蓝。"""
    camera((0, -14, 2.4), (0, 40, 1.0), lens=26)
    layer('far')
    mcl = toon('cl_cd', '#ffffff', shade='#b8c8e8', hi='#ffffff', nz=0.2, nsc=0.03, thr=0.5, hthr=0.85)
    for k in range(26):
        rr = random.Random(k + 1700); x = -320 + k * 26 + rr.uniform(-8, 8); y = rr.uniform(80, 300)
        cloud('cdsea%d' % k, (x, y, -18 + rr.uniform(-3, 4)), rr.uniform(18, 30), mcl, seed=k + 1700, n=8, flat=0.32)
    for k, (x, y, h) in enumerate(((-120, 320, 60), (-70, 360, 44), (90, 340, 70), (150, 380, 50), (20, 420, 36))):
        lathe('cdpk%d' % k, (x, y, -20), [(h * 0.5, 0), (h * 0.3, h * 0.6), (h * 0.08, h), (0, h * 1.05)], toon('cdpeak', '#6a7aa8', hi='#c8d4f0', thr=0.48, hthr=0.86, nz=0.25, nsc=0.08), seg=7, smooth=False)
    eagle('cdeagle', (70, 260, 70), 9, col='#3a4460', wing_up=0.3)
    for k in range(5):
        cloud('cdhi%d' % k, (-260 + k * 130, 500, 120 + 15 * (k % 2)), 40, toon('cl_cdhi', '#f4f8ff', shade='#c8d8f0', nz=0.2, nsc=0.03, thr=0.5, hthr=1), seed=k + 1750, n=9, flat=0.25)
    layer('mid')
    mcm = toon('cl_cdm', '#ffffff', shade='#aabce0', hi='#ffffff', nz=0.22, nsc=0.08, thr=0.5, hthr=0.86)
    cloud('cdplat', (0, 4, -2.6), 7.5, mcm, seed=3, n=10, flat=0.28, spread=1.4)
    for k, (x, y, z, s) in enumerate(((-14, 18, -3, 4), (15, 14, -3.5, 4.5), (-24, 32, -4, 6), (26, 36, -4, 6), (-6, 40, -5, 5), (8, 26, -4, 3.5))):
        cloud('cdm%d' % k, (x, y, z), s, mcm, seed=k + 1760, n=8, flat=0.35)
    layer('fg')
    y = -7.5
    for k, (fx, z, s) in enumerate(((-0.98, -2.2, 2.6), (0.98, -2.6, 2.8), (-0.65, -3.2, 1.8), (0.7, -3.3, 1.7))):
        cloud('cdfg%d' % k, (edge(fx, y), y, z), s, mcm, seed=k + 1780, n=7, flat=0.45)

SCENES = dict(zhangjia=sc_zhangyard, caravan=sc_mtnroad, beastplain=sc_beastplain, firenight=sc_zombiefire, shangcity=sc_shangcity, banquet=sc_banquet,
              auction=sc_auction, lordhall=sc_lordhall, farewell=sc_pavilion10, boudoir=sc_boudoir, digou=sc_gully, maze=sc_maze, bridal=sc_bridal,
              demonmanor=sc_demonmanor, forge=sc_refinery, tribulation=sc_tribulation, hut=sc_hut, caravancamp=sc_caravancamp, cloud=sc_cloud)
def build_scene(key):
    random.seed(1); SCENES[key]()
