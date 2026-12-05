#!/usr/bin/env python3
"""Haber videosunu Instagram hikâyesine hazırlar.

Kullanım:
  python3 video_hikaye.py <girdi_video> <cikti.mp4> --kaynak "NTV" [--baslik "Kısa başlık"] [--baslangic 0] [--sure 59]

Yaptıkları:
- 1080x1920 (9:16) dikey çerçeve; yatay video bulanık arka plan üzerine ortalanır.
- Ortaya beyaz-kırmızı (renkli) Kadirli Gündem logosu FİLİGRAN olarak, %20 opaklıkla.
- Altta küçük "KAYNAK: <site>" satırı ve @kadirligundem.
- İsteğe bağlı üstte kısa başlık bandı.
- Instagram hikâye sınırları: 3–60 sn, MP4 (H.264 + AAC), < 100 MB. Varsayılan en fazla 59 sn.
"""
import argparse, subprocess, tempfile, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
LOGO = BASE / "assets" / "Kadirli Gundem logo renkli.png"
W, H = 1080, 1920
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


def overlay_png(kaynak, baslik, path):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # Filigran: renkli logo, ortada, %20 opaklık
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(W * 0.80)
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    a = logo.getchannel("A").point(lambda v: int(v * FILIGRAN_OPAKLIK))
    logo.putalpha(a)
    ov.alpha_composite(logo, ((W - lw) // 2, (H - logo.height) // 2))

    d = ImageDraw.Draw(ov)
    # Üst başlık bandı (isteğe bağlı)
    if baslik:
        f = font(FONT_BOLD, 54)
        lines = wrap(d, baslik.upper(), f, W - 140)[:3]
        lh = 70
        bh = 60 + lh * len(lines)
        d.rounded_rectangle((40, 150, W - 40, 150 + bh), 28, fill=(0, 22, 48, 225))
        d.rectangle((40, 150 + bh - 8, W - 40, 150 + bh), fill=(200, 16, 26, 255))
        y = 150 + 28
        for ln in lines:
            d.text((W // 2, y), ln, font=f, fill="white", anchor="mt")
            y += lh
    # Alt: küçük kaynak satırı + hesap adı
    fk = font(FONT_SEMI, 30)
    txt = f"KAYNAK: {kaynak.upper()}"
    tw = d.textlength(txt, font=fk)
    y0 = H - 230
    d.rounded_rectangle(((W - tw) / 2 - 22, y0 - 10, (W + tw) / 2 + 22, y0 + 46), 18, fill=(0, 0, 0, 150))
    d.text((W // 2, y0 + 18), txt, font=fk, fill=(255, 255, 255, 235), anchor="mm")
    fa = font(FONT_BOLD, 34)
    d.text((W // 2, y0 + 92), "@kadirligundem", font=fa, fill=(255, 255, 255, 240), anchor="mm",
           stroke_width=2, stroke_fill=(0, 0, 0, 160))
    ov.save(path)


def has_audio(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "json", src], capture_output=True, text=True)
    return bool(json.loads(r.stdout or "{}").get("streams"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("girdi")
    ap.add_argument("cikti")
    ap.add_argument("--kaynak", required=True)
    ap.add_argument("--baslik", default="")
    ap.add_argument("--baslangic", type=float, default=0)
    ap.add_argument("--sure", type=float, default=59)
    a = ap.parse_args()
    sure = max(3.5, min(a.sure, 59))

    with tempfile.TemporaryDirectory() as td:
        ovp = str(Path(td) / "ov.png")
        overlay_png(a.kaynak, a.baslik, ovp)
        fc = (
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,eq=brightness=-0.12[bg];"
            f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2[v1];"
            f"[v1][1:v]overlay=0:0,format=yuv420p,fps=30[v]"
        )
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
               "-ss", str(a.baslangic), "-t", str(sure), "-i", a.girdi, "-i", ovp,
               "-filter_complex", fc, "-map", "[v]"]
        if has_audio(a.girdi):
            cmd += ["-map", "0:a:0", "-c:a", "aac", "-b:a", "128k", "-ar", "44100"]
        else:
            # Instagram sessiz videoları da kabul eder ama sessiz ses izi eklemek daha güvenli
            cmd = cmd[:cmd.index("-filter_complex")] + ["-f", "lavfi", "-t", str(sure), "-i",
                  "anullsrc=r=44100:cl=stereo"] + cmd[cmd.index("-filter_complex"):] + \
                  ["-map", "2:a", "-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "8M", "-bufsize", "16M",
                "-movflags", "+faststart", a.cikti]
        subprocess.run(cmd, check=True)
    mb = Path(a.cikti).stat().st_size / 1e6
    print(f"{a.cikti} hazır ({mb:.1f} MB)")
    if mb > 95:
        print("UYARI: 100 MB sınırına yakın; --sure kısaltın.")


if __name__ == "__main__":
    main()
