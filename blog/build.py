#!/usr/bin/env python3
"""Builds the blog from blog/posts into plain HTML. Run: python3 blog/build.py

One folder per article: blog/posts/<slug>/ with
  meta.json  {"date": "2026-12-16", "at": "2026-12-16T13:28", "share": "...", "share_bm": "..."}  (at = when it went up; the newest is first)
             share and share_bm are the short captions for WhatsApp and Facebook. Each page uses the one in its own language
  en.md      first line "# Title", second block = one-line summary, then the article
  bm.md      the same in Malay (either language may be missing)
  art.jpg    (or art.png) the illustration, 1200 x 630 (optional; also the share picture)
Every page also gets its own share picture with the title on it, drawn by cards.py into art/.
Links are written [words](https://...).
The build stops if a text still holds a [TANYA ...] gap.
"""
import hashlib, html, json, re, shutil, sys
from datetime import date, datetime
from pathlib import Path
from cards import card
ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else ROOT
POSTS = Path(sys.argv[sys.argv.index('--posts')+1]) if '--posts' in sys.argv else ROOT/'blog'/'posts'
SITE = 'https://dr.bryankek.my'
DIR = {'en': 'writing', 'bm': 'tulisan'}
HL = {'en': 'en', 'bm': 'ms'}
HOME = {'en': '/', 'bm': '/bm/'}; ABOUT = {'en': '/about/', 'bm': '/bm/tentang/'}
BMON = 'Januari Februari Mac April Mei Jun Julai Ogos September Oktober November Disember'.split()
EMON = 'January February March April May June July August September October November December'.split()
T = {
 'en': dict(writing='Writing', about='About', hero='A doctor in Melaka, writing about what hurts and what might help.',
   site='Dr Bryan Kek | Doctor in Melaka, writing on health and public life', archive='All writing', archived='Every article by Dr Bryan Kek, a general practitioner in Melaka, newest first.', pic='Illustration for', lead='I look after patients at a clinic in Batu Berendam and in their homes. I write about health, our streets, and the people who run things.',
   latest='Latest', empty='The first articles are on their way.', pub='Published elsewhere', bio=['I grew up in Melaka, went to Malacca High School, and studied medicine at Universiti Malaysia Sabah.',
     'I spent six years as a government medical officer, four of them in the emergency department at Hospital Tampin, through the COVID-19 years.',
     'Today I am a general practitioner at Klinik Merdeka in Batu Berendam. I also see patients at home, some of them near the end of life. Often what a family needs most is somebody who will come, explain, and stay.',
     'Outside the clinic, I write, build software and make custom guitars. I also walk around looking at drains and junctions with friends who care about the same things.'],
   cta='WhatsApp me', cta2='About me', open='Read it on its own page', end='That is everything so far. Thank you for reading.', next='Read next', all='All writing', projects='What I am building', contact='Contact', contactp='For a house call, a question about something I wrote, or a problem on your street. If I am slow to reply, I am probably with a patient.', emg='In an emergency, call 999.', call='Call', email='Email', follow='Follow',
   work=[('PANTAU Melaka','https://pantaumelaka.org','Volunteers who check drains, roads, utilities and traffic on site, write to the agency in charge, and publish the reply. I am one of four founders. It is a working group within Parti BERSAMA.'),
    ('BERSAMA Wiki','https://wiki.bersama.space/en','A free encyclopedia on Parti BERSAMA Malaysia, its people and its policies, so you can check for yourself. I keep it as a volunteer. It is not the official party site.'),
    ('SiviDesk','https://sividesk.com','Software for civic groups. It takes in a complaint, helps write the letter, tracks the reply and puts the result on a public page. PANTAU already runs on it. I am still building it.')],
   disc='I stood for Parti BERSAMA in Kesidang in the 2026 Melaka state election. I also helped to start PANTAU Melaka, a volunteer group that studies public infrastructure. Please keep both in mind when you read me.',
   share='Share this', fbnote='The Facebook button also copies a short caption. Paste it into your post.', fbdone='Caption copied. Paste it into your Facebook post.', copy='Copy link', copied='Link copied', read='min read', old='2026 campaign page', kit='Media kit', skip='Skip to content',
   cv=[('2022 to now','General practitioner','Klinik Merdeka, Batu Berendam'),('2024 to 2025','Private practitioner representative','Malaysian Medical Association, Melaka branch'),('2016 to 2022','Medical officer','Ministry of Health Malaysia'),('2010 to 2015','Doctor of Medicine','Universiti Malaysia Sabah')]),
 'bm': dict(writing='Tulisan', about='Tentang saya', hero='Doktor di Melaka. Saya tulis tentang apa yang sakit, dan apa yang mungkin boleh bantu.',
   site='Dr Bryan Kek | Doktor di Melaka, menulis tentang kesihatan dan masyarakat', archive='Semua tulisan', archived='Semua tulisan Dr Bryan Kek, doktor am di Melaka, yang terbaru dahulu.', pic='Ilustrasi untuk', lead='Saya rawat pesakit di klinik di Batu Berendam dan di rumah mereka. Saya tulis tentang kesihatan, jalan di depan rumah kita, dan orang yang mentadbir.',
   latest='Terbaru', empty='Tulisan pertama akan menyusul.', pub='Disiarkan di tempat lain', bio=['Saya membesar di Melaka, bersekolah di Malacca High School, dan belajar perubatan di Universiti Malaysia Sabah.',
     'Enam tahun saya jadi pegawai perubatan kerajaan, empat tahun daripadanya di jabatan kecemasan Hospital Tampin, sepanjang musim COVID-19.',
     'Sekarang saya doktor am di Klinik Merdeka, Batu Berendam. Saya juga rawat pesakit di rumah, ada yang di penghujung hayat. Selalunya, yang paling keluarga perlukan ialah seseorang yang sudi datang, terangkan, dan tak tinggalkan mereka.',
     'Di luar klinik, saya menulis, membina perisian dan membuat gitar tempahan khas. Saya juga berjalan tengok longkang dan simpang jalan bersama kawan-kawan yang ambil berat tentang perkara yang sama.'],
   cta='WhatsApp saya', cta2='Tentang saya', open='Baca di halaman sendiri', end='Itu saja setakat ini. Terima kasih sudi baca.', next='Baca seterusnya', all='Semua tulisan', projects='Apa yang saya bina', contact='Hubungi saya', contactp='Untuk lawatan ke rumah, soalan tentang tulisan saya, atau masalah di jalan anda. Kalau saya lambat balas, mungkin saya sedang bersama pesakit.', emg='Kalau kecemasan, hubungi 999.', call='Telefon', email='E-mel', follow='Ikuti saya',
   work=[('PANTAU Melaka','https://pantaumelaka.org','Sukarelawan yang periksa longkang, jalan, utiliti dan trafik di lapangan, tulis surat kepada agensi yang bertanggungjawab, dan siarkan jawapannya. Saya salah seorang daripada empat pengasas. Ia kumpulan kerja dalam Parti BERSAMA.'),
    ('BERSAMA Wiki','https://wiki.bersama.space','Ensiklopedia percuma tentang Parti BERSAMA Malaysia, orangnya dan dasarnya, supaya anda boleh semak sendiri. Saya jaga secara sukarela. Ini bukan laman rasmi parti.'),
    ('SiviDesk','https://sividesk.com','Perisian untuk kumpulan sivik. Ia terima aduan, bantu tulis surat, jejak jawapan dan paparkan hasilnya kepada umum. PANTAU sudah menggunakannya. Saya masih membinanya.')],
   disc='Saya bertanding untuk Parti BERSAMA di Kesidang dalam PRN Melaka 2026. Saya juga turut mengasaskan PANTAU Melaka, kumpulan sukarela yang mengkaji infrastruktur awam. Ambil kira kedua-duanya bila baca tulisan saya.',
   share='Kongsi', fbnote='Butang Facebook juga salin kapsyen pendek. Tampal dalam post anda.', fbdone='Kapsyen sudah disalin. Tampal dalam post Facebook anda.', copy='Salin pautan', copied='Pautan disalin', read='minit bacaan', old='Laman kempen 2026', kit='Kit media', skip='Terus ke kandungan',
   cv=[('2022 hingga kini','Doktor am','Klinik Merdeka, Batu Berendam'),('2024 hingga 2025','Wakil pengamal perubatan swasta','Persatuan Perubatan Malaysia, cawangan Melaka'),('2016 hingga 2022','Pegawai perubatan','Kementerian Kesihatan Malaysia'),('2010 hingga 2015','Doktor Perubatan','Universiti Malaysia Sabah')]),
}
SOCIAL = [('Facebook','https://www.facebook.com/drbryankek/'),('Instagram','https://www.instagram.com/drbryankek/'),('Threads','https://www.threads.com/@drbryankek'),('TikTok','https://www.tiktok.com/@drbryankek'),('X','https://x.com/drbryankek')]
LOGO = {'PANTAU Melaka': '/assets/logo-pantau.png', 'BERSAMA Wiki': '/assets/logo-bersama-wiki.png', 'SiviDesk': '/assets/logo-sividesk.svg'}
PHONE, MAIL = '016-880 4697', 'dr.bryankek@gmail.com'; WA, TEL = 'https://wa.me/60168804697', 'tel:+60168804697'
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
            p[l] = dict(title=b[0].lstrip('# ').strip(), sum=b[1], body=b[2:], mins=max(1, round(len(t.split())/200)))
        posts.append(p)
    return sorted(posts, key=lambda p: (p.get('at') or p['date'], p['slug']), reverse=True)
