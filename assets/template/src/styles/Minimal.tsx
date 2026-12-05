import React from 'react';
import {interpolate} from 'remotion';
import {useSupportScene,type StyleProps} from '../shared/content';
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const QuietReveal:React.FC<{text:string;time:number;size:number;right?:boolean}>=({text,time,size,right=false})=><div style={{overflow:'hidden',clipPath:`inset(0 ${right?0:interpolate(time,[0,9],[100,0],clamp)}% 0 ${right?interpolate(time,[0,9],[100,0],clamp):0}%)`}}><div style={{fontSize:size,lineHeight:1.3,fontWeight:550,letterSpacing:3,whiteSpace:'nowrap',transform:`translateY(${interpolate(time,[0,9],[20,0],clamp)}px)`}}>{text}</div></div>;
export const MinimalSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,box,visible}=useSupportScene(plan,variant);if(!visible)return null;
 const alt=scene.layout.startsWith('b-');const w=box.width;const t=frame-(scene.cueFrom??[2,30,64,132][index]);
 const title=['不用露脸','不用背词','把话说完',frame<160?'省下时间':'喝杯咖啡'][index];
 const note=['自由表达','轻松开口','数字人帮你',frame<160?'时间留给自己':'去喝杯咖啡'][index];const progress=interpolate(t,[0,12],[0,1],clamp);
 return <div data-assist-style="minimal" style={{position:'relative',width:w,height:440,fontFamily:'StyleSans',color:'#fff8e9',textShadow:'0 3px 8px #10232290',pointerEvents:'none'}}>
  <div style={{position:'absolute',left:12,top:32,width:w-24,height:354,background:'linear-gradient(100deg,rgba(18,32,33,.67),rgba(18,32,33,.22))',borderTop:'1px solid #fff6df65',borderBottom:'1px solid #fff6df65'}}/>
  <div style={{position:'absolute',left:alt?w-52:30,top:64,width:2,height:244,background:'#ead6b4',transform:`scaleY(${progress})`,transformOrigin:alt?'bottom':'top'}}/>
  <div style={{position:'absolute',left:70,top:alt?78:100,width:w-140,textAlign:alt?'right':'left'}}>
   {alt?<div style={{fontSize:26,letterSpacing:5,opacity:interpolate(t,[3,10],[0,.84],clamp),marginBottom:10}}>{note}</div>:null}
   <QuietReveal text={title} time={t} size={w<800?86:98} right={alt}/>
   {!alt?<div style={{fontSize:30,letterSpacing:6,marginTop:14,opacity:interpolate(t,[4,11],[0,.84],clamp)}}>{note}</div>:null}
  </div>
  <div style={{position:'absolute',left:70,top:331,width:w-140,height:1,background:'#f5e2bf75',transform:`scaleX(${progress})`,transformOrigin:alt?'right':'left'}}/>
  <div style={{position:'absolute',left:alt?70:w-260,top:350,fontSize:20,letterSpacing:5,opacity:.72}}>简洁 · 留白 · 表达</div>
  <div style={{position:'absolute',left:alt?38:w-45,top:alt?329:54,width:11,height:11,border:'1px solid #f4d7a8',transform:`rotate(${45+Math.sin(frame/18)*8}deg)`}}/>
 </div>;
};
