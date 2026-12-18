// Atmo.tsx — 星宿篇 v2 天气/粒子层（确定性）
// 规则（xs2/C/seed_rules.md）：所有随机 = rng(globalFrame | 元素序号, layerId)；粒子位置是 t=globalFrame/fps 的解析式（初值 hash(i)+速度×t 取模回卷），
// 不累加状态 → 任意帧可独立渲染，分块渲染无接缝。禁止 Math.random、禁止用 Sequence 局部帧（必须传 globalFrame 或 frameOffset）。
// 用法：<AtmoScene scene="camp" globalFrame={gf} part="back" />（人物之后再叠 part="front"）；或单独 <Atmo kind="embers" globalFrame={gf} layerId={3} />
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

export type AtmoKind =
  | 'snow' | 'embers' | 'stardust' | 'fog' | 'mist' | 'rain' | 'wisps' | 'smoke' | 'dust' | 'goldmotes'
  | 'petals' | 'leaves' | 'runes' | 'meteors' | 'spray' | 'gulls' | 'clouddrift';

// ---------- 确定性随机 ----------
const hash = (a: number, b = 0, c = 0): number => {
  let h = (Math.imul(a | 0, 0x9e3779b1) ^ Math.imul((b | 0) + 0x632be5ab, 0x85ebca77) ^ Math.imul((c | 0) + 0x1b873593, 0xc2b2ae3d)) >>> 0;
  h ^= h >>> 16; h = Math.imul(h, 0x7feb352d) >>> 0; h ^= h >>> 15; h = Math.imul(h, 0x846ca68b) >>> 0; h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
};
/** rng(globalFrame, layerId, i)：逐帧闪烁等「每帧不同」的随机 */
export const rng = (globalFrame: number, layerId: number, i: number) => hash(globalFrame, layerId * 7919 + 13, i);
/** 元素恒定属性（初值/速度/大小）：只依赖 layerId 与序号 */
const H = (layerId: number, i: number, k: number) => hash(i, layerId * 104729 + 7, k);
const wrap = (v: number, m: number) => ((v % m) + m) % m;

type P = {
  kind: AtmoKind;
  globalFrame?: number; // 优先；否则 useCurrentFrame()+frameOffset
  frameOffset?: number;
  layerId?: number;
  density?: number; // 1 = 默认数量
  color?: string;
  wind?: number; // px/s 横向风
  opacity?: number;
  zone?: [number, number]; // 纵向分布区间（0..1 画面高），雾/浪沫等用
  scale?: number; // 粒子尺寸倍率（front 层取 >1）
};

