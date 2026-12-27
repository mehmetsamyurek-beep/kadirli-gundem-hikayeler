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


def _desen_svg(desen, ph, pw=None):
    W = pw or 1080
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


# Biçimler (12 Ara 2026 kullanıcı kuralı): dikey 9:16, 34 (3:4), yatay 16:9.
# mx,my,mw,mh = medya (fotoğraf/video) alanı; px,py,pw,ph = kırmızı panel; o = yazı ölçeği
BICIMLER = {
    "dikey": dict(W=1080, H=1920, medya=(0, 0, 1080, 1060), panel=(0, 1060, 1080, 860), yon="alt", o=1.0),
    "34":    dict(W=1080, H=1440, medya=(0, 0, 1080, 760),  panel=(0, 760, 1080, 680),  yon="alt", o=0.80),
    "yatay": dict(W=1920, H=1080, medya=(0, 0, 1120, 1080), panel=(1120, 0, 800, 1080), yon="sag", o=0.80),
}


import re as _re

# Kullanıcı kuralı (14 Aralık 2026): "yaralı", "ölü", "kaza" kelimelerine (ve türevlerine)
# her zaman sansür (*) eklenir: yaralı→y*ralı, yaralandı→y*ralandı, kaza→k*za, ölü→ö*ü, öldü→ö*dü.
_SANSUR = _re.compile(r"\b(yaral\w*|kaza(?:da|dan|ya|yı|yla|sı|sına|sında|sından|sını|ları|lar|lara|larda|lardan|nın|dır)?\b|ölü\w*|öld\w*|ölm\w*|silah\w*|vurul\w*|vurar\w*|saldır\w*)", _re.IGNORECASE)


def sansur(metin):
    if not metin:
        return metin
    return _SANSUR.sub(lambda m: m.group(0)[0] + "*" + m.group(0)[2:], metin)


BASLIK_OLCEK = 1.0  # --baslik-olcek ile büyütülür (kullanıcı 'büyük puntolu başlık' isterse)


def html_sablon(baslik, ozet, kategori, logo_uri, desen="kristal", bicim="dikey", medya_uri=None):
    baslik, ozet = sansur(baslik), sansur(ozet)
    e = html.escape
    b = BICIMLER[bicim]
    W, H, o = b["W"], b["H"], b["o"]
    mx, my, mw, mh = b["medya"]
    px, py, pw, ph = b["panel"]
    alt = b["yon"] == "alt"
    pad = int(96 * o) if alt else 72
    if alt:
        cizgi = f"left:0;top:{py-4}px;width:{W}px;height:8px;background:linear-gradient(90deg,#fff 0%,#fff 18%,#ff3b4e 18%,#ff3b4e 100%)"
        etiket_pos = f"left:{pad}px;top:{py-int(46*o)}px"
        icerik_pos = f"left:{pad}px;right:{int(84*o)}px;top:{py+int(92*o)}px"
        gecis = f"left:0;top:{py-260}px;width:{W}px;height:260px;background:linear-gradient(transparent,rgba(40,0,4,.55))"
        logo_pos = f"left:{px}px;width:{pw}px;bottom:{int(150*o) if bicim=='dikey' else 56}px"
    else:
        cizgi = f"left:{px-4}px;top:0;width:8px;height:{H}px;background:linear-gradient(180deg,#fff 0%,#fff 18%,#ff3b4e 18%,#ff3b4e 100%)"
        etiket_pos = f"left:{px+pad}px;top:{120}px"
        icerik_pos = f"left:{px+pad}px;right:{64}px;top:{250}px"
        gecis = f"left:{px-260}px;top:0;width:260px;height:{H}px;background:linear-gradient(90deg,transparent,rgba(40,0,4,.55))"
        logo_pos = f"left:{px}px;width:{pw}px;bottom:70px"
    medya = (f'<img class="medya" src="{medya_uri}">' if medya_uri else "")
    bos = "" if medya_uri is not None else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:M;src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf');font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;background:transparent;overflow:hidden}}