def page(l, title, desc, path, body, kind='website', alt=None, extra='', img=''):
    t = T[l]
    alts = ''.join(f'<link rel="alternate" hreflang="{HL[k]}" href="{SITE}{v}">' for k, v in (alt or {}).items())
    if alt and 'en' in alt: alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{alt["en"]}">'
    return f'''<!DOCTYPE html>
<html lang="{HL[l]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{SITE}{path}">{alts}
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Dr Bryan Kek">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta property="og:locale" content="{'en_MY' if l=='en' else 'ms_MY'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#e8f6fd">
<link rel="icon" href="/assets/blog-icon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/blog-icon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/assets/blog-icon-180.png">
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
<a class="l" href="{home}#writing">{T[l]['writing']}</a><a class="l" href="{home}#projects">{T[l]['projects']}</a><a class="l" href="{home}#about">{T[l]['about']}</a><a class="l" href="{home}#contact">{T[l]['contact']}</a>
<div class="tabs">{tabs}</div></nav></div>'''
def tabs(l, urls):
    n = {'en': 'English', 'bm': 'Melayu'}
    return ''.join(f'<a href="{urls[k]}" lang="{HL[k]}"{" aria-current=page" if k==l else ""}>{n[k]}</a>' for k in urls)
def foot(l):
    t = T[l]
    return f'''<footer><div class="wrap"><a href="{WA}">WhatsApp {PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a><a href="{HOME[l]}#about">{t['about']}</a><a href="/mediakit/">{t['kit']}</a><a href="{'/en/' if l=='en' else '/ms/'}">{t['old']}</a><a href="/feed.xml">RSS</a>
<p>© {date.today().year} Dr Bryan Kek</p></div></footer>'''
def share(name, title, art=None):
    """Draws the share picture and returns its address. The code at the end changes with the picture, so apps fetch the new one."""
    f = OUT/'art'/f'share-{name}.jpg'; card(title, f, art)
    key = hashlib.sha256(title.encode() + (Path(art).read_bytes() if art else b'') + (ROOT/'blog'/'cards.py').read_bytes()).hexdigest()[:8]
    return f'/art/share-{name}.jpg?v={key}'
