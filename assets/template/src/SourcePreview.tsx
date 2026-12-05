import React from 'react';
import {Composition} from 'remotion';
import {TalkStage,SampleAudio} from './shared/content';
const SourcePreview:React.FC=()=> <><TalkStage styleId="minimal"/><SampleAudio styleId="minimal"/></>;
export const SourcePreviewRoot=()=> <Composition id="TalkFirstPreview" component={SourcePreview} width={1080} height={1920} fps={25} durationInFrames={212}/>;
