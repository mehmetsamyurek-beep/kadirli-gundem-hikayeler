import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, F, SAFE} from '../theme';
import {ease, GRADE, prog, Shade} from '../components/fx';
import {Clip, Plate, Still} from '../components/media';
import {Chapter, Kicker, SourceTag, SyncedLine} from '../components/type';
import {relE, relS, SceneProps} from './common';

const SAC = 'video/sac_kullanici.mp4';
const SAC_ASPECT = 1080 / 1300;
const SAC_LEN = 6.75; // sn
const FOTO = 'img/sabir_sucuk_ekmek.jpg';

/* ───────────── 1. AÇILIŞ: sacda pişen sucuk + kinetik başlık ───────────── */
export const Hook: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const re = relE(base);
  const titleAt = r(6) - 2;
  // Başlık gelirken görüntü yukarı kayar ve koyulaşır; yazıya yer açılır
  const lift = interpolate(f, [titleAt - 12, titleAt + 14], [0, -230], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: ease.inOut,
  });
  const darken = prog(f, titleAt - 10, titleAt + 16, ease.inOut);
  const out = prog(f, dur - 9, dur, ease.in);
  const rate = SAC_LEN / (dur / 30) - 0.005;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `translateY(${lift}px)`}}>
        <Plate src={SAC} kind="video" aspect={SAC_ASPECT} bgSrc="video/sac_bg.mp4" top={150} rate={rate} s0={1.0} s1={1.09} origin="50% 62%" feather={24} featherTop={7} filter={GRADE.food} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background: `linear-gradient(180deg, rgba(10,6,4,0) 30%, rgba(10,6,4,${0.55 * darken}) 52%, rgba(10,6,4,${0.9 * darken}) 78%)`,
        }}
      />
      {/* Başlık bloğu */}
      <div style={{position: 'absolute', left: SAFE.left, top: 905, width: 1080 - SAFE.left - SAFE.right, opacity: 1 - out, transform: `translateY(${-out * 40}px)`}}>
        <Kicker at={titleAt - 8} text="KADİRLİ GÜNDEM · ÖZEL DOSYA" />
        <div style={{height: 22}} />
        <SyncedLine size={104} words={[{t: "KADİRLİ'NİN", at: r(6)}]} />
        <SyncedLine size={104} color={C.amber} words={[{t: 'UNUTULMAYA', at: r(7)}]} />
        <SyncedLine size={104} color={C.amber} words={[{t: 'YÜZ', at: r(8)}, {t: 'TUTAN', at: r(9)}]} />
        <SyncedLine size={104} words={[{t: 'LEZZETLERİ', at: r(10)}]} />
        <div style={{height: 8, width: 150 * prog(f, re(10) - 6, re(10) + 12), background: C.red, marginTop: 14, borderRadius: 2}} />
        <div style={{height: 34}} />
        <SyncedLine
          size={50}
          weight={500}
          family={F.serif}
          italic
          color={C.offWhite}
          tracking="0"
          words={[
            {t: 'Bu', at: r(11)},
            {t: 'tatları', at: r(12)},
            {t: 'hatırlayan', at: r(13)},
            {t: 'kaldı', at: r(14)},
            {t: 'mı?', at: r(15)},
          ]}
        />
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── 2. Sacda parçalanan sucuk (tam ekran, itme) ───────────── */
export const SacFull: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  // Açılıştan eşleşen kesme: önce kısa bir hızlanma hissi (ölçek sıçraması yerine yumuşak itme)
  const punch = interpolate(f, [0, 8], [1.08, 1.0], {extrapolateRight: 'clamp', easing: ease.out});
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${punch})`}}>
        <Clip src={SAC} start={1.4} rate={0.95} s0={1.02} s1={1.16} origin="50% 74%" filter={GRADE.food} />
      </AbsoluteFill>
      <Shade top={0.55} bottom={0.8} bottomStart={55} />
      <Chapter n="01" title="SACIN BAŞINDA" at={6} out={dur - 8} />
      <SourceTag text="GERÇEK GÖRÜNTÜ" at={6} />
    </AbsoluteFill>
  );
};

/* ───────────── 3. Malzemeler (gerçek fotoğraf) ───────────── */
export const Malzeme: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const items = [
    {t: 'YARIM EKMEK', at: r(23)},
    {t: 'DOMATES', at: r(27)},
    {t: 'SUMAKLI SOĞAN', at: r(28)},
  ];
  return (
    <AbsoluteFill>
      <Still src={FOTO} objectPosition="42% 50%" s0={1.18} s1={1.27} x0={75} x1={-75} origin="50% 55%" filter={GRADE.food} />
      <Shade top={0.6} bottom={0.75} bottomStart={58} />
      <div style={{position: 'absolute', left: SAFE.left, top: SAFE.top + 92, display: 'flex', flexDirection: 'column', gap: 22}}>
        {items.map((it, k) => {
          const p = prog(f, it.at - 3, it.at + 12);
          return (
            <div key={k} style={{display: 'flex', alignItems: 'center', gap: 18, opacity: p, transform: `translateX(${(1 - p) * -30}px)`}}>
              <div style={{width: 14, height: 14, borderRadius: 7, background: C.amber, boxShadow: '0 0 18px rgba(242,179,61,0.7)'}} />
              <div style={{fontFamily: F.sans, fontWeight: 800, fontSize: 36, letterSpacing: '0.12em', color: C.offWhite, textShadow: '0 3px 18px rgba(0,0,0,0.6)'}}>{it.t}</div>
              <div style={{width: 120 * prog(f, it.at + 4, it.at + 22), height: 2, background: 'rgba(246,239,228,0.6)'}} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ───────────── 4. Ekmeğin ucu sacdaki yağa ───────────── */
export const Yag: React.FC<SceneProps> = () => (
  <AbsoluteFill>
    <Plate src={SAC} kind="video" aspect={SAC_ASPECT} bgSrc="video/sac_bg.mp4" top={190} start={3.6} rate={0.8} s0={1.18} s1={1.32} origin="50% 40%" feather={26} featherTop={6} filter={GRADE.food} />
    <Shade top={0.4} bottom={0.55} bottomStart={60} />
    <SourceTag text="GERÇEK GÖRÜNTÜ" at={0} />
  </AbsoluteFill>
);

/* ───────────── 5. Eskiden tablacılar, bugün her köşede ───────────── */
export const Tabla: React.FC<SceneProps> = ({base, dur}) => {
  const f = useCurrentFrame();
  const r = relS(base);
  const swap = r(40) - 4; // "Bugün"
  const out1 = prog(f, swap - 4, swap + 8, ease.in);
  const blurIn = interpolate(f, [dur - 14, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill>
      <Still src={FOTO} objectPosition="22% 62%" s0={1.55} s1={1.72} origin="40% 65%" filter={GRADE.food} />
      <AbsoluteFill style={{opacity: blurIn}}>
        <Still src="img/sucuk_blur.jpg" objectPosition="22% 62%" s0={1.55} s1={1.72} origin="40% 65%" filter={GRADE.food} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(12,7,4,0.5)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 80% 55% at 50% 50%, rgba(12,7,4,0.35) 0%, rgba(12,7,4,0) 70%)'}} />
      {/* Eskiden */}
      <div style={{position: 'absolute', left: SAFE.left, top: 640, opacity: 1 - out1, transform: `translateY(${-out1 * 60}px)`}}>
        <Kicker at={r(37) - 4} text="ESKİDEN" bar={C.amber} size={26} />
        <div style={{height: 12}} />
        <SyncedLine size={128} family={F.serif} italic weight={700} tracking="-0.01em" color={C.amber} words={[{t: 'tablacılar', at: r(38)}]} />
        <SyncedLine size={64} weight={800} color={C.offWhite} words={[{t: 'satardı.', at: r(39)}]} />
      </div>
      {/* Bugün */}
      <div style={{position: 'absolute', left: SAFE.left, top: 600, width: 1080 - SAFE.left - SAFE.right}}>
        <Kicker at={swap} text="BUGÜN" size={26} />
        <div style={{height: 14}} />
        <SyncedLine size={58} weight={700} color={C.offWhite} words={[{t: 'neredeyse', at: r(41)}]} />
        <SyncedLine size={98} words={[{t: 'her', at: r(42)}, {t: 'köşe', at: r(43)}]} />
        <SyncedLine size={98} words={[{t: 'başında', at: r(44)}]} />
        <SyncedLine
          size={98}
          words={[
            {t: 'bir', at: r(45)},
            {t: 'sucukçu', at: r(46), color: C.amber},
          ]}
        />
        <SyncedLine size={58} weight={700} color={C.offWhite} words={[{t: 'var.', at: r(47)}]} />
      </div>
    </AbsoluteFill>
  );
};
