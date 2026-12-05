import React from 'react';
import {spring,useVideoConfig} from 'remotion';
import {useSupportScene,type StyleProps} from '../shared/content';

const INK='#244b44',MINT='#8bd0ad',YELLOW='#ffda76',CORAL='#ef896b',CREAM='#fff2d0';
const Mark:React.FC<{index:number;phase:number;coffee:boolean}>=({index,phase,coffee})=><svg viewBox="0 0 280 280" width={280} height={280}>
 <circle cx={140} cy={140} r={125} fill={index%2?YELLOW:MINT}/>
 {index===0&&<><rect x={50} y={95} width={134} height={103} rx={22} fill={INK}/><path d="M184 117L236 87V207L184 176Z" fill={INK}/><circle cx={113} cy={147} r={35} fill={CREAM}/><circle cx={113} cy={147} r={17} fill={MINT}/><path d="M65 65L222 221" stroke={CORAL} strokeWidth={17} strokeLinecap="round"/></>}
 {index===1&&<><rect x={77} y={41} width={132} height={192} rx={13} fill={CREAM}/>{[0,1,2,3].map(i=><rect key={i} x={98} y={83+i*33} width={90-i*7} height={9} rx={4} fill={INK}/>)}<path d="M65 212L218 64" stroke={CORAL} strokeWidth={15} strokeLinecap="round"/></>}
 {index===2&&<><rect x={57} y={74} width={167} height={143} rx={36} fill={CREAM}/><path d="M140 74V43" stroke={INK} strokeWidth={9}/><circle cx={140} cy={39} r={12} fill={CORAL}/><circle cx={105} cy={130} r={10} fill={INK}/><circle cx={176} cy={130} r={10} fill={INK}/><path d="M106 170Q140 194 174 170" fill="none" stroke={INK} strokeWidth={8} strokeLinecap="round"/><path d="M42 109V169M238 109V169" stroke={CORAL} strokeWidth={13} strokeLinecap="round"/></>}
 {index===3&&!coffee&&<><circle cx={140} cy={140} r={82} fill={CREAM}/><circle cx={140} cy={140} r={65} fill="none" stroke={INK} strokeWidth={7}/><path d="M140 91V140L177 161" fill="none" stroke={INK} strokeWidth={10} strokeLinecap="round"/><circle cx={140} cy={140} r={8} fill={CORAL}/><path d="M188 204L211 225L250 174" fill="none" stroke={CORAL} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round"/></>}
 {index===3&&coffee&&<><path d="M189 102Q249 90 243 149Q239 178 191 171" fill="none" stroke={CREAM} strokeWidth={19}/><path d="M54 97H201L183 216Q130 235 72 215Z" fill={CREAM}/><ellipse cx={128} cy={98} rx={73} ry={24} fill={INK}/><ellipse cx={128} cy={97} rx={58} ry={15} fill="#a47755"/><path d={`M99 ${63+phase}Q79 39 100 19 M158 ${63-phase}Q181 38 159 17`} fill="none" stroke={CREAM} strokeWidth={9} strokeLinecap="round"/></>}
</svg>;

export const FlatMGSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,visible}=useSupportScene(plan,variant);const {fps}=useVideoConfig();
 if(!visible||frame>=202)return null;
 const b=scene.layout.startsWith('b-'),age=frame-(scene.cueFrom??[2,30,64,132][index]);
 const pop=spring({frame:age,fps,config:{damping:16,stiffness:190}}),p=Math.max(0,Math.min(1,(age-5)/10));
 const iconX=b?596:24,textX=b?38:368,coffee=index===3&&frame>=160;
 const title=['不用露脸','不用背词','数字人代说',coffee?'喝杯咖啡':'省下时间'][index];
 const sub=['表达，自由一点','开口，轻松一点','把你想说的话说完','时间，留给自己'][index];
 const pills=[['镜头自由','轻松表达'],['不用背词','轻松开口'],['交给数字人','把话说完'],['省下时间',coffee?'咖啡时刻':'留给自己']][index];
 return <div data-support-style="flat-mg-demo" style={{position:'absolute',inset:0,width:920,height:440,pointerEvents:'none'}}>
  <svg width={920} height={440} viewBox="0 0 920 440" style={{position:'absolute',inset:0}}>
   <path d={b?'M598 197H539Q518 197 518 234V327H210':'M305 197H365Q386 197 386 234V327H700'} fill="none" stroke={MINT} strokeWidth={10} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-p}/>
   {[0,1,2].map(i=><circle key={i} cx={(b?512:358)+(b?-1:1)*(24+i*24)} cy={197} r={5+(i===Math.floor(age/4)%3?4:0)} fill={i===1?YELLOW:CORAL}/>)}
   <rect x={b?846:28} y={29} width={27} height={27} rx={5} fill={CORAL} transform={`rotate(${age*2},${b?859.5:41.5},42.5)`}/>
   <circle cx={b?555:335} cy={74+Math.sin(frame/7)*6} r={13} fill={YELLOW}/>
  </svg>
  <div style={{position:'absolute',left:iconX,top:46,width:280,height:280,scale:pop,rotate:`${(b?1:-1)*(1-pop)*9}deg`}}><Mark index={index} phase={Math.sin(frame/6)*5} coffee={coffee}/></div>
  <div style={{position:'absolute',left:textX,top:83,width:490,translate:`${(b?-1:1)*(1-p)*28}px 0px`,opacity:p}}>
   <div style={{display:'inline-block',padding:'4px 14px 9px',borderRadius:12,background:CREAM,color:INK,fontSize:64,fontWeight:900,lineHeight:1.25,boxShadow:`8px 8px 0 ${index%2?MINT:CORAL}`}}>{title}</div>
   <div style={{marginTop:23,fontSize:34,fontWeight:700,color:CREAM,textShadow:'0 2px 5px #183d32'}}>{sub}</div>
  </div>
  {pills.map((label,i)=><div key={label} style={{position:'absolute',left:(b?[360,85]:[350,625])[i],top:342,width:245,height:57,display:'flex',alignItems:'center',justifyContent:'center',borderRadius:i?28:8,background:i?YELLOW:MINT,color:INK,fontSize:30,fontWeight:850,scale:Math.max(0,Math.min(1,(age-8-i*3)/6))}}>{label}</div>)}
 </div>;
};
