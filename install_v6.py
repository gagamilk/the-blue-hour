"""Apply the art-direction upgrade to the existing project without replacing its files.
Run from the project root after copying the two art-direction files into public.
"""
from pathlib import Path
import re
import sys

def install(root: Path):
    public = root / 'public'
    index, sw = public / 'index.html', public / 'sw.js'
    required = [root/'publish.py', index, public/'app.js', public/'editions.js', public/'art-direction.css', public/'art-direction.js', sw]
    missing = [str(p.relative_to(root)) for p in required if not p.is_file()]
    if missing:
        raise ValueError('Missing project files: '+', '.join(missing))
    html = index.read_text(encoding='utf-8')
    worker = sw.read_text(encoding='utf-8')
    if '<div class="publication-bar"' not in html or 'id="main"' not in html or html.count('</head>') != 1 or '</footer>' not in html:
        raise ValueError('Unexpected index.html layout; no files changed.')
    if "const FILES = [" not in worker or not re.search(r"const CACHE = PREFIX \+ '[^']+';",worker):
        raise ValueError('Unexpected service worker layout; no files changed.')
    if 'art-direction.css' not in html:
        html=html.replace('</head>', '<link rel="stylesheet" href="art-direction.css"></head>')
    if 'art-direction.js' not in html:
        html=html.replace('</head>', '<script defer src="art-direction.js"></script></head>')
    if 'bh6-version' not in html:
        if '<div class="footer-right">' not in html:
            raise ValueError('Unexpected footer; no files changed.')
        html=html.replace('<div class="footer-right">','<div class="footer-right"><span class="bh6-version">V6.0 · THE ART DIRECTION</span>',1)
    for name in ('art-direction.css','art-direction.js'):
        if f'"{name}"' not in worker:
            worker=worker.replace('const FILES = [',f'const FILES = [\n  "{name}",',1)
    # Keep the existing worker's notification and network logic intact.
    worker=re.sub(r"(const CACHE = PREFIX \+ ')([^']+)(';)",lambda m:m[1]+(m[2] if m[2].endswith('-art6.0') else m[2]+'-art6.0')+m[3],worker,count=1)
    for path, content in ((index,html),(sw,worker)):
        if path.read_text(encoding='utf-8')!=content:
            path.write_text(content,encoding='utf-8')
    print('V6.0 installed. Existing publishing and notification settings retained.')

if __name__=='__main__':
    try: install(Path.cwd())
    except (ValueError,OSError) as exc:
        print('Installation stopped:',exc,file=sys.stderr);sys.exit(1)
