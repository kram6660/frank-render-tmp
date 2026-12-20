# comp.py dir scene [out.jpg] — far+mid+fg(fg 轻虚化) 合成预览；fg 放大 1.06 与成片一致
import sys, os
from PIL import Image, ImageFilter
d, sc = sys.argv[1], sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(d, sc + '_comp.jpg')
far = Image.open(os.path.join(d, sc + '_far.png')).convert('RGBA'); W, H = far.size
im = far.copy()
mid = Image.open(os.path.join(d, sc + '_mid.png')).convert('RGBA'); im.alpha_composite(mid)
fg = Image.open(os.path.join(d, sc + '_fg.png')).convert('RGBA')
fg = fg.filter(ImageFilter.GaussianBlur(max(1, W / 2400 * 3)))
im.alpha_composite(fg)
im.convert('RGB').save(out, quality=88); print(out)
