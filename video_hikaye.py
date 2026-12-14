#!/usr/bin/env python3
"""Haber videosunu Instagram hikâyesine hazırlar.

Kullanım:
  python3 video_hikaye.py <girdi_video> <cikti.mp4> --kaynak "NTV" [--baslik "Kısa başlık"] [--baslangic 0] [--sure 59]

Yaptıkları:
- 1080x1920 (9:16) dikey çerçeve; video HER ZAMAN ekranı tam dolduracak şekilde Reels formatında kırpılır
  (yatay/kare video da; bulanık arka plan YOK – kullanıcı kuralı 12 Aralık 2026). Kırpma yeri --odak ile seçilir.
- Ortaya beyaz-kırmızı Kadirli Gündem logosu (assets/...logo beyaz.png) FİLİGRAN olarak, %20 opaklıkla, genişliğin ~%46'sı.
- Tüm yazılar Instagram güvenli alanında (GUVENLI_* sabitleri): beğeni/kullanıcı adı/açıklama alanlarına taşmaz.
- Altta küçük "KAYNAK: <site>" satırı ve @kadirligundem.
- İsteğe bağlı üstte kısa başlık bandı.
- Instagram hikâye sınırları: 3–60 sn, MP4 (H.264 + AAC), < 100 MB. Varsayılan en fazla 59 sn.
"""
import argparse, subprocess, tempfile, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "Kadirli Gundem logo beyaz.png"  # beyaz-kırmızı logo
REELS_ALT = BASE / "assets" / "reels_alt_sablon.png"   # kullanıcının şablonundan alt kırmızı geçiş + el yazısı logo
W, H = 1080, 1920
# Instagram güvenli alanı (Reels + Hikâye): üstte profil adı/ilerleme çubuğu,
# altta kullanıcı adı/açıklama/yanıt kutusu, sağda beğeni-yorum-paylaş düğmeleri.
GUVENLI_UST = 290      # bu çizginin üstüne yazı konmaz
GUVENLI_ALT = 1450     # bu çizginin altına yazı konmaz (1920-470)
GUVENLI_SAG = 160      # sağdan bu kadar piksel boş kalır (Reels düğmeleri)
GUVENLI_SOL = 60
FILIGRAN_OPAKLIK = 0.20
FONT_BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONT_SEMI = "/usr/share/fonts/truetype/google-fonts/Poppins-SemiBold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FONT_BOLD, size)


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def gradyan(ov, y0, y1, a0, a1):
    """y0→y1 arasında siyah dikey geçiş (alfa a0→a1)."""
    g = Image.new("RGBA", (W, y1 - y0))
    gd = ImageDraw.Draw(g)
    for i in range(y1 - y0):
        a = int(a0 + (a1 - a0) * i / max(1, y1 - y0 - 1))
        gd.line((0, i, W, i), fill=(0, 0, 0, a))
    ov.alpha_composite(g, (0, y0))


