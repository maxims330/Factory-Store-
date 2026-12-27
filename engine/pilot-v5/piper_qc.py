from pathlib import Path
import json,re,unicodedata,subprocess,hashlib, numpy as np
from faster_whisper import WhisperModel
import compare_piper as cp
from piper_tts import PiperVoice
P=Path(__file__).parent
cp.LOADED={'gosia':PiperVoice.load(P/'models/piper/pl_PL-gosia-medium.onnx')}
for i in [1,4]:cp.make('gosia',i,cp.s['scenes'][i])
m=WhisperModel(str(P/'models/whisper-small'),device='cpu',compute_type='int8',cpu_threads=5)
def norm(t):return re.findall(r'[^\W_]+',unicodedata.normalize("NFC",t.casefold()))
def check(path,expected):
 a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype=np.float32)
 seg,_=m.transcribe(a,language='pl',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
 seg=list(seg);heard=' '.join(s.text for s in seg).strip()
 words=[{'word':w.word.strip(),'start':round(w.start,3),'end':round(w.end,3),'probability':round(w.probability,3)} for s in seg for w in (s.words or [])]
 import wave
 with wave.open(str(path),'rb') as f:dur=f.getnframes()/f.getframerate()
 return dict(expected=expected,heard=heard,exact=norm(heard)==norm(expected),duration=dur,confidence=round(sum(x['probability'] for x in words)/max(1,len(words)),3),low_confidence=[w['word'] for w in words if w['probability']<.7],words=words,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
report={}
for p in sorted((P/'takes').glob('*.wav')):
 i=int(p.stem.split('-')[-2]);r=report[p.stem]=check(p,cp.s['scenes'][i]['text'])
 print(p.stem,r['exact'],r['confidence'],r['heard'],flush=True)
(P/'voice-compare-qc.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
