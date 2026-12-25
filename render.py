"""Kadirli Gündem günlük hikâye tasarımları (1080x1920) -> JPEG"""
import json, sys, pathlib
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).parent
_logo = BASE / "assets" / "Kadirli Gundem logo renkli.png"
if not _logo.exists(): _logo = BASE / "Kadirli Gundem logo renkli.png"
LOGO = _logo.as_uri()
DATA_FILE = BASE / (sys.argv[1] if len(sys.argv) > 1 else "data.json")

COMMON_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden}
body{font-family:'Montserrat',sans-serif;-webkit-font-smoothing:antialiased;position:relative}
.logo{position:absolute;top:96px;left:50%;transform:translateX(-50%);width:560px;filter:drop-shadow(0 18px 30px rgba(0,0,0,.35))}
.foot{position:absolute;bottom:86px;left:0;right:0;text-align:center;font-weight:700;letter-spacing:6px;font-size:24px}
.foot b{font-weight:900;letter-spacing:2px;font-size:30px;display:block;margin-bottom:16px}
.loc{display:inline-flex;align-items:center;gap:8px;background:#fff;color:#001630;border-radius:14px;padding:10px 20px 10px 14px;font-weight:800;font-size:22px;letter-spacing:1.5px;box-shadow:0 8px 20px rgba(0,0,0,.18)}
.grain{position:absolute;inset:0;opacity:.07;pointer-events:none;
 background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>")}
"""

# ---------- weather icons (original SVG) ----------
def icon(kind, size=120, light=False):
    sun = '<circle cx="46" cy="44" r="20" fill="#FFC53D"/>' + "".join(
        f'<rect x="44" y="6" width="4" height="12" rx="2" fill="#FFC53D" transform="rotate({a} 46 44)"/>' for a in range(0, 360, 45))
    cloud = '<path d="M30 92h52a20 20 0 0 0 0-40 28 28 0 0 0-53-6A22 22 0 0 0 30 92z" fill="%s"/>' % ("#C3D0E3" if light else "#fff")
    cloud_g = '<path d="M30 92h52a20 20 0 0 0 0-40 28 28 0 0 0-53-6A22 22 0 0 0 30 92z" fill="#DCE6F5"/>'
    drops = "".join(f'<path d="M{x} 100 l-5 12" stroke="#5AB0FF" stroke-width="6" stroke-linecap="round"/>' for x in (44, 62, 80))
    body = {"clear": sun.replace('cx="46" cy="44"', 'cx="60" cy="60"').replace("46 44", "60 60").replace('x="44" y="6"', 'x="58" y="22"'),
            "partly": sun + cloud,
            "cloudy": cloud_g,
            "drizzle": sun + cloud + drops,
            "rain": cloud_g + drops,
            "storm": cloud_g + '<path d="M64 86 L52 104 H62 L56 118 L74 97 H64 L70 86 Z" fill="#FFC53D"/>' + '<path d="M38 98 l-5 12" stroke="#5AB0FF" stroke-width="6" stroke-linecap="round"/><path d="M88 98 l-5 12" stroke="#5AB0FF" stroke-width="6" stroke-linecap="round"/>'}[kind]
    return f'<svg viewBox="0 0 120 120" width="{size}" height="{size}">{body}</svg>'

def weather_html(d):
    w = d["weather"]
    st = d.get("style", {})
    wtop = st.get("weather_top", "#1c4c9c"); wglow = st.get("weather_glow", "rgba(200,16,26,.55)")
    days = "".join(f"""
      <div class="day"><div class="dn">{x['day']}</div>{icon(x['icon'],110,True)}
        <div class="dt"><span>{x['hi']}°</span> / {x['lo']}°</div></div>""" for x in w["next"])
    return f"""<html><head><style>{COMMON_CSS}
body{{background:radial-gradient(120% 70% at 85% 8%,{wtop} 0%,#0a2a5e 38%,#001630 75%);color:#fff}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;left:-420px;bottom:-260px;background:radial-gradient(circle,{wglow},transparent 65%)}}
.arc{{position:absolute;width:1500px;height:1500px;border-radius:50%;border:2px solid rgba(255,255,255,.08);left:-210px;top:330px}}
.arc2{{width:1240px;height:1240px;left:-80px;top:460px;border-color:rgba(255,255,255,.05)}}
.tag{{position:absolute;top:400px;left:90px;display:flex;align-items:center;gap:22px}}
.pill{{background:#C8101A;padding:14px 30px;border-radius:40px;font-weight:900;font-size:30px;letter-spacing:5px}}
.date{{font-weight:600;font-size:30px;letter-spacing:3px;opacity:.85}}
.main{{position:absolute;top:500px;left:90px;right:90px;display:flex;align-items:center;justify-content:space-between}}
.temp{{font-weight:900;font-size:330px;line-height:1;letter-spacing:-14px}}
.temp sup{{font-size:150px;vertical-align:top;position:relative;top:30px;letter-spacing:0}}
.cond{{position:absolute;top:880px;left:90px;font-weight:800;font-size:58px}}
.cond small{{display:block;font-weight:500;font-size:32px;opacity:.75;margin-top:12px}}
.stats{{position:absolute;top:1060px;left:90px;right:90px;display:grid;grid-template-columns:repeat(3,1fr);gap:22px}}
.st{{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);border-radius:30px;padding:30px 26px}}
.st .k{{font-size:23px;font-weight:700;letter-spacing:3px;opacity:.7}}
.st .v{{font-size:54px;font-weight:900;margin-top:10px}}
.next{{position:absolute;top:1290px;left:90px;right:90px;background:#fff;color:#001630;border-radius:40px;padding:34px 20px;display:grid;grid-template-columns:repeat(3,1fr);box-shadow:0 30px 60px rgba(0,0,0,.35)}}
.day{{text-align:center;border-right:2px solid #E6EBF3}} .day:last-child{{border:0}}
.dn{{font-weight:800;font-size:30px;letter-spacing:2px;color:#C8101A}}
.dt{{font-weight:600;font-size:34px;opacity:.8}} .dt span{{font-weight:900;opacity:1}}
.foot{{color:#fff}} .foot span{{opacity:.6}}
</style></head><body>
<div class="arc"></div><div class="arc arc2"></div><div class="glow"></div><div class="grain"></div>
<img class="logo" src="{LOGO}">
<div class="tag"><div class="pill">HAVA DURUMU</div><div class="date">{d['date_long']}</div></div>
<div class="main"><div class="temp">{w['hi']}<sup>°</sup></div>{icon(w['icon'],380)}</div>
<div class="cond">{w['cond']}<small>{w['cond_note']}</small></div>
<div class="stats">
 <div class="st"><div class="k">EN DÜŞÜK</div><div class="v">{w['lo']}°</div></div>
 <div class="st"><div class="k">YAĞIŞ</div><div class="v">%{w['rain']}</div></div>
 <div class="st"><div class="k">RÜZGÂR</div><div class="v">{w['wind']}<span style="font-size:26px;font-weight:700"> km/s</span></div></div>
</div>
<div class="next">{days}</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

PIN_SVG = '<svg width="30" height="30" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>'
PHONE_SVG = '<svg width="40" height="40" viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="#FF3B45"/></svg>'

def pharmacy_multi_body(p):
    items = "".join(f"""<div class="ph-item">
  <h3>{x['name']}</h3>
  <div class="row2"><div class="ic2">{PIN_SVG}</div><div>{x['address']}</div></div>
  <div class="phone2">{PHONE_SVG}{x['phone']}</div>
</div>""" for x in p["list"])
    return f"""<div class="card multi">
 <div class="lbl">BU GECE AÇIK · {len(p['list'])} ECZANE</div>
 {items}
 <div class="time"><span>Başlangıç: <b>{p['from']}</b></span><span>Bitiş: <b>{p['to']}</b></span></div>
</div>"""

MULTI_CSS = """
.badge{top:370px;width:140px;height:140px;border-radius:38px}
.badge svg{width:84px;height:84px}
.title{top:545px}
.title h1{font-size:84px}
.title p{margin-top:16px}
.card.multi{top:820px;padding:44px 50px 38px}
.ph-item{padding:22px 0 24px;border-bottom:2px dashed #E3E8F0}
.ph-item:last-of-type{border-bottom:0}
.ph-item h3{font-weight:900;font-size:58px;letter-spacing:-1px;line-height:1.05;margin-bottom:14px}
.row2{display:flex;gap:18px;align-items:flex-start;font-size:27px;font-weight:600;line-height:1.32;margin-bottom:16px}
.ic2{flex:0 0 50px;height:50px;border-radius:16px;background:#EEF2F8;display:flex;align-items:center;justify-content:center}
.phone2{display:inline-flex;align-items:center;gap:16px;background:#001630;color:#fff;border-radius:24px;padding:16px 28px;font-weight:900;font-size:42px;letter-spacing:1px}
.card.multi .time{margin-top:18px}
"""

def pharmacy_html(d):
    p = d["pharmacy"]
    multi = "list" in p
    extra_css = MULTI_CSS if multi else ""
    if multi and sum(len(x.get("address", "")) for x in p["list"]) > 150:  # uzun adresli çoklu liste: düzeni yukarı al
        extra_css += ".badge{top:340px}.title{top:505px}.card.multi{top:765px}"
    if not multi and (len(p.get("address", "")) > 85 or (len(p.get("address", "")) > 60 and len(p.get("name", "")) > 14)):  # uzun adres ya da iki satırlık ad + üç satır adres: tek eczane kartını sıkılaştır
        extra_css = ".card{top:930px;padding:54px 60px 48px}.card h2{font-size:76px;margin:14px 0 26px}.row{font-size:30px;margin-bottom:22px}.phone{padding:26px 34px;font-size:52px}.time{margin-top:26px}"
    card_html = pharmacy_multi_body(p) if multi else f"""<div class="card">
 <div class="lbl">BU GECE AÇIK</div>
 <h2>{p['name']}</h2>
 <div class="row"><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg></div><div>{p['address']}</div></div>
 <div class="phone"><svg width="52" height="52" viewBox="0 0 24 24"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z" fill="#FF3B45"/></svg>{p['phone']}</div>
 <div class="time"><span>Başlangıç: <b>{p['from']}</b></span><span>Bitiş: <b>{p['to']}</b></span></div>
</div>"""
    return f"""<html><head><style>{COMMON_CSS}
body{{background:#F3F5F9;color:#001630}}
.red{{position:absolute;inset:0 0 auto 0;height:1060px;background:linear-gradient(160deg,#E0141F 0%,#B80000 60%,#8E0008 100%);clip-path:polygon(0 0,100% 0,100% 82%,0 100%)}}
.cross{{position:absolute;opacity:.09}}
.cross:before,.cross:after{{content:'';position:absolute;background:#fff;border-radius:18px}}
.c1{{width:520px;height:520px;right:-120px;top:300px}} .c2{{width:240px;height:240px;left:-60px;top:640px}}
.cross:before{{left:33%;width:34%;height:100%}} .cross:after{{top:33%;height:34%;width:100%}}
.badge{{position:absolute;top:420px;left:50%;transform:translateX(-50%);width:170px;height:170px;border-radius:44px;background:#fff;box-shadow:0 20px 50px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center}}
.title{{position:absolute;top:640px;left:0;right:0;text-align:center;color:#fff}}
.title h1{{font-weight:900;font-size:96px;letter-spacing:4px;line-height:1}}
.title p{{font-weight:600;font-size:32px;letter-spacing:4px;margin-top:22px;opacity:.9}}
.card{{position:absolute;top:960px;left:70px;right:70px;background:#fff;border-radius:44px;padding:64px 60px 56px;box-shadow:0 40px 80px rgba(0,22,48,.18)}}
.card .lbl{{font-weight:800;font-size:24px;letter-spacing:6px;color:#C8101A}}
.card h2{{font-weight:900;font-size:84px;line-height:1.02;margin:16px 0 34px;letter-spacing:-1px}}
.row{{display:flex;gap:24px;align-items:flex-start;font-size:34px;font-weight:600;line-height:1.35;margin-bottom:28px}}
.ic{{flex:0 0 64px;height:64px;border-radius:20px;background:#EEF2F8;display:flex;align-items:center;justify-content:center}}
.phone{{margin-top:14px;background:#001630;color:#fff;border-radius:30px;padding:30px 36px;display:flex;align-items:center;gap:24px;font-weight:900;font-size:56px;letter-spacing:1px}}
.time{{display:flex;justify-content:space-between;margin-top:30px;font-weight:700;font-size:28px;color:#4A5A75}}
.time b{{color:#001630;font-weight:900}}
.note{{position:absolute;top:1668px;left:110px;right:110px;text-align:center;font-weight:600;font-size:25px;color:#6B7890}}
.foot{{color:#001630;bottom:52px}} .foot span{{opacity:.55}}
{extra_css}</style></head><body>
<div class="red"></div><div class="cross c1"></div><div class="cross c2"></div><div class="grain"></div>
<img class="logo" src="{LOGO}">
<div class="badge"><svg width="100" height="100" viewBox="0 0 100 100"><rect x="34" y="6" width="32" height="88" rx="9" fill="#C8101A"/><rect x="6" y="34" width="88" height="32" rx="9" fill="#C8101A"/></svg></div>
<div class="title"><h1>NÖBETÇİ<br>ECZANE</h1><p>{d['date_long']}</p></div>
{card_html}
<div class="note">Gitmeden önce eczaneyi arayarak açık olduğunu teyit etmeniz önerilir.</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

def fx_html(d):
    f = d["fx"]
    fglow = d.get("style", {}).get("fx_glow", "rgba(200,16,26,.35)")
    def badge(sym, gold=False):
        bg = "linear-gradient(145deg,#F6DB8A,#C9962B)" if gold else "rgba(255,255,255,.1)"
        col = "#3A2600" if gold else "#fff"
        return f'<div class="bd" style="background:{bg};color:{col}">{sym}</div>'
    rows = "".join(f"""<div class="r{' g' if x['gold'] else ''}">{badge(x['sym'],x['gold'])}
      <div class="nm"><b>{x['name']}</b><span>{x['sub']}</span></div><div class="val">{x['val']}<i>₺</i></div></div>""" for x in f["items"])
    return f"""<html><head><style>{COMMON_CSS}
body{{background:linear-gradient(175deg,#0B1E3F 0%,#06112A 45%,#03070F 100%);color:#fff}}
.ring{{position:absolute;border-radius:50%;border:2px solid rgba(233,196,106,.16)}}
.r1{{width:1100px;height:1100px;right:-620px;top:-200px}} .r2{{width:800px;height:800px;right:-470px;top:-50px;border-color:rgba(233,196,106,.1)}}
.glow{{position:absolute;width:800px;height:800px;left:-360px;top:900px;border-radius:50%;background:radial-gradient(circle,{fglow},transparent 65%)}}
.head{{position:absolute;top:400px;left:90px}}
.head .k{{font-weight:800;font-size:28px;letter-spacing:8px;color:#E9C46A}}
.head h1{{font-weight:900;font-size:118px;line-height:.95;margin-top:16px;letter-spacing:-2px}}
.head h1 em{{font-style:normal;background:linear-gradient(90deg,#F6DB8A,#C9962B);-webkit-background-clip:text;color:transparent}}
.head p{{font-weight:600;font-size:28px;margin-top:26px;opacity:.7;letter-spacing:2px}}
.list{{position:absolute;top:790px;left:70px;right:70px;display:flex;flex-direction:column;gap:18px}}
.r{{display:flex;align-items:center;gap:30px;padding:26px 38px;border-radius:34px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1)}}
.r.g{{background:linear-gradient(90deg,rgba(233,196,106,.16),rgba(233,196,106,.04));border-color:rgba(233,196,106,.35)}}
.bd{{flex:0 0 100px;height:100px;border-radius:30px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:44px}}
.nm{{flex:1}} .nm b{{display:block;font-weight:900;font-size:42px}} .nm span{{font-weight:600;font-size:24px;opacity:.6;letter-spacing:2px}}
.val{{font-weight:900;font-size:66px;letter-spacing:-1px}} .val i{{font-style:normal;font-weight:700;font-size:40px;margin-left:8px;opacity:.75}}
.r.g .val{{color:#F6DB8A}}
.src{{position:absolute;top:1668px;left:90px;right:90px;text-align:center;font-size:23px;font-weight:600;opacity:.5}}
.foot{{color:#fff;bottom:56px}} .foot span{{opacity:.55}}
</style></head><body>
<div class="ring r1"></div><div class="ring r2"></div><div class="glow"></div><div class="grain"></div>
<img class="logo" src="{LOGO}">
<div class="head"><div class="k">GÜNÜN PİYASASI</div><h1>Döviz &amp;<br><em>Altın</em></h1><p>{d['date_long']} · {f['time']}</p></div>
<div class="list">{rows}</div>
<div class="src">Serbest piyasa satış fiyatlarıdır, bilgilendirme amaçlıdır.</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

POST_CSS = '''
html,body{width:1080px;height:1350px}
.ph{height:760px}
.frame{top:190px;left:150px;right:150px}
.cat{top:690px;left:60px;font-size:24px;padding:10px 22px}
.body{top:760px;left:60px;right:60px}
.body h1{font-size:60px}
.body p{margin-top:20px;font-size:29px;line-height:1.38}
.src{bottom:165px;left:60px;right:60px;font-size:21px;padding-top:16px}
.foot{bottom:30px}
'''

def haber_html(d):
    h = d["haber"]
    foto = h.get("foto")
    if foto:
        u = pathlib.Path(foto).resolve().as_uri()
        top = f'''<div class="ph" style="background-image:url('{u}');filter:blur(40px) brightness(.55);transform:scale(1.15)"></div>
        <div class="frame"><img src="{u}"></div>
'''
    else:
        ICONS = {
          "teleferik": '<svg width="520" height="420" viewBox="0 0 260 210"><path d="M0 40 L260 10" stroke="rgba(255,255,255,.55)" stroke-width="3"/><path d="M0 52 L260 22" stroke="rgba(255,255,255,.3)" stroke-width="2"/><rect x="120" y="22" width="6" height="40" fill="rgba(255,255,255,.7)"/><rect x="85" y="60" width="76" height="70" rx="14" fill="#fff"/><rect x="95" y="72" width="24" height="26" rx="5" fill="#1c4c9c"/><rect x="127" y="72" width="24" height="26" rx="5" fill="#1c4c9c"/><rect x="85" y="112" width="76" height="8" fill="#C8101A"/><path d="M0 210 L70 140 L120 180 L190 100 L260 170 L260 210Z" fill="rgba(255,255,255,.12)"/><path d="M175 116 L190 100 L205 116 Z" fill="rgba(255,255,255,.5)"/></svg>',
          "yagmur": '<svg width="460" height="420" viewBox="0 0 230 210"><path d="M50 110h120a32 32 0 0 0 0-64 46 46 0 0 0-88-10A36 36 0 0 0 50 110z" fill="#fff"/>' + "".join(f'<path d="M{x} {y} l-10 22" stroke="#5AB0FF" stroke-width="8" stroke-linecap="round"/>' for x,y in ((70,128),(105,128),(140,128),(175,128),(88,165),(123,165),(158,165))) + '<ellipse cx="115" cy="205" rx="90" ry="8" fill="rgba(90,176,255,.35)"/></svg>',
          "el": '<svg width="440" height="440" viewBox="0 0 220 220"><rect x="20" y="20" width="180" height="180" rx="18" fill="#7a5230"/><rect x="34" y="34" width="152" height="152" rx="10" fill="#9b6b3f"/>' + "".join(f'<circle cx="{110+60*__import__("math").cos(a*0.7854)}" cy="{110+60*__import__("math").sin(a*0.7854)}" r="5" fill="#eee"/>' for a in range(8)) + '<circle cx="110" cy="110" r="5" fill="#eee"/>' + "".join(f'<line x1="110" y1="110" x2="{110+60*__import__("math").cos(a*0.7854)}" y2="{110+60*__import__("math").sin(a*0.7854)}" stroke="{c}" stroke-width="3"/>' for a,c in zip(range(8),["#FF4D5A","#FFC53D","#5AB0FF","#7CE38B","#FF4D5A","#FFC53D","#5AB0FF","#7CE38B"])) + '<polygon points="110,50 162,80 162,140 110,170 58,140 58,80" fill="none" stroke="#FFC53D" stroke-width="3"/></svg>',
          "mandalina": '<svg width="460" height="440" viewBox="0 0 230 220"><circle cx="90" cy="125" r="62" fill="#FF8A1F"/><circle cx="150" cy="140" r="50" fill="#FFA53D"/><path d="M90 63 q10 -30 40 -34 q-8 28 -40 34z" fill="#3BB273"/><path d="M150 90 q-4 -24 18 -34 q4 22 -18 34z" fill="#2E9A60"/><circle cx="70" cy="105" r="10" fill="rgba(255,255,255,.35)"/><rect x="168" y="150" width="44" height="62" rx="8" fill="rgba(255,255,255,.85)"/><rect x="172" y="170" width="36" height="38" rx="5" fill="#FFA53D"/></svg>',
          "kar": '<svg width="560" height="420" viewBox="0 0 280 210"><path d="M0 210 L95 70 L135 120 L180 50 L280 210Z" fill="rgba(255,255,255,.18)"/><path d="M180 50 L205 90 L192 84 L180 96 L168 84 L156 90Z" fill="#fff"/><path d="M95 70 L115 100 L103 95 L95 104 L86 94 L76 98Z" fill="#fff"/><ellipse cx="140" cy="120" rx="120" ry="18" fill="rgba(255,255,255,.18)"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff"/>' for x,y,r in ((40,30,5),(80,15,4),(230,30,5),(260,70,4),(30,90,4),(130,25,4),(250,120,3),(20,140,3))) + '</svg>',
          "zeytin": '<svg width="460" height="440" viewBox="0 0 230 220"><path d="M115 20 q-6 90 0 190" stroke="#8a6a3a" stroke-width="7" fill="none"/>' + "".join(f'<ellipse cx="{x}" cy="{y}" rx="34" ry="11" transform="rotate({a} {x} {y})" fill="#7CB36A"/>' for x,y,a in ((85,60,-30),(145,80,30),(82,115,-30),(148,140,30),(88,170,-30))) + "".join(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="17" fill="#3d2f4f"/>' for x,y in ((125,100),(103,145),(130,180))) + '</svg>',
          "duyuru": '<svg width="460" height="420" viewBox="0 0 230 210"><path d="M40 85 h40 l80 -45 v130 l-80 -45 h-40z" fill="#fff"/><rect x="40" y="85" width="40" height="40" fill="#C8101A"/><path d="M60 125 l14 50 h22 l-12 -50z" fill="rgba(255,255,255,.7)"/>' + "".join(f'<path d="M178 {y} q14 0 22 {d}" stroke="#FFC53D" stroke-width="7" fill="none" stroke-linecap="round"/>' for y,d in ((80,-14),(105,0),(130,14))) + '</svg>',
        }
        ikon = ICONS.get(h.get("ikon"), "")
        tone = h.get("ton", "#1c4c9c")
        top = f'''<div class="ph noph" style="background:radial-gradient(90% 60% at 70% 30%,{tone},#001630)"><div style="margin-top:120px;filter:drop-shadow(0 30px 40px rgba(0,0,0,.35))">{ikon}</div></div>'''
    return f"""<html><head><style>{COMMON_CSS}
body{{background:#001630;color:#fff}}
.ph{{position:absolute;top:0;left:0;right:0;height:1060px;background-size:cover;background-position:center}}
.ph:after{{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,22,48,.55) 0%,rgba(0,22,48,0) 30%,rgba(0,22,48,0) 55%,#001630 100%)}}
.noph{{background:radial-gradient(90% 60% at 70% 30%,#1c4c9c,#001630);display:flex;align-items:center;justify-content:center}}
.frame{{position:absolute;top:300px;left:40px;right:40px;border-radius:28px;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.5);border:3px solid rgba(255,255,255,.9);z-index:2}}
.frame img{{display:block;width:100%;height:auto}}
.phcap{{position:absolute;top:880px;right:56px;font-size:20px;font-weight:600;opacity:.8;z-index:2}}
.cat{{position:absolute;top:1010px;left:70px;background:#C8101A;padding:14px 28px;border-radius:12px;font-weight:900;font-size:28px;letter-spacing:4px;z-index:3}}
.body{{position:absolute;top:1100px;left:70px;right:70px}}
.body h1{{font-weight:900;font-size:68px;line-height:1.08;letter-spacing:-1px}}
.body p{{margin-top:30px;font-weight:500;font-size:34px;line-height:1.42;opacity:.88}}
.src{{position:absolute;bottom:250px;left:70px;right:70px;display:flex;justify-content:space-between;font-weight:700;font-size:24px;letter-spacing:2px;opacity:.7;border-top:2px solid rgba(255,255,255,.15);padding-top:24px}}
.foot{{color:#fff;bottom:60px}}
{POST_CSS if d.get('format') == 'post' else ''}
</style></head><body>
{top}<div class="grain"></div>
<img class="logo" src="{LOGO}" style="width:{'340px;top:40px' if d.get('format') == 'post' else '440px;top:70px'}">
<div class="cat">{h['kategori']}</div>
<div class="body"><h1>{h['baslik']}</h1><p>{h['ozet']}</p></div>
<div class="src"><span>{('KAYNAK: ' + h['kaynak'].upper()) if h.get('kaynak') else ''}</span><span>{d['date_long']}</span></div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>{h.get('konum','KADİRLİ, OSMANİYE')}</div></div>
</body></html>"""

def deprem_html(d):
    q = d["deprem"]
    rows = "".join(f'<div class="kv"><span>{k}</span><b>{v}</b></div>' for k,v in q["bilgiler"])
    return f"""<html><head><style>{COMMON_CSS}
body{{background:#0b0b10;color:#fff}}
.bg{{position:absolute;inset:0;background:radial-gradient(70% 45% at 50% 38%,rgba(200,16,26,.55),transparent 70%),linear-gradient(180deg,#140409,#0b0b10 60%)}}
.ring{{position:absolute;left:50%;top:700px;border:3px solid rgba(255,70,80,.35);border-radius:50%;transform:translate(-50%,-50%)}}
.bar{{position:absolute;top:0;left:0;right:0;height:14px;background:repeating-linear-gradient(45deg,#C8101A 0 30px,#FFC53D 30px 60px)}}
.sd{{position:absolute;top:330px;left:50%;transform:translateX(-50%);background:#C8101A;padding:16px 40px;border-radius:14px;font-weight:900;font-size:40px;letter-spacing:8px;box-shadow:0 0 60px rgba(200,16,26,.7)}}
.wave{{position:absolute;top:430px;left:0;right:0;text-align:center}}
.mag{{position:absolute;top:470px;left:0;right:0;text-align:center;font-weight:900;font-size:300px;line-height:1;letter-spacing:-8px;text-shadow:0 0 80px rgba(255,60,70,.6)}}
.magl{{position:absolute;top:790px;left:0;right:0;text-align:center;font-weight:800;font-size:34px;letter-spacing:10px;color:#FF6B74}}
.yer{{position:absolute;top:870px;left:60px;right:60px;text-align:center;font-weight:900;font-size:76px;line-height:1.05}}
.yer small{{display:block;font-size:36px;font-weight:600;opacity:.8;margin-top:14px;letter-spacing:2px}}
.box{{position:absolute;top:1110px;left:60px;right:60px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:30px;padding:16px 40px}}
.kv{{display:flex;justify-content:space-between;padding:20px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:32px}}
.kv:last-child{{border:0}} .kv span{{opacity:.7;font-weight:600}} .kv b{{font-weight:800;text-align:right;max-width:62%}}
.note{{position:absolute;top:1590px;left:80px;right:80px;text-align:center;font-size:25px;font-weight:600;opacity:.75;line-height:1.4}}
.foot{{color:#fff;bottom:56px}}
</style></head><body>
<div class="bg"></div><div class="bar"></div>
<div class="ring" style="width:620px;height:620px"></div><div class="ring" style="width:860px;height:860px;opacity:.6"></div><div class="ring" style="width:1100px;height:1100px;opacity:.3"></div>
<div class="grain"></div>
<img class="logo" src="{LOGO}" style="width:460px;top:90px">
<div class="sd">SON DAKİKA</div>
<div class="mag">{q['buyukluk']}</div>
<div class="magl">BÜYÜKLÜĞÜNDE DEPREM</div>
<div class="yer">{q['yer']}<small>{q['alt']}</small></div>
<div class="box">{rows}</div>
<div class="note">{q['not']}</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

UYARI_RENK = {"sari": ("#FFC531", "#1a1300", "SARI KODLU UYARI"),
              "turuncu": ("#FF8A1F", "#1a0a00", "TURUNCU KODLU UYARI"),
              "kirmizi": ("#E5141F", "#ffffff", "KIRMIZI KODLU UYARI")}
UYARI_IKON = {
 "wind": '<svg viewBox="0 0 120 120" width="230" height="230"><g fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"><path d="M10 46h62a14 14 0 1 0-14-14"/><path d="M10 66h86a14 14 0 1 1-14 14"/><path d="M10 86h44"/></g></svg>',
 "rain": '<svg viewBox="0 0 120 120" width="230" height="230"><path d="M30 78h52a20 20 0 0 0 0-40 28 28 0 0 0-53-6A22 22 0 0 0 30 78z" fill="#fff"/><g stroke="#5AB0FF" stroke-width="7" stroke-linecap="round"><path d="M42 90l-6 14"/><path d="M62 90l-6 14"/><path d="M82 90l-6 14"/></g></svg>',
 "snow": '<svg viewBox="0 0 120 120" width="230" height="230"><path d="M30 74h52a20 20 0 0 0 0-40 28 28 0 0 0-53-6A22 22 0 0 0 30 74z" fill="#fff"/><g fill="#BFE3FF"><circle cx="40" cy="94" r="6"/><circle cx="60" cy="104" r="6"/><circle cx="80" cy="94" r="6"/></g></svg>',
 "storm": '<svg viewBox="0 0 120 120" width="230" height="230"><path d="M30 74h52a20 20 0 0 0 0-40 28 28 0 0 0-53-6A22 22 0 0 0 30 74z" fill="#fff"/><path d="M64 70 L50 92 H62 L54 112 L76 86 H64 L72 70 Z" fill="#FFC531"/></svg>',
 "fog": '<svg viewBox="0 0 120 120" width="230" height="230"><g stroke="#fff" stroke-width="9" stroke-linecap="round"><path d="M16 40h88"/><path d="M26 60h68"/><path d="M16 80h88"/></g></svg>',
 "cold": '<svg viewBox="0 0 120 120" width="230" height="230"><g stroke="#fff" stroke-width="8" stroke-linecap="round"><path d="M60 12v96"/><path d="M18 36l84 48"/><path d="M18 84l84-48"/></g></svg>'}

def uyari_html(d):
    u = d["uyari"]
    acc, ink, lbl = UYARI_RENK[u.get("seviye", "sari")]
    rows = "".join(f'<div class="kv"><span>{k}</span><b>{v}</b></div>' for k, v in u["bilgiler"])
    risks = "".join(f'<div class="rk">{r}</div>' for r in u.get("riskler", []))
    return f"""<html><head><style>{COMMON_CSS}
body{{background:#001630;color:#fff}}
.bg{{position:absolute;inset:0;background:radial-gradient(75% 40% at 50% 30%,{acc}55,transparent 70%),linear-gradient(180deg,#0a2547,#001630 55%,#000d1f)}}
.bar{{position:absolute;left:0;right:0;height:16px;background:repeating-linear-gradient(45deg,{acc} 0 34px,#001630 34px 68px)}}
.b1{{top:0}} .b2{{bottom:0}}
.sd{{position:absolute;top:330px;left:50%;transform:translateX(-50%);white-space:nowrap;background:{acc};color:{ink};padding:16px 38px;border-radius:16px;font-weight:900;font-size:36px;letter-spacing:6px;box-shadow:0 0 70px {acc}99}}
.ikw{{position:absolute;top:440px;left:50%;transform:translateX(-50%);width:300px;height:300px;border-radius:50%;background:rgba(255,255,255,.06);border:3px solid {acc}aa;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 22px rgba(255,255,255,.03)}}
.hd{{position:absolute;top:790px;left:60px;right:60px;text-align:center;font-weight:900;font-size:78px;line-height:1.04;letter-spacing:-1px}}
.hd small{{display:block;font-size:34px;font-weight:700;color:{acc};letter-spacing:3px;margin-top:20px}}
.box{{position:absolute;top:1060px;left:60px;right:60px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);border-radius:30px;padding:10px 40px}}
.kv{{display:flex;justify-content:space-between;gap:30px;padding:20px 0;border-bottom:1px solid rgba(255,255,255,.1);font-size:31px}}
.kv:last-child{{border:0}} .kv span{{opacity:.7;font-weight:600;white-space:nowrap}} .kv b{{font-weight:800;text-align:right}}
.risks{{position:absolute;top:{u.get('risk_top',1480)}px;left:60px;right:60px;display:flex;flex-wrap:wrap;gap:14px;justify-content:center}}
.rk{{background:{acc}22;border:2px solid {acc}88;color:#fff;border-radius:40px;padding:12px 26px;font-weight:700;font-size:26px}}
.note{{position:absolute;top:{u.get('note_top',1620)}px;left:90px;right:90px;text-align:center;font-size:25px;font-weight:600;opacity:.75;line-height:1.4}}
.foot{{color:#fff;bottom:60px}}
</style></head><body>
<div class="bg"></div><div class="bar b1"></div><div class="bar b2"></div><div class="grain"></div>
<img class="logo" src="{LOGO}" style="width:460px;top:90px">
<div class="sd">⚠ {lbl}</div>
<div class="ikw">{UYARI_IKON.get(u.get('ikon','wind'),'')}</div>
<div class="hd">{u['hadise']}<small>{u['alt']}</small></div>
<div class="box">{rows}</div>
<div class="risks">{risks}</div>
<div class="note">{u['not']}</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

def akaryakit_html(d):
    """Akaryakıt zam/indirim kartı. d['akaryakit'] = {durum: zam|indirim|guncel, baslik, aciklama, yururluk,
    items:[{name, sub, val, degisim}], not}"""
    a = d["akaryakit"]
    durum = a.get("durum", "guncel")
    acc = {"zam": "#FF3B45", "indirim": "#2BD47D"}.get(durum, "#E9C46A")
    etiket = {"zam": "ZAM", "indirim": "İNDİRİM"}.get(durum, "GÜNCEL FİYAT")
    def chip(v):
        if not v:
            return ""
        up = not str(v).startswith("-")
        c = "#FF3B45" if up else "#2BD47D"
        ok = "▲" if up else "▼"
        txt = str(v).lstrip("+-")
        return f'<div class="chg" style="color:{c};border-color:{c}55;background:{c}1f">{ok} {txt} ₺</div>'
    rows = "".join(f"""<div class="r"><div class="bd">{PUMP_SVG}</div>
      <div class="nm"><b>{x['name']}</b><span>{x.get('sub','')}</span></div>
      <div class="rt"><div class="val">{x['val']}<i>₺</i></div>{chip(x.get('degisim'))}</div></div>""" for x in a["items"])
    return f"""<html><head><style>{COMMON_CSS}
body{{background:linear-gradient(170deg,#0A1B38 0%,#061126 50%,#02060E 100%);color:#fff}}
.stripe{{position:absolute;left:-200px;top:300px;width:1600px;height:26px;background:{acc};opacity:.18;transform:rotate(-12deg)}}
.stripe.s2{{top:350px;height:10px;opacity:.12}}
.glow{{position:absolute;width:900px;height:900px;right:-420px;top:820px;border-radius:50%;background:radial-gradient(circle,{acc}40,transparent 65%)}}
.tag{{position:absolute;top:390px;left:90px;background:{acc};color:{'#001630' if durum != 'zam' else '#fff'};font-weight:900;font-size:30px;letter-spacing:6px;padding:12px 28px;border-radius:14px;transform:skewX(-8deg)}}
.head{{position:absolute;top:470px;left:90px;right:90px}}
.head h1{{font-weight:900;font-size:96px;line-height:.98;letter-spacing:-2px}}
.head p{{font-weight:600;font-size:32px;line-height:1.35;margin-top:24px;opacity:.85}}
.head .dt{{font-weight:700;font-size:26px;letter-spacing:3px;margin-top:20px;color:{acc}}}
.list{{position:absolute;top:960px;left:70px;right:70px;display:flex;flex-direction:column;gap:20px}}
.r{{display:flex;align-items:center;gap:28px;padding:28px 38px;border-radius:34px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1)}}
.bd{{flex:0 0 100px;height:100px;border-radius:30px;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:center}}
.nm{{flex:1}} .nm b{{display:block;font-weight:900;font-size:44px}} .nm span{{font-weight:600;font-size:24px;opacity:.6;letter-spacing:2px}}
.rt{{text-align:right}}
.val{{font-weight:900;font-size:70px;letter-spacing:-1px;line-height:1}} .val i{{font-style:normal;font-weight:700;font-size:40px;margin-left:8px;opacity:.75}}
.chg{{display:inline-block;margin-top:10px;font-weight:800;font-size:26px;padding:6px 16px;border-radius:12px;border:2px solid}}
.src{{position:absolute;top:1662px;left:90px;right:90px;text-align:center;font-size:23px;font-weight:600;opacity:.55}}
.foot{{color:#fff;bottom:56px}} .foot span{{opacity:.55}}
</style></head><body>
<div class="stripe"></div><div class="stripe s2"></div><div class="glow"></div><div class="grain"></div>
<img class="logo" src="{LOGO}">
<div class="tag">AKARYAKIT · {etiket}</div>
<div class="head"><h1>{a['baslik']}</h1><p>{a.get('aciklama','')}</p><div class="dt">{a.get('yururluk', d['date_long'])}</div></div>
<div class="list">{rows}</div>
<div class="src">{a.get('not','Osmaniye pompa fiyatlarıdır; istasyona göre küçük farklar olabilir.')}</div>
<div class="foot"><b>@kadirligundem</b><div class="loc"><svg width="26" height="26" viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z" fill="#C8101A"/></svg>KADİRLİ, OSMANİYE</div></div>
</body></html>"""

PUMP_SVG = '<svg width="56" height="56" viewBox="0 0 24 24"><path d="M4 3h9a1 1 0 0 1 1 1v8h1.5A2.5 2.5 0 0 1 18 14.5V18a1 1 0 0 0 2 0V9.4l-2.7-2.7 1.4-1.4 3 3a1 1 0 0 1 .3.7V18a3 3 0 0 1-6 0v-3.5a.5.5 0 0 0-.5-.5H14v6h1v2H2v-2h1V4a1 1 0 0 1 1-1zm1.5 2v5h6V5h-6z" fill="#fff"/></svg>'

ALL_PAGES = {"akaryakit": akaryakit_html, "uyari": uyari_html, "deprem": deprem_html,"hava": weather_html, "eczane": pharmacy_html, "doviz": fx_html, "haber": haber_html}

TEXTURES = {
 "diagonal": '<div style="position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(135deg,rgba(255,255,255,.045) 0 2px,transparent 2px 46px)"></div>',
 "dots": '<div style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(rgba(255,255,255,.09) 3px,transparent 4px) 0 0/44px 44px"></div>',
 "grid": '<div style="position:absolute;inset:0;pointer-events:none;background:linear-gradient(rgba(255,255,255,.04) 2px,transparent 2px) 0 0/60px 60px,linear-gradient(90deg,rgba(255,255,255,.04) 2px,transparent 2px) 0 0/60px 60px"></div>'}

def main():
    global DATA
    DATA = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    out = BASE / "out"; out.mkdir(exist_ok=True)
    DATA_KEYS = {"hava": "weather", "eczane": "pharmacy", "doviz": "fx"}
    pages = {k: v for k, v in ALL_PAGES.items() if k in DATA or DATA_KEYS.get(k) in DATA}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        H = 1350 if DATA.get("format") == "post" else 1920
        pg = b.new_page(viewport={"width": 1080, "height": H})
        for name, fn in pages.items():
            src = fn(DATA)
            if name in DATA_KEYS:  # günlük kartlarda isteğe bağlı arka plan dokusu (style.texture)
                src = src.replace('<div class="grain"></div>', TEXTURES.get(DATA.get("style", {}).get("texture"), "") + '<div class="grain"></div>', 1)
            html = out / f"{name}.html"; html.write_text(src, encoding="utf-8")
            pg.goto(html.as_uri()); pg.wait_for_timeout(400)
            png = out / f"{name}.png"; pg.screenshot(path=str(png))
            from PIL import Image
            tag = DATA.get("tag", "")
            Image.open(png).convert("RGB").save(out / f"{DATA['slug']}_{name}{tag}.jpg", quality=92)
        b.close()

if __name__ == "__main__":
    main()
