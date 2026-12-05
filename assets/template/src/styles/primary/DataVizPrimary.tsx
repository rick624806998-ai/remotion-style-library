import React from 'react';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';
import {CAPTIONS} from '../../shared/content';

const TOTAL_MS=8480;
export const DataVizPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const now=frame*40,ink=isB?'#eaf2d8':'#244d41',muted=isB?'#9caf9d':'#6b8e7b',accent=isB?'#e7c77e':'#4f9976';
 const completed=CAPTIONS.filter(c=>c.endMs<=now).length;const axisY=isB?430:1435;
 return <DemoCanvas background={isB?'#193f34':'#f2efdf'}>
  <div style={{position:'absolute',left:76,top:120,color:ink,fontSize:62,fontWeight:750,letterSpacing:3}}>把表达，逐句展开</div>
  <div style={{position:'absolute',left:80,top:222,color:muted,fontSize:26,letterSpacing:3}}>每条字幕显示跨度 · 秒</div>
  <div style={{position:'absolute',left:80,top:isB?310:288,color:accent,fontSize:30,fontWeight:650}}>已完成 {completed} / {CAPTIONS.length} 条 <span style={{fontFamily:'StyleMono,StyleSans',fontSize:26,marginLeft:50}}>{(now/1000).toFixed(2)} / 8.48 秒</span></div>
  <svg width="1080" height="1920" style={{position:'absolute',inset:0}}>
   {!isB?[0,.5,1,1.5].map(v=><g key={v}><line x1={355+v*370} x2={355+v*370} y1="362" y2="1320" stroke={muted} opacity=".16"/><text x={355+v*370} y="345" textAnchor="middle" fontFamily="StyleMono" fontSize="22" fill={muted}>{v.toFixed(1)}</text></g>):[0,.5,1,1.5].map(v=><g key={v}><line x1="75" x2="988" y1={1180-v*430} y2={1180-v*430} stroke={muted} opacity=".2"/><text x="66" y={1186-v*430} textAnchor="end" fontFamily="StyleMono" fontSize="22" fill={muted}>{v.toFixed(1)}</text></g>)}
   {CAPTIONS.map((c,i)=>{const seconds=(c.endMs-c.startMs)/1000,draw=ease((age-i*1.6)/16),active=now>=c.startMs&&now<c.endMs,shown=clamp01((now-c.startMs)/(c.endMs-c.startMs));
    if(isB){const x=110+i*130,h=seconds*430*draw;return <g key={c.startMs}>
     <rect x={x} y={1180-h} width="70" height={h} rx="9" fill={muted} opacity=".25"/>
     <rect x={x} y={1180-h*shown} width="70" height={h*shown} rx="9" fill={accent} opacity={active?1:.66}/>
     {active&&<rect x={x-7} y={1180-h-7} width="84" height={h+14} rx="13" fill="none" stroke={accent} strokeWidth="3"/>}
     <text x={x+35} y={1159-h} textAnchor="middle" fill={ink} fontFamily="StyleMono" fontSize="27">{seconds.toFixed(2)}</text>
     <text x={x+35} y="1220" fill={active?accent:ink} fontSize="28" fontWeight={active?750:500} style={{writingMode:'vertical-rl'}}>{c.text}</text>
    </g>;}
    const y=395+i*128,w=seconds*370*draw;return <g key={c.startMs}>
     <text x="78" y={y+38} fill={active?accent:ink} fontSize="31" fontWeight={active?750:500}>{c.text}</text>
     <rect x="355" y={y} width={w} height="53" rx="9" fill={muted} opacity=".2"/>
     <rect x="355" y={y} width={w*shown} height="53" rx="9" fill={accent} opacity={active?1:.6}/>
     {active&&<circle cx={355+w*shown} cy={y+26.5} r="9" fill={ink}/>}
     <text x="996" y={y+38} textAnchor="end" fill={ink} fontFamily="StyleMono" fontSize="28">{seconds.toFixed(2)}</text>
    </g>;
   })}
   <line x1="80" x2="1000" y1={axisY} y2={axisY} stroke={muted} strokeWidth="2"/>
   {CAPTIONS.map((c,i)=><rect key={i} x={80+c.startMs/TOTAL_MS*920} y={axisY-9} width={(c.endMs-c.startMs)/TOTAL_MS*920} height="18" fill={accent} opacity={c.endMs<=now?.72:.24}/>)}
   <path d={`M${80+now/TOTAL_MS*920} ${axisY-29}v58`} stroke={ink} strokeWidth="4"/>
   <text x="80" y={axisY+62} fill={muted} fontFamily="StyleMono" fontSize="23">0.00</text><text x="1000" y={axisY+62} textAnchor="end" fill={muted} fontFamily="StyleMono" fontSize="23">8.48</text>
  </svg>
  <div style={{position:'absolute',left:80,top:isB?1455:1540,color:muted,fontSize:22,letterSpacing:2}}>来源：原片 Caption 起止时码相减；不表示节省时间或效率</div>
 </DemoCanvas>;
};
