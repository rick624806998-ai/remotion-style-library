"""Build the reviewed v4 gallery and portable delivery; never renders or changes audio."""
from pathlib import Path
import argparse,hashlib,html,json,os,shutil,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from presentation_policy import check_project
STYLES=[('typography','文字动画','巨字重组，把表达变成节奏'),('flat-mg','扁平MG','实心矢量、形状变形与接力'),('hud','科技HUD','扫描、线框与动态信号'),('minimal','商务极简','留白、细线与从容的时间'),('data-viz','数据可视化','用真实字幕时长逐句展开'),('doodle','手绘涂鸦','笔迹、涂鸦与一杯咖啡'),('paper','拼贴剪纸','纸偶、撕边与层叠遮挡'),('pixel','复古像素','像素角色与量化游戏运动'),('three-d','3D动画','真实灯光、体积与空间镜头'),('mixed-media','影像混合','活动影像与胶片蒙太奇')]
LATE={'minimal','doodle','three-d','mixed-media'}
SAMPLE_ZIP='数字人_十风格模板样片_v4.zip'
PROJECT_ZIP='数字人_十风格Remotion工程_v4.zip'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def require(c,m):
 if not c:raise RuntimeError(m)
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def archive(path,items):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
  for source,name in items:z.write(source,name)
 with zipfile.ZipFile(path) as z:require(z.testzip() is None,'ZIP CRC failure')
 return {'file':path.name,'size_bytes':path.stat().st_size,'sha256':sha(path),'crc_pass':True,'entries':len(items)}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,default=ROOT.parent/'制作输出/digital-human-template-demo-v4');p.add_argument('--ffmpeg',default=shutil.which('ffmpeg'));a=p.parse_args();out=a.out.resolve()
 tech=read(out/'qa/technical-validation.json');lock=read(ROOT/'styles/baseline-lock.json')
 require(tech.get('treatment_id')=='template-demo-v4' and tech.get('technical_all_pass') and tech.get('release_all_pass'),'Complete current technical and recorded presentation reviews first.')
 require(lock.get('treatmentId')=='template-demo-v4' and lock.get('version')=='4.0.0','Freeze the current verified v4 project first.')
 require(sha(ROOT/'content/hotpot.json')==lock['contentFileSha256'],'Content changed after freezing.')
 for style in lock['styles']:
  for file,digest in style['sourceHashes'].items():require((ROOT/file).is_file() and sha(ROOT/file)==digest,'Frozen style source changed:'+file)
 for file,digest in lock['sharedHashes'].items():require((ROOT/file).is_file() and sha(ROOT/file)==digest,'Frozen shared file changed:'+file)
 review=check_project(ROOT,'rendered',style='all',variant='A',render_directory=out)
 require(review.get('actual_qa_pass'),'Current10A rendered presentation reviews must pass.')
 require(a.ffmpeg,'FFmpeg unavailable; run Skill bootstrap/doctor or pass --ffmpeg.')
 cards=[];videos=[];(out/'posters').mkdir(exist_ok=True)
 for i,(id,name,note) in enumerate(STYLES,1):
  file=f'{i:02d}_{name}.mp4';video=out/file;row=next(x for x in tech['videos'] if x['id']==id);frozen=next(x for x in lock['styles'] if x['id']==id)
  require(row.get('pass') and sha(video)==row['sha256']==frozen['reference']['sha256'],f'Stale individual output:{id}')
  poster=out/'posters'/f'{id}.jpg';frame=175 if id in LATE else 100
  subprocess.run([a.ffmpeg,'-hide_banner','-loglevel','error','-nostdin','-y','-i',str(video),'-vf',f'select=eq(n\\,{frame}),scale=360:640','-frames:v','1','-q:v','2',str(poster)],check=True,capture_output=True)
  seconds=3.48 if id in LATE else 3.36
  videos.append({'id':id,'name':name,'file':file,'sha256':sha(video),'size_bytes':video.stat().st_size,'primary_animation_frames':87 if id in LATE else 84,'primary_animation_seconds':seconds,'total_frames':212})
  cards.append(f'''<article class="card"><div class="meta"><span class="num">{i:02d}</span><span>{html.escape(name)}</span><span class="tag">动画主场 {seconds:.2f}s</span></div><video controls playsinline preload="none" poster="posters/{id}.jpg" src="{html.escape(file)}"></video><div class="foot"><p>{html.escape(note)}</p><a download href="{html.escape(file)}">下载样片 ↗</a></div></article>''')
 sample=archive(out/SAMPLE_ZIP,[(out/v['file'],'数字人_十种风格样片/'+v['file']) for v in videos])
 fixed=['README.md','AGENTS.md','.skill-project.json','package.json','package-lock.json','tsconfig.json','remotion.config.ts','requirements-runtime.txt','docs/WORKFLOW.md','docs/presentation-policy.md','docs/presentation-policy-schema.md','public/source.mp4','public/portrait.jpg','public/detail.jpg','public/voice.wav']
 scripts=['catalog.mjs','planner.mjs','plan.mjs','render.mjs','python.mjs','portable.py','review-server.mjs','build_audio.py','verify.py','qa_profile.py','showcase_qa.py','qa_selftest.py','merge_rechecks.py','presentation_policy.py','presentation_guard.mjs','freeze_baseline.mjs','check_baseline.mjs','verify_variants.py','build_delivery.py','make_preview.py','build_review.py']
 files=[ROOT/name for name in fixed]+[ROOT/'scripts'/name for name in scripts]
 for folder in ['src','styles','plans','content','tests','public/fonts','public/audio','docs/qa','references/current']:
  files.extend((ROOT/folder).rglob('*'))
 files=sorted({f for f in files if f.is_file() and not any(part in {'__pycache__','node_modules','.venv','.git'} for part in f.relative_to(ROOT).parts) and f.suffix not in {'.pyc','.log','.zip'}},key=lambda f:f.relative_to(ROOT).as_posix())
 for name in fixed+['scripts/'+x for x in scripts]:require((ROOT/name).is_file(),'Required portable file missing:'+name)
 project=archive(out/PROJECT_ZIP,[(f,'digital-human-template-demo-v4/'+f.relative_to(ROOT).as_posix()) for f in files])
 css='''*{box-sizing:border-box}body{margin:0;background:#eeede5;color:#203c36;font-family:system-ui,"Noto Sans SC",sans-serif}.wrap{max-width:1460px;margin:auto;padding:52px 36px 48px}.eyebrow{font-size:12px;letter-spacing:4px;font-weight:700}header{display:flex;gap:28px;align-items:end;justify-content:space-between;margin-bottom:42px}h1{font-size:clamp(32px,4vw,62px);line-height:1.12;margin:20px 0 18px;letter-spacing:-2px}header p{font-size:16px;color:#5b6e65;line-height:1.8;margin:0}.actions{display:flex;gap:10px;flex-wrap:wrap}.actions a{background:#244c42;color:#fff5df;padding:13px 18px;border-radius:30px;text-decoration:none;font-size:14px}.actions a+ a{background:#fff8e7;color:#244c42}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:25px 20px}.card{overflow:hidden;background:#faf7ed;border:1px solid #d9dfd3;border-radius:15px;box-shadow:0 4px 12px #203c3605}.meta{display:flex;gap:8px;align-items:center;padding:14px 12px;font-size:14px;font-weight:650}.num{font-size:11px;color:#809489}.tag{margin-left:auto;font-size:10px;color:#698071;font-weight:500}video{width:100%;aspect-ratio:9/16;display:block;background:#1a302c}.foot{padding:0 14px 17px}.foot p{color:#64756b;font-size:12px;min-height:32px;line-height:1.5}.foot a{color:#244c42;font-size:13px;text-decoration:none;border-bottom:1px solid #bbccbd;padding-bottom:3px}footer{margin-top:34px;font-size:12px;color:#758276;line-height:1.8}@media(max-width:1050px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}header{display:block}.actions{margin-top:24px}}@media(max-width:720px){.wrap{padding:32px 14px}.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:18px 10px}.tag{display:none}.meta{padding:12px 9px;font-size:13px}header p{font-size:14px}h1{letter-spacing:-1px}}'''
 page=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>十种表达方式 · 数字人模板样片 v4</title><style>{css}</style><body><main class="wrap"><header><div><div class="eyebrow">STYLE LIBRARY / VOL.04</div><h1>同一句话，<br>十种表达方式。</h1><p>完整数字人口播 · 独立视觉风格 · 点击播放对比<br>每款都有超过三分之一时长的动画主场景。</p></div><div class="actions"><a download href="{SAMPLE_ZIP}">下载十条样片 ↓</a><a download href="{PROJECT_ZIP}">下载 Remotion 工程 ↓</a></div></header><section class="grid">{''.join(cards)}</section><footer>每条 8.48 秒 · 1080 × 1920 · 原声与字幕完整保留<br>切换播放时，其余样片会自动暂停。</footer></main><script>document.querySelectorAll('video').forEach(v=>v.addEventListener('play',()=>document.querySelectorAll('video').forEach(o=>{{if(o!==v)o.pause()}})));</script></body></html>'''
 (out/'index.html').write_text(page,encoding='utf-8')
 manifest={'version':'4.0.0','treatment_id':'template-demo-v4','source_sha256':read(ROOT/'content/hotpot.json')['sourceHash'],'videos':videos,'archives':[sample,project],'presentation_status':review['status'],'automatic_visual_judgement':False,'preview_url':'http://localhost:3071/','b_scope':'plans and keyframes only; no full-video approval'}
 write(out/'delivery-manifest.json',manifest);print(json.dumps({'all_pass':True,'videos':len(videos),'archives':manifest['archives'],'index':str(out/'index.html')},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
