import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';

export const ease = {
  out: Easing.bezier(0.16, 1, 0.3, 1), // expo-out benzeri
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  soft: Easing.bezier(0.33, 0, 0.2, 1),
  in: Easing.bezier(0.7, 0, 0.84, 0),
};

/** 0→1 ilerleme, [a,b] kare aralığında, verilen eğriyle */
export const prog = (f: number, a: number, b: number, e = ease.out) =>
  interpolate(f, [a, b], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

/** Hafif film greni: her karede deterministik kaydırılan gürültü dokusu */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.075}) => {
  const f = useCurrentFrame();
  const x = Math.floor(random(`gx${f}`) * 512);
  const y = Math.floor(random(`gy${f}`) * 512);
  return (
    <AbsoluteFill style={{overflow: 'hidden', mixBlendMode: 'overlay', opacity, pointerEvents: 'none'}}>
      <Img
        src={staticFile('img/grain.png')}
        style={{position: 'absolute', left: -x, top: -y, width: 1024 * 2, height: 1024 * 2, imageRendering: 'auto'}}
      />
    </AbsoluteFill>
  );
};

/** Sinematik vinyet + sıcak kehribar ton (renk düzenlemesinin son katmanı) */
export const Finish: React.FC<{warmth?: number; vignette?: number}> = ({warmth = 0.1, vignette = 0.55}) => (
  <>
    <AbsoluteFill
      style={{
        background: 'linear-gradient(180deg, rgba(255,170,90,1) 0%, rgba(255,140,60,1) 100%)',
        mixBlendMode: 'soft-light',
        opacity: warmth,
        pointerEvents: 'none',
      }}
    />
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 85% 65% at 50% 45%, rgba(0,0,0,0) 55%, rgba(8,5,3,${vignette}) 100%)`,
        pointerEvents: 'none',
      }}
    />
  </>
);

/** Görüntü katmanlarına uygulanan ortak renk düzenlemesi (CSS filtresi) */
export const GRADE = {
  base: 'contrast(1.06) saturate(0.94) sepia(0.06) brightness(0.98)',
  food: 'contrast(1.05) saturate(1.0) sepia(0.04) brightness(1.0)',
  doc: 'contrast(1.04) saturate(0.82) sepia(0.12) brightness(0.92)',
  cool2warm: 'contrast(1.05) saturate(0.85) sepia(0.18) brightness(0.95)',
  bright: 'contrast(1.12) saturate(0.85) sepia(0.12) brightness(0.82)',
};

/** Alttan/üstten koyulaşan okuma degrade'si */
export const Shade: React.FC<{top?: number; bottom?: number; bottomStart?: number}> = ({
  top = 0.45,
  bottom = 0.85,
  bottomStart = 52,
}) => (
  <AbsoluteFill
    style={{
      background: `linear-gradient(180deg, rgba(10,6,4,${top}) 0%, rgba(10,6,4,0) 22%, rgba(10,6,4,0) ${bottomStart}%, rgba(10,6,4,${bottom}) 100%)`,
      pointerEvents: 'none',
    }}
  />
);

/** Yumuşak ışık sızması geçişi (kısa, abartısız) */
export const LightLeak: React.FC<{at: number; length?: number; strength?: number}> = ({at, length = 14, strength = 0.55}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [at - length / 2, at, at + length / 2], [0, strength, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  if (o <= 0) return null;
  const x = interpolate(f, [at - length / 2, at + length / 2], [20, 80]);
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 70% 50% at ${x}% 40%, rgba(255,190,110,1) 0%, rgba(255,120,40,0.6) 40%, rgba(0,0,0,0) 75%)`,
        mixBlendMode: 'screen',
        opacity: o,
        pointerEvents: 'none',
      }}
    />
  );
};

/** Sahne başında/sonunda karartma */
export const Dip: React.FC<{inF?: number; outF?: number; dur: number; color?: string}> = ({inF = 0, outF = 0, dur, color = '#0a0705'}) => {
  const f = useCurrentFrame();
  const a = inF > 0 ? interpolate(f, [0, inF], [1, 0], {extrapolateRight: 'clamp'}) : 0;
  const b = outF > 0 ? interpolate(f, [dur - outF, dur], [0, 1], {extrapolateLeft: 'clamp'}) : 0;
  const o = Math.max(a, b);
  if (o <= 0) return null;
  return <AbsoluteFill style={{background: color, opacity: o}} />;
};
