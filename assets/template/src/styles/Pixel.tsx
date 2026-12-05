import React from 'react';
import {useSupportScene,type StyleProps} from '../shared/content';
const P:Record<string,string>={n:'#1b2e36',w:'#fff0c8',y:'#edc96f',g:'#b6dbb7',r:'#e89572',c:'#ae8056',d:'#4e4438'};
const SPRITES={
 camera:['....nnnnnnnn....','..nnwwwwwwwwnn..','.nwwwwwwwwwwwwn.','nwwwwwwwwwwwwwwn','nwwwwnnnnwwwwwwn','nwwwnwwwwnwwwwwn','nwwwnwwwwnwwwwwn','nwwwwnnnnwwwwwwn','nwwwwwwwwwwwwwwn','.nnnnnnnnnnnnnn.'],
 script:['..wwwwwwwww..','..wnnnnnnnw..','..wwwwwwwww..','..wnnnnnnnw..','..wwwwwwwww..','..wnnnnnnnw..','..wwwwwwwww..','..wnnnnnnnw..','..wwwwwwwww..','..wwwwwwwww..','..wwwwwwwww..'],
 avatar:['.......g........','......ggg.......','...gggggggggg...','..gwwwwwwwwwwg..','.gwwnwwwwwnwwwg.','.gwwnwwwwwnwwwg.','.gwwwwwwwwwwwwg.','.gwwwwnnnnwwwwg.','..gwwwwwwwwwwg..','...gggggggggg...','......gggg......','...gggggggggg...','..gggggggggggg..'],
 coffee:['....ww...ww.......','...ww...ww........','....ww...ww.......','..................','..dddddddddddd....','..ccccccccccccdddd','..ccccccccccccd..d','..ccccwwwwccccd..d','..ccccwwwwccccdddd','..cccccccccccc....','...cccccccccc.....','....dddddddd......'],
 time:['.....yyyyyy.....','...yywwwwwwyy...','..ywwwwnwwwwwy..','.ywwwwwnwwwwwwy.','.ywwwwwnwwwwwwy.','.ywwwwwnnnnwwwy.','.ywwwwwwwwwwwwy.','..ywwwwwwwwwwy..','...yywwwwwwyy...','.....yyyyyy.....']
};
type Kind=keyof typeof SPRITES;
const Sprite:React.FC<{kind:Kind;x:number;y:number}>=({kind,x,y})=>{const rows=SPRITES[kind],w=Math.max(...rows.map(r=>r.length));return <svg viewBox={`0 0 ${w} ${rows.length}`} width={w*17} height={rows.length*17} shapeRendering="crispEdges" style={{position:'absolute',left:x,top:y,imageRendering:'pixelated',filter:'drop-shadow(7px 7px 0 #172c2ba8)'}}>{rows.flatMap((r,j)=>[...r].map((c,i)=>c==='.'?null:<rect key={`${i}-${j}`} x={i} y={j} width={1} height={1} fill={P[c]}/>))}</svg>};
const clamp=(n:number)=>Math.max(0,Math.min(1,n));
export const PixelSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,visible}=useSupportScene(plan,variant);if(!visible||frame>=202)return null;
 const b=scene.layout.startsWith('b-'),age=frame-(scene.cueFrom??[2,30,64,132][index]),coffee=index===3&&frame>=160;
 const kind:Kind=index===3?(coffee?'coffee':'time'):(['camera','script','avatar'] as const)[index];
 const x=b?581:35,textX=b?24:385,jog=(Math.floor(age/4)%3-1)*8;
 const main=['免露脸','免背词','数字人',coffee?'咖啡时间':'省下时间'][index],sub=['自由表达','轻松开口','把话说完','留给自己'][index];
 const ticks=Math.floor(clamp(age/(index===3?65:index===2?48:23))*19);
 return <div data-support-style="pixel-demo" style={{position:'absolute',inset:0,width:920,height:440,pointerEvents:'none'}}>
  <div style={{position:'absolute',left:x-13,top:46,width:326,height:257,background:'#1b2e363f',clipPath:'polygon(0 12%,12% 12%,12% 0,88% 0,88% 12%,100% 12%,100% 88%,88% 88%,88% 100%,12% 100%,12% 88%,0 88%)'}}/>
  <Sprite kind={kind} x={x+jog} y={index===2?54:72+Math.floor(age/5)%2*8}/>
  {index<2&&<div style={{position:'absolute',left:x+jog+7,top:156,width:238,height:18,background:P.r,rotate:'-37deg'}}/>}
  <div style={{position:'absolute',left:textX,top:65,width:484,height:221,background:'#1b2e36de',border:`6px solid ${P.w}`,boxShadow:`8px 8px 0 ${P.g}`,boxSizing:'border-box',clipPath:`inset(0 ${b?0:(1-clamp(age/6))*100}% 0 ${b?(1-clamp(age/6))*100:0}%)`}}>
   <div style={{position:'absolute',left:24,top:24,fontFamily:'StyleMono, StyleSans',fontSize:22,color:P.g,letterSpacing:2}}>{['FACE / OFF','SCRIPT / OFF','AVATAR / ON',coffee?'COFFEE / BREAK':'TASK / DONE'][index]}</div>
   <div style={{position:'absolute',left:24,top:69,fontSize:index===3&&coffee?57:64,fontWeight:900,color:P.w,lineHeight:1.1}}>{main}</div>
   <div style={{position:'absolute',left:27,top:153,fontSize:34,fontWeight:700,color:P.y}}>{sub}</div>
  </div>
  <svg width={920} height={440} viewBox="0 0 920 440" shapeRendering="crispEdges" style={{position:'absolute',inset:0}}>
   <path d={b?'M564 183H530V329H159':'M342 183H374V329H766'} fill="none" stroke={P.g} strokeWidth={9}/>
   <rect x={37} y={350} width={848} height={47} fill={P.n}/>{Array.from({length:19},(_,i)=><rect key={i} x={48+(b?18-i:i)*44} y={361} width={32} height={24} fill={i<=ticks?(index===3&&coffee?P.y:P.g):'#38524f'}/>)}
   {[0,1,2,3].map(i=><g key={i} transform={`translate(${b?515-i*112:400+i*112},318)`}><rect x={0} y={0} width={12} height={12} fill={P.y}/><rect x={12} y={-12} width={12} height={12} fill={Math.floor(age/5)%4===i?P.w:P.n}/></g>)}
  </svg>
 </div>;
};
