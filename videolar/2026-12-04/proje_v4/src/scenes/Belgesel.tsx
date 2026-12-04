import React from 'react';
import {AbsoluteFill, interpolate, Sequence, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, GRADE, prog, Shade} from '../components/fx';
import {Clip, Plate} from '../components/media';
import {Chapter, Kicker, SourceTag, SyncedLine, TemsiliBadge} from '../components/type';
import {relS, SceneProps} from './common';

const XFade: React.FC<{lead: number; children: React.ReactNode}> = ({lead, children}) => {
  const f = useCurrentFrame();
  const o = lead > 0 ? interpolate(f, [0, lead], [0, 1], {extrapolateRight: 'clamp', easing: ease.inOut}) : 1;
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

/* ───────────── Kuşaktan kuşağa eller ───────────── */
export const Eller: React.FC<SceneProps> = ({base, dur, lead}) => {
  const f = useCurrentFrame();
  const q = prog(f, lead + 6, lead + 28, ease.out);
  return (
    <XFade lead={lead}>
      <Clip src="video/t_eller.mp4" start={0.4} rate={0.88} s0={1.02} s1={1.1} origin="50% 60%" filter={GRADE.doc} />
      <Shade top={0.7} bottom={0.8} bottomStart={55} />
      <Chapter n="03" title="UNUTULANLAR" at={lead} out={dur - 10} />
      <TemsiliBadge at={lead} />
      <div
        style={{
          position: 'absolute',
          left: SAFE.left,
          width: 1080 - SAFE.left - SAFE.right,
          top: SAFE.top + 90,
          fontFamily: F.serif,
          fontStyle: 'italic',
          fontWeight: 500,
          fontSize: 54,
          lineHeight: 1.18,
          color: C.offWhite,
          opacity: q * (1 - prog(f, dur - 10, dur, ease.in)),
          transform: `translateY(${(1 - q) * 16}px)`,
          textShadow: '0 4px 24px rgba(0,0,0,0.5)',
        }}
      >
        Bu lezzetler gelecek nesillere <span style={{color: C.amber}}>aktarılabilecek mi?</span>
      </div>
    </XFade>
  );
};

const Check: React.FC<{at: number; text: string}> = ({at, text}) => {
  const f = useCurrentFrame();
  const box = prog(f, at - 4, at + 8);
  const tick = prog(f, at + 2, at + 14, ease.inOut);
  const t = prog(f, at, at + 14);
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 22, marginTop: 22}}>
      <svg width={58} height={58} viewBox="0 0 58 58" style={{flex: 'none', opacity: box, transform: `scale(${0.8 + 0.2 * box})`}}>
        <rect x={2} y={2} width={54} height={54} rx={12} fill={C.red} />
        <path d="M15 30 L25 40 L44 19" fill="none" stroke="#fff" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={46} strokeDashoffset={46 * (1 - tick)} />
      </svg>
      <div style={{fontFamily: F.sans, fontWeight: 800, fontSize: 46, lineHeight: 1.1, color: C.white, opacity: t, transform: `translateX(${(1 - t) * 24}px)`, textShadow: '0 3px 20px rgba(0,0,0,0.55)'}}>
        {text}
      </div>
    </div>
  );
};

const FestCaption: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <div style={{position: 'absolute', left: SAFE.left, top: 1410, width: 1080 - SAFE.left - SAFE.right, fontFamily: F.sans, fontWeight: 600, fontSize: 21, lineHeight: 1.35, letterSpacing: '0.04em', color: 'rgba(246,239,228,0.9)', opacity: prog(f, 10, 22)}}>
      Kadirli Ahmet Topaloğlu Turizm MTAL
      <br />
      Gastronomi Festivali · Kasım 2026
    </div>
  );
};

/* ───────────── Araştırmacıların önerisi ───────────── */
export const Oneri: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const cut = r(91) - 6; // "aşçılık" – gerçek okul festivali fotoğrafına geçiş
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={cut + 8}>
        <Clip src="video/t_defter.mp4" start={2.0} rate={0.8} s0={1.04} s1={1.12} origin="45% 45%" filter={GRADE.doc} />
        <AbsoluteFill style={{background: 'rgba(10,6,4,0.35)'}} />
      </Sequence>
      <Sequence from={cut} durationInFrames={dur - cut}>
        <XFade lead={8}>
          <Plate src="img/sabir_festival.jpg" bgSrc="img/festival_bg.jpg" kind="image" aspect={1289 / 715} top={820} width={1080} s0={1.0} s1={1.06} origin="38% 60%" feather={12} featherTop={12} filter={GRADE.base} bgBrightness={0.35} objectPosition="40% 50%" />
          <FestCaption />
        </XFade>
      </Sequence>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,6,4,0.85) 0%, rgba(10,6,4,0.55) 30%, rgba(10,6,4,0) 46%)'}} />
      <Sequence durationInFrames={cut + 4}>
        <TemsiliBadge at={0} />
      </Sequence>
      <div style={{position: 'absolute', left: SAFE.left, top: SAFE.top + 70, width: 1080 - SAFE.left - SAFE.right}}>
        <Kicker at={r(85) - 2} text="ARAŞTIRMACILARIN ÖNERİSİ" size={24} />
        <div style={{height: 12}} />
        <Check at={r(88)} text="Tarifler yazıya geçirilsin" />
        <Check at={r(91)} text="Aşçılık okullarında öğretilsin" />
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── "Bir kültür, tarifleriyle yaşar." ───────────── */
export const Kultur: React.FC<SceneProps> = ({base, dur, lead}) => {
  const r = relS(base);
  return (
    <XFade lead={lead}>
      <Clip src="video/t_lohusa.mp4" start={3.0} rate={0.75} s0={1.18} s1={1.26} origin="60% 45%" filter={`${GRADE.cool2warm} brightness(0.62)`} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 55% at 50% 50%, rgba(10,6,4,0.35) 0%, rgba(10,6,4,0.8) 100%)'}} />
      <TemsiliBadge at={lead} />
      <div style={{position: 'absolute', left: SAFE.left, width: 1080 - SAFE.left - SAFE.right, top: 700}}>
        <SyncedLine size={104} family={F.serif} italic weight={500} color={C.offWhite} tracking="0" words={[{t: 'Bir', at: r(95)}, {t: 'kültür,', at: r(96)}]} />
        <div style={{height: 10}} />
        <SyncedLine size={104} family={F.serif} italic weight={700} color={C.amber} tracking="0" words={[{t: 'tarifleriyle', at: r(97)}]} />
        <SyncedLine size={104} family={F.serif} italic weight={700} color={C.amber} tracking="0" words={[{t: 'yaşar.', at: r(98)}]} />
      </div>
    </XFade>
  );
};
