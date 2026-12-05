import React from 'react';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';
const INK='#282820',CREAM='#fff5da',RED='#dd7156',MINT='#91b9a1',YELLOW='#e7b956';
const Stroke:React.FC<{d:string;p:number;color?:string;width?:number}>=({d,p,color=INK,width=7})=><path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-clamp01(p)}/>;
const Spark:React.FC<{x:number;y:number;angle:number}>=({x,y,angle})=><g transform={`translate(${x},${y}) rotate(${angle})`}><path d="M0 -22L6 -6L24 0L6 7L0 25L-7 6L-23 0L-6 -6Z" fill={YELLOW} stroke={INK} strokeWidth={3}/></g>;
export const DoodlePrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const coffee=frame>=160,travel=coffee?ease((frame-160)/18):0;
 const clockStart=isB?{x:700,y:755}:{x:390,y:710},clockEnd=isB?{x:854,y:352}:{x:185,y:345};
 const cx=clockStart.x+(clockEnd.x-clockStart.x)*travel,cy=clockStart.y+(clockEnd.y-clockStart.y)*travel;
 const cupX=isB?405:620,cupY=isB?880:830,coffeeAge=frame-160;
 return <DemoCanvas background={CREAM}>
  <svg data-layout={scene.layout} width={1080} height={1920} viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}>
   <path d="M37 83Q519 49 1031 82 M48 1512Q520 1535 1030 1506" stroke={MINT} strokeWidth={3} fill="none"/>
   <g transform={`translate(${cx},${cy}) scale(${1-travel*.66}) rotate(${Math.sin(frame/17)*1.6})`}>
    <circle r={263} fill="#fffdf1" stroke={INK} strokeWidth={3}/>
    <Stroke d="M-254 -37C-283 -209 -133 -286 29 -272C227 -279 295 -126 269 41C282 218 111 291 -54 269C-229 265 -278 132 -254 -37Z" p={.16+ease(age/20)*.84} width={9}/>
    {Array.from({length:12},(_,i)=><path key={i} d="M0 -222V-202" stroke={i%3===0?RED:INK} strokeWidth={i%3===0?9:4} transform={`rotate(${i*30})`} strokeLinecap="round"/>)}
    <g transform={`rotate(${age*2.2})`}><path d="M0 24V-151" stroke={INK} strokeWidth={13} strokeLinecap="round"/></g>
    <g transform={`rotate(${65+age*.52})`}><path d="M0 20V-104" stroke={RED} strokeWidth={17} strokeLinecap="round"/></g><circle r={16} fill={INK}/>
   </g>
   <Stroke d={isB?'M724 1090Q421 1158 319 991L354 1024 M319 991L313 1040':'M152 1053Q263 1236 523 1108L473 1114 M523 1108L491 1150'} p={.1+ease(age/25)*.9} color={RED} width={8}/>
   {coffee&&<g transform={`translate(${cupX},${cupY}) scale(${.55+ease(coffeeAge/15)*.45}) rotate(${Math.sin(frame/12)*1.2})`}>
    <Stroke d="M-205 -145Q-20 -182 181 -145L144 217Q-17 264 -170 213Z M-198 -139Q-10 -100 175 -140 M183 -94Q321 -120 291 34Q265 109 165 96 M209 -62Q281 -73 257 22Q240 65 175 61" p={.07+clamp01(coffeeAge/20)*.93} width={10}/>
    <Stroke d={`M-102 ${-202+Math.sin(frame/7)*12}C-158 -262 -38 -290 -102 -359 M27 -207C-27 -274 91 -299 29 -369 M131 ${-203-Math.sin(frame/7)*12}C76 -265 190 -289 133 -352`} p={clamp01((coffeeAge-6)/21)} color={RED} width={7}/>
    <Stroke d="M-236 267Q-16 300 202 268 M-225 282Q-12 316 184 284" p={clamp01((coffeeAge-12)/18)} color={MINT} width={8}/>
    {frame>=191&&<Stroke d="M-32 5C-86 -41 -106 30 -30 86C46 29 27 -43 -32 5Z" p={clamp01((frame-191)/12)} color={RED} width={6}/>}
   </g>}
   {[{x:934,y:535},{x:108,y:1170},{x:876,y:1365},{x:270,y:179}].map((s,i)=><Spark key={i} x={s.x+Math.sin((frame+i*13)/18)*10} y={s.y} angle={frame*(i%2?-1:1)*.7}/>)}
  </svg>
  {!coffee&&<div style={{position:'absolute',left:isB?74:135,top:154,fontFamily:'StyleHand',fontSize:65,color:INK,rotate:isB?'3deg':'-3deg'}}>省下的时间</div>}
  {!coffee?<div style={{position:'absolute',left:isB?68:677,top:isB?474:551,width:330,fontFamily:'StyleHand',fontSize:139,lineHeight:1.15,color:RED,rotate:isB?'-7deg':'4deg'}}>时间</div>:<div style={{position:'absolute',left:isB?577:310,top:isB?490:190,width:isB?420:690,fontFamily:'StyleHand',fontSize:isB?111:121,lineHeight:1.15,whiteSpace:'pre-line',color:RED,rotate:isB?'4deg':'-3deg'}}>{isB?'咖啡\n时间':'咖啡时间'}</div>}
  <div style={{position:'absolute',left:isB?120:288,top:1300,width:690,fontFamily:'StyleHand',fontSize:76,color:INK,rotate:isB?'2deg':'-2deg'}}>把时间留给自己</div>
  <div style={{position:'absolute',left:90,top:1440,fontFamily:'StyleMono',fontSize:22,letterSpacing:5,color:'#7b8064'}}>DRAW YOUR COFFEE BREAK</div>
 </DemoCanvas>;
};
