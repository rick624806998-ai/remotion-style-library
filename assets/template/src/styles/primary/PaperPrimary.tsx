import React from 'react';
import {DemoCanvas,useDemo,ease,type StyleProps} from '../../shared/demo';
const TEAR='polygon(0 3%,9% 0,20% 3%,32% 0,45% 3%,59% 0,72% 3%,84% 0,97% 2%,100% 15%,98% 30%,100% 48%,98% 64%,100% 83%,97% 100%,83% 97%,69% 100%,56% 97%,41% 100%,26% 97%,12% 100%,1% 98%,3% 79%,0 61%,2% 43%,0 25%)';
const paperStyle=(color:string):React.CSSProperties=>({background:`repeating-linear-gradient(8deg,transparent 0px,transparent 8px,#44352005 9px,transparent 10px),${color}`,clipPath:TEAR});
const Slip:React.FC<{x:number;y:number;width:number;height:number;angle:number;color:string;children:React.ReactNode}>=({x,y,width,height,angle,color,children})=><div style={{position:'absolute',left:x,top:y,width,height,rotate:`${angle}deg`,filter:'drop-shadow(8px 12px 1px #142e252e)'}}><div style={{position:'absolute',inset:0,...paperStyle(color)}}/>{children}</div>;
export const PaperPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);if(!primary)return null;
 const step=Math.floor(age/3),wobble=(step%3-1)*.65,time=ease((frame-125)/15);
 const puppetX=isB?605:330,puppetY=isB?605:694,move=Math.floor(Math.sin(age/15)*3)*6;
 const stripX=isB?38:563,route=ease(age/65),clockX=isB?770:270;
 return <DemoCanvas background={isB?'#d9c7a4':'#243c34'}>
  <div data-layout={scene.layout} style={{position:'absolute',inset:0,backgroundImage:'repeating-linear-gradient(73deg,#ffffff04 0px,#ffffff04 2px,transparent 3px,transparent 11px)'}}/>
  <Slip x={isB?173:78} y={isB?244:276} width={isB?752:903} height={1040} angle={isB?-4:3} color="#b79265"><></></Slip>
  <div style={{position:'absolute',left:isB?196:95,top:309,width:isB?723:874,height:971,...paperStyle('#efe2c9'),rotate:isB?'-4deg':'3deg'}}/>
  <div style={{position:'absolute',left:puppetX-192+move,top:puppetY-260-time*115,width:390,height:638,rotate:`${(isB?5:-5)+wobble}deg`,scale:1-time*.16,filter:'drop-shadow(10px 14px 0 #1d3c2d35)'}}>
   <div style={{position:'absolute',left:40,top:0,width:310,height:297,background:'#98b8a2',clipPath:'polygon(12% 0,86% 3%,100% 18%,97% 88%,84% 100%,13% 97%,0 81%,3% 16%)'}}/>
   <div style={{position:'absolute',left:70,top:28,width:248,height:239,background:'#f9efd8',clipPath:'polygon(4% 0,95% 3%,100% 87%,83% 100%,6% 94%,0 12%)'}}/>
   {[0,1].map(i=><div key={i} style={{position:'absolute',left:121+i*117,top:104,width:20,height:43,background:'#274538',rotate:i?'3deg':'-5deg'}}/>)}
   <div style={{position:'absolute',left:140,top:197,width:105,height:17,background:'#c87b53',clipPath:'polygon(0 0,100% 0,82% 100%,15% 91%)'}}/>
   <div style={{position:'absolute',left:12,top:308,width:366,height:313,background:'#739984',clipPath:'polygon(25% 0,77% 3%,95% 25%,100% 96%,1% 100%,8% 24%)'}}/>
   <div style={{position:'absolute',left:57,top:334,width:280,height:237,background:'#bbccb3',clipPath:TEAR}}/>
   <div style={{position:'absolute',left:-60,top:365,width:102,height:193,background:'#e3bd91',rotate:`${-14+Math.sin(age/8)*9}deg`,clipPath:TEAR}}/>
   <div style={{position:'absolute',left:350,top:366,width:102,height:193,background:'#e3bd91',rotate:`${14-Math.sin(age/8)*9}deg`,clipPath:TEAR}}/>
  </div>
  <Slip x={stripX+(isB?1:-1)*(1-route)*85} y={isB?877:500} width={425} height={166} angle={(isB?-7:8)+wobble} color="#efb795"><div style={{position:'absolute',left:30,top:43,fontSize:59,fontWeight:850,color:'#2e483b'}}>你的话</div><div style={{position:'absolute',left:237,top:63,width:144,height:5,background:'#90563e',scale:`${.3+.7*route} 1`,transformOrigin:'left'}}/></Slip>
  <Slip x={isB?41:543} y={isB?1117:768} width={445} height={181} angle={(isB?5:-7)-wobble} color="#f9efd9"><div style={{position:'absolute',left:22,top:48,fontSize:58,fontWeight:850,color:'#344b3d'}}>交给数字人</div></Slip>
  <Slip x={isB?42:491} y={isB?336:1076} width={487} height={155} angle={(isB?-5:4)+wobble} color="#bdcfb2"><div style={{position:'absolute',left:25,top:39,fontSize:62,fontWeight:850,color:'#2d483a'}}>把话说完</div></Slip>
  {frame>=125&&<div style={{position:'absolute',left:clockX-157,top:1008-time*30,width:314,height:314,scale:.25+.75*time,rotate:`${(isB?-1:1)*(18+age*1.3)}deg`,filter:'drop-shadow(6px 9px 1px #21372b30)'}}>
   <div style={{position:'absolute',inset:0,background:'#edc97d',clipPath:'polygon(22% 0,77% 0,100% 23%,97% 78%,76% 100%,21% 99%,0 76%,2% 20%)'}}/><div style={{position:'absolute',inset:26,border:'3px dashed #426449',borderRadius:'48%',background:'#fff4d6'}}/><div style={{position:'absolute',left:151,top:70,width:10,height:93,background:'#35634e',transformOrigin:'50% 100%',rotate:`${-age*2}deg`}}/><div style={{position:'absolute',left:151,top:151,width:77,height:10,background:'#c98450'}}/>
  </div>}
  <div style={{position:'absolute',left:88,top:120,color:isB?'#284638':'#f5e9d1',fontFamily:'StyleSerif',fontSize:24,letterSpacing:5}}>PAPER VOICE / CUT & TELL</div>
  <div style={{position:'absolute',left:isB?102:135,top:1376,width:827,color:isB?'#2d493a':'#fff1d4',fontFamily:'StyleHand',fontSize:61,rotate:`${wobble*.6}deg`}}>{frame<125?'让表达轻松一点':'时间，留给自己'}</div>
  <div style={{position:'absolute',left:isB?763:146,top:248,width:143,height:52,rotate:isB?'9deg':'-10deg',background:'#c4a66caf',clipPath:TEAR}}/>
 </DemoCanvas>;
};
