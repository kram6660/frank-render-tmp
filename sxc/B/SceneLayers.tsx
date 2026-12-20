// SceneLayers.tsx — 商心慈篇（拷自星宿篇 v2）三层视差布景 + 天气层（人物夹在 mid 与 front 天气/fg 之间）
// 资产：public/scenes/<key>/{far.jpg,mid.png,fg.png}（2400×1350，由 scenes_<key>.tar 解出）
// cam: x/y 为画面平移（px，1080p 基准，正=镜头右移/下移），zoom 推拉；不取整（seed_rules：transform 不 toFixed）
import React from 'react';
import {AbsoluteFill, Img, staticFile, useVideoConfig} from 'remotion';
import {AtmoScene} from './Atmo';

export const PARALLAX = {far: 0.15, mid: 0.45, fg: 1.25};
export type Cam = {x?: number; y?: number; zoom?: number};

const Layer: React.FC<{src: string; k: number; cam: Cam; blur?: number; extra?: number}> = ({src, k, cam, blur = 0, extra = 1}) => {
  const {width: W, height: H} = useVideoConfig();
  const S = W / 1920;
  const z = 1 + ((cam.zoom ?? 1) - 1) * (0.4 + 0.6 * k) ; // 近层推得更多
  const base = (2400 / 1920) * extra; // 2400 宽素材铺满 1920 时的余量
  const tx = -(cam.x ?? 0) * k * S, ty = -(cam.y ?? 0) * k * S;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', left: '50%', top: '50%', width: W * base, height: H * base,
        transform: `translate(-50%, -50%) translate(${tx}px, ${ty}px) scale(${z})`, transformOrigin: '50% 50%',
        filter: blur ? `blur(${blur * S}px)` : undefined}} />
    </AbsoluteFill>
  );
};

export const SceneLayers: React.FC<{scene: string; cam?: Cam; globalFrame?: number; children?: React.ReactNode; atmo?: number}> = ({scene, cam = {}, globalFrame, children, atmo = 1}) => (
  <AbsoluteFill>
    <Layer src={`scenes/${scene}/far.jpg`} k={PARALLAX.far} cam={cam} />
    <Layer src={`scenes/${scene}/mid.png`} k={PARALLAX.mid} cam={cam} />
    <AtmoScene scene={scene} part="back" globalFrame={globalFrame} intensity={atmo} />
    {children}
    <Layer src={`scenes/${scene}/fg.png`} k={PARALLAX.fg} cam={cam} blur={6} extra={1.06} />
    <AtmoScene scene={scene} part="front" globalFrame={globalFrame} intensity={atmo} />
  </AbsoluteFill>
);
