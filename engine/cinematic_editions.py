"""Read persistent, privately imported cinematic editions for the studio queue."""
import json,re,math
from pathlib import Path

def scan_editions(root, seen=()):
    result=[]
    root=Path(root)
    if not root.is_dir():return result
    seen=set(seen)
    for folder in sorted(root.glob('pl-*')):
        try:
            if folder.is_symlink() or not folder.is_dir():continue
            manifest=folder/'edition.json'
            if not manifest.is_file() or manifest.stat().st_size>100_000:continue
            data=json.loads(manifest.read_text())
            ident=data.get('id')
            if not isinstance(ident,str) or not re.fullmatch(r'pl-[a-z0-9-]{1,36}',ident) or ident!=folder.name or ident in seen:continue
            if data.get('language')!='pl' or not isinstance(data.get('revision'),int):continue
            title,caption,seconds=data['title'],data['caption'],data['duration']
            if not isinstance(title,str) or not 1<=len(title)<=100 or not isinstance(caption,str) or not isinstance(seconds,(int,float)) or not math.isfinite(seconds) or not 1<=seconds<=180:continue
            required=['film.mp4','cover.jpg','captions.srt','post.txt','qc.json']
            if any(not (folder/file).is_file() or (folder/file).is_symlink() or (folder/file).stat().st_size<=0 for file in required):continue
            qc=json.loads((folder/'qc.json').read_text())
            if qc.get('technical_qc')!='pass' or qc.get('bytes')!=(folder/'film.mp4').stat().st_size:continue
            if qc.get('width')!=1080 or qc.get('height')!=1920 or qc.get('fps')!=30 or abs(qc.get('seconds',0)-seconds)>.12:continue
            if qc.get('wide_shots',0)<1:continue
            result.append(dict(id=ident,title=title,caption=caption,language='pl',seconds=seconds,
                state='draft',voice='master',qc=qc,day=None,issue='Montaż filmowy. Ocena wizualna pozostaje otwarta.',
                tries=0,visual_review='pending',voice_review='pending',cinematic=True,revision=data['revision']))
            seen.add(ident)
        except (OSError,ValueError,TypeError,KeyError):continue
    return result
