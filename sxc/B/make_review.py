# make_review.py rel_dir atmo_png_dir out.jpg [round] — 商心慈篇场景审图：每景 2400 三层合成中心裁 1920×1080（=推拉 1.0×）
# 叠放顺序同 SceneLayers：far → mid → atmo back → (人物) → fg(虚化 6px ×1.06) → atmo front；左上光位箭头 + key/rim/amb 色票
import sys, os, json, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
rel, atmo, out = sys.argv[1], sys.argv[2], sys.argv[3]; rnd = sys.argv[4] if len(sys.argv) > 4 else ''
KEYS = ['zhangjia', 'hut', 'caravan', 'caravancamp', 'beastplain', 'firenight', 'shangcity', 'banquet', 'auction', 'lordhall',
        'farewell', 'boudoir', 'digou', 'cloud', 'maze', 'bridal', 'demonmanor', 'forge', 'tribulation']
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
try: ft = ImageFont.truetype(F, 30); fs = ImageFont.truetype(F, 22)
except Exception: ft = fs = ImageFont.load_default()
def atmo_layer(im, sc, part):
    for p in sorted(glob.glob(os.path.join(atmo, f'{sc}_{part}_*.png'))):
        a = Image.open(p).convert('RGBA')
        if p.endswith('_screen.png'):
            rgb = im.convert('RGB'); al = a.split()[3]
            pre = Image.composite(a.convert('RGB'), Image.new('RGB', a.size, 'black'), al)
            im = Image.merge('RGBA', (*ImageChops.screen(rgb, pre).split(), im.split()[3]))
        else:
            im.alpha_composite(a)
    return im
tw, th = 960, 540; cols = 4; rows = (len(KEYS) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * (th + 44) + 50), '#101014'); dr = ImageDraw.Draw(sheet)
dr.text((10, 8), f'商心慈篇 sxc 场景路 | {len(KEYS)} 景三层合成（中心 1920×1080 = 推拉 1.0×）+ 天气层 @globalFrame150 | {rnd}', fill='#fff', font=ft)
for i, k in enumerate(KEYS):
    d = os.path.join(rel, k)
    if not os.path.exists(f'{d}/far.jpg'): continue
    far = Image.open(f'{d}/far.jpg').convert('RGBA'); W, H = far.size
    cw, ch = int(W * 1920 / 2400), int(H * 1920 / 2400); x0, y0 = (W - cw) // 2, (H - ch) // 2
    def crop(img): return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((1920, 1080), Image.LANCZOS)
    im = far.copy(); im.alpha_composite(Image.open(f'{d}/mid.png').convert('RGBA')); im = crop(im)
    im = atmo_layer(im, k, 'back')
    fg = Image.open(f'{d}/fg.png').convert('RGBA').filter(ImageFilter.GaussianBlur(3 * W / 2400))
    fg = fg.resize((int(W * 1.06), int(H * 1.06)), Image.LANCZOS).crop((int(W * 0.03), int(H * 0.03), int(W * 0.03) + W, int(H * 0.03) + H))
    im.alpha_composite(crop(fg)); im = atmo_layer(im, k, 'front')
    im.convert('RGB').save(f'{d}/preview1080.jpg', quality=90)
    L = json.load(open(f'{d}/light.json'))
    t = im.resize((tw, th), Image.LANCZOS).convert('RGB'); td = ImageDraw.Draw(t)
    lx, ly, lz = L['char_light']; cx, cy = tw - 70, 70
    sx, sy = lx, -lz; n = math.hypot(sx, sy) or 1; sx, sy = sx / n, sy / n
    td.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), outline='#ffffff', width=2)
    td.line((cx + sx * 44, cy + sy * 44, cx, cy), fill=L['key'], width=5); td.ellipse((cx + sx * 44 - 7, cy + sy * 44 - 7, cx + sx * 44 + 7, cy + sy * 44 + 7), fill=L['key'])
    td.text((cx - 44, cy + 50), '前' if ly < -0.2 else ('逆' if ly > 0.2 else '侧'), fill='#fff', font=fs)
    for j, kk in enumerate(('key', 'rim', 'amb')):
        td.rectangle((10 + j * 70, th - 34, 70 + j * 70, th - 8), fill=L[kk], outline='#fff'); td.text((14 + j * 70, th - 33), kk, fill='#000' if kk != 'amb' else '#fff', font=fs)
    x, y = (i % cols) * tw, 50 + (i // cols) * (th + 44)
    sheet.paste(t, (x, y + 44)); dr.text((x + 8, y + 6), f"{k} | {L['name']} | {L['light_txt']}", fill='#fff', font=fs)
sheet.save(out, quality=86); print(out)
