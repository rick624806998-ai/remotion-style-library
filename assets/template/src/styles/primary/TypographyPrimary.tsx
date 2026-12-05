import React from 'react';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';

export const MovingType:React.FC<{word:string;x:number;y:number;size:number;color:string;age:number;vertical?:boolean;reverse?:boolean}>=({word,x,y,size,color,age,vertical=false,reverse=false})=><div style={{position:'absolute',left:x,top:y,color,fontWeight:900,fontSize:size,lineHeight:1.1,whiteSpace:'nowrap'}}>{[...word].map((char,i)=>{const t=age-(reverse?word.length-1-i:i)*2;return <span key={i} style={{display:vertical?'block':'inline-block',opacity:clamp01(t/4),transform:`translate(${(1-ease(t/8))*(reverse?-55:55)}px,${(1-ease(t/8))*42}px) rotate(${(1-ease(t/8))*(reverse?-9:9)}deg)`,height:vertical?size*1.13:undefined}}>{char}</span>;})}</div>;

/** Full editorial kinetic composition, rather than a large ordinary subtitle. */
export const TypographyPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,age,primary,isB,progress}=useDemo(plan,variant);if(!primary)return null;
 const phase=frame<85?0:frame<125?1:2;const phaseAge=frame-[60,85,125][phase];
 const first=['数字人','把话','省下'][phase],second=['帮你','说完','时间'][phase];const ink=isB?'#f6ecd1':'#173e38',accent=isB?'#eaaa79':'#ce694d';
 const mainX=isB?96:[80,280,80][phase],mainY=isB?250:[285,300,350][phase];
 const secondaryX=isB?440:phase===1?116:280,secondaryY=isB?660:790;const rule=ease((phaseAge-3)/12);
 return <DemoCanvas background={isB?'#173e38':'#eee4cc'}>
  <div style={{position:'absolute',left:isB?455:80,top:122,fontSize:28,letterSpacing:7,color:ink,opacity:.72}}>表达，交给数字人</div>
  <div style={{position:'absolute',left:isB?960:52,top:235,width:3,height:920,background:accent,transform:`scaleY(${ease(age/18)})`,transformOrigin:isB?'bottom':'top'}}/>
  <MovingType word={first} x={mainX} y={mainY} size={isB?190:202} color={ink} age={phaseAge} vertical={isB} reverse={isB}/>
  <div style={{position:'absolute',left:secondaryX-22,top:secondaryY+5,width:second.length*(isB?174:195)+50,height:isB?213:235,background:accent,transform:`scaleX(${rule})`,transformOrigin:isB?'right':'left'}}/>
  <MovingType word={second} x={secondaryX} y={secondaryY} size={isB?174:195} color={isB?'#173e38':'#fff4df'} age={phaseAge-3} reverse={!isB}/>
  <div style={{position:'absolute',left:isB?462:85,top:isB?1050:1090,width:isB?470:800,color:ink,fontSize:44,fontWeight:650,letterSpacing:5,opacity:clamp01((phaseAge-8)/8)}}>{['你的表达','每一句话','省下时间'][phase]}<span style={{display:'block',fontSize:29,marginTop:18,letterSpacing:7,opacity:.65}}>{phase===0?'不必每次亲自出镜':phase===1?'让话语完整落下':'留给自己的生活'}</span></div>
  <svg width="1080" height="1920" style={{position:'absolute',inset:0,pointerEvents:'none'}}>
   {[0,1,2,3,4,5].map(i=><line key={i} x1={isB?150+i*128:82} x2={isB?150+i*128:980} y1={isB?1403:1330+i*25} y2={isB?1510:1330+i*25} stroke={ink} strokeWidth={i===0?4:1} opacity={.12+(i===0?.38:0)}/>)}
   <line x1={80} x2={80+920*progress} y1="1450" y2="1450" stroke={accent} strokeWidth="9"/>
   <circle cx={80+920*progress} cy="1450" r="14" fill={accent}/>
  </svg>
  <div style={{position:'absolute',left:85,top:1504,fontSize:24,color:ink,letterSpacing:8,opacity:.65}}>字排在动，表达向前</div>
 </DemoCanvas>;
};