export const Atmo: React.FC<P> = ({kind, globalFrame, frameOffset = 0, layerId = 1, density = 1, color, wind = 0, opacity = 1, zone, scale = 1}) => {
  const f = useCurrentFrame();
  const {width: W, height: Hh, fps} = useVideoConfig();
  const gf = globalFrame ?? f + frameOffset;
  const t = gf / fps;
  const S = W / 1920; // 1080p 基准尺寸，4K 自动放大
  const n = (base: number) => Math.max(1, Math.round(base * density));
  const els: React.ReactNode[] = [];
  const id = `atmo${kind}${layerId}`;
  const z0 = zone ? zone[0] * Hh : 0, z1 = zone ? zone[1] * Hh : Hh;

  switch (kind) {
    case 'snow': {
      for (let i = 0; i < n(160); i++) {
        const r = (1.2 + 3.2 * H(layerId, i, 1) ** 2) * S * scale, vy = (35 + 70 * H(layerId, i, 2)) * S * (r / (3 * S));
        const x = wrap(H(layerId, i, 3) * W + (wind * S + 12 * S) * t + 22 * S * Math.sin(t * (0.6 + H(layerId, i, 4)) + i), W + 40) - 20;
        const y = wrap(H(layerId, i, 5) * (Hh + 40) + vy * t, Hh + 40) - 20;
        els.push(<circle key={i} cx={x} cy={y} r={r} fill={color ?? '#f4f6ff'} opacity={0.55 + 0.45 * H(layerId, i, 6)} />);
      }
      break;
    }
    case 'embers': {
      for (let i = 0; i < n(90); i++) {
        const life = 2.5 + 3 * H(layerId, i, 1); const ph = wrap(t / life + H(layerId, i, 2), 1);
        const x0 = (0.1 + 0.8 * H(layerId, i, 3)) * W; const rise = (0.35 + 0.5 * H(layerId, i, 4)) * Hh;
        const x = x0 + (wind * S + 18 * S) * ph * life + 30 * S * Math.sin(ph * 9 + i);
        const y = Hh * (0.75 + 0.3 * H(layerId, i, 5)) - rise * ph;
        const flick = 0.6 + 0.4 * rng(gf, layerId, i);
        const a = Math.sin(Math.PI * ph) * flick;
        const r = (1.5 + 2.5 * H(layerId, i, 6)) * S * scale;
        const c = color ?? (H(layerId, i, 7) < 0.5 ? '#ffb347' : '#ff7a2a');
        els.push(<ellipse key={i} cx={x} cy={y} rx={r} ry={r * 1.8} fill={c} opacity={a * opacity} transform={`rotate(${20 * Math.sin(ph * 6 + i)} ${x} ${y})`} />);
        if (r > 3 * S) els.push(<circle key={`g${i}`} cx={x} cy={y} r={r * 3} fill={c} opacity={a * 0.18} />);
      }
      break;
    }
    case 'stardust': case 'goldmotes': case 'dust': {
      const base = kind === 'stardust' ? 140 : kind === 'goldmotes' ? 90 : 70;
      const c0 = color ?? (kind === 'stardust' ? '#dfe8ff' : kind === 'goldmotes' ? '#ffe08a' : '#fff4d8');
      for (let i = 0; i < n(base); i++) {
        const sp = (6 + 14 * H(layerId, i, 1)) * S;
        const x = wrap(H(layerId, i, 2) * W + (wind * S + sp * Math.cos(i)) * t, W);
        const y = wrap(H(layerId, i, 3) * Hh - sp * 0.6 * t + 10 * S * Math.sin(t * 0.7 + i), Hh);
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * (1.5 + 3 * H(layerId, i, 4)) + 6.28 * H(layerId, i, 5)));
        const r = (0.8 + 2.2 * H(layerId, i, 6) ** 3) * S * scale;
        if (kind === 'stardust' && r > 2 * S) {
          const L = r * 4 * tw;
          els.push(<path key={i} d={`M${x - L},${y} L${x + L},${y} M${x},${y - L} L${x},${y + L}`} stroke={c0} strokeWidth={0.9 * S} opacity={tw} />);
        }
        els.push(<circle key={`c${i}`} cx={x} cy={y} r={r} fill={c0} opacity={tw * (kind === 'dust' ? 0.5 : 0.9)} />);
      }
      break;
    }
    case 'fog': case 'mist': case 'smoke': case 'clouddrift': {
      const cnt = kind === 'clouddrift' ? 7 : 9;
      const c0 = color ?? (kind === 'smoke' ? '#2a1a24' : kind === 'clouddrift' ? '#ffffff' : '#d8e0ee');
      for (let i = 0; i < n(cnt); i++) {
        const rw = (0.25 + 0.3 * H(layerId, i, 1)) * W * scale, rh = rw * (kind === 'smoke' ? 0.6 : 0.22);
        const sp = (kind === 'smoke' ? 8 : 14 + 18 * H(layerId, i, 2)) * S + wind * S;
        const x = wrap(H(layerId, i, 3) * (W + 2 * rw) + sp * t, W + 2 * rw) - rw;
        const yb = zone ? z0 + (z1 - z0) * H(layerId, i, 4) : (kind === 'mist' || kind === 'fog' ? 0.55 + 0.4 * H(layerId, i, 4) : 0.1 + 0.5 * H(layerId, i, 4)) * Hh;
        const y = kind === 'smoke' ? wrap(yb - 12 * S * t, Hh + rh) : yb + 6 * S * Math.sin(t * 0.3 + i);
        const a = (kind === 'smoke' ? 0.28 : kind === 'clouddrift' ? 0.35 : 0.3) * opacity;
        els.push(<ellipse key={i} cx={x} cy={y} rx={rw} ry={rh} fill={`url(#${id}g)`} opacity={a} />);
      }
      return (
        <AbsoluteFill style={{pointerEvents: 'none'}}>
          <svg width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>
            <defs>
              <radialGradient id={`${id}g`}>
                <stop offset="0%" stopColor={c0} stopOpacity={1} />
                <stop offset="60%" stopColor={c0} stopOpacity={0.45} />
                <stop offset="100%" stopColor={c0} stopOpacity={0} />
              </radialGradient>
            </defs>
            {els}
          </svg>
        </AbsoluteFill>
      );
    }
    case 'rain': {
      for (let i = 0; i < n(220); i++) {
        const vy = (900 + 500 * H(layerId, i, 1)) * S, len = (18 + 26 * H(layerId, i, 2)) * S * scale, slant = (wind || -120) * S;
        const per = (Hh + len) / vy; const ph = wrap(t / per + H(layerId, i, 3), 1);
        const y = ph * (Hh + len) - len; const x = wrap(H(layerId, i, 4) * W + slant * ph * per, W);
        const dx = slant / vy * len;
        els.push(<line key={i} x1={x} y1={y} x2={x + dx} y2={y + len} stroke={color ?? '#c8d8f0'} strokeWidth={1.2 * S} opacity={0.35 + 0.3 * H(layerId, i, 5)} />);
      }
      break;
    }
    case 'wisps': {
      for (let i = 0; i < n(14); i++) {
        const bx = (0.12 + 0.76 * H(layerId, i, 1)) * W, by = (0.3 + 0.45 * H(layerId, i, 2)) * Hh;
        const x = bx + 40 * S * Math.sin(t * (0.5 + 0.5 * H(layerId, i, 3)) + i), y = by + 25 * S * Math.sin(t * (0.9 + H(layerId, i, 4)) + i * 2);
        const pulse = 0.6 + 0.4 * Math.sin(t * 3 + i) * (0.7 + 0.3 * rng(gf, layerId, i));
        const r = (5 + 7 * H(layerId, i, 5)) * S * scale; const c = color ?? (H(layerId, i, 6) < 0.6 ? '#4affb0' : '#9a7aff');
        for (let k = 4; k >= 1; k--) { // 拖尾：按解析式回推前几个时刻
          const tk = t - k * 0.08; const xk = bx + 40 * S * Math.sin(tk * (0.5 + 0.5 * H(layerId, i, 3)) + i), yk = by + 25 * S * Math.sin(tk * (0.9 + H(layerId, i, 4)) + i * 2) - k * 6 * S;
          els.push(<circle key={`${i}t${k}`} cx={xk} cy={yk} r={r * (1 - k * 0.18)} fill={c} opacity={0.12 * pulse} />);
        }
        els.push(<circle key={`${i}h`} cx={x} cy={y} r={r * 3.2} fill={c} opacity={0.16 * pulse} />);
        els.push(<circle key={`${i}c`} cx={x} cy={y} r={r} fill={c} opacity={0.85 * pulse} />);
        els.push(<circle key={`${i}w`} cx={x} cy={y} r={r * 0.45} fill="#eafff6" opacity={pulse} />);
      }
      break;
    }
    case 'petals': case 'leaves': {
      const cols = kind === 'petals' ? ['#f8c8d8', '#ffe0ea', '#f0b0c8'] : ['#d8502a', '#e8782a', '#b83a22', '#e8a040'];
      for (let i = 0; i < n(kind === 'petals' ? 40 : 34); i++) {
        const vy = (40 + 50 * H(layerId, i, 1)) * S, vx = (wind || 40) * S * (0.6 + 0.8 * H(layerId, i, 2));
        const x = wrap(H(layerId, i, 3) * W + vx * t + 50 * S * Math.sin(t * 1.3 + i), W + 60) - 30;
        const y = wrap(H(layerId, i, 4) * (Hh + 60) + vy * t, Hh + 60) - 30;
        const rot = (t * (90 + 120 * H(layerId, i, 5)) + 360 * H(layerId, i, 6)) % 360;
        const s = (kind === 'petals' ? 5 : 8) * S * scale * (0.7 + 0.6 * H(layerId, i, 7));
        const flip = Math.abs(Math.cos(t * 2.2 + i)) * 0.8 + 0.2;
        els.push(<ellipse key={i} cx={0} cy={0} rx={s} ry={s * 0.55 * flip} fill={color ?? cols[i % cols.length]} opacity={0.9 * opacity}
          transform={`translate(${x} ${y}) rotate(${rot})`} />);
      }
      break;
    }
    case 'runes': {
      const glyph = ['M-6,-6 L6,-6 M0,-6 L0,6 M-5,6 L5,6', 'M-6,0 L6,0 M-3,-6 L-3,6 M3,-6 L3,6', 'M-6,-6 L6,6 M6,-6 L-6,6 M-6,0 L6,0', 'M0,-7 L6,0 L0,7 L-6,0 Z', 'M-6,-4 A6,6 0 1 0 6,-4 M0,-7 L0,7'];
      for (let i = 0; i < n(36); i++) {
        const life = 4 + 3 * H(layerId, i, 1); const ph = wrap(t / life + H(layerId, i, 2), 1);
        const x = (0.08 + 0.84 * H(layerId, i, 3)) * W + 20 * S * Math.sin(ph * 6 + i), y = Hh * (0.95 - 0.7 * ph);
        const s = (1 + 1.4 * H(layerId, i, 4)) * S * scale; const a = Math.sin(Math.PI * ph) * (0.6 + 0.4 * rng(gf, layerId, i));
        els.push(<path key={i} d={glyph[i % glyph.length]} stroke={color ?? (i % 3 ? '#6ae8ff' : '#ffe08a')} strokeWidth={1.6} fill="none" opacity={a * opacity}
          transform={`translate(${x} ${y}) rotate(${(t * 40 + 90 * i) % 360}) scale(${s})`} />);
      }
      break;
    }
    case 'meteors': {
      for (let i = 0; i < n(5); i++) {
        const per = 3.5 + 4 * H(layerId, i, 1); const k = Math.floor(t / per + H(layerId, i, 2)); const ph = wrap(t / per + H(layerId, i, 2), 1);
        if (ph > 0.18) continue; // 每周期只亮 18%
        const q = ph / 0.18; const sx = (0.1 + 0.8 * hash(k, layerId, i)) * W, sy = (0.05 + 0.3 * hash(k, layerId, i + 99)) * Hh;
        const L = 260 * S, dx = -0.8 * L * q, dy = 0.45 * L * q;
        els.push(<line key={i} x1={sx + dx} y1={sy + dy} x2={sx + dx + 0.8 * L * 0.5} y2={sy + dy - 0.45 * L * 0.5} stroke={color ?? '#fff6e0'} strokeWidth={2 * S} strokeLinecap="round" opacity={Math.sin(Math.PI * q)} />);
      }
      break;
    }
    case 'spray': {
      for (let i = 0; i < n(60); i++) {
        const per = 1.6 + 1.4 * H(layerId, i, 1); const ph = wrap(t / per + H(layerId, i, 2), 1);
        const x0 = H(layerId, i, 3) * W, y0 = (zone ? z0 + (z1 - z0) * H(layerId, i, 4) : (0.8 + 0.15 * H(layerId, i, 4)) * Hh);
        const vx = (wind || 30) * S, h = (40 + 80 * H(layerId, i, 5)) * S;
        const x = x0 + vx * ph * per, y = y0 - 4 * h * ph * (1 - ph);
        els.push(<circle key={i} cx={x} cy={y} r={(1.5 + 2.5 * H(layerId, i, 6)) * S * scale} fill={color ?? '#fff6ee'} opacity={0.8 * Math.sin(Math.PI * ph)} />);
      }
      break;
    }
    case 'gulls': {
      for (let i = 0; i < n(5); i++) {
        const sp = (30 + 30 * H(layerId, i, 1)) * S; const x = wrap(H(layerId, i, 2) * W + sp * t, W + 200) - 100;
        const y = (0.12 + 0.25 * H(layerId, i, 3)) * Hh + 10 * S * Math.sin(t * 0.8 + i);
        const flap = Math.sin(t * (5 + 2 * H(layerId, i, 4)) + i) * 6 * S; const w = (14 + 10 * H(layerId, i, 5)) * S * scale;
        els.push(<path key={i} d={`M${x - w},${y - flap} Q${x - w * 0.4},${y - w * 0.35} ${x},${y} Q${x + w * 0.4},${y - w * 0.35} ${x + w},${y - flap}`} stroke={color ?? '#3a2a40'} strokeWidth={2.2 * S} fill="none" opacity={0.8} />);
      }
      break;
    }
  }
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity}}>
      <svg width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>{els}</svg>
    </AbsoluteFill>
  );
};

