import React from 'react';
import {asset} from '../assets';
import {AbsoluteFill, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, GRADE, prog} from '../components/fx';
import {Kicker, SyncedLine} from '../components/type';
import {relE, relS, SceneProps} from './common';

type TileSpec = {kind: 'video' | 'image'; src: string; start?: number; rate?: number; pos?: string; filter?: string};

const Tile: React.FC<TileSpec & {x: number; y: number; w: number; h: number; at: number}> = ({kind, src, start = 0, rate = 1, pos = '50% 50%', filter = GRADE.food, x, y, w, h, at}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = prog(f, at, at + 22, ease.out);
  const style: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, filter};
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', borderRadius: 14, opacity: p, transform: `scale(${1.06 - 0.06 * p})`}}>
      {kind === 'video' ? (
        <OffthreadVideo src={asset(src)} muted trimBefore={Math.round(start * fps)} playbackRate={rate} style={style} />
      ) : (
        <Img src={asset(src)} style={style} />
      )}
    </div>
  );
};

/* ───────────── Final: lezzet mozaiği, soru, logo ───────────── */
export const Final: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const re = relE(base);
  const G = 10;
  const cw = (1080 - G) / 2;
  const th = 640;
  // paralaks: sütunlar zıt yönlerde süzülür
  const up = interpolate(f, [0, dur], [0, -170]);
  const down = interpolate(f, [0, dur], [-300, -130]);
  const colA: TileSpec[] = [
    {kind: 'image', src: 'img/sabir_sucuk_tile.jpg', pos: '35% 55%'},
    {kind: 'video', src: 'video/t_dovme.mp4', start: 2.5, rate: 0.8},
    {kind: 'video', src: 'video/t_eller.mp4', start: 2.0, rate: 0.8, filter: GRADE.doc},
    {kind: 'video', src: 'video/sac_kullanici.mp4', start: 0.5, rate: 0.8},
  ];
  const colB: TileSpec[] = [
    {kind: 'video', src: 'video/sac_kullanici.mp4', start: 3.5, rate: 0.8, pos: '50% 70%'},
    {kind: 'video', src: 'video/t_lohusa.mp4', start: 1.5, rate: 0.8, filter: GRADE.cool2warm},
    {kind: 'video', src: 'video/t_yayla.mp4', start: 0.2, rate: 0.8, filter: GRADE.bright},
    {kind: 'image', src: 'img/sabir_sucuk_tile.jpg', pos: '80% 30%'},
  ];
  const logoAt = re(109) - 2;
  const logo = prog(f, logoAt, logoAt + 20, ease.out);
  const sweep = interpolate(f, [logoAt + 10, logoAt + 34], [-30, 130], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const handle = prog(f, logoAt + 12, logoAt + 26);
  const share = prog(f, re(109) - 4, re(109) + 10);
  return (
    <AbsoluteFill style={{backgroundColor: C.ink}}>
      <AbsoluteFill style={{transform: `translateY(${up}px)`}}>
        {colA.map((t, k) => (
          <Tile key={'a' + k} {...t} x={0} y={k * (th + G)} w={cw} h={th} at={k * 4} />
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{transform: `translateY(${down}px)`}}>
        {colB.map((t, k) => (
          <Tile key={'b' + k} {...t} x={cw + G} y={k * (th + G)} w={cw} h={th} at={2 + k * 4} />
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,6,4,0.62) 0%, rgba(10,6,4,0.74) 40%, rgba(10,6,4,0.8) 62%, rgba(10,6,4,0.9) 100%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 40% at 50% 38%, rgba(0,22,48,0.35) 0%, rgba(0,0,0,0) 100%)'}} />

      <div style={{position: 'absolute', left: SAFE.left, width: 1080 - SAFE.left - SAFE.right, top: 340}}>
        <Kicker at={4} text="SİZE SORUYORUZ" size={24} />
        <div style={{height: 22}} />
        <SyncedLine size={80} words={[{t: 'Sizin', at: r(100)}, {t: 'sofranızda', at: r(101)}]} />
        <SyncedLine
          size={80}
          color={C.amber}
          words={[
            {t: 'hangi', at: r(102)},
            {t: 'Kadirli', at: r(103)},
          ]}
        />
        <SyncedLine size={80} color={C.amber} words={[{t: 'lezzeti', at: r(104)}]} />
        <SyncedLine size={80} words={[{t: 'hâlâ', at: r(105)}, {t: 'yaşıyor?', at: r(106)}]} />
        <div style={{height: 30}} />
        <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
          <svg width={50} height={50} viewBox="0 0 50 50" style={{opacity: prog(f, r(107) - 4, r(107) + 8)}}>
            <path d="M8 10 h34 a4 4 0 0 1 4 4 v18 a4 4 0 0 1 -4 4 h-20 l-10 8 v-8 h-4 a4 4 0 0 1 -4 -4 v-18 a4 4 0 0 1 4 -4z" fill="none" stroke={C.amber} strokeWidth={3.5} strokeLinejoin="round" strokeDasharray={150} strokeDashoffset={150 * (1 - prog(f, r(107) - 2, r(107) + 16, ease.inOut))} />
          </svg>
          <SyncedLine size={48} family={F.serif} italic weight={500} color={C.offWhite} tracking="0" words={[{t: 'Yorumlarda', at: r(107)}, {t: 'bizimle', at: r(108)}, {t: 'paylaşın.', at: r(109)}]} />
        </div>
        <div style={{marginTop: 18, fontFamily: F.sans, fontWeight: 600, fontSize: 27, color: 'rgba(246,239,228,0.85)', opacity: share, transform: `translateY(${(1 - share) * 10}px)`, display: 'flex', alignItems: 'center', gap: 14}}>
          <svg width={30} height={30} viewBox="0 0 30 30">
            <path d="M3 14 L27 4 L20 27 L14 17 Z M14 17 L27 4" fill="none" stroke="rgba(246,239,228,0.85)" strokeWidth={2.4} strokeLinejoin="round" />
          </svg>
          Bu tatları hatırlayan birine gönderin.
        </div>
      </div>

      {/* Orijinal Kadirli Gündem logosu */}
      <div style={{position: 'absolute', left: (1080 - 640) / 2, top: 1060, width: 640, height: 213, opacity: logo, transform: `translateY(${(1 - logo) * 24}px) scale(${0.96 + 0.04 * logo})`}}>
        <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - logo) * 100}% 0 0)`}}>
          <Img src={staticFile('img/logo_renkli.png')} style={{width: '100%', height: '100%', objectFit: 'contain'}} />
        </div>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            WebkitMaskImage: `url(${staticFile('img/logo_renkli.png')})`,
            WebkitMaskSize: 'contain',
            WebkitMaskRepeat: 'no-repeat',
            background: `linear-gradient(100deg, rgba(255,255,255,0) ${sweep - 12}%, rgba(255,255,255,0.55) ${sweep}%, rgba(255,255,255,0) ${sweep + 12}%)`,
            mixBlendMode: 'screen',
          }}
        />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1300, textAlign: 'center', fontFamily: F.sans, fontWeight: 800, fontSize: 42, letterSpacing: '0.02em', color: C.white, opacity: handle, transform: `translateY(${(1 - handle) * 12}px)`}}>
        @kadirligundem
      </div>
      <div style={{position: 'absolute', left: SAFE.left, right: SAFE.right, top: 1438, textAlign: 'center', fontFamily: F.sans, fontWeight: 600, fontSize: 16, lineHeight: 1.5, letterSpacing: '0.06em', color: 'rgba(246,239,228,0.72)', opacity: handle}}>
        Kaynak: Sabır Gazetesi · TÜRKPATENT · Üzülmez & Onur (2021)
        <br />
        Yemek ve mutfak sahnelerinin bir kısmı temsilîdir.
      </div>
    </AbsoluteFill>
  );
};
