import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import {ROOT,readJson} from './planner.mjs';
const lock=readJson(path.join(ROOT,'styles/baseline-lock.json'));const failures=[];
const digest=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
if(digest(path.join(ROOT,'content/hotpot.json'))!==lock.contentFileSha256)failures.push('content/hotpot.json');
for(const s of lock.styles){
 for(const [file,expected]of Object.entries(s.sourceHashes))if(!fs.existsSync(path.join(ROOT,file))||digest(path.join(ROOT,file))!==expected)failures.push(file);
 const ref=path.resolve(ROOT,s.reference.file);if(!fs.existsSync(ref)||digest(ref)!==s.reference.sha256)failures.push(s.reference.file);
}
for(const [file,expected]of Object.entries(lock.sharedHashes))if(!fs.existsSync(path.join(ROOT,file))||digest(path.join(ROOT,file))!==expected)failures.push(file);
if(failures.length)throw new Error(`Baseline drift/missing files: ${failures.join(', ')}. Preserve intended user changes, update versions and revalidate.`);
console.log('Ten styles, all bundled fonts, content and reference MP4s match the portable baseline.');
