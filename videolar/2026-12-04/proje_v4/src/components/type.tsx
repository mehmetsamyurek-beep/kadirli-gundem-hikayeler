import React from 'react';
import {Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, prog} from './fx';

/** Maskeli belirme: satır, görünmez bir pencerenin içinden kayarak gelir */
export const Reveal: React.FC<{
  at: number;
  dur?: number;
  dir?: 'up' | 'down' | 'left' | 'right';
  out?: number; // çıkış karesi (opsiyonel)
  outDur?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
  blur?: boolean;
}> = ({at, dur = 16, dir = 'up', out, outDur = 10, children, style, blur = true}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + dur, ease.out);
  const q = out !== undefined ? prog(f, out, out + outDur, ease.in) : 0;
  const d = 105 * (1 - p);
  const tr =
    dir === 'up' ? `translateY(${d}%)` : dir === 'down' ? `translateY(${-d}%)` : dir === 'left' ? `translateX(${d}%)` : `translateX(${-d}%)`;
  // Hareket bulanıklığı benzeri: hızlı ilk karelerde hafif dikey bulanıklık
  const mb = blur ? Math.max(0, (1 - p) * 6) : 0;
  return (
    <div style={{overflow: 'hidden', display: 'block', paddingBottom: '0.06em', ...style}}>
      <div style={{transform: tr, opacity: (p > 0 ? 1 : 0) * (1 - q), filter: mb > 0.3 ? `blur(${mb}px)` : undefined}}>{children}</div>
    </div>
  );
};

