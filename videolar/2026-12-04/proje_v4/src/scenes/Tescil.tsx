import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, GRADE, prog} from '../components/fx';
import {Still} from '../components/media';
import {Chapter, SourceLine, SyncedLine} from '../components/type';
import {relE, relS, SceneProps} from './common';

const FOTO = 'img/sabir_sucuk_ekmek.jpg';

/** Dönen yazılı halka – özgün tipografik mühür (resmî amblem değildir) */
const Seal: React.FC<{at: number}> = ({at}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 24, ease.out);
  const rot = f * 0.35;
  const R = 92;
  const text = 'COĞRAFİ İŞARET • MAHREÇ İŞARETİ • TESCİL 1865 • ';
  return (
    <div style={{width: 240, height: 240, position: 'relative', opacity: p, transform: `scale(${0.92 + 0.08 * p})`}}>
      <svg width={240} height={240} viewBox="0 0 240 240" style={{position: 'absolute', inset: 0, transform: `rotate(${rot}deg)`}}>
        <defs>
          <path id="ring" d={`M120,120 m-${R},0 a${R},${R} 0 1,1 ${R * 2},0 a${R},${R} 0 1,1 -${R * 2},0`} />
        </defs>
        <text fill={C.offWhite} style={{fontFamily: F.sans, fontWeight: 700, fontSize: 15.5, letterSpacing: '0.18em'}}>
          <textPath href="#ring">{text}</textPath>
        </text>
      </svg>
      <svg width={240} height={240} viewBox="0 0 240 240" style={{position: 'absolute', inset: 0}}>
        <circle cx={120} cy={120} r={112} fill="none" stroke={C.amber} strokeWidth={2.5} strokeDasharray={704} strokeDashoffset={704 * (1 - p)} />
        <circle cx={120} cy={120} r={70} fill="rgba(200,16,26,0.92)" />
        <circle cx={120} cy={120} r={64} fill="none" stroke="rgba(255,255,255,0.55)" strokeWidth={1.5} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', color: C.white}}>
        <div style={{fontFamily: F.sans, fontWeight: 900, fontSize: 20, letterSpacing: '0.06em', lineHeight: 1.1, textAlign: 'center'}}>
          COĞRAFİ
          <br />
          İŞARET
        </div>
        <div style={{width: 40, height: 1.5, background: 'rgba(255,255,255,0.7)', margin: '7px 0 6px'}} />
        <div style={{fontFamily: F.sans, fontWeight: 700, fontSize: 12, letterSpacing: '0.22em'}}>KADİRLİ</div>
      </div>
    </div>
  );
};

const Row: React.FC<{label: string; value: React.ReactNode; at: number; hl?: boolean}> = ({label, value, at, hl}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, at + 14);
  const line = prog(f, at - 4, at + 18, ease.inOut);
  return (
    <div style={{position: 'relative', padding: '18px 0 16px'}}>
      <div style={{position: 'absolute', left: 0, bottom: 0, height: 1.5, width: `${line * 100}%`, background: 'rgba(246,239,228,0.32)'}} />
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', opacity: p, transform: `translateY(${(1 - p) * 14}px)`}}>
        <div style={{fontFamily: F.sans, fontWeight: 700, fontSize: 21, letterSpacing: '0.2em', color: 'rgba(246,239,228,0.75)'}}>{label}</div>
        <div style={{fontFamily: F.sans, fontWeight: hl ? 900 : 700, fontSize: hl ? 40 : 30, color: hl ? C.amber : C.white, textAlign: 'right'}}>{value}</div>
      </div>
    </div>
  );
};

export const Tescil: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const re = relE(base);
  const num = Math.round(interpolate(f, [r(53) - 2, r(53) + 20], [0, 1865], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease.out}));
  const stamp = prog(f, r(56) - 2, r(56) + 10, ease.out);
  const out = prog(f, dur - 8, dur, ease.in);
  return (
    <AbsoluteFill>
      <Still src="img/sucuk_blur.jpg" objectPosition="60% 40%" s0={1.3} s1={1.38} origin="50% 50%" filter={GRADE.food} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,22,48,0.72) 0%, rgba(10,6,4,0.82) 100%)'}} />
      <Chapter n="02" title="TESCİL" at={4} out={dur - 8} />
      <div style={{position: 'absolute', left: SAFE.left, top: 440, width: 1080 - SAFE.left - SAFE.right, opacity: 1 - out}}>
        <Seal at={0} />
        <div style={{height: 34}} />
        <SyncedLine size={78} words={[{t: 'Kadirli', at: r(48)}]} />
        <SyncedLine size={78} color={C.amber} words={[{t: 'Sucuk', at: r(49)}, {t: 'Ekmek', at: r(50)}]} />
        <div style={{height: 26}} />
        <Row label="TÜR" value="Mahreç işareti" at={re(50)} />
        <Row label="TESCİL TARİHİ" value="9 Haziran 2026" at={r(51)} hl />
        <Row label="TESCİL NO" value={<span style={{fontVariantNumeric: 'tabular-nums'}}>{num}</span>} at={r(53) - 2} />
        <Row label="BAŞVURU" value="Kadirli Kaymakamlığı" at={r(54)} />
        <Row label="KURUM" value="TÜRKPATENT" at={r(55)} />
        <div style={{height: 34}} />
        <div
          style={{
            display: 'inline-block',
            border: `3px solid ${C.red}`,
            padding: '12px 22px',
            fontFamily: F.sans,
            fontWeight: 900,
            fontSize: 30,
            letterSpacing: '0.14em',
            color: C.white,
            background: 'rgba(200,16,26,0.22)',
            opacity: stamp,
            transform: `scale(${1.18 - 0.18 * stamp}) rotate(${-2 * stamp}deg)`,
            transformOrigin: 'left center',
          }}
        >
          COĞRAFİ İŞARETLE TESCİLLENDİ
        </div>
      </div>
      <SourceLine text="Kaynak: TÜRKPATENT Coğrafi İşaretler Portalı" at={10} />
    </AbsoluteFill>
  );
};
