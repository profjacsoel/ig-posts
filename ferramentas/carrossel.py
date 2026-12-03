# Uso: python3 carrossel.py slides.json pasta_saida
import json, sys, os, re, html as H
from playwright.sync_api import sync_playwright
slides = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
N = len(slides)
import base64
LOGO = ""
if os.path.exists("logo.jpg"):
    LOGO = "data:image/jpeg;base64," + base64.b64encode(open("logo.jpg","rb").read()).decode()
CSS = """
*{box-sizing:border-box}
body{margin:0;width:1080px;height:1350px;overflow:hidden;color:#fff;font-family:'Montserrat','Poppins',Arial,sans-serif;font-weight:700;
background:radial-gradient(ellipse at 80% 0%,#1d5c3c 0%,#0f3a25 45%,#08251a 100%);position:relative}
body:before{content:"";position:absolute;left:76px;top:128px;width:120px;height:6px;background:#e8b730;border-radius:3px}
.wrap{position:absolute;inset:150px 76px 150px 76px;display:flex;flex-direction:column;justify-content:center;gap:30px;z-index:2}
.top{position:absolute;z-index:3;top:42px;left:76px;right:76px;display:flex;justify-content:space-between;align-items:center;font-family:'Archivo Black','Montserrat';font-size:24px;letter-spacing:3px;color:#cfe3d7}
.pg{border:2px solid #e8b730;color:#e8b730;padding:4px 16px;border-radius:30px;font-size:24px}
.tag{align-self:flex-start;background:#d62828;color:#fff;font-family:'Archivo Black','Montserrat';font-size:34px;padding:10px 24px;border-radius:8px;letter-spacing:1px}
.kick{font-family:'Archivo Black','Montserrat';font-size:36px;color:#e8b730;letter-spacing:2px;text-transform:uppercase}
.tit{font-family:'Anton','Archivo Black',sans-serif;font-size:122px;line-height:1.02;text-transform:uppercase;letter-spacing:1px;text-shadow:0 4px 12px rgba(0,0,0,.35)}
.gold{color:#e8b730;text-shadow:none}
.mark{background:#e8b730;color:#0b2e1c;padding:4px 14px 0;display:inline-block;line-height:1.08;border-radius:6px;text-shadow:none}
.red{color:#ff5a4f;text-shadow:none}
.num{font-family:'Anton','Archivo Black',sans-serif;font-size:220px;line-height:.95;letter-spacing:2px;color:#e8b730}
.sub{font-family:'Archivo Black','Montserrat';font-size:44px;text-transform:uppercase;color:#fff;margin-top:-6px}
.txt{font-size:42px;line-height:1.35;color:#e3efe8;font-weight:600}
.txt .mark,.sub .mark,li .mark{padding:0 10px;line-height:1.25}
ul{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:18px}
li{font-size:40px;line-height:1.25;font-weight:700;background:rgba(255,255,255,.06);border-left:8px solid #e8b730;padding:18px 24px;border-radius:8px}
.foot{position:absolute;z-index:3;bottom:0;left:0;right:0;height:96px;display:flex;align-items:center;justify-content:center;background:#062016;border-top:4px solid #e8b730;
 font-family:'Archivo Black','Montserrat';font-size:30px;color:#fff;letter-spacing:1px}
.foot b{color:#e8b730;font-weight:400}
.fonte{position:absolute;z-index:3;left:76px;right:76px;bottom:116px;font-family:'Montserrat';font-weight:500;font-size:22px;color:#9fc2ad}
.swipe{position:absolute;z-index:3;right:76px;bottom:120px;font-family:'Archivo Black','Montserrat';font-size:26px;letter-spacing:2px;color:#e8b730}
.brand{display:flex;align-items:center;gap:16px}
.brand img{width:78px;height:78px;border-radius:50%;box-shadow:0 0 0 3px #e8b730}
body.escuro{background:radial-gradient(ellipse at 20% 0%,#16402b 0%,#0a1f15 45%,#040c08 100%)}
body.escuro .tit{color:#fff}
body.pergunta{background:radial-gradient(ellipse at 50% 30%,#1d5c3c 0%,#0f3a25 50%,#08251a 100%)}
body.pergunta .wrap{align-items:center;text-align:center}
body.pergunta .tag{align-self:center}
.slogan{align-self:flex-start;font-family:'Anton','Archivo Black';font-size:86px;line-height:1.12;text-transform:uppercase;white-space:nowrap;color:#fff;padding:6px 24px 2px;
 background:#e8b730;border-radius:8px;text-shadow:0 2px 0 #7a5a00,0 3px 10px rgba(0,0,0,.35)}
"""
def rich(s):
    s = H.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r'<span class="gold">\1</span>', s)   # **dourado**
    s = re.sub(r"==(.+?)==", r'<span class="mark">\1</span>', s)        # ==marca-texto==
    s = re.sub(r"!!(.+?)!!", r'<span class="red">\1</span>', s)         # !!vermelho!!
    return s
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":1080,"height":1350})
    for i, s in enumerate(slides, 1):
        body = ""
        if s.get("tag"):
            t = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]", "", s["tag"]).strip()
            body += f'<div class="tag">{H.escape(t)}</div>'
        if s.get("chamada"): body += f'<div class="kick">{rich(s["chamada"])}</div>'
        if s.get("titulo"):
            fs = s.get("tamanho") or (132 if len(re.sub(r"[*=!]","",s["titulo"]))<=34 else 100)
            body += f'<div class="tit" style="font-size:{fs}px">{rich(s["titulo"])}</div>'
        if s.get("numero"): body += f'<div class="num gold">{H.escape(s["numero"])}</div>'
        if s.get("legenda_numero"): body += f'<div class="sub">{rich(s["legenda_numero"])}</div>'
        if s.get("texto"): body += f'<div class="txt">{rich(s["texto"])}</div>'
        if s.get("itens"): body += "<ul>" + "".join(f"<li>{rich(x)}</li>" for x in s["itens"]) + "</ul>"
        if s.get("final"): body += '<div class="txt">Siga <span class="mark">@profjacsoel</span> e não perca nenhum concurso do Maranhão</div><div class="slogan">ESSE CONCURSO É NOSSO!</div>'
        extra = ""
        if i == 1 and N > 1: extra += '<div class="swipe">ARRASTA PARA O LADO &#10140;</div>'
        if s.get("fonte"): extra += f'<div class="fonte">Fonte: {H.escape(s["fonte"])}</div>'
        html = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body class="{s.get("estilo","")}"><div class="top"><span class="brand">{('<img src="'+LOGO+'">') if LOGO else ''}PROF. JACSOEL | CONCURSOS MA</span><span class="pg">{i}/{N}</span></div><div class="wrap">{body}</div>{extra}<div class="foot">LINK NA BIO&nbsp;&nbsp;|&nbsp;&nbsp;<b>professorjacsoel.com.br</b></div></body></html>'
        pg.set_content(html); pg.wait_for_timeout(300)
        pg.screenshot(path=f"{out}/slide_{i:02d}.png")
    b.close()
print("ok", N)
