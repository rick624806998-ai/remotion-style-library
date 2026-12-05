"""Read-only MP4 verification plus derived QA artifacts for the ten-style library.

Usage: python scripts/verify.py --out ../制作输出/digital-human-template-demo-v4
       python scripts/verify.py --style hud --variant B
Missing videos are failures. Visual differences are review signals, never aesthetic approval.
"""
from __future__ import annotations

import sys as _presentation_sys
from pathlib import Path as _PresentationPath
_presentation_sys.path.insert(0,str(_PresentationPath(__file__).resolve().parent))
from presentation_policy import guard_current_cli as _presentation_guard
_presentation_guard('planning')

import argparse
from fractions import Fraction
import json
import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
sys.path.insert(0,str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import correlate
from qa_profile import DEFAULT_OUT,KEYFRAMES,POSTER_FRAME,ALIGNMENT_WINDOWS,read_profile
from showcase_qa import hierarchy_validation,AUXILIARY_ROI,sha,read,plan_for,scoped_source_hashes

ROOT = Path(__file__).resolve().parents[1]
CATALOG = [
    ('typography', '文字动画'), ('flat-mg', '扁平MG'), ('hud', '科技HUD'),
    ('minimal', '商务极简'), ('data-viz', '数据可视化'), ('doodle', '手绘涂鸦'),
    ('paper', '拼贴剪纸'), ('pixel', '复古像素'), ('three-d', '3D动画'),
    ('mixed-media', '影像混合'),
]
WINDOWS = ALIGNMENT_WINDOWS
SR = 48000
THUMB_SIZE = (54, 96)
FONT = ROOT/'public/fonts/NotoSansSC-Variable.ttf'


def run(command: list[str], *, binary: bool = False, timeout: int = 120):
    return subprocess.run(command, capture_output=True, text=not binary,
                          encoding=None if binary else 'utf-8',
                          errors=None if binary else 'replace', timeout=timeout)


def mono(ffmpeg: str, path: Path) -> np.ndarray:
    result = run([ffmpeg, '-v', 'error', '-i', str(path), '-vn', '-ac', '1',
                  '-ar', str(SR), '-f', 'f32le', '-'], binary=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[-2500:])
    return np.frombuffer(result.stdout, dtype='<f4').astype(np.float64)


def rms_db(values: np.ndarray) -> float:
    return float(20 * np.log10(max(float(np.sqrt(np.mean(values * values))), 1e-12)))


def alignment(ffmpeg: str, reference: Path, video: Path) -> dict:
    x, y = mono(ffmpeg, reference), mono(ffmpeg, video)
    rows = []
    radius = round(.1 * SR)
    for start, end in WINDOWS:
        a, b = round(start * SR), round(end * SR)
        if b > len(x) or b > len(y):
            raise ValueError(f'PCM too short for alignment window {start}–{end}s')
        ref = x[a:b]
        section = y[a-radius:b+radius]
        c = correlate(section, ref, mode='valid', method='fft')
        lag = int(np.argmax(c)) - radius
        aligned = y[a+lag:b+lag]
        gain = float(np.dot(aligned, ref) / max(np.dot(ref, ref), 1e-20))
        corr = float(np.corrcoef(ref, aligned)[0, 1])
        zero_corr = float(np.corrcoef(ref, y[a:b])[0, 1])
        if not math.isfinite(corr) or not math.isfinite(zero_corr):
            raise ValueError(f'Non-finite PCM correlation (silent or invalid audio) in {start}–{end}s')
        row = {
            'reference_interval_s': [start, end], 'lag_samples': lag,
            'lag_ms': lag / SR * 1000, 'correlation_at_best_lag': corr,
            'correlation_at_zero_lag': zero_corr,
            'fitted_mix_gain_db': 20 * math.log10(max(gain, 1e-12)),
            'residual_rms_dbfs': rms_db(aligned - gain * ref),
            'pass': bool(lag == 0 and corr > .98 and zero_corr > .98),
        }
        rows.append(row)
    return {'reference': str(reference), 'sample_rate': SR, 'windows': rows,
            'reference_duration_s': len(x) / SR, 'decoded_duration_s': len(y) / SR,
            'zero_delay_in_all_windows': all(r['lag_samples'] == 0 for r in rows),
            'pass': all(r['pass'] for r in rows)}


def read_stream_metadata(ffprobe: str, path: Path, expected: dict) -> dict:
    result = run([ffprobe, '-v', 'error', '-count_frames', '-show_format',
                  '-show_streams', '-of', 'json', str(path)])
    if result.returncode:
        raise RuntimeError(result.stderr[-2500:])
    data = json.loads(result.stdout)
    video = next(s for s in data['streams'] if s['codec_type'] == 'video')
    audio = next(s for s in data['streams'] if s['codec_type'] == 'audio')
    fps = float(Fraction(video.get('avg_frame_rate', '0/1')))
    frames = int(video.get('nb_read_frames') or video.get('nb_frames') or 0)
    duration = float(video.get('duration', 0))
    checks = {
        'dimensions_match_content': video.get('width') == expected['width'] and video.get('height') == expected['height'],
        'fps_match_content': abs(fps - expected['fps']) < 1e-8,
        'frames_match_content': frames == expected['frames'],
        'video_duration_matches_content': abs(duration - expected['duration_s']) < .001,
        'video_h264': video.get('codec_name') == 'h264',
        'video_h264':video.get('codec_name')=='h264', 'video_yuv420p':video.get('pix_fmt')=='yuv420p', 'audio_duration':abs(float(audio.get('duration',0))-expected['duration_s'])<.025,
        'audio_aac': audio.get('codec_name') == 'aac',
        'audio_stereo': int(audio.get('channels', 0)) == 2,
        'audio_48khz': int(audio.get('sample_rate', 0)) == SR,
    }
    return {'video_codec': video.get('codec_name'), 'width': video.get('width'),
            'height': video.get('height'), 'fps': fps, 'frames': frames,
            'video_duration_s': duration, 'container_duration_s': float(data['format'].get('duration', 0)),
            'audio_duration_s': float(audio.get('duration', 0)),
            'audio_codec': audio.get('codec_name'), 'audio_channels': audio.get('channels'),
            'audio_sample_rate': int(audio.get('sample_rate', 0)),
            'checks': checks, 'pass': all(checks.values())}


def full_decode_and_meter(ffmpeg: str, video: Path, logfile: Path) -> dict:
    result = run([ffmpeg, '-hide_banner', '-nostdin', '-xerror', '-i', str(video),
                  '-vf', 'blackdetect=d=0.12:pix_th=0.05:pic_th=0.98',
                  '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json',
                  '-f', 'null', os.devnull])
    logfile.write_text(result.stderr, encoding='utf-8')
    blocks = re.findall(r'\{\s*"input_i".*?\}', result.stderr, flags=re.S)
    meter = json.loads(blocks[-1]) if blocks else None
    blacks = [{'start_s': float(a), 'end_s': float(b), 'duration_s': float(d)}
              for a, b, d in re.findall(r'black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)', result.stderr)]
    prohibited = [b for b in blacks if b['duration_s'] > .120001]
    loudness = None if not meter else {
        'integrated_lufs': float(meter['input_i']),
        'true_peak_dbtp': float(meter['input_tp']), 'lra_lu': float(meter['input_lra']),
    }
    if loudness:
        loudness = {k: v if math.isfinite(v) else None for k, v in loudness.items()}
    peak_ok = bool(loudness and loudness['true_peak_dbtp'] is not None
                   and loudness['integrated_lufs'] is not None and loudness['true_peak_dbtp'] <= -1.5)
    loudness_ok = bool(loudness and loudness['integrated_lufs'] is not None and -18 <= loudness['integrated_lufs'] <= -14)
    return {'full_decode_exit_code': result.returncode, 'full_decode_pass': result.returncode == 0,
            'blackdetect': {'threshold': '98% pixels below black threshold 0.05; continuous black >0.12s fails',
                            'detected_intervals': blacks, 'prohibited_intervals': prohibited,
                            'pass': not prohibited},
            'loudness': loudness, 'true_peak_at_or_below_minus_1_5_dbtp': peak_ok,
            'speech_loudness_minus_18_to_minus_14_lufs': loudness_ok,
            'log_file': str(logfile), 'pass': bool(result.returncode == 0 and not prohibited and peak_ok and loudness_ok)}


def extract_keyframes(ffmpeg: str, video: Path, directory: Path, poster_frame: int=POSTER_FRAME) -> dict:
    directory.mkdir(parents=True, exist_ok=True)
    select = 'select=' + '+'.join(f'eq(n\\,{n})' for n in KEYFRAMES)
    result = run([ffmpeg, '-hide_banner', '-loglevel', 'error', '-nostdin', '-y',
                  '-i', str(video), '-an', '-vf', select, '-fps_mode', 'vfr',
                  '-frames:v', str(len(KEYFRAMES)), '-q:v', '2', str(directory/'key-%02d.jpg')])
    if result.returncode:
        raise RuntimeError(result.stderr[-2500:])
    images = {}
    for ordinal, frame in enumerate(KEYFRAMES, start=1):
        source = directory / f'key-{ordinal:02d}.jpg'
        target = directory / f'frame-{frame:03d}.jpg'
        if not source.is_file():
            raise RuntimeError(f'Missing extracted frame {frame}')
        source.replace(target)
        images[str(frame)] = str(target)
    poster = directory/'poster.jpg'
    shutil.copyfile(directory/f'frame-{poster_frame:03d}.jpg', poster)
    return {'keyframes': images, 'poster': str(poster), 'poster_frame': poster_frame, 'pass': True}


def thumbnail_matrix(rows: list[dict]) -> dict:
    thumbnails = {}
    for row in rows:
        if not row.get('frames', {}).get('pass'):
            continue
        images = []
        for frame in KEYFRAMES:
            with Image.open(row['frames']['keyframes'][str(frame)]) as im:
                images.append(np.asarray(im.crop((0,0,1080,1600)).convert('L').resize(THUMB_SIZE, Image.Resampling.LANCZOS), dtype=np.float32)/255)
        thumbnails[row['id']] = np.stack(images)
    matrix, pairs = [], []
    for i, row in enumerate(rows):
        values = []
        for j, other in enumerate(rows):
            if row['id'] not in thumbnails or other['id'] not in thumbnails:
                values.append(None)
                continue
            distance = float(np.mean(np.abs(thumbnails[row['id']] - thumbnails[other['id']])))
            values.append(round(distance, 6))
            if i < j:
                pairs.append({'a': row['id'], 'b': other['id'], 'pre_caption_canvas_mean_absolute_difference': distance})
        matrix.append(values)
    return {'style_order': [r['id'] for r in rows], 'thumbnail_size_px': list(THUMB_SIZE),
            'sample_frames': KEYFRAMES, 'comparison_region': {'x':0,'y':0,'width':1080,'height':1600}, 'signals_only': True, 'metric': 'mean absolute grayscale pre-caption canvas difference / 255; never a pass/fail gate',
            'matrix': matrix, 'pairs': pairs,
            'interpretation': 'Measures same-time pre-caption canvas samples as a comparison signal only; styles with different primary-stage intervals also differ in visual lead at the same time. Presenter source is identical only outside each planned opaque animation stage. No image-distance threshold can approve aesthetic or primary-animation hierarchy.'}


def contact_sheet(rows: list[dict], path: Path, expected: dict):
    cell_w, image_h, label_h, header_h = 270, 480, 54, 50
    columns = min(5, len(rows))
    row_count = math.ceil(len(rows) / columns)
    sheet = Image.new('RGB', (max(540, cell_w*columns), (image_h+label_h)*row_count+header_h), '#e9e6de')
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(FONT), 22) if FONT.is_file() else ImageFont.load_default()
    small = ImageFont.truetype(str(FONT), 16) if FONT.is_file() else ImageFont.load_default()
    title = '模板展示 demo v4 / 各款主动画代表帧' 
    draw.text((18, 12), title, font=font if len(rows) == 10 else small, fill='#24342d')
    for i, row in enumerate(rows):
        x, y = i%columns*cell_w, i//columns*(image_h+label_h)+header_h
        file = row.get('frames', {}).get('poster')
        if file and Path(file).is_file():
            with Image.open(file) as im:
                sheet.paste(im.convert('RGB').resize((cell_w, image_h), Image.Resampling.LANCZOS), (x, y))
        else:
            draw.rectangle((x, y, x+cell_w-1, y+image_h-1), fill='#4e2424')
            draw.text((x+30, y+215), '缺少可用关键帧', font=font, fill='white')
        draw.text((x+12, y+image_h+5), f'{row["catalog_index"]:02d}  {row["name"]}', font=font, fill='#24342d')
        draw.text((x+12, y+image_h+32), f'{row["id"]} / {row["variant"]}', font=small, fill='#6e7d70')
    sheet.save(path, quality=95)



