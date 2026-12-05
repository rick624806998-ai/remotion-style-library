"""Portable presentation-policy v1 checks. Standard library; no automatic visual judgement.

Planning validates declarations. Rendered checks validate local evidence hashes and
recorded visual reviews bound to the current render and planning fingerprint.
"""
from __future__ import annotations
import argparse,copy,hashlib,json,math,subprocess,sys
from pathlib import Path,PureWindowsPath

PURPOSES={'final_video','template_demo','historical_reproduction'}
LEADS={'presenter','customer_asset','style_animation'}
LAYOUTS={'full_screen','dominant_stage','supporting'}
CATEGORIES={'primary_animation','supporting','caption','transition','static'}


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def integer(value):return isinstance(value,int) and not isinstance(value,bool)
def text(value):return isinstance(value,str) and bool(value.strip())


def interval_union(intervals):
    result=[]
    for start,end in sorted(intervals):
        if result and start<=result[-1][1]:result[-1][1]=max(result[-1][1],end)
        else:result.append([start,end])
    return result


def union_length(intervals):return sum(b-a for a,b in interval_union(intervals))


def planning_fingerprint(clip):
    value=copy.deepcopy(clip);value.pop('proof',None);value.pop('version',None)
    for segment in value.get('segments',[]) if isinstance(value.get('segments'),list) else []:
        if not isinstance(segment,dict):continue
        segment.pop('proof',None)
        evidence=segment.get('animationEvidence',{})
        if isinstance(evidence,dict):
            for name in ['preview_frames','clip']:evidence.pop(name,None)
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def _portable_path(project,value):
    if not text(value):raise ValueError('Local project-relative evidence path is required')
    path=Path(value)
    if path.is_absolute() or PureWindowsPath(value).is_absolute() or '\\' in value or '..' in path.parts:raise ValueError('Evidence/source paths must be portable relative paths inside the project (use forward slashes)')
    resolved=(project/path).resolve()
    if not resolved.is_relative_to(project.resolve()):raise ValueError('Evidence/source path escapes the project')
    return resolved


def _evidence(item,project,issues,label,render_sha=None,interval=None):
    if not isinstance(item,dict):issues.append(f'{label}: missing evidence object');return False
    try:
        path=_portable_path(project,item.get('path'));expected=item.get('sha256')
        if not path.is_file() or path.stat().st_size==0:raise ValueError('Evidence file is missing/empty')
        if not text(expected) or digest(path)!=expected:raise ValueError('Evidence SHA256 missing or differs from file')
        if render_sha is not None and item.get('render_sha256')!=render_sha:raise ValueError('Evidence is not bound to the current render SHA256')
        if interval is not None and 'frame' in item and (not integer(item['frame']) or not interval[0]<=item['frame']<interval[1]):raise ValueError('Evidence frame is outside its segment')
        return True
    except (OSError,ValueError) as exc:issues.append(f'{label}: {exc}');return False


def _review(proof,render_sha,fingerprint,checks,issues,label):
    review=proof.get('visual_review',{}) if isinstance(proof,dict) else {}
    if not isinstance(review,dict):review={}
    valid=(review.get('status')=='passed' and text(review.get('reviewer')) and text(review.get('notes'))
           and review.get('render_sha256')==render_sha and review.get('planning_sha256')==fingerprint
           and all(review.get('checks',{}).get(k) is True for k in checks))
    if not valid:issues.append(f'{label}: recorded visual review is incomplete or not bound to this render/planning SHA256')
    return bool(valid)


def _segment_proof(segment,project,render_sha,fingerprint,checks,issues):
    proof=segment.get('proof',{});interval=(segment['from'],segment['from']+segment['duration']);items=proof.get('screenshots',[])
    present=False
    for item in items:
        if isinstance(item,dict) and 'frame' not in item:issues.append(f'{segment["id"]}: screenshot needs its source frame');continue
        present=_evidence(item,project,issues,segment['id']+' screenshot',render_sha,interval) or present
    if proof.get('clip'):
        clip=proof['clip'];valid=_evidence(clip,project,issues,segment['id']+' clip',render_sha)
        valid=valid and integer(clip.get('from')) and integer(clip.get('duration')) and clip['duration']>0 and interval[0]<=clip['from'] and clip['from']+clip['duration']<=interval[1]
        if not valid:issues.append(f'{segment["id"]}: clip needs a positive source-frame interval inside its segment')
        present=present or valid
    if not present:issues.append(f'{segment["id"]}: no verified screenshot/clip evidence for primary exposure')
    reviewed=_review(proof,render_sha,fingerprint,checks,issues,segment['id'])
    return present and reviewed