ME = SITE+'/#person'
WEBSITE = {'@type': 'WebSite', '@id': SITE+'/#website', 'url': SITE+'/', 'name': 'Dr Bryan Kek', 'inLanguage': ['en', 'ms'], 'publisher': {'@id': ME}}
def graph(*things): return '\n<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@graph': things}, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
def when(p): return (p['at'] if p.get('at') else p['date']+'T08:00')+':00+08:00'
def person(l):
    """Only facts that the page itself shows."""
    return {'@type': 'Person', '@id': ME, 'name': 'Dr Bryan Kek', 'alternateName': ['Bryan Kek', 'Bryan Kek Kit Hun', '郭杰汉医生'], 'honorificPrefix': 'Dr', 'url': SITE+'/', 'image': SITE+'/assets/blog-portrait.webp', 'description': T[l]['lead'],
        'jobTitle': T[l]['cv'][0][1], 'worksFor': {'@type': 'MedicalClinic', 'name': 'Klinik Merdeka', 'address': {'@type': 'PostalAddress', 'addressLocality': 'Batu Berendam', 'addressRegion': 'Melaka', 'addressCountry': 'MY'}},
        'alumniOf': [{'@type': 'CollegeOrUniversity', 'name': 'Universiti Malaysia Sabah'}, {'@type': 'HighSchool', 'name': 'Malacca High School'}],
        'knowsLanguage': ['en', 'ms'], 'knowsAbout': ['General practice', 'Palliative care', 'Home visits', 'Malaysian health care', 'Public infrastructure in Melaka'],
        'email': 'mailto:'+MAIL, 'telephone': '+60168804697', 'sameAs': [u for _, u in SOCIAL]}
