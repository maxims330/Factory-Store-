#!/usr/bin/env python3
"""Atomic, restartable offline queue. Production never implies publication."""
import argparse, contextlib, datetime as dt, fcntl, hashlib, json, os, re, shutil
import sqlite3, sys, tempfile, time, traceback, unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo
from render import HERE, check, encode, FF, run, polish_track
from cinematic_editions import scan_editions

DATA=Path(os.environ.get('STORY_HOME',HERE.parent/'.story-factory')).resolve()
EXPORT=DATA/'exports'
MAX=10
# Pilot gate: no mass production until the owner has reviewed a full episode.
ACTIVE_LIMIT=1
# The rejected legacy renderer stays available only in explicitly selected development mode.
LEGACY_RENDER=os.environ.get('STORY_LEGACY_RENDER')=='1'
DATE=lambda:dt.datetime.now(ZoneInfo("Europe/Warsaw")).date().isoformat()
def digest(s):
    return hashlib.sha256(''.join(c for c in unicodedata.normalize('NFC',''.join(row[2] for row in s['lines'])).casefold() if c.isalnum()).encode()).hexdigest()

def validate(s):
    if not re.fullmatch('[a-z][a-z0-9-]{1,39}',s['id']) or not 1<=len(s['title'])<=100:raise ValueError('title/id')
    if not 10<=s['duration']<=150 or s['style'] not in range(5):raise ValueError('runtime/style')
    if s.get('voice','rms') not in ['rms','slt','awb','kal','kal16']:raise ValueError('voice')
    if 'master' in s and not re.fullmatch('[a-z0-9-]+[.]m4a',s['master']):raise ValueError('master path')
    for rows in [s['lines'],s.get('phrases',s['lines'])]:
        if not rows:raise ValueError('empty script')
        prev=0
        for a,b,line in rows:
            if not prev<=a<b<=s['duration'] or b-a<.26 or len(line)/(b-a)>32:raise ValueError('subtitle timing '+line)
            if not re.fullmatch(r"[a-zA-Z0-9ąęćłńóśźżĄĘĆŁŃÓŚŹŻ ,.'?!-]{1,165}",line):raise ValueError('unexpected script characters')
            prev=b
    if 'phrases' in s and ' '.join(x[2] for x in s['phrases'])!=' '.join(x[2] for x in s['lines']):
        raise ValueError('transcript mismatch')
    prev=-1
    for shot in s['cuts']:
        if len(shot) not in [2,3] or not prev<shot[0]<=s['duration'] or shot[1] not in range(31):raise ValueError('scene')
        if len(shot)==3 and not re.fullmatch('[A-Z0-9:?!-]{1,9}',shot[2]):raise ValueError('sign')
        prev=shot[0]
    if s['cuts'][0][0]!=0 or prev!=s['duration']:raise ValueError('timeline')
    return s

def catalogue():
    specs=json.loads((HERE/'stories.json').read_text())
    if (HERE/'stories_pl.json').is_file():specs+=json.loads((HERE/'stories_pl.json').read_text())
    for p in sorted((DATA/'ideas').glob('*.json')): specs.append(json.loads(p.read_text()))
    return [validate(s) for s in specs]

def connect():
    EXPORT.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(DATA/'factory.sqlite',timeout=15,isolation_level=None)
    db.row_factory=sqlite3.Row
    db.execute('''CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, digest TEXT UNIQUE, day TEXT, state TEXT,
        spec TEXT, tries INT DEFAULT 0, qc TEXT, updated REAL, issue TEXT)''')
    return db

@contextlib.contextmanager
def tx(db):
    db.execute('BEGIN IMMEDIATE')
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise

def has_voice(spec):
    if spec.get('language')!='pl':return False
    try:polish_track(spec,DATA);return True
    except ValueError:return False