def _motion(segment,project,render_sha,issues):
    evidence=segment.get('animationEvidence',{});interval=(segment['from'],segment['from']+segment['duration']);frames=[];hashes=[]
    for item in evidence.get('preview_frames',[]):
        if not isinstance(item,dict) or not integer(item.get('frame')):issues.append(f'{segment["id"]}: motion preview needs an integer frame');continue
        if _evidence(item,project,issues,segment['id']+' motion frame',render_sha,interval):frames.append(item['frame']);hashes.append(item['sha256'])
    previews=len(set(frames))>=2 and len(set(hashes))>=2
    clip=evidence.get('clip');clip_valid=False
    if clip:
        clip_valid=_evidence(clip,project,issues,segment['id']+' motion clip',render_sha)
        clip_valid=clip_valid and integer(clip.get('from')) and integer(clip.get('duration')) and clip['duration']>=2 and interval[0]<=clip['from'] and clip['from']+clip['duration']<=interval[1]
    if not(previews or clip_valid):issues.append(f'{segment["id"]}: motion requires two distinct evidenced frames or a source-bound clip of at least2frames')
    return previews or clip_valid


def _clip(clip,project,phase):
    errors=[];issues=[];purpose=clip.get('purpose');total=clip.get('total_frames');fps=clip.get('fps');canvas=clip.get('canvas',{})
    if purpose not in PURPOSES:errors.append('purpose must be final_video, template_demo or historical_reproduction')
    if not text(clip.get('clip_id')) or not text(clip.get('style_id')) or clip.get('variant') not in {'A','B'}:errors.append('Each clip needs clip_id,style_id,and variant A|B')
    if not integer(total) or total<=0:errors.append('total_frames must be a positive integer')
    if isinstance(fps,bool) or not isinstance(fps,(int,float)) or not math.isfinite(fps) or fps<=0:errors.append('fps must be positive and finite')
    if not isinstance(canvas,dict) or not integer(canvas.get('width')) or not integer(canvas.get('height')) or min(canvas.get('width',0),canvas.get('height',0))<=0:errors.append('canvas needs positive integer width/height')
    if errors:return {'clip_id':clip.get('clip_id'),'style_id':clip.get('style_id'),'variant':clip.get('variant'),'purpose':purpose,'planning':{'pass':False,'errors':errors},'actual_qa':{'status':'pending','pass':False,'issues':['Planning must pass first']}}
    if purpose=='historical_reproduction':
        return {'clip_id':clip['clip_id'],'style_id':clip['style_id'],'variant':clip['variant'],'purpose':purpose,'status':'legacy_only','planning':{'pass':True,'errors':[]},'actual_qa':{'status':'not_current_policy_checked','pass':False,'issues':[]},'new_policy_compliant':False,'all_pass':False}
    assets=clip.get('customer_assets');segments=clip.get('segments')
    if not isinstance(assets,list):errors.append('customer_assets must explicitly list every supplied customer asset (or be empty when none were supplied)');assets=[]
    if not isinstance(segments,list) or not segments:errors.append('segments must describe the complete clip');segments=[]
    asset_ids=[];exceptions={};exposures={}
    for asset in assets:
        if not isinstance(asset,dict):errors.append('Each customer asset must be an object');continue
        aid=asset.get('id');refs=asset.get('source_refs')
        if not text(aid) or aid in asset_ids:errors.append('Customer asset ids must be nonempty and unique');continue
        asset_ids.append(aid);exposures[aid]=[]
        if asset.get('required_exposure')!='full_screen_primary':errors.append(f'{aid}: required_exposure must be full_screen_primary')
        if not text(asset.get('focal_subject')):errors.append(f'{aid}: describe the inspected focal_subject')
        if not isinstance(refs,list) or not refs:errors.append(f'{aid}: source_refs required')
        else:
            for ref in refs:
                if not isinstance(ref,dict) or not text(ref.get('path',ref.get('source_uri'))):errors.append(f'{aid}: each source reference needs path or source_uri')
        if asset.get('exception') is not None:
            exception=asset['exception']
            if not isinstance(exception,dict) or exception.get('authorized_by')!='user' or not all(text(exception.get(k)) for k in ['instruction_ref','quote','reason']):errors.append(f'{aid}: exception needs an explicit user instruction_ref,quote,and reason; do not invent authorization')
            else:exceptions[aid]=exception
    spans=[];animation=[];eligible=[];seen=[];overlaps=[]
    for segment in segments:
        if not isinstance(segment,dict):errors.append('Each segment must be an object');continue
        sid=segment.get('id');start=segment.get('from');duration=segment.get('duration');lead=segment.get('lead');layout=segment.get('layout');box=segment.get('primary_stage',{});ids=segment.get('asset_ids',[])
        if not isinstance(box,dict):box={}
        if not text(sid) or sid in seen:errors.append('Segment ids must be nonempty and unique')
        seen.append(sid)
        if not integer(start) or not integer(duration) or start<0 or duration<=0 or start+duration>total:errors.append(f'{sid}: invalid frame interval');continue
        if lead not in LEADS or layout not in LAYOUTS:errors.append(f'{sid}: invalid lead/layout')
        if not isinstance(ids,list) or any(a not in asset_ids for a in ids):errors.append(f'{sid}: asset_ids must reference declared customer assets');ids=[]
        valid_box=all(isinstance(box.get(k),(int,float)) and not isinstance(box.get(k),bool) and math.isfinite(box[k]) for k in ['x','y','width','height'])
        if not valid_box or min(box.get('width',0),box.get('height',0))<=0 or box.get('x',-1)<0 or box.get('y',-1)<0 or box.get('x',0)+box.get('width',0)>canvas['width'] or box.get('y',0)+box.get('height',0)>canvas['height']:errors.append(f'{sid}: primary_stage must stay within canvas')
        for other in spans:
            if start<other[1] and other[0]<start+duration and (lead!=other[2] or (lead=='customer_asset' and sorted(ids)!=sorted(other[3]))):overlaps.append([other[4],sid])
        spans.append((start,start+duration,lead,ids,sid))
        fullscreen=box=={'x':0,'y':0,'width':canvas['width'],'height':canvas['height']}
        if lead=='customer_asset' and layout=='full_screen' and fullscreen and len(ids)==1 and segment.get('asset_presentation') in {'whole_image','subject_motion','whole_image_then_subject_motion'}:exposures[ids[0]].append(segment)
        evidence=segment.get('animationEvidence',{})
        if not isinstance(evidence,dict):errors.append(f'{sid}: animationEvidence must be an object');evidence={}
        if evidence and evidence.get('category') not in CATEGORIES:errors.append(f'{sid}: animationEvidence.category is invalid')
        qualifies=(lead=='style_animation' and layout in {'full_screen','dominant_stage'} and evidence.get('category')=='primary_animation' and text(evidence.get('component')) and text(evidence.get('motion')))
        if lead=='style_animation' and evidence.get('category')=='primary_animation' and (not text(evidence.get('component')) or not text(evidence.get('motion'))):errors.append(f'{sid}: primary animation needs component and concrete motion')
        if qualifies:animation.append((start,start+duration));eligible.append(segment)
    if overlaps:errors.append('Conflicting primary leads overlap:'+json.dumps(overlaps))
    if interval_union([(a,b) for a,b,*_ in spans])!=[[0,total]]:errors.append('Segment union must cover the whole clip without gaps')
    for aid in asset_ids:
        if not exposures[aid] and aid not in exceptions:errors.append(f'{aid}: customer photo never receives its own full-screen primary foreground exposure; blur backdrop/supporting cards do not count')
    count=union_length(animation);required=(total+2)//3 if purpose=='template_demo' else 0
    if count<required:errors.append(f'This clip needs{required}primary-animation frames; unique declared union has{count}. Caption/supporting/transition/static intervals do not count.')
    fingerprint=planning_fingerprint(clip);proof=clip.get('proof',{});proof=proof if isinstance(proof,dict) else {};render=proof.get('render',{});render=render if isinstance(render,dict) else {};render_sha=render.get('sha256')
    if phase=='rendered' and not errors:
        _evidence(render,project,issues,'current render')
        _review(clip.get('proof',{}),render_sha,fingerprint,['current_render_verified'],issues,'clip')
        for asset in assets:
            for ref in asset.get('source_refs',[]):_evidence(ref,project,issues,str(asset.get('id'))+' source')
        for aid in asset_ids:
            if aid not in exceptions:
                good=False
                candidate_issues=[]
                for segment in exposures[aid]:
                    local=[];passed=_segment_proof(segment,project,render_sha,fingerprint,['full_screen_primary','foreground_is_primary','natural_proportions','focal_subject_complete'],local)
                    if passed:good=True
                    else:candidate_issues.extend(local)
                if not good:issues.extend(candidate_issues);issues.append(f'{aid}: no recorded primary-exposure review with real evidence')
        for segment in eligible:
            _motion(segment,project,render_sha,issues)
            _review(segment.get('proof',{}),render_sha,fingerprint,['primary_animation','motion_visible'],issues,segment['id'])
    planning_pass=not errors;actual_pass=phase=='rendered' and planning_pass and not issues
    return {'clip_id':clip['clip_id'],'style_id':clip['style_id'],'variant':clip['variant'],'purpose':purpose,
            'status':'recorded_review_pass' if actual_pass else ('pass_planning' if planning_pass and phase=='planning' else 'pending_evidence' if planning_pass else 'fail'),
            'planning_sha256':fingerprint,'planning':{'pass':planning_pass,'errors':errors},'actual_qa':{'status':'recorded_review_pass' if actual_pass else 'pending','pass':actual_pass,'issues':issues},
            'animation':{'required_frames':required,'declared_unique_primary_frames':count,'union_intervals':interval_union(animation),'required_seconds':required/fps,'qualifying_segment_ids':[s['id'] for s in eligible]},
            'customer_asset_exposure':{aid:{'qualifying_segment_ids':[s['id'] for s in exposures[aid]],'explicit_exception':exceptions.get(aid)} for aid in asset_ids},
            'render_sha256':render_sha,'new_policy_compliant':actual_pass,'all_pass':actual_pass}