def alt_text(p, l): return p.get('alt_'+l) or f"{T[l]['pic']} “{p[l]['title']}”"
def paras(a): return ''.join(f'<h2>{e(x[3:])}</h2>' if x.startswith('## ') else f'<p>{inline(x)}</p>' for x in a['body'])
def sharebar(l, title, url, text):
    """WhatsApp takes the whole message. Facebook only accepts a link, so its button copies the caption for pasting."""
    from urllib.parse import quote
    t = T[l]; msg = f"*{title}*\n\n{text}\n\n{url}"
    return f"""<div class="share"><strong>{t['share']}</strong><a class="btn y" href="https://wa.me/?text={quote(msg, safe='')}" target="_blank" rel="noopener">WhatsApp</a><a class="btn fb" href="https://www.facebook.com/sharer/sharer.php?u={quote(url, safe='')}" target="_blank" rel="noopener" data-text="{e(text)}" data-done="{t['fbdone']}">Facebook</a><button class="btn copy" type="button" data-url="{url}" data-done="{t['copied']}">{t['copy']}</button><p class="share-note" role="status">{t['fbnote']}</p></div>"""
def caption(p, l): return p.get({'en': 'share', 'bm': 'share_bm'}[l]) or p[l]['sum']
COPY = """document.addEventListener('click',async function(v){var f=v.target.closest('.fb');if(f){var a=document.createElement('textarea');a.value=f.dataset.text;a.setAttribute('readonly','');a.style.cssText='position:fixed;top:0;left:0;opacity:0;font-size:16px';document.body.append(a);a.select();a.setSelectionRange(0,a.value.length);var ok=false;try{ok=document.execCommand('copy')}catch(x){}a.remove();if(ok)f.parentNode.querySelector('.share-note').textContent=f.dataset.done;return}var b=v.target.closest('.copy');if(!b)return;try{await navigator.clipboard.writeText(b.dataset.url);b.textContent=b.dataset.done}catch(x){prompt('',b.dataset.url)}});"""
# The home page is a feed. A menu link jumps straight to its section, so the articles in between stay closed.
# When an article above the reader opens, the page moves by the same height, so the reader's place is kept.
# The newest article is open in the page itself. Each older one is a short card
# that opens in full just before the reader reaches it. Without scripts the cards are ordinary links.
FEED = """(function(){var wait=[].slice.call(document.querySelectorAll('.entry[data-src]'));if(!window.IntersectionObserver||!window.fetch)return;
function open(el){var src=el.dataset.src;if(!src)return;el.removeAttribute('data-src');see.unobserve(el);fetch(src).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){var d=new DOMParser().parseFromString(t,'text/html');var b=d.querySelector('.body'),s=d.querySelector('.share');if(!b)throw 0;var above=el.getBoundingClientRect().bottom<=90,h=el.offsetHeight;el.querySelector('.teaser').replaceWith(document.importNode(b,true));if(s)el.append(document.importNode(s,true));el.classList.add('open');if(above)scrollBy({top:el.offsetHeight-h,behavior:'instant'})}).catch(function(){})}
var see=new IntersectionObserver(function(list){list.forEach(function(x){if(x.isIntersecting)open(x.target)})},{rootMargin:'1200px 0px'});wait.forEach(function(el){see.observe(el)});
})();
document.addEventListener('click',function(v){var a=v.target.closest('a[href*="#"]');if(!a||a.pathname!==location.pathname||v.ctrlKey||v.metaKey||v.shiftKey)return;var t=document.getElementById(a.hash.slice(1));if(!t)return;v.preventDefault();history.pushState(null,'',a.hash);t.scrollIntoView({behavior:'instant'})});
if(location.hash.length>1){var go=document.getElementById(location.hash.slice(1)),moved=false;['wheel','touchstart','keydown'].forEach(function(k){addEventListener(k,function(){moved=true},{once:true,passive:true})});var set=function(){if(go&&!moved)go.scrollIntoView({behavior:'instant'})};set();addEventListener('load',set);if(document.fonts)document.fonts.ready.then(set)}"""
def entry(p, l, first):
    t, a = T[l], p[l]; path = f"/{DIR[l]}/{p['slug']}/"
    pic = f'<a href="{path}" tabindex="-1"><img class="art" src="{p["art"]}" width="1200" height="630" alt="{e(alt_text(p, l))}"{" fetchpriority=high" if first else " loading=lazy"}></a>' if p['art'] else ''
    head = f"""<header><h2><a href="{path}">{e(a['title'])}</a></h2><p class="when"><time datetime="{p['date']}">{day(p['date'],l)}</time>, {a['mins']} {t['read']}</p></header>{pic}"""
    if first: return f'<article class="entry open">{head}<div class="body">{paras(a)}</div>{sharebar(l, a["title"], SITE+path, caption(p, l))}</article>'
    return f'<article class="entry" data-src="{path}">{head}<div class="teaser"><p>{e(a["sum"])}</p><a class="btn" href="{path}">{t["open"]}</a></div></article>'
