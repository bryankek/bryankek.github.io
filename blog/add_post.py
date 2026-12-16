#!/usr/bin/env python3
"""Adds one finished article (JSON) to a posts folder.
Usage: add_post.py article.json slug POSTS_DIR TEXT_ID [picture.jpg]
TEXT_ID is the fingerprint of the final text. If the text has changed since, this stops.
share_en and share_bm are the short captions that the share buttons carry, each on its own language page. They count in the fingerprint when they are there."""
import base64, hashlib, io, json, re, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
PARTS = ['title_en', 'summary_en', 'en', 'title_bm', 'summary_bm', 'bm', 'sources', 'links_en', 'links_bm', 'art']
d = json.load(open(sys.argv[1])); d = d.get('data', d); slug = sys.argv[2]; out = Path(sys.argv[3])/slug
text_id = hashlib.sha256('\n==\n'.join(str(d.get(k) or '') for k in PARTS + [k for k in ('share_en', 'share_bm') if d.get(k)]).encode()).hexdigest()
if text_id != sys.argv[4]: sys.exit('STOP: the text has changed since it was signed off')
for k in PARTS[:6]:
    if not d.get(k): sys.exit(f'STOP: {k} is empty')
def rows(t): return [l.rsplit('|', 1) for l in t.split('\n') if '|' in l]
used = {u for l in ('en', 'bm') for _, u in rows(d.get('links_'+l, ''))}
src = [r for r in rows(d.get('sources', '')) if r[1] in used and 'for checking only' not in r[0]]
ok = {u for _, u in src}
out.mkdir(parents=True, exist_ok=True)
for l in ('en', 'bm'):
    t = d[l]
    if '[TANYA' in t: sys.exit('STOP: the text still has a [TANYA ...] gap')
    marks = []
    for w, u in rows(d.get('links_'+l, '')):
        if u not in ok: continue
        if w not in t: sys.exit(f'STOP: {l}: link words not found: {w}')
        t = t.replace(w, f'\0{len(marks)}\0', 1); marks.append(f'[{w}]({u})')
    t = re.sub('\0(\\d+)\0', lambda m: marks[int(m[1])], t)
    (out/f'{l}.md').write_text(f"# {d['title_'+l]}\n\n{d['summary_'+l]}\n\n{t.strip()}\n")
# A new article is dated the day it goes up. A new version of an old one keeps its date and its place.
now = datetime.now(timezone(timedelta(hours=8))); m = out/'meta.json'
if not m.exists(): m.write_text(json.dumps({'date': f'{now:%Y-%m-%d}', 'at': f'{now:%Y-%m-%dT%H:%M}'}, indent=1)+'\n')
else: old = json.loads(m.read_text()); m.write_text(json.dumps({**old, 'updated': f'{now:%Y-%m-%dT%H:%M}'}, ensure_ascii=False, indent=1)+'\n')
for k, n in (('share_en', 'share'), ('share_bm', 'share_bm')):
    if d.get(k): m.write_text(json.dumps({**json.loads(m.read_text()), n: d[k].strip()}, ensure_ascii=False, indent=1)+'\n')
if len(sys.argv) > 5:
    from PIL import Image
    Image.open(sys.argv[5]).convert('RGB').resize((1200, 630), Image.LANCZOS).save(out/'art.jpg', quality=88)
elif d.get('art', '').startswith('data:image/png;base64,'):
    from PIL import Image
    Image.open(io.BytesIO(base64.b64decode(d['art'].split(',', 1)[1]))).convert('RGB').resize((1200, 630), Image.NEAREST).quantize(64).save(out/'art.png')
elif d.get('art'): sys.exit('STOP: save the picture first and pass it as the fifth argument')
print('Wrote', out)
