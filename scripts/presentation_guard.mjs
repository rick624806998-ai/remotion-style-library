// Copied only into new working projects. Frozen benchmark sources remain untouched.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {CATALOG,resolveStyle} from './catalog.mjs';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
export function assertPresentationPolicy({phase='planning',entry='render',argv=process.argv.slice(2)}={}){
 if(argv.includes('--help')||argv.includes('-h')){
  console.log(`Presentation-aware ${entry} entrypoint. Use --style <catalog-id|all> --variant A|B${entry==='render'?' --out <directory> --frames <samples>':''}. Planning requires content/presentation-policy.json; freeze requires current render evidence and recorded review. No plan/render/freeze action was executed.`);
  process.exit(0);
 }
 const arg=(name,fallback)=>{const index=argv.indexOf(name);return index<0?fallback:argv[index+1];};
 const style=argv.includes('--all')?'all':arg('--style',entry==='plan'?'three-d':'all');
 const ids=style==='all'?CATALOG.map(s=>s.id):[resolveStyle(style).id];
 const variant=arg('--variant','A');
 const params=['--project',root,'--phase',phase,'--variant',variant,...ids.flatMap(id=>['--expected-style',id])];
 if(phase==='rendered')params.push('--render-dir',path.resolve(root,arg('--out','out')));
 const venv=path.join(root,process.platform==='win32'?'.venv/Scripts/python.exe':'.venv/bin/python');
 const candidates=[...(fs.existsSync(venv)?[venv]:[]),...(process.env.PYTHON?[process.env.PYTHON]:[]),...(process.platform==='win32'?['python','py']:['python3.12','python3.11','python3.10','python3','python'])];
 for(const executable of candidates){
  const probe=spawnSync(executable,['-c','import sys;assert sys.version_info>=(3,10)'],{encoding:'utf8'});
  if(probe.status!==0)continue;
  const result=spawnSync(executable,[path.join(root,'scripts/presentation_policy.py'),...params],{cwd:root,encoding:'utf8',env:{...process.env,PYTHONUTF8:'1',PYTHONIOENCODING:'utf-8'}});
  let report;try{report=JSON.parse(result.stdout);}catch{}
  if(result.status!==0){if(result.stdout)console.error(result.stdout);if(result.stderr)console.error(result.stderr);throw new Error('Presentation policy is incomplete. Planning needs declarations; rendered validation needs current video-bound evidence and recorded visual review.');}
  console.log(`Presentation policy: ${report?.status??'checked'}; ${phase}; automatic visual judgement=false`);
  return;
 }
 throw new Error('Presentation policy guard needs Python3.10+. Run the Skill bootstrap/doctor first.');
}
