# compose.py indir out.jpg char — 定妆拼图：转面 5 + 动作 4 + 表情 4
import sys, os
from PIL import Image, ImageDraw, ImageFont
ind, out, ch = sys.argv[1], sys.argv[2], sys.argv[3]
F = None
for f in ['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc']:
    if os.path.exists(f): F = f
font = ImageFont.truetype(F, 30) if F else ImageFont.load_default(); tf = ImageFont.truetype(F, 44) if F else font
W = 2400; bg = (236, 232, 222)
rows = [[('front', '正面'), ('q34', '3/4'), ('side', '侧面'), ('q34b', '3/4 背'), ('back', '背面')],
        [('cast', '施法'), ('walk', '行走'), ('point', '指（冷怒）'), ('kneel', '跪（闭眼）')],
        [('e_calm', '平静'), ('e_smile', '微笑'), ('e_angry', '冷怒'), ('e_shock', '惊')]]
hs = [900, 900, 520]; H = 110 + sum(hs) + 60 * 3
img = Image.new('RGB', (W, H), bg); d = ImageDraw.Draw(img)
d.text((40, 30), f'{ch} · Blender 定妆验证（程序化建模 + FK 骨架 + 赛璐璐/Freestyle）', fill=(40, 44, 64), font=tf)
y = 110
for row, h in zip(rows, hs):
    cw = W // len(row)
    for i, (k, lab) in enumerate(row):
        p = os.path.join(ind, f'{ch}_{k}.png')
        if not os.path.exists(p):
            d.text((i * cw + 20, y + h // 2), f'缺 {k}', fill=(200, 0, 0), font=font); continue
        im = Image.open(p).convert('RGBA'); bb = im.getbbox() or (0, 0, im.width, im.height)
        im = im.crop(bb); s = min((cw - 40) / im.width, (h - 20) / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        img.paste(im, (i * cw + (cw - im.width) // 2, y + h - im.height), im)
        d.text((i * cw + 20, y + h + 8), lab, fill=(60, 64, 90), font=font)
    y += h + 60
img.save(out, quality=90); print(out, img.size)
