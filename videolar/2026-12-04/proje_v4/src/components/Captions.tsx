import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {WORDS, we, ws} from '../timing';
import {ease, prog} from './fx';

/**
 * Dinamik altyazı grupları. [ilk kelime, son kelime] indeksleri (timing.json).
 * hl: sarı vurgulu kelimeler. Büyük kinetik tipografinin seslendirmeyi zaten yazdığı
 * bölümlerde (başlık, tablacılar, coğrafi işaret, yemekler, öneri, alıntı, final) altyazı
 * gösterilmez; tam metin SRT dosyasındadır.
 */
export const CHUNKS: {a: number; b: number; hl?: number[]; dissolve?: number}[] = [
  {a: 0, b: 1},
  {a: 2, b: 5, hl: [4, 5]},
  {a: 16, b: 19, hl: [18, 19]},
  {a: 20, b: 22, hl: [21]},
  {a: 23, b: 25},
  {a: 26, b: 29, hl: [27, 28, 29]},
  {a: 30, b: 32},
  {a: 33, b: 36, hl: [35]},
  {a: 74, b: 77},
  {a: 78, b: 81, hl: [78, 79]},
  {a: 82, b: 84, hl: [84], dissolve: 84},
];

const SIZE = 52;

const Word: React.FC<{i: number; hl: boolean; dissolve: boolean; f: number}> = ({i, hl, dissolve, f}) => {
  const s = ws(i) - 3;
  const p = prog(f, s, s + 7, ease.out);
  const text = WORDS[i].w;
  const color = hl ? C.amber : C.white;
  const common: React.CSSProperties = {
    display: 'inline-block',
    transform: `translateY(${(1 - p) * 18}px)`,
    opacity: p,
    color,
  };
  if (!dissolve) return <span style={common}>{text}</span>;
  // "unutuluyor." – harfler tek tek silinerek kaybolur (unutulma metaforu)
  const startFade = we(i) + 6;
  return (
    <span style={common}>
      {text.split('').map((ch, k) => {
        const o = 1 - prog(f, startFade + k * 2.2, startFade + k * 2.2 + 10, ease.soft);
        const b = (1 - o) * 6;
        return (
          <span key={k} style={{opacity: o, filter: b > 0.2 ? `blur(${b}px)` : undefined}}>
            {ch}
          </span>
        );
      })}
    </span>
  );
};

export const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const idx = CHUNKS.findIndex((c, k) => {
    const start = ws(c.a) - 4;
    const next = CHUNKS[k + 1];
    const end = Math.min(we(c.b) + 16, next ? ws(next.a) - 4 : Infinity);
    return f >= start && f < end;
  });
  if (idx < 0) return null;
  const c = CHUNKS[idx];
  const next = CHUNKS[idx + 1];
  const end = Math.min(we(c.b) + 16, next ? ws(next.a) - 4 : Infinity);
  const gap = next ? ws(next.a) - 4 - (we(c.b) + 16) : 99;
  // grup sonunda yumuşak çıkış (bir sonraki gruba doğrudan geçişte çıkış yok)
  const outO = gap > 0 ? interpolate(f, [end - 6, end], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  const words = [];
  for (let i = c.a; i <= c.b; i++) words.push(i);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          width: 1080 - SAFE.left - SAFE.right,
          top: 1318,
          height: 150,
          display: 'flex',
          alignItems: 'flex-end',
          justifyContent: 'center',
          opacity: outO,
        }}
      >
        <div
          style={{
            fontFamily: F.sans,
            fontWeight: 800,
            fontSize: SIZE,
            lineHeight: 1.14,
            letterSpacing: '-0.005em',
            textAlign: 'center',
            textShadow: '0 2px 4px rgba(0,0,0,0.35), 0 6px 26px rgba(0,0,0,0.55)',
            maxWidth: 1080 - SAFE.left - SAFE.right,
          }}
        >
          {words.map((i, k) => (
            <React.Fragment key={i}>
              <Word i={i} hl={!!c.hl?.includes(i)} dissolve={c.dissolve === i} f={f} />
              {k < words.length - 1 ? ' ' : null}
            </React.Fragment>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
