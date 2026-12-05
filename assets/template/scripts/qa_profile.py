"""Metadata and sampling points for this newly adapted digital-human project."""
from pathlib import Path
import hashlib,json,subprocess

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_OUT=ROOT.parent/'制作输出'/'digital-human-template-demo-v4'
TREATMENT_ID='template-demo-v4'
FONT=ROOT/'public'/'fonts'/'NotoSansSC-Variable.ttf'
KEYFRAMES=[14,44,60,90,125,143,144,160,174,202,211]
POSTER_FRAME=90
ALIGNMENT_WINDOWS=[(.2,.95),(2.8,4.7),(6.0,8.2)]


def read_profile(content_file=None):
    path=Path(content_file or ROOT/'content'/'hotpot.json')
    content=json.loads(path.read_text(encoding='utf-8-sig'))
    identity=content.get('id','')
    if not identity or identity=='hotpot-preferences-10s':
        raise RuntimeError('The new digital-human content binding is not ready; refusing to reuse the old hotpot profile.')
    if content.get('treatment_id')!=TREATMENT_ID or content.get('presentationMode')!='presenter-and-primary-animation-showcase':
        raise RuntimeError('This QA suite accepts only the current template-demo v4 content binding; prior visual approvals are not reusable.')
    duration=float(content['durationMs'])/1000
    fps=float(content['fps'])
    frames=round(duration*fps)
    if duration<=0 or fps<=0 or abs(frames/fps-duration)>.001:
        raise RuntimeError('Content duration must contain a whole number of video frames.')
    if max(KEYFRAMES)>=frames or max(b for _,b in ALIGNMENT_WINDOWS)>=duration:
        raise RuntimeError('Re-author QA sampling points for this shorter content before validating.')
    source_name=content.get('assets',{}).get('presenter')
    source=ROOT/'public'/source_name if source_name else None
    expected_hash=content.get('sourceHash')
    actual_hash=hashlib.sha256(source.read_bytes()).hexdigest() if source and source.is_file() else None
    return {'content_id':identity,'treatment_id':TREATMENT_ID,'content_file':str(path),'content_file_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'duration_s':duration,'fps':fps,'frames':frames,'width':int(content.get('width',1080)),
            'height':int(content.get('height',1920)),'keyframes':KEYFRAMES,'poster_frame':POSTER_FRAME,
            'alignment_windows':ALIGNMENT_WINDOWS,'source_file':str(source) if source else None,
            'expected_source_sha256':expected_hash,'actual_source_sha256':actual_hash,
            'source_identity_pass':bool(expected_hash and actual_hash==expected_hash)}


def load_catalog(node='node'):
    code="import {CATALOG} from './scripts/catalog.mjs';console.log(JSON.stringify(CATALOG))"
    return json.loads(subprocess.check_output([node,'--input-type=module','-e',code],cwd=ROOT,encoding='utf-8'))
