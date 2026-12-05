import React from 'react';
import {Composition} from 'remotion';
import {TalkStage,SupportViewport,SampleAudio,type StyleProps,type RenderPlan} from './shared/content';
import {useDemo} from './shared/demo';
import {TypographySample} from './styles/Typography';
import {TypographyPrimary} from './styles/primary/TypographyPrimary';
import planTypography from '../plans/typography.json';
import {FlatMGSample} from './styles/FlatMG';
import {FlatMGPrimary} from './styles/primary/FlatMGPrimary';
import planFlatMG from '../plans/flat-mg.json';
import {HUDSample} from './styles/HUD';
import {HUDPrimary} from './styles/primary/HUDPrimary';
import planHUD from '../plans/hud.json';
import {MinimalSample} from './styles/Minimal';
import {MinimalPrimary} from './styles/primary/MinimalPrimary';
import planMinimal from '../plans/minimal.json';
import {DataVizSample} from './styles/DataViz';
import {DataVizPrimary} from './styles/primary/DataVizPrimary';
import planDataViz from '../plans/data-viz.json';
import {DoodleSample} from './styles/Doodle';
import {DoodlePrimary} from './styles/primary/DoodlePrimary';
import planDoodle from '../plans/doodle.json';
import {PaperSample} from './styles/Paper';
import {PaperPrimary} from './styles/primary/PaperPrimary';
import planPaper from '../plans/paper.json';
import {PixelSample} from './styles/Pixel';
import {PixelPrimary} from './styles/primary/PixelPrimary';
import planPixel from '../plans/pixel.json';
import {ThreeDSample} from './styles/ThreeD';
import {ThreeDPrimary} from './styles/primary/ThreeDPrimary';
import planThreeD from '../plans/three-d.json';
import {MixedMediaSample} from './styles/MixedMedia';
import {MixedMediaPrimary} from './styles/primary/MixedMediaPrimary';
import planMixedMedia from '../plans/mixed-media.json';
const stage=(id:string,Support:React.FC<StyleProps>,Primary:React.FC<StyleProps>):React.FC<StyleProps>=>function Demo(p){const {primary}=useDemo(p.plan,p.variant);return <><TalkStage styleId={id}>{primary?<Primary {...p}/>:<SupportViewport {...p}><Support {...p}/></SupportViewport>}</TalkStage><SampleAudio styleId={id}/></>;};
const Typography=stage('typography',TypographySample,TypographyPrimary);
const FlatMG=stage('flat-mg',FlatMGSample,FlatMGPrimary);
const HUD=stage('hud',HUDSample,HUDPrimary);
const Minimal=stage('minimal',MinimalSample,MinimalPrimary);
const DataViz=stage('data-viz',DataVizSample,DataVizPrimary);
const Doodle=stage('doodle',DoodleSample,DoodlePrimary);
const Paper=stage('paper',PaperSample,PaperPrimary);
const Pixel=stage('pixel',PixelSample,PixelPrimary);
const ThreeD=stage('three-d',ThreeDSample,ThreeDPrimary);
const MixedMedia=stage('mixed-media',MixedMediaSample,MixedMediaPrimary);
export const RemotionRoot=()=> <>
<Composition id="Typography" component={Typography} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planTypography as RenderPlan,variant:'A'}}/>
<Composition id="FlatMG" component={FlatMG} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planFlatMG as RenderPlan,variant:'A'}}/>
<Composition id="HUD" component={HUD} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planHUD as RenderPlan,variant:'A'}}/>
<Composition id="Minimal" component={Minimal} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planMinimal as RenderPlan,variant:'A'}}/>
<Composition id="DataViz" component={DataViz} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planDataViz as RenderPlan,variant:'A'}}/>
<Composition id="Doodle" component={Doodle} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planDoodle as RenderPlan,variant:'A'}}/>
<Composition id="Paper" component={Paper} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planPaper as RenderPlan,variant:'A'}}/>
<Composition id="Pixel" component={Pixel} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planPixel as RenderPlan,variant:'A'}}/>
<Composition id="ThreeD" component={ThreeD} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planThreeD as RenderPlan,variant:'A'}}/>
<Composition id="MixedMedia" component={MixedMedia} width={1080} height={1920} fps={25} durationInFrames={212} defaultProps={{plan:planMixedMedia as RenderPlan,variant:'A'}}/>
</>;
