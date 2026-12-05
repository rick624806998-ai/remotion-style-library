import React from 'react';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';

export const QuietClockCup:React.FC<{x:number;y:number;age:number;coffeeAge:number;color:string;accent:string;reverse:boolean}>=({x,y,age,coffeeAge,color,accent,reverse})=>{
 const coffee=ease(coffeeAge/10),sign=reverse?-1:1;
 return <g transform={`translate(${x},${y})`}>
  <circle r="282" fill="none" stroke={color} strokeWidth="1.5" opacity=".19"/>
  <circle r="259" fill="none" stroke={color} strokeWidth="2" opacity=".52"/>
  <circle r="282" fill="none" stroke={accent} strokeWidth="4" strokeDasharray="230 1542" transform={`rotate(${-100+sign*age*1.9})`}/>
  {Array.from({length:12},(_,i)=><line key={i} x1="0" y1="-230" x2="0" y2="-244" stroke={color} strokeWidth={i%3===0?3:1.5} opacity={.6} transform={`rotate(${i*30})`}/>)}
  <g opacity={1-coffee}>
   <line x1="0" y1="16" x2="0" y2="-175" stroke={color} strokeWidth="5" strokeLinecap="round" transform={`rotate(${sign*(age*2.2+25)})`}/>
   <line x1="0" y1="10" x2="0" y2="-112" stroke={accent} strokeWidth="7" strokeLinecap="round" transform={`rotate(${110-sign*age*.6})`}/>
   <circle r="9" fill={color}/>
  </g>
  <g opacity={coffee} transform={`translate(0,${28*(1-coffee)})`}>
   <path d="M-100 -70H85V85Q85 119 52 119H-67Q-100 119-100 85Z M86 -45H111Q157 -45 157 6Q157 57 85 57 M-121 146H132" fill="none" stroke={color} strokeWidth="5" strokeLinejoin="round" strokeLinecap="round"/>
   {[-55,0,55].map((px,i)=><path key={px} d={`M${px} -105Q${px-18} ${-136+Math.sin(age/8+i)*6} ${px} -161Q${px+18} -183 ${px} -207`} fill="none" stroke={accent} strokeWidth="3" opacity={.5+.3*Math.sin(age/9+i)}/>) }
  </g>
 </g>;
};

export const MinimalPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,age,primary,isB,progress}=useDemo(plan,variant);if(!primary)return null;
 const coffee=frame>=160,closing=frame>=191;const ink=isB?'#f0ead8':'#253f3c',accent=isB?'#e2bc83':'#a27d4a';const phaseAge=frame-(closing?191:coffee?160:125);
 const x=isB?420:540,y=isB?685:885;const title=closing?'不好吗？':coffee?'去喝杯咖啡':'省下的时间';
 return <DemoCanvas background={isB?'#243d3a':'#f1ede2'}>
  <div style={{position:'absolute',left:90,top:135,color:ink,fontSize:26,letterSpacing:6,opacity:.68}}>把时间，留给自己</div>
  <div style={{position:'absolute',left:isB?940:92,top:192,width:2,height:isB?1250:1090,background:ink,opacity:.18}}/>
  <div style={{position:'absolute',left:isB?180:94,top:isB?1120:300,width:isB?770:890,textAlign:isB?'right':'left',color:ink}}>
   <div style={{overflow:'hidden',clipPath:`inset(0 ${isB?0:(1-ease(phaseAge/9))*100}% 0 ${isB?(1-ease(phaseAge/9))*100:0}%)`,fontSize:92,lineHeight:1.3,fontWeight:500,letterSpacing:4,whiteSpace:'nowrap',transform:`translateY(${(1-ease(phaseAge/9))*18}px)`}}>{title}</div>
   <div style={{fontSize:31,marginTop:22,letterSpacing:7,opacity:.65}}>{coffee?'留一点生活的余裕':'原来的话，照样说完'}</div>
  </div>
  <svg width="1080" height="1920" style={{position:'absolute',inset:0}}><QuietClockCup x={x} y={y} age={age} coffeeAge={frame-160} color={ink} accent={accent} reverse={isB}/>
   <line x1="92" x2="952" y1="1440" y2="1440" stroke={ink} strokeWidth="1" opacity=".25"/>
   <line x1={isB?952-860*progress:92} x2={isB?952:92+860*progress} y1="1440" y2="1440" stroke={accent} strokeWidth="4"/>
   <rect x={92+860*progress-5} y="1435" width="10" height="10" fill={accent} transform={`rotate(45 ${92+860*progress} 1440)`}/>
  </svg>
  <div style={{position:'absolute',left:92,top:1481,fontSize:24,color:ink,opacity:.65,letterSpacing:7}}>少一点忙乱，多一点从容</div>
  <div style={{position:'absolute',left:isB?805:875,top:196,width:36,height:2,background:accent,transform:`scaleX(${clamp01(age/12)})`}}/>
 </DemoCanvas>;
};
