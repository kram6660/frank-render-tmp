#!/usr/bin/env python3
"""stutter.py video.mp4 [--shots qa/shots.json] [--out stutter.json]
确定性/流畅性检查（择天记 stutter + 我们的分块接缝教训）：
 1 重复帧：运动镜内相邻两帧几乎相同（diff<阈值）而前后都在动 → 卡顿/掉帧
 2 倒退：镜内全局位移(相位相关)方向突然反向且幅度相当 → 回跳
 3 切点回溯：切后首帧与切前第 2–6 帧几乎相同 → 镜头起点回溯
 4 分块接缝：每 chunk 边界(默认 190 帧)两侧的速度线/粒子突变（边界 diff 远大于邻帧中位）"""
import sys, json, cv2, numpy as np
v = sys.argv[1]; out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'stutter.json'
chunk = int(sys.argv[sys.argv.index('--chunk') + 1]) if '--chunk' in sys.argv else 190
shots = json.load(open(sys.argv[sys.argv.index('--shots') + 1]))['shots'] if '--shots' in sys.argv else None
cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS) or 30; F = []
while True:
    ok, fr = cap.read()
    if not ok: break
    F.append(cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (240, 135)).astype(np.float32))
N = len(F); d = np.array([0] + [float(np.mean(np.abs(F[i] - F[i - 1]))) for i in range(1, N)])
cutf = set(int(round(s['t0'] * fps)) for s in shots[1:]) if shots else set(i for i in range(1, N) if d[i] > 18)
win = cv2.createHanningWindow((240, 135), cv2.CV_32F)
sh = [(0.0, 0.0)] + [cv2.phaseCorrelate(F[i - 1], F[i], win)[0] for i in range(1, N)]
dup, back, rewind, seam = [], [], [], []
near_cut = lambda i, k=2: any(abs(i - c) <= k for c in cutf)
for i in range(2, N - 1):
    if near_cut(i): continue
    if d[i] < 0.25 and d[i - 1] > 1.2 and d[i + 1] > 1.2: dup.append(i)
    a, b = np.array(sh[i - 1]), np.array(sh[i])
    if np.linalg.norm(a) > 1.5 and np.linalg.norm(b) > 1.5 and a.dot(b) < -0.6 * np.linalg.norm(a) * np.linalg.norm(b) and not near_cut(i, 4): back.append(i)
for c in sorted(cutf):
    if 7 <= c < N:
        m = min(float(np.mean(np.abs(F[c] - F[c - k]))) for k in range(2, 7))
        if m < 1.0: rewind.append(c)
for c in range(chunk, N, chunk):
    if near_cut(c): continue
    loc = np.median(d[max(1, c - 6):c + 6])
    if d[c] > max(4.0, 3.5 * loc): seam.append(c)
r = dict(frames=N, dup_frames=dup, backward=back, cut_rewind=rewind, chunk_seams=seam, ok=not (dup or back or rewind or seam))
json.dump(r, open(out, 'w'), indent=1); print(json.dumps({k: (v if not isinstance(v, list) else v[:15]) for k, v in r.items()}))
sys.exit(0 if r['ok'] else 1)
