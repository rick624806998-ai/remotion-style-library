import React from 'react';
import {interpolate,spring,useVideoConfig} from 'remotion';
import {useSupportScene,type StyleProps} from '../shared/content';
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const KineticWord:React.FC<{word:string;time:number;size:number;color:string;reverse?:boolean}>=({word,time,size,color,reverse=false})=>{
 const {fps}=useVideoConfig();
 return <div style={{fontSize:size,lineHeight:1.12,fontWeight:900,whiteSpace:'nowrap',color,letterSpacing:-2}}>{[...word].map((char,i)=>{const delay=(reverse?word.length-1-i:i)*1.4;const t=time-delay;return <span key={i} style={{display:'inline-block',opacity:interpolate(t,[0,3],[0,1],clamp),transform:`translateY(${interpolate(t,[0,6],[36,0],clamp)}px) rotate(${interpolate(t,[0,6],[reverse?-5:5,0],clamp)}deg) scale(${spring({frame:t,fps,config:{damping:19,stiffness:250}})})`}}>{char}</span>;})}</div>;
};
/** Kinetic editorial typography in the lower support band; Root owns the presenter. */
export const TypographySample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,box,visible}=useSupportScene(plan,variant);if(!visible)return null;
 const alt=scene.layout.startsWith('b-');const w=box.width;const t=frame-(scene.cueFrom??[2,30,64,132][index]);
 const words=index===3?(frame<160?['省下','时间']:['喝杯','咖啡']):[['不用','露脸'],['不用','背词'],['数字人','帮你说']][index];
 const size=w<800?108:128;const accent=['#ffc879','#b9ebd0','#ffac92','#ffd68f'][index];
 const firstX=alt?w-words[0].length*size-28:24;const secondX=alt?28:Math.min(w-words[1].length*size-24,210);
 const sweep=interpolate(t,[1,11],[0,1],clamp);const kicker=['自由表达','轻松开口','把话说完',frame<160?'时间留给自己':'去喝杯咖啡'][index];
 return <div data-assist-style="typography" style={{position:'relative',width:w,height:440,fontFamily:'StyleSans',filter:'drop-shadow(0 4px 5px #102325a0)',pointerEvents:'none'}}>
  <div style={{position:'absolute',left:24,top:10,fontSize:22,fontWeight:650,letterSpacing:7,color:'#fff9eb'}}>动态字排 <span style={{opacity:.65,letterSpacing:3}}>／ {kicker}</span></div>
  <div style={{position:'absolute',left:firstX,top:52,overflow:'hidden',padding:'0 8px 12px',borderLeft:alt?undefined:`7px solid ${accent}`}}><KineticWord word={words[0]} time={t} size={size} color="#fff9e9" reverse={alt}/></div>
  <div style={{position:'absolute',left:secondX,top:206,overflow:'hidden',padding:'0 10px 14px',background:'rgba(17,34,36,.3)',clipPath:`inset(0 ${alt?0:(1-sweep)*100}% 0 ${alt?(1-sweep)*100:0}%)`}}><KineticWord word={words[1]} time={t-2} size={size} color={accent} reverse={!alt}/></div>
  <div style={{position:'absolute',left:alt?24:190,top:382,width:w-(alt?70:220),height:8,background:accent,transform:`scaleX(${sweep})`,transformOrigin:alt?'right':'left'}}/>
  <div style={{position:'absolute',left:alt?w-230:24,top:394,fontSize:23,letterSpacing:4,color:'#fff9eb',opacity:interpolate(t,[4,10],[0,.9],clamp)}}>{index===2?'你的话 · 说完整':'表达 · 更自然'}</div>
 </div>;
};
