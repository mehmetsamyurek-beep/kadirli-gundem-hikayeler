import React from 'react';
import {Composition, Still} from 'remotion';
import {FPS, H, W} from './theme';
import {ensureFonts} from './fonts';
import {Main, MAIN_FRAMES, SCENES, SceneSolo, sceneProps} from './Main';
import {Kapak} from './Kapak';

ensureFonts();

export const Root: React.FC = () => (
  <>
    <Composition id="Reels4K" component={Main} durationInFrames={MAIN_FRAMES} fps={FPS} width={W} height={H} defaultProps={{withAudio: false}} />
    <Composition id="Onizleme" component={Main} durationInFrames={MAIN_FRAMES} fps={FPS} width={W} height={H} defaultProps={{withAudio: true}} />
    <Still id="Kapak" component={Kapak} width={W} height={H} />
    {SCENES.map(({key}) => (
      <Composition key={key} id={`Sahne-${key}`} component={SceneSolo} durationInFrames={sceneProps(key, 0).dur} fps={FPS} width={W} height={H} defaultProps={{k: key}} />
    ))}
  </>
);
