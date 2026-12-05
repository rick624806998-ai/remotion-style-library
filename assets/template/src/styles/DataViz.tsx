import React from 'react';
import {interpolate} from 'remotion';
import {useSupportScene,FONT,type StyleProps} from '../shared/content';
const labels=['免露脸','免背词','数字人','喝咖啡'];const notes=['镜头之外','轻松开口','把话说完','留点时间'];
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
export const ProcessNode:React.FC<{x:number;y:number;index:number;active:boolean;done:boolean;frame:number}>=({x,y,index,active,done,frame})=><div style={{position:'absolute',left:x,top:y,width:145,textAlign:'center',color:active?'#154f44':done?'#4a7e6c':'#8a9d91'}}>
 <div style={{position:'relative',margin:'0 auto 12px',width:52,height:52,borderRadius:active?16:26,border:`2px solid ${active?'#237963':done?'#80a48f':'#b7c5bb'}`,display:'grid',placeItems:'center',background:active?'#bcdfc7':'#f5f2e7',fontFamily:'StyleMono,StyleSans',fontSize:24,fontWeight:650,transform:`scale(${active?1+.035*Math.sin(frame/5):1})`}}>{done?'✓':index+1}</div>
 <div style={{fontSize:31,fontWeight:active?800:550,whiteSpace:'nowrap'}}>{index===3&&frame<160?'留时间':labels[index]}</div><div style={{fontSize:20,marginTop:7,letterSpacing:2,opacity:.8}}>{notes[index]}</div>
</div>;
/** A semantic process; step numbers are positions, never a performance metric. */
export const DataVizSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,box,visible}=useSupportScene(plan,variant);if(!visible)return null;
 const alt=scene.layout.startsWith('b-');const w=box.width;const t=frame-(scene.cueFrom??[2,30,64,132][index]);
 const gap=(w-170)/3;const xs=alt?[45,w-205,w-205,45]:[12,12+gap,12+gap*2,12+gap*3];const ys=alt?[86,86,244,244]:[142,142,142,142];
 const points=xs.map((x,i)=>[x+72,ys[i]+26]);const current=['不用露脸','不用背词','数字人把话说完',frame<160?'省下的时间':'去喝杯咖啡'][index];
 const routeProgress=interpolate(t,[0,14],[0,1],clamp);
 const paths=points.slice(1).map((p,i)=>{const prev=points[i];return alt&&i===1?`M${prev[0]} ${prev[1]}H${w-28}V${p[1]}H${p[0]}`:`M${prev[0]} ${prev[1]}L${p[0]} ${p[1]}`;});
 return <div data-assist-style="data-viz" style={{position:'relative',width:w,height:440,fontFamily:FONT,pointerEvents:'none'}}>
  <div style={{position:'absolute',inset:'16px 4px 16px',background:'rgba(250,247,234,.94)',border:'1px solid #b3c6b2',borderRadius:alt?8:24,boxShadow:'0 8px 20px #14251f18'}}/>
  <div style={{position:'absolute',left:28,top:30,fontSize:27,fontWeight:750,color:'#234f43',letterSpacing:3}}>表达流程</div>
  <div style={{position:'absolute',right:30,top:37,fontSize:18,color:'#698b78',letterSpacing:2}}>按口播语义逐项点亮</div>
  <svg width={w} height="440" style={{position:'absolute',inset:0}}>{paths.map((d,i)=><React.Fragment key={i}><path d={d} fill="none" stroke="#b8c9b9" strokeWidth="3" strokeDasharray="4 8"/><path d={d} stroke={i<index?'#559a79':'#c4d1c3'} strokeWidth={i<index?5:2} fill="none" pathLength="1" strokeDasharray="1" strokeDashoffset={i<index?1-routeProgress:0}/></React.Fragment>)}<circle cx={points[index][0]} cy={points[index][1]} r={31+3*Math.sin(frame/7)} fill="none" stroke="#358367" strokeWidth="2" opacity=".3"/></svg>
  {labels.map((_,i)=><ProcessNode key={i} x={xs[i]} y={ys[i]} index={i} active={i===index} done={i<index} frame={frame}/>)}
  {!alt?<div style={{position:'absolute',left:28,right:28,top:335,display:'flex',justifyContent:'space-between',alignItems:'center',paddingTop:16,borderTop:'1px solid #bdd0bf',color:'#245d4c'}}><span style={{fontSize:35,fontWeight:750}}>{current}</span><span style={{fontSize:21,letterSpacing:3}}>想法 → 完整表达</span></div>:<div style={{position:'absolute',left:w/2-108,top:194,width:216,textAlign:'center',fontSize:21,fontWeight:650,color:'#2c6e57',background:'#d7e7d2',padding:'5px 0',borderRadius:18}}>你的话，交给数字人</div>}
 </div>;
};
