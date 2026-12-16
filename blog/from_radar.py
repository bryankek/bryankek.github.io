#!/usr/bin/env python3
"""Turns one approved Op-ed radar draft (JSON) into a post folder.
Usage: from_radar.py draft.json slug POSTS_DIR "English summary" "Ringkasan Melayu" [picture.jpg]
Sources marked "(for checking only)" are never published."""
import base64, io, json, re, sys
from pathlib import Path
d = json.load(open(sys.argv[1])); d = d.get('data', d); out = Path(sys.argv[3])/sys.argv[2]
def rows(t): return [l.rsplit('|', 1) for l in t.split('\n') if '|' in l]
src = [r for r in rows(d.get('sources', '')) if 'for checking only' not in r[0]]
ok = {u for _, u in src}
out.mkdir(parents=True, exist_ok=True)
for l, s in (('en', sys.argv[4]), ('bm', sys.argv[5])):
    t = d[l]
    if '[TANYA' in t: sys.exit('Draft still has a [TANYA ...] gap')
    marks = []
    for w, u in rows(d.get('links_'+l, '')):
        if u not in ok: continue
        if w not in t: sys.exit(f'{l}: link words not found: {w}')
        t = t.replace(w, f'\0{len(marks)}\0', 1); marks.append(f'[{w}]({u})')
    t = re.sub('\0(\\d+)\0', lambda m: marks[int(m[1])], t)
    (out/f'{l}.md').write_text(f"# {d['title_'+l]}\n\n{s}\n\n{t.strip()}\n")
(out/'meta.json').write_text(json.dumps({'date': d['written'], 'sources': src}, ensure_ascii=False, indent=1)+'\n')
if len(sys.argv) > 6:
    from PIL import Image
    Image.open(sys.argv[6]).convert('RGB').resize((1200, 630), Image.LANCZOS).save(out/'art.jpg', quality=88)
elif d.get('art', '').startswith('data:image/png;base64,'):
    from PIL import Image
    Image.open(io.BytesIO(base64.b64decode(d['art'].split(',', 1)[1]))).convert('RGB').resize((1200, 630), Image.NEAREST).quantize(64).save(out/'art.png')
print('Wrote', out)
