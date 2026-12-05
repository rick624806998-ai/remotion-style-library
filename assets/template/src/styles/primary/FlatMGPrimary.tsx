import React from 'react';
import {DemoCanvas,useDemo,type StyleProps} from '../../shared/demo';
const BLUE='#3350ed',CREAM='#fff5dc',YELLOW='#ffd340',CORAL='#ff715a',MINT='#91e3bc';
export const FlatMGPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const time=frame>=125,cx=isB?674:540,cy=isB?831:825;
 const mouth=14+Math.sin(age*.58)*8,shift=(age*10)%260;
 return <DemoCanvas background={isB?YELLOW:BLUE}>
  <svg data-layout={scene.layout} width={1080} height={1920} viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}>
   {isB?<><path d="M1080 410Q645 367 437 913T0 1530V1920H1080Z" fill={BLUE}/><circle cx={118} cy={1050} r={215} fill={CORAL}/></>:<><circle cx={-90} cy={1085} r={390} fill={CORAL}/><path d="M1080 420Q829 558 1007 935T846 1532H1080Z" fill={MINT}/></>}
   <g transform={`translate(${cx},${cy}) rotate(${Math.sin(age/19)*2})`}>
    <rect x={-312} y={-277} width={624} height={585} rx={115} fill={isB?CREAM:YELLOW}/>
    <rect x={-282} y={-247} width={564} height={525} rx={94} fill={isB?MINT:CREAM}/>
    <circle cy={-54} r={188} fill={BLUE}/>
    {!time?<g fill={CREAM}><rect x={-99} y={-115} width={40} height={59} rx={20}/><rect x={59} y={-115} width={40} height={59} rx={20}/><rect x={-70} y={13-mouth/2} width={140} height={mouth} rx={mouth/2}/></g>:<g stroke={CREAM} strokeWidth={17} strokeLinecap="round"><path d="M0 -57V-167" transform={`rotate(${age*3})`}/><path d="M0 -57L75 -12" transform={`rotate(${age*.65})`}/></g>}
    <g transform={`translate(0,${220+Math.sin(age/9)*5})`}><rect x={-125} y={-20} width={250} height={36} rx={18} fill={BLUE}/>{[0,1,2].map(i=><circle key={i} cx={-66+i*66} cy={-2} r={7+Math.sin(age/4-i)*2} fill={MINT}/>)}</g>
   </g>
   <g transform={`translate(${isB?-120:0},0)`}>
    <path d={isB?'M235 600V912Q235 1010 338 1010H462':'M73 701H158Q224 701 224 591V555'} fill="none" stroke={CREAM} strokeWidth={18} strokeLinecap="round"/>
    {[0,1,2].map(i=><g key={i} transform={`translate(${isB?180:78},${isB?610+i*112:570+i*112})`}><rect width={153} height={74} rx={37} fill={i===1?CORAL:MINT}/><path d="M35 37H116M98 23L116 37L98 51" fill="none" stroke={BLUE} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"/></g>)}
   </g>
   <g transform={`translate(${isB?110:790},${isB?1245:1160}) rotate(${isB?-8:7})`}>
    <rect width={290} height={154} rx={36} fill={CORAL}/><path d="M48 44H241M48 77H213M48 110H169" stroke={CREAM} strokeWidth={17} strokeLinecap="round"/>
   </g>
   <path d={isB?'M560 1257Q778 1402 935 1177':'M315 1212Q439 1386 724 1274'} stroke={YELLOW} strokeWidth={22} strokeLinecap="round" fill="none"/>
   {[0,1,2,3].map(i=><g key={i} transform={`translate(${isB?480+i*140:120+i*140},${(isB?1430:1480)+Math.sin((age-i*7)/8)*14})`}><circle r={18+i*3} fill={i%2?CORAL:MINT}/></g>)}
   <g transform={`translate(${isB?975:880},${356+Math.sin(age/12)*18}) rotate(${age*2})`}><path d="M0 -47L12 -12L47 0L12 12L0 47L-12 12L-47 0L-12 -12Z" fill={isB?BLUE:YELLOW}/></g>
   <g transform={`translate(${shift-180},1535)`}><path d="M0 0H1580" stroke={isB?MINT:CREAM} strokeWidth={6} strokeDasharray="70 60"/></g>
  </svg>
  <div style={{position:'absolute',left:85,top:130,color:isB?BLUE:CREAM,fontSize:23,letterSpacing:7,fontWeight:700}}>FLAT MOTION / DIGITAL HUMAN</div>
  <div style={{position:'absolute',left:isB?79:94,top:227,width:isB?700:890,fontSize:isB?111:126,lineHeight:1.16,fontWeight:950,letterSpacing:-5,color:isB?BLUE:CREAM,transform:`translateY(${Math.sin(age/16)*4}px)`}}>{time?<>时间<br/>留给自己</>:<>数字人<br/>接棒开口</>}</div>
  <div style={{position:'absolute',left:isB?88:228,top:isB?1120:1360,color:CREAM,fontSize:isB?64:67,fontWeight:900,letterSpacing:1,transform:`translateX(${Math.sin(age/14)*7}px)`}}>{time?'轻松一点':'把话说完'}</div>
  <div style={{position:'absolute',left:90,top:1580,color:isB?CREAM:'#c7d0ff',fontSize:22,letterSpacing:5}}>VECTOR / SHAPE / FLOW</div>
 </DemoCanvas>;
};
