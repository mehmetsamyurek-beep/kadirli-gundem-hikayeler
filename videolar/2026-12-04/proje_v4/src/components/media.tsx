import React from 'react';
import {asset} from '../assets';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ease, GRADE} from './fx';

type Move = {
  /** başlangıç / bitiş ölçeği */
  s0?: number;
  s1?: number;
  /** başlangıç / bitiş kaydırması (px, 1080 tasarım alanında) */
  x0?: number;
  x1?: number;
  y0?: number;
  y1?: number;
  /** dönüşüm merkezi */
  origin?: string;
  easing?: (t: number) => number;
};

const useMove = (m: Move, dur: number) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, Math.max(1, dur)], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: m.easing ?? ease.soft,
  });
  const s = (m.s0 ?? 1) + ((m.s1 ?? m.s0 ?? 1) - (m.s0 ?? 1)) * t;
  const x = (m.x0 ?? 0) + ((m.x1 ?? m.x0 ?? 0) - (m.x0 ?? 0)) * t;
  const y = (m.y0 ?? 0) + ((m.y1 ?? m.y0 ?? 0) - (m.y0 ?? 0)) * t;
  return {transform: `translate(${x}px, ${y}px) scale(${s})`, transformOrigin: m.origin ?? '50% 50%'};
};

/** Tam ekran video (cover), sinematik itme/kaydırma ile */
export const Clip: React.FC<
  Move & {
    src: string;
    /** kaynakta başlangıç (sn) */
    start?: number;
    rate?: number;
    filter?: string;
    objectPosition?: string;
  }
> = ({src, start = 0, rate = 1, filter = GRADE.base, objectPosition = '50% 50%', ...m}) => {
  const {durationInFrames, fps} = useVideoConfig();
  const st = useMove(m, durationInFrames);
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#0a0705'}}>
      <AbsoluteFill style={st}>
        <OffthreadVideo
          src={asset(src)}
          muted
          trimBefore={Math.round(start * fps)}
          playbackRate={rate}
          style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition, filter}}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Büyük fotoğraf üzerinde Ken Burns. Görsel `cover` ile yerleşir; objectPosition kadrajı seçer. */
export const Still: React.FC<
  Move & {src: string; filter?: string; objectPosition?: string; blur?: number}
> = ({src, filter = GRADE.food, objectPosition = '50% 50%', blur = 0, ...m}) => {
  const {durationInFrames} = useVideoConfig();
  const st = useMove(m, durationInFrames);
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#0a0705'}}>
      <AbsoluteFill style={st}>
        <Img
          src={asset(src)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            objectPosition,
            filter: blur ? `${filter} blur(${blur}px)` : filter,
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/**
 * "Plaka" düzeni: kaynağı dikey ekranı dolduramayan (kare/yatay) gerçek görüntüler için.
 * Arkada aynı görüntünün bulanık, koyulaştırılmış hâli; önde keskin görüntü, kenarları yumuşak maskeli.
 * Görüntü gerçek çözünürlüğünün ötesinde büyütülmez, kırpılmaz.
 */
export const Plate: React.FC<
  Move & {
    src: string;
    kind: 'video' | 'image';
    aspect: number; // genişlik / yükseklik
    top?: number; // ön plakanın üst kenarı (px)
    width?: number; // ön plaka genişliği (px)
    start?: number;
    rate?: number;
    filter?: string;
    objectPosition?: string;
    feather?: number; // alt kenar yumuşatma (%)
    featherTop?: number;
    bgBrightness?: number;
    /** önceden bulanıklaştırılmış arka plan dosyası (render hızı için; CSS blur yerine) */
    bgSrc?: string;
  }
> = ({
  src,
  kind,
  aspect,
  top = 0,
  width = 1080,
  start = 0,
  rate = 1,
  filter = GRADE.food,
  objectPosition = '50% 50%',
  feather = 22,
  featherTop = 0,
  bgBrightness = 0.42,
  bgSrc,
  ...m
}) => {
  const {durationInFrames, fps} = useVideoConfig();
  const st = useMove(m, durationInFrames);
  const h = width / aspect;
  const media = (style: React.CSSProperties) =>
    kind === 'video' ? (
      <OffthreadVideo src={asset(src)} muted trimBefore={Math.round(start * fps)} playbackRate={rate} style={style} />
    ) : (
      <Img src={asset(src)} style={style} />
    );
  const mask = `linear-gradient(180deg, rgba(0,0,0,${featherTop ? 0 : 1}) 0%, #000 ${featherTop}%, #000 ${100 - feather}%, rgba(0,0,0,0) 100%)`;
  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#0a0705'}}>
      {/* atmosfer katmanı */}
      <AbsoluteFill style={{transform: 'scale(1.25)'}}>
        {bgSrc ? (
          kind === 'video' ? (
            <OffthreadVideo src={asset(bgSrc)} muted trimBefore={Math.round(start * fps)} playbackRate={rate} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          ) : (
            <Img src={asset(bgSrc)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          )
        ) : (
          media({width: '100%', height: '100%', objectFit: 'cover', filter: `${filter} blur(46px) saturate(0.9)`})
        )}
        <AbsoluteFill style={{backgroundColor: '#0a0705', opacity: 1 - bgBrightness}} />
      </AbsoluteFill>
      {/* keskin plaka */}
      <AbsoluteFill style={st}>
        <div
          style={{
            position: 'absolute',
            left: (1080 - width) / 2,
            top,
            width,
            height: h,
            WebkitMaskImage: mask,
            maskImage: mask,
          }}
        >
          {media({width: '100%', height: '100%', objectFit: 'cover', objectPosition, filter})}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
