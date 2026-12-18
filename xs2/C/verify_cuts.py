#!/usr/bin/env python3
"""verify_cuts.py video.mp4 beatgrid.json [--shots qa/shots.json] [--out verify_cuts.json]
成片侧卡拍检查：检测画面硬切帧，要求落在拍点帧或 +1（允许 shots.json 里标 offbeat 的镜）。
同时报告每个镜头表切点是否在视频里出现（±1 帧）。"""
import sys, json, cv2, numpy as np
v, g = sys.argv[1], json.load(open(sys.argv[2]))
shots = json.load(open(sys.argv[sys.argv.index('--shots') + 1]))['shots'] if '--shots' in sys.argv else None
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'verify_cuts.json'
cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS) or g['fps']; prev = None; sc = []
while True:
    ok, fr = cap.read()
    if not ok: break
    s = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2HSV), (96, 54))
    h = cv2.calcHist([s], [0, 1, 2], None, [8, 6, 6], [0, 180, 0, 256, 0, 256]); cv2.normalize(h, h)
    sc.append(0.0 if prev is None else float(cv2.compareHist(prev, h, cv2.HISTCMP_BHATTACHARYYA))); prev = h
sc = np.array(sc); N = len(sc); cuts = []
for i in range(1, N):
    lo, hi = max(1, i - 8), min(N, i + 9); loc = np.median(sc[lo:hi])
    if sc[i] >= sc[lo:hi].max() and sc[i] > max(0.22, loc * 3 + 0.1): cuts.append(i)
bf = set(g['beats_f']); ok = [c for c in cuts if c in bf or (c - 1) in bf]
off = [c for c in cuts if c not in ok]
allow = set()
if shots:
    for s in shots[1:]:
        if s.get('offbeat') or s['cut'] != 'hard': allow.add(int(round(s['t0'] * fps)))
off_bad = [c for c in off if not any(abs(c - a) <= 1 for a in allow)]
miss = []
if shots:
    for s in shots[1:]:
        f = int(round(s['t0'] * fps))
        if s['cut'] == 'hard' and not any(abs(f - c) <= 1 for c in cuts): miss.append(f'{s["id"]}@f{f}')
r = dict(frames=N, cuts=len(cuts), on_beat=len(ok), off_beat=off, off_beat_unallowed=off_bad, sheet_cuts_missing=miss,
         on_beat_share=round(len(ok) / max(1, len(cuts)), 3), ok=not off_bad)
json.dump(r, open(out, 'w'), indent=1); print(json.dumps({k: (v if not isinstance(v, list) else v[:12]) for k, v in r.items()}))
sys.exit(0 if r['ok'] else 1)
