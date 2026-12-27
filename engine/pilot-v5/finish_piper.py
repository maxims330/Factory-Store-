from pathlib import Path
import json, wave, hashlib, subprocess, re, unicodedata, numpy as np, os
from piper_tts import PiperVoice
import compare_piper as cp
# import QC definition without executing first pass
from faster_whisper import WhisperModel
P=Path(__file__).parent
s=json.loads((P/'scenariusz-v5.json').read_text())
VOICE={'Kuba':'mc_speech','Ola':'gosia','Konduktor':'darkman'}
cp.LOADED={v:PiperVoice.load(P/'models/piper'/f'pl_PL-{v}-medium.onnx') for v in set(VOICE.values())}
m=WhisperModel(str(P/'models/whisper-small'),device='cpu',compute_type='int8',cpu_threads=5)
def norm(t):return re.findall(r'[^\W_]+',unicodedata.normalize("NFC",t.casefold()))
def check(path,expected):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype=np.float32)
 seg,_=m.transcribe(a,language='pl',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
 seg=list(seg);heard=' '.join(s.text for s in seg).strip()
 words=[{'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'probability':round(w.probability,3)} for s in seg for w in (s.words or [])]
 with wave.open(str(path),'rb') as f:dur=f.getnframes()/f.getframerate()
 return dict(expected=expected,heard=heard,exact=norm(heard)==norm(expected),duration=dur,confidence=round(sum(x['probability'] for x in words)/max(1,len(words)),3),low_confidence=[w['word'] for w in words if w['probability']<.7],words=words,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
alts={1:['Zostanę u cioci. Przyjadę jutro. Napisz do mnie.','Kuba, wsiadaj! Zostanę u cioci. Wrócę jutro.','Kuba, wsiadaj. Jutro wrócę do domu. Noc spędzę u cioci.'],3:['Myślałem, że żartuje. Skasował mój bilet i pociąg ruszył. Nagle zakręciło mi się w głowie.','Myślałem, że to żart. Skasował mój bilet. Pociąg ruszył, a mi zakręciło się w głowie.'],6:['Na biurku stała ramka ze zdjęciem. Mama napisała: Kuba i Ola, moje dzieci.','Na biurku stała ramka. Na zdjęciu było nasze imię: Kuba i Ola.','Na biurku stała ramka ze zdjęciem. Podpis brzmiał: Kuba i Ola.'],8:['Ola wróciła po południu. Razem oglądaliśmy rodzinne zdjęcia. Nie pamiętałem przeszłości, ale mogliśmy tworzyć nowe wspomnienia.','Po południu Ola wróciła do domu. Razem oglądaliśmy zdjęcia. Nie pamiętałem dawnych chwil, lecz mogłem stworzyć nowe wspomnienia.','Gdy Ola wróciła do domu, razem oglądaliśmy zdjęcia. Nie pamiętałem dawnych chwil. Za to mogliśmy tworzyć nowe.']}
report=[];chunks=[];at=.16;rate=22050;fail=False
out=P/'selected';out.mkdir(exist_ok=True)
for i,l in enumerate(s['scenes']):
 v=VOICE[l['speaker']]
 orig=P/'takes'/f'{v}-{i:02}-0.wav'
 q=check(orig,l['text'])
 chosen=(orig,q,l['text']) if q['exact'] else None
 print('old',i,q['exact'],q['heard'],flush=True)
 if not chosen:
  texts=alts.get(i,[l['text']])
  for n,t in enumerate(texts):
   for j in (1,2):
    item={**l,'text':t}
    path,_=cp.make(v,i,item,variant=j+n*2)
    path=Path(path);r=check(path,t)
    print('retry',i,n,j,r['exact'],r['heard'],flush=True)
    if r['exact']:
     chosen=(path,r,t);break
   if chosen:break
 if not chosen:
  fail=True;chosen=(orig,q,l['text'])
 path,r,t=chosen;l['text']=t
 with wave.open(str(path),'rb') as f:
  assert f.getframerate()==rate;raw=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').copy()
 dest=out/f'{i:02}-{v}.wav';dest.write_bytes(path.read_bytes())
 dur=len(raw)/rate;l.update(voice=v,start=round(at,3),end=round(at+dur,3),take_file=dest.name,take_sha256=r['sha256'])
 for w in r['words']:w['start']=round(w['start']+at,3);w['end']=round(w['end']+at,3)
 r.update(speaker=l['speaker'],voice=v,id=l['id']);report.append(r)
 chunks.extend([raw,np.zeros(int(.16*rate),np.int16)]);at+=dur+.16
audio=np.concatenate([np.zeros(int(.16*rate),np.int16)]+chunks+[np.zeros(int(.25*rate),np.int16)])
with wave.open(str(P/'dialogi-v5.wav'),'wb') as f:f.setparams((1,2,rate,len(audio),'NONE','not compressed'));f.writeframes(audio.tobytes())
s['duration']=len(audio)/rate;s['status']='voice_checked' if not fail else 'voice_failed';s['voice_review']='pending';s['visual_review']='pending';s['publication_allowed']=False
s['voice_sha256']=hashlib.sha256((P/'dialogi-v5.wav').read_bytes()).hexdigest()
(P/'scenariusz-v5-timed.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
(P/'dialogue-v5-qc.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('RESULT',sum(r['exact'] for r in report),'/',len(report),'duration',s['duration'],flush=True)
if fail:raise RuntimeError('Voice match failed, do not animate')