def validate_captions(profile):
 content=read(ROOT/'content/hotpot.json');rows=[];end=0
 for index,c in enumerate(content.get('captions',[])):
  ok=isinstance(c.get('text'),str) and bool(c['text'].strip()) and 0<=c.get('startMs',-1)<c.get('endMs',-1)<=profile['duration_s']*1000+.001 and c['startMs']>=end
  end=c.get('endMs',0);rows.append({'index':index,'text':c.get('text'),'startMs':c.get('startMs'),'endMs':c.get('endMs'),'pass':bool(ok)})
 return {'count':len(rows),'expected_count':7,'pass':len(rows)==7 and all(r['pass'] for r in rows),'rows':rows,'actual_text_readability':'Recorded current-frame visual review required; this boundary check does not OCR or claim a listening review.'}

def closing_phrase(ffmpeg,reference,video):
 x,y=mono(ffmpeg,reference),mono(ffmpeg,video);a,b=round(7.65*SR),round(8.23*SR)
 if len(x)<b or len(y)<b:raise ValueError('Final question PCM is truncated')
 corr=float(np.corrcoef(x[a:b],y[a:b])[0,1]);gain=float(np.dot(x[a:b],y[a:b])/max(np.dot(x[a:b],x[a:b]),1e-20))
 return {'interval_s':[7.65,8.23],'zero_lag_correlation':corr,'fitted_gain_db':20*math.log10(max(gain,1e-12)),'pass':corr>.98}

