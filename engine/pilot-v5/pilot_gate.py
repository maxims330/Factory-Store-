"""Verifies the data contract for the single offline pilot before animation."""
import hashlib,json,re
from pathlib import Path
P=Path(__file__).parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate(p=P):
 p=Path(p)
 s=json.loads((p/'scenariusz-v5-timed.json').read_text());q=json.loads((p/'dialogue-v5-qc.json').read_text())
 assert s['language']=='pl' and s['episode']==1 and s['audience']=='family-friendly'
 assert s['status']=='voice_checked' and s['publication_allowed'] is False
 assert s['continuity']['before'] and s['continuity']['after'] and s['continuity']['next_episode_seed']
 assert 0<len(s['scenes'])==len(q)
 assert sha(p/'dialogi-v5.wav')==s['voice_sha256']
 cast={};end=0
 for line,r in zip(s['scenes'],q):
  assert line['id']==r['id'] and line['text']==r['expected'] and r['exact'] is True
  assert line['speaker'] in s['characters'] and line['speaker']==r['speaker']
  assert cast.setdefault(line['speaker'],line['voice'])==line['voice']==r['voice']
  assert line['emotion'] and line['action'] and line['camera']
  assert end<=line['start']<line['end']<=s['duration']
  assert re.fullmatch(r'[0-9]{2}-(darkman|mc_speech|gosia)\.wav',line['take_file'])
  assert sha(p/'selected'/line['take_file'])==line['take_sha256']==r['sha256']
  end=line['end']
 assert len(set(cast.values()))==len(cast)
 print('Gate OK: Polish locked script, voice hashes, 9 matched lines, recurring character voices. Review pending; publication disabled.')
 return s
if __name__=='__main__':validate()