def plan(db,limit=MAX,specs=None):
    if not LEGACY_RENDER:return []
    specs=specs if specs is not None else catalogue()
    added=[]
    with tx(db):
        day=DATE()
        # A previous Polish pilot awaiting review is not permission to scale.
        if db.execute("select 1 from jobs where json_extract(spec,'$.language')='pl' and state in ('queued','rendering','draft') limit 1").fetchone():return []
        slots=ACTIVE_LIMIT-db.execute("select count(*) from jobs where day=? and json_extract(spec,'$.language')='pl'", (day,)).fetchone()[0]
        for s in specs:
            if len(added)>=min(limit,slots):break
            validate(s)
            if s.get('language')!='pl' or not has_voice(s):continue
            new=db.execute('insert or ignore into jobs(id,digest,day,state,spec,updated) values(?,?,?,?,?,?)',
                   (s['id'],digest(s),day,'queued',json.dumps(s),time.time())).rowcount
            if new:added.append(s['id'])
    return added

def retry(db):
    if not LEGACY_RENDER:return 0
    return db.execute("update jobs set state='queued',issue=null where state='failed' and tries<3 and json_extract(spec,'$.language')='pl'").rowcount

def snapshot(db):
    specs=catalogue()
    jobs=[]
    rows={r['id']:r for r in db.execute('select * from jobs')}
    for s in specs:
        r=rows.get(s['id'])
        if r is not None:s=json.loads(r['spec'])
        st=r['state'] if r else 'idea'
        if s.get('language')=='pl' and st=='idea' and not has_voice(s):st='needs_voice'
        if st in ('ready','draft') and not (EXPORT/s['id']/'film.mp4').is_file():st='missing'
        jobs.append(dict(language=s.get('language','en'),id=s['id'],title=s['title'],caption=s['caption'],seconds=s['duration'],state=st,
                    voice='master' if 'master' in s else 'preview',qc=json.loads(r['qc']) if r and r['qc'] else None,
                    day=r['day'] if r else None,issue=r['issue'] if r else ('Brak polskiej narracji.' if st=='needs_voice' else None),tries=r['tries'] if r else 0,
                    visual_review='pending',voice_review='pending'))
    # Dubbed editions preserve the original job, its date and its production slot.
    for path in sorted(EXPORT.glob('pl-*/edition.json')):
        edition=validate(json.loads(path.read_text()))
        if path.parent.name!=edition['id'] or edition.get('language')!='pl':continue
        if not (path.parent/'film.mp4').is_file():continue
        qc=json.loads((path.parent/'qc.json').read_text())
        if qc.get('technical_qc')!='pass':continue
        jobs.append(dict(id=edition['id'],title=edition['title'],caption=edition['caption'],language='pl',
            seconds=edition['duration'],state='draft',voice='master',qc=qc,day=None,issue='Wymagana ocena obrazu i wymowy.',tries=0,visual_review='pending',voice_review='pending'))
    jobs.extend(scan_editions(HERE.parent/'assets'/'editions', {j['id'] for j in jobs}))
    return dict(jobs=jobs,today=DATE(),limit=ACTIVE_LIMIT,productionTarget=MAX,addedToday=sum(j['day']==DATE() and j['language']=='pl' for j in jobs),
                publication=False,worker=locked(),paused=(DATA/'pause').exists(),productionMode='legacy' if LEGACY_RENDER else 'native3d',nativeStatus='technical_test')

def locked():
    with (DATA/'worker.lock').open('a') as f:
        try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return True
    return False

def claim(db):
    with tx(db):
        if (DATA/'pause').exists():return None
        row=db.execute("select * from jobs where state='queued' and json_extract(spec,'$.language')='pl' order by rowid limit 1").fetchone()
        if row:db.execute("update jobs set state='rendering',tries=tries+1,updated=? where id=?",(time.time(),row['id']))
        return row

