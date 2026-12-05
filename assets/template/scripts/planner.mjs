import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {CATALOG,resolveStyle} from './catalog.mjs';
export const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const CONTENT_ID='digital-human-coffee-template-demo-v4-8480ms';
const TOTAL=212;
const SOURCE_HASH='2f4e3bc52a0f6c59c6fccb9e4d4dd2559e93fd27fe48767800dd3666035fbefb';
export const hash=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
export const readJson=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
export function signatureDistance(a,b){return Object.keys(a).filter(k=>a[k]!==b[k]).length;}
export function validateContent(content){
 const marker=path.join(ROOT,'.skill-project.json');
 if(fs.existsSync(marker)&&readJson(marker).mode==='new'&&content.id==='hotpot-preferences-10s')throw new Error('New-content project still uses the bundled hotpot identity. Adapt actual media, captions and storyboards before running any project entrypoint.');
 if(content.id!==CONTENT_ID||content.sourceHash!==SOURCE_HASH||content.assets?.presenter!=='source.mp4')throw new Error('Unregistered or stale source binding: this project requires the new digital-human clip.');
 if(content.durationMs!==8480||content.durationInFrames!==TOTAL||content.fps!==25)throw new Error('This adapted project supports the complete 8.48-second, 212-frame source at 25fps.');
 if(content.presentationMode!=='presenter-and-primary-animation-showcase'||content.treatment_id!=='template-demo-v4'||content.purpose!=='template_demo')throw new Error('Current v4 template_demo binding is required.');
 if(!content.id||!Array.isArray(content.captions)||!content.assets)throw new Error('Content id, Caption[] and assets are required');
 let end=0;for(const c of content.captions){if(c.startMs<end||c.endMs<=c.startMs||c.endMs>content.durationMs)throw new Error('Caption times overlap or exceed content bounds');end=c.endMs;}
 if(content.measurements&&(!content.measurements.source||content.measurements.values.some(x=>!Number.isFinite(x)||x<0)))throw new Error('Measurements require a traceable source and finite nonnegative values');
 return true;
}
export function validateScenes(scenes,total=TOTAL){
 if(!Array.isArray(scenes)||scenes.length<3)throw new Error('At least three authored scenes required');
 let cursor=0;for(const s of scenes){if(s.from!==cursor||!Number.isInteger(s.duration)||s.duration<=0)throw new Error('Storyboard must cover the timeline contiguously without overlap');for(const k of ['id','layout','motion','transition','asset','role'])if(!s[k])throw new Error(`Scene missing ${k}`);cursor+=s.duration;}
 if(cursor!==total)throw new Error(`Storyboard ends at ${cursor}; expected ${total}`);
 for(const s of scenes){const b=s.box;if(!b||!Number.isInteger(s.cueFrom)||!Number.isInteger(s.cueDuration))throw new Error('Talk-first scenes require a bounded support box and cue.');if(b.width<=0||b.height<=0||b.width>920||b.height>440||b.width*b.height/(1080*1920)>.20||b.x<0||b.x+b.width>1080||b.y<1140||b.y+b.height>1580)throw new Error('Auxiliary geometry would dominate, cover the face or enter captions.');if(s.cueFrom<s.from||s.cueDuration<=0||s.cueFrom+s.cueDuration>s.from+s.duration||s.cueFrom+s.cueDuration>202)throw new Error('Support cue exceeds its scene or the clean final ten frames.');}
 return true;
}

export function validateShowcase(scene,style,variant){
 const late=['minimal','doodle','three-d','mixed-media'].includes(style),from=late?125:60,duration=late?87:84;
 if(!scene||scene.from!==from||scene.duration!==duration||scene.duration<Math.ceil(TOTAL/3))throw new Error('Showcase must use its independently authored current primary interval and exceed71frames.');
 if(JSON.stringify(scene.stage)!==JSON.stringify({x:0,y:0,width:1080,height:1920}))throw new Error('Primary animation must use a full opaque canvas, not an auxiliary card.');
 for(const key of ['layout','motion','transition'])if(typeof scene[key]!=='string'||!scene[key].trim())throw new Error('Showcase requires authored layout, motion and transition.');
 if(!scene.layout.toLowerCase().includes(variant.toLowerCase()))throw new Error('Showcase must bind its actual A/B layout.');
 return true;
}

