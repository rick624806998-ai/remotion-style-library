"""Current v4 source-pixel checks, conditional on authored presenter lead intervals.

This module does not infer visual hierarchy or aesthetic quality from pixels.
"""
from pathlib import Path
import hashlib,json,math,subprocess
import numpy as np
from qa_profile import ROOT,TREATMENT_ID
SMALL_W,SMALL_H=270,480
_SOURCE_CACHE={}
FACE={'x':180,'y':200,'width':720,'height':920}
SUBTITLE={'x':80,'y':1630,'width':920,'height':140}
AUXILIARY_ROI={'x':80,'y':1140,'width':920,'height':440}
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def plan_for(style,variant):
 path=ROOT/'plans'/f'{style}.{variant}.props.json'
 if not path.is_file():raise ValueError('Missing current rendered props:'+str(path))
 data=read(path);return data.get('plan',data),path
def decode_small(ffmpeg,path,source=False,frames=None):
    cover='scale=1080:1920:force_original_aspect_ratio=increase:flags=bilinear,crop=1080:1920,' if source else ''
    select=('select='+ '+'.join(f'eq(n\\,{f})' for f in frames)+',') if frames is not None else ''
    command=[ffmpeg,'-v','error','-nostdin','-i',str(path),'-an','-vf',select+cover+f'scale={SMALL_W}:{SMALL_H}:flags=area,format=rgb24','-fps_mode','vfr','-f','rawvideo','-pix_fmt','rgb24','-']
    result=subprocess.run(command,capture_output=True,timeout=120)
    if result.returncode:raise RuntimeError(result.stderr.decode('utf-8',errors='replace')[-2500:])
    frame_bytes=SMALL_W*SMALL_H*3
    if len(result.stdout)%frame_bytes:raise ValueError('Incomplete decoded reference frame')
    return np.frombuffer(result.stdout,dtype=np.uint8).reshape(-1,SMALL_H,SMALL_W,3)


def rect_mask(box,pad=0):
    mask=np.zeros((SMALL_H,SMALL_W),dtype=bool)
    x0=max(0,math.floor(box['x']/4)-pad);x1=min(SMALL_W,math.ceil((box['x']+box['width'])/4)+pad)
    y0=max(0,math.floor(box['y']/4)-pad);y1=min(SMALL_H,math.ceil((box['y']+box['height'])/4)+pad)
    mask[y0:y1,x0:x1]=True
    return mask


def metrics(delta,ref,actual,mask):
    values=delta[mask];refgray=ref.mean(axis=2)[mask];gray=actual.mean(axis=2)[mask]
    corr=float(np.corrcoef(refgray,gray)[0,1])
    return {'rgb_mae_0_to_1':float(values.mean()),'rgb_max_channel_error_over_0_12_fraction':float((values.max(axis=1)>.12).mean()),'gray_correlation':corr}


def worst_patch(delta,mask):
    # 16x16 here = 64x64 output pixels. A local obstruction cannot hide in a global average.
    def sums(values):
        integral=np.pad(values,((1,0),(1,0))).cumsum(0).cumsum(1)
        return integral[16::8,16::8]-integral[:-16:8,16::8]-integral[16::8,:-16:8]+integral[:-16:8,:-16:8]
    weights=sums(mask.astype(float));totals=sums(delta.mean(axis=2)*mask)
    valid=weights>=192
    return float(np.max(totals[valid]/weights[valid])) if valid.any() else 0.


def frame_pixels_pass(m,local):
    return bool(m['rgb_mae_0_to_1']<=.025 and m['rgb_max_channel_error_over_0_12_fraction']<=.01 and m['gray_correlation']>=.995 and local<=.05)



def source_reference(ffmpeg,profile):
 source=Path(profile['source_file']);key=(str(source),profile['actual_source_sha256'])
 if key not in _SOURCE_CACHE:
  raw=decode_small(ffmpeg,source,True)
  y=(np.arange(SMALL_H,dtype=float)+.5)*4
  alpha=np.interp(y,[1500,1668,1920],[0,.18,.35],left=0,right=.35)
  _SOURCE_CACHE[key]=np.rint(raw.astype(np.float32)*(1-alpha[None,:,None,None])).astype(np.uint8)
 return _SOURCE_CACHE[key]

