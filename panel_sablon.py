"""Kadirli Gündem video panel şablonu (HTML/CSS ile, Playwright'ta şeffaf PNG olarak çizilir).
Üst kısım (0–PANEL_Y) şeffaf: video görünür. Alt kısım: profesyonel kırmızı haber paneli.
Kullanım: panel_png(baslik, ozet, kategori, cikti_png)"""
import html, tempfile
from pathlib import Path
from PIL import Image
import numpy as np

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "Kadirli Gundem logo beyaz.png"
W, H, PANEL_Y = 1080, 1920, 1060


def _ters_logo(path):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.crop(lg.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
    a = np.array(lg).astype(np.int32)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    kirmizi = (r > 120) & (g < 90) & (b < 90) & (al > 40)
    kol = np.where(kirmizi.any(axis=0))[0]
    kx = int(kol.min()) if len(kol) else lg.width
    sag = np.zeros(al.shape, bool); sag[:, kx:] = True
    beyaz = (r > 200) & (g > 200) & (b > 200)
    a[kirmizi] = [255, 255, 255, 255]
    a[sag & beyaz & (al > 0)] = [0, 0, 0, 0]
    Image.fromarray(a.astype(np.uint8), "RGBA").save(path)


def _halkalar():
    c = []
    for i, r in enumerate(range(140, 1300, 78)):
        op = 0.10 - i * 0.005
        if op <= 0.01:
            break
        c.append(f'<circle cx="1180" cy="880" r="{r}" fill="none" stroke="rgba(255,255,255,{op:.3f})" stroke-width="2"/>')
    return "".join(c)


def _desen_svg(desen, ph):
    import math, random
    rnd = random.Random(7)
    if desen == "halka":
        return f'{_desen_svg(desen, ph)}'
    if desen == "altigen":
        r = 46; hw = r * math.sqrt(3); out = []
        for row in range(-1, int(ph / (1.5 * r)) + 2):
            for col in range(-1, int(W / hw) + 2):
                cx = col * hw + (hw / 2 if row % 2 else 0); cy = row * 1.5 * r
                pts = " ".join(f"{cx + r * math.cos(math.radians(60 * k - 30)):.1f},{cy + r * math.sin(math.radians(60 * k - 30)):.1f}" for k in range(6))
                out.append(f'<polygon points="{pts}"/>')
        return (f'<svg class="h" width="{W}" height="{ph}"><defs><radialGradient id="m" cx="100%" cy="100%" r="95%">'
                f'<stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
                f'<mask id="mm"><rect width="100%" height="100%" fill="url(#m)"/></mask></defs>'
                f'<g mask="url(#mm)" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="2">{"".join(out)}</g></svg>')
    if desen == "kristal":
        cols, rows = 7, 6
        dx, dy = W / (cols - 1), ph / (rows - 1)
        P = [[(c * dx + (rnd.uniform(-.35, .35) * dx if 0 < c < cols - 1 else 0),
               r * dy + (rnd.uniform(-.35, .35) * dy if 0 < r < rows - 1 else 0)) for c in range(cols)] for r in range(rows)]
        tri = []
        for r in range(rows - 1):
            for c in range(cols - 1):
                a, b, cc, d = P[r][c], P[r][c + 1], P[r + 1][c], P[r + 1][c + 1]
                for t in ((a, b, d), (a, d, cc)):
                    cxm = sum(x for x, _ in t) / 3; cym = sum(y for _, y in t) / 3
                    k = (cxm / W) * 0.6 + (1 - cym / ph) * 0.4
                    renk = "255,255,255" if rnd.random() < .5 else "0,0,0"
                    op = 0.015 + 0.06 * k * rnd.uniform(.4, 1)
                    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in t)
                    tri.append(f'<polygon points="{pts}" fill="rgba({renk},{op:.3f})" stroke="rgba(255,255,255,.05)" stroke-width="1"/>')
        return f'<svg class="h" width="{W}" height="{ph}">{"".join(tri)}</svg>'
    if desen == "ipek":
        yol = []
        for i in range(34):
            t = i / 33
            y0 = ph * (0.35 + 0.55 * t); y1 = ph * (0.05 + 0.5 * t)
            d = (f"M -50 {y0:.0f} C {W*0.30:.0f} {y0 - 260 + 120*math.sin(i/4):.0f}, {W*0.55:.0f} {y1 + 300:.0f}, "
                 f"{W + 60} {y1:.0f}")
            op = 0.12 + 0.22 * math.sin(math.pi * t)
            yol.append(f'<path d="{d}" fill="none" stroke="url(#g)" stroke-opacity="{op:.3f}" stroke-width="2.5"/>')
        return (f'<svg class="h" width="{W}" height="{ph}"><defs><linearGradient id="g" x1="0" x2="1">'
                f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".55" stop-color="#fff"/>'
                f'<stop offset="1" stop-color="#ffb3bb"/></linearGradient></defs>{"".join(yol)}</svg>')
    return ""


