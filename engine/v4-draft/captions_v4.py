import json,re
from pathlib import Path
p=Path(__file__).parent
q=json.loads((p/'dialogue-qc.json').read_text())
s=json.loads((p/'scenariusz-timed.json').read_text())
if not all(l['exact'] for l in q):raise RuntimeError('Wstrzymano: niezgodność tekstu i mowy.')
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
   if words[k-1][-1] in '?!.' and k-i>=2:
    j=k;break
  if len(words)-j==1 and j-i<5:j+=1
  txt=' '.join(words[i:j]);a=max(line['start'],rec[i]['start']);b=min(line['end'],rec[j-1]['end']+.08)
  if b<a+.35:b=a+.35
  entries.append([a,b,txt]);i=j
for i in range(len(entries)-1):entries[i][1]=min(entries[i][1],entries[i+1][0])
(p/'napisy-v4.srt').write_text('\n\n'.join(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}' for i,(a,b,txt) in enumerate(entries,1))+'\n')
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,DejaVu Sans,68,&H00FFFFFF,&H0000FFFF,&H00101010,&H78000000,-1,0,0,0,100,100,0,0,1,6,2,2,75,75,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
for a,b,txt in entries:ass+=f'Dialogue: 0,{ats(a)},{ats(b)},Caption,,0,0,0,,{txt}\n'
(p/'napisy-v4.ass').write_text(ass)
print(len(entries),'caption cues')
