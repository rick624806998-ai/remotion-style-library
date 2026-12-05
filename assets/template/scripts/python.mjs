import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const [script,...args]=process.argv.slice(2);
if(!script)throw new Error('Specify a project Python script.');
const target=path.resolve(root,'scripts',script);
if(!target.startsWith(path.join(root,'scripts')+path.sep)||!fs.existsSync(target))throw new Error('Unknown project Python script.');
const venv=path.join(root,process.platform==='win32'?'.venv/Scripts/python.exe':'.venv/bin/python');
const candidates=[...(fs.existsSync(venv)?[venv]:[]),...(process.env.PYTHON?[process.env.PYTHON]:[]),...(process.platform==='win32'?['python','py']:['python3.12','python3.11','python3.10','python3','python'])];
const environment={...process.env,PYTHONUTF8:'1',PYTHONIOENCODING:'utf-8'};
for(const executable of candidates){
 const probe=spawnSync(executable,['-c','import sys;assert (3,10)<=sys.version_info[:2]<(3,13)'],{encoding:'utf8',env:environment});
 if(probe.status!==0)continue;
 const result=spawnSync(executable,[target,...args],{cwd:root,stdio:'inherit',env:environment});
 if(result.error)throw result.error;
 process.exit(result.status??1);
}
throw new Error('Python 3.10–3.12 not found. Prepare the project with Skill manage.py bootstrap --install; no global Python packages were changed.');
