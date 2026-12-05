import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {interpolate,useVideoConfig} from 'remotion';
import {useSupportScene,FONT,type StyleProps} from '../shared/content';
import {CameraOffMesh,ScriptCardMesh,VoiceAvatarMesh,CoffeeCupMesh,ClockMesh,VoiceWaveMesh} from './ClayModels';
const clamp={extrapolateLeft:'clamp',extrapolateRight:'clamp'} as const;
/** Genuine lit 3D on an alpha support canvas; no source video or independent background. */
export const ThreeDSample:React.FC<StyleProps>=({plan,variant})=>{
 const {fps}=useVideoConfig();const {frame,index,scene,box,visible}=useSupportScene(plan,variant);if(!visible)return null;
 const alt=scene.layout.startsWith('b-');const dir=alt?-1:1;const w=box.width;const t=frame-(scene.cueFrom??[2,30,64,132][index]);const coffee=index===3&&frame>=160;
 const modelX=(alt?1:-1)*w/(4*78);const reveal=interpolate(t,[0,8],[.83,1],clamp);const title=['不用露脸','不用背词','数字人',coffee?'喝杯咖啡':'省下时间'][index];const note=['自由表达','轻松开口','帮你把话说完',coffee?'时间留给自己':'留点时间给自己'][index];const textX=alt?32:w*.51;
 return <div data-assist-style="three-d" style={{position:'relative',width:w,height:440,pointerEvents:'none'}}>
  <ThreeCanvas width={w} height={440} orthographic camera={{position:[0,2.3,8],rotation:[-Math.atan(2.3/8),0,0],zoom:78,near:.1,far:40}} shadows gl={{alpha:true,antialias:true,premultipliedAlpha:true}} style={{position:'absolute',left:0,top:0,background:'transparent'}}>
   <ambientLight intensity={.45}/><hemisphereLight args={['#fff4dd','#7d9c98',1.1]}/><directionalLight position={[-3,5,5]} intensity={3} color="#fff0d5" castShadow shadow-mapSize-width={512} shadow-mapSize-height={512}/><directionalLight position={[4,1,3]} intensity={1.25} color="#d5eaff"/><directionalLight position={[1,4,-4]} intensity={1.9} color="#ffe4bf"/>
   <mesh receiveShadow rotation={[-Math.PI/2,0,0]} position={[modelX,-1.65,0]}><planeGeometry args={[4.6,3]}/><shadowMaterial transparent opacity={.2}/></mesh>
   <group position={[modelX,-.04+Math.sin(frame/14)*.08,0]} rotation={[0,dir*(.2+Math.sin(frame/24)*.2),Math.sin(frame/29)*.025]} scale={reveal}>
    {index===0?<group scale={1.2}><CameraOffMesh/></group>:index===1?<group scale={1.1}><ScriptCardMesh/></group>:index===2?<group scale={1.15}><VoiceAvatarMesh frame={frame} bubbleSide={alt?-1:1}/></group>:coffee?<group scale={1.08} position={[0,-.12,0]}><CoffeeCupMesh time={frame/fps}/></group>:<group scale={1.18}><ClockMesh frame={frame}/></group>}
   </group>
   <group position={[modelX+(alt?-1.62:1.62),-1.05,.35]} scale={.6}><VoiceWaveMesh frame={frame}/></group>
  </ThreeCanvas>
  <div style={{position:'absolute',left:textX,top:68,width:w*.46-35,fontFamily:FONT,color:'#fff5e3',textShadow:'0 3px 7px #142529a8'}}>
   <div style={{fontSize:22,letterSpacing:5,color:'#ffe2b4',marginBottom:23}}>立体语音搭档</div>
   <div style={{fontSize:w<800?64:78,fontWeight:850,lineHeight:1.3,whiteSpace:'nowrap',transform:`translateX(${interpolate(t,[0,9],[alt?-20:20,0],clamp)}px)`}}>{title}</div>
   <div style={{fontSize:w<800?32:39,fontWeight:550,marginTop:13,letterSpacing:2}}>{note}</div>
   <div style={{marginTop:28,height:4,width:Math.min(280,w*.35),background:'#efc292',transform:`scaleX(${interpolate(t,[0,12],[0,1],clamp)})`,transformOrigin:alt?'right':'left'}}/>
   <div style={{fontSize:20,marginTop:15,letterSpacing:3,opacity:.82}}>想法 · 代说 · 表达</div>
  </div>
 </div>;
};
