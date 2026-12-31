import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {DURA, Letras} from './Reel';
registerRoot(() => <Composition id="Letras" component={Letras} durationInFrames={DURA} fps={60} width={1080} height={1920} />);
