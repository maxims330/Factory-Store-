"""Accept agent-authored JSON on stdin. Fill only today's vacant slots, retain a small recovery journal."""
import fcntl,json,sys,os, factory
from pathlib import Path
from factory import DATA, MAX, plan, catalogue, connect, snapshot, digest, EXPORT, tx
from ideas import make

def import_batch(db,items):
    if not isinstance(items,list) or len(items)>10:raise ValueError('Od 1 do 10 historii')
    existing=catalogue()
    loaded={x['id']:x for x in existing}
    folder=DATA/'ideas'
    folder.mkdir(exist_ok=True)
    added,errors=[],[]
    with (DATA/'ideas.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (DATA/'pause').exists():return {'paused':True}
        for i,obj in enumerate(items):
            if db.execute('select count(*) from jobs where day=?',(factory.DATE(),)).fetchone()[0]>=MAX:break
            try:
                spec=make(obj,[])
                if spec.get('language')=='pl':
                    from render import verify_polish_track
                    verify_polish_track(spec,DATA)
                ident=spec['id']
                if ident in loaded:spec=loaded[ident]
                else:spec=make(obj,existing)
                dest=folder/(ident+'.json')
                if not dest.exists():
                    temp=dest.with_suffix('.partial')
                    temp.write_text(json.dumps(spec,indent=2))
                    temp.replace(dest)
                enqueued=plan(db,1,[spec])
                if enqueued:
                    added.extend(enqueued)
                    existing.append(spec)
                    loaded[ident]=spec
                else:errors.append([i,'duplicate or limit'])
            except (TypeError,KeyError,AttributeError,ValueError) as err:
                errors.append([i,str(err)[:110]])
    return {'added':added,'rejected':errors}

if __name__=='__main__':
    db=connect()
    print(json.dumps(import_batch(db,json.load(sys.stdin))))


