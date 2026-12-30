import math, random, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY = (16, 26, 136); INK = (20, 20, 43); YEL = (245, 225, 90); GRN = (36, 140, 90)
RED = (200, 55, 55); CREAM = (243, 243, 239); WHITE = (255, 255, 255)

_fc = {}
def font(path, size, weight):
    k = (path, size, weight)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        try: f.set_variation_by_name(weight)
        except Exception: pass
        _fc[k] = f
    return _fc[k]

def clamp(x, a=0, b=1): return max(a, min(b, x))
def eo(x):  # ease out cubic
    x = clamp(x); return 1 - (1 - x) ** 3
def eob(x):  # ease out back
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def rr(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle([int(v) for v in box], int(r), fill=fill, outline=outline, width=width)

def shadow_rr(img, box, r, alpha=70, blur=22, off=(0, 16)):
    s = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    b = [box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]]
    rr(d, b, r, (10, 10, 40, alpha)); s = s.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(s)

def check(d, cx, cy, s, col, w=None):
    w = w or max(3, int(s * 0.22))
    d.line([(cx - s * .45, cy), (cx - s * .12, cy + s * .33), (cx + s * .5, cy - s * .35)], fill=col, width=w, joint='curve')

def wrap(text, f, maxw):
    words = text.split(); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def text_c(d, cx, y, s, f, fill):
    w_ = f.getlength(s); d.text((cx - w_ / 2, y), s, font=f, fill=fill)

def apply_alpha(l, a):
    if a >= 0.999: return l
    al = l.getchannel('A').point(lambda v: int(v * a)); l.putalpha(al); return l

def place(frame, l, a=1.0, dx=0, dy=0, scale=1.0, cx=W / 2, cy=H / 2):
    if a <= 0.01: return
    if scale != 1.0:
        sw, sh = int(W * scale), int(H * scale)
        l2 = l.resize((sw, sh), Image.BILINEAR)
        n = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        n.paste(l2, (int(cx - cx * scale + dx), int(cy - cy * scale + dy)))
        l = n
    elif dx or dy:
        n = Image.new('RGBA', (W, H), (0, 0, 0, 0)); n.paste(l, (int(dx), int(dy))); l = n
    frame.alpha_composite(apply_alpha(l, a))

