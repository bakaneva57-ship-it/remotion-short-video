// Изолированная точка входа: не загружает композиции других проектов.
import React from 'react';
import {Composition,registerRoot} from 'remotion';
import {Closeness90} from './Closeness90';
import {Closeness20} from './Closeness20';
import {Closeness30} from './Closeness30';
import {Closeness60} from './Closeness60';
import {Closeness120} from './Closeness120';

const Root:React.FC=()=> <><Composition id="Closeness90" component={Closeness90} durationInFrames={2700} fps={30} width={1920} height={1080}/><Composition id="Closeness20" component={Closeness20} durationInFrames={600} fps={30} width={1280} height={720}/><Composition id="Closeness30" component={Closeness30} durationInFrames={900} fps={30} width={1280} height={720}/><Composition id="Closeness60" component={Closeness60} durationInFrames={1800} fps={30} width={1280} height={720}/><Composition id="Closeness120" component={Closeness120} durationInFrames={3540} fps={30} width={1280} height={720}/></>;
registerRoot(Root);
