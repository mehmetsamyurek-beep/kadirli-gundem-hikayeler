import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {C} from './theme';
import {SC, TOTAL} from './timing';
import {Finish, Grain, LightLeak} from './components/fx';
import {Captions} from './components/Captions';
import {LogoBug} from './components/type';
import {SceneProps} from './scenes/common';
import {Hook, Malzeme, SacFull, Tabla, Yag} from './scenes/Sucuk';
import {Tescil} from './scenes/Tescil';
import {Akit, Dogrambac, Donus, Dovme} from './scenes/Yemekler';
import {Eller, Kultur, Oneri} from './scenes/Belgesel';
import {Final} from './scenes/Final';

type Key = keyof typeof SC;
export const SCENES: {key: Key; C: React.FC<SceneProps>; lead: number}[] = [
  {key: 'hook', C: Hook, lead: 0},
  {key: 'sacFull', C: SacFull, lead: 0},
  {key: 'malzeme', C: Malzeme, lead: 0},
  {key: 'yag', C: Yag, lead: 0},
  {key: 'tabla', C: Tabla, lead: 0},
  {key: 'ci', C: Tescil, lead: 0},
  {key: 'donus', C: Donus, lead: 0},
  {key: 'dovme', C: Dovme, lead: 0},
  {key: 'akit', C: Akit, lead: 0},
  {key: 'dogrambac', C: Dogrambac, lead: 0},
  {key: 'eller', C: Eller, lead: 8},
  {key: 'oneri', C: Oneri, lead: 0},
  {key: 'kultur', C: Kultur, lead: 10},
  {key: 'final', C: Final, lead: 0},
];

export const sceneProps = (key: Key, lead: number): SceneProps => {
  const base = SC[key].from - lead;
  return {base, dur: SC[key].to - base, lead};
};

/** Tek sahneyi bağımsız kompozisyon olarak gösterir (Studio'da sahne sahne çalışmak için) */
export const SceneSolo: React.FC<{k: Key}> = ({k}) => {
  const s = SCENES.find((x) => x.key === k)!;
  const Comp = s.C;
  return (
    <AbsoluteFill style={{backgroundColor: C.ink}}>
      <Comp {...sceneProps(k, 0)} />
      <Grain />
      <Finish />
    </AbsoluteFill>
  );
};

export const Main: React.FC<{withAudio?: boolean}> = ({withAudio = false}) => {
  return (
    <AbsoluteFill style={{backgroundColor: C.ink}}>
      {SCENES.map(({key, C: Comp, lead}) => {
        const p = sceneProps(key, lead);
        return (
          <Sequence key={key} from={p.base} durationInFrames={p.dur} name={key} premountFor={30}>
            <Comp {...p} />
          </Sequence>
        );
      })}
      <Captions />
      {/* Geçişlerde ölçülü ışık sızması – yalnızca üç büyük kırılmada */}
      <LightLeak at={SC.sacFull.from - 4} />
      <LightLeak at={SC.ci.from - 6} strength={0.4} />
      <LightLeak at={SC.final.from - 6} strength={0.45} />
      <Grain />
      <Finish />
      <Sequence from={SC.hook.to} durationInFrames={SC.final.from - SC.hook.to}>
        <LogoBug opacity={0.85} />
      </Sequence>
      {withAudio ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};

export const MAIN_FRAMES = TOTAL;
