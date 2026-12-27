from pathlib import Path
import wave, json, os, numpy as np, hashlib
from piper_tts import PiperVoice, SynthesisConfig
P=Path(__file__).parent
s=json.loads((P/'scenariusz-v5.json').read_text())
out=P/'takes';out.mkdir(exist_ok=True)
voices=['darkman','mc_speech']
def make(v,idx,line,variant=0):
 model=P/'models/piper'/f'pl_PL-{v}-medium.onnx'
 voice=LOADED[v]
 # Per-line tempo and natural Polish punctuation; Piper isn't a true emotion-conditioned model.
 tempo={'ciekawość':.97,'uspokojenie':1.03,'tajemniczy spokój':1.09,'zaskoczenie':.98,'troska':1.02,'zdziwienie':1.07,'odkrycie':.99,'smutek':1.06,'otucha':1.00}[line['emotion']]
 if variant:tempo*=1.025 if variant==1 else .96
 cfg=SynthesisConfig(length_scale=tempo,noise_scale=.52 if not variant else .58,noise_w_scale=.34 if not variant else .42,sentence_silence=.095,normalize_audio=True)
 target=out/f'{v}-{idx:02}-{variant}.wav'
 with wave.open(str(target),'wb') as f:voice.synthesize_wav(line['text'],f,syn_config=cfg)
 # trim excess silence only, preserve natural syllables and punctuation.
 with wave.open(str(target),'rb') as f:rate=f.getframerate();raw=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').copy()
 active=np.where(np.abs(raw.astype('int32'))>140)[0]
 if len(active):
  raw=raw[max(0,active[0]-int(.05*rate)):min(len(raw),active[-1]+int(.10*rate))]
 with wave.open(str(target),'wb') as f:f.setparams((1,2,rate,len(raw),'NONE','not compressed'));f.writeframes(raw.tobytes())
 return str(target),len(raw)/rate
if __name__=='__main__':
 LOADED={v:PiperVoice.load(P/'models/piper'/f'pl_PL-{v}-medium.onnx') for v in voices}
 for v in voices:
  for i,line in enumerate(s['scenes']):
   path,duration=make(v,i,line); print(v,i,round(duration,2),flush=True)
