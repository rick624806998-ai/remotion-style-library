import React from 'react';
import {AbsoluteFill,useCurrentFrame} from 'remotion';
import type {RenderPlan,StyleProps} from './content';
export type ShowcaseScene={from:number;duration:number;layout:string;motion:string;transition:string;stage:{x:number;y:number;width:number;height:number};[key:string]:unknown};
export const clamp01=(n:number)=>Math.max(0,Math.min(1,n));
export const ease=(n:number)=>{const t=clamp01(n);return t*t*(3-2*t);};
/** Every primary component reads this authored RenderPlan scene; no independent wall clock. */
export const useDemo=(plan?:RenderPlan,variant?:'A'|'B')=>{
 const frame=useCurrentFrame(),scene=plan?.showcase as ShowcaseScene;
 if(!scene)throw new Error('Current v4 RenderPlan.showcase is required. Generate a fresh target-style plan.');
 const age=frame-scene.from,primary=age>=0&&age<scene.duration;
 return {frame,scene,age,primary,progress:clamp01(age/Math.max(1,scene.duration-1)),isB:(plan?.variant??variant??'A')==='B',semantic:frame<125?'avatar':frame<160?'time':'coffee'};
};
/** Canvas primitive only. Each style owns its composition, imagery, movement and typography. */
export const DemoCanvas:React.FC<{background:string;children:React.ReactNode}>=({background,children})=><AbsoluteFill data-role="primary-style-animation" style={{background,overflow:'hidden',fontFamily:'StyleSans'}}>{children}</AbsoluteFill>;
export type {StyleProps};
