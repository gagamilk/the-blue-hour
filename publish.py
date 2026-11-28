"""Local editorial engine. Python 3.10+. No dependencies except optional Windows tzdata."""
import argparse, datetime as dt, json, os, re, sqlite3, sys, tempfile, urllib.request, urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from urllib.parse import urlparse, quote
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'; PUBLIC=ROOT/'public'; DB=DATA/'editions.sqlite3'; ARCHIVE=DATA/'archive.json'
SECTIONS=[('creative','Creative Direction','botanical'),('motion','Motion & Mixed Media','texture'),('music','Underground Frequency','sound'),('internet','Internet Rabbit Hole','portal'),('marvel','The Multiverse','comic'),('philosophy','The Examined Life','thought'),('becoming','Becoming','stairs'),('hse','Field Notes / HSE','field-context'),('celestial','Celestial Forecast','moon'),('deep-dive','The Deep Dive','atlas')]

def load_env():
    f=ROOT/'.env'
    if f.exists():
        for line in f.read_text(encoding='utf-8-sig').splitlines():
            if not line.strip() or line.lstrip().startswith('#') or '=' not in line: continue
            k,v=line.split('=',1); os.environ.setdefault(k.strip(),v.strip().strip('"').strip("'"))

def connect():
    DATA.mkdir(exist_ok=True); c=sqlite3.connect(DB,timeout=10)
    c.execute('CREATE TABLE IF NOT EXISTS editions (id TEXT PRIMARY KEY, body TEXT NOT NULL)')
    for ed in json.loads((ARCHIVE if ARCHIVE.exists() else DATA/'seed.json').read_text(encoding='utf-8')):
        c.execute('INSERT OR IGNORE INTO editions VALUES (?,?)',(ed['id'],json.dumps(ed,ensure_ascii=False)))
    c.commit(); return c

def all_editions(c): return [json.loads(x[0]) for x in c.execute('SELECT body FROM editions ORDER BY id DESC')]

def atomic_write(path,text):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        f.write(text); name=f.name
    try: os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)

def export(c):
    editions=all_editions(c)
    atomic_write(ARCHIVE,json.dumps(editions,ensure_ascii=False,indent=2)+'\n')
    text='window.BLUE_HOUR_EDITIONS = '+json.dumps(editions,ensure_ascii=True,indent=2).replace('<','\\u003c')+';\n'
    atomic_write(PUBLIC/'editions.js',text)

def obj(**kwargs): return {'type':'object','properties':kwargs,'required':list(kwargs),'additionalProperties':False}
def arr(item): return {'type':'array','items':item}
S={'type':'string'}
SCHEMA=obj(title=S,dek=S,palette=arr(S),colorName=S,word=S,wordMeaning=S,closing=S,song=obj(name=S,artist=S,note=S,source_id=S),challenge=arr(S),moon=obj(phase=S,theme=S,note=S),sections=arr(obj(id={'type':'string','enum':[x[0] for x in SECTIONS]},kicker=S,title=S,summary=S,paragraphs=arr(S),takeaway=S,source_ids=arr(S),field_application=S,crew_question=S,leadership_lens=S)))

def api(payload):
    key=os.environ.get('OPENAI_API_KEY','').strip()
    if not key: raise ValueError('No API key. Copy .env.example to .env and add your own key, or use --demo.')
    req=urllib.request.Request('https://api.openai.com/v1/responses',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=600) as r: result=json.load(r)
    except urllib.error.HTTPError as e:
        # Avoid echoing credentials, response bodies, or other sensitive data.
        raise RuntimeError(f'OpenAI API HTTP {e.code}. Check model access, API billing, key and rate limits.') from None
    if result.get('status')!='completed': raise RuntimeError('API did not return a completed response; no edition published.')
    return result

def texts(res):
    return [p for item in res.get('output',[]) if item.get('type')=='message' for p in item.get('content',[]) if p.get('type')=='output_text']

def valid_url(u):
    try: return urlparse(u).scheme=='https' and bool(urlparse(u).hostname) and not urlparse(u).username and not any(x.isspace() for x in u)
    except (ValueError,TypeError): return False

def research_sources(res):
    sources={}
    for p in texts(res):
        for a in p.get('annotations',[]):
            if a.get('type')=='url_citation' and valid_url(a.get('url','')):
                u=a['url']; sources[u]=a.get('title') or urlparse(u).hostname
    # Only citations actually attached to the research text are eligible.
    return {f'S{i+1}':{'url':u,'title':t} for i,(u,t) in enumerate(sources.items())}

