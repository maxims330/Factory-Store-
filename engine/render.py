"""Local deterministic render path. No network, accounts, API keys or GPU required."""
import json, math, os, re, shutil, subprocess as sp, wave
from pathlib import Path

HERE=Path(__file__).resolve().parent
FPS=30
FF=['ffmpeg','-nostdin','-hide_banner','-y','-loglevel','error']
def run(cmd,**kw):
    return sp.run(cmd,check=True,**kw)

def build(work):
    src=HERE/'night.cpp'
    target=work/'night'
    if not target.is_file() or src.stat().st_mtime>target.stat().st_mtime:
        temp=work/('night.tmp-'+str(os.getpid()))
        run(['g++','-std=c++17','-O3','-ffast-math',src,'-o',temp])
        temp.replace(target)
    return target

def stamp(t,ass=False):
    v=round(t*100)
    return (f'{v//360000:01d}:{v//6000%60:02d}:{v//100%60:02d}.{v%100:02d}' if ass else
            f'{v//360000:02d}:{v//6000%60:02d}:{v//100%60:02d},{v%100:02d}0')

def groups(line):
    words=line.split()
    while words:
        n=min(len(words),4)
        while n>1 and len(' '.join(words[:n]))>15:n-=1
        if n>=3 and len(words)-n==1:n-=1
        for i in range(1,n):
            if words[i].endswith((',', '.', '?', '!')):
                n=i+1
                break
        yield words[:n]
        words=words[n:]

def captions(spec,folder):
    ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,DejaVu Sans,64,&H00FFFFFF,&H00FFFFFF,&H001B0B11,&H80140815,-1,0,0,0,92,100,0,0,1,6,3,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    srt,idx='',0
    for start,end,line in spec.get('phrases',spec['lines']):
        chunks=[line.split()] if 'phrases' in spec else list(groups(line))
        weights=[sum(2+len(w) for w in words) for words in chunks]
        cur=start
        for words,weight in zip(chunks,weights):
            until=cur+(end-start)*weight/sum(weights)
            idx+=1
            srt+=f"{idx}\n{stamp(cur)} --> {stamp(until)}\n{' '.join(words)}\n\n"
            length=sum(1 if c in 'MW' else .322 if c in " .,I'!" else .73 for c in ' '.join(words).upper())
            size=min(68,int(567/max(length,1)))
            pre=r'{\pos(345,882)\fs'+str(size)+r'\fscx86\fscy94\t(0,84,\fscx92\fscy100)}'
            key=max(range(len(words)), key=lambda j:len(words[j].rstrip('.,?!'))+j*.36)
            text=' '.join((r'{\c&H53DCFF&}'+w.upper()+r'{\c&HFFFFFF&}') if i==key else w.upper() for i,w in enumerate(words))
            ass+=f"Dialogue: 0,{stamp(cur,True)},{stamp(until,True)},Line,,0,0,0,,{pre}{text}\n"
            cur=until
    (folder/'subs.ass').write_text(ass)
    (folder/'captions.srt').write_text(srt)
    return idx

def polish_track(spec,work):
    master=spec.get('master','')
    if not re.fullmatch('[a-z0-9-]+[.]m4a',master):
        raise ValueError('Brak polskiej narracji')
    # The committed audio survives an ephemeral preview reset. Local recordings
    # may override a future episode, but only through the per-job audio directory.
    candidates=[work/'audio'/master,HERE/'assets'/master,
                HERE.parent/'assets'/'voice'/Path(master).with_suffix('.mp4').name]
    for track in candidates:
        if track.is_file() and not track.is_symlink():return track
    raise ValueError('Brak polskiej narracji '+master)

def verify_polish_track(spec,work):
    track=polish_track(spec,work)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',track]))['streams']
    if len(info)!=1 or info[0]['codec_name']!='aac' or abs(float(info[0]['duration'])-spec['duration'])>.10:
        raise ValueError('Błędny czas lub format polskiego nagrania')
    return track