# ---------------- characters ----------------
SS = 2
def make_character(cfg):
    """returns dict of RGBA images (size 460x640 at final scale): body, head, eyes_open, eyes_closed, mouth0..2"""
    w, h = 460 * SS, 640 * SS
    cx = w // 2
    def L(): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
    skin = cfg['skin']; hair = cfg['hair']; shirt = cfg['shirt']
    s = SS
    # body
    body = L(); d = ImageDraw.Draw(body)
    sy = 430 * s
    d.rounded_rectangle([cx - 190 * s, sy, cx + 190 * s, h + 60 * s], 120 * s, fill=shirt)
    d.rectangle([cx - 38 * s, 330 * s, cx + 38 * s, sy + 30 * s], fill=cfg.get('skin_dark', skin))
    # collar / neckline
    if cfg.get('collar'):
        col = cfg['collar']
        d.polygon([(cx - 70 * s, sy - 4 * s), (cx, sy + 70 * s), (cx - 10 * s, sy + 110 * s), (cx - 95 * s, sy + 30 * s)], fill=col)
        d.polygon([(cx + 70 * s, sy - 4 * s), (cx, sy + 70 * s), (cx + 10 * s, sy + 110 * s), (cx + 95 * s, sy + 30 * s)], fill=col)
    else:
        d.ellipse([cx - 52 * s, sy - 30 * s, cx + 52 * s, sy + 42 * s], fill=cfg.get('skin_dark', skin))
    if cfg.get('vest'):
        v = cfg['vest']
        d.polygon([(cx - 190 * s, sy + 60 * s), (cx - 60 * s, sy + 10 * s), (cx - 20 * s, h), (cx - 190 * s, h)], fill=v)
        d.polygon([(cx + 190 * s, sy + 60 * s), (cx + 60 * s, sy + 10 * s), (cx + 20 * s, h), (cx + 190 * s, h)], fill=v)
        d.rounded_rectangle([cx + 80 * s, sy + 120 * s, cx + 150 * s, sy + 150 * s], 6 * s, fill=YEL)
    if cfg.get('badge'):
        d.rounded_rectangle([cx + 70 * s, sy + 110 * s, cx + 150 * s, sy + 160 * s], 8 * s, fill=WHITE)
        d.rectangle([cx + 82 * s, sy + 124 * s, cx + 138 * s, sy + 132 * s], fill=cfg['badge'])
    # head
    head = L(); d = ImageDraw.Draw(head)
    hx0, hy0, hx1, hy1 = cx - 118 * s, 110 * s, cx + 118 * s, 390 * s
    style = cfg['hair_style']
    back = L(); db = ImageDraw.Draw(back)
    if style == 'long':
        db.rounded_rectangle([cx - 150 * s, 90 * s, cx + 150 * s, 540 * s], 120 * s, fill=hair)
    if style == 'bob':
        db.rounded_rectangle([cx - 145 * s, 85 * s, cx + 145 * s, 410 * s], 110 * s, fill=hair)
    # ears
    d.ellipse([hx0 - 22 * s, 230 * s, hx0 + 26 * s, 300 * s], fill=cfg.get('skin_dark', skin))
    d.ellipse([hx1 - 26 * s, 230 * s, hx1 + 22 * s, 300 * s], fill=cfg.get('skin_dark', skin))
    d.ellipse([hx0, hy0, hx1, hy1], fill=skin)
    # hair front
    if style in ('long', 'bob'):
        d.chord([cx - 135 * s, 78 * s, cx + 135 * s, 330 * s], 180, 360, fill=hair)
        d.pieslice([cx - 140 * s, 70 * s, cx + 60 * s, 300 * s], 180, 300, fill=hair)
    elif style == 'short':
        d.chord([cx - 126 * s, 86 * s, cx + 126 * s, 290 * s], 180, 360, fill=hair)
        d.rectangle([cx - 126 * s, 180 * s, cx - 108 * s, 250 * s], fill=hair)
        d.rectangle([cx + 108 * s, 180 * s, cx + 126 * s, 250 * s], fill=hair)
        d.ellipse([cx - 60 * s, 70 * s, cx + 110 * s, 160 * s], fill=hair)
    elif style == 'gray':
        d.chord([cx - 124 * s, 100 * s, cx + 124 * s, 270 * s], 180, 360, fill=hair)
        d.rectangle([cx - 124 * s, 180 * s, cx - 104 * s, 260 * s], fill=hair)
        d.rectangle([cx + 104 * s, 180 * s, cx + 124 * s, 260 * s], fill=hair)
    if cfg.get('beard'):
        d.chord([hx0 + 8 * s, 220 * s, hx1 - 8 * s, hy1 + 4 * s], 0, 180, fill=cfg['beard'])
        d.ellipse([cx - 70 * s, 300 * s, cx + 70 * s, 360 * s], fill=skin)
    # cheeks
    blush = cfg.get('blush')
    if blush:
        d.ellipse([cx - 95 * s, 285 * s, cx - 55 * s, 315 * s], fill=blush)
        d.ellipse([cx + 55 * s, 285 * s, cx + 95 * s, 315 * s], fill=blush)
    # brows
    bc = cfg.get('brow', hair)
    d.rounded_rectangle([cx - 82 * s, 205 * s, cx - 32 * s, 216 * s], 6 * s, fill=bc)
    d.rounded_rectangle([cx + 32 * s, 205 * s, cx + 82 * s, 216 * s], 6 * s, fill=bc)
    # nose
    d.arc([cx - 14 * s, 250 * s, cx + 14 * s, 290 * s], 20, 160, fill=cfg.get('skin_dark', skin), width=5 * s)
    # eyes
    eo_ = L(); d = ImageDraw.Draw(eo_)
    for ex in (cx - 57 * s, cx + 57 * s):
        d.ellipse([ex - 17 * s, 232 * s, ex + 17 * s, 268 * s], fill=WHITE)
        d.ellipse([ex - 11 * s, 238 * s, ex + 11 * s, 262 * s], fill=(40, 28, 24))
        d.ellipse([ex - 2 * s, 241 * s, ex + 6 * s, 249 * s], fill=WHITE)
    ec = L(); d = ImageDraw.Draw(ec)
    for ex in (cx - 57 * s, cx + 57 * s):
        d.arc([ex - 17 * s, 238 * s, ex + 17 * s, 262 * s], 10, 170, fill=(40, 28, 24), width=5 * s)
    if cfg.get('glasses'):
        g = L(); dg = ImageDraw.Draw(g)
        for ex in (cx - 57 * s, cx + 57 * s):
            dg.rounded_rectangle([ex - 36 * s, 222 * s, ex + 36 * s, 278 * s], 18 * s, outline=cfg['glasses'], width=7 * s)
        dg.line([(cx - 21 * s, 245 * s), (cx + 21 * s, 245 * s)], fill=cfg['glasses'], width=6 * s)
        eo_.alpha_composite(g); ec.alpha_composite(g)
    # mouths
    mouths = []
    lip = cfg.get('lip', (150, 60, 60))
    for lvl in range(3):
        m = L(); d = ImageDraw.Draw(m)
        if lvl == 0:
            d.arc([cx - 30 * s, 300 * s, cx + 30 * s, 330 * s], 15, 165, fill=lip, width=6 * s)
        else:
            hh = 16 if lvl == 1 else 30
            d.rounded_rectangle([cx - 28 * s, 312 * s, cx + 28 * s, (312 + hh) * s], 14 * s, fill=(90, 30, 40))
            d.rounded_rectangle([cx - 22 * s, 312 * s, cx + 22 * s, 318 * s], 3 * s, fill=WHITE)
            if lvl == 2:
                d.ellipse([cx - 14 * s, 330 * s, cx + 14 * s, 342 * s], fill=(205, 90, 100))
        mouths.append(m)
    out = {}
    for k, v in [('back', back), ('body', body), ('head', head), ('eo', eo_), ('ec', ec), ('m0', mouths[0]), ('m1', mouths[1]), ('m2', mouths[2])]:
        out[k] = v.resize((460, 640), Image.LANCZOS)
    return out

