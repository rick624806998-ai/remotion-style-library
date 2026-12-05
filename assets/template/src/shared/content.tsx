import React from 'react';
import {AbsoluteFill,CanvasImage,interpolate,staticFile,useCurrentFrame,useVideoConfig} from 'remotion';
import {Audio,Video} from '@remotion/media';
import type {Caption} from '@remotion/captions';
import content from '../../content/hotpot.json';
export const FONT='"StyleSans"';
export const FPS=25;export const DURATION=212;
export type SupportBox={x:number;y:number;width:number;height:number};
export type ScenePlan={id:string;from:number;duration:number;layout:string;motion:string;transition:string;asset:string;role:string;box?:SupportBox;cueFrom?:number;cueDuration?:number};
export type RenderPlan={styleId:string;styleVersion:string;variant:'A'|'B';contentId:string;contentHash:string;scenes:ScenePlan[];fingerprint:string;[key:string]:unknown};
export type StyleProps={plan?:RenderPlan;variant?:'A'|'B'};
export const CAPTIONS=content.captions as Caption[];
export const BEATS=[
 {id:'hidden',title:'不露脸',short:'免露脸',label:'自由表达',start:0,end:28,color:'#f0b358',span:1.12},
 {id:'script',title:'不背词',short:'免背词',label:'轻松开口',start:28,end:61,color:'#82bfa7',span:1.32},
 {id:'avatar',title:'数字人代说',short:'数字人',label:'交给数字人',start:61,end:125,color:'#f17b60',span:2.56},
 {id:'coffee',title:'去喝杯咖啡',short:'咖啡时间',label:'时间留给自己',start:125,end:212,color:'#8cb8cd',span:3.48},
] as const;
export const CUE_WINDOWS=[[2,26],[30,58],[64,117],[132,202]] as const;
export const beatIndex=(f:number)=>f<28?0:f<61?1:f<125?2:3;
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const useSupportScene=(plan?:RenderPlan,variant?:'A'|'B')=>{
 const frame=useCurrentFrame();const index=beatIndex(frame);const b=(plan?.variant??variant)==='B';
 const fallback:ScenePlan={id:BEATS[index].id,from:BEATS[index].start,duration:BEATS[index].end-BEATS[index].start,layout:b?'b-support':'a-support',motion:'showcase-cue',transition:'soft-exit',asset:'support',role:BEATS[index].short};
 const scene=plan?.scenes?.[index]??fallback;const start=scene.cueFrom??CUE_WINDOWS[index][0];const end=start+(scene.cueDuration??(CUE_WINDOWS[index][1]-start));
 const box=scene.box??{x:b?100:80,y:1140,width:900,height:440};
 const visible=frame>=start&&frame<end&&frame<202;
 const enter=visible?interpolate(frame,[start,start+4,end-4,end],[0,1,1,0],clamp):0;
 return {frame,index,scene,local:frame-scene.from,visible,enter,box};
};
export const SupportViewport:React.FC<StyleProps&{children:React.ReactNode}>=({plan,variant,children})=>{
 const {visible,enter,box}=useSupportScene(plan,variant);if(!visible)return null;
 return <div data-role="support" style={{position:'absolute',left:box.x,top:box.y,width:box.width,height:box.height,overflow:'hidden',opacity:enter,pointerEvents:'none'}}>{children}</div>;
};
export const Presenter:React.FC<{style?:React.CSSProperties;fit?:'cover'|'contain'}>=({style,fit='cover'})=><div style={{overflow:'hidden',...style}}><Video name="口播主画面·连续完整原片" src={staticFile('source.mp4')} muted objectFit={fit} style={{width:'100%',height:'100%',objectPosition:'50% 50%'}}/></div>;
export const Photo:React.FC<{asset?:'portrait'|'detail';style?:React.CSSProperties;position?:string}>=({asset='portrait',style,position='center'})=><CanvasImage src={staticFile(asset==='portrait'?'portrait.jpg':'detail.jpg')} width={Number(style?.width??280)} height={Number(style?.height??300)} fit="cover" style={{objectPosition:position,...style}}/>;
export const CaptionLayer:React.FC<{style?:React.CSSProperties;accent?:string;stroke?:string;styleId?:string}>=({style,accent,stroke,styleId='minimal'})=>{
 const f=useCurrentFrame();const {fps}=useVideoConfig();const t=f/fps*1000;const c=CAPTIONS.find(x=>t>=x.startMs&&t<x.endMs);if(!c)return null;
 const themes:Record<string,{accent:string;font:string;size:number;weight:number}>={
  typography:{accent:'#ffc77a',font:'StyleSans',size:72,weight:900},'flat-mg':{accent:'#ffda73',font:'StyleSans',size:68,weight:900},hud:{accent:'#87eced',font:'StyleSans',size:65,weight:750},minimal:{accent:'#fff6df',font:'StyleSans',size:64,weight:600},'data-viz':{accent:'#a9dfce',font:'StyleSans',size:66,weight:750},doodle:{accent:'#ffe093',font:'StyleHand, StyleSans',size:72,weight:500},paper:{accent:'#a24e34',font:'StyleSans',size:65,weight:800},pixel:{accent:'#ffe189',font:'StyleSans',size:64,weight:850},'three-d':{accent:'#ffd299',font:'StyleSans',size:68,weight:800},'mixed-media':{accent:'#ffe0ae',font:'StyleSans',size:68,weight:800}};
 const theme=themes[styleId]??themes.minimal;const word=['露脸','背词','数字人','咖啡','省下的时间'].find(x=>c.text.includes(x));const split=word?c.text.split(word):[c.text];
 const paper=styleId==='paper';const plate=styleId==='flat-mg'||styleId==='hud';
 const age=f-Math.ceil(c.startMs*fps/1000);const reveal=interpolate(age,[0,5],[.35,1],clamp);
 const animatedWord=styleId==='typography'||styleId==='flat-mg'||styleId==='three-d';
 const wordScale=animatedWord?interpolate(age,[0,4,9],[.94,1.12,1],clamp):1;
 const pixelShift=styleId==='pixel'?(age<2?6:age<4?2:0):0;
 const captionMotion:React.CSSProperties={opacity:reveal,translate:`${pixelShift}px ${interpolate(age,[0,5],[7,0],clamp)}px`,rotate:paper?`${interpolate(age,[0,8],[-1.4,.5],clamp)}deg`:styleId==='doodle'?`${Math.sin(age/5)*.3}deg`:undefined,clipPath:styleId==='mixed-media'?`inset(0 ${interpolate(age,[0,6],[60,0],clamp)}% 0 0)`:undefined};

 return <div data-role="caption" style={{position:'absolute',left:80,top:1630,width:920,height:140,display:'flex',justifyContent:'center',alignItems:'flex-start',fontFamily:theme.font,fontSize:theme.size,fontWeight:theme.weight,lineHeight:1.4,textAlign:'center',color:paper?'#1c2f2d':'#fff9ef',...style}}><div style={{...captionMotion,padding:paper?'8px 20px':plate?'6px 16px':0,background:paper?'#fff3dc':plate?'rgba(14,24,26,.55)':undefined,borderRadius:styleId==='flat-mg'?12:0,borderBottom:styleId==='hud'?'2px solid #87eced':styleId==='pixel'?'4px solid #ffe189':undefined,WebkitTextStroke:paper?'0':`${stroke===undefined?(styleId==='minimal'?3:4):parseFloat(stroke)||0}px rgba(9,17,18,.9)`,paintOrder:'stroke fill',textShadow:paper?'none':styleId==='pixel'?'3px 3px 0 #13232b':'0 3px 8px #07131190'}}>{word?<>{split[0]}<span style={{color:accent??theme.accent,display:'inline-block',position:'relative',scale:wordScale,textShadow:styleId==='three-d'?'0 3px 0 #60402b,0 6px 12px #071311':undefined}}>{word}{['typography','doodle','minimal','data-viz'].includes(styleId)&&<span style={{position:'absolute',left:0,bottom:0,height:styleId==='doodle'?5:3,width:`${interpolate(age,[0,10],[0,100],clamp)}%`,background:theme.accent,borderRadius:styleId==='doodle'?4:0}}/>}</span>{split.slice(1).join(word)}</>:c.text}</div></div>;
};
export const TalkStage:React.FC<{styleId:string;children?:React.ReactNode}>=({styleId,children})=><AbsoluteFill data-role="template-demo-presenter-with-authored-animation" style={{fontFamily:FONT,background:'#1c2423',overflow:'hidden'}}><div data-role="primary-video" style={{position:'absolute',inset:0}}><Video name="原片底层·动画主段由全屏场景覆盖" src={staticFile('source.mp4')} muted objectFit="cover" style={{position:'absolute',inset:0,width:'100%',height:'100%',objectPosition:'50% 50%'}}/></div><div style={{position:'absolute',left:0,top:1500,width:1080,height:420,background:'linear-gradient(transparent,rgba(0,0,0,.18) 40%,rgba(0,0,0,.35))',pointerEvents:'none'}}/>{children}<CaptionLayer styleId={styleId}/></AbsoluteFill>;
export const SampleAudio:React.FC<{styleId:string}>=({styleId})=><Audio name="口播人声优先·模板展示音效" src={staticFile(`audio/${styleId}.wav`)}/>;
export const SafeStage:React.FC<{children:React.ReactNode;background?:string}>=({children,background='transparent'})=><AbsoluteFill style={{fontFamily:FONT,background,overflow:'hidden'}}>{children}</AbsoluteFill>;
export const sceneProgress=(frame:number,scene?:ScenePlan)=>scene?Math.max(0,Math.min(1,(frame-scene.from)/Math.max(1,scene.duration))):0;
