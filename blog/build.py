#!/usr/bin/env python3
"""Builds the blog from blog/posts into plain HTML. Run: python3 blog/build.py

One folder per article: blog/posts/<slug>/ with
  meta.json  {"date": "2026-12-16", "sources": [["The Star, 15 Dec 2026", "https://..."]]}
  en.md      first line "# Title", second block = one-line summary, then the article
  bm.md      the same in Malay (either language may be missing)
  art.jpg    (or art.png) the illustration, 1200 x 630 (optional; also the share picture)
The last paragraph is the note about the author. Links are written [words](https://...).
The build stops if a draft still holds a [TANYA ...] gap.
"""
import html, json, re, shutil, sys
from datetime import date
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else ROOT
POSTS = Path(sys.argv[sys.argv.index('--posts')+1]) if '--posts' in sys.argv else ROOT/'blog'/'posts'
SITE = 'https://dr.bryankek.my'
DIR = {'en': 'writing', 'bm': 'tulisan'}
HL = {'en': 'en', 'bm': 'ms'}
BMON = 'Januari Februari Mac April Mei Jun Julai Ogos September Oktober November Disember'.split()
EMON = 'January February March April May June July August September October November December'.split()
T = {
 'en': dict(writing='Writing', about='About', hero='A doctor in Melaka, writing about what hurts and what might help.',
   lead='I look after patients at a clinic in Batu Berendam and in their homes. I write about health, our streets, and the people who run things.',
   latest='Latest', empty='The first articles are on their way.', pub='Published elsewhere', aboutp='I am a general practitioner at Klinik Merdeka. Before that I spent six years as a government medical officer. Much of my work now is caring for people at home, some of them near the end of life.',
   disc='I stood for Parti BERSAMA in Kesidang in the 2026 Melaka state election, and I helped to start PANTAU Melaka, a volunteer group that studies public infrastructure. Please read me with that in mind.',
   sources='Sources', share='Share this', copy='Copy link', copied='Link copied', read='min read', old='2026 campaign page', kit='Media kit', skip='Skip to content',
   cv=[('2022 to now','General practitioner','Klinik Merdeka, Batu Berendam'),('2024 to 2025','Private practitioner representative','Malaysian Medical Association, Melaka branch'),('2016 to 2022','Medical officer','Ministry of Health Malaysia'),('2010 to 2015','Doctor of Medicine','Universiti Malaysia Sabah')]),
 'bm': dict(writing='Tulisan', about='Tentang saya', hero='Doktor di Melaka. Saya tulis tentang apa yang sakit, dan apa yang mungkin boleh bantu.',
   lead='Saya rawat pesakit di klinik di Batu Berendam dan di rumah mereka. Saya tulis tentang kesihatan, jalan di depan rumah kita, dan orang yang mentadbir.',
   latest='Terbaru', empty='Tulisan pertama akan menyusul.', pub='Disiarkan di tempat lain', aboutp='Saya doktor am di Klinik Merdeka. Sebelum itu, enam tahun saya pegawai perubatan kerajaan. Sekarang banyak kerja saya menjaga pesakit di rumah, ada yang di penghujung hayat.',
   disc='Saya bertanding untuk Parti BERSAMA di Kesidang dalam PRN Melaka 2026, dan turut mengasaskan PANTAU Melaka, kumpulan sukarela yang mengkaji infrastruktur awam. Bacalah tulisan saya dengan mengambil kira perkara itu.',
   sources='Sumber', share='Kongsi', copy='Salin pautan', copied='Pautan disalin', read='minit bacaan', old='Laman kempen 2026', kit='Kit media', skip='Terus ke kandungan',
   cv=[('2022 hingga kini','Doktor am','Klinik Merdeka, Batu Berendam'),('2024 hingga 2025','Wakil pengamal perubatan swasta','Persatuan Perubatan Malaysia, cawangan Melaka'),('2016 hingga 2022','Pegawai perubatan','Kementerian Kesihatan Malaysia'),('2010 hingga 2015','Doktor Perubatan','Universiti Malaysia Sabah')]),
}
SOCIAL = [('Facebook','https://www.facebook.com/drbryankek/'),('Instagram','https://www.instagram.com/drbryankek/'),('Threads','https://www.threads.com/@drbryankek'),('TikTok','https://www.tiktok.com/@drbryankek'),('X','https://x.com/drbryankek'),('Email','mailto:drbryankek@gmail.com')]
e = html.escape
def day(d, l): d = date.fromisoformat(d); return f"{d.day} {(BMON if l=='bm' else EMON)[d.month-1]} {d.year}"
def inline(t):
    out, pos = [], 0
    for m in re.finditer(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', t):
        out += [e(t[pos:m.start()], False), f'<a href="{e(m[2])}" target="_blank" rel="noopener">{e(m[1], False)}</a>']; pos = m.end()
    return ''.join(out) + e(t[pos:], False)
def load():
    posts = []
    for d in sorted(POSTS.iterdir()) if POSTS.exists() else []:
        if not (d/'meta.json').exists(): continue
        p = {'slug': d.name, **json.loads((d/'meta.json').read_text())}
        if not re.fullmatch(r'[a-z0-9-]+', d.name): sys.exit(f'Bad folder name: {d.name}')
        p['art'] = next((f'/art/{d.name}.{x}' for x in ('jpg', 'png') if (d/f'art.{x}').exists()), '')
        for l in DIR:
            f = d/f'{l}.md'
            if not f.exists(): continue
            t = f.read_text().strip()
            if re.search(r'\[TANYA', t): sys.exit(f'STOP: {f} still has a [TANYA ...] gap. Fill it before publishing.')
            b = [x.strip() for x in re.split(r'\n\s*\n', t)]
            p[l] = dict(title=b[0].lstrip('# ').strip(), sum=b[1], body=b[2:-1], bio=b[-1], mins=max(1, round(len(t.split())/200)))
        posts.append(p)
    return sorted(posts, key=lambda p: (p['date'], p['slug']), reverse=True)
def page(l, title, desc, path, body, kind='website', alt=None, extra='', img=''):
    t = T[l]
    alts = ''.join(f'<link rel="alternate" hreflang="{HL[k]}" href="{SITE}{v}">' for k, v in (alt or {}).items())
    return f'''<!DOCTYPE html>
<html lang="{HL[l]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">{alts}
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Dr Bryan Kek">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{img or '/assets/blog-og.png'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#e8f6fd">
<link rel="icon" href="/assets/favicon.ico">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="Dr Bryan Kek" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@800;900&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/blog/site.css">{extra}
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
{body}
</body>
</html>
'''
def nav(l, tabs):
    home = '/' if l == 'en' else '/bm/'
    return f'''<div class="nav-hold"><nav class="nav"><a class="name" href="{home}"><span>Dr Bryan</span> Kek<i></i></a>
<a class="l" href="{home}#writing">{T[l]['writing']}</a><a class="l" href="{home}#about">{T[l]['about']}</a>
<div class="tabs">{tabs}</div></nav></div>'''
def tabs(l, urls):
    n = {'en': 'English', 'bm': 'Melayu'}
    return ''.join(f'<a href="{urls[k]}" lang="{HL[k]}"{" aria-current=page" if k==l else ""}>{n[k]}</a>' for k in urls)
def foot(l):
    t = T[l]
    return f'''<footer><div class="wrap"><a href="https://jumpadoc.my">JumpaDoc</a><a href="/mediakit/">{t['kit']}</a><a href="{'/en/' if l=='en' else '/ms/'}">{t['old']}</a><a href="/feed.xml">RSS</a>
<p>© {date.today().year} Dr Bryan Kek</p></div></footer>'''
def home(l, posts, pub):
    t = T[l]; mine = [p for p in posts if l in p]
    li = ''.join(f'''<li><a class="item" href="/{DIR[l]}/{p['slug']}/"><time datetime="{p['date']}">{day(p['date'],l)}</time><div class="{'has-art' if p['art'] else ''}"><div><h3>{e(p[l]['title'])}</h3><p>{e(p[l]['sum'])}</p></div>{f'<img src="{p["art"]}" width="1200" height="630" alt="" loading="lazy">' if p['art'] else ''}</div></a></li>''' for p in mine)
    pl = ''.join(f'''<li><a class="item small" href="{e(x['url'])}" target="_blank" rel="noopener"><span class="from">{e(x['outlet'])}<br>{day(x['date'],l)}</span><h3 lang="en">{e(x['title'])}</h3></a></li>''' for x in pub)
    cv = ''.join(f'<li><span>{a}</span><div><b>{b}</b><span>{c}</span></div></li>' for a, b, c in t['cv'])
    so = ''.join(f'<a class="btn" href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SOCIAL)
    body = f'''{nav(l, tabs(l, {'en':'/','bm':'/bm/'}))}
<main id="main">
<header class="hero"><div class="wrap"><div><h1>{t['hero']}</h1><p class="lead">{t['lead']}</p></div><img class="face" src="/assets/blog-portrait.webp" width="640" height="640" alt="Dr Bryan Kek"></div></header>
<section id="writing"><div class="wrap"><h2 class="h2">{t['latest']}</h2>{f'<ul class="list">{li}</ul>' if li else f'<p class="empty">{t["empty"]}</p>'}</div></section>
<section id="published" style="padding-top:0"><div class="wrap"><h2 class="h2">{t['pub']}</h2><ul class="list">{pl}</ul></div></section>
<section id="about" class="about on"><div class="wrap"><div><h2 class="h2">{t['about']}</h2><p>{t['aboutp']}</p><p>{t['disc']}</p><div class="links">{so}</div></div><ul class="cv">{cv}</ul></div></section>
</main>{foot(l)}'''
    return page(l, 'Dr Bryan Kek', t['lead'], '/' if l == 'en' else '/bm/', body, alt={'en': '/', 'bm': '/bm/'})
def article(p, l):
    t, a = T[l], p[l]; path = f"/{DIR[l]}/{p['slug']}/"; url = SITE + path
    urls = {k: f"/{DIR[k]}/{p['slug']}/" for k in DIR if k in p}
    ps = ''.join(f'<h2>{e(x[3:])}</h2>' if x.startswith('## ') else f'<p>{inline(x)}</p>' for x in a['body'])
    src = ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in p.get('sources', []))
    from urllib.parse import quote
    ld = json.dumps({'@context':'https://schema.org','@type':'Article','headline':a['title'],'datePublished':p['date'],'inLanguage':HL[l],'author':{'@type':'Person','name':'Dr Bryan Kek','url':SITE},'mainEntityOfPage':url}, ensure_ascii=False).replace('<','\\u003c')
    body = f'''{nav(l, tabs(l, urls if len(urls)>1 else {'en':'/','bm':'/bm/'}))}
<main id="main"><article>
<header class="post-head"><div class="col"><h1>{e(a['title'])}</h1><div class="by"><img src="/assets/blog-portrait.webp" width="44" height="44" alt=""><div><b>Dr Bryan Kek</b><time datetime="{p['date']}">{day(p['date'],l)}</time>, {a['mins']} {t['read']}</div></div></div></header>
{f'<div class="col"><img class="art" src="{p["art"]}" width="1200" height="630" alt=""></div>' if p['art'] else ''}<div class="col body">{ps}<p class="bio">{inline(a['bio'])}</p></div>
<div class="col">{f'<div class="src"><h2>{t["sources"]}</h2><ul>{src}</ul></div>' if src else ''}
<div class="share"><strong>{t['share']}</strong><a class="btn y" href="https://wa.me/?text={quote(a['title']+' '+url)}" target="_blank" rel="noopener">WhatsApp</a><a class="btn" href="https://www.facebook.com/sharer/sharer.php?u={quote(url, safe='')}" target="_blank" rel="noopener">Facebook</a><button class="btn" type="button" id="copy">{t['copy']}</button></div></div>
</article></main>{foot(l)}
<script>document.getElementById('copy').onclick=async function(){{try{{await navigator.clipboard.writeText({json.dumps(url)});this.textContent={json.dumps(t['copied'])}}}catch(x){{prompt('',{json.dumps(url)})}}}}</script>'''
    return page(l, f"{a['title']} | Dr Bryan Kek", a['sum'], path, body, 'article', urls, f'\n<script type="application/ld+json">{ld}</script>', p['art'])
def put(path, text):
    f = OUT/path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
posts = load(); pub = json.loads((ROOT/'blog'/'published.json').read_text())
for d in (*DIR.values(), 'art'): shutil.rmtree(OUT/d, ignore_errors=True)
for p in posts:
    if p['art']: (OUT/'art').mkdir(parents=True, exist_ok=True); shutil.copy(POSTS/p['slug']/('art.'+p['art'][-3:]), OUT/p['art'][1:])
put('index.html', home('en', posts, pub)); put('bm/index.html', home('bm', posts, pub))
urls = ['/', '/bm/']; items = ''
for p in posts:
    for l in DIR:
        if l not in p: continue
        put(f"{DIR[l]}/{p['slug']}/index.html", article(p, l)); u = f"/{DIR[l]}/{p['slug']}/"; urls.append(u)
        d = date.fromisoformat(p['date']); rfc = f"{'Mon Tue Wed Thu Fri Sat Sun'.split()[d.weekday()]}, {d.day:02d} {EMON[d.month-1][:3]} {d.year} 00:00:00 +0800"
        items += f"<item><title>{e(p[l]['title'])}</title><link>{SITE}{u}</link><guid>{SITE}{u}</guid><pubDate>{rfc}</pubDate><description>{e(p[l]['sum'])}</description></item>"
put('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Dr Bryan Kek</title><link>{SITE}/</link><description>{e(T["en"]["lead"])}</description>{items}</channel></rss>\n')
put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>\n')
print(f'Built {len(posts)} article(s), {len(urls)} page(s)')
