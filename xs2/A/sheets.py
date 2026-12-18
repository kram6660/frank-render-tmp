# sheets.py ROOT OUTDIR [round_tag] — 汇总：每人 manifest.json + chars_<key>.tar + review_<key>.jpg；全体 manifest_all.json + cast_sheet.jpg
# ROOT 下应有: <key>/<act>/<view>/fNN*.png, meta_<key>_<shard>.json, charinfo_<key>.json
import sys, os, glob, json, tarfile, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post import relight, PRESETS, hexc

ROOT, OUTD = sys.argv[1], sys.argv[2]; TAG = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(OUTD, exist_ok=True)
FONT = None
for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc',
          '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf']:
    if os.path.exists(f): FONT = f
def font(n): return ImageFont.truetype(FONT, n) if FONT else ImageFont.load_default()
ORDER = ['xingsu', 'xingsu_kid', 'minghao', 'yuxiu', 'fengya', 'shijie', 'yuanshi', 'qihai', 'juyang', 'fangyuan', 'lover', 'beast', 'youhun']
LOOP = {'idle', 'walk', 'run'}

def build_manifest(key):
    info = json.load(open(os.path.join(ROOT, 'charinfo_%s.json' % key)))
    metas = []
    for f in glob.glob(os.path.join(ROOT, 'meta_%s_*.json' % key)): metas += json.load(open(f))
    acts = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in metas: acts[m['act']][m['view']].append(m)
    A = {}; missing = []
    for act, views in sorted(acts.items()):
        A[act] = {}
        for v, ms in sorted(views.items()):
            ms.sort(key=lambda m: m['i']); n = ms[0]['n']
            fr = ['%s/%s/%s/f%02d.png' % (key, act, v, m['i']) for m in ms]
            ok = [os.path.exists(os.path.join(ROOT, p)) for p in fr]
            if not all(ok): missing += [p for p, o in zip(fr, ok) if not o]
            ent = dict(n=n, got=len(ms), loop=act in LOOP, framing=ms[0]['framing'], ppu=ms[0]['ppu'], cam_yaw=ms[0]['yaw'],
                       frames=fr, layers={k: [p.replace('.png', '_%s.png' % k) for p in fr] for k in 'LSN'},
                       expr=[m['expr'] for m in ms], eyes=[m['eyes'] for m in ms], mouth=[m['mouth'] for m in ms],
                       anchors={k: [m[k] for m in ms] for k in ('ground', 'pelvis', 'neck', 'head', 'handL', 'handR', 'footL', 'footR')})
            if act in ('walk', 'run') and len(ms) == n:
                dx = []
                for a, b in zip(ms, ms[1:] + ms[:1]):
                    s = 'footL' if a['footL'][1] >= a['footR'][1] else 'footR'
                    dx.append(a[s][0] - b[s][0])
                ent['advance_px_per_drawing'] = round(float(np.median(dx)), 2)
                ent['advance_note'] = '原地循环；合成时每张画沿画面 x 平移该值（正=向右）以免滑步；视角 q 为斜向，需按透视自行缩放'
            A[act][v] = ent
    man = dict(key=key, name=info['name'], tag=TAG, draw_fps=12,
               timing='12 张/秒：24fps 每张停 2 帧（两帧一动）；30fps 成片按 2,3,2,3 交替停留',
               scale=dict(units='m', k=info['k'], ppu_full=round(1280 / 2.6, 3), ppu_head=round(600 / 0.62, 3),
                          note='全身镜所有角色同一 ppu（492.3 px/m），角色高矮差异即真实比例；头像格另一统一 ppu（967.7 px/m）'),
               canvas=dict(full=[960, 1280], head=[600, 600]), line_color=info['line'],
               anchor_note='锚点为像素 [x,y]（左上原点）；ground=骨盆在地面的投影=脚底点（全身镜地面线 y≈1230.8）；head=头心；漂浮角色 ground 仍为地面',
               layers_note='fNN.png 成品(中性光)；_L 亮部+alpha；_S 暗部 RGB + A=描边；_N 相机空间法线 + A=材质码 → post.relight() 按任意光位重打（rim 仅轮廓内、低强度）',
               views=dict(f='正面', q='3/4（朝画面右）', s='侧面（朝右）', qb='3/4 背', b='背面', note='头像格视角后缀 0=平视 u=抬头 d=低头；需要朝左时水平翻转（右衽会变左衽）'),
               sig=info['sig'], exprs=info['exprs'], actions=A, missing=missing)
    return man

