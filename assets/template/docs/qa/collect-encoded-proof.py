"""Prepare source-bound artifacts only. This script never writes a visual PASS or policy proof."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import hashlib,subprocess,json,importlib.util,sys

PROJECT=Path(__file__).resolve().parents[2]
OUTPUT=PROJECT.parent/'制作输出/digital-human-template-demo-v4'
SKILL=Path(r'C:\Users\Admin\.codex\skills\remotion-style-library')
BIN=SKILL/'runtime/windows-x64/ffmpeg/bin'
NODE=SKILL/'runtime/windows-x64/nodejs/node.exe'
digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('presentation_policy',SKILL/'scripts/presentation_policy.py')
policy_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(policy_module)
policy=json.loads((PROJECT/'content/presentation-policy.json').read_text(encoding='utf-8'))
catalog=json.loads(subprocess.check_output([str(NODE),'--input-type=module','-e','import {CATALOG} from "./scripts/catalog.mjs";console.log(JSON.stringify(CATALOG));'],cwd=PROJECT))

def prepare(item):
    number,style=item;sid=style['id'];clip=next(c for c in policy['clips'] if c['style_id']==sid and c['variant']=='A')
    main=next(s for s in clip['segments'] if s['lead']=='style_animation')
    source=OUTPUT/f'{number:02}_{style["name"]}.mp4';before=source.stat()
    probe=json.loads(subprocess.check_output([str(BIN/'ffprobe.exe'),'-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration','-of','json',str(source)]))['streams'][0]
    assert probe['nb_frames']=='212' and probe['r_frame_rate']=='25/1' and probe['width']==1080 and probe['height']==1920,probe
    assert source.stat().st_size==before.st_size
    render_sha=digest(source);reference=PROJECT/'references/current'/source.name;reference.parent.mkdir(parents=True,exist_ok=True);reference.write_bytes(source.read_bytes());assert digest(reference)==render_sha
    folder=PROJECT/'docs/qa/proof'/sid;folder.mkdir(parents=True,exist_ok=True)
    frames=[59,60,64,75,85,100,124,125,136,143,144] if main['from']==60 else [124,125,132,144,159,160,166,175,191,200,211]
    select='+'.join(f'eq(n,{f})' for f in frames)
    subprocess.run([str(BIN/'ffmpeg.exe'),'-v','error','-y','-i',str(source),'-vf',f"select='{select}',scale=648:1152",'-fps_mode','vfr','-q:v','2',str(folder/'extract-%03d.jpg')],check=True)
    rows=[];contact=Image.new('RGB',(1620,1008),'#dddddd')
    for i,frame in enumerate(frames):
        target=folder/f'encoded-f{frame:03}.jpg';(folder/f'extract-{i+1:03}.jpg').replace(target)
        image=Image.open(target).convert('RGB');x=i%6*270;y=i//6*504;contact.paste(image.resize((270,480)),(x,y+24));ImageDraw.Draw(contact).text((x+4,y+5),f'Encoded {sid} A {frame:03} / {frame/25:.2f}s',fill='black')
        rows.append({'path':str(target.relative_to(PROJECT)).replace('\\','/'),'sha256':digest(target),'render_sha256':render_sha,'frame':frame})
    contact_file=folder/'encoded-contact.jpg';contact.save(contact_file,quality=96)
    result={'style_id':sid,'variant':'A','purpose':'template_demo','treatment_id':'template-demo-v4','render':{'path':str(reference.relative_to(PROJECT)).replace('\\','/'),'sha256':render_sha},'outputFile':str(source),'outputBytes':source.stat().st_size,'planning_sha256':policy_module.planning_fingerprint(clip),'primaryInterval':[main['from'],main['from']+main['duration']],'primaryFramesPlanned':main['duration'],'fps':25,'probe':probe,'encodedFrames':rows,'contact':str(contact_file.relative_to(PROJECT)).replace('\\','/'),'approval':'unreviewed artifacts only; no automatic visual approval'}
    (folder/'extraction-manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return result

if __name__=='__main__':
    selected=set(sys.argv[1:]);items=[(i,s) for i,s in enumerate(catalog,1) if not selected or s['id'] in selected]
    with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(prepare,items))
    index=PROJECT/'docs/qa/encoded-artifact-index.json';previous=json.loads(index.read_text(encoding='utf-8'))['artifacts'] if index.exists() else []
    merged={x['style_id']:x for x in previous};merged.update({x['style_id']:x for x in results});all_results=[merged[s['id']] for s in catalog if s['id'] in merged]
    index.write_text(json.dumps({'treatment_id':'template-demo-v4','artifacts':all_results,'approval':'prepared, not visually approved'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'prepared':len(results),'encodedFrames':sum(len(r['encodedFrames']) for r in results),'styleIds':[r['style_id'] for r in results]},ensure_ascii=False))
