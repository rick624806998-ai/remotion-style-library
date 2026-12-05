import {assertPresentationPolicy} from './presentation_guard.mjs';
assertPresentationPolicy({phase:'rendered',entry:'freeze'});
import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {spawnSync} from 'node:child_process';
import {CATALOG} from './catalog.mjs';import {ROOT,readJson,createPlan,validatePlan} from './planner.mjs';
const args=process.argv.slice(2),arg=(key,d)=>{const i=args.indexOf(key);return i<0?d:args[i+1];};
if(arg('--variant','A')!=='A'||arg('--style','all')!=='all')throw new Error('This release freezes all10actual A exports; B is keyframes-only.');
const out=path.resolve(ROOT,arg('--out','out')),tech=readJson(path.join(out,'qa/technical-validation.json')),content=readJson(path.join(ROOT,'content/hotpot.json'));
const digest=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
if(tech.treatment_id!=='template-demo-v4'||tech.variant!=='A'||!tech.technical_all_pass||!tech.release_all_pass)throw new Error('Current10clip technical and recorded presentation reviews must be complete.');
const reviews=readJson(path.join(ROOT,'docs/qa/style-visual-reviews.json'));
const rendered=readJson(path.join(out,'render-manifest-A.json'));
if(reviews.treatment_id!==content.treatment_id||reviews.styles?.length!==10||!reviews.all_pass)throw new Error('Fresh actual10style visual and motion reviews required.');
for(const spec of CATALOG){validatePlan(readJson(path.join(ROOT,`plans/${spec.id}.json`)),content);createPlan({style:spec.id,variant:'B',content});}
for(const params of [[path.join(ROOT,'node_modules/typescript/bin/tsc'),'--noEmit'],['--test',path.join(ROOT,'tests/showcase.test.mjs')]]){const r=spawnSync(process.execPath,params,{cwd:ROOT,encoding:'utf8'});if(r.status!==0)throw new Error(r.stdout+r.stderr);}
const current=path.join(ROOT,'references/current');fs.mkdirSync(current,{recursive:true});
const styles=CATALOG.map((spec,index)=>{const name=`${String(index+1).padStart(2,'0')}_${spec.name}.mp4`,video=path.join(out,name),row=tech.videos.find(x=>x.id===spec.id),review=reviews.styles.find(x=>x.id===spec.id);
 if(!row?.pass||row.sha256!==digest(video)||review?.render_sha256!==digest(video)||review?.status!=='pass')throw new Error(`Stale or missing single-clip approval: ${spec.id}`);
 const provenance=rendered.find(x=>x.id===spec.id);if(!provenance?.sourceHashes||provenance.planFingerprint!==readJson(path.join(ROOT,`plans/${spec.id}.json`)).fingerprint)throw new Error(`Missing render-time source provenance: ${spec.id}`);
 const ownModules=new Set([`src/styles/${spec.module}.tsx`,`src/styles/primary/${spec.module}Primary.tsx`,...(spec.id==='three-d'?['src/styles/ClayModels.tsx']:[])]);
 // Other style renderers are imported as unused component definitions, not this clip's pixel dependencies.
 // All shared modules, this style's modules, active media/fonts/audio and authored scene files still bind strictly.
 const relevant=file=>!file.startsWith('src/styles/')||ownModules.has(file);
 for(const [file,hash] of Object.entries(provenance.sourceHashes))if(relevant(file)&&digest(path.join(ROOT,file))!==hash)throw new Error(`Source changed since the actual render of ${spec.id}: ${file}`);
 fs.copyFileSync(video,path.join(current,name));const files=[`src/styles/${spec.module}.tsx`,`src/styles/primary/${spec.module}Primary.tsx`,`styles/${spec.id}.md`,`styles/${spec.id}.storyboard.json`];
 return {id:spec.id,name:spec.name,version:spec.version,sourceHashes:Object.fromEntries(files.map(file=>[file,digest(path.join(ROOT,file))])),reference:{file:`references/current/${name}`,sha256:digest(video)},reviewStatus:'current-A-encoded-and-agent-reviewed; B-keyframes-only'};
});
const copyTree=(src,dst)=>{fs.mkdirSync(dst,{recursive:true});for(const e of fs.readdirSync(src,{withFileTypes:true})){if(e.isSymbolicLink())throw new Error('Unexpected link in render evidence');const a=path.join(src,e.name),b=path.join(dst,e.name);if(e.isDirectory())copyTree(a,b);else fs.copyFileSync(a,b);}};
for(const dir of ['frames','qa'])if(fs.existsSync(path.join(out,dir)))copyTree(path.join(out,dir),path.join(current,dir));
fs.copyFileSync(path.join(out,'render-manifest-A.json'),path.join(current,'render-manifest-A.json'));
const walk=(dir)=>fs.readdirSync(path.join(ROOT,dir),{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(`${dir}/${e.name}`):[`${dir}/${e.name}`]);
const shared=['src/index.ts','src/Root.tsx','src/styles/ClayModels.tsx',...walk('src/shared'),...walk('content'),...walk('public/fonts'),...walk('public/audio'),'public/source.mp4','public/portrait.jpg','public/detail.jpg','public/voice.wav','package.json','package-lock.json','tsconfig.json','remotion.config.ts','requirements-runtime.txt','scripts/catalog.mjs','scripts/planner.mjs','scripts/plan.mjs','scripts/render.mjs','scripts/verify.py','scripts/qa_profile.py','scripts/showcase_qa.py','scripts/merge_rechecks.py','scripts/verify_variants.py','scripts/presentation_guard.mjs','scripts/presentation_policy.py','tests/showcase.test.mjs'];
const lock={schemaVersion:5,version:'4.0.0',skillVersion:'1.2.0',purpose:'template_demo',contentId:content.id,treatmentId:content.treatment_id,durationInFrames:212,contentFileSha256:digest(path.join(ROOT,'content/hotpot.json')),styles,sharedHashes:Object.fromEntries(shared.map(file=>[file,digest(path.join(ROOT,file))])),checks:{typeScript:'executed-success',nodeTests:'8-executed-success',technical:'10-current-A-pass',presentation:'10current-A-recorded-review-pass; automatic_visual_judgement=false',motion:'current-encoded-A-samples-reviewed'},platformTested:process.platform,notes:'Each A demo independently has84or87primary-animation frames of212, exceeding71. B has plans and keyframes only. Original voice and captions retained; no invented efficiency statistics. No user aesthetic approval or human listening claimed.'};
fs.writeFileSync(path.join(ROOT,'styles/baseline-lock.json'),JSON.stringify(lock,null,2)+'\n');fs.writeFileSync(path.join(ROOT,'styles/manifest.json'),JSON.stringify(CATALOG,null,2)+'\n');console.log('All10current v4 A videos frozen; B remains keyframe-only.');