def html_sablon(baslik, ozet, kategori, logo_uri, desen="ipek"):
    e = html.escape
    ph = H - PANEL_Y
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:M;src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf');font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{position:relative;font-family:M,'Inter',sans-serif;-webkit-font-smoothing:antialiased}}
.ustgolge{{position:absolute;left:0;top:0;width:100%;height:300px;background:linear-gradient(rgba(0,0,0,.45),transparent)}}
.gecis{{position:absolute;left:0;top:{PANEL_Y-260}px;width:100%;height:260px;background:linear-gradient(transparent,rgba(40,0,4,.55))}}
.panel{{position:absolute;left:0;top:{PANEL_Y}px;width:100%;height:{ph}px;overflow:hidden;
  background:linear-gradient(165deg,#d3132f 0%,#a80d1f 38%,#7a0815 72%,#4d040c 100%)}}
.panel .isik{{position:absolute;inset:0;background:radial-gradient(ellipse 900px 520px at 8% 0%,rgba(255,255,255,.20),transparent 70%)}}
.panel .doku{{position:absolute;inset:0;opacity:.55;background:repeating-linear-gradient(120deg,rgba(255,255,255,.045) 0 1px,transparent 1px 7px)}}
.panel svg.h{{position:absolute;left:0;top:0}}
.panel .grain{{position:absolute;inset:0;opacity:.18;mix-blend-mode:overlay}}
.panel .alt{{position:absolute;left:0;right:0;bottom:0;height:250px;
  background:linear-gradient(180deg,rgba(20,0,3,0) 0%,rgba(20,0,3,.55) 100%)}}
.ust-cizgi{{position:absolute;left:0;top:{PANEL_Y-4}px;width:100%;height:8px;
  background:linear-gradient(90deg,#fff 0%,#fff 18%,#ff3b4e 18%,#ff3b4e 100%);box-shadow:0 2px 18px rgba(0,0,0,.45)}}
.etiket{{position:absolute;left:96px;top:{PANEL_Y-46}px;height:84px;display:flex;align-items:center;gap:16px;
  padding:0 46px 0 30px;background:#fff;clip-path:polygon(0 0,100% 0,calc(100% - 22px) 100%,0 100%);
  box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.etiket .nokta{{width:18px;height:18px;border-radius:50%;background:#d3132f;box-shadow:0 0 0 6px rgba(211,19,47,.18)}}
.etiket span{{font-weight:800;font-size:38px;letter-spacing:2px;color:#a80d1f}}
.icerik{{position:absolute;left:96px;right:84px;top:{PANEL_Y+92}px}}
h1{{font-weight:800;font-size:78px;line-height:1.08;letter-spacing:-1px;color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.25)}}
.ayrac{{width:110px;height:7px;background:#fff;margin:34px 0 28px;border-radius:2px}}
p{{font-family:'Inter',M,sans-serif;font-weight:500;font-size:37px;line-height:1.42;color:rgba(255,255,255,.90)}}
.logo{{position:absolute;left:0;right:0;bottom:150px;display:flex;justify-content:center}}
.logo img{{width:400px}}
</style></head><body>
<div class="ustgolge"></div><div class="gecis"></div>
<div class="panel"><div class="isik"></div><div class="doku"></div>
{_desen_svg(desen, ph)}
<svg class="grain" width="{W}" height="{ph}"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .6 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>
<div class="alt"></div></div>
<div class="ust-cizgi"></div>
<div class="etiket"><div class="nokta"></div><span>{e(kategori.upper())}</span></div>
<div class="icerik"><h1>{e(baslik)}</h1>{'<div class="ayrac"></div><p>'+e(ozet)+'</p>' if ozet else ''}</div>
<div class="logo"><img src="{logo_uri}"></div>
</body></html>"""


def panel_png(baslik, ozet, kategori, cikti, desen="ipek"):
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "logo.png"; _ters_logo(lp)
        hp = Path(td) / "p.html"; hp.write_text(html_sablon(baslik, ozet, kategori, lp.as_uri(), desen), encoding="utf-8")
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.goto(hp.as_uri()); pg.wait_for_timeout(300)
            pg.screenshot(path=str(cikti), omit_background=True)
            b.close()
