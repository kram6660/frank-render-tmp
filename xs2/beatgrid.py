#!/usr/bin/env python3
"""beatgrid.py ref_full.mp3 [--fps 30] [--out beatgrid.json]
测 BPM 与拍点网格（librosa），输出每拍秒数/帧号、小节首拍、重拍候选。用于镜头表切点吸附与 verify_cuts。"""
import sys, json, numpy as np, librosa
src = sys.argv[1]; fps = int(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 30
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'beatgrid.json'
y, sr = librosa.load(src, sr=22050, mono=True); dur = len(y) / sr
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=256)
tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=256, tightness=120)
tempo = float(np.atleast_1d(tempo)[0]); bt = librosa.frames_to_time(beats, sr=sr, hop_length=256)
# 用中位拍距拟合恒定网格（相位取最小二乘），并保留实测拍点
ibi = float(np.median(np.diff(bt))); bpm_fit = 60 / ibi
k = np.round((bt - bt[0]) / ibi); A = np.vstack([k, np.ones_like(k)]).T
(ibi2, ph), *_ = np.linalg.lstsq(A, bt, rcond=None); ph = ph % ibi2
grid = np.arange(ph, dur, ibi2)
# 每拍能量 → 小节相位（4/4：找能量最高的相位作为首拍）
rms = librosa.feature.rms(y=y, hop_length=256)[0]; rt = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=256)
def e_at(t): i = np.searchsorted(rt, t); return float(oenv[min(i, len(oenv) - 1)])
E = np.array([e_at(t) for t in grid]); bar_ph = int(np.argmax([E[p::4].mean() for p in range(4)]))
# 静音段（rms < 8% 中位）
q = rms < 0.2 * np.median(rms); sil = []; s0 = None
for t, v in zip(rt, q):
    if v and s0 is None: s0 = t
    if not v and s0 is not None:
        if t - s0 > 0.5: sil.append([round(s0, 3), round(t, 3)])
        s0 = None
strong = sorted(range(len(grid)), key=lambda i: -E[i])[:12]
res = dict(src=src, dur=round(dur, 3), fps=fps, bpm_track=round(tempo, 3), bpm_grid=round(60 / ibi2, 3), ibi=round(float(ibi2), 5),
           phase=round(float(ph), 4), bar_phase=bar_ph, beats_s=[round(float(t), 4) for t in grid],
           beats_f=[int(round(t * fps)) for t in grid], measured_s=[round(float(t), 4) for t in bt],
           downbeats_s=[round(float(t), 4) for t in grid[bar_ph::4]], strong_s=sorted(round(float(grid[i]), 3) for i in strong), silences=sil,
           grid_err_ms=round(float(np.median(np.abs(bt - (ph + np.round((bt - ph) / ibi2) * ibi2))) * 1000), 1))
# 恒定网格误差大（变速/散板）→ 切点吸附改用实测拍点，并给分段 BPM
if res['grid_err_ms'] > 30:
    res['grid_mode'] = 'measured'; res['beats_s'] = res['measured_s']; res['beats_f'] = [int(round(t * fps)) for t in bt]
    seg = []
    for a in range(0, int(dur), 10):
        m = [t for t in bt if a <= t < a + 10]
        if len(m) > 3: seg.append([a, round(60 / float(np.median(np.diff(m))), 1)])
    res['bpm_by_10s'] = seg
else: res['grid_mode'] = 'constant'
res['ibi'] = round(float(np.median(np.diff(res['beats_s']))), 5)
json.dump(res, open(out, 'w'), indent=1); print({k: v for k, v in res.items() if k not in ('beats_s', 'beats_f', 'measured_s', 'downbeats_s')})
