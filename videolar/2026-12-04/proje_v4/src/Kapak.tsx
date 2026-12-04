import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {C, F, SAFE} from './theme';
import {Finish, GRADE, Grain} from './components/fx';

/** Reels kapağı: gerçek Kadirli sucuk ekmek fotoğrafı + başlık */
export const Kapak: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: C.ink}}>
    <Img
      src={staticFile('img/sabir_sucuk_ekmek.jpg')}
      style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: '42% 50%', filter: GRADE.food, transform: 'scale(1.08)', transformOrigin: '45% 40%'}}
    />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(10,6,4,0.55) 0%, rgba(10,6,4,0) 22%, rgba(10,6,4,0) 40%, rgba(10,6,4,0.78) 60%, rgba(10,6,4,0.95) 100%)'}} />
    <Img src={staticFile('img/logo_beyaz.png')} style={{position: 'absolute', left: SAFE.left, top: SAFE.top - 10, width: 210}} />
    <div style={{position: 'absolute', left: SAFE.left, right: 72, top: 1050}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 26}}>
        <div style={{width: 46, height: 4, background: C.red, borderRadius: 2}} />
        <div style={{fontFamily: F.sans, fontWeight: 700, fontSize: 24, letterSpacing: '0.24em', color: C.offWhite}}>ÖZEL DOSYA · KADİRLİ MUTFAĞI</div>
      </div>
      {[
        ['KADİRLİ’NİN', C.white],
        ['UNUTULMAYA', C.amber],
        ['YÜZ TUTAN', C.amber],
        ['LEZZETLERİ', C.white],
      ].map(([t, col]) => (
        <div key={t} style={{fontFamily: F.sans, fontWeight: 900, fontSize: 112, lineHeight: 1.0, letterSpacing: '-0.01em', color: col, textShadow: '0 6px 34px rgba(0,0,0,0.5)'}}>
          {t}
        </div>
      ))}
      <div style={{width: 120, height: 6, background: C.red, marginTop: 30, borderRadius: 3}} />
      <div style={{fontFamily: F.serif, fontStyle: 'italic', fontWeight: 500, fontSize: 52, color: C.offWhite, marginTop: 28}}>Bu lezzetleri hatırlayan kaldı mı?</div>
    </div>
    <Grain opacity={0.06} />
    <Finish />
  </AbsoluteFill>
);
