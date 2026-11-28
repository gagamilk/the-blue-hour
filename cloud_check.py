"""Refuse an invalid/demo archive before committing or uploading it."""
import datetime as dt,json,re
from pathlib import Path
from publish import ARCHIVE,PUBLIC,DATA,SECTIONS,valid_url,authoritative_hse

def check(archive=ARCHIVE, public=PUBLIC):
    issues=json.loads(archive.read_text(encoding='utf-8'))
    assert issues and isinstance(issues,list), 'Missing archive'
    seen=set(); numbers=set()
    for e in issues:
        d=e['id']; assert dt.date.fromisoformat(d).isoformat()==d and d not in seen, 'Duplicate or invalid date'
        seen.add(d); n=int(e['number']); assert n not in numbers and n>0,'Invalid issue number'; numbers.add(n)
        assert e.get('mode') in (None,'sample','ai'), 'Demo or unknown mode cannot be deployed'
        assert e['title'].strip() and len(e['palette'])==5 and len(e['challenge'])==4
        assert all(re.fullmatch(r'#[a-fA-F0-9]{6}',c) for c in e['palette'])
        assert valid_url(e['song']['url'])
        assert [s['id'] for s in e['sections']]==[s[0] for s in SECTIONS], 'Incorrect sections'
        for s in e['sections']:
            assert s['title'].strip() and s['paragraphs']
            assert all(valid_url(u) for _,u in s.get('links',[])), 'Unsafe article URL'
            if e.get('mode')=='ai':
                assert s['id']=='becoming' or s.get('links'), 'Missing source'
                if s['id']=='hse': assert any(authoritative_hse(u) for _,u in s['links']), 'Missing authoritative HSE source'
            assert re.fullmatch(r'[a-z0-9-]+',s['image']) and (public/'assets'/f"{s['image']}.svg").is_file()
        assert re.fullmatch(r'[a-z0-9-]+',e['cover']) and (public/'assets'/f"{e['cover']}.svg").is_file()
    assert [e['id'] for e in issues]==sorted(seen,reverse=True), 'Archive must be newest first'
    js=(public/'editions.js').read_text(encoding='utf-8'); prefix='window.BLUE_HOUR_EDITIONS = '
    assert js.startswith(prefix) and json.loads(js[len(prefix):].strip().removesuffix(';'))==issues, 'Browser export differs from archive'
    for path in public.rglob('*'):
        assert not path.is_symlink(), 'Symlink in public directory'
        if path.is_file(): assert path.suffix in ('.html','.css','.js','.svg','.png','.webmanifest'), 'Unexpected public file'
    return len(issues)

if __name__=='__main__': print(f'Validated {check()} editions for cloud deployment.')
