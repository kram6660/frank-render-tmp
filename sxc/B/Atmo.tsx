// Atmo.tsx — 商心慈篇天气/粒子层（确定性；拷自星宿篇 v2，新增 catkins/candle/bolts/incense/steam/beam）
// 规则（xs2/C/seed_rules.md）：所有随机 = rng(globalFrame | 元素序号, layerId)；粒子位置是 t=globalFrame/fps 的解析式（初值 hash(i)+速度×t 取模回卷），
// 不累加状态 → 任意帧可独立渲染，分块渲染无接缝。禁止 Math.random、禁止用 Sequence 局部帧（必须传 globalFrame 或 frameOffset）。
// 用法：<AtmoScene scene="camp" globalFrame={gf} part="back" />（人物之后再叠 part="front"）；或单独 <Atmo kind="embers" globalFrame={gf} layerId={3} />
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';

export type AtmoKind =
  | 'snow' | 'embers' | 'stardust' | 'fog' | 'mist' | 'rain' | 'wisps' | 'smoke' | 'dust' | 'goldmotes'
  | 'petals' | 'leaves' | 'runes' | 'meteors' | 'spray' | 'gulls' | 'clouddrift'
  | 'catkins' | 'candle' | 'bolts' | 'incense' | 'steam' | 'beam';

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
  pos?: [number, number][]; // candle/incense/beam 的锚点（0..1 画面坐标，1080p 中心裁切 = 推拉 1.0×）
};

