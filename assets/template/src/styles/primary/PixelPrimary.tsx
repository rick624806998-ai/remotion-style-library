import React from 'react';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';
const C={navy:'#16243c',blue:'#293a55',mint:'#a8d0ad',cream:'#fff0c4',gold:'#e9bb63',coral:'#db806b',dark:'#172e35'};
const robot=['.......g........','......ggg.......','...gggggggggg...','..gwwwwwwwwwwg..','.gwwnwwwwwnwwwg.','.gwwnwwwwwnwwwg.','.gwwwwwwwwwwwwg.','.gwwwwnnnnwwwwg.','..gwwwwwwwwwwg..','...gggggggggg...','......gggg......','...gggggggggg...','..gggggggggggg..'];
const clock=['.....yyyyyy.....','...yywwwwwwyy...','..ywwwwnwwwwwy..','.ywwwwwnwwwwwwy.','.ywwwwwnwwwwwwy.','.ywwwwwnnnnwwwy.','.ywwwwwwwwwwwwy.','..ywwwwwwwwwwy..','...yywwwwwwyy...','.....yyyyyy.....'];
const palette:Record<string,string>={g:C.mint,w:C.cream,n:C.dark,y:C.gold};
const Sprite:React.FC<{rows:string[];x:number;y:number;unit:number;visibleRows?:number;blink?:boolean}>=({rows,x,y,unit,visibleRows=100,blink=false})=><g transform={`translate(${x},${y}) scale(${unit})`}>{rows.flatMap((r,j)=>j>=visibleRows?[]:[...r].map((c,i)=>c==='.'?null:<rect key={`${i}-${j}`} x={i} y={j} width={1} height={1} fill={blink&&(j===4||j===5)&&c==='n'?C.cream:palette[c]}/>))}</g>;
export const PixelPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const time=frame>=125,stepped=Math.floor(age/4),small=time;
 const actorX=small?(isB?43:7):(isB?26-Math.floor(age/10):5+Math.floor(age/8)),actorY=small?66:31+(stepped%2);
 const bubbleX=isB?3:34,bubbleY=isB?17:16;
 return <DemoCanvas background={C.navy}>
  <svg data-layout={scene.layout} width={1080} height={1620} viewBox="0 0 60 90" shapeRendering="crispEdges" style={{position:'absolute',inset:0,imageRendering:'pixelated'}}>
   <rect width={60} height={90} fill={C.navy}/>
   {Array.from({length:21},(_,i)=><g key={i}><rect x={(i*17+7)%60} y={9+((i*13)%65)} width={1} height={1} fill={i%3===0?C.gold:C.blue}/>{i%4===0&&<rect x={(i*17+8)%60} y={9+((i*13)%65)} width={1} height={1} fill={C.cream}/>}</g>)}
   {isB?<><path d="M10 32H49V73H12V63" stroke={C.blue} strokeWidth={8} fill="none"/><path d="M10 32H49V73H12V63" stroke={C.mint} strokeWidth={1} strokeDasharray="2 2" fill="none"/>{Array.from({length:10},(_,i)=><rect key={i} x={10+i*4} y={72} width={2} height={2} fill={(stepped+i)%5<2?C.gold:C.mint}/>)}</>:<><rect x={0} y={68} width={60} height={7} fill={C.blue}/>{Array.from({length:20},(_,i)=><g key={i}><rect x={i*3} y={68} width={2} height={1} fill={C.mint}/><rect x={i*3} y={72} width={2} height={1} fill={(i+stepped)%6<2?C.gold:'#51637b'}/></g>)}<path d="M10 64H44V48H52" fill="none" stroke={C.gold} strokeWidth={2} strokeDasharray="3 2" strokeDashoffset={-stepped}/></>}
   <g transform={`translate(${bubbleX},${bubbleY})`}>
    <path d="M2 0H20V2H22V12H18L15 16V12H2V10H0V2H2Z" fill={C.cream}/>
    {Array.from({length:6},(_,i)=><rect key={i} x={3+i*2.7} y={10} width={2} height={1} fill={i<=Math.floor(ease(age/45)*5)?C.coral:C.gold}/>)}
   </g>
   <Sprite rows={robot} x={actorX} y={actorY} unit={small?1:2} blink={Math.floor(frame/9)%5===0}/>
   {!small&&<><rect x={actorX+7} y={actorY+26} width={7} height={2+(stepped%2)} fill={C.mint}/><rect x={actorX+19} y={actorY+26} width={7} height={3-(stepped%2)} fill={C.mint}/></>}
   {time&&<Sprite rows={clock} x={isB?2:11} y={34} unit={3} visibleRows={Math.min(10,3+Math.floor((frame-125)/2))}/>}
   {Array.from({length:18},(_,i)=><rect key={i} x={4+i*3} y={80} width={2} height={3} fill={i<=Math.floor(clamp01(age/Math.max(1,scene.duration-1))*17)?C.gold:C.blue}/>)}
   <path d={isB?'M2 8V3H7 M53 3H58V8':'M2 8V3H7 M53 3H58V8'} stroke={C.mint} strokeWidth={1} fill="none"/>
  </svg>
  <div style={{position:'absolute',left:80,top:109,fontFamily:'StyleMono',fontSize:28,letterSpacing:5,color:C.gold}}>VOICE RUN / PIXEL WORLD</div>
  <div style={{position:'absolute',left:bubbleX*18+24,top:bubbleY*18+33,width:350,fontSize:time?47:54,fontWeight:850,textAlign:'center',color:C.dark}}>{time?'留点时间':age<32?'你的话':'把话说完'}</div>
  <div style={{position:'absolute',left:time?(isB?72:560):(isB?571:77),top:1348,width:time?450:(isB?420:730),fontSize:time?64:(isB?61:72),fontWeight:900,color:C.cream,lineHeight:1.15}}>{time?'省下时间':'数字人接力'}</div>
  <div style={{position:'absolute',left:80,top:1510,fontFamily:'StyleMono',fontSize:23,letterSpacing:4,color:C.mint}}>WORDS IN / VOICE OUT</div>
 </DemoCanvas>;
};
