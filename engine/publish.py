"""CLI-only publishing. No public server endpoint. Review manifests authorize a single immutable file."""
import argparse, datetime as dt, hashlib, json, os, re, sys, urllib.parse, urllib.request
from pathlib import Path
from factory import DATA, EXPORT, connect, check, tx

YT='https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=false'
TT='https://open.tiktokapis.com/v2/post/publish/inbox/video/init/'
class StopRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):return None

def send(url,method,headers,body,hosts):
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!='https' or parsed.netloc not in hosts:raise ValueError('host')
    if not isinstance(body,bytes):
        body=json.dumps(body).encode()
        headers={**headers,'Content-Type':'application/json; charset=utf-8'}
    req=urllib.request.Request(url,data=body,headers=headers,method=method)
    with urllib.request.build_opener(StopRedirect()).open(req,timeout=360) as resp:
        return resp.status,resp.headers,resp.read(1000000)

def youtube(movie,ticket,token):
    meta={'snippet':{'title':ticket['title'],'description':ticket['description'],'categoryId':'1'},
          'status':{'privacyStatus':ticket['privacy'],'selfDeclaredMadeForKids':ticket['madeForKids'],
                    'containsSyntheticMedia':ticket['synthetic']}}
    if ticket.get('publishAt'):
        meta['status']['publishAt']=ticket['publishAt']
    auth={'Authorization':'Bearer '+token}
    allowed={'www.googleapis.com','youtube.googleapis.com'}
    code,headers,_=send(YT,'POST',{**auth,'X-Upload-Content-Type':'video/mp4',
        'X-Upload-Content-Length':str(movie.stat().st_size)},meta,allowed)
    if code not in [200,201]:raise RuntimeError('init')
    code,_,data=send(headers['Location'],'PUT',{**auth,'Content-Type':'video/mp4'},movie.read_bytes(),allowed)
    if code not in [200,201]:raise RuntimeError('put')
    return json.loads(data)['id']

def tiktok(movie,ticket,token):
    size=movie.stat().st_size
    if not 0<size<=64000000:raise ValueError('single chunk only')
    code,_,data=send(TT,'POST',{'Authorization':'Bearer '+token},{'source_info':{
        'source':'FILE_UPLOAD','video_size':size,'chunk_size':size,'total_chunk_count':1}}, {'open.tiktokapis.com'})
    result=json.loads(data)
    if code!=200 or result['error']['code']!='ok':raise RuntimeError('init')
    record=result['data']
    code,_,_=send(record['upload_url'],'PUT',{'Content-Type':'video/mp4',
        'Content-Range':f'bytes 0-{size-1}/{size}'},movie.read_bytes(),{'open-upload.tiktokapis.com'})
    if code not in [200,201]:raise RuntimeError('put')
    return record['publish_id']

def ticket_for(db,ident,platform):
    row=db.execute("select * from jobs where id=? and state='ready'",(ident,)).fetchone()
    if not row or platform not in ['youtube','tiktok']:raise ValueError('only ready jobs')
    spec=json.loads(row['spec'])
    qc=json.loads(row['qc'] or '{}')
    if spec.get('language')!='pl' or qc.get('visual_review')!='pass' or qc.get('voice_review')!='pass' or qc.get('speech_match')!='pass' or qc.get('publication_allowed') is not True:
        raise ValueError('Wymagana akceptacja wyglądu, polskiej wymowy i zgodności napisów')
    movie=EXPORT/ident/'film.mp4'
    if movie.is_symlink() or movie.stat().st_size>64000000:raise ValueError('size or link')
    doc=dict(id=ident,platform=platform,sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),
             account='',approved=False)
    if platform=='youtube':doc.update(title=spec['title'],description=spec['caption']+'\nAutorska animacja. Narracja i produkcja ze wsparciem AI.',
            madeForKids=None,synthetic=None,privacy='private',publishAt=None)
    return doc,movie,spec['duration']

def verify(doc,template):
    if set(doc)!=set(template) or any(doc[k]!=template[k] for k in ('id','platform','sha256')):raise ValueError('changed file')
    if doc['approved'] is not True or not str(doc['account']).strip():raise ValueError('no consent')
    if doc['platform']=='youtube':
        if type(doc['madeForKids'])!=bool or type(doc['synthetic'])!=bool:raise ValueError('classification')
        if doc['privacy'] not in ['private','unlisted','public']:raise ValueError('privacy')
        if not 1<=len(doc['title'])<=100 or len(doc['description'].encode())>5000:raise ValueError('metadata')
        if doc['publishAt'] is not None:
            date=dt.datetime.fromisoformat(doc['publishAt'].replace('Z','+00:00'))
            if date.tzinfo is None or date<=dt.datetime.now(dt.timezone.utc) or doc['privacy']!='private':
                raise ValueError('schedule')

def deliver(db,ticket):
    base,movie,seconds=ticket_for(db,ticket['id'],ticket['platform'])
    verify(ticket,base)
    check(movie,seconds)
    dest=ticket['platform']
    name=dest.upper()
    if ticket['account']!=os.environ.get(name+'_ACCOUNT'):raise ValueError('account label')
    token=os.environ.get(name+'_ACCESS_TOKEN')
    if not token:raise ValueError('no OAuth token')
    db.execute('create table if not exists outgoing(id text,platform text,state text,ref text,unique(id,platform))')
    with tx(db):db.execute("insert into outgoing values(?,?,'pending',null)",(ticket['id'],dest))
    # Never blindly retry an ambiguous upload.
    ref=(youtube if dest=='youtube' else tiktok)(movie,ticket,token)
    db.execute("update outgoing set state=?,ref=? where id=? and platform=?",
               ('inbox' if dest=='tiktok' else 'accepted',ref,ticket['id'],dest))
    return ref

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('platform',choices=['youtube','tiktok'])
    parser.add_argument('id')
    parser.add_argument('--send',action='store_true')
    a=parser.parse_args()
    db=connect()
    ticket,_,_=ticket_for(db,a.id,a.platform)
    target=DATA/'approvals'
    target.mkdir(mode=0o700,exist_ok=True)
    file=target/(a.platform+'-'+a.id+'.json')
    if not a.send:
        with file.open('x') as out:json.dump(ticket,out,indent=2,ensure_ascii=False)
        print(file)
    else:
        doc=json.loads(file.read_text())
        verify(doc,ticket)
        print(deliver(db,doc))
if __name__=='__main__':
    try:main()
    except Exception as exc:
        sys.exit('Wstrzymano. Sprawdź zgodę, konto, plik, OAuth i rejestr wysyłek. '+type(exc).__name__)


