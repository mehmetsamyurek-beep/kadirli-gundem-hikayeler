import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, GRADE, prog} from '../components/fx';
import {Clip} from '../components/media';
import {Kicker, SourceLine, SyncedLine, TemsiliBadge} from '../components/type';
import {relS, SceneProps} from './common';

/* ───────────── Dönüş: "Ama her lezzet bu kadar şanslı değil." ───────────── */
export const Donus: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const fadeIn = interpolate(f, [0, 10], [1, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Clip src="video/t_defter.mp4" start={0.1} rate={0.85} s0={1.12} s1={1.2} origin="40% 30%" filter={`${GRADE.doc} brightness(0.6)`} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 90% 60% at 50% 55%, rgba(10,6,4,0.55) 0%, rgba(10,6,4,0.85) 100%)'}} />
      <TemsiliBadge at={4} />
      <div style={{position: 'absolute', left: SAFE.left, width: 1080 - SAFE.left - SAFE.right, top: 760}}>
        <SyncedLine size={84} family={F.serif} italic weight={500} color={C.offWhite} tracking="0" words={[{t: 'Ama', at: r(57)}, {t: 'her', at: r(58)}, {t: 'lezzet', at: r(59)}]} />
        <div style={{height: 6}} />
        <SyncedLine size={84} family={F.serif} italic weight={500} color={C.offWhite} tracking="0" words={[{t: 'bu', at: r(60)}, {t: 'kadar', at: r(61)}]} />
        <div style={{height: 6}} />
        <SyncedLine size={96} family={F.serif} italic weight={700} color={C.amber} tracking="0" words={[{t: 'şanslı', at: r(62)}, {t: 'değil.', at: r(63)}]} />
      </div>
      <AbsoluteFill style={{background: '#0a0705', opacity: fadeIn}} />
    </AbsoluteFill>
  );
};

/* ───────────── Yemek kartı (dövme pilavı, akıt, doğrambaç) ───────────── */
const Dish: React.FC<
  SceneProps & {
    n: string;
    tag: string;
    tagAt: number;
    name: string;
    nameAt: number;
    note: string;
    clip: React.ReactNode;
    wipe?: boolean;
  }
> = ({dur, n, tag, tagAt, name, nameAt, note, clip, wipe = true}) => {
  const f = useCurrentFrame();
  // Kırmızı çizgiyle maske geçişi (soldan sağa)
  const w = wipe ? prog(f, 0, 9, ease.inOut) : 1;
  const out = prog(f, dur - 6, dur, ease.in);
  return (
    <AbsoluteFill style={{clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`}}>
      {clip}
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,6,4,0.35) 0%, rgba(10,6,4,0) 22%, rgba(10,6,4,0) 36%, rgba(10,6,4,0.72) 54%, rgba(10,6,4,0.93) 74%)'}} />
      {w < 1 ? <div style={{position: 'absolute', top: 0, bottom: 0, left: `${w * 100}%`, width: 10, marginLeft: -10, background: C.red}} /> : null}
      <TemsiliBadge at={2} />
      <div style={{position: 'absolute', left: SAFE.left, top: 1090, width: 1080 - SAFE.left - SAFE.right, opacity: 1 - out * 0.0}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
          <span style={{fontFamily: F.serif, fontStyle: 'italic', fontWeight: 700, fontSize: 34, color: C.amber, opacity: prog(f, tagAt - 4, tagAt + 8)}}>{n}</span>
          <Kicker at={tagAt} text={tag} size={24} />
        </div>
        <div style={{height: 10}} />
        <SyncedLine size={name.length > 10 ? 96 : 112} words={[{t: name, at: nameAt}]} tracking="0" />
        <div
          style={{
            marginTop: 8,
            fontFamily: F.serif,
            fontStyle: 'italic',
            fontWeight: 500,
            fontSize: 36,
            color: C.offWhite,
            opacity: prog(f, nameAt + 6, nameAt + 18),
            transform: `translateY(${(1 - prog(f, nameAt + 6, nameAt + 18)) * 12}px)`,
          }}
        >
          {note}
        </div>
      </div>
      <SourceLine text="Kaynak: Üzülmez & Onur (2021), Türk Turizm Araştırmaları Dergisi" at={0} />
    </AbsoluteFill>
  );
};

export const Dovme: React.FC<SceneProps> = (p) => {
  const r = relS(p.base);
  return (
    <Dish
      {...p}
      n="01"
      tag="DÜĞÜN SOFRALARI"
      tagAt={r(64)}
      name="DÖVME PİLAVI"
      nameAt={r(66)}
      note="Düğünlerde, Ramazan’ın ilk iftarında"
      clip={<Clip src="video/t_dovme.mp4" start={2.0} rate={0.9} s0={1.04} s1={1.1} origin="50% 60%" filter={GRADE.food} />}
    />
  );
};

export const Akit: React.FC<SceneProps> = (p) => {
  const r = relS(p.base);
  return (
    <Dish
      {...p}
      n="02"
      tag="LOHUSA İÇİN"
      tagAt={r(68)}
      name="AKIT"
      nameAt={r(70)}
      note="Doğumun ardından, lohusaya yapılır"
      clip={<Clip src="video/t_lohusa.mp4" start={0.8} rate={0.9} s0={1.06} s1={1.12} origin="55% 55%" filter={GRADE.cool2warm} />}
    />
  );
};

export const Dogrambac: React.FC<SceneProps> = (p) => {
  const r = relS(p.base);
  return (
    <Dish
      {...p}
      n="03"
      tag="YAYLA GÖÇÜ"
      tagAt={r(71)}
      name="DOĞRAMBAÇ"
      nameAt={r(73)}
      note="Yaylaya göç ederken hazırlanır"
      clip={<Clip src="video/t_yayla.mp4" start={0.0} rate={0.85} s0={1.08} s1={1.16} origin="40% 75%" filter={GRADE.bright} />}
    />
  );
};
