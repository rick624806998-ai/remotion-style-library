"""Current v4 A/B keyframe/plan evidence; never an approval of nonexistent B movies."""
from pathlib import Path
import argparse,json,sys
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from qa_profile import ROOT,DEFAULT_OUT,read_profile,load_catalog
from showcase_qa import validate_plan,source_reference,rect_mask,metrics,worst_patch,frame_pixels_pass,FACE,AUXILIARY_ROI,sha
FRAMES=[35,75,100,160,175,200]

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,default=DEFAULT_OUT);parser.add_argument('--style',default='all');parser.add_argument('--ffmpeg',default='ffmpeg');args=parser.parse_args()
 profile=read_profile();out=args.out.expanduser().resolve();catalog=load_catalog()
 if args.style!='all':
  catalog=[s for s in catalog if s['id']==args.style]
  if not catalog:parser.error('Unknown canonical style id')
 reference=source_reference(args.ffmpeg,profile);face=rect_mask(FACE);rows=[]
 for style in catalog:
  sid=style['id'];declarations={};plans={};errors=[]
  for variant in ['A','B']:
   try:
    declarations[variant],plans[variant]=validate_plan(sid,variant,profile)
    errors.extend(variant+':'+e for e in declarations[variant]['errors'])
   except (ValueError,OSError) as e:errors.append(variant+':'+str(e))
  layouts=[];showcase_changed=False
  if len(plans)==2:
   layouts=[{'index':i,'A':a['layout'],'B':b['layout'],'changed':a['layout']!=b['layout']} for i,(a,b) in enumerate(zip(plans['A']['scenes'],plans['B']['scenes']))]
   showcase_changed=plans['A']['showcase']['layout']!=plans['B']['showcase']['layout']
  frames=[]
  for f in FRAMES:
   evidence={};images={};passed=True
   for v in ['A','B']:
    path=out/'frames'/(sid+('-B' if v=='B' else ''))/f'element-{f:03d}.jpeg'
    if not path.is_file():evidence[v]={'file':str(path),'pass':False,'error':'Missing current rendered A/B evidence'};passed=False;continue
    with Image.open(path) as im:
     size=im.size;actual=np.asarray(im.convert('RGB').resize((270,480),Image.Resampling.BOX));images[v]=actual
    current=plans.get(v,{});s=current.get('showcase',{});active=s.get('from',-1)<=f<s.get('from',-1)+s.get('duration',0)
    item={'file':str(path),'sha256':sha(path),'size':list(size),'primary_animation_active':active,'pass':bool(size[0]>=540 and size[1]>=960 and abs(size[0]/size[1]-9/16)<1e-8)}
    if not active:
     delta=np.abs(actual.astype(np.float32)-reference[f].astype(np.float32))/255;fm=metrics(delta,reference[f],actual,face);patch=worst_patch(delta,face)
     item['presenter_protected_face']={**fm,'worst_patch_mae_0_to_1':patch,'pass':frame_pixels_pass(fm,patch)};item['pass']=item['pass'] and item['presenter_protected_face']['pass']
    else:item['face_check']='Not applied: authored opaque animation-primary segment; presenter intentionally hidden.'
    evidence[v]=item;passed=passed and item['pass']
   difference=None
   if len(images)==2:
    active=any(x.get('primary_animation_active') for x in evidence.values())
    mask=np.ones((480,270),dtype=bool) if active else rect_mask(AUXILIARY_ROI)
    if active:mask[400:]=False
    difference=float(np.abs(images['A'].astype(float)-images['B'].astype(float))[mask].mean()/255)
   frames.append({'frame':f,'evidence':evidence,'rgb_layout_difference_observation':difference,'pixel_difference_is_a_hard_gate':False,'pass':passed})
  changed=sum(x['changed'] for x in layouts);passed=not errors and len(declarations)==2 and all(d['pass'] for d in declarations.values()) and changed>=2 and showcase_changed and all(f['pass'] for f in frames)
  rows.append({'id':sid,'pass':bool(passed),'errors':errors,'actual_plans':declarations,'support_changed_scenes':changed,'required_changed_scenes':2,'showcase_layout_changed':showcase_changed,'layout_declarations':layouts,'frames':frames})
 result={'treatment_id':'template-demo-v4','content':profile,'all_pass':profile['source_identity_pass'] and all(r['pass'] for r in rows),'scope':'current_A_B_plans_and_keyframes_only; B_full_video_not_verified','sample_frames':FRAMES,'styles':rows,'automatic_visual_hierarchy_approval':False,'method':'Fresh A/B SHA-bound images, actual plan boundary/component identity and at least2support layout changes plus a different primary composition declaration. Same-source face checks only apply outside each planned primary-animation interval. Grayscale/RGB differences are observations, not aesthetic or hierarchy approval.'}
 qa=out/'qa';qa.mkdir(parents=True,exist_ok=True);path=qa/('variant-validation.json' if args.style=='all' else f'variant-validation-{args.style}.json');path.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
 print(json.dumps({'all_pass':result['all_pass'],'style_results':{r['id']:r['pass'] for r in rows},'report':str(path)},ensure_ascii=False));return 0 if result['all_pass'] else 1
if __name__=='__main__':raise SystemExit(main())
