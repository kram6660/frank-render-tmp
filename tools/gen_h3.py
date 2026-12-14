# 在 instabox 上：生成本机负责的轨道（PNG 分块并发 + JSON），输出到 rm/public
import sys, json, os, time
from multiprocessing import Pool
CK = os.path.expanduser(sys.argv[1]); sys.path.insert(0, CK)
from charkit import anim
TR = json.load(open(sys.argv[2])); box = int(sys.argv[3]); OUT = os.path.expanduser(sys.argv[4])
ids = sys.argv[5].split(',') if len(sys.argv) > 5 else None
mine = [d for d in TR if (d['id'] in ids if ids else d.get('box') == box)]
def job(a):
    d, lo, hi = a; anim.build(d, OUT, png=True, only=set(range(lo, hi))); return d['id'], lo
jobs = []
for d in mine:
    N = int(round((d['t'][1] - d['t'][0]) * anim.FPS)) + 1
    ch = 6 if d.get('dens', 1) > 1.4 else 15
    jobs += [(d, lo, min(N, lo + ch)) for lo in range(0, N, ch)]
jobs.sort(key=lambda j: -j[0].get('dens', 1))
t0 = time.time()
with Pool(4) as p:
    for k, r in enumerate(p.imap_unordered(job, jobs)): 
        if k % 10 == 0: print(k, len(jobs), r, round(time.time() - t0), flush=True)
for d in mine: anim.build(d, OUT, png=False)
print('done', [d['id'] for d in mine], round(time.time() - t0), flush=True)
