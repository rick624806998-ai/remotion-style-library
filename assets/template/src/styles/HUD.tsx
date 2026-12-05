import React from 'react';
import {interpolate} from 'remotion';
import {useSupportScene,FONT,type StyleProps} from '../shared/content';
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const MiniSpeechGlyph:React.FC<{index:number;frame:number;reverse:boolean}>=({index,frame,reverse})=><svg width="220" height="220" viewBox="0 0 220 220" style={{display:'block'}}>
 <circle cx="110" cy="110" r="91" stroke="currentColor" fill="none" strokeWidth="1" opacity=".3" strokeDasharray="5 9" transform={`rotate(${(reverse?-1:1)*frame*1.3} 110 110)`}/>
 <path d="M26 63V26H63 M157 26H194V63 M26 157V194H63 M157 194H194V157" stroke="currentColor" fill="none" strokeWidth="3"/>
 {index===0?<><rect x="58" y="72" width="104" height="76" rx="12" stroke="currentColor" fill="none" strokeWidth="4"/><circle cx="110" cy="110" r="25" stroke="currentColor" fill="none" strokeWidth="4"/><path d="M49 55L174 170" stroke="currentColor" strokeWidth="7" strokeLinecap="round"/></>:index===1?<><rect x="69" y="49" width="82" height="123" rx="7" fill="none" stroke="currentColor" strokeWidth="3"/><path d="M84 79H137 M84 101H137 M84 123H125" stroke="currentColor" strokeWidth="4"/><path d="M126 151L137 161L161 134" stroke="currentColor" fill="none" strokeWidth="5"/></>:index===2?<><path d="M53 65Q53 50 70 50H153Q170 50 170 67V128Q170 144 153 144H108L81 164V144H68Q53 144 53 127Z" fill="none" stroke="currentColor" strokeWidth="3"/>{[-2,-1,0,1,2].map((i)=><rect key={i} x={105+i*16} y={94-15*(.6+.4*Math.sin(frame/5+i))} width="7" height={30*(.6+.4*Math.sin(frame/5+i))} rx="3" fill="currentColor"/>)}</>:<><path d="M74 77H147L139 166H82Z M67 74H155 M82 61H139" fill="none" stroke="currentColor" strokeWidth="4"/><path d="M91 52Q83 37 92 23 M124 52Q116 37 125 23" fill="none" stroke="currentColor" strokeWidth="3"/></>}
 <path d={`M30 ${40+frame%46*3}H190`} stroke="currentColor" strokeWidth="3" opacity=".22"/>
</svg>;
export const HUDSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,box,visible}=useSupportScene(plan,variant);if(!visible)return null;
 const alt=scene.layout.startsWith('b-');const w=box.width;const t=frame-(scene.cueFrom??[2,30,64,132][index]);const coffee=index===3&&frame>=160;
 const color=coffee?'#ffcd8d':'#8fe7df';const glyphX=alt?w-252:30;const textX=alt?35:290;const textW=w-325;const title=['免露脸','免背词','数字人代说',coffee?'咖啡时间':'时间留给自己'][index];const route=['想法','数字人','完整表达'];
 const line=interpolate(t,[0,11],[0,1],clamp);
 return <div data-assist-style="hud" style={{position:'relative',width:w,height:440,fontFamily:FONT,color,pointerEvents:'none'}}>
  <div style={{position:'absolute',inset:'14px 6px 20px',background:'rgba(5,26,31,.76)',clipPath:'polygon(0 18px,18px 0,calc(100% - 28px) 0,100% 28px,100% calc(100% - 18px),calc(100% - 18px) 100%,18px 100%,0 calc(100% - 18px))',borderBottom:`2px solid ${color}`}}/>
  <svg width={w} height="440" style={{position:'absolute',inset:0}}><path d={`M8 66V34L29 14H${w-46}L${w-8} 52V365L${w-38} 415H30L8 390V310`} fill="none" stroke={color} strokeWidth="2" opacity=".7"/><path d={`M20 286H${w-20}`} stroke={color} opacity=".3" strokeDasharray="7 11"/></svg>
  <div style={{position:'absolute',left:26,top:30,fontSize:20,letterSpacing:4,color:'#c2fff0'}}>语音任务 / 辅助示意</div>
  <div style={{position:'absolute',left:glyphX,top:66}}><MiniSpeechGlyph index={index===3&&!coffee?2:index} frame={frame} reverse={alt}/></div>
  <div style={{position:'absolute',left:textX,top:83,width:textW}}>
   <div style={{fontSize:w<800?40:49,fontWeight:750,letterSpacing:2,lineHeight:1.2}}>{title}</div>
   <div style={{fontSize:22,color:'#d7eae5',marginTop:19,letterSpacing:3}}>{['镜头之外 · 也能表达','台词交给数字人','让你的话被完整说出',coffee?'去喝杯咖啡':'省下的时间'][index]}</div>
   <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:8,marginTop:30}}>{route.map((x,i)=><React.Fragment key={x}><div style={{fontSize:20,padding:'7px 9px',border:`1px solid ${color}`,background:i===1?'#8fe7df22':'transparent',whiteSpace:'nowrap'}}>{x}</div>{i<2?<span style={{opacity:line,fontSize:23}}>→</span>:null}</React.Fragment>)}</div>
  </div>
  <div style={{position:'absolute',left:35,top:306,fontSize:18,letterSpacing:4,opacity:.7}}>语音路径</div>
  <svg width={w-70} height="76" style={{position:'absolute',left:35,top:333}}>{Array.from({length:43},(_,i)=>{const h=8+45*(.5+.5*Math.sin((alt?-frame:frame)/6+i*.62));return <rect key={i} x={i*(w-78)/43} y={35-h/2} width={Math.max(4,(w-78)/43-8)} height={h} rx="2" fill={color} opacity={.25+.65*line}/>;})}<path d={`M0 68H${(w-70)*line}`} stroke={color} strokeWidth="2"/><circle cx={((frame*(alt?-7:7))%(w-70)+(w-70))%(w-70)} cy="68" r="5" fill="#fff4ce"/></svg>
 </div>;
};
