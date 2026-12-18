#!/usr/bin/env python3
"""Static cut-sheet checker (Director Pipeline v2 §3). Usage: check_shots.py qa/shots.json [--out qa/check_shots.json]
Reads the shots.ts export (tools/export_shots.mjs). Exit 1 if any hard rule fails. No render needed."""
import json, sys, math, statistics, collections
src = sys.argv[1] if len(sys.argv) > 1 else 'qa/shots.json'
out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'qa/check_shots.json'
D = json.load(open(src)); S = D['shots']; FILM = D['film']; BEATS = D['beats']; GAPS = D['gaps']
RANK = {'EWS': 0, 'WS': 1, 'FS': 2, 'MS': 3, 'MCU': 4, 'CU': 5, 'ECU': 6}
SPECIAL = {'INSERT', 'PAGE', 'CARD'}
fails, warns, info = [], [], {}
def F(msg): fails.append(msg)
def W(msg): warns.append(msg)
n = len(S); dur = [s['t1'] - s['t0'] for s in S]
# 1 count + continuity
_ib = None
try:
    _gg = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(src)), 'beatgrid.json'))); _ib = _gg['ibi']
except Exception: pass
_lo, _hi = (int(FILM['dur'] / (2.6 * _ib)), int(FILM['dur'] / (1.3 * _ib))) if _ib else (64, 120)
if not _lo <= n <= _hi: F(f'shot count {n} not in {_lo}–{_hi}（按拍：平均 1.3–2.6 拍一镜）')
if abs(S[0]['t0']) > 1e-6 or abs(S[-1]['t1'] - FILM['dur']) > 1e-6: F('film not covered 0..dur')
for a, b in zip(S, S[1:]):
    if abs(a['t1'] - b['t0']) > 1e-6: F(f'gap/overlap {a["id"]}→{b["id"]}')
# 2 per 10 s windows
win = []
for w0 in range(0, math.ceil(FILM['dur']), 10):
    w1 = min(w0 + 10, FILM['dur'])
    if w1 - w0 < 5: continue
    inw = [s for s in S if s['t0'] < w1 and s['t1'] > w0 and min(s['t1'], w1) - max(s['t0'], w0) >= 0.3]
    setups = {(s['size'], s['angle']) for s in inw}
    noneye = [s for s in inw if s['angle'] != 'eye' or s['size'] in ('PAGE',)]
    cu = [s for s in inw if s['size'] in ('CU', 'ECU', 'INSERT')]
    two = [s for s in inw if s.get('twoShot')]
    r = dict(w=f'{w0}-{w1}', setups=len(setups), noneye=len(noneye), cu=len(cu), two=len(two))
    win.append(r)
    if len(setups) < 3: F(f'window {w0}-{w1}: only {len(setups)} setups')
    if not noneye: F(f'window {w0}-{w1}: no non-eye-level shot')
    if not cu: F(f'window {w0}-{w1}: no CU/ECU/insert')
    if len(two) > 1: F(f'window {w0}-{w1}: {len(two)} flat two-shots (>1)')
info['windows'] = win
# 3 adjacency
for a, b in zip(S, S[1:]):
    if a['size'] in SPECIAL or b['size'] in SPECIAL:
        if a['size'] == b['size'] and a['angle'] == b['angle']: F(f'{a["id"]}→{b["id"]} same special size+angle')
        continue
    if abs(RANK[a['size']] - RANK[b['size']]) < 2 and a['angle'] == b['angle']:
        F(f'{a["id"]}→{b["id"]} {a["size"]}/{a["angle"]}→{b["size"]}/{b["angle"]}: size step <2 and same angle')
for a, b, c in zip(S, S[1:], S[2:]):
    if a['size'] == b['size'] == c['size']: F(f'3 same size in a row {a["id"]}-{c["id"]} ({a["size"]})')
# 4 distribution
cnt = collections.Counter(s['size'] for s in S); info['sizes'] = dict(cnt)
cu_share = (cnt['CU'] + cnt['ECU']) / n; info['cu_ecu_share'] = round(cu_share, 3)
info['cu_ecu_insert_share'] = round((cnt['CU'] + cnt['ECU'] + cnt['INSERT']) / n, 3)
if not 0.18 <= cu_share <= 0.40: F(f'CU+ECU share {cu_share:.0%} (target ≈25%, 18–40%)')
two = sum(1 for s in S if s.get('twoShot')) / n; info['two_shot_share'] = round(two, 3)
if two > 0.2: F(f'flat two-shots {two:.0%} > 20%')
info['angles'] = dict(collections.Counter(s['angle'] for s in S))
if info['angles'].get('low', 0) < 2 or info['angles'].get('high', 0) < 2 or info['angles'].get('dutch', 0) < 2: F('need ≥2 low, ≥2 high, ≥2 dutch shots')
# 5 motion: camera keys must move; static ≤3 s
def moving(s):
    ks = s['cam']
    if len(ks) < 2: return False
    z = [k.get('zoom', 1) for k in ks]; x = [k.get('x', 960) for k in ks]; y = [k.get('y', 540) for k in ks]; r = [k.get('dutch', 0) or 0 for k in ks]
    zr = max(z) / max(1e-6, min(z)); pan = max(max(x) - min(x), max(y) - min(y)) * max(z) / 1920
    return zr > 1.03 or pan > 0.03 or (max(r) - min(r)) > 1.5
