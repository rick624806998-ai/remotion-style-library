import {assertPresentationPolicy as _presentationPolicyGuard} from './presentation_guard.mjs';
_presentationPolicyGuard({phase:'planning',entry:'plan'});
import fs from 'node:fs';import path from 'node:path';
import {CATALOG} from './catalog.mjs';
import {ROOT,readJson,createPlan,validateCatalog} from './planner.mjs';
const args=process.argv.slice(2);const arg=(name,fallback)=>{const i=args.indexOf(name);return i<0?fallback:args[i+1];};
const content=readJson(path.resolve(ROOT,arg('--content','content/hotpot.json')));
const variant=arg('--variant','A');const previousPath=arg('--previous');const previous=previousPath?readJson(path.resolve(ROOT,previousPath)):undefined;
const ids=args.includes('--all')?CATALOG.map(s=>s.id):[arg('--style','three-d')];
if(args.includes('--all'))validateCatalog();
for(const style of ids){const plan=createPlan({style,variant,content,previous,inheritStoryboard:args.includes('--inherit-storyboard')});const file=arg('--output',`plans/${plan.styleId}${variant==='B'?'.B':''}.json`);const target=path.resolve(ROOT,file);fs.mkdirSync(path.dirname(target),{recursive:true});fs.writeFileSync(target,JSON.stringify(plan,null,2)+'\n');console.log(`${plan.styleId} ${variant} -> ${path.relative(ROOT,target)} | ${plan.scenes.length} scenes | ${plan.fingerprint.slice(0,12)}`);}