def validate_policy(data,project,phase='planning',expected_clips=None):
    project=Path(project).resolve();errors=[]
    if not isinstance(data,dict):return {'version':1,'status':'fail','planning':{'pass':False,'errors':['Policy must be a JSON object']},'all_pass':False,'actual_qa_pass':False,'new_policy_compliant':False,'automatic_visual_judgement':False,'clips':[]}
    if data.get('version')!=1:errors.append('presentation policy version must be1')
    raw=data.get('clips') if 'clips' in data else [data]
    if not isinstance(raw,list) or not raw:errors.append('clips must contain a separate policy for every selected style/variant');raw=[]
    clips=[];keys=[];ids=[]
    for value in raw:
        if not isinstance(value,dict):errors.append('clip must be an object');continue
        clip=copy.deepcopy(value);clip.setdefault('purpose',data.get('purpose'));key=(clip.get('style_id'),clip.get('variant'))
        if key in keys or clip.get('clip_id') in ids:errors.append('clip_id and(style_id,variant)must be unique')
        keys.append(key);ids.append(clip.get('clip_id'));clips.append(clip)
    if expected_clips is None:expected_clips=keys
    missing=[list(k) for k in expected_clips if k not in keys]
    if missing:errors.append('Missing selected clip policies:'+json.dumps(missing))
    selected=[c for c in clips if (c.get('style_id'),c.get('variant')) in expected_clips]
    rows=[_clip(c,project,phase) for c in selected]
    signatures={};render_hashes={}
    for clip,row in zip(selected,rows):
        if row.get('purpose')=='historical_reproduction':continue
        shape=copy.deepcopy(clip)
        for key in ['clip_id','style_id','variant']:shape.pop(key,None)
        for segment in shape.get('segments',[]) if isinstance(shape.get('segments'),list) else []:
            if isinstance(segment,dict):segment.pop('id',None)
        signature=planning_fingerprint(shape)
        if signature in signatures and signatures[signature]!=clip['style_id']:errors.append('Different styles reuse the same entire presentation plan; each clip needs its own authored motion/layout declaration')
        signatures[signature]=clip['style_id']
        digest_value=row.get('render_sha256')
        if phase=='rendered' and text(digest_value):
            if digest_value in render_hashes:errors.append('Different clip policies reuse the same rendered-video proof; bind each style/variant to its own actual render')
            render_hashes[digest_value]=clip['clip_id']
    legacy=bool(rows) and all(r.get('purpose')=='historical_reproduction' for r in rows)
    planning_pass=not errors and bool(rows) and all(r['planning']['pass'] for r in rows)
    actual_pass=planning_pass and not legacy and phase=='rendered' and all(r['actual_qa']['pass'] for r in rows)
    status='legacy_only' if legacy and not errors else 'recorded_review_pass' if actual_pass else 'pass_planning' if planning_pass and phase=='planning' else 'pending_evidence' if planning_pass else 'fail'
    return {'version':1,'phase':phase,'status':status,'planning':{'pass':planning_pass,'errors':errors},'actual_qa_pass':actual_pass,'new_policy_compliant':actual_pass,'all_pass':actual_pass,
            'automatic_visual_judgement':False,'evidence_scope':'File/hash integrity and explicitly recorded visual/motion reviews only; no automatic judgement of primary visual role,subject completeness,or style quality.',
            'selected_clip_count':len(rows),'expected_clips':[list(k) for k in expected_clips],'missing_clips':missing,'clips':rows}


