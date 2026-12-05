import React from 'react';
import {Photo,useSupportScene,type StyleProps} from '../shared/content';
const TEAR='polygon(1% 3%,12% 0,25% 3%,39% 0,51% 3%,66% 0,79% 3%,90% 0,100% 4%,98% 20%,100% 37%,98% 54%,100% 75%,98% 97%,86% 100%,71% 97%,57% 100%,42% 97%,28% 100%,12% 97%,0 100%,2% 79%,0 60%,2% 42%,0 23%)';
const clamp=(n:number)=>Math.max(0,Math.min(1,n));
const Sheet:React.FC<{x:number;y:number;width:number;height:number;angle:number;age:number;delay?:number;color?:string;children:React.ReactNode}>=({x,y,width,height,angle,age,delay=0,color='#fbefd5',children})=>{
 const p=clamp((age-delay)/7),stop=Math.floor(age/4)%2;
 return <div style={{position:'absolute',left:x,top:y,width,height,rotate:`${angle+stop*.45}deg`,translate:`0 ${(1-p)*30}px`,opacity:p}}>
  <div style={{position:'absolute',inset:0,background:color,clipPath:TEAR,filter:'drop-shadow(4px 5px 1px #11251f66)'}}/>
  {children}<div style={{position:'absolute',left:width*.34,top:-3,width:width*.3,height:25,background:'#c9b581b3',clipPath:TEAR,rotate:`${-angle*1.4}deg`}}/>
 </div>;
};
export const PaperSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,visible}=useSupportScene(plan,variant);if(!visible||frame>=202)return null;
 const b=scene.layout.startsWith('b-'),age=frame-(scene.cueFrom??[2,30,64,132][index]),coffee=index===3&&frame>=160;
 const mainX=b?435:20,sideX=b?28:520,sgn=b?-1:1;
 return <div data-support-style="paper-demo" style={{position:'absolute',inset:0,width:920,height:440,color:'#354032',pointerEvents:'none'}}>
  <svg width={920} height={440} viewBox="0 0 920 440" style={{position:'absolute',inset:0}}><path d={b?'M548 358Q356 421 234 321':'M359 325Q503 414 695 344'} fill="none" stroke="#edb486" strokeWidth={7} strokeDasharray="8 11" strokeDashoffset={-age*1.8}/></svg>
  {coffee?<>
   <Sheet x={mainX+24} y={30} width={375} height={343} angle={-3*sgn} age={frame-160}>
    <div style={{position:'absolute',left:17,top:22,width:341,height:239,overflow:'hidden',clipPath:TEAR}}><Photo asset="detail" style={{width:341,height:239}}/></div>
    <div style={{position:'absolute',left:9,top:278,width:357,textAlign:'center',fontFamily:'StyleHand, StyleSans',fontSize:38}}>咖啡时间</div>
   </Sheet>
   <Sheet x={sideX-9} y={71} width={338} height={114} angle={4*sgn} age={age} delay={4} color="#d0ddbd"><div style={{position:'absolute',left:17,top:35,fontSize:39,fontWeight:750}}>省下的时间</div></Sheet>
   <Sheet x={sideX+10} y={211} width={359} height={154} angle={-4*sgn} age={age} delay={9}><div style={{position:'absolute',left:16,top:42,width:327,textAlign:'center',fontSize:52,fontWeight:850}}>喝杯咖啡</div></Sheet>
  </>:<>
   <Sheet x={mainX} y={56} width={423} height={278} angle={-3*sgn} age={age}>
    <div style={{position:'absolute',left:26,top:49,width:371,fontSize:index===2?61:67,fontWeight:850,lineHeight:1.28}}>{['不用','不用','数字人','省下的'][index]}<br/>{['露脸','背词','帮你说完','时间'][index]}</div>
    <div style={{position:'absolute',left:27,top:230,width:348,height:5,background:'#9cad86',scale:`${clamp((age-7)/10)} 1`,transformOrigin:b?'right':'left'}}/>
   </Sheet>
   <Sheet x={sideX} y={88} width={330} height={130} angle={4*sgn} age={age} delay={5} color="#d0ddbd"><div style={{position:'absolute',left:12,top:38,width:306,textAlign:'center',fontSize:43,fontWeight:750}}>{['自由表达','轻松开口','交给数字人','留给自己'][index]}</div></Sheet>
   <Sheet x={sideX+22} y={250} width={304} height={97} angle={-5*sgn} age={age} delay={10} color="#efbd98"><div style={{position:'absolute',left:15,top:25,width:274,textAlign:'center',fontFamily:'StyleHand, StyleSans',fontSize:34}}>{['镜头之外的表达','台词不用硬记','把话说完就好','任务完成 ✓'][index]}</div></Sheet>
  </>}
  <div style={{position:'absolute',left:b?454:39,top:389,fontSize:22,letterSpacing:4,color:'#fff5df',textShadow:'0 2px 3px #20392e'}}>PAPER NOTES / {['EXPRESSION','NO SCRIPT','AI VOICE',coffee?'COFFEE BREAK':'TIME FOR YOU'][index]}</div>
 </div>;
};
