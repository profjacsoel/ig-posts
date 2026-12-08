import sys, os, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

W, H, FPS = 1080, 1920, 30
import os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontes') + '/'
OUT = '/tmp/reel_out'
TMP = '/tmp/reel_tmp'
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)

def pop(s): return ImageFont.truetype(F + 'Poppins-Bold.ttf', s)
def popm(s): return ImageFont.truetype(F + 'Poppins-Medium.ttf', s)
def anton(s): return ImageFont.truetype(F + 'Anton-Regular.ttf', s)

GOLD_TOP, GOLD_BOT = (255, 238, 160), (216, 150, 24)
RED = (214, 40, 40)

# ---------- fundo ----------
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([3, 16, 11], np.float32)
    g1 = np.exp(-(((x - 540) ** 2) / (2 * 430 ** 2) + ((y - 1150) ** 2) / (2 * 620 ** 2)))
    g2 = np.exp(-(((x - 540) ** 2) / (2 * 380 ** 2) + ((y - 380) ** 2) / (2 * 300 ** 2)))
    glow = np.array([22, 128, 74], np.float32)
    img = base + glow * (0.55 * g1 + 0.35 * g2)[..., None]
    vig = 1 - 0.35 * (((x - 540) / 540) ** 2 + ((y - 960) / 960) ** 2) / 2
    img = img * vig[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')

BG = make_bg()

# ---------- elementos ----------
def text_el(text, font, fill=(255, 255, 255), pad=24, gold=False, stroke=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=font, stroke_width=stroke)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    if gold:
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).text((pad - l, pad - t), text, font=font, fill=255)
        glow = m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.55))
        el = Image.new('RGBA', (w, h), (255, 190, 50, 0))
        el.putalpha(glow)
        grad = Image.new('RGB', (w, h))
        gd = ImageDraw.Draw(grad)
        for yy in range(h):
            k = min(1, max(0, (yy - pad) / max(1, (b - t))))
            gd.line([(0, yy), (w, yy)], fill=tuple(int(GOLD_TOP[i] + (GOLD_BOT[i] - GOLD_TOP[i]) * k) for i in range(3)))
        el.paste(grad, (0, 0), m)
        return el
    el = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(el).text((pad - l, pad - t), text, font=font, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return el

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        test = (cur + ' ' + w_).strip()
        if font.getlength(test) <= maxw: cur = test
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def para_el(text, font, maxw, fill=(255, 255, 255), lead=1.25, align='left'):
    lines = wrap(text, font, maxw)
    lh = int(font.size * lead)
    el = Image.new('RGBA', (maxw, lh * len(lines) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(el)
    for i, ln in enumerate(lines):
        x = 0 if align == 'left' else (maxw - font.getlength(ln)) / 2
        d.text((x, i * lh), ln, font=font, fill=fill + (255,))
    return el

def tag_el(text, fill=RED, fg=(255, 255, 255), size=46, padx=40, pady=18):
    f = pop(size)
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    w, h = r - l + 2 * padx, b - t + 2 * pady
    el = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0))
    sh = Image.new('RGBA', el.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([4, 8, w + 4, h + 8], 22, fill=(0, 0, 0, 120))
    el = Image.alpha_composite(el, sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(el)
    d.rounded_rectangle([4, 4, w + 4, h + 4], 22, fill=fill + (255,), outline=(255, 255, 255, 90), width=2)
    d.text((4 + padx - l, 4 + pady - t), text, font=f, fill=fg + (255,))
    return el

def figure_el(t, pose='scratch', scale=1.0):
    S = 3
    w, h = 520 * S, 640 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 17 * S
    def ln(p, q):
        d.line([p, q], fill=(255, 255, 255, 255), width=lw)
        for c in (p, q): d.ellipse([c[0] - lw // 2, c[1] - lw // 2, c[0] + lw // 2, c[1] + lw // 2], fill=(255, 255, 255, 255))
    cx = 260 * S
    bob = math.sin(t * 5) * 8 * S
    hy = 110 * S + bob
    d.ellipse([cx - 78 * S, hy - 78 * S, cx + 78 * S, hy + 78 * S], fill=(255, 255, 255, 255))
    sy = hy + 78 * S + 10 * S
    hip = (cx, sy + 220 * S)
    ln((cx, sy), hip)
    sh = (cx, sy + 40 * S)
    if pose == 'scratch':
        a = math.sin(t * 9) * 0.25
        ln(sh, (cx - 110 * S, sy + 130 * S)); ln((cx - 110 * S, sy + 130 * S), (cx - 40 * S, hy + 20 * S + a * 60 * S))
        ln(sh, (cx + 120 * S, sy + 120 * S)); ln((cx + 120 * S, sy + 120 * S), (cx + 150 * S, sy + 210 * S))
    else:  # 'point' – aponta para baixo, outra mão acena
        a = math.sin(t * 7)
        ln(sh, (cx + 130 * S, sy + 90 * S)); ln((cx + 130 * S, sy + 90 * S), (cx + 140 * S + a * 30 * S, sy - 10 * S))
        ln(sh, (cx - 120 * S, sy + 130 * S)); ln((cx - 120 * S, sy + 130 * S), (cx - 150 * S, sy + 230 * S))
    ln(hip, (cx - 85 * S, hip[1] + 210 * S)); ln(hip, (cx + 85 * S, hip[1] + 210 * S))
    ln((cx - 85 * S, hip[1] + 210 * S), (cx - 125 * S, hip[1] + 215 * S)); ln((cx + 85 * S, hip[1] + 210 * S), (cx + 125 * S, hip[1] + 215 * S))
    im = im.resize((int(w / S * scale), int(h / S * scale)), Image.LANCZOS)
    return im

def paste_el(frame, el, cx, y, t, t0, dur=0.4, rise=70, center=True):
    p = max(0.0, min(1.0, (t - t0) / dur))
    if p <= 0: return
    e = 1 - (1 - p) ** 3
    x = int(cx - el.width / 2) if center else cx
    yy = int(y + (1 - e) * rise)
    if p < 1:
        a = el.getchannel('A').point(lambda v: int(v * p))
        frame.paste(el, (x, yy), a)
    else:
        frame.paste(el, (x, yy), el)


# =====================================================================
#  Reel de questao (25 s): gancho 4 s + questao 15 s + chamada 6 s
#  Uso: python3 reel.py item.json saida.mp4 "AREA" ["Fonte: ..."]
#       python3 reel.py item.json pasta_preview --preview "AREA"
# =====================================================================
import tempfile, shutil, json

D = {'h': 4.0, 's4': 15.0, 'c': 6.0}
ITEM = None
AREA = ''
FONTE = None
CACHE = {}

def get(name, fn):
    if name not in CACHE: CACHE[name] = fn()
    return CACHE[name]

def area_el(sz):
    """Texto da area, reduzido se passar da largura da tela."""
    while sz > 30:
        el = text_el(AREA, pop(sz), (255, 214, 90))
        if el.width <= 980: return el
        sz -= 2
    return text_el(AREA, pop(30), (255, 214, 90))

def layout():
    """Escolhe tamanhos de fonte para o enunciado e as alternativas caberem na tela."""
    def calc():
        best = None
        for fa in (44, 42, 40, 38, 36, 34, 32, 30, 28):
            f2 = pop(fa)
            rows = []
            for a in ITEM['alts']:
                al = wrap(a, f2, 940 - 200)
                rh = max(112, len(al) * int(fa * 1.25) + 36)
                rows.append((al, rh))
            tot = sum(r[1] for r in rows) + 14 * 4
            for fs in (52, 48, 46, 42, 38, 35, 32):
                f = pop(fs)
                ls = wrap(ITEM['enun'], f, 900)
                lh = int(fs * 1.28)
                ph = len(ls) * lh + 64
                top = 290 + ph + 28
                if len(ls) <= 8 and top + tot <= 1625:
                    best = dict(fs=fs, lh=lh, ls=ls, ph=ph, top=top, fa=fa, rows=rows, dy=max(0, min(90, (1625 - (top + tot)) // 2)))
                    break
            if best: break
        return best
    return get('layout', calc)

def opt_el2(letter, lines, fa, rh):
    w = 940
    el = Image.new('RGBA', (w + 8, rh + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(el)
    d.rounded_rectangle([4, 4, w + 4, rh + 4], 30, fill=(12, 42, 31, 245), outline=(60, 140, 100, 255), width=3)
    cy = 4 + rh / 2
    d.ellipse([30, cy - 46, 122, cy + 46], fill=GOLD_BOT + (255,))
    d.ellipse([36, cy - 40, 116, cy + 40], fill=(255, 214, 90, 255))
    d.text((76, cy + 2), letter, font=anton(60), fill=(40, 24, 0, 255), anchor='mm')
    f = pop(fa)
    lh = int(fa * 1.25)
    y0 = cy - lh * len(lines) / 2
    for i, ln in enumerate(lines):
        d.text((150, y0 + i * lh + lh * 0.78), ln, font=f, fill=(255, 255, 255, 255), anchor='ls')
    return el

def frame_for(scene, t):
    fr = BG.copy()
    if scene == 'h':
        paste_el(fr, get('ha', lambda: tag_el('ATENÇÃO, CONCURSEIRO!', size=60)), 540, 250, t, 0.0, dur=0.25, rise=30)
        paste_el(fr, get('hb', lambda: text_el('QUESTÃO', anton(300), pad=40)), 540, 450, t, 0.1, dur=0.3, rise=0)
        paste_el(fr, get('hc', lambda: text_el('RELÂMPAGO', anton(215), gold=True, pad=50)), 540, 770, t, 0.25, dur=0.3, rise=0)
        paste_el(fr, get('hd', lambda: area_el(56)), 540, 1090, t, 0.5, dur=0.3, rise=30)
        paste_el(fr, get('he', lambda: text_el('você tem 15 segundos', pop(52))), 540, 1200, t, 0.7, dur=0.3, rise=30)
        paste_el(fr, figure_el(t, 'scratch', 0.6), 540, 1370, t, 0.4, dur=0.3)
    elif scene == 's4':
        L = layout()
        paste_el(fr, get('s4tag', lambda: tag_el('QUESTÃO DE CONCURSO', size=48)), 540, 90, t, 0.0, dur=0.3, rise=30)
        paste_el(fr, get('s4a', lambda: area_el(50)), 540, 190, t, 0.1, dur=0.3, rise=30)
        def mk_panel():
            pn = Image.new('RGBA', (980, L['ph']), (0, 0, 0, 0))
            dd = ImageDraw.Draw(pn)
            dd.rounded_rectangle([0, 0, 979, L['ph'] - 1], 36, fill=(8, 30, 22, 235), outline=(60, 140, 100, 255), width=3)
            f = pop(L['fs'])
            for i, ln in enumerate(L['ls']):
                dd.text((40, 32 + i * L['lh'] + L['lh'] * 0.78), ln, font=f, fill=(255, 255, 255, 255), anchor='ls')
            return pn
        paste_el(fr, get('panel', mk_panel), 540, 290 + L['dy'], t, 0.2, dur=0.4, rise=40)
        y = L['top'] + L['dy']
        for i, (al, rh) in enumerate(L['rows']):
            e = get('o%d' % i, lambda i=i, al=al, rh=rh: opt_el2('ABCDE'[i], al, L['fa'], rh))
            paste_el(fr, e, 540, y, t, 0.9 + i * 0.35, dur=0.35, rise=50)
            y += rh + 14
        if FONTE:
            paste_el(fr, get('fonte', lambda: text_el(FONTE, popm(32), (170, 205, 190))), 540, 1625, t, 3.0, dur=0.3, rise=0)
        frac = max(0.0, 1 - t / D['s4'])
        bar = Image.new('RGBA', (900, 18), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bar)
        bd.rounded_rectangle([0, 0, 899, 17], 9, fill=(30, 60, 48, 255))
        if frac > 0.02: bd.rounded_rectangle([0, 0, max(18, int(900 * frac)) - 1, 17], 9, fill=(255, 205, 60, 255))
        fr.paste(bar, (90, 1715), bar)
    elif scene == 'c':
        paste_el(fr, get('ca', lambda: text_el('COMENTE', anton(300), gold=True, pad=50)), 540, 260, t, 0.0, dur=0.35, rise=60)
        paste_el(fr, get('cb', lambda: text_el('a letra da sua resposta', pop(66))), 540, 640, t, 0.35)
        paste_el(fr, get('cc', lambda: tag_el('GABARITO NOS STORIES', size=48)), 540, 840, t, 0.7)
        paste_el(fr, get('cd', lambda: text_el('SIGA @profjacsoel', pop(74))), 540, 980, t, 1.0)
        paste_el(fr, get('ce', lambda: text_el('ESSE CONCURSO É NOSSO!', anton(104), gold=True, pad=40)), 540, 1130, t, 1.4, dur=0.4, rise=40)
        paste_el(fr, figure_el(t, 'point', 0.8), 540, 1300, t, 1.0)
    return fr

def render_job(job):
    scene, i0, i1, out = job
    tmp = out[:-4] + '.part.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-g', '30', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(frame_for(scene, i / FPS).tobytes())
    p.stdin.close()
    if p.wait() != 0: raise SystemExit('ffmpeg falhou em ' + out)
    os.replace(tmp, out)
    return out

def make_audio(path, total=25.0):
    sr = 44100
    a = np.zeros(int(total * sr), np.float32)
    def add(t0, sig):
        i = int(t0 * sr); a[i:i + len(sig)] += sig[:max(0, len(a) - i)]
    def tick(f, dur=0.09, g=0.5):
        t = np.arange(int(dur * sr)) / sr
        return (np.sin(2 * np.pi * f * t) * np.exp(-t * 45) * g).astype(np.float32)
    t = np.arange(int(0.5 * sr)) / sr
    add(0.15, (np.sin(2 * np.pi * (300 + 900 * t) * t) * np.exp(-t * 6) * 0.4).astype(np.float32))
    for k in range(15): add(4.0 + k, tick(1500 if k < 12 else 2100))
    add(19.1, (np.sin(2 * np.pi * 880 * t) * np.exp(-t * 5) * 0.4).astype(np.float32))
    add(19.1, (np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 5) * 0.25).astype(np.float32))
    a = np.clip(a, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())

def gerar(item, area, saida, fonte=None):
    global ITEM, AREA, FONTE
    ITEM, AREA, FONTE = item, area, fonte
    layout()  # calcula antes do fork
    tmp = tempfile.mkdtemp(prefix='reel_')
    js, parts = [], []
    for s, ch in (('h', None), ('s4', 150), ('c', None)):
        N = int(D[s] * FPS)
        if ch:
            for k in range(0, N, ch):
                f = f'{tmp}/{s}_{k:04d}.mp4'; js.append((s, k, min(N, k + ch), f)); parts.append(f)
        else:
            f = f'{tmp}/{s}.mp4'; js.append((s, 0, N, f)); parts.append(f)
    with Pool(min(len(js), os.cpu_count() or 2)) as p:
        list(p.imap_unordered(render_job, js))
    open(f'{tmp}/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in parts))
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', f'{tmp}/joined.mp4'])
    make_audio(f'{tmp}/a.wav')
    part = saida[:-4] + '.part.mp4'
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{tmp}/joined.mp4', '-i', f'{tmp}/a.wav', '-map', '0:v', '-map', '1:a',
                           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', part])
    os.replace(part, saida)
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == '__main__':
    item = json.load(open(sys.argv[1]))
    if '--preview' in sys.argv:
        pasta = sys.argv[2]; area = sys.argv[-1]
        ITEM, AREA, FONTE = item, area, None
        os.makedirs(pasta, exist_ok=True)
        for k, (s, t) in enumerate((('h', 2.5), ('s4', 1.2), ('s4', 12.0), ('c', 4.0))):
            frame_for(s, t).save(f'{pasta}/p{k}.png')
    else:
        gerar(item, sys.argv[3], sys.argv[2], sys.argv[4] if len(sys.argv) > 4 else None)