def catalog_styles(project,style='all',node='node'):
    code="import {CATALOG,resolveStyle} from './scripts/catalog.mjs';const s=process.argv[1];console.log(JSON.stringify(s==='all'?CATALOG.map(x=>x.id):[resolveStyle(s).id]))"
    result=subprocess.run([str(node),'--input-type=module','-e',code,style],cwd=project,capture_output=True,text=True,encoding='utf-8',errors='replace')
    if result.returncode:raise RuntimeError('Cannot resolve selected styles from the actual project catalog:'+result.stderr.strip())
    styles=json.loads(result.stdout)
    if not styles or len(styles)!=len(set(styles)):raise RuntimeError('Actual catalog style ids must be nonempty/unique')
    return styles


def check_project(project,phase='planning',style='all',variant='A',node='node',expected_styles=None,render_directory=None):
    project=Path(project).resolve();path=project/'content/presentation-policy.json';marker=project/'.skill-project.json';meta=read(marker) if marker.is_file() else {}
    if not path.is_file():
        required=meta.get('presentationPolicyRequired') is True
        return {'version':1,'phase':phase,'status':'fail' if required else 'historical_not_checked','planning':{'pass':False,'errors':['Required new-project presentation policy is missing'] if required else []},'all_pass':False,'actual_qa_pass':False,'new_policy_compliant':False,'automatic_visual_judgement':False,'legacy_only':not required,'note':'No old technical PASS constitutes compliance with the current presentation policy.'}
    data=read(path);styles=expected_styles or catalog_styles(project,style,node)
    result=validate_policy(data,project,phase,[(s,variant) for s in styles]);result['policy_file']=str(path);result['policy_sha256']=digest(path)
    if meta.get('mode')=='new' and result['status']=='legacy_only':
        result['status']='fail';result['planning']['pass']=False;result['planning']['errors'].append('New-content mode cannot silently opt into historical reproduction. Use an explicitly requested baseline reproduction project.')
    if phase=='rendered' and render_directory is not None and result['status'] not in {'legacy_only','historical_not_checked'}:
        folder=Path(render_directory).resolve();available={digest(p) for p in folder.glob('*.mp4') if p.is_file()} if folder.is_dir() else set()
        missing=[c.get('clip_id') for c in result['clips'] if c.get('render_sha256') not in available]
        result['render_directory']=str(folder);result['render_sha_missing_from_output']=missing
        if missing:
            result['status']='pending_evidence';result['all_pass']=False;result['actual_qa_pass']=False;result['new_policy_compliant']=False
            result['planning'].setdefault('warnings',[]).append('Recorded render SHA256 is not present among the actual MP4s in the selected output directory')
    return result


