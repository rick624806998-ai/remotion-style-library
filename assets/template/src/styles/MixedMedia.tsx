import React from 'react';
import {Photo,useSupportScene,type StyleProps} from '../shared/content';
const CREAM='#fff2d9',CORAL='#ed9c77';
const clamp=(n:number)=>Math.max(0,Math.min(1,n));
const Film:React.FC<{x:number;y:number;width:number;height:number;angle:number;age:number;photo?:boolean;children?:React.ReactNode}>=({x,y,width,height,angle,age,photo=false,children})=><div style={{position:'absolute',left:x,top:y,width,height,rotate:`${angle}deg`,opacity:clamp(age/7),translate:`0 ${(1-clamp(age/10))*22}px`,background:'#182523bd',boxShadow:'4px 6px 0 #09181366',border:'2px solid #efe6d0',boxSizing:'border-box'}}>
 <div style={{position:'absolute',left:14,top:24,width:width-32,height:height-50,overflow:'hidden',clipPath:`inset(0 ${(1-clamp((age-2)/10))*100}% 0 0)`}}>{photo&&<Photo asset="detail" style={{width:width-32,height:height-50}}/>}{children}</div>
 {[0,1].map(row=><div key={row} style={{position:'absolute',left:10,top:row?height-18:6,display:'flex',gap:10}}>{Array.from({length:Math.floor((width-20)/31)},(_,i)=><div key={i} style={{width:20,height:9,background:'#ede5ce',opacity:.8}}/>)}</div>)}
</div>;
export const MixedMediaSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,visible}=useSupportScene(plan,variant);if(!visible||frame>=202)return null;
 const b=scene.layout.startsWith('b-'),age=frame-(scene.cueFrom??[2,30,64,132][index]),coffee=index===3&&frame>=160;
 const mainX=b?447:22,textX=b?20:498;
 return <div data-support-style="mixed-media-demo" style={{position:'absolute',inset:0,width:920,height:440,pointerEvents:'none',color:CREAM}}>
  {coffee?<>
   <Film x={mainX+30} y={30} width={383} height={316} angle={b?3:-3} age={frame-160} photo/>
   <Film x={b?333:284} y={185} width={221} height={178} angle={b?-5:5} age={frame-164} photo/>
   <div style={{position:'absolute',left:textX,top:88,width:400,opacity:clamp((frame-165)/7)}}>
    <div style={{fontFamily:'StyleMono',fontSize:25,letterSpacing:4,color:CORAL}}>COFFEE BREAK</div>
    <div style={{marginTop:18,fontSize:60,fontWeight:850,lineHeight:1.3}}>喝杯咖啡</div>
    <div style={{marginTop:14,fontFamily:'StyleHand, StyleSans',fontSize:36}}>时间留给自己</div>
   </div>
  </>:<>
   <Film x={mainX+24} y={44} width={402} height={289} angle={b?2:-2} age={age}>
    <div style={{position:'absolute',left:17,top:23,fontFamily:'StyleMono',fontSize:22,letterSpacing:3,color:CORAL}}>{['OFF CAMERA','NO SCRIPT','AI VOICE','TIME FOR YOU'][index]}</div>
    <div style={{position:'absolute',left:15,top:70,fontSize:54,fontWeight:850,lineHeight:1.25}}>{['不用露脸','不用背词','把话说完','省下时间'][index]}</div>
    <svg width={340} height={65} viewBox="0 0 340 65" style={{position:'absolute',left:16,top:158}}>{Array.from({length:27},(_,i)=><path key={i} d={`M${i*12} ${32-(6+Math.abs(Math.sin((frame+i*2)/7))*21)}V${32+(6+Math.abs(Math.sin((frame+i*2)/7))*21)}`} stroke={i%5===0?CORAL:CREAM} strokeWidth={3}/>)}</svg>
   </Film>
   <div style={{position:'absolute',left:textX,top:95,width:390,opacity:clamp((age-6)/7),translate:`${(b?-1:1)*(1-clamp((age-6)/9))*28}px 0px`}}>
    <div style={{fontFamily:'StyleMono',fontSize:23,letterSpacing:4,color:CORAL}}>{['EXPRESSION','LIGHTER SPEECH','YOUR WORDS','TASK COMPLETE'][index]}</div>
    <div style={{marginTop:21,fontSize:index===2?56:60,fontWeight:850,lineHeight:1.25}}>{['自由表达','轻松开口','交给数字人','留给自己'][index]}</div>
    <div style={{marginTop:16,fontFamily:'StyleHand, StyleSans',fontSize:35}}>{['镜头之外的声音','把话说得轻松一点','你想说的，它来表达','不用把时间花在背词上'][index]}</div>
   </div>
  </>}
  <svg width={920} height={440} viewBox="0 0 920 440" style={{position:'absolute',inset:0}}>
   <path d="M16 67V18H77 M843 18H904V67 M16 357V406H77 M843 406H904V357" fill="none" stroke={CREAM} strokeWidth={2}/>
   <path d={b?'M864 377H731':'M56 377H189'} stroke={CORAL} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-clamp((age-8)/14)}/>
   <circle cx={b?820:100} cy={24} r={5} fill={CORAL} opacity={.55+Math.sin(frame/5)*.35}/>
  </svg>
  <div style={{position:'absolute',left:b?50:572,top:377,fontFamily:'StyleMono',fontSize:20,letterSpacing:3,color:CREAM}}>DETAIL / {coffee?'COFFEE':'EXPRESSION'}</div>
 </div>;
};
