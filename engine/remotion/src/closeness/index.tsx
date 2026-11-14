// Изолированная точка входа: не загружает композиции других проектов.
import React from 'react';
import {Composition,registerRoot} from 'remotion';
import {Closeness90} from './Closeness90';
import {Closeness20} from './Closeness20';

const Root:React.FC=()=> <><Composition id="Closeness90" component={Closeness90} durationInFrames={2700} fps={30} width={1920} height={1080}/><Composition id="Closeness20" component={Closeness20} durationInFrames={600} fps={30} width={1280} height={720}/></>;
registerRoot(Root);