// ---------- 场景 → 天气层配置（与 scenes_manifest.json 的 atmo 一致）----------
type L = Omit<P, 'globalFrame' | 'frameOffset'> & {part: 'back' | 'front'};
export const SCENE_ATMO: Record<string, L[]> = {
  battlefield: [{kind: 'smoke', layerId: 11, part: 'back', zone: [0.1, 0.5]}, {kind: 'embers', layerId: 12, part: 'back'}, {kind: 'embers', layerId: 13, part: 'front', density: 0.4, scale: 1.8, wind: 30}],
  camp: [{kind: 'embers', layerId: 21, part: 'back', density: 0.5}, {kind: 'snow', layerId: 22, part: 'back', density: 0.6}, {kind: 'snow', layerId: 23, part: 'front', density: 0.25, scale: 1.8}],
  lecture: [{kind: 'dust', layerId: 31, part: 'back'}, {kind: 'dust', layerId: 32, part: 'front', density: 0.3, scale: 1.6}],
  eastsea: [{kind: 'gulls', layerId: 41, part: 'back'}, {kind: 'spray', layerId: 42, part: 'front', zone: [0.85, 0.98]}],
  heaven: [{kind: 'clouddrift', layerId: 51, part: 'back', zone: [0.55, 0.85]}, {kind: 'goldmotes', layerId: 52, part: 'back'}, {kind: 'goldmotes', layerId: 53, part: 'front', density: 0.3, scale: 1.7}],
  tower: [{kind: 'stardust', layerId: 61, part: 'back'}, {kind: 'meteors', layerId: 62, part: 'back', density: 0.6}],
  chess: [{kind: 'stardust', layerId: 71, part: 'back'}, {kind: 'stardust', layerId: 72, part: 'front', density: 0.3, scale: 1.8}],
  lake: [{kind: 'mist', layerId: 81, part: 'back', zone: [0.45, 0.7]}, {kind: 'petals', layerId: 82, part: 'front', density: 0.6}, {kind: 'mist', layerId: 83, part: 'front', zone: [0.8, 1.0], opacity: 0.6}],
  pavilion: [{kind: 'leaves', layerId: 91, part: 'back', density: 0.6}, {kind: 'leaves', layerId: 92, part: 'front', density: 0.3, scale: 1.8}],
  formation: [{kind: 'runes', layerId: 101, part: 'back'}, {kind: 'stardust', layerId: 102, part: 'back', color: '#9af0ff', density: 0.6}, {kind: 'runes', layerId: 103, part: 'front', density: 0.25, scale: 1.8}],
  cave: [{kind: 'fog', layerId: 111, part: 'back', color: '#6a4a8a', zone: [0.6, 0.95]}, {kind: 'wisps', layerId: 112, part: 'back'}, {kind: 'fog', layerId: 113, part: 'front', color: '#3a2a4a', zone: [0.85, 1.0], opacity: 0.7}],
  heavendao: [{kind: 'stardust', layerId: 121, part: 'back', density: 1.2}, {kind: 'meteors', layerId: 122, part: 'back'}, {kind: 'stardust', layerId: 123, part: 'front', density: 0.3, scale: 2}],
};

export const AtmoScene: React.FC<{scene: string; part: 'back' | 'front'; globalFrame?: number; frameOffset?: number; intensity?: number}> = ({scene, part, globalFrame, frameOffset, intensity = 1}) => (
  <>
    {(SCENE_ATMO[scene] ?? []).filter((l) => l.part === part).map(({part: _p, ...l}) => (
      <Atmo key={`${l.kind}${l.layerId}`} {...l} density={(l.density ?? 1) * intensity} globalFrame={globalFrame} frameOffset={frameOffset} />
    ))}
  </>
);
