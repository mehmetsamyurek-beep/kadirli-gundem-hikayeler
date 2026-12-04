#!/usr/bin/env python3
"""Kullanıcının gönderdiği sac videosunu v3 kurgusundan temiz olarak geri kazanır.

Orijinal dosya bu oturumda yok; v3 videosunun ilk 6,75 sn'si bu çekimdir. v3'te altyazı (y≥1320)
ve alttan siyaha giden bir karartma (y≈1080'den başlıyor) vardı. Karartma çarpımsaldır
(out = in·k(y)); k(y) ilk karede (karartmasız) ve sonraki karelerde satır ortalamalarından ölçülür,
sonra ters uygulanır. Altyazıların olduğu bölge (y≥1310) tamamen dışarıda bırakılır.

Çıktı: public/video/sac_kullanici.mp4  (1080×1300, 30 fps, 6,75 sn, sessiz)
"""
import subprocess, sys, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "../Kadirli_Lezzetleri_v3_Instagram_1080p.mp4")
OUT = os.path.join(ROOT, "public/video/sac_kullanici.mp4")
W, H = 1080, 1920
Y0, Y1 = 10, 1310          # kullanılacak satırlar
DUR = 6.75

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-t", str(DUR), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
n = len(frames)
print("kare:", n)

rowmean = frames.astype(np.float32).mean(axis=(2, 3))     # (n, H)
ref = rowmean[0] + 1e-3
ratio = rowmean / ref                                     # (n, H)

# Tam karartma profili: 1,2 sn sonrası karelerin medyanı, satır yönünde yumuşatılmış
full = np.median(ratio[int(1.2 * 30):], axis=0)
k = np.convolve(full, np.ones(25) / 25, mode="same")
k[:1040] = 1.0
k = np.clip(k, 0.15, 1.0)
# Karartmanın açılma eğrisi (alt satırlar referans)
bottom = ratio[:, 1540:1900].mean(axis=1)
fb = full[1540:1900].mean()
a = np.clip((1 - bottom) / (1 - fb), 0, 1)
a[int(1.2 * 30):] = 1.0
print("açılma a(t) ilk 30 kare:", np.round(a[:30], 2))

out = np.empty((n, Y1 - Y0, W, 3), np.uint8)
for i in range(n):
    kk = 1 - a[i] * (1 - k[Y0:Y1])                       # bu karedeki çarpan
    f = frames[i, Y0:Y1].astype(np.float32) / kk[:, None, None]
    out[i] = np.clip(f, 0, 255).astype(np.uint8)

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                      "-s", f"{W}x{Y1 - Y0}", "-r", "30", "-i", "-",
                      "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-pix_fmt", "yuv420p", OUT],
                     stdin=subprocess.PIPE)
p.stdin.write(out.tobytes()); p.stdin.close(); p.wait()
print("yazıldı:", OUT, out.shape)