def validate_plan(style,variant,profile):
 plan,path=plan_for(style,variant);errors=[]
 for k,v in [('styleId',style),('variant',variant),('contentId',profile['content_id']),('sourceHash',profile['actual_source_sha256']),('treatmentId',TREATMENT_ID),('purpose','template_demo'),('presentationMode','presenter-and-primary-animation-showcase'),('durationInFrames',profile['frames'])]:
  if plan.get(k)!=v:errors.append('PLAN_'+k+'_MISMATCH')
 policy=read(ROOT/'content/presentation-policy.json');clips=[c for c in policy.get('clips',[]) if c.get('style_id')==style and c.get('variant')==variant]
 if len(clips)!=1:raise ValueError('Exactly one current clip policy is required')
 clip=clips[0];segments=clip.get('segments',[]);marks=[];presenter=[];animation=[]
 for segment in segments:
  f=segment.get('from',-1);d=segment.get('duration',0)
  if not isinstance(f,int) or not isinstance(d,int) or f<0 or d<=0 or f+d>profile['frames']:errors.append('INVALID_POLICY_INTERVAL');continue
  marks.extend(range(f,f+d))
  if segment.get('lead')=='presenter':presenter.append({'from':f,'end':f+d})
  elif segment.get('lead')=='style_animation':animation.append(segment)
  else:errors.append('UNEXPECTED_CURRENT_LEAD')
 if sorted(marks)!=list(range(profile['frames'])):errors.append('TIMELINE_GAP_OR_OVERLAP')
 showcase=plan.get('showcase',{})
 if len(animation)!=1 or (animation[0]['from'],animation[0]['duration'])!=(showcase.get('from'),showcase.get('duration')):errors.append('SHOWCASE_POLICY_INTERVAL_MISMATCH')
 if len(animation)==1 and animation[0].get('animationEvidence',{}).get('component')!=f'src/styles/primary/{next(s["module"] for s in __import__("qa_profile").load_catalog() if s["id"]==style)}Primary.tsx':errors.append('PRIMARY_COMPONENT_MISMATCH')
 full={'x':0,'y':0,'width':profile['width'],'height':profile['height']}
 if showcase.get('stage')!=full:errors.append('SHOWCASE_NOT_FULL_CANVAS')
 if not showcase.get('layout') or not showcase.get('motion'):errors.append('MISSING_SHOWCASE_LAYOUT_OR_MOTION')
 if plan.get('presenterVisibleIntervals')!=presenter:errors.append('PRESENTER_INTERVALS_DIFFER_FROM_POLICY')
 primary_frames=len(set(f for s in animation for f in range(s['from'],s['from']+s['duration'])))
 if primary_frames<math.ceil(profile['frames']/3):errors.append('DECLARED_PRIMARY_DURATION_TOO_SHORT')
 scenes=plan.get('scenes',[])
 if len(scenes)!=4:errors.append('FOUR_SUPPORT_SCENES_REQUIRED')
 for s in scenes:
  b=s.get('box',{})
  if not all(isinstance(b.get(k),(float,int)) for k in ['x','y','width','height']):errors.append('INVALID_SUPPORT_BOX');continue
  if b['x']<80 or b['x']+b['width']>1000 or b['y']<1140 or b['y']+b['height']>1580:errors.append('SUPPORT_OUTSIDE_PRESENTER_SAFE_AREA')
  if s.get('cueFrom',0)+s.get('cueDuration',0)>202:errors.append('SUPPORT_NOT_CLEAR_AFTER_202')
 return {'pass':not errors,'errors':errors,'file':str(path),'sha256':sha(path),'fingerprint':plan.get('fingerprint'),'showcase':showcase,'presenter_visible_intervals':presenter,'presenter_frames':sum(x['end']-x['from'] for x in presenter),'animation_primary_frames':primary_frames,'minimum_animation_primary_frames':math.ceil(profile['frames']/3),'planning_only':True},plan

