/** Pure lit meshes for the transparent template-demo support canvas; no scene or video. */
import React,{useMemo} from 'react';
import * as THREE from 'three';

export const ClayMaterial:React.FC<{color:string;opacity?:number;roughness?:number;metalness?:number}>=({color,opacity=1,roughness=.43,metalness=.03})=><meshStandardMaterial color={color} roughness={roughness} metalness={metalness} transparent={opacity<1} opacity={opacity}/>;
export const ClayTube:React.FC<{points:THREE.Vector3[];radius:number;color:string;opacity?:number}>=({points,radius,color,opacity=1})=>{
 const geometry=useMemo(()=>new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points),28,radius,10,false),[points,radius]);
 return <mesh geometry={geometry} castShadow={opacity===1} receiveShadow><ClayMaterial color={color} opacity={opacity}/></mesh>;
};
const SMILE=[new THREE.Vector3(-.19,0,0),new THREE.Vector3(0,-.11,.025),new THREE.Vector3(.19,0,0)];
const STEAM=[[-.48,.1],[.04,0],[.49,.15]].map(([x,y])=>[new THREE.Vector3(x,1.23+y,0),new THREE.Vector3(x-.1,1.52+y,.03),new THREE.Vector3(x+.1,1.82+y,0),new THREE.Vector3(x,2.05+y,.02)]);

export const CoffeeCupMesh:React.FC<{time:number}>=({time})=><group rotation={[0,-.18+Math.sin(time*1.5)*.08,0]}>
 <mesh castShadow receiveShadow><cylinderGeometry args={[.83,.64,1.9,48]}/><ClayMaterial color="#343e3f"/></mesh>
 <mesh position={[0,-.12,0]} castShadow><cylinderGeometry args={[.8,.73,.76,48]}/><ClayMaterial color="#e8c99e"/></mesh>
 <mesh position={[0,1.0,0]} castShadow><cylinderGeometry args={[.94,.91,.15,48]}/><ClayMaterial color="#293335" roughness={.25} metalness={.22}/></mesh>
 <mesh position={[0,1.12,0]} castShadow><cylinderGeometry args={[.78,.88,.15,48]}/><ClayMaterial color="#424c4c"/></mesh>
 <mesh position={[0,1.19,0]} rotation={[-Math.PI/2,0,0]} castShadow><torusGeometry args={[.76,.045,10,48]}/><ClayMaterial color="#293335"/></mesh>
 <mesh position={[0,1.205,.53]} scale={[1,.12,1]}><sphereGeometry args={[.14,20,10]}/><ClayMaterial color="#152022"/></mesh>
 <mesh position={[-.21,-.07,.79]}><sphereGeometry args={[.045,16,12]}/><ClayMaterial color="#493428"/></mesh><mesh position={[.21,-.07,.79]}><sphereGeometry args={[.045,16,12]}/><ClayMaterial color="#493428"/></mesh>
 <group position={[0,-.21,.79]}><ClayTube points={SMILE} radius={.025} color="#493428"/></group>
 <group position={[0,Math.sin(time*1.9)*.06,0]}>{STEAM.map((points,i)=><ClayTube key={i} points={points} radius={.04} color="#fff8e9" opacity={.72}/>)}</group>
</group>;

export const VoiceWaveMesh:React.FC<{frame:number}>=({frame})=><group>{[-2,-1,0,1,2].map((i)=><mesh key={i} position={[i*.26,0,0]} castShadow><capsuleGeometry args={[.06,.15+.5*(.5+.5*Math.sin(frame/5+i)),6,14]}/><ClayMaterial color={i===0?'#f2c695':'#b5ddc8'} roughness={.3}/></mesh>)}</group>;

export const ClockMesh:React.FC<{frame:number}>=({frame})=><group rotation={[0,-.12,0]}>
 <mesh rotation={[Math.PI/2,0,0]} castShadow receiveShadow><cylinderGeometry args={[1.25,1.25,.25,64]}/><ClayMaterial color="#8ebfb0"/></mesh>
 <mesh position={[0,0,.17]} rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[1.08,1.08,.12,64]}/><ClayMaterial color="#fff0d6" roughness={.6}/></mesh>
 {[0,1,2,3].map(i=><mesh key={i} position={[Math.sin(i*Math.PI/2)*.84,Math.cos(i*Math.PI/2)*.84,.25]} rotation={[0,0,-i*Math.PI/2]}><boxGeometry args={[.045,.16,.035]}/><ClayMaterial color="#6b806f"/></mesh>)}
 <group position={[0,0,.29]} rotation={[0,0,-.65-Math.sin(frame/50)*.12]}><mesh position={[0,.32,0]}><capsuleGeometry args={[.045,.55,6,14]}/><ClayMaterial color="#3a6c60"/></mesh></group>
 <group position={[0,0,.33]} rotation={[0,0,1.65]}><mesh position={[0,.21,0]}><capsuleGeometry args={[.05,.32,6,14]}/><ClayMaterial color="#c98b5c"/></mesh></group>
 <mesh position={[0,0,.38]}><sphereGeometry args={[.085,18,14]}/><ClayMaterial color="#3a6c60"/></mesh>
