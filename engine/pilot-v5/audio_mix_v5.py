"""Private, original sound effects only (no music, no external recordings)."""
import json,wave,math,hashlib
from pathlib import Path
import numpy as np
P=Path(__file__).parent
s=json.loads((P/'scenariusz-v5-timed.json').read_text())
assert s['status']=='voice_checked'
with wave.open(str(P/'dialogi-v5.wav'),'rb') as f:sr=f.getframerate();speech=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(np.float32)/32768.
n=len(speech);fx=np.zeros(n,np.float32);rng=np.random.default_rng(20261226)
def put(t,array):
 a=max(0,round(t*sr));b=min(n,a+len(array));fx[a:b]+=array[:b-a]
def noise(d,amp,decay=3):
 t=np.arange(int(d*sr))/sr;raw=rng.normal(0,1,len(t));kernel=np.ones(30)/30
 return (np.convolve(raw,kernel,mode='same')*amp*np.exp(-decay*t)).astype(np.float32)
def hum(d,amp):
 t=np.arange(int(d*sr))/sr;env=np.minimum(1,t/.35)*np.minimum(1,(d-t)/.35);raw=rng.normal(0,1,len(t));low=np.convolve(raw,np.ones(120)/120,mode='same')
 return (amp*env*(.55*np.sin(2*np.pi*52*t)+.18*np.sin(2*np.pi*89*t)+.7*low)).astype(np.float32)
# station air far below voices, ticket punch, departing train, phone buzz, album page.
put(.05,hum(s['scenes'][2]['end'],.014))
put(s['scenes'][3]['start']+.85,noise(.18,.16,18))
put(s['scenes'][3]['start']+.25,hum(s['scenes'][3]['end']-s['scenes'][3]['start'],.027))
t=s['scenes'][4]['start']-.15
for i in range(2):
 tt=np.arange(int(.22*sr))/sr;env=np.minimum(tt/.012,1)*np.minimum((.22-tt)/.025,1)
 put(t+i*.28,(.040*env*(np.sin(2*np.pi*136*tt)+.25*np.sin(2*np.pi*272*tt))).astype(np.float32))
put(s['scenes'][6]['start']+.20,noise(.4,.055,7))
put(s['scenes'][8]['start']+1.6,noise(.5,.065,5))
# Adaptive duck: audio RMS over 20ms block; keeps effects below speaking.
block=max(1,int(sr*.02));rms=np.zeros(n,np.float32)
for a in range(0,n,block):rms[a:a+block]=np.sqrt(np.mean(speech[a:a+block]**2))
duck=np.clip(1-4*rms,.28,1)
fx*=duck
mixed=.86*speech+fx
peak=np.max(np.abs(mixed))
if peak>.95:mixed*=.95/peak
with wave.open(str(P/'mix-v5.wav'),'wb') as f:f.setparams((1,2,sr,n,'NONE','not compressed'));f.writeframes((mixed*32767).astype('<i2').tobytes())
print('duration',len(mixed)/sr,'peak',float(np.max(np.abs(mixed))),'voice rms',float(np.sqrt(np.mean(speech**2))),'fx rms',float(np.sqrt(np.mean(fx**2))))
