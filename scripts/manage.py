"""Portable Skill entrypoint. Standard-library only; no account or current-chat state."""
from __future__ import annotations
import argparse,ast,hashlib,json,os,platform,re,shutil,subprocess,sys,zipfile
from pathlib import Path

SKILL=Path(__file__).resolve().parents[1]
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
if hasattr(sys.stderr,'reconfigure'):sys.stderr.reconfigure(encoding='utf-8',errors='replace')
TEMPLATE=SKILL/'assets/template'
RUNTIME=SKILL/'runtime/windows-x64'
WIN64=os.name=='nt' and platform.machine().lower() in {'amd64','x86_64'}
SCIENCE_PROBE="import sys,numpy,scipy,PIL,yaml;actual=(numpy.__version__,scipy.__version__,PIL.__version__,yaml.__version__);assert actual==('1.26.4','1.13.1','10.4.0','6.0.2'),str(actual);print(sys.version);print(*actual)"
SKILL_VERSION='1.3.0'
sys.path.insert(0,str(SKILL/'scripts'))
from presentation_policy import check_project,execution_allowed

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def host_node_platform():return {'Windows':'win32','Darwin':'darwin','Linux':'linux'}.get(platform.system())

def is_native_node(candidate):
    if not candidate:return False
    path=Path(candidate)
    if platform.system()!='Windows':
        if path.suffix.lower() in {'.exe','.cmd','.bat'}:return False
        try:
            with path.open('rb') as stream:
                if stream.read(2)==b'MZ':return False
        except OSError:return False
    try:
        result=subprocess.run([str(candidate),'-p','process.platform'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=10)
        return result.returncode==0 and result.stdout.strip()==host_node_platform()
    except (OSError,subprocess.SubprocessError):return False

def private_node():
    p=RUNTIME/'nodejs/node.exe'
    candidate=str(p) if WIN64 and p.is_file() else shutil.which('node')
    return candidate if is_native_node(candidate) else None

def native_npm_command(project=None):
    """Run npm's JS CLI with a verified host-native Node, never a foreign wrapper."""
    binary=private_node()
    if not binary:return None
    if WIN64 and (RUNTIME/'nodejs/node_modules/npm/bin/npm-cli.js').is_file():return [binary,str(RUNTIME/'nodejs/node_modules/npm/bin/npm-cli.js')]
    folders={Path(binary).resolve().parent}
    try:
        probe=subprocess.run([binary,'-p','process.execPath'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=10)
        if probe.returncode==0 and Path(probe.stdout.strip()).is_file():folders.add(Path(probe.stdout.strip()).resolve().parent)
    except (OSError,subprocess.SubprocessError):pass
    candidates=[]
    for folder in folders:
        candidates.extend([folder/'node_modules/npm/bin/npm-cli.js',folder.parent/'lib/node_modules/npm/bin/npm-cli.js'])
        wrapper=folder/('npm.cmd' if os.name=='nt' else 'npm')
        if wrapper.is_file() and wrapper.resolve().name=='npm-cli.js':candidates.append(wrapper.resolve())
    wrapper=shutil.which('npm')
    if wrapper and Path(wrapper).resolve().name=='npm-cli.js':candidates.append(Path(wrapper).resolve())
    for cli in candidates:
        if not cli.is_file():continue
        if platform.system()!='Windows' and any((parent/'node.exe').is_file() for parent in list(cli.resolve().parents)[:5]):continue
        return [binary,str(cli.resolve())]
    return None
def private_python(project):
    p=RUNTIME/'python/python.exe'
    if WIN64 and p.is_file():return str(p)
    p=project/('.venv/Scripts/python.exe' if os.name=='nt' else '.venv/bin/python')
    return str(p) if p.is_file() else sys.executable
def environment(project):
    env=os.environ.copy();parts=[]
    node=private_node()
    if node:parts.append(str(Path(node).parent))
    py=private_python(project);parts.append(str(Path(py).parent))
    if WIN64 and (RUNTIME/'ffmpeg/bin').is_dir():parts.append(str(RUNTIME/'ffmpeg/bin'))
    env['PATH']=os.pathsep.join(parts+[env.get('PATH','')])
    env['PYTHONUTF8']='1';env['PYTHONIOENCODING']='utf-8'
    env['STYLE_SKILL_DIR']=str(SKILL)
    return env
def execute(args,project,check=True,capture=False):
    return subprocess.run([str(x) for x in args],cwd=project,env=environment(project),check=check,
        capture_output=capture,text=capture,encoding='utf-8' if capture else None,errors='replace' if capture else None)
def node(project):
    n=private_node()
    if not n:raise RuntimeError('Host-native Node.js is missing. On Linux/WSL or macOS install matching native Node/npm; Windows node.exe/npm.cmd from an inherited PATH are not supported on Unix. Windows x64 can use the full edition.')
    return n
def npm(project,*args):
    command=native_npm_command(project)
    if not command:raise RuntimeError('Host-native Node/npm are required. A Windows npm wrapper on Linux/WSL or macOS is not a usable native npm installation; install Node with npm for the actual host.')
    return execute([*command,*args],project)
def scripts(project,name,*args):return execute([node(project),project/'scripts'/name,*args],project)
def python_script(project,name,*args):return execute([private_python(project),project/'scripts'/name,*args],project)

def browser_binaries(project):
    folder=project/'node_modules/.remotion/chrome-headless-shell'
    return [p for p in folder.rglob('*') if p.is_file() and p.name in {'headless_shell','chrome-headless-shell','chrome-headless-shell.exe'}] if folder.is_dir() else []

def baseline_info(template=None):
    """Read the active package binding; the legacy JSON filename is not its identity."""
    base=Path(template or TEMPLATE);content=read(base/'content/hotpot.json')
    lock=read(base/'styles/baseline-lock.json') if (base/'styles/baseline-lock.json').is_file() else {}
    policy=read(base/'content/presentation-policy.json') if (base/'content/presentation-policy.json').is_file() else {}
    return {'skillVersion':SKILL_VERSION,'contentFile':'content/hotpot.json','contentId':content['id'],
            'treatmentId':content.get('treatment_id',lock.get('treatmentId')),'purpose':policy.get('purpose',content.get('purpose')),
            'durationFrames':content.get('durationInFrames',round(content['durationMs']/1000*content['fps'])),
            'fps':content['fps'],'width':content['width'],'height':content['height'],'sourceSha256':content.get('sourceHash'),
            'contentSha256':digest(base/'content/hotpot.json'),
            'policySha256':digest(base/'content/presentation-policy.json') if policy else None,
            'lockSha256':digest(base/'styles/baseline-lock.json') if lock else None,
            'referenceVideos':[{'styleId':s['id'],**s['reference']} for s in lock.get('styles',[]) if s.get('reference')],
            'approvalScope':'Packaged A reference videos only; B plans/keyframes are not encoded-video approval. New renders require their own output QA.',
            'referenceIndex':'references/current-baseline.json',
            'galleryIndex':'assets/references/index.html' if (SKILL/'assets/references/index.html').is_file() else None}

def inject_presentation_guards(project):
    """Idempotent on new working copies, including already guarded v4 templates."""
    for name in ['presentation_policy.py','presentation_guard.mjs']:
        source=SKILL/'scripts'/name;target=project/'scripts'/name
        if not target.is_file() or target.read_bytes()!=source.read_bytes():shutil.copyfile(source,target)
    for name,phase,entry in [('plan.mjs','planning','plan'),('render.mjs','planning','render'),('freeze_baseline.mjs','rendered','freeze')]:
        path=project/'scripts'/name;source=path.read_text(encoding='utf-8')
        prelude=f"import {{assertPresentationPolicy as _presentationPolicyGuard}} from './presentation_guard.mjs';\n_presentationPolicyGuard({{phase:'{phase}',entry:'{entry}'}});\n"
        existing=re.findall(r"(?:_presentationPolicyGuard|assertPresentationPolicy)\s*\(\s*\{\s*phase\s*:\s*['\"]([^'\"]+)['\"]\s*,\s*entry\s*:\s*['\"]([^'\"]+)['\"]\s*\}\s*\)\s*;",source)
        if existing==[(phase,entry)]:continue
        # Repair the known repeated 1.2 injection, rather than adding a third import.
        source=re.sub(r"import\s*\{\s*assertPresentationPolicy(?:\s+as\s+_presentationPolicyGuard)?\s*\}\s*from\s*['\"]\./presentation_guard\.mjs['\"];\s*\r?\n(?:_presentationPolicyGuard|assertPresentationPolicy)\s*\(\s*\{[^\n]+\}\s*\)\s*;\s*\r?\n",'',source)
        path.write_text(prelude+source.lstrip('\ufeff\r\n'),encoding='utf-8')
    path=project/'scripts/verify.py';source=path.read_text(encoding='utf-8');tree=ast.parse(source);line=0
    calls=sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_presentation_guard' for n in ast.walk(tree))
    if calls>1:
        source=re.sub(r"\n?import sys as _presentation_sys\r?\nfrom pathlib import Path as _PresentationPath\r?\n_presentation_sys\.path\.insert\(0,str\(_PresentationPath\(__file__\)\.resolve\(\)\.parent\)\)\r?\nfrom presentation_policy import guard_current_cli as _presentation_guard\r?\n_presentation_guard\(['\"]planning['\"]\)\r?\n",'',source)
        tree=ast.parse(source);calls=0
    for index,item in enumerate(tree.body):
        if (index==0 and isinstance(item,ast.Expr) and isinstance(item.value,ast.Constant) and isinstance(item.value.value,str)) or isinstance(item,ast.ImportFrom) and item.module=='__future__':line=item.end_lineno
        else:break
    injection="\nimport sys as _presentation_sys\nfrom pathlib import Path as _PresentationPath\n_presentation_sys.path.insert(0,str(_PresentationPath(__file__).resolve().parent))\nfrom presentation_policy import guard_current_cli as _presentation_guard\n_presentation_guard('planning')\n"
    if not calls:
        lines=source.splitlines(keepends=True);path.write_text(''.join(lines[:line])+injection+''.join(lines[line:]),encoding='utf-8')
    package=read(project/'package.json');command='node scripts/python.mjs presentation_policy.py --project .'
    if package.setdefault('scripts',{}).get('presentation:check')!=command:
        package['scripts']['presentation:check']=command
        (project/'package.json').write_text(json.dumps(package,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def presentation_gate(project,phase='planning',style='all',variant='A',render_directory=None):
    result=check_project(project,phase,style,variant,node=private_node() or 'node',render_directory=render_directory)
    print(f"Presentation policy: {result['status']}; phase={phase}; automatic visual judgement=false",flush=True)
    if not execution_allowed(result,phase):raise RuntimeError('Presentation policy incomplete: '+json.dumps(result,ensure_ascii=False))
    return result

def init(args):
    target=args.project.expanduser().resolve()
    if target==TEMPLATE or SKILL in target.parents:raise RuntimeError('Create the working project outside the Skill folder.')
    if target.exists() and (not target.is_dir() or any(target.iterdir())):raise RuntimeError('Project already contains files; refusing to overwrite user work.')
    if args.offline and not WIN64:raise RuntimeError('Offline binaries target Windows x64; bootstrap matching dependencies on this platform.')
    if args.offline and not (TEMPLATE/'node_modules/@remotion/cli').is_dir():raise RuntimeError('Offline dependencies are absent. Use the Windows full edition or bootstrap --install.')
    current=baseline_info()
    if args.mode=='baseline' and (current['purpose']!='template_demo' or not read(TEMPLATE/'content/presentation-policy.json').get('clips')):
        raise RuntimeError('The active baseline must include its current template_demo policy and reference evidence; do not invent a historical replacement policy.')
    shutil.copytree(TEMPLATE,target,dirs_exist_ok=True,ignore=shutil.ignore_patterns('node_modules','out','__pycache__','.git','.venv','.DS_Store'))
    if args.offline:
        if not WIN64:raise RuntimeError('The included offline dependencies target Windows x64. Rebuild on this platform with bootstrap --install.')
        print('Copying complete offline Remotion dependencies...',flush=True)
        shutil.copytree(TEMPLATE/'node_modules',target/'node_modules',dirs_exist_ok=True)
    meta={'skill':'remotion-style-library','skillVersion':SKILL_VERSION,'mode':args.mode,'baselineContentId':current['contentId'],'baselineSourceSha256':current['sourceSha256'],'baselineContentFile':current['contentFile'],'baseline':current,'sourcePackage':'remotion-style-library@'+SKILL_VERSION,
          'presentationPolicyRequired':True,'presentationPolicyVersion':1,'presentationPolicyStatus':'pending' if args.mode=='new' else 'packaged_current_reference_only; new_renders_need_current_QA'}
    (target/'.skill-project.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    if args.mode=='new':
        policy={'version':1,'purpose':args.purpose,'clips':[]}
        inject_presentation_guards(target)
        (target/'content/presentation-policy.json').write_text(json.dumps(policy,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Working project created: {target}')
    if args.mode=='new':print('New-content mode: adapt actual media, captions and storyboards before rendering; the shipped benchmark is not a substitute.')
    else:print('Current baseline copied byte-for-byte: '+current['contentId']+'. Shipped A policy/proof covers packaged reference files; B has no full-video approval. Rerendered outputs need current QA.')

def bootstrap(args):
    p=args.project.resolve();need=not (p/'node_modules/@remotion/cli/remotion-cli.js').is_file()
    if need and WIN64 and (TEMPLATE/'node_modules/@remotion/cli').is_dir():
        print('Restoring bundled Windows Remotion dependencies...',flush=True);shutil.copytree(TEMPLATE/'node_modules',p/'node_modules',dirs_exist_ok=True)
    elif need:
        if not args.install:raise RuntimeError('npm dependencies missing; rerun bootstrap --install to rebuild for this platform.')
        npm(p,'ci','--no-audit','--no-fund')
    binaries=browser_binaries(p)
    if not binaries:
        if not args.install:raise RuntimeError('Remotion browser missing; bootstrap --install downloads the matching bundled browser.')
        execute([node(p),p/'node_modules/@remotion/cli/remotion-cli.js','browser','ensure'],p)
    py=private_python(p)
    probe=execute([py,'-I','-c',SCIENCE_PROBE],p,check=False,capture=True)
    if probe.returncode:
        if not args.install:raise RuntimeError('Python verification dependencies missing; rerun bootstrap --install.')
        if WIN64 and (RUNTIME/'python/python.exe').is_file():raise RuntimeError('The private Python bundle is incomplete. Repair the full package rather than installing globally.')
        base=Path(p/'.venv')
        if not base.exists():
            import venv
            try:venv.EnvBuilder(with_pip=True).create(base)
            except (subprocess.CalledProcessError,RuntimeError) as e:
                raise RuntimeError('Python venv/ensurepip is unavailable. Prepare Python with venv support, or use PyPA virtualenv to create .venv in this project, then rerun bootstrap --install. No system packages were installed.') from e
        py=private_python(p);execute([py,'-m','pip','install','-r',p/'requirements-runtime.txt'],p)
    print('Runtime dependencies ready. Run doctor, then check or render.')

def doctor(args):
    p=args.project.resolve();env=environment(p);checks=[]
    system=platform.system();machine=platform.machine().lower()
    if system=='Darwin':
        version=platform.mac_ver()[0]
        checks.append({'check':'Remotion macOS requirement','pass':bool(version) and int(version.split('.')[0])>=15 and machine in {'arm64','x86_64'},'result':f'macOS {version}; {machine}; requires macOS 15+ on arm64/x64'})
    elif system=='Linux':
        libc,version=platform.libc_ver();parts=tuple(int(x) for x in version.split('.')[:2]) if version else (0,0)
        distro=platform.freedesktop_os_release().get('ID','') if hasattr(platform,'freedesktop_os_release') else ''
        checks.append({'check':'Remotion Linux requirement','pass':libc=='glibc' and parts>=(2,35) and machine in {'x86_64','aarch64','arm64'} and distro!='nixos','result':f'{distro}; {libc} {version}; {machine}; requires glibc >= 2.35 on arm64/x64; Alpine/NixOS unsupported'})
    else:checks.append({'check':'Remotion Windows requirement','pass':WIN64,'result':f'{system} {machine}; this edition supports Windows x64'})
    def inspect(label,cmd):
        if not cmd or not cmd[0]:checks.append({'check':label,'pass':False,'error':'not found'});return
        try:
            r=execute(cmd,p,check=False,capture=True);checks.append({'check':label,'pass':r.returncode==0,'result':(r.stdout+r.stderr).strip().splitlines()[:3]})
        except Exception as e:checks.append({'check':label,'pass':False,'error':str(e)})
    inspect('Node',[private_node(),'--version'])
    npm_command=native_npm_command(p)
    if npm_command:inspect('Host-native npm',npm_command+['--version'])
    else:checks.append({'check':'Host-native npm','pass':False,'error':'Matching native Node/npm are required. Windows npm/node wrappers inherited into Linux/WSL or macOS PATH are not native dependencies.'})
    inspect('Python scientific runtime (locked versions)',[private_python(p),'-I','-c',SCIENCE_PROBE])
    for name in ['ffmpeg','ffprobe']:inspect(name,[shutil.which(name,path=env['PATH']),'-version'])
    ffmpeg=shutil.which('ffmpeg',path=env['PATH'])
    if ffmpeg:
        for flag,required in [('-filters',{'blackdetect','loudnorm','overlay','concat'}),('-encoders',{'libx264','aac'})]:
            try:
                result=execute([ffmpeg,'-hide_banner',flag],p,check=False,capture=True)
                available={line.split()[1] for line in (result.stdout+result.stderr).splitlines() if len(line.split())>1}
                missing=sorted(required-available)
                checks.append({'check':f'FFmpeg {flag[1:]} needed by QA/preview','pass':result.returncode==0 and not missing,'missing':missing})
            except Exception as e:checks.append({'check':f'FFmpeg {flag[1:]}','pass':False,'error':str(e)})
    cli=p/'node_modules/@remotion/cli/remotion-cli.js';checks.append({'check':'complete Remotion CLI and lock','pass':cli.is_file() and (p/'package-lock.json').is_file()})
    if cli.is_file():inspect('Remotion CLI',[private_node(),cli,'--help'])
    binaries=browser_binaries(p)
    inspect('Remotion bundled browser',[str(binaries[0]),'--version'] if binaries else [])
    fonts=read(SKILL/'references/font-assets.json')['fonts']
    for f in fonts:
        local=p/'public'/f['staticFilePath'];checks.append({'check':f['cssFamily'],'pass':local.is_file() and digest(local)==f['sha256']})
    report={'skillVersion':SKILL_VERSION,'platform':platform.platform(),'offlineWindowsRuntime':WIN64 and (RUNTIME/'python/python.exe').is_file(),'project':str(p),'all_pass':all(x['pass'] for x in checks),'checks':checks}
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if SKILL not in p.parents and p!=SKILL:
        (p/'docs').mkdir(exist_ok=True);(p/'docs/environment-check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if not report['all_pass']:raise RuntimeError('Environment checks failed. Resolve the listed dependencies before claiming a render.')

def require_project(p,allow_template=False):
    if not allow_template and (p==SKILL or SKILL in p.parents):raise RuntimeError('The bundled template is read-only for normal use. Run init into a working directory outside the Skill first.')
    if not (p/'package.json').is_file():raise RuntimeError('Not a working project. Run init first.')
def guard_new_content(p):
    marker=p/'.skill-project.json'
    if marker.is_file():
        meta=read(marker)
        if meta.get('mode')!='new':return
        baseline_id=meta.get('baselineContentId') or meta.get('baseline',{}).get('contentId') or baseline_info()['contentId']
        if read(p/meta.get('baselineContentFile','content/hotpot.json')).get('id')==baseline_id:
            raise RuntimeError('New-content mode still has the shipped baseline binding ('+baseline_id+'). Adapt the actual user media, content identity and storyboards first; the bundled sample is not new input.')

def install(args):
    if args.destination:base=args.destination.expanduser().resolve()
    elif args.agent=='claude-code':base=Path.home()/'.claude/skills'
    elif args.agent=='workbuddy':base=Path.home()/'.codebuddy/skills'
    else:
        legacy=Path(os.environ.get('CODEX_HOME',str(Path.home()/'.codex')))/'skills'
        base=legacy if legacy.is_dir() else Path.home()/'.agents/skills'
    target=base/'remotion-style-library'
    if target==SKILL:print(f'Already installed: {target}');return
    if SKILL in target.parents:raise RuntimeError('Install destination would recursively copy the Skill into itself. Choose a separate skills directory.')
    if target.exists():raise RuntimeError(f'Existing skill preserved: {target}. Choose a different destination or explicitly replace it after review.')
    base.mkdir(parents=True,exist_ok=True)
    print(f'Installing complete Skill to {target} ...',flush=True)
    shutil.copytree(SKILL,target,ignore=shutil.ignore_patterns('__pycache__'))
    invocation='/remotion-style-library' if args.agent=='claude-code' else ('Use the remotion-style-library skill' if args.agent=='workbuddy' else '$remotion-style-library')
    print(f'Installed: {target}\nAgent: {args.agent}. Invoke {invocation}. If it is not visible, reload the agent or start a new session.')

def bundle(args):
    out=args.output.expanduser().resolve();out.parent.mkdir(parents=True,exist_ok=True)
    if SKILL in out.parents:raise RuntimeError('Write the archive outside the Skill directory.')
    if args.edition=='windows-full' and not (RUNTIME/'runtime-manifest.json').is_file():raise RuntimeError('Windows runtime is not fully assembled.')
    count=0
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for current,dirs,files in os.walk(SKILL):
            dirs[:]=[d for d in dirs if d not in {'__pycache__','.git','.venv'} and not (Path(current).name=='node_modules' and d=='.cache') and (args.edition=='windows-full' or d not in {'node_modules','runtime'})]
            for name in files:
                p=Path(current)/name
                if name.endswith('.log') or name=='.DS_Store':continue
                z.write(p,Path('remotion-style-library')/p.relative_to(SKILL));count+=1
    with zipfile.ZipFile(out) as z:
        bad=z.testzip()
        if bad:raise RuntimeError(f'Archive CRC failure: {bad}')
    print(json.dumps({'file':str(out),'edition':args.edition,'members':count,'bytes':out.stat().st_size,'sha256':digest(out)},ensure_ascii=False,indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__+' Init defaults to new final_video work; explicit baseline preserves the current reviewed template_demo reference.');sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('baseline-info',help='Read the active packaged sample identity, timing, purpose and reference scope without copying or rendering.')
    for name in ['init','bootstrap','doctor','check','plan','switch','render','verify','review','audio','preview','review-build','freeze','variants','presentation-check']:
        s=sub.add_parser(name);s.add_argument('--project',type=Path,required=True)
        s.add_argument('--allow-template',action='store_true',help='Package maintainers only: explicitly allow writing the bundled template.')
        if name=='init':
            s.add_argument('--offline',action='store_true');s.add_argument('--mode',choices=['baseline','new'],default='new',help='Default:new. baseline preserves the current reviewed v4 template_demo policy/proof and frozen files; new renders still need their own QA.')
            s.add_argument('--purpose',choices=['final_video','template_demo'],default='final_video',help='New-work purpose(default:final_video). template_demo requires each selected clip to meet its own ceil(frames/3) primary-animation quota.')
        if name=='bootstrap':s.add_argument('--install',action='store_true')
        if name in {'plan','switch','render','verify','freeze','presentation-check'}:s.add_argument('--style',default='all' if name in {'render','verify','freeze','presentation-check'} else 'three-d');s.add_argument('--variant',choices=['A','B'],default='A')
        if name=='switch':s.add_argument('--from',dest='previous_style')
        if name in {'render','verify','review','preview','review-build','freeze','variants'}:s.add_argument('--out',type=Path)
        if name=='render':
            s.add_argument('--frames');s.add_argument('--scale',default='1')
            s.add_argument('--gl',choices=['angle','egl','swiftshader','swangle','vulkan','angle-egl'],help='Override the native renderer. Linux defaults to software swangle; other systems use angle.')
        if name=='review':s.add_argument('--port',type=int,default=3016)
        if name=='presentation-check':
            s.add_argument('--phase',choices=['planning','rendered'],default='planning');s.add_argument('--report',type=Path);s.add_argument('--render-dir',type=Path)
    s=sub.add_parser('install');s.add_argument('--destination',type=Path);s.add_argument('--agent',choices=['codex','claude-code','workbuddy'],default='codex')
    s=sub.add_parser('bundle');s.add_argument('--edition',choices=['portable','windows-full'],required=True);s.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='baseline-info':print(json.dumps(baseline_info(),ensure_ascii=False,indent=2));return
    if args.command=='init':init(args);return
    if args.command=='install':install(args);return
    if args.command=='bundle':bundle(args);return
    p=args.project.expanduser().resolve();require_project(p,allow_template=args.allow_template or args.command=='doctor')
    if args.command=='presentation-check':
        result=check_project(p,args.phase,args.style,args.variant,node=private_node() or 'node',render_directory=args.render_dir)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        if args.report:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        if not execution_allowed(result,args.phase):raise RuntimeError('Presentation policy has incomplete planning/evidence. No automatic visual judgement was made.')
    elif args.command=='bootstrap':bootstrap(args)
    elif args.command=='doctor':doctor(args)
    elif args.command=='check':
        execute([node(p),p/'node_modules/typescript/bin/tsc','--noEmit'],p)
        execute([node(p),'--test',*sorted((p/'tests').glob('*.test.mjs'))],p)
        scripts(p,'check_baseline.mjs')
    elif args.command=='plan':
        presentation_gate(p,'planning',args.style,args.variant);guard_new_content(p)
        scripts(p,'plan.mjs',*(['--all'] if args.style=='all' else ['--style',args.style]),'--variant',args.variant)
    elif args.command=='switch':
        presentation_gate(p,'planning',args.style,args.variant)
        guard_new_content(p)
        prev=[]
        if args.previous_style:
            scripts(p,'plan.mjs','--style',args.previous_style)
            candidates=read(p/'styles/manifest.json')
            previous=next((s['id'] for s in candidates if any(args.previous_style.lower()==alias.lower() for alias in [s['id'],s['name'],s['composition']])),None)
            if not previous:raise RuntimeError(f'Unknown previous style: {args.previous_style}')
            prev=['--previous',f'plans/{previous}.json']
        scripts(p,'plan.mjs','--style',args.style,'--variant',args.variant,*prev)
    elif args.command=='render':
        presentation_gate(p,'planning',args.style,args.variant);guard_new_content(p);params=['--style',args.style,'--variant',args.variant,'--out',str(args.out.resolve() if args.out else p/'out'),'--scale',args.scale]
        if args.frames:params+=['--frames',args.frames]
        if args.gl:params+=['--gl',args.gl]
        scripts(p,'render.mjs',*params)
    elif args.command=='verify':
        presentation_gate(p,'planning',args.style,args.variant);guard_new_content(p)
        python_script(p,'verify.py','--out',str(args.out.resolve() if args.out else p/'out'),'--style',args.style,'--variant',args.variant)
    elif args.command=='review':scripts(p,'review-server.mjs','--out',str(args.out.resolve() if args.out else p/'out'),'--port',str(args.port))
    elif args.command=='audio':python_script(p,'build_audio.py')
    elif args.command in {'preview','review-build'}:python_script(p,'make_preview.py' if args.command=='preview' else 'build_review.py','--out',str(args.out.resolve() if args.out else p/'out'))
    elif args.command=='freeze':
        guard_new_content(p)
        presentation_gate(p,'rendered',args.style,args.variant,args.out.resolve() if args.out else p/'out')
        scripts(p,'freeze_baseline.mjs','--out',str(args.out.resolve() if args.out else p/'out'))
    elif args.command=='variants':python_script(p,'verify_variants.py','--out',str(args.out.resolve() if args.out else p/'out'))

if __name__=='__main__':
    try:main()
    except (RuntimeError,subprocess.CalledProcessError) as e:print(f'ERROR: {e}',file=sys.stderr);raise SystemExit(1)