def draw_character(frame, ch, x, y, level, blink, bob, look):
    """x,y = top-left of 460x640 box"""
    hx, hy = int(x + look), int(y + bob)
    frame.alpha_composite(ch['back'], (hx, hy))
    frame.alpha_composite(ch['body'], (int(x), int(y + bob * 0.4)))
    frame.alpha_composite(ch['head'], (hx, hy))
    frame.alpha_composite(ch['ec' if blink else 'eo'], (hx, hy))
    frame.alpha_composite(ch['m%d' % level], (hx, hy))

# ---------------- audio ----------------
def load_wav(path, sr=44100):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def build_timeline(sources, order, gap, tempo, sr=44100):
    """sources: name->(wav array, list of segments [(s,e,[(cs,ce,text),...])]) ; order: list of (name, idx)
    returns mix array (pre-tempo), lines list with times post-tempo"""
    parts = []; lines = []; t = 0.12
    parts.append(np.zeros(int(t * sr), np.float32))
    for i, (nm, idx) in enumerate(order):
        wav, segs = sources[nm]
        s, e, chunks = segs[idx]
        a = wav[int(s * sr):int(e * sr)].copy()
        fl = int(0.012 * sr); a[:fl] *= np.linspace(0, 1, fl); a[-fl:] *= np.linspace(1, 0, fl)
        lines.append(dict(who=nm, t0=t / tempo, t1=(t + e - s) / tempo, i=i,
                          chunks=[((cs - s + t) / tempo, (ce - s + t) / tempo, tx) for cs, ce, tx in chunks]))
        parts.append(a); t += e - s
        if i < len(order) - 1:
            parts.append(np.zeros(int(gap * sr), np.float32)); t += gap
    parts.append(np.zeros(int(0.15 * sr), np.float32)); t += 0.15
    return np.concatenate(parts), lines, t / tempo

def rms_env(path, fps=FPS, sr=44100):
    a = load_wav(path, sr); n = sr // fps
    k = len(a) // n
    return np.array([np.sqrt((a[i * n:(i + 1) * n] ** 2).mean()) for i in range(k)])