</group>;

export const CameraOffMesh:React.FC=()=><group rotation={[0,-.13,-.07]}>
 <mesh castShadow receiveShadow><boxGeometry args={[2.35,1.55,.55]}/><ClayMaterial color="#8ebfb6"/></mesh>
 <mesh position={[-.6,.91,0]} castShadow><boxGeometry args={[.68,.3,.4]}/><ClayMaterial color="#75a69d"/></mesh>
 <mesh position={[0,0,.39]} rotation={[Math.PI/2,0,0]} castShadow><cylinderGeometry args={[.58,.58,.31,40]}/><ClayMaterial color="#25484d"/></mesh>
 <mesh position={[0,0,.57]} rotation={[Math.PI/2,0,0]}><cylinderGeometry args={[.39,.39,.08,40]}/><ClayMaterial color="#699ca1"/></mesh>
 <mesh position={[0,0,.73]} rotation={[0,0,-.76]} castShadow><capsuleGeometry args={[.11,2.45,8,18]}/><ClayMaterial color="#ed7961"/></mesh>
</group>;

export const ScriptCardMesh:React.FC=()=><group rotation={[.02,-.16,.07]}>
 <mesh castShadow receiveShadow><boxGeometry args={[2.25,2.75,.18]}/><ClayMaterial color="#fff2d8"/></mesh>
 {[0,1,2,3].map(i=><mesh key={i} position={[-.05,.72-i*.39,.13]} rotation={[0,0,Math.PI/2]}><capsuleGeometry args={[.055,i===3?1.05:1.55,6,14]}/><ClayMaterial color={i===0?'#dd9b65':'#c2b49b'}/></mesh>)}
 <group position={[.75,-.95,.29]} rotation={[0,0,-.1]}><mesh rotation={[0,0,.68]} position={[-.14,-.04,0]} castShadow><capsuleGeometry args={[.09,.42,6,14]}/><ClayMaterial color="#5ca38c"/></mesh><mesh rotation={[0,0,-.69]} position={[.19,.12,0]} castShadow><capsuleGeometry args={[.09,.86,6,14]}/><ClayMaterial color="#5ca38c"/></mesh></group>
</group>;

export const VoiceAvatarMesh:React.FC<{frame:number;bubbleSide?:-1|1}>=({frame,bubbleSide=1})=><group rotation={[0,Math.sin(frame/35)*.12,0]}>
 <mesh position={[0,-.92,0]} castShadow receiveShadow><capsuleGeometry args={[.62,.56,10,28]}/><ClayMaterial color="#77b7a5"/></mesh>
 <mesh position={[0,.2,0]} scale={[1,1,.8]} castShadow receiveShadow><sphereGeometry args={[.88,36,24]}/><ClayMaterial color="#9bd0bc"/></mesh>
 {[-1,1].map(side=><mesh key={side} position={[side*.27,.32,.67]} scale={[.7,1,.5]}><sphereGeometry args={[.065,16,12]}/><ClayMaterial color="#264642"/></mesh>)}
 <group position={[0,.04,.71]}><ClayTube points={SMILE} radius={.035} color="#264642"/></group>
 <group position={[bubbleSide*1.03,1.05,.15]}><mesh scale={[1,.7,.25]} castShadow><sphereGeometry args={[.7,28,18]}/><ClayMaterial color="#fff6e4"/></mesh><mesh position={[bubbleSide*-.3,-.44,0]} rotation={[0,0,bubbleSide*-.65]}><coneGeometry args={[.15,.35,16]}/><ClayMaterial color="#fff6e4"/></mesh>{[-1,0,1].map((i)=><mesh key={i} position={[i*.22,0,.19]}><capsuleGeometry args={[.045,.1+.3*(.5+.5*Math.sin(frame/5+i)),6,14]}/><ClayMaterial color="#5b9f92"/></mesh>)}</group>
</group>;