def baslik_bandi(d, baslik, alt_kenar=None, ust_kenar=None):
    f = font(FONT_BOLD, 48)
    x0, x1 = GUVENLI_SOL, W - GUVENLI_SAG
    lines = wrap(d, baslik.upper(), f, x1 - x0 - 60)[:3]
    lh = 66
    bh = 56 + lh * len(lines)
    y0 = ust_kenar if ust_kenar is not None else alt_kenar - bh
    d.rounded_rectangle((x0, y0, x1, y0 + bh), 26, fill=(0, 22, 48, 225))
    d.rectangle((x0, y0 + bh - 8, x1, y0 + bh), fill=(200, 16, 26, 255))
    y = y0 + 26
    for ln in lines:
        d.text(((x0 + x1) // 2, y), ln, font=f, fill="white", anchor="mt")
        y += lh


def yuvarlak_foto(ov, foto, cx, cy, cap, etiket=""):
    """Dikkat çekici yuvarlak fotoğraf: gölge + kırmızı halka + beyaz iç halka, altında isim etiketi."""
    from PIL import ImageFilter
    f = Image.open(foto).convert("RGBA")
    k = min(f.width, f.height)
    f = f.crop(((f.width - k) // 2, 0, (f.width - k) // 2 + k, k)).resize((cap, cap), Image.LANCZOS)
    m = Image.new("L", (cap, cap), 0); ImageDraw.Draw(m).ellipse((0, 0, cap - 1, cap - 1), fill=255)
    f.putalpha(m)
    halka = 14; beyaz = 6
    D = cap + 2 * (halka + beyaz)
    golge = Image.new("RGBA", (D + 80, D + 80), (0, 0, 0, 0))
    ImageDraw.Draw(golge).ellipse((40, 52, 40 + D, 52 + D), fill=(0, 0, 0, 150))
    golge = golge.filter(ImageFilter.GaussianBlur(18))
    ov.alpha_composite(golge, (cx - D // 2 - 40, cy - D // 2 - 40))
    hd = ImageDraw.Draw(ov)
    hd.ellipse((cx - D // 2, cy - D // 2, cx + D // 2, cy + D // 2), fill=(200, 16, 26, 255))
    r2 = cap // 2 + beyaz
    hd.ellipse((cx - r2, cy - r2, cx + r2, cy + r2), fill=(255, 255, 255, 255))
    ov.alpha_composite(f, (cx - cap // 2, cy - cap // 2))
    if etiket:
        fe = font(FONT_BOLD, 34)
        tw = hd.textlength(etiket, font=fe)
        ey = cy + D // 2 - 30
        hd.rounded_rectangle((cx - tw / 2 - 26, ey, cx + tw / 2 + 26, ey + 56), 28, fill=(200, 16, 26, 255),
                             outline=(255, 255, 255, 255), width=4)
        hd.text((cx, ey + 28), etiket, font=fe, fill="white", anchor="mm")


AYLAR = ["OCAK", "ŞUBAT", "MART", "NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS", "EYLÜL", "EKİM", "KASIM", "ARALIK"]
LACIVERT = (8, 24, 52)
KIRMIZI = (200, 16, 26)


PANEL_Y = 1060          # panel şablonunda videonun bittiği / kırmızı panelin başladığı yer
KOYU_KIRMIZI = (122, 8, 16)
ORTA_KIRMIZI = (168, 14, 24)


def panel_deseni(pz, ph, desen):
    """Kırmızı panelin dokusu. nokta | dalga | serit | yazi | sade"""
    import math
    from PIL import ImageFilter as F
    d = ImageDraw.Draw(pz)
    if desen == "nokta":
        isik = Image.new("RGBA", (W, ph), (0, 0, 0, 0))
        ImageDraw.Draw(isik).ellipse((-420, -380, 640, 420), fill=(255, 90, 90, 60))
        pz.alpha_composite(isik.filter(F.GaussianBlur(120)))
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        for yy in range(0, ph + 26, 26):
            for xx in range(0, W + 26, 26):
                t = 1 - math.hypot(W + 40 - xx, ph + 40 - yy) / 760
                if t > 0:
                    r = 1.5 + 8.5 * t
                    kd.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(0, 0, 0, int(28 + 30 * t)))
        pz.alpha_composite(k)
    elif desen == "dalga":
        # akışkan ince kontur çizgileri (topografik), sağ tarafta yoğun
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        for i in range(22):
            pts = []
            for xx in range(-20, W + 40, 12):
                y = (ph * 0.15 + i * 34 + 70 * math.sin(xx / 210 + i * 0.35)
                     + 40 * math.sin(xx / 95 - i * 0.6) - 0.25 * xx)
                pts.append((xx, y + 180))
            a = int(30 + 45 * (i / 21))
            kd.line(pts, fill=(255, 255, 255, a), width=3)
        pz.alpha_composite(k)
        isik = Image.new("RGBA", (W, ph), (0, 0, 0, 0))
        ImageDraw.Draw(isik).ellipse((-500, -400, 600, 360), fill=(255, 80, 80, 55))
        pz.alpha_composite(isik.filter(F.GaussianBlur(130)))
    elif desen == "serit":
        # geniş, yumuşak diyagonal ışık şeritleri (hız hissi)
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        for x0, gen, a in ((520, 140, 26), (720, 60, 20), (860, 220, 16), (1180, 90, 22)):
            kd.polygon([(x0, 0), (x0 + gen, 0), (x0 + gen - 520, ph), (x0 - 520, ph)], fill=(255, 255, 255, a))
        pz.alpha_composite(k.filter(F.GaussianBlur(6)))
        alt = Image.new("RGBA", (W, ph), (0, 0, 0, 0))
        ImageDraw.Draw(alt).rectangle((0, ph - 360, W, ph), fill=(0, 0, 0, 70))
        pz.alpha_composite(alt.filter(F.GaussianBlur(120)))
    elif desen == "kose":
        # yayın grafiği tarzı keskin geometrik yüzeyler (sağ tarafta üst üste bindirilmiş eğik bloklar)
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        kd.polygon([(W * 0.62, 0), (W, 0), (W, ph), (W * 0.30, ph)], fill=(0, 0, 0, 38))
        kd.polygon([(W * 0.80, 0), (W, 0), (W, ph), (W * 0.52, ph)], fill=(0, 0, 0, 34))
        kd.polygon([(W * 0.93, 0), (W, 0), (W, ph * 0.55)], fill=(255, 255, 255, 20))
        kd.line([(W * 0.62, 0), (W * 0.30, ph)], fill=(255, 255, 255, 34), width=3)
        pz.alpha_composite(k)
    elif desen == "izgara":
        # ince kare ızgara (kurumsal teknik görünüm), alt-sağa doğru belirginleşir
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        ara = 54
        for xx in range(0, W + ara, ara):
            kd.line([(xx, 0), (xx, ph)], fill=(255, 255, 255, 30), width=1)
        for yy in range(0, ph + ara, ara):
            kd.line([(0, yy), (W, yy)], fill=(255, 255, 255, 30), width=1)
        maske = Image.new("L", (W, ph), 0); md = ImageDraw.Draw(maske)
        for i in range(ph):
            md.line((0, i, W, i), fill=int(90 + 165 * i / ph))
        bos = Image.new("RGBA", (W, ph), (0, 0, 0, 0))
        pz.alpha_composite(Image.composite(k, bos, maske))
    elif desen == "sade":
        # düz koyu geçiş + logonun altında koyu alt şerit ve üstünde ince ayraç çizgisi
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        kd.rectangle((0, ph - 300, W, ph), fill=(60, 0, 6, 120))
        kd.rectangle((120, ph - 300, W - 120, ph - 298), fill=(255, 255, 255, 70))
        pz.alpha_composite(k)
    elif desen == "yazi":
        # büyük, çok silik "GÜNDEM" yazısı sağdan taşarak
        k = Image.new("RGBA", (W, ph), (0, 0, 0, 0)); kd = ImageDraw.Draw(k)
        f = font(FONT_BOLD, 230)
        kd.text((W - 30, ph - 260), "GÜNDEM", font=f, fill=(0, 0, 0, 0), anchor="rs",
                stroke_width=3, stroke_fill=(255, 255, 255, 34))
        pz.alpha_composite(k)


def panel_overlay(baslik, path, kategori="SON DAKİKA", ozet="", desen="dalga"):
    """Panel şablonu (12 Aralık 2026, kullanıcı örneği): video üstte (0–PANEL_Y), altta desenli koyu
    kırmızı panel: sol üstte eğik kategori etiketi, büyük beyaz başlık, açık renkli kısa özet,
    en altta beğen/paylaş/kaydet ikonları. Videonun solunda dikey marka yazısı, ortada %20 filigran."""
    import math
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # panel zemini: dikey geçiş
    ph = H - PANEL_Y
    pz = Image.new("RGBA", (W, ph))
    pd = ImageDraw.Draw(pz)
    for i in range(ph):
        t = i / (ph - 1)
        c = tuple(int(ORTA_KIRMIZI[k] * (1 - t) + KOYU_KIRMIZI[k] * t) for k in range(3))
        pd.line((0, i, W, i), fill=c + (255,))
    panel_deseni(pz, ph, desen)
    ov.alpha_composite(pz, (0, PANEL_Y))
    d = ImageDraw.Draw(ov)
    d.rectangle((0, PANEL_Y - 6, W, PANEL_Y + 2), fill=(235, 60, 60, 255))
    # videonun altına doğru hafif koyulaşma (geçiş yumuşasın)
    gradyan(ov, PANEL_Y - 220, PANEL_Y - 6, 0, 120)
    gradyan(ov, 0, 330, 110, 0)
    d = ImageDraw.Draw(ov)
    # kategori etiketi (beyaz zemin, kırmızı yazı, eğik sağ kenar)
    fk = font(FONT_BOLD, 40)
    kt = kategori.upper()
    kx, ky, kh = 120, PANEL_Y - 40, 74
    kw = d.textlength(kt, font=fk) + 60
    d.polygon([(kx, ky), (kx + kw + 26, ky), (kx + kw, ky + kh), (kx, ky + kh)], fill=(255, 255, 255, 255))
    d.text((kx + 30, ky + kh // 2), kt, font=fk, fill=KOYU_KIRMIZI, anchor="lm")
    # başlık
    x0, x1 = 120, W - 90
    fb = font(FONT_BOLD, 76)
    lines = wrap(d, baslik, fb, x1 - x0)[:3] if baslik else []
    y = ky + kh + 50
    for ln in lines:
        d.text((x0, y), ln, font=fb, fill="white", anchor="lt")
        y += 90
    # özet
    if ozet:
        fo = font(FONT_SEMI, 40)
        y += 22
        for ln in wrap(d, ozet, fo, x1 - x0)[:4]:
            d.text((x0, y), ln, font=fo, fill=(255, 225, 225, 235), anchor="lt")
            y += 56
    # en altta ortalı Kadirli Gündem logosu (Instagram yanıt kutusunun üstünde)
    lg = Image.open(LOGO).convert("RGBA"); lg = lg.crop(lg.getchannel("A").point(lambda v: 255 if v > 60 else 0).getbbox())
    lw = 430; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    # kırmızı panelde kutusuz, ters renk logo: "GÜNDEM" kutusu beyaz, içindeki harfler panelin kırmızısı görünür
    import numpy as _np
    a = _np.array(lg).astype(_np.int32)
    r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    kirmizi = (r > 120) & (g < 90) & (b < 90) & (al > 40)
    kolon = _np.where(kirmizi.any(axis=0))[0]
    kutu_x = int(kolon.min()) if len(kolon) else lg.width
    sag = _np.zeros(al.shape, bool); sag[:, kutu_x:] = True
    beyazp = (r > 200) & (g > 200) & (b > 200)
    yeni = a.copy()
    yeni[kirmizi] = [255, 255, 255, 255]
    yeni[sag & beyazp & (al > 0)] = [0, 0, 0, 0]
    lg = Image.fromarray(yeni.astype(_np.uint8), "RGBA")
    px, py = W // 2 - lw // 2, H - 200 - lg.height // 2
    ov.alpha_composite(lg, (px, py))
    # (12 Ara 2026: soldaki hashtag/çizgi ve sağdaki beğen-paylaş-kaydet kullanıcı isteğiyle kaldırıldı)
    dd = ImageDraw.Draw(ov)
    # filigran: video alanının ortasında %20
    fl = Image.open(LOGO).convert("RGBA")
    fw = int(W * 0.46)
    fl = fl.resize((fw, int(fl.height * fw / fl.width)), Image.LANCZOS)
    fl.putalpha(fl.getchannel("A").point(lambda v: int(v * FILIGRAN_OPAKLIK)))
    ov.alpha_composite(fl, (W // 2 - fw // 2, PANEL_Y // 2 + 60 - fl.height // 2))
    ov.save(path)


def kurumsal_overlay(baslik, path, kategori="SON DAKİKA", tarih="", ek_foto=None):
    """Kurumsal haber şablonu (12 Aralık 2026): üstte sol köşede logo + canlı çizgi,
    altta haber kanalı tarzı alt bant: kırmızı kategori etiketi + tarih, beyaz panelde lacivert
    başlık (solda kırmızı şerit), altında lacivert imza şeridi. Ortada %20 filigran."""
    import datetime
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gradyan(ov, 0, 460, 150, 0)
    gradyan(ov, 1150, H, 0, 215)
    d = ImageDraw.Draw(ov)
    # Üst logo (beyaz-kırmızı), sol üst güvenli alanın başında
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.crop(logo.getbbox())
    lw = 330
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    lx, ly = GUVENLI_SOL, GUVENLI_UST - 10
    ov.alpha_composite(logo, (lx, ly))
    d.rectangle((lx, ly + logo.height + 14, lx + 60, ly + logo.height + 19), fill=KIRMIZI + (255,))
    d.rectangle((lx + 66, ly + logo.height + 14, lx + lw, ly + logo.height + 19), fill=(255, 255, 255, 170))
    # Filigran: tam ortada, %20
    fl = Image.open(LOGO).convert("RGBA")
    fw = int(W * 0.46)
    fl = fl.resize((fw, int(fl.height * fw / fl.width)), Image.LANCZOS)
    fl.putalpha(fl.getchannel("A").point(lambda v: int(v * FILIGRAN_OPAKLIK)))
    ov.alpha_composite(fl, (W // 2 - fw // 2, H // 2 - fl.height // 2))
    d = ImageDraw.Draw(ov)
    # Alt bant
    x0, x1 = GUVENLI_SOL - 10, W - GUVENLI_SAG + 40
    fb = font(FONT_BOLD, 50)
    lines = wrap(d, baslik, fb, x1 - x0 - 90)[:3] if baslik else []
    lh = 64
    imza_h = 58
    panel_h = (44 + lh * len(lines)) if lines else 0
    alt = GUVENLI_ALT + 40                       # imza şeridinin alt kenarı
    imza_y = alt - imza_h
    panel_y = imza_y - panel_h
    etiket_h = 62
    etiket_y = panel_y - etiket_h
    # kategori etiketi (kırmızı, eğik kenarlı) + tarih (lacivert)
    fk = font(FONT_BOLD, 32)
    kt = kategori.upper()
    kw = d.textlength(kt, font=fk) + 56
    d.polygon([(x0, etiket_y), (x0 + kw + 18, etiket_y), (x0 + kw, etiket_y + etiket_h), (x0, etiket_y + etiket_h)],
              fill=KIRMIZI + (255,))
    d.text((x0 + 28, etiket_y + etiket_h // 2), kt, font=fk, fill="white", anchor="lm")
    if not tarih:
        n = datetime.date.today()
        tarih = f"{n.day} {AYLAR[n.month - 1]} {n.year}"
    ft = font(FONT_SEMI, 28)
    tw = d.textlength(tarih, font=ft) + 60
    tx = x0 + kw + 6
    d.polygon([(tx + 12, etiket_y), (tx + tw + 18, etiket_y), (tx + tw, etiket_y + etiket_h), (tx - 6, etiket_y + etiket_h)],
              fill=LACIVERT + (245,))
    d.text((tx + 36, etiket_y + etiket_h // 2), tarih, font=ft, fill="white", anchor="lm")
    # başlık paneli: beyaz, solda kırmızı şerit, lacivert yazı
    if lines:
        d.rectangle((x0, panel_y, x1, panel_y + panel_h), fill=(255, 255, 255, 246))
        d.rectangle((x0, panel_y, x0 + 14, panel_y + panel_h), fill=KIRMIZI + (255,))
        y = panel_y + 22
        for ln in lines:
            d.text((x0 + 44, y), ln, font=fb, fill=LACIVERT, anchor="lt")
            y += lh
    # imza şeridi
    d.rectangle((x0, imza_y, x1, alt), fill=LACIVERT + (250,))
    fi = font(FONT_SEMI, 27)
    d.text((x0 + 44, imza_y + imza_h // 2), "KADİRLİ GÜNDEM  ·  HABER", font=fi,
           fill=(255, 255, 255, 235), anchor="lm")
    fa = font(FONT_BOLD, 27)
    d.text((x1 - 24, imza_y + imza_h // 2), "@kadirligundem", font=fa, fill=(255, 255, 255, 255), anchor="rm")
    if ek_foto:
        yuvarlak_foto(ov, ek_foto, W // 2, etiket_y - 60 - 190, 330)
    ov.save(path)


def overlay_png(kaynak, baslik, path, duzen="yatay", kaynak_y=None, kaynak_konum="orta", reels=False, ek_foto=None,
                ek_etiket=""):
    """duzen='yatay': video ortada bant gibi, başlık üstte (bulanık alanda).
    duzen='dikey' : video ekranın çoğunu kaplıyor; başlık alt bantta (lower-third),
                    üst/alt kenarlarda Instagram yazıları okunsun diye hafif koyu geçiş."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if reels:
        # Kadirli Gündem alt şablonu (kullanıcı tercihi): kırmızı geçiş en altta,
        # el yazısı logo en altta ortada; başlık logonun üstünde ortalı; kaynak sol en altta.
        band = Image.open(REELS_ALT).convert("RGBA")
        by = H - band.height
        ov.alpha_composite(band, (0, by))
        REELS_LOGO_UST = by + 547                       # bant içinde logonun üst kenarı 547
        gradyan(ov, 0, 330, 110, 0)
    elif duzen == "dikey":
        gradyan(ov, 0, 380, 120, 0)           # üst: profil adı / ilerleme çubuğu okunur
        gradyan(ov, 1050, H, 0, 185)          # alt: başlık, kaynak, kullanıcı adı, açıklama
    if ek_foto and reels:
        pass  # Reels'te yuvarlak fotoğraf başlığın üstüne, aşağıda çizilir
    elif ek_foto:
        # Haberdeki kişinin küçük fotoğrafı (sağ alt, Reels düğmelerinin solunda), beyaz çerçeveli
        fw, fh = 300, 360
        fx, fy = W - GUVENLI_SAG - fw - 10, (GUVENLI_ALT - 300) - fh
        f = Image.open(ek_foto).convert("RGBA")
        r = max(fw / f.width, fh / f.height)
        f = f.resize((round(f.width * r), round(f.height * r)), Image.LANCZOS)
        f = f.crop(((f.width - fw) // 2, (f.height - fh) // 2, (f.width - fw) // 2 + fw, (f.height - fh) // 2 + fh))
        m = Image.new("L", (fw, fh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw, fh), 26, fill=255)
        cer = Image.new("RGBA", (fw + 12, fh + 12), (0, 0, 0, 0))
        ImageDraw.Draw(cer).rounded_rectangle((0, 0, fw + 11, fh + 11), 32, fill=(255, 255, 255, 255))
        ov.alpha_composite(cer, (fx - 6, fy - 6))
        f.putalpha(m)
        ov.alpha_composite(f, (fx, fy))
    # Filigran: beyaz-kırmızı logo, %20 opaklık, güvenli alanın ortasında
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(W * 0.46)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    logo.putalpha(logo.getchannel("A").point(lambda v: int(v * FILIGRAN_OPAKLIK)))
    cx = (GUVENLI_SOL + W - GUVENLI_SAG) // 2
    cy = (GUVENLI_UST + GUVENLI_ALT) // 2
    if reels:
        cx, cy = W // 2, H // 2                         # Reels: her şey tam ortada
    ov.alpha_composite(logo, (cx - lw // 2, cy - logo.height // 2))

    d = ImageDraw.Draw(ov)
    ky = GUVENLI_ALT - 120          # kaynak satırının üstü; en alttaki yazı güvenli çizgide biter
    if kaynak_y is not None:        # videonun kendi gömülü yazısıyla çakışıyorsa yukarı alınır
        ky = max(GUVENLI_UST, min(int(kaynak_y), GUVENLI_ALT - 120))
    if baslik and reels:
        # Başlık: alttaki logonun hemen üstünde, ortalı, beyaz kalın yazı
        fb = font(FONT_BOLD, 52)
        lines = wrap(d, baslik, fb, W - 140)[:3]
        lh = 66
        y = REELS_LOGO_UST - 95 - lh * len(lines)        # logonun biraz yukarısında
        if ek_foto:
            cap = 330
            yuvarlak_foto(ov, ek_foto, W // 2, y - 70 - cap // 2 - 20, cap, ek_etiket)
            d = ImageDraw.Draw(ov)
        for ln in lines:
            d.text((W // 2, y), ln, font=fb, fill="white", anchor="mt",
                   stroke_width=3, stroke_fill=(0, 0, 0, 150))
            y += lh
    elif baslik:
        if duzen == "dikey":
            baslik_bandi(d, baslik, alt_kenar=ky - 28)
        else:
            baslik_bandi(d, baslik, ust_kenar=GUVENLI_UST)
    if not kaynak:                  # kullanıcı tercihi (6 Ara 2026): videolarda kaynak yazısı yok
        ov.save(path)
        return
    fk = font(FONT_SEMI, 30)
    txt = f"KAYNAK: {kaynak.upper()}"
    tw = d.textlength(txt, font=fk)
    if reels:
        fk = font(FONT_SEMI, 24)
        txt = f"Kaynak: {kaynak}"
        tw = d.textlength(txt, font=fk)
        yk, xk = H - 62, 28                             # sol en alt köşe
        d.rounded_rectangle((xk, yk, xk + tw + 28, yk + 40), 14, fill=(0, 0, 0, 110))
        d.text((xk + 14, yk + 20), txt, font=fk, fill=(255, 255, 255, 235), anchor="lm")
    elif kaynak_konum == "sol":
        # küçük, sola yaslı (sağdaki Reels düğmelerinden uzak)
        fk = font(FONT_SEMI, 24)
        txt = f"Kaynak: {kaynak}"
        tw = d.textlength(txt, font=fk)
        x0 = GUVENLI_SOL
        d.rounded_rectangle((x0, ky, x0 + tw + 28, ky + 40), 14, fill=(0, 0, 0, 130))
        d.text((x0 + 14, ky + 20), txt, font=fk, fill=(255, 255, 255, 225), anchor="lm")
        fa = font(FONT_BOLD, 26)
        d.text((x0 + 4, ky + 66), "@kadirligundem", font=fa, fill=(255, 255, 255, 230), anchor="lm",
               stroke_width=2, stroke_fill=(0, 0, 0, 160))
    else:
        d.rounded_rectangle((cx - tw / 2 - 22, ky - 10, cx + tw / 2 + 22, ky + 46), 18, fill=(0, 0, 0, 150))
        d.text((cx, ky + 18), txt, font=fk, fill=(255, 255, 255, 235), anchor="mm")
        fa = font(FONT_BOLD, 32)
        d.text((cx, ky + 86), "@kadirligundem", font=fa, fill=(255, 255, 255, 240), anchor="mm",
               stroke_width=2, stroke_fill=(0, 0, 0, 160))
    ov.save(path)


def boyut(src):
    """Görüntülenen genişlik/yükseklik (telefon videolarındaki 90° döndürme dahil)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:stream_side_data=rotation:stream_tags=rotate",
                        "-of", "json", src], capture_output=True, text=True)
    st = json.loads(r.stdout)["streams"][0]
    w, h = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []):
        rot = sd.get("rotation", rot) or rot
    rot = int(st.get("tags", {}).get("rotate", rot) or 0)
    if abs(rot) % 180 == 90:
        w, h = h, w
    return w, h


def intro_png(frame_jpg, baslik, kategori, kaynak, path):
    """Kadirli Gündem açılış kartı: videonun ilk karesi bulanık/koyu arka plan + logo + başlık."""
    from PIL import ImageFilter, ImageEnhance
    bg = Image.open(frame_jpg).convert("RGB").resize((W, H))
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(28))).enhance(0.45).convert("RGBA")
    gradyan(bg, 900, H, 0, 200)
    d = ImageDraw.Draw(bg)
    cx = (GUVENLI_SOL + W - GUVENLI_SAG) // 2
    logo = Image.open(LOGO).convert("RGBA")
    lw = 620
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    bg.alpha_composite(logo, (cx - lw // 2, 520))
    ft = font(FONT_BOLD, 30)
    tw = d.textlength(kategori, font=ft)
    ty = 760
    d.rounded_rectangle((cx - tw / 2 - 24, ty, cx + tw / 2 + 24, ty + 54), 12, fill=(200, 16, 26, 255))
    d.text((cx, ty + 27), kategori, font=ft, fill="white", anchor="mm")
    fb = font(FONT_BOLD, 64)
    lines = wrap(d, baslik, fb, W - GUVENLI_SOL - GUVENLI_SAG - 40)[:4]
    y = 870
    for ln in lines:
        d.text((cx, y), ln, font=fb, fill="white", anchor="mt")
        y += 84
    fk = font(FONT_SEMI, 26)
    d.text((cx, y + 30), f"Kaynak: {kaynak}", font=fk, fill=(255, 255, 255, 200), anchor="mt")
    bg.convert("RGB").save(path, quality=95)


def has_audio(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "json", src], capture_output=True, text=True)
    return bool(json.loads(r.stdout or "{}").get("streams"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi")
    ap.add_argument("cikti")
    ap.add_argument("--kaynak", default="", help="Boş bırakılır: videolarda kaynak yazısı YOK (kullanıcı tercihi)")
    ap.add_argument("--baslik", default="")
    ap.add_argument("--baslangic", type=float, default=0)
    ap.add_argument("--odak", type=float, default=0.5, help="Yatay videoda dikey kırpmanın yatay konumu: 0=sol, 0.5=orta, 1=sağ")
    ap.add_argument("--sure", type=float, default=59)
    ap.add_argument("--kaynak-y", type=int, default=None,
                    help="Kaynak satırının y konumu (px). Videonun kendi alt yazısı varsa onun üstüne almak için.")
    ap.add_argument("--kaynak-konum", choices=["orta", "sol"], default="orta")
    ap.add_argument("--intro", default="", help="Başına eklenecek Kadirli Gündem açılış kartının başlığı")
    ap.add_argument("--intro-kategori", default="GÜNDEM")
    ap.add_argument("--intro-sure", type=float, default=1.8)
    ap.add_argument("--reels", action="store_true", help="Reels/hikâye şablonu (varsayılan: kurumsal)")
    ap.add_argument("--sablon", choices=["panel", "kurumsal", "klasik"], default="panel",
                    help="panel: VARSAYILAN (12 Ara 2026) – video üstte, altta kristal desenli kırmızı haber paneli; "
                         "kurumsal / klasik: eski şablonlar, yalnızca kullanıcı isterse")
    ap.add_argument("--ozet", default="", help="panel şablonunda başlığın altındaki 2–3 cümlelik kısa özet")
    ap.add_argument("--desen", default="kristal", help="panel deseni (kullanıcı seçimi: kristal)")
    ap.add_argument("--bicim", default="dikey", choices=["dikey", "34", "yatay"],
                    help="dikey 1080x1920 (hikâye/Reels), 34 = 3:4 1080x1440, yatay = 1920x1080")
    ap.add_argument("--kategori", default="SON DAKİKA")
    ap.add_argument("--tarih", default="", help="Boşsa bugünün tarihi, ör. 12 ARALIK 2026")
    ap.add_argument("--ek-foto", default=None, help="Fotoğraf (Reels'te başlığın üstünde yuvarlak, diğerlerinde sağ altta)")
    ap.add_argument("--sessiz", action="store_true", help="Kaynak sesi atar, sessiz ses izi koyar (ses-görüntü uyumsuzsa / canlı yayın anlatımı başka konudaysa)")
    ap.add_argument("--kirp", default="", help="Kanal/ajans/sayfa logosunu atmak için kaynak videodan kırpma: "
                    "'sol,ust,sag,alt' oranları (0-0.4), ör. '0,0.12,0,0' üstten %%12 keser")
    ap.add_argument("--ek-etiket", default="", help="Yuvarlak fotoğrafın altındaki isim etiketi")
    a = ap.parse_args()
    sure = max(3.5, min(a.sure, 59 - (a.intro_sure if a.intro else 0)))
    nihai = a.cikti
    if a.intro:
        a.cikti = str(Path(tempfile.gettempdir()) / "vh_ana.mp4")

    with tempfile.TemporaryDirectory() as td:
        vw, vh = boyut(a.girdi)
        kirp = ""
        if a.kirp:
            ks, ku, kg, ka = [float(x) for x in a.kirp.split(",")]
            cw, ch = int(vw * (1 - ks - kg)) // 2 * 2, int(vh * (1 - ku - ka)) // 2 * 2
            kirp = f"crop={cw}:{ch}:{int(vw * ks)}:{int(vh * ku)},"
            vw, vh = cw, ch
        oran = vw / vh
        # KURAL (12 Aralık 2026): video asla yatay/bantlı gösterilmez. Her oranda 9:16'ya
        # tam dolduracak şekilde kırpılır; yatay kırpmanın yeri --odak (0=sol, 0.5=orta, 1=sağ).
        duzen = "dikey"
        ovp = str(Path(td) / "ov.png")
        if a.sablon == "panel":
            import panel_sablon as _ps
            _ps.panel_png(a.baslik, a.ozet, a.kategori, ovp, a.desen, a.bicim)   # filigran dahil
        elif a.sablon == "kurumsal":
            kurumsal_overlay(a.baslik, ovp, a.kategori, a.tarih, a.ek_foto)
        else:
            overlay_png(a.kaynak, a.baslik, ovp, duzen, a.kaynak_y, a.kaynak_konum, a.reels, a.ek_foto, a.ek_etiket)
        od = min(max(a.odak, 0.0), 1.0)
        if a.sablon == "panel":
            import panel_sablon as _ps
            _b = _ps.BICIMLER[a.bicim]
            OW, OH = _b["W"], _b["H"]
            mx, my, mw, mh = _b["medya"]
            mw, mh = mw // 2 * 2, (mh + 20) // 2 * 2 if _b["yon"] == "alt" else mh
            mw2 = mw + 20 if _b["yon"] == "sag" else mw
            fc = (f"[0:v]{kirp}scale={mw2}:{mh}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={mw2}:{mh}:(iw-{mw2})*{od}:(ih-{mh})/2,pad={OW}:{OH}:{mx}:{my}:black,setsar=1[v1];"
                  f"[v1][1:v]overlay=0:0,format=yuv420p,fps=30[v]")
        else:
            fc = (f"[0:v]{kirp}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                  f"crop={W}:{H}:(iw-{W})*{od}:(ih-{H})/2,setsar=1[v1];"
              f"[v1][1:v]overlay=0:0,format=yuv420p,fps=30[v]")
        print(f"Kaynak video {vw}x{vh} (oran {oran:.2f}) → {duzen} düzen")
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-ss", str(a.baslangic), "-t", str(sure), "-i", a.girdi, "-i", ovp,
               "-filter_complex", fc, "-map", "[v]"]
        if has_audio(a.girdi) and not a.sessiz:
            cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", "128k", "-ar", "44100"]
        else:
            # Instagram sessiz videoları da kabul eder ama sessiz ses izi eklemek daha güvenli
            cmd = cmd[:cmd.index("-filter_complex")] + ["-f", "lavfi", "-t", str(sure), "-i",
                  "anullsrc=r=44100:cl=stereo"] + cmd[cmd.index("-filter_complex"):] + \
                  ["-map", "2:a", "-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M",
                "-movflags", "+faststart", a.cikti]
        subprocess.run(cmd, check=True)
        if a.intro:
            fr = str(Path(td) / "ilk.jpg"); ip = str(Path(td) / "intro.jpg")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a.baslangic + 0.3), "-i", a.girdi,
                            "-frames:v", "1", fr], check=True)
            intro_png(fr, a.intro, a.intro_kategori, a.kaynak, ip)
            subprocess.run([
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-loop", "1", "-t", str(a.intro_sure), "-i", ip,
                "-f", "lavfi", "-t", str(a.intro_sure), "-i", "anullsrc=r=44100:cl=stereo",
                "-i", a.cikti,
                "-filter_complex",
                "[0:v]fps=30,format=yuv420p,setsar=1,fade=t=out:st=%.2f:d=0.25[iv];"
                "[2:v]fade=t=in:st=0:d=0.25,setsar=1[mv];"
                "[2:a]aresample=44100,aformat=channel_layouts=stereo[ma];"
                "[iv][1:a][mv][ma]concat=n=2:v=1:a=1[v][a]" % (a.intro_sure - 0.25),
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", nihai], check=True)
            a.cikti = nihai
    mb = Path(a.cikti).stat().st_size / 1e6
    print(f"{a.cikti} hazır ({mb:.1f} MB)")
    if mb > 95:
        print("UYARI: 100 MB sınırına yakın; --sure kısaltın.")


if __name__ == "__main__":
    main()