mv = [moving(s) for s in S]; info['moving_share'] = round(sum(mv) / n, 3)
for s, m, dd in zip(S, mv, dur):
    if (not m or s['move'] == 'static') and dd > 3.0: F(f'{s["id"]} static {dd:.1f}s > 3 s')
    if not m and s['size'] not in ('CARD',): W(f'{s["id"]} camera barely moves ({s["move"]})')
if sum(mv) / n < 0.7: F(f'moving shots {sum(mv)/n:.0%} < 70%')
# 6 transitions
cuts = [s['cut'] for s in S[1:]]; hard = sum(1 for c in cuts if c == 'hard') / len(cuts)
info['hard_cut_share'] = round(hard, 3); info['transitions'] = dict(collections.Counter(c for c in cuts if c != 'hard'))
if hard < 0.7: F(f'hard cuts {hard:.0%} < 70%')
# 6b 星宿 v2（153.md）：转场/分格改上限 + 同套路连续重复 + rules_check 去重复 + 卡拍（rules_v2.py）
import os as _o
sys.path.insert(0, _o.path.dirname(_o.path.abspath(__file__))); import rules_v2
_g = sys.argv[sys.argv.index('--grid') + 1] if '--grid' in sys.argv else _o.path.join(_o.path.dirname(_o.path.abspath(src)), 'beatgrid.json')
GRID = json.load(open(_g)) if _o.path.exists(_g) else None
if GRID is None: F('卡拍: 找不到 beatgrid.json（先跑 beatgrid.py）')
rules_v2.check(S, FILM, GRID, F, W, info)
info['transition_kinds'] = len(set(c for c in cuts if c != 'hard')); info['transitions'] = dict(collections.Counter(c for c in cuts if c != 'hard'))
# 6c 人物必须走 charkit（cast 轨道），禁用 toon
info['cast_tracks'] = sum(len(s.get('cast') or []) for s in S)
for s in S:
    for c in s.get('cast') or []:
        if c.get('k') not in ('side', 'bust', 'emb', 'bl', 'blbust'): F(f'{s["id"]}: cast {c.get("id")} 不是人物库轨道（charkit/Blender）')
# 7 layers + beats + lengths
for s in S:
    if len([x for x in s['layers'].split('|')]) < 3: W(f'{s["id"]} fewer than 3 planes declared')
fps = FILM['fps']
for b in BEATS:
    # beat must be a cut or a slam/hit inside a shot
    at_cut = any(abs(s['t0'] - b) < 0.05 for s in S)
    hit = any(s['t0'] < b < s['t1'] and s.get('comic') == 'slam' for s in S)
    if not (at_cut or hit): F(f'beat {b}: no cut or slam')
for g0, g1 in GAPS:
    inside = [s for s in S if s['t0'] >= g0 - 0.05 and s['t1'] <= g1 + 0.4]
    fast = [s for s in inside if s['t1'] - s['t0'] < 1.4]
    if fast: W(f'gap {g0}-{g1}: short shots {[s["id"] for s in fast]} (gaps should hold)')
info['asl'] = round(statistics.mean(dur), 3); info['median'] = round(statistics.median(dur), 3); info['max'] = round(max(dur), 2); info['n'] = n
if not 0.6 <= info['asl'] <= 2.2: F(f'ASL {info["asl"]} not in 0.6–2.2（卡拍版）')
if max(dur) > 4.0: W(f'longest shot {max(dur):.1f}s')
comic = collections.Counter(s.get('comic') for s in S if s.get('comic')); info['comic'] = dict(comic)
# 8 v2.1 大字最短可见时长（tools/text_audit.py；源码目录 = shots.json 同级的 ../src）
import os as _os
_src = _os.path.join(_os.path.dirname(_os.path.abspath(src)), '..', 'src')
if _os.path.isdir(_src):
    sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import text_audit
    TA = text_audit.audit(src, _src); info['big_text_min_visible'] = TA['min_visible']; info['big_texts'] = len(TA['items'])
    for x in TA['fails']: F('大字可见时长: ' + x)
    for x in TA['warns']: W('大字: ' + x)
    json.dump(TA, open(_os.path.join(_os.path.dirname(_os.path.abspath(out)), 'texts.json'), 'w'), ensure_ascii=False, indent=1)
else: F('text audit: 找不到源码目录 ' + _src + '（大字时长检查无法运行）')
rep = dict(ok=not fails, fails=fails, warns=warns, info=info)
json.dump(rep, open(out, 'w'), ensure_ascii=False, indent=1)
print(json.dumps(info, ensure_ascii=False))
for x in fails: print('FAIL', x)
for x in warns: print('warn', x)
print('PASS' if not fails else f'{len(fails)} FAILS')
sys.exit(1 if fails else 0)
