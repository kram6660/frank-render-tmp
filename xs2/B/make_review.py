# make_review.py rel_dir atmo_dir out.jpg [round] — 每景：2400 合成中心裁 1920×1080 + 天气层(globalFrame=150) + 光位箭头/色票；4×3 拼审图；另出 props 审图
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
rel, atmo, out = sys.argv[1], sys.argv[2], sys.argv[3]; rnd = sys.argv[4] if len(sys.argv) > 4 else ''
KEYS = ['battlefield','camp','lecture','eastsea','heaven','tower','chess','lake','pavilion','formation','cave','heavendao']
F = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
try: ft = ImageFont.truetype(F, 30); fs = ImageFont.truetype(F, 22)
except Exception:
    ft = fs = ImageFont.truetype('/workspace/work/xs2/B/MaShanZheng-Regular.ttf', 30)
tw, th = 960, 540; cols = 3
sheet = Image.new('RGB', (cols * tw, 4 * (th + 44) + 50), '#101014'); dr = ImageDraw.Draw(sheet)
dr.text((10, 8), f'星宿篇 v2 场景路 | 12 景三层合成（中心 1920×1080 = 推拉 1.0×）+ 天气层 @globalFrame150 | {rnd}', fill='#fff', font=ft)
for i, k in enumerate(KEYS):
    d = os.path.join(rel, k)
    far = Image.open(f'{d}/far.jpg').convert('RGBA'); W, H = far.size
    im = far.copy(); im.alpha_composite(Image.open(f'{d}/mid.png').convert('RGBA'))
    fg = Image.open(f'{d}/fg.png').convert('RGBA').filter(ImageFilter.GaussianBlur(3 * W / 2400))
    fg = fg.resize((int(W * 1.06), int(H * 1.06)), Image.LANCZOS).crop((int(W * 0.03), int(H * 0.03), int(W * 0.03) + W, int(H * 0.03) + H))
    im.alpha_composite(fg)
    cw, ch = int(W * 1920 / 2400), int(H * 1920 / 2400); x0, y0 = (W - cw) // 2, (H - ch) // 2
    im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((1920, 1080), Image.LANCZOS)
    ap = os.path.join(atmo, 'element-%02d.png' % i)
    if os.path.exists(ap): im.alpha_composite(Image.open(ap).convert('RGBA'))
    im.convert('RGB').save(f'{d}/preview1080.jpg', quality=90)
    L = json.load(open(f'{d}/light.json'))
    t = im.resize((tw, th), Image.LANCZOS).convert('RGB'); td = ImageDraw.Draw(t)
    # 光位：屏幕投影箭头（从光源指向画面中心）+ 色票
    lx, ly, lz = L['char_light']; cx, cy = tw - 70, 70
    sx, sy = lx, -lz  # 屏幕 x 右 / y 下
    n = math.hypot(sx, sy) or 1; sx, sy = sx / n, sy / n
    td.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), outline='#ffffff', width=2)
    td.line((cx + sx * 44, cy + sy * 44, cx, cy), fill=L['key'], width=5); td.ellipse((cx + sx * 44 - 7, cy + sy * 44 - 7, cx + sx * 44 + 7, cy + sy * 44 + 7), fill=L['key'])
    td.text((cx - 44, cy + 50), '前' if ly < -0.2 else ('逆' if ly > 0.2 else '侧'), fill='#fff', font=fs)
    for j, kk in enumerate(('key', 'rim', 'amb')):
        td.rectangle((10 + j * 70, th - 34, 70 + j * 70, th - 8), fill=L[kk], outline='#fff'); td.text((14 + j * 70, th - 33), kk, fill='#000' if kk != 'amb' else '#fff', font=fs)
    x, y = (i % cols) * tw, 50 + (i // cols) * (th + 44)
    sheet.paste(t, (x, y + 44)); dr.text((x + 8, y + 6), f"{k} | {L['name']} | {L['light_txt']}", fill='#fff', font=fs)
sheet.save(out, quality=86); print(out)
