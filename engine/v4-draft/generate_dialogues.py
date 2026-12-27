from supertonic import TTS
from pathlib import Path
import numpy as np, json, soundfile as sf
p=Path(__file__).parent
t=TTS(auto_download=False, model_dir=p/'models', intra_op_num_threads=6,inter_op_num_threads=1)
np.random.seed(41)
s=json.loads((p/'scenariusz.json').read_text())
VOICE={'Kuba':'M3','Ola':'F1','Konduktor':'M2'}
chunks=[];at=0.16;rate=t.sample_rate
for i,line in enumerate(s['scenes']):
 who=line['speaker']; speed=1.09 if i in (0,3,6,7) else 1.01
 a,d=t.synthesize(line['text'],t.get_voice_style(VOICE[who]),lang='pl',total_steps=12,speed=speed)
 a=np.asarray(a).reshape(-1).astype(np.float32)
 # preserve short natural breath / pauses, remove extended zero-padding only.
 active=np.flatnonzero(np.abs(a)>.002)
 if len(active):
  a=a[max(0,active[0]-int(.05*rate)):min(len(a),active[-1]+int(.10*rate))]
 # level per character, no hard pitch processing
 pk=np.max(np.abs(a))
 if pk>.92:a=a*(.92/pk)
 dur=len(a)/rate;line.update(start=round(at,3),end=round(at+dur,3),voice=VOICE[who]);at+=dur+.20
 sf.write(p/f'line-{i:02}.wav',a,rate);chunks.extend((a,np.zeros(int(.20*rate),np.float32)));print(i,who,dur,flush=True)
audio=np.concatenate([np.zeros(int(.16*rate),np.float32)]+chunks)
sf.write(p/'dialogi-v4.wav',audio,rate)
s['duration']=len(audio)/rate
(p/'scenariusz-timed.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