def home(l, posts, pub):
    t = T[l]; mine = [p for p in posts if l in p]
    feed = ''.join(entry(p, l, i == 0) for i, p in enumerate(mine))
    pl = ''.join(f"""<li><a class="item small" href="{e(x['url'])}" target="_blank" rel="noopener"><span class="from">{e(x['outlet'])}<br>{day(x['date'],l)}</span><h3 lang="en">{e(x['title'])}</h3></a></li>""" for x in pub)
    body = f"""{nav(l, tabs(l, HOME))}
<main id="main">
<header class="hero"><div class="wrap"><div><h1>{t['hero']}</h1><p class="lead">{t['lead']}</p><div class="links"><a class="btn y" href="{WA}" target="_blank" rel="noopener">{t['cta']}</a><a class="btn" href="#about">{t['cta2']}</a></div></div><img class="face" src="/assets/blog-portrait.webp" width="640" height="640" alt="Dr Bryan Kek"></div></header>
<section id="writing" class="feed" aria-label="{t['writing']}"><div class="col">{feed or f'<p class="empty">{t["empty"]}</p>'}{f'<p class="end">{t["end"]}</p>' if len(mine) > 1 else ''}</div></section>
<section id="published" style="padding-top:0"><div class="wrap"><h2 class="h2">{t['pub']}</h2><ul class="list">{pl}</ul></div></section>
{sections(l)}
</main>{foot(l)}
<script>{COPY}
{FEED}</script>"""
    blog = {'@type': 'Blog', '@id': SITE+HOME[l]+'#blog', 'url': SITE+HOME[l], 'name': t['site'], 'description': t['lead'], 'inLanguage': HL[l], 'author': {'@id': ME}, 'isPartOf': {'@id': SITE+'/#website'},
        'blogPost': [{'@type': 'BlogPosting', '@id': SITE+f"/{DIR[l]}/{p['slug']}/#article", 'headline': p[l]['title'], 'url': SITE+f"/{DIR[l]}/{p['slug']}/", 'datePublished': when(p), 'author': {'@id': ME}} for p in mine[:20]]}
    prof = {'@type': 'ProfilePage', '@id': SITE+HOME[l]+'#page', 'url': SITE+HOME[l], 'name': t['site'], 'inLanguage': HL[l], 'mainEntity': {'@id': ME}}
    return page(l, t['site'], t['lead'], HOME[l], body, alt=HOME, img=share(f'home-{l}', t['hero']), extra=graph(WEBSITE, person(l), prof, blog))
