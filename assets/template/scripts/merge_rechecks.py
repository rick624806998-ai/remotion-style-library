"""Merge explicit selected-style rechecks without rerunning or replacing unchanged clip evidence."""
from pathlib import Path
import argparse,json,hashlib,sys
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parent))
from qa_profile import ROOT,DEFAULT_OUT
from showcase_qa import sha,read,scoped_source_hashes

def require(condition,message):
 if not condition:raise RuntimeError(message)
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=DEFAULT_OUT);parser.add_argument('--style',action='append',required=True);parser.add_argument('--reason',required=True);args=parser.parse_args();out=args.out.resolve();qa=out/'qa';path=qa/'technical-validation.json';batch=read(path);before=sha(path);ids=set(args.style)
 require(batch.get('treatment_id')=='template-demo-v4' and batch.get('variant')=='A','A current A batch is required')
 require(len(batch['videos'])==10 and ids.issubset({r['id'] for r in batch['videos']}),'Unknown style or incomplete original batch')
 initial_snapshot=batch.get('initial_render_source_sha256',batch['render_source_sha256']);rows=[];changes=[];source_union={}
 for original in batch['videos']:
  sid=original['id'];row=original
  if sid in ids:
   partial_path=qa/f'technical-validation-{sid}-A.json';partial=read(partial_path)
   require(partial.get('treatment_id')=='template-demo-v4' and partial.get('variant')=='A' and partial.get('technical_all_pass') and len(partial['videos'])==1 and partial['videos'][0]['id']==sid,'Selected recheck did not pass:'+sid)
   require(partial['content']['content_file_sha256']==batch['content']['content_file_sha256'],'Recheck belongs to changed content:'+sid)
   row=partial['videos'][0];changes.append({'id':sid,'previous_video_sha256':original['sha256'],'replacement_video_sha256':row['sha256'],'independent_recheck_report':partial_path.name,'recheck_report_sha256':sha(partial_path)})
  snapshot=row.get('render_source_sha256') or scoped_source_hashes(sid,initial_snapshot)
  for name,digest in snapshot.items():require(sha(ROOT/name)==digest,'Dependency changed outside its verified style scope:'+sid+':'+name)
  require(row.get('pass') and Path(row['file']).is_file() and sha(Path(row['file']))==row['sha256'],'An unchanged or rechecked movie no longer matches its own approval:'+sid)
  row['render_source_sha256']=snapshot;rows.append(row);source_union.update(snapshot)
 batch['initial_render_source_sha256']=initial_snapshot;batch['render_source_sha256']=source_union;batch['source_snapshot_scope']='Per-video dependency snapshots, retaining the initial full snapshot for audit. Unchanged styles preserve their original technical records and video SHAs.'
 batch['videos']=rows;batch['per_style']=rows;batch['technical_all_pass']=all(r['pass'] for r in rows);batch['all_pass']=batch['technical_all_pass'];batch['release_all_pass']=False;batch.pop('presentation_rendered',None);batch.pop('finalized_at_utc',None)
 batch.setdefault('recheck_history',[]).append({'at_utc':datetime.now(timezone.utc).isoformat(),'reason':args.reason,'previous_batch_report_sha256':before,'replacements':changes,'unchanged_ids':[r['id'] for r in rows if r['id'] not in ids],'unchanged_clips_redecoded':False})
 vpath=qa/'variant-validation.json';variants=read(vpath);vrows=[]
 for original in variants['styles']:
  sid=original['id'];row=original
  if sid in ids:
   partial=read(qa/f'variant-validation-{sid}.json');require(partial.get('treatment_id')=='template-demo-v4' and partial.get('all_pass') and len(partial['styles'])==1 and partial['styles'][0]['id']==sid,'Fresh A/B recheck is missing:'+sid);row=partial['styles'][0]
  for frame in row['frames']:
   for evidence in frame['evidence'].values():require(Path(evidence['file']).is_file() and sha(Path(evidence['file']))==evidence['sha256'],'An A/B still changed outside its own recheck:'+sid)
  vrows.append(row)
 variants['styles']=vrows;variants['all_pass']=all(r['pass'] for r in vrows);variants.setdefault('recheck_history',[]).append({'at_utc':datetime.now(timezone.utc).isoformat(),'reason':args.reason,'replaced_style_ids':sorted(ids),'unchanged_styles_remeasured':False})
 from verify import contact_sheet,thumbnail_matrix
 batch['pairwise']=thumbnail_matrix(rows);contact_sheet(rows,Path(batch['contact_sheet']),batch['content'])
 write(path,batch);write(vpath,variants)
 print(json.dumps({'technical_all_pass':batch['technical_all_pass'],'variant_all_pass':variants['all_pass'],'rechecked_styles':sorted(ids),'unchanged_video_count':len(rows)-len(ids),'release_all_pass':False},ensure_ascii=False));return 0
if __name__=='__main__':raise SystemExit(main())