def finalize_presentation(args):
 from presentation_policy import check_project
 profile=read_profile();out=args.out.expanduser().resolve();default=args.style=='all' and args.variant=='A'
 path=out/'qa'/('technical-validation.json' if default else f'technical-validation-{args.style}-{args.variant}.json');report=read(path)
 if report.get('treatment_id')!='template-demo-v4' or report.get('variant')!=args.variant or not report.get('technical_all_pass'):raise RuntimeError('Current selection needs its own technical PASS first')
 if not profile['source_identity_pass'] or report['content']['actual_source_sha256']!=profile['actual_source_sha256']:raise RuntimeError('Current source changed after verification')
 if report['content']['content_file_sha256']!=profile['content_file_sha256']:raise RuntimeError('Content changed after verification')
 for row in report['videos']:
  snapshot=row.get('render_source_sha256') or scoped_source_hashes(row['id'],report['render_source_sha256'])
  for name,digest in snapshot.items():
   if sha(ROOT/name)!=digest:raise RuntimeError('Rendered style dependency changed after verification:'+row['id']+':'+name)
  if not row['pass'] or sha(Path(row['file']))!=row['sha256']:raise RuntimeError('A verified video changed:'+row['id'])
  if sha(ROOT/'public/audio'/f'{row["id"]}.wav')!=row['alignment']['reference_sha256'] or sha(ROOT/'public/voice.wav')!=row['voice_alignment']['reference_sha256']:raise RuntimeError('Audio changed after verification')
  _,planpath=__import__('showcase_qa').plan_for(row['id'],args.variant)
  if sha(planpath)!=row['hierarchy_validation']['plan_validation']['sha256']:raise RuntimeError('Rendering plan changed after verification')
 selection=[r['id'] for r in report['videos']]
 rendered=check_project(ROOT,'rendered',style=args.style,variant=args.variant,expected_styles=selection,render_directory=out)
 report['presentation_rendered']=rendered;report['release_all_pass']=bool(rendered.get('actual_qa_pass') and rendered.get('new_policy_compliant') and rendered.get('status')=='recorded_review_pass');report['all_pass']=report['technical_all_pass'] and report['release_all_pass'];report['finalized_at_utc']=datetime.now(timezone.utc).isoformat()
 path.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
 print(json.dumps({'technical_all_pass':report['technical_all_pass'],'release_all_pass':report['release_all_pass'],'presentation_status':rendered.get('status'),'report':str(path)},ensure_ascii=False))
 return 0 if report['all_pass'] else 1

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=DEFAULT_OUT, help='Directory containing the newly rendered digital-human MP4s')
    parser.add_argument('--style', choices=['all'] + [s[0] for s in CATALOG], default='all', help='Verify only the selected style, or all ten')
    parser.add_argument('--variant', choices=['A', 'B'], default='A', help='B selects the _B filename and separate QA artifacts')
    parser.add_argument('--ffmpeg', default='ffmpeg')
    parser.add_argument('--ffprobe', default='ffprobe')
    parser.add_argument('--finalize-presentation',action='store_true',help='Bind completed current rendered policy review to unchanged technical results; no repeated decode')
    args = parser.parse_args()
    if args.finalize_presentation:return finalize_presentation(args)
    expected=read_profile()
    render_sources={p.relative_to(ROOT).as_posix():sha(p) for base in [ROOT/'src',ROOT/'styles'] for p in base.rglob('*') if p.is_file() and (p.suffix in {'.tsx','.ts'} or p.name.endswith('.storyboard.json'))}
    out = args.out.expanduser().resolve()
    qa = out/'qa'
    (qa/'logs').mkdir(parents=True, exist_ok=True)
    rows = []
    selected = [(index, style_id, name) for index, (style_id, name) in enumerate(CATALOG, start=1)
                if args.style == 'all' or style_id == args.style]
    for selected_index, (index, style_id, name) in enumerate(selected, start=1):
        suffix = '_B' if args.variant == 'B' else ''
        artifact_id = style_id + ('-B' if args.variant == 'B' else '')
        path = out/f'{index:02d}_{name}{suffix}.mp4'
        row = {'id': style_id, 'name': name, 'variant': args.variant, 'catalog_index': index, 'filename': path.name,
               'file': str(path), 'exists': path.is_file(), 'errors': []}
        print(f'[{selected_index:02d}/{len(selected)}] {index:02d} {name} {args.variant}', flush=True)
        if not path.is_file():
            row['errors'].append('MISSING_VIDEO')
            row['pass'] = False
            rows.append(row)
            continue
        row['render_source_sha256']=scoped_source_hashes(style_id,render_sources)
        row['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        row['bytes']=path.stat().st_size
        try:
            row['metadata'] = read_stream_metadata(args.ffprobe, path, expected)
        except Exception as exc:
            row['errors'].append(f'PROBE_FAILED: {exc}')
        try:
            row['decode_and_audio'] = full_decode_and_meter(args.ffmpeg, path, qa/'logs'/f'{artifact_id}-decode.log')
        except Exception as exc:
            row['errors'].append(f'DECODE_OR_METER_FAILED: {exc}')
        reference = ROOT/'public'/'audio'/f'{style_id}.wav'
        if not reference.is_file():
            row['errors'].append('MISSING_REFERENCE_AUDIO')
        else:
            try:
                row['alignment'] = alignment(args.ffmpeg, reference, path)
                row['alignment']['reference_sha256']=sha(reference)
                row['voice_alignment']=alignment(args.ffmpeg,ROOT/'public/voice.wav',path)
                row['voice_alignment']['reference_sha256']=sha(ROOT/'public/voice.wav')
                row['source_alignment']=alignment(args.ffmpeg,Path(expected['source_file']),path)
                row['closing_phrase_alignment']=closing_phrase(args.ffmpeg,ROOT/'public/voice.wav',path)
            except Exception as exc:
                row['errors'].append(f'ALIGNMENT_FAILED: {exc}')
        try:
            plan,_=plan_for(style_id,args.variant)
            poster_frame=90 if plan['showcase']['from']<100 else 174
            row['frames'] = extract_keyframes(args.ffmpeg, path, qa/artifact_id,poster_frame)
        except Exception as exc:
            row['errors'].append(f'KEYFRAME_EXTRACTION_FAILED: {exc}')
        try:
            row['hierarchy_validation'] = hierarchy_validation(args.ffmpeg,path,style_id,args.variant,expected)
        except Exception as exc:
            row['errors'].append(f'SHOWCASE_HIERARCHY_FAILED: {exc}')
        row['pass'] = bool(not row['errors'] and all(row.get(k, {}).get('pass', False) for k in ['metadata', 'decode_and_audio', 'alignment', 'voice_alignment','source_alignment','closing_phrase_alignment','frames','hierarchy_validation']))
        rows.append(row)
    matrix = thumbnail_matrix(rows)
    caption_checks=validate_captions(expected)
    default_selection = args.style == 'all' and args.variant == 'A'
    contact = qa/('十风格总览.jpg' if default_selection else f'关键帧总览-{args.style}-{args.variant}.jpg')
    contact_sheet(rows, contact, expected)
    report = {'created_at_utc': datetime.now(timezone.utc).isoformat(), 'output_directory': str(out),
              'content': expected, 'treatment_id':'template-demo-v4', 'variant':args.variant,
              'selection': {'style': args.style, 'variant': args.variant},
              'render_source_sha256':render_sources, 'caption_boundaries':caption_checks, 'expected_styles': len(selected), 'present_videos': sum(r['exists'] for r in rows),
              'all_pass': expected['source_identity_pass'] and caption_checks['pass'] and all(r['pass'] for r in rows), 'technical_pass_count': sum(r['pass'] for r in rows),
              'presenter_pixel_frames_checked':sum(r.get('hierarchy_validation',{}).get('presenter_source_pixels',{}).get('checked_frames',0) for r in rows),
              'planned_primary_animation_frames_not_face_compared':sum(r.get('hierarchy_validation',{}).get('presenter_source_pixels',{}).get('planned_animation_frames_not_face_compared',0) for r in rows),
              'aesthetic_approval': 'Not automated. The contact sheet and difference matrix require human visual review.',
              'technical_all_pass':expected['source_identity_pass'] and caption_checks['pass'] and all(r['pass'] for r in rows), 'release_all_pass':False, 'videos':rows, 'per_style': rows, 'pairwise': matrix, 'contact_sheet': str(contact)}
    destination = qa/('technical-validation.json' if default_selection else f'technical-validation-{args.style}-{args.variant}.json')
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
    print(f'Technical checks: {report["technical_pass_count"]}/{len(selected)} passed. Report: {destination}', flush=True)
    return 0 if report['technical_all_pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