def sections(l):
    t = T[l]
    cv = ''.join(f'<li><span>{a}</span><div><b>{b}</b><span>{c}</span></div></li>' for a, b, c in t['cv'])
    wk = ''.join(f"""<li><a class="item work" href="{u}" target="_blank" rel="noopener"><img src="{LOGO[n]}" width="72" height="72" alt=""><div><h3>{n}</h3><span class="from">{re.sub("https://|/en$", "", u)}</span><p>{x}</p></div></a></li>""" for n, u, x in t['work'])
    bio = ''.join(f'<p>{x}</p>' for x in t['bio'])
    so = ''.join(f'<a class="btn" href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in SOCIAL)
    return f"""<section id="projects" style="padding-top:0"><div class="wrap"><h2 class="h2">{t['projects']}</h2><ul class="list">{wk}</ul></div></section>
<section id="about" class="about on"><div class="wrap"><div><h2 class="h2">{t['about']}</h2>{bio}<p>{t['disc']}</p></div><ul class="cv">{cv}</ul></div></section>
<section id="contact"><div class="wrap"><h2 class="h2">{t['contact']}</h2><p class="lead">{t['contactp']} <b>{t['emg']}</b></p>
<ul class="reach"><li><span>WhatsApp</span><a href="{WA}" target="_blank" rel="noopener">{PHONE}</a></li><li><span>{t['call']}</span><a href="{TEL}">{PHONE}</a></li><li><span>{t['email']}</span><a href="mailto:{MAIL}">{MAIL}</a></li></ul>
<h3 class="follow">{t['follow']}</h3><div class="links">{so}</div></div></section>"""
def moved(l):
    to = HOME[l]
    return f"""<!DOCTYPE html><html lang="{HL[l]}"><meta charset="utf-8"><title>Dr Bryan Kek</title><link rel="canonical" href="{SITE}{to}"><meta http-equiv="refresh" content="0;url={to}#about"><script>location.replace('{to}'+(location.hash||'#about'))</script><a href="{to}#about">{T[l]['about']}</a></html>
"""
def archive(l, posts):
    t = T[l]; mine = [p for p in posts if l in p]; path = f'/{DIR[l]}/'
    li = ''.join(f"""<li><a class="item" href="{path}{p['slug']}/"><time datetime="{p['date']}">{day(p['date'],l)}</time><div><h2>{e(p[l]['title'])}</h2><p>{e(p[l]['sum'])}</p></div></a></li>""" for p in mine)
    body = f"""{nav(l, tabs(l, {k: f'/{DIR[k]}/' for k in DIR}))}
<main id="main"><header class="post-head"><div class="wrap"><h1>{t['archive']}</h1><p class="lead">{t['archived']}</p></div></header>
<section><div class="wrap"><ul class="list" style="margin-top:0">{li}</ul></div></section></main>{foot(l)}"""
    items = {'@type': 'CollectionPage', 'url': SITE+path, 'name': t['archive'], 'inLanguage': HL[l], 'isPartOf': {'@id': SITE+'/#website'}, 'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': n+1, 'url': SITE+path+p['slug']+'/', 'name': p[l]['title']} for n, p in enumerate(mine)]}}
    return page(l, f"{t['archive']} | Dr Bryan Kek", t['archived'], path, body, alt={k: f'/{DIR[k]}/' for k in DIR}, img=share(f'home-{l}', t['hero']), extra=graph(WEBSITE, person(l), items))