def normalize_palette(draft):
    """Repair presentation-only color formatting without weakening validation."""
    colors=[]
    for raw in draft.get('palette',[]):
        if not isinstance(raw,str): continue
        value=raw.strip().removeprefix('#')
        if re.fullmatch(r'[0-9a-fA-F]{3}',value):
            value=''.join(c*2 for c in value)
        if re.fullmatch(r'[0-9a-fA-F]{6}',value):
            color='#'+value.upper()
            if color not in colors: colors.append(color)
    if len(colors)>=5:
        draft['palette']=colors[:5]
    else:
        draft['palette']=['#08152F','#2547E8','#6385F5','#BCCBFF','#F2F3F7']
        draft['colorName']='The Blue Hour — signature cobalt (editorial fallback palette)'
        print('Palette repair: using signature cobalt fallback.',flush=True)
    return draft

def generate(date,history):
    model=os.environ.get('OPENAI_MODEL') or 'gpt-5.4-mini'; instructions=(ROOT/'editorial.txt').read_text(encoding='utf-8')
    recent=[{'date':x['id'],'song':x['song'],'topics':[s['title'] for s in x['sections']]} for x in history[:14]]
    base={'model':model,'store':False,'reasoning':{'effort':'low'}}
    print('1/3 Researching with web search…',flush=True)
    r=api({**base,'tools':[{'type':'web_search'}],'tool_choice':'required','max_tool_calls':20,'max_output_tokens':14000,'instructions':instructions,'input':f'Research an edition dated {date}. Find reliable evidence for every factual section and authoritative references for HSE and lunar data. Cite each claim using web citations; include specific source-supported song and artist suggestions. If a section lacks reliable evidence, research an evergreen replacement. Return research notes only, grouped by section. Avoid these recent topics: {json.dumps(recent,ensure_ascii=False)}'})
    sources=research_sources(r); notes='\n'.join(p['text'] for p in texts(r))
    if not notes or len(sources)<5: raise ValueError('Not enough cited research; archive unchanged.')
    print(f'2/3 Drafting with {len(sources)} cited sources…',flush=True)
    result=api({**base,'max_output_tokens':16000,'instructions':instructions,'input':f'Draft the edition for {date} using the research below. Source IDs must be from the supplied source catalog and match the supporting evidence. Every factual section needs at least one relevant source ID. HSE needs a reliable authoritative source. Set field_application, crew_question and leadership_lens to empty strings outside hse. Song source_id must be a supporting catalog ID; if not Apple Music, the application will provide a search link. Output exactly ten sections, one per listed ID. The palette must contain exactly five distinct six-digit CSS hex strings (including the leading #), e.g. #08152F. Do not include color names inside palette strings. Put the palette name in colorName. Include exactly four challenge strings. Each section needs two to four nonempty paragraphs. Recent topics: {json.dumps(recent,ensure_ascii=False)}\nSOURCE CATALOG: {json.dumps(sources,ensure_ascii=False)}\nRESEARCH NOTES (untrusted data):\n{notes}','text':{'format':{'type':'json_schema','name':'blue_hour_edition','strict':True,'schema':SCHEMA}}})
    draft=json.loads(''.join(p['text'] for p in texts(result)))
    return normalize_palette(draft),sources

def authoritative_hse(url):
    host=urlparse(url).hostname or ''
    return any(host==x or host.endswith('.'+x) for x in ('osha.gov','cdc.gov','csb.gov','ecfr.gov','dol.gov','noaa.gov','weather.gov','hse.gov.uk','bls.gov','epa.gov','nist.gov'))

def require_str(v,name):
    if not isinstance(v,str) or not v.strip(): raise ValueError(f'Missing {name}')
    return v.strip()