export const Atmo: React.FC<P> = ({kind, globalFrame, frameOffset = 0, layerId = 1, density = 1, color, wind = 0, opacity = 1, zone, scale = 1, pos}) => {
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
    case 'catkins': { // 柳絮：慢飘白绒球（带柔光）
      for (let i = 0; i < n(36); i++) {
        const vx = (wind || 26) * S * (0.5 + H(layerId, i, 1)), vy = (6 + 10 * H(layerId, i, 2)) * S;
        const x = wrap(H(layerId, i, 3) * W + vx * t + 40 * S * Math.sin(t * 0.7 + i), W + 60) - 30;
        const y = wrap(H(layerId, i, 4) * (Hh + 60) + vy * t + 30 * S * Math.sin(t * 0.5 + i * 1.7), Hh + 60) - 30;
        const r = (2 + 2.5 * H(layerId, i, 5)) * S * scale;
        els.push(<circle key={`g${i}`} cx={x} cy={y} r={r * 2.6} fill={color ?? '#fff8ec'} opacity={0.18 * opacity} />);
        els.push(<circle key={i} cx={x} cy={y} r={r} fill={color ?? '#fffaf2'} opacity={0.85 * opacity} />);
      }
      break;
    }
    case 'candle': { // 烛光暖晕：锚点处径向光，慢呼吸 + 极小逐帧抖（不闪屏）
      const P0: [number, number][] = pos ?? [[0.3, 0.55]];
      P0.forEach(([px, py]: [number, number], i: number) => {
        const r = (260 + 40 * Math.sin(t * 1.3 + i)) * S * scale;
        const a = (0.32 + 0.06 * Math.sin(t * 6.3 + i * 2) + 0.03 * (rng(gf, layerId, i) - 0.5)) * opacity;
        els.push(<circle key={i} cx={px * W} cy={py * Hh} r={r} fill={`url(#${id}c)`} opacity={a} />);
      });
      return (
        <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen'}}>
          <svg width={W} height={Hh} viewBox={`0 0 ${W} ${Hh}`}>
            <defs><radialGradient id={`${id}c`}><stop offset="0%" stopColor={color ?? '#ffb860'} stopOpacity={1} /><stop offset="45%" stopColor={color ?? '#ff9a40'} stopOpacity={0.35} /><stop offset="100%" stopColor={color ?? '#ff9a40'} stopOpacity={0} /></radialGradient></defs>
            {els}
          </svg>
        </AbsoluteFill>
      );
    }
    case 'bolts': { // 落雷：每周期亮 0.3 s 的折线闪电 + 顶部柔光（≤0.22，不做全屏闪白，守 flash 规则）
      for (let i = 0; i < n(3); i++) {
        const per = 2.6 + 2.2 * H(layerId, i, 1); const k = Math.floor(t / per + H(layerId, i, 2)); const ph = wrap(t / per + H(layerId, i, 2), 1);
        const on = ph < 0.1 ? Math.sin(Math.PI * ph / 0.1) : 0;
        if (on <= 0) continue;
        const x0 = (0.1 + 0.8 * hash(k, layerId, i)) * W; let x = x0, y = 0; let d = `M${x},${y}`;
        const seg = 9; const yEnd = (0.45 + 0.35 * hash(k, layerId, i + 7)) * Hh;
        for (let j = 1; j <= seg; j++) { x += (hash(k, j, i + 3) - 0.5) * 90 * S; y = yEnd * j / seg; d += ` L${x},${y}`; }
        els.push(<circle key={`gl${i}`} cx={x0} cy={0} r={Hh * 0.6} fill={color ?? '#c8d8ff'} opacity={0.22 * on * opacity} />);
        els.push(<path key={`w${i}`} d={d} stroke={color ?? '#c8d8ff'} strokeWidth={9 * S} fill="none" opacity={0.35 * on} strokeLinejoin="round" />);
        els.push(<path key={`c${i}`} d={d} stroke="#ffffff" strokeWidth={2.6 * S} fill="none" opacity={on} strokeLinejoin="round" />);
      }
      break;
    }
    case 'incense': case 'steam': { // 香烟细缕 / 蒸汽团：自锚点上升
      const P0: [number, number][] = pos ?? [[0.5, 0.75]];
      P0.forEach(([px, py]: [number, number], j: number) => {
        const cnt = kind === 'incense' ? 3 : 7;
        for (let i = 0; i < n(cnt); i++) {
          const life = (kind === 'incense' ? 6 : 3.5) + 2 * H(layerId, i + j * 31, 1); const ph = wrap(t / life + H(layerId, i + j * 31, 2), 1);
          const x = px * W + (kind === 'incense' ? 18 : 40) * S * Math.sin(ph * 6 + i) + wind * S * ph * life * 0.3, y = py * Hh - ph * Hh * (kind === 'incense' ? 0.45 : 0.3);
          if (kind === 'incense') {
            const L = 60 * S; const d = `M${x},${y} q${12 * S * Math.sin(t + i)},${-L / 2} 0,${-L} t0,${-L}`;
            els.push(<path key={`${j}_${i}`} d={d} stroke={color ?? '#e8e4f0'} strokeWidth={2.2 * S * scale} fill="none" opacity={0.45 * Math.sin(Math.PI * ph) * opacity} strokeLinecap="round" />);
          } else {
            const r = (14 + 38 * ph) * S * scale;
            els.push(<circle key={`${j}_${i}`} cx={x} cy={y} r={r} fill={color ?? '#e8eef0'} opacity={0.09 * Math.sin(Math.PI * ph) * opacity} />);
          }
        }
      });
      break;
    }
    case 'beam': { // 光柱：从锚点斜照的半透明梯形 + 柱内浮尘
      const P0: [number, number][] = pos ?? [[0.5, 0.0]];
      P0.forEach(([px, py]: [number, number], j: number) => {
        const x0 = px * W, y0 = py * Hh, w0 = 70 * S * scale, w1 = 220 * S * scale, dx = (wind || 140) * S, len = Hh * 0.95;
        const breathe = 0.85 + 0.15 * Math.sin(t * 0.6 + j);
        els.push(<polygon key={`b${j}`} points={`${x0 - w0},${y0} ${x0 + w0},${y0} ${x0 + dx + w1},${y0 + len} ${x0 + dx - w1},${y0 + len}`} fill={color ?? '#fff2d0'} opacity={0.1 * breathe * opacity} />);
        for (let i = 0; i < n(26); i++) {
          const u = wrap(H(layerId, i + j * 40, 1) + 0.02 * t * (0.5 + H(layerId, i + j * 40, 2)), 1), v = H(layerId, i + j * 40, 3) * 2 - 1;
          const xx = x0 + dx * u + (w0 + (w1 - w0) * u) * v * 0.8 + 6 * S * Math.sin(t + i), yy = y0 + len * u;
          const tw = 0.4 + 0.6 * Math.abs(Math.sin(t * (1 + H(layerId, i, 4) * 2) + i));
          els.push(<circle key={`m${j}_${i}`} cx={xx} cy={yy} r={(1 + 1.6 * H(layerId, i, 5)) * S} fill="#fffaf0" opacity={0.7 * tw * opacity} />);
        }
      });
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
  zhangjia: [{kind: 'mist', layerId: 201, part: 'back', zone: [0.55, 0.8], color: '#9aa0ae'}, {kind: 'rain', layerId: 202, part: 'back', density: 0.45, wind: -60}, {kind: 'leaves', layerId: 203, part: 'front', density: 0.25, scale: 1.4, color: '#6a6250'}],
  hut: [{kind: 'beam', layerId: 211, part: 'back', pos: [[0.66, 0.2]], wind: -140}, {kind: 'dust', layerId: 212, part: 'back', density: 0.7}, {kind: 'candle', layerId: 213, part: 'front', pos: [[0.78, 0.56]], scale: 0.6, opacity: 0.8}],
  caravan: [{kind: 'clouddrift', layerId: 221, part: 'back', zone: [0.05, 0.3]}, {kind: 'gulls', layerId: 222, part: 'back', density: 0.8}, {kind: 'dust', layerId: 223, part: 'front', density: 0.35, scale: 1.4, color: '#e8d0a0'}],
  caravancamp: [{kind: 'smoke', layerId: 231, part: 'back', zone: [0.1, 0.45], color: '#5a4058'}, {kind: 'embers', layerId: 232, part: 'back', density: 0.4}, {kind: 'candle', layerId: 233, part: 'back', pos: [[0.5, 0.62]], scale: 1.1, opacity: 0.7}],
  beastplain: [{kind: 'fog', layerId: 241, part: 'back', zone: [0.4, 0.7], color: '#c8946a'}, {kind: 'dust', layerId: 242, part: 'back', density: 1.4, wind: -90, color: '#e8c090'}, {kind: 'fog', layerId: 243, part: 'front', zone: [0.85, 1.0], color: '#b88a5a', opacity: 0.6, wind: -40}],
  firenight: [{kind: 'smoke', layerId: 251, part: 'back', zone: [0.05, 0.45]}, {kind: 'embers', layerId: 252, part: 'back', density: 1.2}, {kind: 'embers', layerId: 253, part: 'front', density: 0.45, scale: 1.8, wind: 40}],
  shangcity: [{kind: 'clouddrift', layerId: 261, part: 'back', zone: [0.05, 0.3]}, {kind: 'gulls', layerId: 262, part: 'back', density: 0.6}],
  banquet: [{kind: 'goldmotes', layerId: 271, part: 'back', density: 0.5}, {kind: 'candle', layerId: 272, part: 'back', pos: [[0.27, 0.22], [0.73, 0.22], [0.5, 0.35]], scale: 0.8, opacity: 0.6}],
  auction: [{kind: 'beam', layerId: 281, part: 'back', pos: [[0.5, 0.0]], wind: 1, color: '#f0e0ff', scale: 0.8}, {kind: 'dust', layerId: 282, part: 'back', density: 0.5, color: '#e8d8ff'}],
  lordhall: [{kind: 'beam', layerId: 291, part: 'back', pos: [[0.08, 0.15], [0.2, 0.2]], wind: 220}, {kind: 'incense', layerId: 292, part: 'back', pos: [[0.38, 0.6], [0.62, 0.6]]}, {kind: 'dust', layerId: 293, part: 'front', density: 0.3, scale: 1.5}],
  farewell: [{kind: 'catkins', layerId: 301, part: 'back', density: 0.8, wind: 30}, {kind: 'leaves', layerId: 302, part: 'back', density: 0.3, color: '#c8a040'}, {kind: 'catkins', layerId: 303, part: 'front', density: 0.3, scale: 1.8, wind: 40}],
  boudoir: [{kind: 'candle', layerId: 311, part: 'back', pos: [[0.2, 0.62]], scale: 0.9}, {kind: 'dust', layerId: 312, part: 'back', density: 0.4, color: '#c8d4ff'}, {kind: 'candle', layerId: 313, part: 'front', pos: [[0.08, 0.5]], scale: 0.7, opacity: 0.6}],
  digou: [{kind: 'mist', layerId: 321, part: 'back', zone: [0.6, 0.85], color: '#d8c8c8'}, {kind: 'beam', layerId: 322, part: 'back', pos: [[0.45, 0.0], [0.58, 0.0]], wind: -30, scale: 0.7}, {kind: 'mist', layerId: 323, part: 'front', zone: [0.88, 1.0], color: '#a08890', opacity: 0.5}],
  cloud: [{kind: 'clouddrift', layerId: 331, part: 'back', zone: [0.4, 0.7]}, {kind: 'mist', layerId: 332, part: 'front', zone: [0.8, 1.0], color: '#ffffff', opacity: 0.7}],
  maze: [{kind: 'mist', layerId: 341, part: 'back', zone: [0.45, 0.75], color: '#ffd0d0'}, {kind: 'goldmotes', layerId: 342, part: 'back', density: 0.8}, {kind: 'petals', layerId: 343, part: 'front', density: 0.35, scale: 1.5}],
  bridal: [{kind: 'candle', layerId: 351, part: 'back', pos: [[0.36, 0.58], [0.64, 0.58]], scale: 0.8}, {kind: 'goldmotes', layerId: 352, part: 'back', density: 0.4, color: '#ffc080'}, {kind: 'petals', layerId: 353, part: 'front', density: 0.2, scale: 1.4, color: '#e83a40'}],
  demonmanor: [{kind: 'fog', layerId: 361, part: 'back', zone: [0.65, 0.95], color: '#3a0e18'}, {kind: 'embers', layerId: 362, part: 'back', density: 0.5, color: '#ff4a2a'}, {kind: 'embers', layerId: 363, part: 'front', density: 0.2, scale: 1.8, color: '#ff4a2a'}],
  forge: [{kind: 'embers', layerId: 371, part: 'back', density: 0.7}, {kind: 'steam', layerId: 372, part: 'back', pos: [[0.28, 0.68]], color: '#c8ffe8'}, {kind: 'candle', layerId: 373, part: 'back', pos: [[0.5, 0.6]], scale: 1.2, opacity: 0.6}],
  tribulation: [{kind: 'rain', layerId: 381, part: 'back', density: 0.7, wind: -160}, {kind: 'bolts', layerId: 382, part: 'back'}, {kind: 'rain', layerId: 383, part: 'front', density: 0.25, scale: 1.6, wind: -200}],
};

export const AtmoScene: React.FC<{scene: string; part: 'back' | 'front'; globalFrame?: number; frameOffset?: number; intensity?: number}> = ({scene, part, globalFrame, frameOffset, intensity = 1}) => (
  <>
    {(SCENE_ATMO[scene] ?? []).filter((l) => l.part === part).map(({part: _p, ...l}) => (
      <Atmo key={`${l.kind}${l.layerId}`} {...l} density={(l.density ?? 1) * intensity} globalFrame={globalFrame} frameOffset={frameOffset} />
    ))}
  </>
);
