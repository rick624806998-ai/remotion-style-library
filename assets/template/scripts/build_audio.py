"""Rebuild the 8.48-second digital-human voice and ten original style SFX mixes.

Run from any directory: python scripts/build_audio.py
Default source is public/source.mp4. --source accepts the original user MP4.
The duration/profile guard prevents accidentally regenerating old hotpot audio.
"""
from pathlib import Path
import argparse,hashlib,json,math,os,re,subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,correlate

ROOT=Path(__file__).resolve().parents[1]
SR=48000
EXPECTED_DURATION=8.48
TARGET_VOICE_LUFS=-16.10
VOICE_TRUE_PEAK_CEILING=-2.50
RNG=np.random.default_rng(202611050848)
SFX_ATTENUATION_DB=-2.0
STYLES=['typography','flat-mg','hud','minimal','data-viz','doodle','paper','pixel','three-d','mixed-media']
CUES=[{'time_s':.16,'role':'reveal-free','meaning':'不用露脸'},
      {'time_s':1.24,'role':'script-free','meaning':'不用背词'},
      {'time_s':2.64,'role':'ai-start','meaning':'数字人帮你说完'},
      {'time_s':5.36,'role':'time-saved','meaning':'省下时间'},
      {'time_s':6.60,'role':'coffee','meaning':'去喝杯咖啡'}]


def execute(args,**kwargs):
    return subprocess.run(list(map(str,args)),check=True,capture_output=True,**kwargs)


def parse_meter(stderr):
    blocks=re.findall(r'\{\s*"input_i".*?\}',stderr,re.S)
    if not blocks:raise RuntimeError('FFmpeg loudness measurement missing')
    j=json.loads(blocks[-1])
    return {'integrated_lufs':float(j['input_i']),'true_peak_dbtp':float(j['input_tp']),'lra_lu':float(j['input_lra'])}


