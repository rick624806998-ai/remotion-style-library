import React from 'react';
import {ThreeCanvas} from '@remotion/three';
import {useVideoConfig} from 'remotion';
import {DemoCanvas,useDemo,ease,clamp01,type StyleProps} from '../../shared/demo';
import {ClockMesh,CoffeeCupMesh,VoiceWaveMesh,ClayMaterial} from '../ClayModels';

export const ThreeDPrimary:React.FC<StyleProps>=({plan,variant})=>{
 const {frame,scene,age,primary,isB}=useDemo(plan,variant);const {fps}=useVideoConfig();if(!primary)return null;
 const dir=isB?-1:1,coffee=frame>=160,swap=coffee?ease((frame-160)/19):0,depth=coffee?ease((frame-160)/37):0;
 const camX=dir*(3.7+Math.sin(age/32)*.65),camY=4.2,camZ=12.4-.65*ease(age/Math.max(1,scene.duration-1));
 const yaw=Math.atan2(camX,camZ),pitch=-Math.atan2(camY,Math.sqrt(camX*camX+camZ*camZ));
 const clockX=(-dir*.8)*(1-swap)+(-dir*2.65)*swap,clockY=.35+swap*.98;
 const cupX=dir*(2.8*(1-swap)+.48*swap),cupScale=.08+swap*1.48;
 return <DemoCanvas background="#efe0c7">
  <div data-layout={scene.layout} style={{position:'absolute',inset:0,background:'radial-gradient(ellipse at 50% 42%,#fff7e4 0,#eee0c6 58%,#d7c9af 100%)'}}/>
  <div style={{position:'absolute',left:88,top:111,width:904,textAlign:isB?'right':'left',fontFamily:'StyleSans',fontSize:77,fontWeight:800,lineHeight:1.2,color:'#355447'}}>{coffee?'去喝杯咖啡':'省下的时间'}</div>
  <div style={{position:'absolute',left:90,top:218,fontFamily:'StyleMono',fontSize:24,letterSpacing:5,color:'#aa7b4f'}}>LITTLE MOMENTS / REAL DEPTH</div>
  <ThreeCanvas width={1080} height={1320} camera={{position:[camX,camY,camZ],rotation:[pitch,yaw,0],fov:37,near:.1,far:70}} shadows gl={{alpha:true,antialias:true,premultipliedAlpha:true}} style={{position:'absolute',left:0,top:188,background:'transparent'}}>
   <ambientLight intensity={.65}/><hemisphereLight args={['#fff7df','#a7b8a4',1.25]}/>
   <directionalLight position={[-5,8,7]} intensity={3.8} color="#fff0cf" castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-camera-left={-7} shadow-camera-right={7} shadow-camera-top={7} shadow-camera-bottom={-7} shadow-normalBias={.035}/>
   <directionalLight position={[6,3,3]} intensity={1.65} color="#d8eeff"/><directionalLight position={[0,6,-4]} intensity={1.6} color="#ffe4bd"/>
   <mesh receiveShadow rotation={[-Math.PI/2,0,0]} position={[0,-1.95,0]}><planeGeometry args={[30,30]}/><ClayMaterial color="#eadcc2" roughness={.95}/></mesh>
   <mesh receiveShadow castShadow position={[0,-1.86,0]}><cylinderGeometry args={[3.65,3.8,.16,64]}/><ClayMaterial color="#b4c6ac" roughness={.72}/></mesh>
   <group position={[clockX,clockY,swap*-1.15]} scale={1.6-swap*1.06} rotation={[.04,dir*(.17+Math.sin(age/17)*.22),dir*(Math.sin(age/25)*.05)]}><ClockMesh frame={frame*2.8}/></group>
   {coffee&&<group position={[cupX,-.2+Math.sin(frame/11)*.035,.4+depth*1.3]} scale={cupScale} rotation={[frame>191?Math.sin((frame-191)/9)*.035:0,dir*(.12+Math.sin(age/23)*.16),Math.sin(frame/21)*.018]}><CoffeeCupMesh time={frame/fps}/></group>}
   <group position={[dir*(coffee?-2.5:2.2),-1.03,.72]} scale={coffee?.65:.9} rotation={[0,dir*-.15,0]}><VoiceWaveMesh frame={frame}/></group>
   {[0,1,2].map(i=><group key={i} position={[Math.cos(age/32+i*2.1)*(2.6+.15*i),-.7+Math.sin(age/25+i)*.15,Math.sin(age/32+i*2.1)*2.2]} rotation={[.3,age/35+i,.4]}><mesh castShadow><boxGeometry args={[.23,.23,.23]}/><ClayMaterial color={i===0?'#e5b67c':i===1?'#8fbda8':'#f1e3be'}/></mesh></group>)}
  </ThreeCanvas>
  <div style={{position:'absolute',left:isB?94:518,top:1375,width:463,fontFamily:'StyleSans',fontSize:47,fontWeight:650,color:'#47654f',textAlign:isB?'left':'right'}}>时间留给自己</div>
  <div style={{position:'absolute',left:91,top:1490,width:896,height:2,background:'#a1b59a',scale:`${.3+.7*clamp01(age/Math.max(1,scene.duration-1))} 1`,transformOrigin:isB?'right':'left'}}/>
 </DemoCanvas>;
};
