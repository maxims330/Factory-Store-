from faster_whisper import WhisperModel
from pathlib import Path
import json,re,unicodedata,subprocess,numpy as np,os
p=Path(__file__).parent
m=WhisperModel(os.environ.get('ASTRO_WHISPER_MODEL',str(p.parent/'voice-kit/models/whisper-small')),device='cpu',compute_type='int8',cpu_threads=5)
s=json.loads((p/'scenariusz-timed.json').read_text())
def norm(t):return re.findall(r'[^\W_]+',unicodedata.normalize("NFC",t.casefold()))
report=[]
for i,l in enumerate(s['scenes']):
 wav=p/f'line-{i:02}.wav'
 seg,_=m.transcribe(np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(wav),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype=np.float32),language='pl',beam_size=5,word_timestamps=True,condition_on_previous_text=False)
 seg=list(seg);heard=' '.join(x.text for x in seg).strip();ref=l['text']
 words=[{'word':w.word.strip(),'start':round(w.start+l['start'],3),'end':round(w.end+l['start'],3),'probability':round(w.probability,3)} for x in seg for w in (x.words or [])]
 report.append({'speaker':l['speaker'],'expected':ref,'heard':heard,'exact':norm(heard)==norm(ref),'lowConfidence':[w['word'] for w in words if w['probability']<.7],'words':words})
 print(i,report[-1]['exact'],heard,report[-1]['lowConfidence'],flush=True)
(p/'dialogue-qc.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
