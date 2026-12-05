import React from 'react';
import {useSupportScene,type StyleProps} from '../shared/content';
const CREAM='#fff5df',RED='#f3a081',MINT='#c5e2b8';
const clamp=(n:number)=>Math.max(0,Math.min(1,n));
const Pen:React.FC<{d:string;p:number;color?:string;width?:number}>=({d,p,color=CREAM,width=5})=><path d={d} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1-clamp(p)}/>;
const Drawing:React.FC<{index:number;p:number;frame:number;coffee:boolean}>=({index:i,p,frame,coffee})=><svg viewBox="0 0 300 300" width={300} height={300}>
 {i===0&&<><Pen d="M34 94L207 89L211 218L30 225Z M210 114L268 78L272 220L213 189 M73 89L95 52L156 54L181 91" p={p}/><Pen d="M109 128C150 108 177 159 146 183C107 207 81 150 109 128Z" p={p}/><Pen d="M48 63L248 244 M247 57L44 243" p={clamp((p-.25)/.75)} color={RED} width={7}/></>}
 {i===1&&<><Pen d="M69 43L222 37L231 242L63 247Z M94 86L194 81 M94 125L200 119 M94 165L191 159 M94 205L178 199" p={p}/><Pen d="M48 230L247 59" p={clamp((p-.3)/.7)} color={RED} width={8}/><Pen d="M239 252L274 214 M252 259L281 237" p={p} color={MINT}/></>}
 {i===2&&<><Pen d="M79 82L189 77Q215 82 214 109L218 207Q211 232 184 230L80 236Q54 227 56 200L52 110Q56 85 79 82Z M90 122L90 141 M180 118L180 138 M100 185Q134 211 173 181 M131 55L130 25 M116 23L145 23 M85 240L66 263L207 260L185 237" p={p}/><Pen d={`M237 112L${259+Math.sin(frame/4)*4} 112 M238 153L${278+Math.sin(frame/4)*6} 153 M238 193L260 193`} p={p} color={RED}/></>}
 {i===3&&!coffee&&<><Pen d="M148 50C269 47 266 247 145 251C23 256 22 55 148 50Z M151 43L150 25 M150 258L151 275 M48 153L30 153 M249 152L269 153 M149 92L149 153L192 179" p={p}/><Pen d="M190 226L212 247L270 184" p={p} color={RED} width={8}/></>}
 {i===3&&coffee&&<><Pen d="M74 115Q141 95 209 115L190 246Q140 265 94 244Z M79 118Q144 139 206 118 M207 139Q264 131 252 183Q241 213 201 201 M222 149Q246 145 239 169Q233 190 205 185" p={p}/><Pen d={`M110 ${84+Math.sin(frame/7)*5}C86 59 134 50 111 25 M167 ${82-Math.sin(frame/7)*5}C142 57 188 47 166 19 M80 270Q142 281 211 269`} p={clamp((p-.2)/.8)} color={RED}/></>}
</svg>;
export const DoodleSample:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,index,scene,visible}=useSupportScene(plan,variant);if(!visible||frame>=202)return null;
 const b=scene.layout.startsWith('b-'),age=frame-(scene.cueFrom??[2,30,64,132][index]),p=clamp(age/11),q=clamp((age-3)/6);
 const iconX=b?595:15,textX=b?36:365,coffee=index===3&&frame>=160;
 const main=['免露脸','免背词','数字人',coffee?'咖啡时间':'省下时间'][index],sub=['自由表达','轻松开口','帮你把话说完','把时间留给自己'][index];
 return <div data-support-style="doodle-demo" style={{position:'absolute',inset:0,width:920,height:440,color:CREAM,pointerEvents:'none',filter:'drop-shadow(1px 2px 2px #142219bb)'}}>
  <div style={{position:'absolute',left:iconX,top:53,rotate:`${(b?1:-1)*Math.sin(frame/13)*1.1}deg`}}><Drawing index={index} p={index===3&&coffee?clamp((frame-160)/9):p} frame={frame} coffee={coffee}/></div>
  <svg width={920} height={440} viewBox="0 0 920 440" style={{position:'absolute',inset:0}}>
   <Pen d={b?'M607 273Q552 330 482 290L505 324 M482 290L518 284':'M307 255Q350 308 400 276L366 283 M400 276L393 309'} p={q} color={RED} width={6}/>
   <g transform={`translate(${textX},62)`}><Pen d="M5 101C-12 26 82 5 211 13C345 1 503 41 483 111C481 182 331 190 203 183C64 190 6 161 5 101Z" p={q} color={MINT} width={4}/><Pen d="M45 252Q214 274 425 247 M52 263Q211 281 401 259" p={clamp((age-13)/10)} color={RED} width={5}/></g>
   {[0,1,2].map(i=><g key={i} transform={`translate(${[b?530:332,b?480:820,b?58:865][i]},${[44,345,35][i]}) rotate(${frame*(i===1?-1:1)})`}><Pen d="M0 -13L4 -4L14 0L4 4L0 15L-4 4L-13 0L-4 -4Z" p={clamp((age-7-i*2)/7)} color={i===1?MINT:CREAM} width={3}/></g>)}
  </svg>
  <div style={{position:'absolute',left:textX+20,top:107,width:440,textAlign:'center',fontFamily:'StyleHand, StyleSans',fontSize:index===3?67:78,lineHeight:1.2,opacity:q,textShadow:'1px 2px 2px #0b1c15,0 0 3px #0b1c15'}}>{main}</div>
  <div style={{position:'absolute',left:textX+25,top:274,width:435,textAlign:'center',fontFamily:'StyleHand, StyleSans',fontSize:43,lineHeight:1.25,opacity:clamp((age-5)/6),textShadow:'1px 2px 2px #0b1c15,0 0 3px #0b1c15'}}>{sub}</div>
  <div style={{position:'absolute',left:b?45:378,top:371,fontFamily:'StyleHand, StyleSans',fontSize:25,color:MINT,opacity:clamp((age-8)/8),textShadow:'1px 2px 2px #0b1c15'}}>{['镜头之外，也能表达','台词，交给数字人','你想说的 · 它来表达','省下的时间，自己安排'][index]}</div>
 </div>;
};
