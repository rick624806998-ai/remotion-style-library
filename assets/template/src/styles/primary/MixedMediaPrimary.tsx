import React from 'react';
import {Video} from '@remotion/media';
import {staticFile} from 'remotion';
import {DemoCanvas,useDemo,type StyleProps} from '../../shared/demo';
const Film:React.FC<{x:number;y:number;w:number;h:number;rotation:number;position:string;frame:number;reverse?:boolean}>=({x,y,w,h,rotation,position,frame,reverse})=><div style={{position:'absolute',left:x,top:y,width:w,height:h,transform:`rotate(${rotation}deg)`,background:'#15191a',padding:'32px 20px',overflow:'hidden',boxShadow:'0 16px 30px #0005'}}>
 <Video src={staticFile('source.mp4')} muted objectFit="cover" style={{position:'absolute',left:20,top:32,width:w-40,height:h-64,objectPosition:position,transform:`scale(1.13) translateX(${Math.sin(frame/19)*(reverse?-17:17)}px)`}}/>
 {[0,1].map(row=><div key={row} style={{position:'absolute',left:-((frame*(reverse?-2:2))%70),top:row? h-23:7,display:'flex',gap:32}}>{Array.from({length:24},(_,i)=><div key={i} style={{width:38,height:15,flexShrink:0,background:'#e9e0ca',borderRadius:3}}/>)}</div>)}
 <div style={{position:'absolute',inset:0,background:'linear-gradient(90deg,rgba(244,158,105,.11),transparent 50%,rgba(44,110,115,.12))'}}/>
</div>;
export const MixedMediaPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const coffee=frame>=160,scroll=Math.sin(age/21)*25,sweep=(age*7)%1170;
 return <DemoCanvas background={isB?'#d2dace':'#eee5ce'}>
  <div data-layout={scene.layout} style={{position:'absolute',inset:0}}>
   <div style={{position:'absolute',left:isB?660:0,top:0,width:420,height:1920,background:isB?'#e58762':'#244441'}}/>
   {isB?<>
    <Film x={64+scroll*.3} y={495} w={585} h={970} rotation={-6+Math.sin(age/17)*1.7} position="43% 45%" frame={frame}/>
    <Film x={700-scroll*.5} y={540} w={590} h={795} rotation={8-Math.sin(age/19)*2} position="63% 65%" frame={frame} reverse/>
   </>:<>
    <Film x={-142+scroll} y={470} w={1360} h={590} rotation={-7+Math.sin(age/16)*1.5} position="50% 43%" frame={frame}/>
    <Film x={128-scroll*.7} y={1080} w={1140} h={475} rotation={7-Math.sin(age/22)*1.7} position="50% 72%" frame={frame} reverse/>
   </>}
   <div style={{position:'absolute',left:isB?715:65,top:isB?350:405,width:245,height:48,background:'#f7eac9',transform:`rotate(${isB?8:-9}deg)`,opacity:.89}}/>
   <svg width={1080} height={1920} style={{position:'absolute',inset:0}}>
    <path d={isB?'M728 1190Q792 1060 958 1130':'M80 1240Q34 1450 215 1485'} stroke="#ee956b" strokeWidth={13} fill="none" strokeLinecap="round" strokeDasharray="20 12" strokeDashoffset={-age*3}/>
    <path d={`M${sweep-80} 350L${sweep-230} 1520`} stroke="#fff3d1" strokeWidth={3} opacity={.32}/>
    {Array.from({length:13},(_,i)=><path key={i} d={`M${82+i*75} 1810V${1799+(i*7+frame)%18}`} stroke="#183d3b" strokeWidth={3}/>)}
    {coffee&&<g transform={`translate(${isB?815:750},${isB?1315:1280}) rotate(${Math.sin(age/12)*4})`}><circle r={148} fill="#f1d37e"/><path d="M-80 -54H63V57Q-8 106 -80 57Z M65 -35Q133 -44 122 20Q114 58 66 45" fill="#fff5df" stroke="#244441" strokeWidth={7}/><path d={`M-41 -83Q-74 ${-127+Math.sin(frame/7)*15} -33 -167 M16 -84Q51 ${-126+Math.sin(frame/8)*13} 12 -169`} stroke="#244441" strokeWidth={6} fill="none" strokeLinecap="round"/></g>}
   </svg>
   <div style={{position:'absolute',left:74,top:112,padding:'12px 16px',background:'#f7eac9',fontFamily:'StyleMono',fontSize:23,letterSpacing:6,color:'#244441'}}>MOVING IMAGE / PERSONAL TIME</div>
   <div style={{position:'absolute',left:isB?78:448,top:isB?190:218,width:isB?800:570,fontSize:isB?109:104,lineHeight:1.18,fontFamily:'StyleSerif, StyleSans',fontWeight:750,color:'#173e3c',transform:`rotate(${isB?-3:2}deg) translateX(${Math.sin(age/18)*4}px)`}}>{coffee?<>去喝杯<br/>咖啡</>:<>时间<br/>留给自己</>}</div>
   <div style={{position:'absolute',left:isB?724:81,top:isB?735:1150,color:isB?'#fff2db':'#e7e3d1',fontFamily:'StyleMono',fontSize:23,writingMode:'vertical-rl',letterSpacing:8}}>CUT / MOVE / BREATHE</div>
   <div style={{position:'absolute',left:isB?80:434,top:1518,padding:'8px 15px',background:isB?'transparent':'#f7eac9',fontFamily:'StyleHand',fontSize:50,color:'#173e3c',transform:`rotate(${isB?2:-3}deg)`}}>{coffee?'coffee break':'把时间留给自己'}</div>
  </div>
 </DemoCanvas>;
};
