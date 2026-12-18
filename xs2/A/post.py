# post.py — 把 xs_char.py 的原始通道（img/shd/nrm/mat/fs）打包成分层 PNG，并按光位合成成品
# 用法: python3 post.py OUT_DIR CHAR          （处理 OUT_DIR/raw → OUT_DIR/CHAR/<act>/<view>/fNN*.png）
#       relight 作为库: from post import relight, PRESETS
# 分层约定（每帧）:
#   fNN.png    成品（默认中性光：左上前，rim 关）
#   fNN_L.png  亮部色 RGB + 轮廓 alpha（straight）
#   fNN_S.png  暗部色 RGB + A=描边线 alpha（线色见 manifest.line_color）
#   fNN_N.png  相机空间法线 RGB（x 右 / y 上 / z 朝观众, 0..255 ↔ -1..1）+ A=材质码（码/255: 阈值 thr + 0.5×有高光阶）
import sys, os, re, json, glob
import numpy as np
from PIL import Image

def _l(v):
    v = np.array(v, float); return v / np.linalg.norm(v)
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def world2cam(v):   # scenes_v2.json char_light（x 右, y 朝里为正/朝观众为负, z 上）→ 相机空间（x 右, y 上, z 朝观众）
    return _l([v[0], v[2], -v[1]])

PRESETS = {
 'neutral': dict(light=_l([-0.45, 0.55, 0.75]), key='#ffffff', amb='#ffffff', rim='#ffffff', rim_k=0.0, amb_s=0.0, key_s=0.0),
 'night':   dict(light=world2cam([0.0, 0.5, 0.85]), key='#dfe8ff', amb='#1a2040', rim='#9ac0ff', rim_k=0.30, amb_s=0.42, key_s=0.35),   # storm 冷夜
 'fire':    dict(light=world2cam([0.7, -0.5, -0.1]), key='#ff9a4a', amb='#2a1e30', rim='#ffcf7a', rim_k=0.28, amb_s=0.42, key_s=0.30),  # camp 暖火
 'star':    dict(light=world2cam([-0.2, -0.9, 0.35]), key='#cfe0ff', amb='#1c2a55', rim='#7aa8ff', rim_k=0.25, amb_s=0.38, key_s=0.30),  # cosmos 星光
}
def preset_from_scene(sc):   # sc = scenes_v2.json['scenes'][key]
    return dict(light=world2cam(sc['char_light']), key=sc['key'], amb=sc['amb'], rim=sc['rim'], rim_k=0.28, amb_s=0.42, key_s=0.30)

def erode(mask, r=2):
    m = mask.copy()
    for _ in range(r):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    return m

def relight(L, Sx, N, line_rgb, pr):
    """L,S,N: uint8 HxWx4 → RGBA uint8。rim 只在轮廓内（alpha 内缩 2px）、低强度、混色不加白"""
    a = L[..., 3:4] / 255.0
    lit = L[..., :3] / 255.0; shd = Sx[..., :3] / 255.0; la = Sx[..., 3:4] / 255.0
    n = N[..., :3] / 127.5 - 1.0; n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4)
    code = N[..., 3] / 255.0; hi = code >= 0.495; thr = code - 0.5 * hi
    l = np.array(pr['light']); d = (n @ l); u = (d + 1) / 2
    key = hexc(pr['key']); amb = hexc(pr['amb'])
    litc = lit * (1 - pr['key_s']) + lit * key * pr['key_s']
    shdc = shd * (1 - pr['amb_s']) + shd * amb * pr['amb_s']
    col = np.where((u > thr)[..., None], litc, shdc)
    hm = (hi & (u > 0.88))[..., None]
    col = np.where(hm, col + (1 - col) * 0.30, col)
    if pr['rim_k'] > 0:
        lxy = l[:2] / max(np.linalg.norm(l[:2]), 1e-3)
        fres = np.clip(1 - np.clip(n[..., 2], 0, 1), 0, 1) ** 2.2
        dirm = np.clip(n[..., 0] * lxy[0] + n[..., 1] * lxy[1], 0, 1)
        inside = erode(L[..., 3] >= 250, 2)
        r = (pr['rim_k'] * fres * dirm * inside)[..., None]
        col = col * (1 - r) + hexc(pr['rim']) * r
    col = col * (1 - la) + np.array(line_rgb) * la
    alpha = np.maximum(a, la)
    return (np.dstack([np.clip(col, 0, 1), alpha]) * 255 + 0.5).astype(np.uint8)

def process(out, ch, line_hex):
    raw = os.path.join(out, 'raw'); n = 0
    line_rgb = hexc(line_hex)
    for d in sorted(glob.glob(os.path.join(raw, '*', '*'))):
        act, view = d.split(os.sep)[-2:]
        od = os.path.join(out, ch, act, view); os.makedirs(od, exist_ok=True)
        for f in sorted(glob.glob(os.path.join(d, 'img_*_0001.png'))):
            i = re.search(r'img_(\d+)_', f).group(1)
            g = lambda k: np.array(Image.open(os.path.join(d, '%s_%s_0001.png' % (k, i))).convert('RGBA'))
            img, shd, nrm, mat, fs = g('img'), g('shd'), g('nrm'), g('mat'), g('fs')
            nrm = nrm.copy(); nrm[..., 2] = 255 - nrm[..., 2]          # Cycles 相机空间 z 朝里 → 翻成朝观众
            bg = img[..., 3] == 0
            L = img.copy()
            Sx = shd.copy(); Sx[..., 3] = fs[..., 3]
            N = nrm.copy(); N[..., 3] = mat[..., 0]
            L[bg, :3] = 0; Sx[bg & (fs[..., 3] == 0), :3] = 0
            N[bg, :3] = 128; N[bg, 3] = 0
            Image.fromarray(L).save(os.path.join(od, 'f%s_L.png' % i), optimize=True)
            Image.fromarray(Sx).save(os.path.join(od, 'f%s_S.png' % i), optimize=True)
            Image.fromarray(N).save(os.path.join(od, 'f%s_N.png' % i), optimize=True)
            Image.fromarray(relight(L, Sx, N, line_rgb, PRESETS['neutral'])).save(os.path.join(od, 'f%s.png' % i), optimize=True)
            n += 1
    return n

if __name__ == '__main__':
    out, ch = sys.argv[1], sys.argv[2]
    ci = os.path.join(out, 'charinfo_%s.json' % ch)
    line = sys.argv[3] if len(sys.argv) > 3 else (json.load(open(ci))['line'] if os.path.exists(ci) else '#262a40')
    print('post frames', process(out, ch, line))