def execution_allowed(result,phase):
    if result.get('status') in {'legacy_only','historical_not_checked'}:return True
    return result.get('planning',{}).get('pass',False) if phase=='planning' else result.get('actual_qa_pass',False)


def guard_current_cli(phase='planning'):
    if any(s in sys.argv[1:] for s in ['--help','-h']):return
    args=sys.argv[1:]
    def value(flag,default):return args[args.index(flag)+1] if flag in args else default
    result=check_project(Path(__file__).resolve().parents[1],phase,value('--style','all'),value('--variant','A'))
    print('PRESENTATION_POLICY '+json.dumps(result,ensure_ascii=False))
    if not execution_allowed(result,phase):raise SystemExit('Presentation policy incomplete; see planning/evidence errors above.')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--project',type=Path,required=True)
    parser.add_argument('--phase',choices=['planning','rendered'],default='planning');parser.add_argument('--style',default='all');parser.add_argument('--variant',choices=['A','B'],default='A')
    parser.add_argument('--expected-style',action='append');parser.add_argument('--node',default='node');parser.add_argument('--report',type=Path)
    parser.add_argument('--render-dir',type=Path,help='When rendered, bind proof SHAs to actual MP4s in this output directory')
    args=parser.parse_args();result=check_project(args.project,args.phase,args.style,args.variant,args.node,args.expected_style,args.render_dir)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if args.report:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return 0 if execution_allowed(result,args.phase) else 1


if __name__=='__main__':
    try:raise SystemExit(main())
    except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:print('ERROR: '+str(exc),file=sys.stderr);raise SystemExit(1)
