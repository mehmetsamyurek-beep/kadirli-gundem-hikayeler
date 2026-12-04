#!/usr/bin/env python3
"""Seslendirmeyi kurgu temposuna göre düzenler ve kelime zamanlarını yeniden hesaplar.

Girdi : public/audio/vo_raw.mp3      (ElevenLabs, ses: "Cem - Deep documentary narrator", eleven_v4)
        tools/vo_words_raw.json      (ElevenLabs kelime zaman damgaları)
Çıktı : public/audio/vo.wav          (temizlenmiş, nefes araları ayarlanmış, tempo 1.08)
        src/timing.json              (video zaman çizelgesine göre kelime zamanları)

İşlemler:
  * Sıkışık cümle geçişlerine kısa nefes araları eklenir.
  * Uzun [pause] sessizliği 0,5 sn kısaltılır.
  * atempo=1.08 (perdeyi değiştirmeden hafif hızlandırma)
  * Yüksek geçiren filtre, hafif sıcaklık / netlik EQ'su, yumuşak kompresör.
"""
import json, subprocess, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "public/audio/vo_raw.mp3")
OUT = os.path.join(ROOT, "public/audio/vo.wav")
WORDS = os.path.join(ROOT, "tools/vo_words_raw.json")
TIMING = os.path.join(ROOT, "src/timing.json")

TEMPO = 1.08
OFFSET = 0.40  # VO'nun videoda başladığı an (sn)

# (ham zaman, eylem, süre)  +: sessizlik ekle, -: [t, t+süre] aralığını sil
EDITS = [
    (17.77, "+", 0.25),   # "batırılır." -> "Eskiden"
    (22.44, "+", 0.35),   # "var." -> "Kadirli Sucuk Ekmek"
    (27.30, "-", 0.50),   # [pause] kısaltma
    (46.66, "+", 0.30),   # "öğretilsin." -> "Çünkü"
]


def shift(t):
    s = 0.0
    for at, op, d in EDITS:
        if op == "+" and t > at:
            s += d
        elif op == "-" and t > at + d:
            s -= d
    return s


def map_t(t):
    return round((t + shift(t)) / TEMPO + OFFSET, 3)


def build_audio():
    # segment listesi
    segs, cur = [], 0.0
    parts = []
    for at, op, d in EDITS:
        segs.append(("a", cur, at))
        if op == "+":
            segs.append(("s", d))
            cur = at
        else:
            cur = at + d
    segs.append(("a", cur, None))
    fc, labels = [], []
    for i, s in enumerate(segs):
        if s[0] == "a":
            end = f":end={s[2]}" if s[2] is not None else ""
            fc.append(f"[0:a]atrim=start={s[1]}{end},asetpts=PTS-STARTPTS[p{i}]")
        else:
            fc.append(f"anullsrc=r=44100:cl=mono,atrim=duration={s[1]}[p{i}]")
        labels.append(f"[p{i}]")
    fc.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[cat]")
    fc.append(
        "[cat]aresample=48000,"
        f"atempo={TEMPO},"
        "highpass=f=70,"
        "equalizer=f=180:t=q:w=1:g=1.5,"      # sıcaklık
        "equalizer=f=3200:t=q:w=1.2:g=1.5,"   # anlaşılırlık
        "equalizer=f=7500:t=q:w=2:g=-2,"      # sert sibilansı yumuşat
        "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
        f"adelay=delays={int(OFFSET*1000)}:all=1,"
        "apad=pad_dur=0.6,loudnorm=I=-16:TP=-2:LRA=9[out]"
    )
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", RAW, "-filter_complex", ";".join(fc),
           "-map", "[out]", "-ac", "2", "-ar", "48000", OUT]
    subprocess.run(cmd, check=True)


def build_timing():
    words = json.load(open(WORDS, encoding="utf-8"))
    out = [{"w": x["w"], "s": map_t(x["s"]), "e": map_t(x["e"])} for x in words]
    json.dump({"tempo": TEMPO, "offset": OFFSET, "words": out}, open(TIMING, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    build_audio()
    w = build_timing()
    print("son kelime:", w[-1])