def speech(spec,folder):
    if spec.get('language')=='pl':return verify_polish_track(spec,folder.parent)
    if 'master' in spec:
        return HERE/'assets'/spec['master']
    # Offline previews. Never send the story to a paid service.
    rate=24000
    pcm=bytearray(int(spec['duration']*rate)*2)
    for start,end,line in spec['lines']:
        (folder/'line.txt').write_text(line)
        raw=sp.check_output(FF+['-f','lavfi','-i','flite=textfile=line.txt:voice='+spec.get('voice','rms'),
                                  '-ar',str(rate),'-ac','1','-f','s16le','-'],cwd=folder)
        n=int((end-start)*rate)
        pace=max(.91,len(raw)/(2*n)*1.045)
        if not raw or pace>1.72:raise ValueError('voice timing')
        part=sp.check_output(FF+['-f','s16le','-ar',str(rate),'-ac','1','-i','-','-af',
                f'atempo={pace:.4f},highpass=f=75,alimiter=limit=0.85:level_in=1.6:level=false:latency=true',
                '-f','s16le','-'],input=raw)
        left=round(start*rate)*2
        if not part or len(part)>n*2:raise ValueError('voice duration')
        pcm[left:left+len(part)]=part
    with wave.open(str(folder/'dub.wav'),'wb') as f:
        f.setparams((1,2,rate,0,'NONE','NONE'))
        f.writeframes(bytes(pcm))
    run(FF+['-i',folder/'dub.wav','-af','loudnorm=I=-16:LRA=8:TP=-1.7','-ar','48000',
            '-c:a','aac','-b:a','112k',folder/'draft.m4a'])
    return folder/'draft.m4a'

def encode(spec,folder,work,width=720):
    renderer=build(work)
    track=speech(spec,folder)
    count=captions(spec,folder)
    (folder/'cuts').write_text(''.join(f"{line[0]} {line[1]} {line[2] if len(line)>2 else '-'}\n" for line in spec['cuts']))
    height=width*16//9
    cmd=[renderer,str(width),str(FPS),str(spec['style']),'cuts']
    with sp.Popen(cmd,stdout=sp.PIPE,cwd=folder) as source:
        try:
            run(FF+['-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x{height}','-r',str(FPS),'-i','pipe:0',
                '-i',track,'-map','0:v:0','-map','1:a:0','-vf','ass=subs.ass,format=yuv420p',
                '-c:v','libx264','-preset','faster','-threads','3','-crf','19','-g','60',
                '-c:a','copy','-map_metadata','-1','-movflags','+faststart','film.mp4'],
                stdin=source.stdout,cwd=folder,timeout=1800)
        finally:
            source.stdout.close()
        if source.wait():raise RuntimeError('3D render failed')
    return count

def check(movie,expected):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))
    video,audio=probe['streams']
    width=video['width']
    if (video['codec_name']!='h264' or video['pix_fmt']!='yuv420p' or audio['codec_name']!='aac' or
            width not in (720,1080) or width*16!=video['height']*9 or video['avg_frame_rate']!='30/1' or
            any(abs(float(track['duration'])-expected)>.12 for track in (video,audio)) or
            abs(int(video['nb_frames'])-round(expected*FPS))>1):
        raise ValueError('video or audio format/duration')
    report=run(['ffmpeg','-nostdin','-hide_banner','-xerror','-i',movie,'-vf',
       'scale=180:320,blackdetect=d=0.35:pic_th=0.96:pix_th=0.06,freezedetect=n=-50dB:d=1.25',
       '-af','silencedetect=n=-49dB:d=4,volumedetect','-f','null','-'],stderr=sp.PIPE,text=True,timeout=300).stderr
    peak=float(re.search(r'max_volume: ([-0-9.]+)',report).group(1))
    mean=float(re.search(r'mean_volume: ([-0-9.]+)',report).group(1))
    if any(w in report for w in ('black_start:', 'freeze_start:', 'silence_start:')) or peak>=-.1 or not -32<mean<-8:
        raise ValueError('black frames, freeze, long silence or level problem')
    return dict(width=width,height=video['height'],seconds=float(video['duration']),frames=int(video['nb_frames']),
                fps=FPS,peak_dB=peak,mean_dB=mean,bytes=movie.stat().st_size,technical_qc='pass')


