"""Encode only a verified native Blender frame sequence at its original FPS."""
import argparse, hashlib, json, os, re, subprocess, tempfile
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def cmd(*args):
    subprocess.run([str(s) for s in args],check=True)

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))

def run():
    p=argparse.ArgumentParser()
    p.add_argument('frames',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--audio',type=Path);p.add_argument('--captions',type=Path)
    p.add_argument('--preview',action='store_true')
    a=p.parse_args()
    root=a.frames.resolve();out=a.output.resolve()
    if out.exists():raise ValueError('Output exists; preserve revisions')
    qc=json.loads((root/'native-qc.json').read_text())
    first,last=qc['first_frame'],qc['last_frame']
    n=last-first+1;fps=qc['native_fps']
    if qc['technical_qc']!='pass' or qc['frames']!=n or len(qc['source_frames'])!=n or fps not in (24,25,30,50,60):raise ValueError('Native render verification failed')
    for f,record in zip(range(first,last+1),qc['source_frames']):
        if f!=record['frame'] or sha(root/f'{f:06d}.png')!=record['sha256']:raise ValueError('Frame integrity check failed')
    if not a.preview:
        if [qc['width'],qc['height']]!=[1080,1920]:raise ValueError('Final requires native 1080x1920 (no upscale)')
        if not a.audio or not a.captions:raise ValueError('Final requires locked Polish mix and caption file')
    duration=n/fps
    if a.audio:
        streams=probe(a.audio)['streams']
        audio=next(s for s in streams if s['codec_type']=='audio')
        if abs(float(audio['duration'])-duration)>1/fps+.02:raise ValueError('Audio duration does not match native timeline')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmp=Path(tmp);mp4=tmp/'film.mp4'
        # Check decoded pixel hashes rather than PNG file metadata. Exact repeated frames
        # are not allowed in this motion-oriented profile.
        hashes=subprocess.check_output(['ffmpeg','-v','error','-framerate',str(fps),'-start_number',str(first),'-i',str(root/'%06d.png'),'-frames:v',str(n),'-f','framemd5','-']).decode()
        values=[line.rsplit(',',1)[-1].strip() for line in hashes.splitlines() if not line.startswith('#')]
        if len(values)!=n or len(set(values))!=n:raise ValueError('Duplicated or missing source frames')
        args=['ffmpeg','-v','error','-framerate',str(fps),'-start_number',str(first),'-i',root/'%06d.png']
        if a.audio:args+=['-i',a.audio,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k']
        else:args+=['-map','0:v','-an']
        if a.captions:
            # Work with a safe temp filename to avoid FFmpeg filter escaping and injection.
            suffix=a.captions.suffix.lower()
            if suffix not in ('.ass','.srt'):raise ValueError('ASS or SRT captions required')
            local=tmp/('captions'+suffix);local.write_bytes(a.captions.read_bytes())
            escaped=str(local).replace('\\','\\\\').replace(':','\\:').replace("'", "\\'")
            args+=['-vf',f"subtitles=filename='{escaped}'"]
        args+=['-frames:v',str(n),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',mp4]
        cmd(*args)
        cmd('ffmpeg','-v','error','-i',mp4,'-f','null','-')
        v=next(s for s in probe(mp4)['streams'] if s['codec_type']=='video')
        if int(v['nb_frames'])!=n or [v['width'],v['height']]!=[qc['width'],qc['height']]:raise ValueError('Export verification failed')
        report=dict(native_fps=fps,frames=n,distinct_source_pixel_hashes=len(set(values)),duration=duration,width=v['width'],height=v['height'],sha256=sha(mp4),preview=a.preview,visual_review='pending',publication_allowed=False,technical_qc='pass')
        os.replace(mp4,out)
        out.with_suffix('.qc.json').write_text(json.dumps(report,indent=2))
        print(json.dumps(report))
if __name__=='__main__':run()