def pack(s,folder):
    ident=s['id']
    final=EXPORT/ident
    if final.exists():
        # A previous process may have crashed after the atomic rename.
        if json.loads((final/'story.json').read_text())!=s:raise RuntimeError('export collision')
        return check(final/'film.mp4',s['duration'])
    count=encode(s,folder,DATA,1080 if 'master' in s else 720)
    qc=check(folder/'film.mp4',s['duration'])
    qc.update(subtitles=count,shots=len(s['cuts'])-1,language='pl',visual_review='pending',voice_review='pending',speech_match='not_verified',publication_allowed=False)
    if count<3:raise ValueError('captions missing')
    run(FF+['-ss',str(7.23 if ident=='floor-42' else 1.25),'-i',folder/'film.mp4',
            '-vf','scale=360:640','-frames:v','1','-q:v','3',folder/'cover.jpg'])
    (folder/'qc.json').write_text(json.dumps(qc,indent=2))
    (folder/'story.json').write_text(json.dumps(s,indent=2))
    (folder/'post.txt').write_text(s['title']+'\n\n'+s['caption']+'\n\nAutorska animacja. Narracja i produkcja ze wsparciem AI.\n')
    for item in ['dub.wav','line.txt','draft.m4a','subs.ass','cuts']:(folder/item).unlink(missing_ok=True)
    folder.rename(final)
    return qc

def worker(db):
    if not LEGACY_RENDER:return
    with (DATA/'worker.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
        db.execute("""update jobs set state=case when tries<3 then 'queued' else 'failed' end,
                       issue='Przerwano renderowanie' where state='rendering'""")
        while True:
            row=claim(db)
            if not row:return
            job=row['id']
            status,qc,issue='failed',None,None
            try:
                s=validate(json.loads(row['spec']))
                if s.get('language')!='pl':raise ValueError('Dozwolony wyłącznie język polski')
                with tempfile.TemporaryDirectory(dir=DATA,prefix='render-') as name:
                    qc=pack(s,Path(name))
                    status='draft'
            except Exception as exc:
                traceback.print_exc(file=sys.stderr)
                issue='Błąd produkcji lub kontroli jakości ('+type(exc).__name__+')'
            db.execute("update jobs set state=?,qc=?,issue=?,updated=? where id=?",
                      (status,json.dumps(qc),issue,time.time(),job))
            print(job,status,file=sys.stderr,flush=True)

def fill(db,limit):
    if not LEGACY_RENDER:return
    limit=min(limit,ACTIVE_LIMIT)
    # Schedule once per local date. An unavailable model leaves a short batch, without duplicate content.
    model=os.environ.get('STORY_LOCAL_MODEL')
    day=DATE()
    slots=limit-db.execute("select count(*) from jobs where day=? and json_extract(spec,'$.language')='pl'",(day,)).fetchone()[0]
    if slots>0:plan(db,slots)
    if not model:return
    with (DATA/'ideas.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
        mark=DATA/('generation-'+day)
        if mark.exists():return
        count=db.execute("select count(*) from jobs where day=? and json_extract(spec,'$.language')='pl'",(day,)).fetchone()[0]
        if count>=limit:return
        mark.touch()
        from ideas import generate
        for _ in range(limit-count):
            if (DATA/'pause').exists():break
            try:plan(db,1,[generate(model,catalogue())])
            except ValueError:traceback.print_exc()
            except Exception:
                traceback.print_exc()
                break

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['status','plan','run','work','retry','daily','pause','resume'])
    parser.add_argument('--limit',type=int,choices=range(1,11),default=MAX)
    args=parser.parse_args()
    db=connect()
    if args.action=='pause':(DATA/'pause').touch()
    if args.action=='resume':(DATA/'pause').unlink(missing_ok=True)
    if args.action=='retry':retry(db)
    if args.action in ('plan','run'):plan(db,args.limit)
    if args.action in ('run','work'):worker(db)
    if args.action=='daily':
        while True:
            if not (DATA/'pause').exists():
                fill(db,args.limit)
                worker(db)
            time.sleep(900)
    print(json.dumps(snapshot(db)))
if __name__=='__main__':main()

