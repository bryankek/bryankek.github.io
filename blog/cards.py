"""Draws the share picture (1200 x 630) that shows when a page is sent on WhatsApp, Facebook and so on."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = Path(__file__).resolve().parent
NAVY, INK, MUTED, YELLOW, MIST = '#202070', '#1b315e', '#4a4a78', '#eebd00', '#e8f6fd'
def font(name, size, weight):
    f = ImageFont.truetype(str(HERE/'fonts'/f'{name}.ttf'), size); f.set_variation_by_axes([weight]); return f
def wrap(d, text, f, width):
    lines = ['']
    for w in text.split():
        t = (lines[-1]+' '+w).strip()
        if d.textlength(t, font=f) <= width or not lines[-1]: lines[-1] = t
        else: lines.append(w)
    return lines
def mask(size, radius):
    m = Image.new('L', (size[0]*3, size[1]*3)); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0]*3-1, size[1]*3-1), radius*3, fill=255)
    return m.resize(size, Image.LANCZOS)
def face(im, x, y, size, ring):
    big = Image.new('RGB', (size+2*ring,)*2, YELLOW); im.paste(big, (x, y), mask(big.size, big.width//2))
    p = ImageOps.fit(Image.open(HERE.parent/'assets'/'blog-portrait.webp').convert('RGB'), (size, size), Image.LANCZOS); im.paste(p, (x+ring, y+ring), mask(p.size, size//2))
def card(title, out, art=None, note='dr.bryankek.my'):
    im = Image.new('RGB', (1200, 630), MIST); d = ImageDraw.Draw(im); left, width = 60, 478 if art else 590
    for size in range(64 if art else 66, 33, -2):
        f = font('Nunito', size, 850); lines = wrap(d, title, f, width); lh = round(size*1.1)
        if len(lines)*lh <= 400 and max(d.textlength(l, font=f) for l in lines) <= width: break
    y = 56 + max(0, (400-len(lines)*lh)//2)
    for l in lines: d.text((left, y), l, font=f, fill=NAVY); y += lh
    if art:
        p = Image.open(art).convert('RGB').resize((580, 304), Image.LANCZOS)
        im.paste(p, (572, 102), mask(p.size, 24))
    else: face(im, 720, 42, 390, 15)
    d.rectangle((0, 510, 1200, 630), fill='white'); d.rectangle((0, 504, 1200, 510), fill=YELLOW)
    x = left
    if art: face(im, left, 533, 66, 4); x += 94
    d.text((x, 570), 'Dr Bryan Kek', font=font('Nunito', 36, 900), fill=NAVY, anchor='lm')
    d.text((1140, 570), note, font=font('PlusJakartaSans', 26, 600), fill=MUTED, anchor='rm')
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); im.save(out, quality=90)