def hierarchy_validation(ffmpeg,video,style,variant,profile):
 declaration,plan=validate_plan(style,variant,profile)
 reference=source_reference(ffmpeg,profile);actual=decode_small(ffmpeg,video)
 if len(actual)!=profile['frames'] or len(reference)!=profile['frames']:raise ValueError('Current source/final must contain all212frames')
 face=rect_mask(FACE);subtitle=rect_mask(SUBTITLE,pad=3);rows=[];observations=[]
 s=plan['showcase'];primary=set(range(s['from'],s['from']+s['duration']))
 for frame,(r,a) in enumerate(zip(reference,actual)):
  delta=np.abs(a.astype(np.float32)-r.astype(np.float32))/255
  if frame in primary:
   region=np.ones((SMALL_H,SMALL_W),dtype=bool);region[400:]=False
   prior=None if frame==s['from'] else actual[frame-1]
   motion=None if prior is None else float(np.abs(a.astype(np.float32)-prior.astype(np.float32))[region].mean()/255)
   observations.append({'frame':frame,'source_difference_rgb_mae':float(delta[region].mean()),'source_difference_pixel_fraction_above_0_08':float((delta.max(axis=2)[region]>.08).mean()),'adjacent_frame_motion_mae':motion,'observation_only':True})
   continue
  main=~subtitle.copy()
  for cue in plan['scenes']:
   if cue['cueFrom']<=frame<cue['cueFrom']+cue['cueDuration']:main&=~rect_mask(cue['box'],pad=3)
  fm=metrics(delta,r,a,face);mm=metrics(delta,r,a,main)
  flocal=worst_patch(delta,face);mlocal=worst_patch(delta,main)
  nearby=[(float(np.abs(a.astype(np.float32)-reference[n].astype(np.float32))[face].mean()/255),n-frame) for n in range(max(0,frame-2),min(len(reference),frame+3))]
  best,lag=min(nearby);drift=lag!=0 and fm['rgb_mae_0_to_1']-best>.0015
  rows.append({'frame':frame,'face':{**fm,'worst_patch_mae_0_to_1':flocal},'primary_outside_support_and_caption':{**mm,'worst_patch_mae_0_to_1':mlocal},'nearby_source_best_lag_frames':lag,'timing_drift_suspected':drift,'pass':frame_pixels_pass(fm,flocal) and frame_pixels_pass(mm,mlocal) and not drift})
 bad=[r['frame'] for r in rows if not r['pass']]
 return {'pass':declaration['pass'] and not bad,'plan_validation':declaration,
  'presenter_source_pixels':{'pass':not bad,'checked_frames':len(rows),'planned_animation_frames_not_face_compared':len(primary),'failed_frames':bad,'protected_face':FACE,'comparison_resolution':[SMALL_W,SMALL_H],
   'thresholds':{'rgb_mae_max':.025,'fraction_pixel_max_channel_error_above_0_12_max':.01,'gray_correlation_min':.995,'local64px_patch_mae_max':.05,'timing_drift_advantage_mae_max':.0015},
   'reference_transform':'Original720x960 source centered cover: crop540x960 at90,0 then fill1080x1920. Source-over fixed bottom black scrim alpha(1500,0),(1668,.18),(1920,.35). Face never intersects scrim. Only authored presenter lead frames compared; main-stage replacement is intentional.',
   'summary':{'max_face_mae':max((r['face']['rgb_mae_0_to_1'] for r in rows),default=0),'min_face_correlation':min((r['face']['gray_correlation'] for r in rows),default=1),'max_face_patch_mae':max((r['face']['worst_patch_mae_0_to_1'] for r in rows),default=0)},'per_frame':rows},
  'primary_animation_observations':{'interval':[s['from'],s['from']+s['duration']],'frames':observations,'mean_adjacent_frame_motion_mae':float(np.mean([r['adjacent_frame_motion_mae'] for r in observations if r['adjacent_frame_motion_mae'] is not None])),'automatic_visual_hierarchy_approval':False,'meaning':'Pixel movement and source difference are observations only. Current source-bound movement proof and recorded visual review are required by the rendered presentation gate.'}}


def scoped_source_hashes(style,snapshot):
 """Select only this style's actual source graph from a recorded batch snapshot."""
 from qa_profile import load_catalog
 spec=next(s for s in load_catalog() if s['id']==style);module=spec['module']
 target={f'src/styles/{module}.tsx',f'src/styles/primary/{module}Primary.tsx',f'styles/{style}.storyboard.json','src/index.ts','src/Root.tsx'}
 if style=='three-d':target.add('src/styles/ClayModels.tsx')
 result={name:digest for name,digest in snapshot.items() if name in target or name.startswith('src/shared/')}
 if not target.issubset(result) or not any(n.startswith('src/shared/') for n in result):raise ValueError('Recorded style dependency snapshot is incomplete:'+style)
 return result