def thumb(path, h, w=None):
    im = Image.open(path).convert('RGBA'); bb = im.getbbox() or (0, 0, 10, 10); im = im.crop(bb)
    s = h / im.height
    if w and im.width * s > w: s = w / im.width
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def review(key, man):
    rows = []
    A = man['actions']; P = lambda a, v, i: os.path.join(ROOT, key, a, v, 'f%02d.png' % i)
    rows.append(('转面 5 向（idle f00）', [(P('idle', v, 0), lab) for v, lab in (('f', '正'), ('q', '3/4'), ('s', '侧'), ('qb', '3/4背'), ('b', '背'))], 520))
    rows.append(('转身 9 张', [(P('turn', 'f', i), str(i)) for i in range(9)], 420))
    for wv in ('s', 'q'):
        if 'walk' in A and wv in A['walk']:
            rows.append(('走 %s 12 张' % wv, [(P('walk', wv, i), str(i)) for i in range(0, 12)], 380))
    if 'run' in A: rows.append(('跑 s 8 张', [(P('run', 's', i), str(i)) for i in range(8)], 380))
    acts = [a for a in man['sig']]
    cells = []
    for a in acts:
        if a in A and 'q' in A[a]:
            n = A[a]['q']['n']; cells += [(P(a, 'q', n // 2), a + ' 中'), (P(a, 'q', n - 1), a + ' 末')]
    for i in range(0, len(cells), 8): rows.append(('招牌动作' if i == 0 else '', cells[i:i + 8], 480))
    ex = []
    for e in man['exprs']:
        for v in (('f0', 'q0', 's0') if key == 'xingsu' else ('f0', 'q0')):
            p = os.path.join(ROOT, key, 'e_%s_o' % e, v, 'f00.png')
            if os.path.exists(p): ex.append((p, '%s %s' % (e, v)))
    for i in range(0, len(ex), 9): rows.append(('表情' if i == 0 else '', ex[i:i + 9], 300))
    if key == 'xingsu':
        ex2 = [(os.path.join(ROOT, key, 'e_calm_o', v, 'f00.png'), v) for v in ('fu', 'fd', 'qu', 'qd')] + \
              [(os.path.join(ROOT, key, 'e_%s_c' % e, 'q0', 'f00.png'), e + ' 闭') for e in ('calm', 'sad', 'angry')] + \
              [(os.path.join(ROOT, key, 'mouth', 'q0', 'f%02d.png' % j), m) for j, m in enumerate(('line', 'a', 'i', 'u', 'e', 'o'))]
        rows.append(('抬/低头·闭眼·口型', ex2[:9], 300)); rows.append(('', ex2[9:], 300))
    # 光位：同一帧四套
    lp = os.path.join(ROOT, key, 'idle', 'q', 'f00')
    if os.path.exists(lp + '_L.png'):
        L, S_, N = [np.array(Image.open(lp + s + '.png')) for s in ('_L', '_S', '_N')]
        tmp = []
        for pk in ('neutral', 'night', 'fire', 'star'):
            fp = os.path.join(OUTD, '_tmp_%s_%s.png' % (key, pk)); Image.fromarray(relight(L, S_, N, hexc(man['line_color']), PRESETS[pk])).save(fp); tmp.append((fp, pk))
        rows.append(('光位重打（同一帧）', tmp, 480))
    W = 2600; H = 120 + sum(h + 70 for _, _, h in rows)
    img = Image.new('RGB', (W, H), (236, 232, 222)); d = ImageDraw.Draw(img)
    d.text((30, 25), '%s · %s  Blender r4 动作库审图 %s' % (key, man['name'], TAG), fill=(40, 44, 64), font=font(48))
    y = 110; dark = {'night', 'fire', 'star'}
    for title, cells, h in rows:
        if title: d.text((20, y), title, fill=(120, 60, 40), font=font(26))
        y += 34; cw = (W - 40) // max(1, len(cells)) if len(cells) > 4 else 500
        for i, (p, lab) in enumerate(cells):
            x0 = 20 + i * cw
            if lab in dark: d.rectangle([x0, y, x0 + cw - 10, y + h], fill=(40, 40, 52))
            if not os.path.exists(p):
                d.text((x0 + 10, y + h // 2), '缺 ' + lab, fill=(200, 0, 0), font=font(24)); continue
            t = thumb(p, h - 10, cw - 12); img.paste(t, (x0 + (cw - t.width) // 2, y + h - t.height), t)
            d.text((x0 + 4, y + h + 2), lab, fill=(60, 64, 90), font=font(20))
        y += h + 36
    out = os.path.join(OUTD, 'review_%s.jpg' % key); img.save(out, quality=88)
    for f in glob.glob(os.path.join(OUTD, '_tmp_%s_*.png' % key)): os.remove(f)
    return out

def cast_sheet(mans):
    keys = [k for k in ORDER if k in mans]; RH = 360; W = 3000
    img = Image.new('RGB', (W, 120 + len(keys) * (RH + 46)), (236, 232, 222)); d = ImageDraw.Draw(img)
    d.text((30, 30), '星宿篇 v2 · 全员 cast sheet（同一 ppu；转面 4 + 走 + 招牌 3 + 表情 2）%s' % TAG, fill=(40, 44, 64), font=font(46))
    y = 120
    for k in keys:
        m = mans[k]; A = m['actions']; P = lambda a, v, i: os.path.join(ROOT, k, a, v, 'f%02d.png' % i)
        cells = [(P('idle', v, 0), v) for v in ('f', 'q', 's', 'b')] + [(P('walk', 'q', 3), 'walk')]
        for a in m['sig'][:3]:
            if a in A and 'q' in A[a]: cells.append((P(a, 'q', A[a]['q']['n'] - 1), a))
        for e in m['exprs'][1:3]: cells.append((os.path.join(ROOT, k, 'e_%s_o' % e, 'q0', 'f00.png'), e))
        d.text((16, y + 4), m['name'], fill=(120, 60, 40), font=font(30)); d.text((16, y + 44), k, fill=(90, 90, 110), font=font(20))
        x = 200; cw = (W - 210) // len(cells)
        for p, lab in cells:
            if os.path.exists(p):
                isf = '/e_' not in p
                # 全身格按统一 ppu 缩放（显示真实身高差）
                im = Image.open(p).convert('RGBA')
                if isf:
                    im = im.crop((0, 260, 960, 1280)); s = RH / 1020.0
                    im = im.resize((int(960 * s), RH), Image.LANCZOS); bb = im.getbbox()
                    if bb: im = im.crop((bb[0], 0, bb[2], RH))
                    if im.width > cw - 8: im = im.resize((cw - 8, int(RH * (cw - 8) / im.width)), Image.LANCZOS)
                else:
                    im = thumb(p, int(RH * 0.62), cw - 8)
                img.paste(im, (x + (cw - im.width) // 2, y + RH - im.height), im)
            else:
                d.text((x + 6, y + RH // 2), '缺', fill=(200, 0, 0), font=font(22))
            d.text((x + 4, y + RH + 4), lab, fill=(60, 64, 90), font=font(18)); x += cw
        y += RH + 46
    out = os.path.join(OUTD, 'cast_sheet.jpg'); img.save(out, quality=88); return out

if __name__ == '__main__':
    keys = [os.path.basename(f)[9:-5] for f in glob.glob(os.path.join(ROOT, 'charinfo_*.json'))]
    mans = {}; allm = {}
    for k in sorted(keys):
        m = build_manifest(k); mans[k] = m
        json.dump(m, open(os.path.join(ROOT, k, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
        nfr = sum(len(v['frames']) for a in m['actions'].values() for v in a.values())
        allm[k] = dict(name=m['name'], tar='chars_%s.tar' % k, frames=nfr, missing=len(m['missing']),
                       actions={a: sorted(v) for a, v in m['actions'].items()}, sig=m['sig'], exprs=m['exprs'], k=m['scale']['k'])
        print(k, 'frames', nfr, 'missing', len(m['missing']), review(k, m))
        if '--tar' in sys.argv:
            with tarfile.open(os.path.join(OUTD, 'chars_%s.tar' % k), 'w') as t:
                t.add(os.path.join(ROOT, k), arcname=k)
                for f in ('post.py',): t.add(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), arcname='%s/tools/%s' % (k, f))
    json.dump(dict(tag=TAG, ppu_full=round(1280 / 2.6, 3), ppu_head=round(600 / 0.62, 3), draw_fps=12, chars=allm),
              open(os.path.join(OUTD, 'manifest_all.json'), 'w'), ensure_ascii=False, indent=1)
    print(cast_sheet(mans))