def plain(l, posts):
    """Every article as plain text, for tools that read text rather than pages."""
    t = T[l]; out = [f"# {t['site']}", t['archived']]
    for p in posts:
        if l in p: out += [f"## {p[l]['title']}", f"{day(p['date'], l)}. {SITE}/{DIR[l]}/{p['slug']}/", f"> {p[l]['sum']}", *[('#'+x if x.startswith('## ') else x) for x in p[l]['body']]]
    return '\n\n'.join(out)+'\n'
def article(p, l, after):
    t, a = T[l], p[l]; path = f"/{DIR[l]}/{p['slug']}/"; url = SITE + path
    urls = {k: f"/{DIR[k]}/{p['slug']}/" for k in DIR if k in p}
    ps = paras(a)
    more = f'<nav class="more"><a href="/{DIR[l]}/{after["slug"]}/"><span>{t["next"]}</span>{e(after[l]["title"])}</a></nav>' if after else ''
    more += f'<p><a class="btn" href="/{DIR[l]}/">{t["all"]}</a></p>'
    links = [m for x in a['body'] for m in re.findall(r'\]\((https?://[^)\s]+)\)', x)]
    post = {'@type': 'BlogPosting', '@id': url+'#article', 'headline': a['title'], 'description': a['sum'], 'url': url, 'mainEntityOfPage': url, 'datePublished': when(p), 'dateModified': (p['updated']+':00+08:00') if p.get('updated') else when(p), 'inLanguage': HL[l], 'wordCount': sum(len(x.split()) for x in a['body']), 'author': {'@id': ME}, 'publisher': {'@id': ME}, 'isPartOf': {'@id': SITE+HOME[l]+'#blog'}, 'isAccessibleForFree': True}
    if p['art']: post['image'] = [SITE+p['art']]
    if links: post['citation'] = list(dict.fromkeys(links))
    trail = {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': n+1, 'name': x, 'item': SITE+u} for n, (x, u) in enumerate([('Dr Bryan Kek', HOME[l]), (t['archive'], f'/{DIR[l]}/'), (a['title'], path)])]}
    meta = f'''\n<meta property="article:published_time" content="{post['datePublished']}"><meta property="article:modified_time" content="{post['dateModified']}"><meta property="article:author" content="{SITE}/"><meta name="author" content="Dr Bryan Kek">'''
    body = f'''{nav(l, tabs(l, urls if len(urls)>1 else {'en':'/','bm':'/bm/'}))}
<main id="main"><article>
<header class="post-head"><div class="col"><h1>{e(a['title'])}</h1><div class="by"><img src="/assets/blog-portrait.webp" width="44" height="44" alt=""><div><b><a href="{HOME[l]}#about" rel="author">Dr Bryan Kek</a></b><time datetime="{p['date']}">{day(p['date'],l)}</time>, {a['mins']} {t['read']}</div></div></div></header>
{f'<div class="col"><img class="art" src="{p["art"]}" width="1200" height="630" alt="{e(alt_text(p, l))}" fetchpriority="high"></div>' if p['art'] else ''}<div class="col body">{ps}</div>
<div class="col">{sharebar(l, a['title'], url, caption(p, l))}{more}</div>
</article></main>{foot(l)}
<script>{COPY}</script>'''
    return page(l, f"{a['title']} | Dr Bryan Kek", a['sum'], path, body, 'article', urls, meta + graph(WEBSITE, person(l), post, trail), share(f"{p['slug']}-{l}", a['title'], POSTS/p['slug']/('art.'+p['art'][-3:]) if p['art'] else None))
def put(path, text):
    f = OUT/path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
posts = load(); pub = json.loads((ROOT/'blog'/'published.json').read_text())
for d in (*DIR.values(), 'art'): shutil.rmtree(OUT/d, ignore_errors=True)
for p in posts:
    if p['art']: (OUT/'art').mkdir(parents=True, exist_ok=True); shutil.copy(POSTS/p['slug']/('art.'+p['art'][-3:]), OUT/p['art'][1:])
put('index.html', home('en', posts, pub)); put('bm/index.html', home('bm', posts, pub))
for l in ABOUT: put(ABOUT[l][1:] + 'index.html', moved(l))
rows = [({k: HOME[k] for k in DIR}, max([when(p) for p in posts], default=''), ''), ({k: f'/{DIR[k]}/' for k in DIR}, max([when(p) for p in posts], default=''), '')]; items = ''
for l in DIR: put(f'{DIR[l]}/index.html', archive(l, posts)); put(f'{DIR[l]}/all.md', plain(l, posts))
for i, p in enumerate(posts):
    rows.append(({l: f"/{DIR[l]}/{p['slug']}/" for l in DIR if l in p}, (p['updated']+':00+08:00') if p.get('updated') else when(p), p['art']))
    for l in DIR:
        if l not in p: continue
        put(f"{DIR[l]}/{p['slug']}/index.html", article(p, l, next((q for q in posts[i+1:] if l in q), None))); u = f"/{DIR[l]}/{p['slug']}/"
        rfc = datetime.fromisoformat(when(p)); rfc = f"{'Mon Tue Wed Thu Fri Sat Sun'.split()[rfc.weekday()]}, {rfc.day:02d} {EMON[rfc.month-1][:3]} {rfc.year} {rfc:%H:%M}:00 +0800"
        full = f'<img src="{SITE}{p["art"]}" alt="">' if p['art'] else ''
        items += f"<item><title>{e(p[l]['title'])}</title><link>{SITE}{u}</link><guid>{SITE}{u}</guid><dc:creator>Dr Bryan Kek</dc:creator><dc:language>{HL[l]}</dc:language><pubDate>{rfc}</pubDate><description>{e(p[l]['sum'])}</description><content:encoded>{e(full + paras(p[l]))}</content:encoded></item>"
put('feed.xml', f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel><title>Dr Bryan Kek</title><link>{SITE}/</link><atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/><description>{e(T["en"]["lead"])}</description>{items}</channel></rss>\n')
sm = ''
for pair, mod, pic in rows:
    both = ''.join(f'<xhtml:link rel="alternate" hreflang="{HL[k]}" href="{SITE}{v}"/>' for k, v in pair.items())
    for v in pair.values(): sm += f'<url><loc>{SITE}{v}</loc>' + (f'<lastmod>{mod}</lastmod>' if mod else '') + both + (f'<image:image><image:loc>{SITE}{pic}</image:loc></image:image>' if pic else '') + '</url>\n'
put('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{sm}</urlset>\n')
print(f'Built {len(posts)} article(s), {sum(len(r[0]) for r in rows)} page(s)')
