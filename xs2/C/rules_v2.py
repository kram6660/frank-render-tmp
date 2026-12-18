"""rules_v2.py — 星宿篇 v2 新增剪辑规则（被 check_shots.py import；也可单跑 rules_v2.py qa/shots.json beatgrid.json）
来源：择天记 kadian-renwuzhi 的 rules_check / verify_cuts 规则 + ztj3 v2 被骂「一闪+分格反复」教训（152.md）。
shots 字段约定（v2 新增）：bg 场景 id、act 主体动作 id、beats 该镜拍数、cont 跨切续接键(同 cont 的相邻镜时钟续接)。"""
import json, sys, collections
PANEL_CUTS = {'insetExpand', 'panelSplit', 'panelShrink', 'slashPanel'}
FLASH = {'flash', 'flashcut', 'whiteFlash', 'flashWhite'}
CAP = dict(panel=4, flash=2, nonhard_share=0.30, same_bg_run=2, adj_same_act=0)

def snap_ok(t, fps, beats_f, tol=(0, 1)):
    f = int(round(t * fps)); return any(f - b in tol for b in beats_f), f

def check(S, film, grid=None, F=print, W=print, info=None):
    info = {} if info is None else info; n = len(S); cuts = [s['cut'] for s in S[1:]]
    # 1 转场/分格上限（默认硬切）
    panel = [s['id'] for s in S if s['cut'] in PANEL_CUTS or s.get('panel') or s.get('inset')]
    flash = [s['id'] for s in S if s['cut'] in FLASH or s.get('flash')]
    info['panel_uses'] = len(panel); info['flash_uses'] = len(flash)
    info['nonhard_share'] = round(sum(c != 'hard' for c in cuts) / max(1, len(cuts)), 3)
    if len(panel) > CAP['panel']: F(f'分格 {len(panel)} 处 > 上限 {CAP["panel"]}: {panel}')
    for s in S:
        if (s['cut'] in PANEL_CUTS or s.get('panel')) and not s.get('why'): F(f'{s["id"]} 分格缺叙事理由 why（只放在真正需要并列的点）')
    if len(flash) > CAP['flash']: F(f'flashcut {len(flash)} > 上限 {CAP["flash"]}: {flash}')
    if info['nonhard_share'] > CAP['nonhard_share']: F(f'非硬切占比 {info["nonhard_share"]:.0%} > {CAP["nonhard_share"]:.0%}（默认硬切）')
    # 2 同一转场套路连续 ≥2 = 重复（套路 = 非硬切转场名；分格族视为同一套路；闪+分格组合也算）
    fam = lambda c: 'panel' if c in PANEL_CUTS else 'flash' if c in FLASH else c
    for a, b in zip(S[1:], S[2:]):
        if a['cut'] != 'hard' and fam(a['cut']) == fam(b['cut']): F(f'{a["id"]}→{b["id"]} 转场套路连续重复（{fam(a["cut"])}）')
    for i in range(1, n - 3):
        w = [fam(S[j]['cut']) for j in range(i, i + 4)]
        if 'flash' in w and w.count('panel') >= 2: F(f'{S[i]["id"]}–{S[i+3]["id"]} 「一闪 + 多格」套路（ztj3 v2 被骂模式）')
    # 3 rules_check 去重复：同背景 ≤2 连、相邻镜同动作 0
    bg = lambda s: s.get('bg') or s['layers'].split('|')[0].strip()
    run = 1
    for a, b in zip(S, S[1:]):
        run = run + 1 if bg(a) == bg(b) else 1
        if run > CAP['same_bg_run']: F(f'{b["id"]} 同背景连续 {run} 镜（{bg(b)}）> {CAP["same_bg_run"]}')
        if a.get('act') and a.get('act') == b.get('act') and a.get('act') not in ('none', 'fx'):
            F(f'{a["id"]}→{b["id"]} 相邻镜同动作 {a["act"]}')
    missing = [s['id'] for s in S if not s.get('bg') or not s.get('act')]
    if missing: W(f'{len(missing)} 镜缺 bg/act 字段，去重复检查退化为 layers 首项: {missing[:8]}')
    # 4 卡拍：切点在拍点帧或 +1；拍数 1–2 为主，情绪镜 3–4
    if grid:
        fps = film['fps']; bf = grid['beats_f']; off = []
        for s in S[1:]:
            ok, f = snap_ok(s['t0'], fps, bf)
            if not ok and not s.get('offbeat'): off.append(f'{s["id"]}@f{f}')
        info['cuts_on_beat'] = round(1 - len(off) / max(1, n - 1), 3)
        if off: F(f'{len(off)} 个切点不在拍点帧/+1: {off[:10]}')
        ibi = grid['ibi']; nb = [round((s['t1'] - s['t0']) / ibi, 2) for s in S]
        info['beats_per_shot'] = dict(collections.Counter(min(8, round(x)) for x in nb))
        short = sum(1 for x in nb if x <= 2.2) / n; info['share_1_2_beats'] = round(short, 3)
        if short < 0.55: F(f'1–2 拍一镜占比 {short:.0%} < 55%（以 1–2 拍为主）')
        for s, x in zip(S, nb):
            if x > 4.3 and not s.get('hold'): F(f'{s["id"]} {x} 拍 > 4（情绪镜最多 3–4 拍，超出需 hold 理由）')
            if 2.5 < x <= 4.3 and not (s.get('mood') or s.get('hold')): W(f'{s["id"]} {x} 拍，非情绪镜应 1–2 拍')
    return info

if __name__ == '__main__':
    D = json.load(open(sys.argv[1])); G = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
    fails = []; warns = []
    info = check(D['shots'], D['film'], G, fails.append, warns.append)
    print(json.dumps(info, ensure_ascii=False)); [print('FAIL', x) for x in fails]; [print('warn', x) for x in warns]
    print('PASS' if not fails else f'{len(fails)} FAILS'); sys.exit(1 if fails else 0)
