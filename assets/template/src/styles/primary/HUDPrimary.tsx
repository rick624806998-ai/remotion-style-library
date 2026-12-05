import React from 'react';
import {DemoCanvas,useDemo,type StyleProps} from '../../shared/demo';
const CYAN='#89eee6',INK='#071a22',MUTED='#4e999c',CORAL='#ffab7f';
export const HUDPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const time=frame>=125,cx=isB?358:540,cy=isB?813:827,r=isB?302:345;
 const scan=-290+((age*8)%580),rot=age*.75*(isB?-1:1);
 const wave=Array.from({length:65},(_,i)=>{const a=25+56*(.5+.5*Math.sin(i*.71+age*.27))*(.5+.5*Math.sin(i*.23-age*.11));return `${100+i*13.75},${1400+Math.sin(i*.64+age*.36)*a}`;}).join(' ');
 return <DemoCanvas background={INK}>
  <svg data-layout={scene.layout} width={1080} height={1920} viewBox="0 0 1080 1920" style={{position:'absolute',inset:0}}>
   {Array.from({length:20},(_,i)=><path key={'v'+i} d={`M${i*60} 0V1920`} stroke="#17333d" strokeWidth={1}/>)}
   {Array.from({length:33},(_,i)=><path key={'h'+i} d={`M0 ${i*60}H1080`} stroke="#17333d" strokeWidth={1}/>)}
   <path d="M50 130V75H105M975 75H1030V130M50 1495V1550H105M975 1550H1030V1495" fill="none" stroke={CYAN} strokeWidth={5}/>
   <g transform={`translate(${cx},${cy})`}>
    <circle r={r+24} stroke={MUTED} strokeWidth={1} fill="#0b2730"/>
    <circle r={r} stroke={CYAN} strokeWidth={3} fill="none" strokeDasharray="150 16 22 16" transform={`rotate(${rot})`}/>
    <circle r={r-25} stroke={MUTED} strokeWidth={1} fill="none" strokeDasharray="3 15" transform={`rotate(${-rot*.7})`}/>
    <circle r={r-48} stroke={CYAN} strokeWidth={12} fill="none" strokeDasharray="160 1600" transform={`rotate(${-90+rot*1.8})`}/>
    {Array.from({length:12},(_,i)=><path key={i} d={`M0 ${-r-15}V${-r-41}`} stroke={i%3===0?CYAN:MUTED} strokeWidth={i%3===0?5:2} transform={`rotate(${i*30})`}/>)}
    {!time?<g transform={`scale(${isB?.82:1})`} fill="none" stroke={CYAN} strokeWidth={2}>
     <path d="M-131 -215L0 -258L131 -215L178 -112L157 67L88 201L0 246L-88 201L-157 67L-178 -112Z M-131 -215L-66 -85L0 -258L66 -85L131 -215 M-178 -112L-66 -85L0 -112L66 -85L178 -112 M-157 67L-66 -85L-84 75L0 115L84 75L66 -85L157 67 M-88 201L-84 75L0 246L84 75L88 201 M-84 75L0 -112L84 75 M-127 -23L-62 -32M62 -32L127 -23M-48 151Q0 175 48 151"/>
     {[-128,-64,0,64,128].map((x,i)=><circle key={i} cx={x} cy={i%2?-85:65} r={5+Math.sin(age/5+i)*2} fill={CYAN}/>)}
    </g>:<g fill="none" stroke={CYAN} strokeWidth={8} strokeLinecap="round"><circle r={196}/><path d="M0 0V-150" transform={`rotate(${age*3})`}/><path d="M0 0L103 47" transform={`rotate(${age*.7})`}/><circle r={9} fill={CYAN}/></g>}
    <path d={`M${-r+35} ${scan}H${r-35}`} stroke={CORAL} strokeWidth={3}/><circle cx={Math.sqrt(Math.max(0,(r-30)**2-scan**2))} cy={scan} r={7} fill={CORAL}/>
    <path d={`M${-r-55} 0H${-r+20}M${r-20} 0H${r+55}M0 ${-r-55}V${-r+20}M0 ${r-20}V${r+55}`} stroke={CYAN} strokeWidth={3}/>
   </g>
   {isB?<g fill="none" stroke={MUTED} strokeWidth={2}><path d="M738 558H980V1126H738Z M758 620H956 M758 778H956 M758 936H956"/>{[0,1,2].map(i=><g key={i}><circle cx={783} cy={684+i*157} r={10} fill={CYAN}/><path d={`M810 ${684+i*157}H${845+(age*3+i*45)%102}`} stroke={CYAN} strokeWidth={8}/></g>)}</g>:<g fill="none" stroke={MUTED} strokeWidth={2}><path d="M150 1184H392L425 1140M930 1184H688L655 1140"/><circle cx={150} cy={1184} r={7} fill={CYAN}/><circle cx={930} cy={1184} r={7} fill={CYAN}/></g>}
   <path d="M90 1320H990M90 1480H990" stroke={MUTED} strokeWidth={1}/>
   <polyline points={wave} stroke={CYAN} strokeWidth={4} fill="none"/>
   <path d={`M${90+(age*11)%900} 1315V1485`} stroke={CORAL} strokeWidth={2}/>
  </svg>
  <div style={{position:'absolute',left:88,top:143,fontFamily:'StyleMono',fontSize:24,letterSpacing:6,color:CYAN}}>VOICE ROUTE / MOTION SYSTEM</div>
  <div style={{position:'absolute',left:isB?87:112,top:248,fontSize:isB?99:111,lineHeight:1.2,fontWeight:750,letterSpacing:1,color:'#e2fffa'}}>{time?<>时间<br/>留给自己</>:<>表达交给<br/>数字人</>}</div>
  {isB&&<div style={{position:'absolute',left:759,top:573,color:CYAN,fontFamily:'StyleMono',fontSize:23,letterSpacing:2,lineHeight:6.8}}>INPUT<br/>ROUTE<br/>VOICE</div>}
  <div style={{position:'absolute',left:95,top:1240,fontFamily:'StyleMono',color:CORAL,fontSize:24,letterSpacing:4}}>{time?'TIME / PERSONAL':'SPEECH / EXPRESSION'}</div>
  <div style={{position:'absolute',left:95,top:1520,color:MUTED,fontSize:22,letterSpacing:4}}>动态波形为视觉演示</div>
 </DemoCanvas>;
};
