"""Imagens das questoes do @profjacsoel: pergunta (feed) e gabarito (stories).
Padrao identico ao das questoes 1 a 7 de portugues (1080x1350, verde e dourado).
Uso:  python3 pergunta_img.py item.json pasta_saida numero "TEMA"
"""
import sys, os, re, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontes')
MONT = os.path.join(_FD, 'Montserrat[wght].ttf')
ANTON = os.path.join(_FD, 'Anton-Regular.ttf')
GOLD = (231, 183, 47)
RED = (220, 38, 38)
WHITE = (255, 255, 255)

def mont(size, wght):
    f = ImageFont.truetype(MONT, size)
    f.set_variation_by_axes([wght])
    return f

def anton(size):
    return ImageFont.truetype(ANTON, size)

def fundo():
    import numpy as np
    y, x = np.mgrid[0:H, 0:W].astype('float32')
    base = np.array([11, 45, 29], 'float32')
    glow = np.array([26, 100, 66], 'float32')
    g = np.exp(-(((x - 1000) ** 2) / (2 * 620 ** 2) + ((y - 0) ** 2) / (2 * 520 ** 2)))
    img = base + glow * g[..., None] * 0.9
    return Image.fromarray(img.clip(0, 255).astype('uint8'), 'RGB').convert('RGBA')

def spaced(d, xy, text, font, fill, sp=0, anchor='ls'):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor=anchor)
        x += font.getlength(ch) + sp
    return x

def spaced_w(text, font, sp):
    return sum(font.getlength(c) + sp for c in text) - sp

def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def cabecalho(im, d):
    logo = Image.open(os.path.join(HERE, 'logo.jpg')).convert('RGB').resize((84, 84), Image.LANCZOS)
    m = Image.new('L', (84, 84), 0); ImageDraw.Draw(m).ellipse([0, 0, 83, 83], fill=255)
    d.ellipse([72, 38, 160, 126], fill=GOLD)
    im.paste(logo, (74, 40), m)
    spaced(d, (170, 90), 'PROF. JACSOEL | CONCURSOS MA', mont(25, 800), (205, 228, 214), sp=3.2)
    d.rectangle([76, 129, 196, 134], fill=GOLD)

def rodape(d):
    d.rectangle([0, 1254, W, 1258], fill=GOLD)
    d.rectangle([0, 1259, W, H], fill=(6, 32, 21))
    f = mont(34, 800)
    a, b, c = 'LINK NA BIO', '  |  ', 'professorjacsoel.com.br'
    total = f.getlength(a) + f.getlength(b) + f.getlength(c)
    x = (W - total) / 2
    d.text((x, 1315), a, font=f, fill=WHITE, anchor='ls'); x += f.getlength(a)
    d.text((x, 1315), b, font=f, fill=WHITE, anchor='ls'); x += f.getlength(b)
    d.text((x, 1315), c, font=f, fill=GOLD, anchor='ls')

def etiqueta(d, x, y, texto, tema):
    f = mont(33, 800)
    w = int(spaced_w(texto, f, 1.5)) + 48
    d.rectangle([x, y, x + w, y + 55], fill=RED)
    spaced(d, (x + 24, y + 40), texto, f, WHITE, sp=1.5)
    # tema longo: reduz a fonte ate caber dentro da margem direita
    tx = x + w + 15
    for tam, sp in ((29, 2.2), (27, 1.6), (25, 1.2), (23, 0.8), (21, 0.5), (19, 0.3)):
        ft = mont(tam, 800)
        if tx + spaced_w(tema, ft, sp) <= W - 40: break
    spaced(d, (tx, y + 38), tema, ft, GOLD, sp=sp)

def pergunta(item, numero, tema, saida):
    im = fundo(); d = ImageDraw.Draw(im, 'RGBA')
    cabecalho(im, d)
    etiqueta(d, 70, 184, f'QUESTÃO {numero}', tema)
    # ajuste automatico de tamanho
    for fs, fa in ((50, 40), (46, 37), (42, 34), (38, 31), (34, 28)):
        fe, fal = mont(fs, 700), mont(fa, 500)
        le = wrap(item['enun'], fe, 940)
        lhe = int(fs * 1.24)
        y = 262 + len(le) * lhe + 16
        boxes = []
        for a in item['alts']:
            ls = wrap(a, fal, 940 - 190 - 30)
            lh = int(fa * 1.22)
            h = max(101, len(ls) * lh + 34)
            boxes.append((ls, lh, h))
        total = sum(b[2] for b in boxes) + 13 * 4
        if y + total <= 1170: break
    ys = 262
    for i, ln in enumerate(le):
        d.text((70, ys + i * lhe + fs), ln, font=fe, fill=WHITE, anchor='ls')
    y = 262 + len(le) * lhe + 16
    for i, (ls, lh, h) in enumerate(boxes):
        d.rounded_rectangle([70, y, 1010, y + h], 18, fill=(70, 135, 100, 62), outline=(125, 130, 62, 215), width=2)
        cy = y + h / 2
        d.ellipse([96, cy - 35, 166, cy + 35], fill=GOLD)
        d.text((131, cy + 1), 'ABCDE'[i], font=anton(52), fill=(12, 45, 29), anchor='mm')
        t0 = cy - len(ls) * lh / 2
        for k, ln in enumerate(ls):
            d.text((190, t0 + k * lh + lh * 0.78), ln, font=fal, fill=(242, 247, 244), anchor='ls')
        y += h + 13
    f = mont(38, 800)
    d.text((W / 2, 1210), 'COMENTE E SIGA @profjacsoel', font=f, fill=GOLD, anchor='mm')
    rodape(d)
    im.convert('RGB').save(saida, quality=93)

def resumir(txt, maxc=430):
    txt = re.sub(r'\s+', ' ', txt).strip()
    txt = re.sub(r'^Quest[aã]o adaptada[^.]*\.\s*', '', txt)
    if len(txt) <= maxc: return txt
    partes = re.split(r'(?<=[.!?])\s+', txt)
    out = ''
    for p in partes:
        if len(out) + len(p) + 1 > maxc and out: break
        out = (out + ' ' + p).strip()
    return out

def gabarito(item, rotulo, tema, saida, tag=None):
    im = fundo(); d = ImageDraw.Draw(im, 'RGBA')
    cabecalho(im, d)
    etiqueta(d, 70, 217, tag or f'GABARITO {rotulo}', tema)
    d.text((W / 2, 690), item['gab'], font=anton(440), fill=GOLD, anchor='ms')
    txt = resumir(item['com'])
    for fs in (38, 35, 32, 30):
        f = mont(fs, 500)
        ls = wrap(txt, f, 900)
        if len(ls) <= 8: break
    lh = int(fs * 1.45)
    y = 748
    for k, ln in enumerate(ls[:8]):
        d.text((W / 2, y + k * lh + fs), ln, font=f, fill=(242, 247, 244), anchor='ms')
    d.text((W / 2, 1218), 'SIGA @profjacsoel PARA MAIS QUESTÕES', font=mont(33, 800), fill=GOLD, anchor='mm')
    rodape(d)
    im.convert('RGB').save(saida, quality=93)

if __name__ == '__main__':
    item = json.load(open(sys.argv[1]))
    out, numero, tema = sys.argv[2], sys.argv[3], sys.argv[4]
    os.makedirs(out, exist_ok=True)
    pergunta(item, numero, tema, os.path.join(out, 'questao.jpg'))
    gabarito(item, numero, tema, os.path.join(out, 'gabarito.jpg'))