export function createPlan({style,variant='A',content,previous,inheritStoryboard=false}={}){
 const spec=resolveStyle(style);if(!['A','B'].includes(variant))throw new Error('Variant must be A or B');
 if(inheritStoryboard)throw new Error('Reusing previous storyboards is forbidden for a style switch. Rebuild from the target style pack.');
 validateContent(content);
 const sb=readJson(path.join(ROOT,'styles',`${spec.id}.storyboard.json`));
 const scenes=structuredClone(sb[variant]);validateScenes(scenes);
 if(previous&&previous.contentHash!==hash(content))throw new Error('Previous plan belongs to changed content. Generate from the current content without stale history.');
 if(previous&&previous.styleId!==spec.id){
  const old=resolveStyle(previous.styleId);
  if(signatureDistance(old.signature,spec.signature)<3)throw new Error('Target style is not structurally distinct on at least three style axes');
  if(hash(previous.scenes)===hash(scenes))throw new Error('Style switch reused the old storyboard');
 }
 const showcase=structuredClone(sb.showcase?.[variant]);validateShowcase(showcase,spec.id,variant);
 const presentation=readJson(path.join(ROOT,'content/presentation-policy.json'));const clip=presentation.clips.find(c=>c.style_id===spec.id&&c.variant===variant);
 if(presentation.purpose!=='template_demo'||!clip)throw new Error('Missing current style/variant presentation policy.');
 const animation=clip.segments.filter(s=>s.lead==='style_animation');if(animation.length!==1||animation[0].from!==showcase.from||animation[0].duration!==showcase.duration)throw new Error('Presentation policy and actual showcase scene differ.');
 const base={schemaVersion:4,presentationMode:'presenter-and-primary-animation-showcase',treatmentId:'template-demo-v4',purpose:'template_demo',showcase,presentationTimeline:clip.segments.map(({proof,animationEvidence,...s})=>s),presenterVisibleIntervals:clip.segments.filter(s=>s.lead==='presenter').map(s=>({from:s.from,end:s.from+s.duration})),primary:{from:0,duration:TOTAL,fullFrame:true,objectFit:'cover',objectPosition:'50% 50%',bbox:{x:0,y:0,width:1080,height:1920}},styleId:spec.id,styleVersion:spec.version,composition:spec.composition,componentModule:`src/styles/${spec.module}.tsx`,variant,contentId:content.id,contentHash:hash(content),sourceHash:content.sourceHash,durationInFrames:TOTAL,fps:25,width:1080,height:1920,reuseTranscript:true,reusePreviousStoryboard:false,signature:spec.signature,scenes};
 return {...base,fingerprint:hash(base)};
}
export function validatePlan(plan,content){
 const fresh=createPlan({style:plan.styleId,variant:plan.variant,content});
 if(plan.fingerprint!==fresh.fingerprint||hash(plan)!==hash(fresh))throw new Error('Plan is stale or modified. Run the planner again for the current content/style/version.');
 return true;
}
export function validateCatalog(){
 for(let a=0;a<CATALOG.length;a++)for(let b=a+1;b<CATALOG.length;b++)if(signatureDistance(CATALOG[a].signature,CATALOG[b].signature)<3)throw new Error('Style contracts differ on fewer than three axes');
 for(const s of CATALOG){const sb=readJson(path.join(ROOT,'styles',`${s.id}.storyboard.json`));validateScenes(sb.A);validateScenes(sb.B);validateShowcase(sb.showcase?.A,s.id,'A');validateShowcase(sb.showcase?.B,s.id,'B');if(sb.A.filter((x,i)=>hash(x)!==hash(sb.B[i])).length<2)throw new Error(`${s.id}: B must change at least two scenes`);}
 return true;
}