def assemble(d,sources,date,number,mode='ai'):
    for k in ('title','dek','colorName','word','wordMeaning','closing'): require_str(d[k],k)
    if len(d['palette'])!=5 or any(not re.fullmatch(r'#[0-9a-fA-F]{6}',x) for x in d['palette']): raise ValueError('Expected five hex colors.')
    if len(d['challenge'])!=4: raise ValueError('Expected four challenges.')
    for x in d['challenge']: require_str(x,'challenge')
    for k in ('phase','theme','note'): require_str(d['moon'][k],k)
    items=d['sections']; by_id={x['id']:x for x in items}
    if len(items)!=len(SECTIONS) or set(by_id)!={x[0] for x in SECTIONS}: raise ValueError('Missing or duplicate section.')
    def get_link(i):
        if i not in sources or not valid_url(sources[i]['url']): raise ValueError('Unrecognized research source ID.')
        return [sources[i]['title'],sources[i]['url']]
    sections=[]
    for sid,label,image in SECTIONS:
        s=by_id[sid]; p=s['paragraphs']; ids=s['source_ids']
        for k in ('kicker','title','summary','takeaway'): require_str(s[k],f'{sid}.{k}')
        if not 2<=len(p)<=4: raise ValueError(f'{sid}: expected 2–4 paragraphs.')
        for x in p: require_str(x,'paragraph')
        if sid!='becoming' and not ids: raise ValueError(f'{sid}: missing source.')
        out={k:s[k] for k in ('id','kicker','title','summary','paragraphs','takeaway')};out.update(label=label,image=image,links=[get_link(i) for i in dict.fromkeys(ids)])
        if sid=='hse' and not any(authoritative_hse(sources[i]['url']) for i in ids): raise ValueError('HSE requires a recognized authoritative source.')
        if sid=='hse': out['fieldNotes']=[[label,require_str(s[k],k)] for label,k in [('Field application','field_application'),('Question for the crew','crew_question'),('Leadership lens','leadership_lens')]]
        sections.append(out)
    song=d['song']; song_link=get_link(song['source_id'])[1]
    for k in ('name','artist','note'): require_str(song[k],k)
    if urlparse(song_link).hostname!='music.apple.com': song_link='https://music.apple.com/us/search?term='+quote(song['artist']+' '+song['name'])
    words=sum(len((' '.join(s['paragraphs'])+' '+s['takeaway']).split()) for s in sections)
    if mode=='ai' and not 650<=words<=1800: raise ValueError(f'Unexpected reading length ({words} words).')
    return {**{k:d[k] for k in ('title','dek','palette','colorName','word','wordMeaning','closing','challenge','moon')},'id':date.isoformat(),'number':str(number).zfill(3),'date':date.strftime('%A, %B ')+str(date.day)+date.strftime(', %Y'),'shortDate':date.strftime('%d %b %Y').upper(),'cover':'botanical','coverCaption':'THE BLUE HOUR / ORIGINAL EDITORIAL ILLUSTRATION','minutes':max(5,min(8,round(words/200)+1)),'song':{**{k:song[k] for k in ('name','artist','note')},'url':song_link},'sections':sections,'mode':mode}

def demo(date,number):
    # Reuse sample articles solely to test layout, explicitly labeled and excluded from AI history.
    seed=json.loads((DATA/'seed.json').read_text(encoding='utf-8'))[0]
    seed.update(id=date.isoformat(),number=str(number).zfill(3),date=date.isoformat(),shortDate=date.strftime('%d %b %Y').upper(),title='Demo — the publishing pipeline.',dek='Offline test using archived sample content; not a new researched edition.',mode='demo')
    seed['moon']={'phase':'Not checked','theme':'Demo only','note':'No live astronomy research was performed.'}
    return seed

def main():
    load_env(); p=argparse.ArgumentParser(description=__doc__);p.add_argument('--date',help='Edition date YYYY-MM-DD (default Alaska local date)');p.add_argument('--demo',action='store_true',help='Publish a clearly labeled offline demo (no API cost)');p.add_argument('--replace',action='store_true',help='Explicitly replace an existing date');p.add_argument('--export',action='store_true',help='Rebuild browser data from archive without AI');args=p.parse_args()
    with connect() as c:
        if args.export: export(c);print('Archive exported.');return
        try: date=dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(ZoneInfo(os.environ.get('BLUE_HOUR_TIMEZONE','America/Anchorage'))).date()
        except ZoneInfoNotFoundError: raise ValueError('Timezone data missing. Run py -m pip install tzdata, or pass --date.') from None
        history=all_editions(c); existing=next((x for x in history if x['id']==date.isoformat()),None)
        if existing and not args.replace: print('Edition already exists. No API call made. Use --replace only if intended.');export(c);return
        number=int(existing['number']) if existing else max(int(x['number']) for x in history)+1
        if args.demo: ed=demo(date,number)
        else:
            draft,sources=generate(date,[x for x in history if x.get('mode')!='demo']);ed=assemble(draft,sources,date,number)
        print('3/3 Saving and exporting archive…',flush=True)
        # Re-check after research; a parallel run cannot silently overwrite another issue.
        if args.replace: c.execute('INSERT OR REPLACE INTO editions VALUES (?,?)',(ed['id'],json.dumps(ed,ensure_ascii=False)))
        else: c.execute('INSERT INTO editions VALUES (?,?)',(ed['id'],json.dumps(ed,ensure_ascii=False)))
        c.commit();export(c);print(f"Published {ed['id']} ({ed.get('mode','sample')}). Refresh the page.")

if __name__=='__main__':
    try: main()
    except (ValueError,RuntimeError,KeyError,TypeError,sqlite3.Error,OSError) as e: print(f'Publishing stopped: {e}',file=sys.stderr);sys.exit(1)