def meter_file(ffmpeg,path):
    r=execute([ffmpeg,'-hide_banner','-i',path,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null',os.devnull],text=True,encoding='utf-8',errors='replace')
    return parse_meter(r.stderr)


def meter_pcm(ffmpeg,pcm):
    r=execute([ffmpeg,'-hide_banner','-f','f32le','-ar',SR,'-ac',2,'-i','pipe:0','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null',os.devnull],input=np.asarray(pcm,dtype='<f4').tobytes())
    return parse_meter(r.stderr.decode('utf-8',errors='replace'))


def write_wav(path,x):
    # Quantize without changing the already-normalized voice gain a second time.
    pcm=np.clip(np.rint(x*32768),-32768,32767).astype(np.int16)
    wavfile.write(path,SR,pcm)
    return pcm.astype(float)/32768


def band(x,lo,hi):
    return sosfilt(butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)


def soft_cup(t,style):
    """Original gentle ceramic/liquid cue, shaped to each style's sound grammar."""
    if style=='pixel':
        phase=np.cumsum(2*np.pi*np.where(t<.09,1046.5,np.where(t<.18,1318.5,1568))/SR)
        return (np.sin(phase)+.18*np.sin(3*phase))*np.exp(-t*18)
    if style in {'doodle','paper','mixed-media'}:
        noise=band(RNG.normal(size=len(t)),500,3300)*np.exp(-t*36)
        return .4*noise+.6*np.sin(2*np.pi*1468*t)*(1-np.exp(-t*240))*np.exp(-t*13)
    if style=='hud':
        return (np.sin(2*np.pi*1318.5*t)+.18*np.sin(2*np.pi*1977.8*t))*(1-np.exp(-t*200))*np.exp(-t*14)
    phase=2*np.pi*(1180*t+160*.020*(1-np.exp(-t/.020)))
    cup=(np.sin(phase)+.11*np.sin(phase*2.3))*(1-np.exp(-t*200))*np.exp(-t*12)
    if style in {'flat-mg','three-d'}:
        u=np.maximum(t-.16,0)
        cup+=.32*np.sin(2*np.pi*(620*u+160*u*u))*np.exp(-u*25)*(t>=.16)
    return cup


def texture(style,role,index):
    duration={'typography':.16,'flat-mg':.31,'hud':.41,'minimal':.10,'data-viz':.29,
              'doodle':.34,'paper':.34,'pixel':.24,'three-d':.39,'mixed-media':.30}[style]
    if role=='coffee':duration=.58 if style!='minimal' else .28
    if role=='ai-start':duration=max(duration,.36)
    t=np.arange(round(SR*duration))/SR
    n=RNG.normal(size=len(t))
    if role=='coffee':x=soft_cup(t,style)
    elif style=='typography':
        x=band(n,450,3200)*(np.exp(-t*100)+.5*np.exp(-np.maximum(t-.07,0)*110)*(t>=.07))
        x+=.3*np.sin(2*np.pi*470*t)*np.exp(-t*75)
    elif style=='flat-mg':
        phase=2*np.pi*(170*t+600*.022*(1-np.exp(-t/.022)))
        x=np.sin(phase)*(1-np.exp(-t*550))*np.exp(-t*21)
    elif style=='hud':
        env=np.sin(np.pi*t/duration)**2
        x=.30*band(n,450,4300)*env+.50*np.sin(2*np.pi*(650*t+1000*t*t))*env*np.exp(-t*5)
    elif style=='minimal':
        x=.4*band(n,280,1900)*np.exp(-t*115)+np.sin(2*np.pi*330*t)*np.exp(-t*85)
    elif style=='data-viz':
        x=np.zeros_like(t)
        for delay,f in [(0,720),(.075,880),(.15,1046.5)]:
            u=np.maximum(t-delay,0)
            x+=np.sin(2*np.pi*f*u)*(1-np.exp(-u*450))*np.exp(-u*42)*(t>=delay)
    elif style=='doodle':
        pressure=np.exp(-((t-.07)/.05)**4)+.7*np.exp(-((t-.22)/.075)**4)
        x=band(n,600,5200)*pressure*(.8+.2*np.sin(2*np.pi*113*t))
    elif style=='paper':
        x=band(n,280,3600)*(np.exp(-((t-.08)/.052)**2)+.4*np.exp(-((t-.22)/.06)**2))
    elif style=='pixel':
        f=[523.25,659.25,783.99,659.25,440][index]
        pitch=np.where(t<.07,f,np.where(t<.14,f*1.25,f*1.5))
        phase=np.cumsum(2*np.pi*pitch/SR)
        x=(np.sin(phase)+.20*np.sin(3*phase)+.08*np.sin(5*phase))*np.exp(-t*15)
    elif style=='three-d':
        phase=2*np.pi*(155*t+520*.027*(1-np.exp(-t/.027)))
        x=(np.sin(phase)+.15*np.sin(2.01*phase))*(1-np.exp(-t*450))*np.exp(-t*18)
        x+=.10*band(n,250,2500)*np.sin(np.pi*t/duration)**2
    else:
        x=band(n,450,3900)*(np.exp(-t*70)+.4*np.exp(-np.maximum(t-.12,0)*48)*(t>=.12))
        x+=.25*np.sin(2*np.pi*220*t)*np.exp(-t*50)
    edge=min(200,len(x)//4)
    x[:edge]*=np.linspace(0,1,edge);x[-edge:]*=np.linspace(1,0,edge)
    peak=-35 if style=='minimal' else -32 if style in {'doodle','paper','pixel','mixed-media'} else -30
    if role=='time-saved':peak-=3
    if role=='coffee':peak-=1
    x*=10**((peak+SFX_ATTENUATION_DB)/20)/max(np.max(np.abs(x)),1e-12)
    lag=11 if style=='three-d' else 3
    delayed=np.roll(x,lag);delayed[:lag]=0
    return np.stack((x,.93*x+.07*delayed),axis=1)


def alignment(reference,candidate):
    ref=reference.mean(axis=1);y=candidate.mean(axis=1)
    rows=[]
    for start,end in [(.25,1.0),(2.9,4.2),(6.9,8.25)]:
        a,b,pad=round(start*SR),round(end*SR),round(.05*SR)
        x=ref[a:b];region=y[a-pad:b+pad]
        lag=int(np.argmax(correlate(region,x,mode='valid',method='fft')))-pad
        c=float(np.corrcoef(x,y[a:b])[0,1])
        rows.append({'window_s':[start,end],'lag_samples':lag,'lag_ms':lag/SR*1000,'zero_lag_correlation':c,'pass':lag==0 and c>.98})
    return {'windows':rows,'pass':all(r['pass'] for r in rows)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'public'/'source.mp4')
    parser.add_argument('--ffmpeg',default='ffmpeg');parser.add_argument('--ffprobe',default='ffprobe')
    args=parser.parse_args();source=args.source.expanduser().resolve()
    meta=json.loads(execute([args.ffprobe,'-v','error','-show_streams','-show_format','-of','json',source],text=True,encoding='utf-8').stdout)
    video=next(s for s in meta['streams'] if s['codec_type']=='video');audio=next(s for s in meta['streams'] if s['codec_type']=='audio')
    duration=float(video['duration']);samples=round(duration*SR)
    if abs(duration-EXPECTED_DURATION)>.001:raise RuntimeError(f'This new-content audio profile expects 8.48 seconds, got {duration}. Refusing old or unrelated source.')
    raw=execute([args.ffmpeg,'-v','error','-i',source,'-vn','-af','aresample=48000,pan=stereo|c0=c0|c1=c0','-f','f32le','-']).stdout
    base=np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(float)
    if len(base)<samples:base=np.pad(base,((0,samples-len(base)),(0,0)))
    base=base[:samples]
    source_meter=meter_file(args.ffmpeg,source);base_meter=meter_pcm(args.ffmpeg,base)
    wanted_gain=TARGET_VOICE_LUFS-base_meter['integrated_lufs']
    gain_db=min(wanted_gain,VOICE_TRUE_PEAK_CEILING-base_meter['true_peak_dbtp'])
    public=ROOT/'public';out=public/'audio';out.mkdir(exist_ok=True)
    voice_path=public/'voice.wav'
    if not voice_path.is_file():raise RuntimeError('The preserved normalized source voice.wav is required; refusing to substitute a different voice.')
    voice_hash_before=hashlib.sha256(voice_path.read_bytes()).hexdigest()
    voice_sr,voice_pcm=wavfile.read(voice_path)
    if voice_sr!=SR or voice_pcm.shape!=(samples,2) or voice_pcm.dtype!=np.int16:
        raise RuntimeError('Preserved voice must be 8.48s, stereo, 48kHz, PCM16.')
    voice=voice_pcm.astype(float)/32768
    voice_meter=meter_file(args.ffmpeg,public/'voice.wav')
    voice_corr=float(np.corrcoef(base.mean(axis=1),voice.mean(axis=1))[0,1])
    source_sync=alignment(base,voice)
    report={'content':'digital-human-new-source-8.48s','treatment_id':'template-demo-v3','speech_priority':'Full original voice is primary; sound effects are secondary,2dB above v2 and2dB below the original v1 design.',
            'sfx_attenuation_vs_v1_db':SFX_ATTENUATION_DB,'sfx_gain_vs_v2_db':2.0,'voice_sha256_before':voice_hash_before,'voice_not_rewritten':True,
            'source_file':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'source_audio':{'sample_rate':int(audio['sample_rate']),'channels':audio['channels'],**source_meter},
            'resampled_dual_mono_meter':base_meter,'duration_s':duration,'samples':samples,'sample_rate':SR,'channels':2,
            'voice_processing':{'description':'The existing normalized 48kHz stereo voice is reused byte-for-byte. The gain below describes its prior normalization only; v3 does not rewrite, retime, pan, compress or limit the voice.',
                'gain_db':gain_db,'target_lufs':TARGET_VOICE_LUFS,'actual':voice_meter,'source_zero_lag_correlation':voice_corr,
                'source_alignment':source_sync,'delay_samples':max(abs(w['lag_samples']) for w in source_sync['windows'])},
            'cue_profile':CUES,'music':'No background music or external audio. All SFX original deterministic synthesis.',
            'style_signatures':{'typography':'key taps','flat-mg':'rubber morph pops','hud':'scan pings','minimal':'felt soft clicks','data-viz':'count ticks','doodle':'pencil scratches','paper':'paper rustle','pixel':'8-bit bleeps','three-d':'rounded spatial pops','mixed-media':'film shutter swishes'},'files':[]}
    for style in STYLES:
        fx=np.zeros_like(voice);cue_rows=[]
        for index,cue in enumerate(CUES):
            clip=texture(style,cue['role'],index);p=round(cue['time_s']*SR)
            if p+len(clip)>samples:raise RuntimeError(f'{style} SFX tail would be clipped')
            fx[p:p+len(clip)]+=clip
            cue_rows.append({**cue,'duration_s':len(clip)/SR,'tail_end_s':(p+len(clip))/SR})
        mix=write_wav(out/f'{style}.wav',voice+fx)
        meter=meter_file(args.ffmpeg,out/f'{style}.wav');sync=alignment(voice,mix)
        row={'style':style,'file':f'public/audio/{style}.wav','duration_s':len(mix)/SR,'samples':len(mix),**meter,
             'voice_gain_in_mix':1,'alignment_to_voice':sync,'cue_tails':cue_rows,
             'pass':abs(meter['integrated_lufs']+16)<.6 and meter['true_peak_dbtp']<=-1.5 and len(mix)==samples and sync['pass']}
        report['files'].append(row)
    report['all_pass']=all(x['pass'] for x in report['files']) and voice_corr>.99999 and source_sync['pass']
    report['voice_sha256_after']=hashlib.sha256(voice_path.read_bytes()).hexdigest()
    report['voice_unchanged']=report['voice_sha256_after']==voice_hash_before
    report['all_pass']=report['all_pass'] and report['voice_unchanged']
    (ROOT/'docs'/'audio-analysis.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'duration_s':duration,'voice':report['voice_processing'],'all_pass':report['all_pass'],
        'files':[{k:v for k,v in x.items() if k in {'style','duration_s','integrated_lufs','true_peak_dbtp','pass'}} for x in report['files']]},ensure_ascii=False,indent=2))
    raise SystemExit(0 if report['all_pass'] else 1)


if __name__=='__main__':main()
