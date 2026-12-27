"""Optional local-only script generation using an already installed Ollama model."""
import json, os, math, re, urllib.request
from difflib import SequenceMatcher
from factory import DATA, catalogue, digest, validate

SCENES={0:"train at bedroom",1:"high rise room",2:"brother onboard",3:"worried boy",6:"boarding",
  7:"brothers",8:"points up",9:"ticket sign",11:"moving train",12:"window",13:"room in the sky",
  14:"boy looks up",15:"hundreds of rooms",16:"talk to brother",17:"brother raises arms",18:"bandaged hands",
  20:"girl at window",21:"girl in room",22:"brother",23:"boy smiles",24:"last seat",25:"pair on platform",
  26:"girl",27:"girl speaking",28:"birthday picture",29:"birthday cake",30:"twins and candles"}

def make(obj,existing):
    if obj.get('language')!='pl':raise ValueError('Wymagany język polski: language=pl')
    shots=obj['shots']
    if not 7<=len(shots)<=22:raise ValueError('shot count')
    result={'style':1+len(existing)%4,'title':obj['title'].strip(),'caption':obj['caption'].strip(),
            'lines':[],'cuts':[]}
    if not re.fullmatch(r"[a-zA-Z0-9ąęćłńóśźżĄĘĆŁŃÓŚŹŻ ,.'?!-]{8,95}",result['title']):raise ValueError('title')
    if not re.fullmatch(r"[a-zA-Z0-9ąęćłńóśźżĄĘĆŁŃÓŚŹŻ #,.'?!-]{8,180}",result['caption']):raise ValueError('caption')
    now=0
    for shot in shots:
        scene=shot['scene']
        if type(scene)!=int or scene not in SCENES:raise ValueError('unknown scene')
        words=shot['words'].strip()
        if not 2<=len(words.split())<=13:raise ValueError('line length')
        cut=[now,scene]
        if scene==9:cut.append(shot.get('sign') or 'DALEJ')
        if scene==1:cut.append('42')
        result['cuts'].append(cut)
        end=round(now+max(2,len(words.split())*.39+.6),2)
        result['lines'].append([round(now+.1,2),round(end-.19,2),words])
        now=end
    result['duration']=math.ceil(now+.3)
    result['cuts'].append([result['duration'],0])
    result['id']='auto-'+digest(result)[:16]
    if obj.get('language')=='pl':
        result['language']='pl'
        result['master']=result['id']+'.m4a'
    if len({s['scene'] for s in shots})<6:raise ValueError('too few scenes')
    def key(s):return ' '.join(x[2].lower() for x in s['lines'])
    for old in existing:
        if result['title'].casefold()==old['title'].casefold() or SequenceMatcher(None,key(old),key(result)).ratio()>.69:
            raise ValueError('similar story')
    return validate(result)

def generate(model,existing):
    # The daemon must be configured with OLLAMA_NO_CLOUD=1. Use a preinstalled model only.
    if not re.fullmatch(r'[A-Za-z0-9_.:-]{1,70}',model) or 'cloud' in model.lower():raise ValueError('local model required')
    if os.environ.get('STORY_OFFLINE_CONFIRMED')!='1':raise RuntimeError('local-only mode not confirmed')
    base='http://127.0.0.1:11434/api/'
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*a):return None
    local=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with local.open(base+'tags',timeout=4) as res:tags=json.loads(res.read(1000000))
    if not any(x['name']==model and not x.get('remote_model') and not x.get('remote_host') for x in tags['models']):
        raise ValueError('model missing')
    prompt=('Napisz oryginalną polską fikcyjną historię do pionowego filmu, dla ogólnej widowni. No brands, IP characters, '
        'real people, violence, sexual content, links or sales. Start in the middle of a surprising scene. '
        'Use 9 to 16 different shots in this voxel world. End on a specific unexpected reveal. '
        'Użyj od 2 do 11 polskich słów w pierwszej osobie na ujęcie, polskich znaków i poprawnej gramatyki. Żadnego angielskiego. '
        'JSON only, example shape {"language":"pl","title":"Krótki tytuł","caption":"Co byś zrobił? #KlockowyParadoks",'
        '"shots":[{"scene":9,"words":"Napis się zmienił.","sign":"CZEKAJ"}]}. '
        'Scene numbers must match. Use an uppercase sign of max 8 letters for scene 9. Available scenes '
        +json.dumps(SCENES)+' Avoid these previous concepts '+json.dumps([s['title'] for s in existing[-40:]]))
    req=urllib.request.Request(base+'generate',data=json.dumps(dict(model=model,prompt=prompt,stream=False,format='json',
        options=dict(num_predict=1700,temperature=.91))).encode(),headers={'Content-Type':'application/json'})
    with local.open(req,timeout=400) as res:raw=json.loads(res.read(500000))
    s=make(json.loads(raw['response']),existing)
    path=DATA/'ideas'
    path.mkdir(parents=True,exist_ok=True)
    file=path/(s['id']+'.json')
    tmp=file.with_suffix('.partial')
    tmp.write_text(json.dumps(s,indent=2))
    tmp.replace(file)
    return s
if __name__=='__main__':
    print(generate(os.environ['STORY_LOCAL_MODEL'],catalogue())['id'])