body{{position:relative;font-family:M,'Inter',sans-serif;-webkit-font-smoothing:antialiased}}
.medya{{position:absolute;left:{mx}px;top:{my}px;width:{mw}px;height:{mh}px;object-fit:cover;object-position:center 30%}}
.ustgolge{{position:absolute;left:0;top:0;width:{mw if not alt else W}px;height:240px;background:linear-gradient(rgba(0,0,0,.40),transparent)}}
.gecis{{position:absolute;{gecis}}}
.panel{{position:absolute;left:{px}px;top:{py}px;width:{pw}px;height:{ph}px;overflow:hidden;
  background:linear-gradient(165deg,#d3132f 0%,#a80d1f 38%,#7a0815 72%,#4d040c 100%)}}
.panel .isik{{position:absolute;inset:0;background:radial-gradient(ellipse 900px 520px at 8% 0%,rgba(255,255,255,.20),transparent 70%)}}
.panel .doku{{position:absolute;inset:0;opacity:.55;background:repeating-linear-gradient(120deg,rgba(255,255,255,.045) 0 1px,transparent 1px 7px)}}
.panel svg.h{{position:absolute;left:0;top:0}}
.panel .grain{{position:absolute;inset:0;opacity:.18;mix-blend-mode:overlay}}
.panel .alt{{position:absolute;left:0;right:0;bottom:0;height:250px;background:linear-gradient(180deg,rgba(20,0,3,0) 0%,rgba(20,0,3,.55) 100%)}}
.cizgi{{position:absolute;{cizgi};box-shadow:0 2px 18px rgba(0,0,0,.45)}}
.etiket{{position:absolute;{etiket_pos};height:{int(84*o)}px;display:flex;align-items:center;gap:{int(16*o)}px;
  padding:0 {int(46*o)}px 0 {int(30*o)}px;background:#fff;clip-path:polygon(0 0,100% 0,calc(100% - {int(22*o)}px) 100%,0 100%);
  box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.etiket .nokta{{width:{int(18*o)}px;height:{int(18*o)}px;border-radius:50%;background:#d3132f;box-shadow:0 0 0 {int(6*o)}px rgba(211,19,47,.18)}}
.etiket span{{font-weight:800;font-size:{int(38*o)}px;letter-spacing:2px;color:#a80d1f}}
.icerik{{position:absolute;{icerik_pos}}}
h1{{font-weight:800;font-size:{int(78*o*BASLIK_OLCEK)}px;line-height:1.08;letter-spacing:-1px;color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.25)}}
.ayrac{{width:{int(110*o)}px;height:{max(5,int(7*o))}px;background:#fff;margin:{int(34*o)}px 0 {int(28*o)}px;border-radius:2px}}
p{{font-family:'Inter',M,sans-serif;font-weight:500;font-size:{int(37*o)}px;line-height:1.42;color:rgba(255,255,255,.90)}}
.logo{{position:absolute;{logo_pos};display:flex;justify-content:center}}
.logo img{{width:{int(400*o)}px}}
.bos{{position:absolute;left:{mx}px;top:{my}px;width:{mw}px;height:{mh}px;
  background:radial-gradient(ellipse at 50% 40%,#2a0a10 0%,#12040a 70%,#0a0206 100%)}}
.bos img{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:{int(mw*0.62)}px;opacity:.9}}
</style></head><body>
{medya}
<div class="ustgolge"></div><div class="gecis"></div>
<div class="panel"><div class="isik"></div><div class="doku"></div>
{_desen_svg(desen, ph, pw)}
<svg class="grain" width="{pw}" height="{ph}"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .6 0"/></filter><rect width="100%" height="100%" filter="url(#n)"/></svg>
<div class="alt"></div></div>
<div class="cizgi"></div>
<div class="etiket"><div class="nokta"></div><span>{e(kategori.upper())}</span></div>
<div class="icerik"><h1>{e(baslik)}</h1>{'<div class="ayrac"></div><p>'+e(ozet)+'</p>' if ozet else ''}</div>
<div class="logo"><img src="{logo_uri}"></div>
</body></html>"""


def _render(html_text, w, h, cikti, seffaf=True):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h})
        hp = Path(tempfile.mkdtemp()) / "p.html"; hp.write_text(html_text, encoding="utf-8")
        pg.goto(hp.as_uri()); pg.wait_for_timeout(350)
        pg.screenshot(path=str(cikti), omit_background=seffaf)
        b.close()


def _filigran(img, bicim):
    """Medya alanının ortasına %20 opak Kadirli Gündem filigranı."""
    b = BICIMLER[bicim]; mx, my, mw, mh = b["medya"]
    fl = Image.open(LOGO).convert("RGBA")
    fw = int(min(mw, 1080) * 0.46)
    fl = fl.resize((fw, int(fl.height * fw / fl.width)), Image.LANCZOS)
    fl.putalpha(fl.getchannel("A").point(lambda v: int(v * 0.20)))
    img.alpha_composite(fl, (mx + mw // 2 - fw // 2, my + mh // 2 + (60 if b["yon"] == "alt" else 0) - fl.height // 2))
    return img


def panel_png(baslik, ozet, kategori, cikti, desen="kristal", bicim="dikey"):
    """Video için şeffaf üst katman (medya alanı boş) + filigran."""
    b = BICIMLER[bicim]
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "logo.png"; _ters_logo(lp)
        _render(html_sablon(baslik, ozet, kategori, lp.as_uri(), desen, bicim), b["W"], b["H"], cikti)
    ov = Image.open(cikti).convert("RGBA")
    alt = Image.new("RGBA", ov.size, (0, 0, 0, 0))
    _filigran(alt, bicim); alt.alpha_composite(ov); alt.save(cikti)


def foto_kart(foto, baslik, ozet, kategori, cikti_jpg, desen="kristal", bicim="dikey"):
    """Fotoğraflı (veya foto=None ise fotoğrafsız) haber kartı, aynı şablonla. JPEG yazar."""
    b = BICIMLER[bicim]
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "logo.png"; _ters_logo(lp)
        if foto:
            fp = Path(td) / "foto.jpg"; Image.open(foto).convert("RGB").save(fp, quality=95)
            h = html_sablon(baslik, ozet, kategori, lp.as_uri(), desen, bicim, fp.as_uri())
        else:
            h = html_sablon(baslik, ozet, kategori, lp.as_uri(), desen, bicim)
            h = h.replace('<div class="ustgolge">', f'<div class="bos"><img src="{LOGO.as_uri()}"></div><div class="ustgolge">', 1)
        png = Path(td) / "k.png"
        _render(h, b["W"], b["H"], png, seffaf=False)
        img = Image.open(png).convert("RGBA")
        if foto:
            _filigran(img, bicim)
        img.convert("RGB").save(cikti_jpg, quality=93)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Kadirli Gündem kristal panel şablonuyla fotoğraflı/fotoğrafsız kart")
    ap.add_argument("cikti"); ap.add_argument("--foto", default=None)
    ap.add_argument("--baslik", required=True); ap.add_argument("--ozet", default="")
    ap.add_argument("--kategori", default="GÜNDEM"); ap.add_argument("--bicim", default="dikey", choices=list(BICIMLER))
    ap.add_argument("--desen", default="kristal")
    ap.add_argument("--baslik-olcek", type=float, default=1.0, help="Başlık puntosu çarpanı (ör. 1.4 = büyük punto)")
    ap.add_argument("--tam", action="store_true", help="Fotoğraf kırpılmadan tümüyle görünür: medya alanı fotoğrafın oranına göre ayarlanır, panel altına kayar (yalnızca alt panelli biçimler)")
    a = ap.parse_args()
    if a.tam and a.foto and BICIMLER[a.bicim]["yon"] == "alt":
        b = dict(BICIMLER[a.bicim]); fw, fh = Image.open(a.foto).size
        mh = min(round(b["W"] * fh / fw), b["H"] - 520)
        b["medya"] = (0, 0, b["W"], mh); b["panel"] = (0, mh, b["W"], b["H"] - mh)
        BICIMLER[a.bicim] = b
    BASLIK_OLCEK = a.baslik_olcek
    foto_kart(a.foto, a.baslik, a.ozet, a.kategori, a.cikti, a.desen, a.bicim)
    print(a.cikti, "hazır")
