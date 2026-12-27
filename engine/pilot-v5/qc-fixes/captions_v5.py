import json,re,hashlib
from pathlib import Path
p=Path(__file__).parent
q=json.loads((p/'dialogue-v5-qc.json').read_text());s=json.loads((p/'scenariusz-v5-timed.json').read_text())
assert s['status']=='voice_checked' and all(l['exact'] for l in q) and hashlib.sha256((p/'dialogi-v5.wav').read_bytes()).hexdigest()==s['voice_sha256']
def ts(t):
 ms=round(t*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{sec:02},{ms:03}'
def ats(t):
 cs=round(t*100);h,cs=divmod(cs,360000);m,cs=divmod(cs,6000);sec,cs=divmod(cs,100);return f'{h}:{m:02}:{sec:02}.{cs:02}'
entries=[]
for line,qc in zip(s['scenes'],q):
 words=line['text'].split();rec=qc['words']
 if len(words)!=len(rec):raise RuntimeError('Niezgodność tokenizacji')
 i=0
 while i<len(words):
  j=min(i+4,len(words))
  for k in range(i+1,j):
   if words[k-1][-1] in '?!.' and k-i>=2:j=k;break
  if len(words)-j==1 and j-i<5:j+=1
  txt=' '.join(words[i:j]);a=max(line['start'],rec[i]['start']);b=min(line['end'],rec[j-1]['end']+.08)
  b=max(b,a+.30);entries.append([a,b,txt,line['speaker']]);i=j
for i in range(len(entries)-1):entries[i][1]=min(entries[i][1],entries[i+1][0])
assert all(0<=a<b<=s['duration'] for a,b,*_ in entries)
(p/'napisy-v5.srt').write_text('\n\n'.join(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}' for i,(a,b,txt,_) in enumerate(entries,1))+'\n')
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Kuba,DejaVu Sans,60,&H00FFFFFF,&H0000FFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,275,1
Style: Ola,DejaVu Sans,60,&H00D5BDFF,&H0000FFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,275,1
Style: Konduktor,DejaVu Sans,60,&H006FDDFF,&H0000FFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,275,1
Style: Time,DejaVu Sans,52,&H00FFFFFF,&H0000FFFF,&H00101010,&H78000000,-1,0,0,0,100,100,1,0,3,5,0,8,55,55,105,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
# Explicit on-screen safe width, preserve cue timestamps and text.
from PIL import ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',60)
def wrap(txt):
 if font.getlength(txt)<=850:return txt
 parts=txt.split()
 choices=[(' '.join(parts[:i]),' '.join(parts[i:])) for i in range(1,len(parts))]
 best=min(choices,key=lambda pair:max(font.getlength(x) for x in pair))
 assert all(font.getlength(x)<=850 for x in best),txt
 return r'\N'.join(best)
for a,b,txt,sp in entries:ass+=f'Dialogue: 0,{ats(a)},{ats(b)},{sp},,0,0,0,,{wrap(txt)}\n'
for a,b,txt in [(0,2.4,'WARSZAWA • 23:59'),(s['scenes'][4]['start'],s['scenes'][4]['start']+2.4,'NASTĘPNEGO RANKA • 06:12'),(s['scenes'][8]['start'],s['scenes'][8]['start']+2.4,'TEGO SAMEGO DNIA • 15:10')]:
 ass+=f'Dialogue: 1,{ats(a)},{ats(b)},Time,,0,0,0,,{txt}\n'
(p/'napisy-v5.ass').write_text(ass)
print(len(entries),'caption cues')