/** Küçük, harf aralıklı üst etiket; kırmızı çizgiyle çizilerek gelir */
export const Kicker: React.FC<{at: number; text: string; color?: string; bar?: string; size?: number; out?: number}> = ({
  at,
  text,
  color = C.offWhite,
  bar = C.red,
  size = 22,
  out,
}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 14);
  const t = prog(f, at + 4, at + 20);
  const q = out !== undefined ? prog(f, out, out + 10, ease.in) : 0;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 14, opacity: 1 - q}}>
      <div style={{width: 46 * p, height: 4, background: bar, borderRadius: 2}} />
      <div
        style={{
          fontFamily: F.sans,
          fontWeight: 700,
          fontSize: size,
          letterSpacing: '0.24em',
          color,
          opacity: t,
          transform: `translateX(${(1 - t) * -12}px)`,
          whiteSpace: 'nowrap',
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** "TEMSİLİ GÖRÜNTÜ" rozeti – yapay zekâ ile üretilmiş temsili sahnelerde görünür */
export const TemsiliBadge: React.FC<{at?: number; label?: string}> = ({at = 0, label = 'TEMSİLİ GÖRÜNTÜ'}) => {
  const f = useCurrentFrame();
  const o = prog(f, at, at + 10);
  return (
    <div
      style={{
        position: 'absolute',
        top: SAFE.top + 74,
        right: 40,
        padding: '8px 14px 8px 12px',
        borderRadius: 6,
        background: 'rgba(10,8,6,0.55)',
        border: '1px solid rgba(246,239,228,0.35)',
        color: C.offWhite,
        fontFamily: F.sans,
        fontWeight: 700,
        fontSize: 17,
        letterSpacing: '0.16em',
        opacity: o,
        display: 'flex',
        alignItems: 'center',
        gap: 9,
      }}
    >
      <div style={{width: 8, height: 8, borderRadius: 4, background: C.amber}} />
      {label}
    </div>
  );
};

/** Gerçek görüntü etiketi (kaynak gösterimi) */
export const SourceTag: React.FC<{text: string; at?: number}> = ({text, at = 0}) => {
  const f = useCurrentFrame();
  const o = prog(f, at, at + 10);
  return (
    <div
      style={{
        position: 'absolute',
        top: SAFE.top + 74,
        right: 40,
        padding: '8px 14px',
        borderRadius: 6,
        background: 'rgba(10,8,6,0.5)',
        color: 'rgba(246,239,228,0.92)',
        fontFamily: F.sans,
        fontWeight: 600,
        fontSize: 16,
        letterSpacing: '0.14em',
        opacity: o,
      }}
    >
      {text}
    </div>
  );
};

/** Alt bilgi satırı (kaynak) */
export const SourceLine: React.FC<{text: string; at?: number; y?: number}> = ({text, at = 0, y = SAFE.bottom - 30}) => {
  const f = useCurrentFrame();
  const o = prog(f, at, at + 12) * 0.85;
  return (
    <div
      style={{
        position: 'absolute',
        left: SAFE.left,
        top: y,
        fontFamily: F.sans,
        fontWeight: 600,
        fontSize: 17,
        letterSpacing: '0.08em',
        color: C.offWhite,
        opacity: o,
      }}
    >
      {text}
    </div>
  );
};

/** Bölüm etiketi: "01 — SACIN BAŞINDA" */
export const Chapter: React.FC<{n: string; title: string; at?: number; out?: number}> = ({n, title, at = 0, out}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 18);
  const q = out !== undefined ? prog(f, out, out + 10, ease.in) : 0;
  return (
    <div
      style={{
        position: 'absolute',
        left: SAFE.left,
        top: SAFE.top + 10,
        display: 'flex',
        alignItems: 'baseline',
        gap: 14,
        opacity: p * (1 - q),
        transform: `translateY(${(1 - p) * 10}px)`,
      }}
    >
      <span style={{fontFamily: F.serif, fontStyle: 'italic', fontWeight: 500, fontSize: 30, color: C.amber}}>{n}</span>
      <span style={{width: 34 * p, height: 2, background: 'rgba(246,239,228,0.7)', display: 'inline-block', transform: 'translateY(-7px)'}} />
      <span style={{fontFamily: F.sans, fontWeight: 700, fontSize: 19, letterSpacing: '0.26em', color: C.offWhite}}>{title}</span>
    </div>
  );
};

/** Kadirli Gündem köşe işareti (orijinal beyaz logo) */
export const LogoBug: React.FC<{opacity?: number}> = ({opacity = 0.9}) => (
  <Img
    src={staticFile('img/logo_beyaz.png')}
    style={{position: 'absolute', right: 30, top: SAFE.top - 6, width: 170, opacity}}
  />
);

/** Kelime kelime kinetik başlık: her kelimenin kendi zamanı vardır (seslendirmeyle eşzamanlı) */
export const SyncedLine: React.FC<{
  words: {t: string; at: number; color?: string}[];
  size: number;
  weight?: number;
  family?: string;
  italic?: boolean;
  color?: string;
  lineHeight?: number;
  align?: 'left' | 'center';
  tracking?: string;
  shadow?: boolean;
  dir?: 'up' | 'down';
}> = ({words, size, weight = 900, family = F.sans, italic = false, color = C.white, lineHeight = 1.02, align = 'left', tracking = '-0.01em', shadow = true, dir = 'up'}) => {
  const f = useCurrentFrame();
  return (
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: size * 0.26}}>
      {words.map((w, i) => {
        const p = prog(f, w.at, w.at + 14, ease.out);
        return (
          <div key={i} style={{overflow: 'hidden', paddingBottom: size * 0.08, marginBottom: -size * 0.04}}>
            <div
              style={{
                fontFamily: family,
                fontStyle: italic ? 'italic' : 'normal',
                fontWeight: weight,
                fontSize: size,
                lineHeight,
                letterSpacing: tracking,
                color: w.color ?? color,
                transform: `translateY(${(dir === 'up' ? 1 : -1) * (1 - p) * 108}%)`,
                opacity: p > 0 ? 1 : 0,
                textShadow: shadow ? '0 4px 30px rgba(0,0,0,0.45)' : undefined,
                whiteSpace: 'nowrap',
              }}
            >
              {w.t}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const fadeOut = (f: number, at: number, d = 10) => 1 - interpolate(f, [at, at + d], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
