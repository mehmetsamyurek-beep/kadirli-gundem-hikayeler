#!/usr/bin/env python3
"""Kadirli Gündem'e özel görüntülerde kopyalamayı zorlaştıran katman (27 Aralık 2026, kullanıcı isteği).

- Video alanının üzerinde sürekli yer değiştiren yarı saydam Kadirli Gündem logosu + @kadirligundem
  (kırpılarak ya da tek bölge bulanıklaştırılarak atılamaz).
- Video alanının sol üstünde "ÖZEL GÖRÜNTÜ" etiketi.

Kullanım: python3 ozel_goruntu.py girdi.mp4 cikti.mp4 [--bicim dikey|34|yatay]
`video_hikaye.py` çıktısına uygulanır (panelli son video).
"""
import argparse, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "Kadirli Gundem logo beyaz.png"
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
# video (medya) alanı: x, y, w, h
ALAN = {"dikey": (0, 0, 1080, 1060), "34": (0, 0, 1080, 760), "yatay": (0, 0, 1120, 1080)}


def _font(size, wght=800):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def filigran_png(path, genislik=380, saydamlik=0.06):
    lg = Image.open(LOGO).convert("RGBA")
    lg = lg.resize((genislik, int(lg.height * genislik / lg.width)), Image.LANCZOS)
    f = _font(30, 700)
    yazi = "@kadirligundem"
    tw = int(f.getlength(yazi))
    W, H = max(genislik, tw) + 20, lg.height + 52
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    im.alpha_composite(lg, ((W - genislik) // 2, 0))
    d = ImageDraw.Draw(im)
    d.text(((W - tw) // 2 + 2, lg.height + 12), yazi, font=f, fill=(0, 0, 0, 160))
    d.text(((W - tw) // 2, lg.height + 10), yazi, font=f, fill=(255, 255, 255, 255))
    a = im.getchannel("A").point(lambda v: int(v * saydamlik))
    im.putalpha(a)
    im.save(path)


def etiket_png(path):
    f = _font(30, 800)
    t = "ÖZEL GÖRÜNTÜ"
    w = int(f.getlength(t))
    p, h = 18, 56
    im = Image.new("RGBA", (w + 2 * p, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w + 2 * p, h], fill=(211, 19, 47, 235))
    d.text((p, 10), t, font=f, fill=(255, 255, 255, 255))
    im.save(path)


def uygula(girdi, cikti, bicim="dikey", etiket=True):
    ax, ay, aw, ah = ALAN[bicim]
    with tempfile.TemporaryDirectory() as td:
        fp, ep = Path(td) / "f.png", Path(td) / "e.png"
        filigran_png(fp); etiket_png(ep)
        fw, fh = Image.open(fp).size
        # logo video alanında yavaşça dolaşır (Lissajous yolu), alanın dışına çıkmaz
        x = f"{ax}+({aw}-{fw})*(0.5+0.45*sin(t*0.53))"
        y = f"{ay}+90+({ah}-{fh}-130)*(0.5+0.45*sin(t*0.37+1.3))"
        fc = (f"[0:v][1:v]overlay=x='{x}':y='{y}':eval=frame[a];"
              f"[a][2:v]overlay=x={ax + 36}:y={ay + 150}[v]") if etiket else \
             (f"[0:v][1:v]overlay=x='{x}':y='{y}':eval=frame[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(girdi), "-loop", "1", "-i", str(fp),
                        "-loop", "1", "-i", str(ep), "-filter_complex", fc, "-map", "[v]", "-map", "0:a?",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(cikti)], check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi"); ap.add_argument("cikti")
    ap.add_argument("--bicim", default="dikey", choices=list(ALAN))
    ap.add_argument("--etiketsiz", action="store_true", help="'ÖZEL GÖRÜNTÜ' etiketi olmadan yalnızca dolaşan logo (29 Aralık 2026, kullanıcı isteği)")
    a = ap.parse_args()
    uygula(a.girdi, a.cikti, a.bicim, not a.etiketsiz)
    print(a.cikti, "hazır")
