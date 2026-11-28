#!/usr/bin/env python3
"""Make a ScholarNexus social poster (1080x1350 PNG).

Usage:
  python3 scripts/poster.py spec.json public/posters/<name>.png

spec.json keys:
  kind:     "opportunity" (default) or "service"
  tag:      small pill text, e.g. "FULLY FUNDED SCHOLARSHIP" / "INTERNSHIP" / "ACADEMIC SERVICES"
  country:  e.g. "Belgium" (opportunity only, optional)
  title:    main headline
  money:    funding line, e.g. "Full tuition + EUR 13,200/year" (required for opportunities)
  points:   list of up to 5 short bullet lines
  deadline: e.g. "15 Jan 2027" (opportunity only)
  cta:      bottom call to action, e.g. "Details: scholarnexushub.com"
  style:    "classic" | "hero" | "card" | "stripe" (default: rotates by output file name,
            so posters look different from day to day and post to post)
  hook:     short attention line for the new styles, e.g. "Get paid to do your PhD"
  hero:     the big money figure, e.g. "SGD 3,000"
  hero_sub: what the figure means, e.g. "every month + free tuition"
Brand colours: navy #0a1f44, gold #c9a227, light #eef1f8, white.
Emoji are not supported by the font; keep text plain.
"""
import json, os, sys, textwrap, zlib
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
F = lambda size, bold=False: ImageFont.truetype(os.path.join(HERE, 'fonts', 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'), size)
NAVY, GOLD, LIGHT, WHITE, TEAL = '#0a1f44', '#c9a227', '#eef1f8', '#ffffff', '#0f766e'
W, H = 1080, 1350


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines


STYLES = ['hero', 'card', 'stripe', 'classic']


def main(spec_path, out_path):
    s = json.load(open(spec_path, encoding='utf-8'))
    kind = s.get('kind', 'opportunity')
    if kind == 'opportunity' and not s.get('money'):
        sys.exit('money is required for opportunity posters')
    style = s.get('style') or (STYLES[zlib.crc32(os.path.basename(out_path).encode()) % len(STYLES)] if kind == 'opportunity' else 'classic')
    if style != 'classic':
        img = NEW[style](s)
        os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
        img.save(out_path, optimize=True)
        print(out_path, style)
        return
    img = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(img)

    # Header band
    d.rectangle([0, 0, W, 170], fill=NAVY)
    logo = os.path.join(ROOT, 'public', 'logo-mark.png')
    x0 = 60
    if os.path.exists(logo):
        lg = Image.open(logo).convert('RGBA'); lg.thumbnail((110, 110))
        img.paste(lg, (60, 30), lg); x0 = 190
    d.text((x0, 42), 'ScholarNexus', font=F(54, True), fill=WHITE)
    d.text((x0, 108), 'Connect · Empower · Succeed', font=F(26), fill=GOLD)

    y = 215
    # Tag pill (+ country)
    tag = s.get('tag', 'OPPORTUNITY').upper()
    f = F(28, True); tw = d.textlength(tag, font=f)
    d.rounded_rectangle([60, y, 60 + tw + 50, y + 56], 28, fill=GOLD)
    d.text((85, y + 11), tag, font=f, fill=NAVY)
    if s.get('country'):
        c = s['country']; cw = d.textlength(c, font=F(28, True)); cx = 60 + tw + 70
        d.rounded_rectangle([cx, y, cx + cw + 50, y + 56], 28, outline=NAVY, width=3)
        d.text((cx + 25, y + 11), c, font=F(28, True), fill=NAVY)
    y += 95

    # Title
    tf = F(62, True)
    lines = wrap(d, s['title'], tf, W - 120)
    if len(lines) > 3:
        tf = F(52, True); lines = wrap(d, s['title'], tf, W - 120)
    for ln in lines[:4]:
        d.text((60, y), ln, font=tf, fill=NAVY); y += tf.size + 14
    y += 20

    # Money box
    if s.get('money'):
        mf = F(40, True); ml = wrap(d, s['money'], mf, W - 200)
        bh = 40 + len(ml) * (mf.size + 12) + 30
        d.rounded_rectangle([60, y, W - 60, y + bh], 24, fill=NAVY)
        d.text((95, y + 22), 'FUNDING', font=F(24, True), fill=GOLD)
        yy = y + 60
        for ln in ml:
            d.text((95, yy), ln, font=mf, fill=WHITE); yy += mf.size + 12
        y += bh + 30

    # Points
    pf = F(34)
    pts = s.get('points', [])[:5]
    if pts:
        boxes = [wrap(d, p, pf, W - 230) for p in pts]
        bh = 30 + sum(len(b) * (pf.size + 10) + 18 for b in boxes) + 10
        d.rounded_rectangle([60, y, W - 60, y + bh], 24, fill=LIGHT)
        yy = y + 30
        for b in boxes:
            d.ellipse([95, yy + 10, 117, yy + 32], fill=GOLD)
            for ln in b:
                d.text((140, yy), ln, font=pf, fill=NAVY); yy += pf.size + 10
            yy += 18
        y += bh + 30

    # Deadline
    if s.get('deadline'):
        df = F(40, True); t = 'Deadline: ' + s['deadline']
        dw = d.textlength(t, font=df)
        d.rounded_rectangle([60, y, 60 + dw + 60, y + 72], 36, fill=GOLD)
        d.text((90, y + 14), t, font=df, fill=NAVY)

    # Footer
    d.rectangle([0, H - 150, W, H], fill=NAVY)
    cta = s.get('cta', 'Details & more: www.scholarnexushub.com')
    cf = F(34, True)
    d.text(((W - d.textlength(cta, font=cf)) / 2, H - 128), cta, font=cf, fill=GOLD)
    foot = 'info@scholarnexushub.com  ·  WhatsApp +254 754 835 544  ·  X @SaharanAfric'
    ff = F(24)
    d.text(((W - d.textlength(foot, font=ff)) / 2, H - 70), foot, font=ff, fill=WHITE)

    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    img.save(out_path, optimize=True)
    print(out_path)


# ---------- extra styles ----------
FOOT = 'info@scholarnexushub.com  ·  WhatsApp +254 754 835 544  ·  X @SaharanAfric'


def fit(d, text, size, width, bold=True, minsize=30):
    while size > minsize and d.textlength(text, font=F(size, bold)) > width:
        size -= 2
    return F(size, bold)


def brand(img, d, x, y, light=True, size=40):
    logo = os.path.join(ROOT, 'public', 'logo-mark.png')
    if os.path.exists(logo):
        lg = Image.open(logo).convert('RGBA'); lg.thumbnail((size + 34, size + 34))
        bg = Image.new('RGBA', (lg.width + 12, lg.height + 12), WHITE)
        img.paste(bg, (x, y), bg); img.paste(lg, (x + 6, y + 6), lg); x += lg.width + 30
    d.text((x, y + 8), 'ScholarNexus', font=F(size, True), fill=WHITE if light else NAVY)


def draw_footer(d, s, bg, fg, sub):
    d.rectangle([0, H - 130, W, H], fill=bg)
    cta = s.get('cta', 'Details: scholarnexushub.com')
    cf = F(36, True)
    d.text(((W - d.textlength(cta, font=cf)) / 2, H - 116), cta, font=cf, fill=fg)
    ff = F(23)
    d.text(((W - d.textlength(FOOT, font=ff)) / 2, H - 56), FOOT, font=ff, fill=sub)


def pills(d, s, y, fill, fg, outline, x=60):
    tag = s.get('tag', 'OPPORTUNITY').upper(); f = F(28, True); tw = d.textlength(tag, font=f)
    d.rounded_rectangle([x, y, x + tw + 50, y + 56], 28, fill=fill)
    d.text((x + 25, y + 11), tag, font=f, fill=fg)
    if s.get('country'):
        c = s['country']; cw = d.textlength(c, font=f); cx = x + tw + 70
        d.rounded_rectangle([cx, y, cx + cw + 50, y + 56], 28, outline=outline, width=3)
        d.text((cx + 25, y + 11), c, font=f, fill=outline)


def checks(d, pts, y, x, width, color, mark, size=33, gap=16):
    pf = F(size)
    for p in pts:
        lines = wrap(d, p, pf, width)
        d.text((x, y - 2), '✓', font=F(size + 4, True), fill=mark)
        for ln in lines:
            d.text((x + 52, y), ln, font=pf, fill=color); y += size + 9
        y += gap
    return y


def style_hero(s):
    """Navy poster with a huge money figure."""
    img = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(img)
    d.ellipse([W - 360, -260, W + 260, 360], fill='#132c5c')
    d.ellipse([-220, H - 560, 300, H - 40], fill='#0f2750')
    brand(img, d, 60, 44)
    pills(d, s, 160, GOLD, NAVY, WHITE)
    y = 262
    if s.get('hook'):
        hf = fit(d, s['hook'].upper(), 54, W - 120)
        for ln in wrap(d, s['hook'].upper(), hf, W - 120)[:2]:
            d.text((60, y), ln, font=hf, fill=GOLD); y += hf.size + 10
        y += 14
    hero, sub = s.get('hero') or s['money'], s.get('hero_sub', '')
    hf = fit(d, hero, 150, W - 120, minsize=60)
    if d.textlength(hero, font=hf) > W - 120:
        for ln in wrap(d, hero, hf, W - 120):
            d.text((56, y), ln, font=hf, fill=WHITE); y += hf.size + 8
    else:
        d.text((56, y), hero, font=hf, fill=WHITE); y += hf.size + 18
    if sub:
        sf = fit(d, sub, 42, W - 120, bold=False)
        d.text((62, y), sub, font=sf, fill=GOLD); y += sf.size + 30
    d.line([60, y, 260, y], fill=GOLD, width=6); y += 34
    tf = F(44, True)
    for ln in wrap(d, s['title'], tf, W - 120)[:3]:
        d.text((60, y), ln, font=tf, fill=WHITE); y += tf.size + 10
    y += 26
    y = checks(d, s.get('points', [])[:4], y, 60, W - 200, '#dfe6f5', GOLD, 32, 12)
    if s.get('deadline'):
        t = 'APPLY BY ' + s['deadline'].upper(); df = fit(d, t, 40, W - 200)
        dw = d.textlength(t, font=df); y = max(y + 10, H - 250)
        d.rounded_rectangle([60, y, 60 + dw + 70, y + 80], 40, fill=WHITE)
        d.text((95, y + 18), t, font=df, fill=NAVY)
    draw_footer(d, s, GOLD, NAVY, NAVY)
    return img


def style_card(s):
    """Light background, decorative shapes, white card with a teal money figure."""
    img = Image.new('RGB', (W, H), LIGHT); d = ImageDraw.Draw(img)
    d.ellipse([-180, -180, 260, 260], fill=GOLD)
    d.ellipse([W - 230, 120, W + 170, 520], fill='#d8deee')
    d.rectangle([0, 0, W, 14], fill=NAVY)
    brand(img, d, 300, 60, light=False, size=44)
    d.rounded_rectangle([50, 190, W - 50, H - 160], 36, fill=WHITE, outline='#d8deee', width=2)
    y = 230
    pills(d, s, y, NAVY, WHITE, NAVY, x=90); y += 92
    tf = F(54, True); lines = wrap(d, s['title'], tf, W - 180)
    if len(lines) > 3: tf = F(46, True); lines = wrap(d, s['title'], tf, W - 180)
    for ln in lines[:4]:
        d.text((90, y), ln, font=tf, fill=NAVY); y += tf.size + 12
    y += 18
    hero, sub = s.get('hero') or s['money'], s.get('hero_sub', '')
    hf = fit(d, hero, 96, W - 250, minsize=44)
    sf = fit(d, sub, 34, W - 250, bold=False) if sub else None
    bh = 66 + hf.size + 24 + (sf.size + 20 if sub else 0)
    d.rounded_rectangle([90, y, W - 90, y + bh], 28, fill='#e6f4f2')
    d.text((125, y + 22), 'YOU GET', font=F(24, True), fill=TEAL)
    d.text((122, y + 56), hero, font=hf, fill=TEAL)
    if sub:
        d.text((126, y + 66 + hf.size + 14), sub, font=sf, fill=NAVY)
    y += bh + 30
    if s.get('hook'):
        kf = fit(d, s['hook'], 36, W - 180)
        d.text((90, y), s['hook'], font=kf, fill=GOLD); y += kf.size + 22
    y = checks(d, s.get('points', [])[:3 if len(lines) >= 3 else 4], y, 90, W - 280, NAVY, TEAL, 31, 10)
    if s.get('deadline'):
        t = 'Deadline: ' + s['deadline']; df = fit(d, t, 38, W - 260)
        dw = d.textlength(t, font=df); y = H - 280
        d.rounded_rectangle([90, y, 90 + dw + 64, y + 74], 37, fill=GOLD)
        d.text((122, y + 16), t, font=df, fill=NAVY)
    draw_footer(d, s, NAVY, GOLD, WHITE)
    return img


def style_stripe(s):
    """Navy top half with the hook and figure, white bottom half, gold deadline ribbon."""
    img = Image.new('RGB', (W, H), WHITE); d = ImageDraw.Draw(img)
    top = 640
    d.rectangle([0, 0, W, top], fill=NAVY)
    d.polygon([(0, top), (W, top - 90), (W, top), ], fill=NAVY)
    d.polygon([(0, top + 10), (W, top - 80), (W, top - 60), (0, top + 30)], fill=GOLD)
    brand(img, d, 60, 44)
    pills(d, s, 158, GOLD, NAVY, WHITE)
    y = 262
    hook = (s.get('hook') or s.get('tag', '')).upper()
    hf = fit(d, hook, 50, W - 120)
    for ln in wrap(d, hook, hf, W - 120)[:2]:
        d.text((60, y), ln, font=hf, fill=GOLD); y += hf.size + 8
    y += 14
    hero, sub = s.get('hero') or s['money'], s.get('hero_sub', '')
    xf = fit(d, hero, 128, W - 120, minsize=56)
    d.text((56, y), hero, font=xf, fill=WHITE); y += xf.size + 14
    if sub:
        sf = fit(d, sub, 40, W - 120, bold=False); d.text((60, y), sub, font=sf, fill='#dfe6f5')
    y = top + 60
    tf = F(46, True); lines = wrap(d, s['title'], tf, W - 120)
    for ln in lines[:3]:
        d.text((60, y), ln, font=tf, fill=NAVY); y += tf.size + 10
    y += 24
    y = checks(d, s.get('points', [])[:4], y, 60, W - 200, NAVY, GOLD, 31, 10)
    if s.get('deadline'):
        t = 'Deadline: ' + s['deadline']; df = fit(d, t, 38, W - 220)
        dw = d.textlength(t, font=df); y = H - 250
        d.rounded_rectangle([60, y, 60 + dw + 64, y + 76], 14, fill=NAVY)
        d.text((92, y + 17), t, font=df, fill=GOLD)
    draw_footer(d, s, GOLD, NAVY, NAVY)
    return img


NEW = {'hero': style_hero, 'card': style_card, 'stripe': style_stripe}


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
