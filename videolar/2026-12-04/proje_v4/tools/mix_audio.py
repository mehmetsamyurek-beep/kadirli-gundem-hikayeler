#!/usr/bin/env python3
"""Son ses miksajı (FFmpeg).

Katmanlar: seslendirme (vo.wav) + Anadolu esintili sinematik müzik (VO altında sidechain ile kısılır)
+ sac cızırtısı, spatula, bıçak, geçiş sesleri, darbe, mutfak ambiyansı.
Tüm müzik ve efektler ElevenLabs ile bu proje için üretildi (kullanım hakkı hesabın planına bağlıdır).
Hedef: −14 LUFS entegre, −1 dBTP, 48 kHz stereo. Çıktı: public/audio/mix.wav
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda n: os.path.join(ROOT, "public/audio", n)
T = json.load(open(os.path.join(ROOT, "src/timing.json"), encoding="utf-8"))
FPS = 30
ws = lambda i: round(T["words"][i]["s"] * FPS)
fr = lambda f: f / FPS
TOTAL = round(53.5 * FPS) / FPS

# Sahne sınırları (src/timing.ts ile aynı)
SC = {
    "sacFull": ws(16) - 2, "malzeme": ws(23) - 8, "yag": ws(30) - 2, "tabla": ws(37) - 4,
    "ci": ws(48) - 5, "donus": ws(57) - 8, "dovme": ws(64) - 6, "akit": ws(68) - 4,
    "dogrambac": ws(71) - 4, "eller": ws(74) - 4, "oneri": ws(85) - 5, "kultur": ws(94) - 4,
    "final": ws(99) - 6,
}
S = {k: fr(v) for k, v in SC.items()}

# (dosya, başlangıç sn, kazanç dB, [kırp_başı, süre], fade_in, fade_out)
events = [
    ("sfx_spatula.mp3", fr(ws(21)) - 0.12, -9, (0, 2.2), 0.01, 0.6),
    ("sfx_knife.mp3", fr(ws(23)) - 0.18, -11, (0, 1.6), 0.01, 0.5),
    ("sfx_whoosh.mp3", S["malzeme"] - 0.35, -17, (0, 1.4), 0.05, 0.6),
    ("sfx_whoosh2.mp3", S["ci"] - 0.45, -15, (0, 1.6), 0.05, 0.7),
    ("sfx_boom.mp3", S["donus"] - 0.05, -9, (0, 3.6), 0.0, 1.8),
    ("sfx_whoosh.mp3", S["dovme"] - 0.30, -18, (0, 1.3), 0.05, 0.5),
    ("sfx_whoosh2.mp3", S["akit"] - 0.30, -19, (0, 1.3), 0.05, 0.5),
    ("sfx_whoosh.mp3", S["dogrambac"] - 0.30, -19, (0, 1.3), 0.05, 0.5),
    ("sfx_whoosh2.mp3", S["final"] - 0.40, -17, (0, 1.5), 0.05, 0.7),
]

inputs = ["-i", A("vo.wav"), "-i", A("music.mp3"), "-i", A("sfx_sizzle.mp3"), "-i", A("sfx_ambience.mp3")]
for e in events:
    inputs += ["-i", A(e[0])]

fc = []
fc.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=%.3f,asplit=2[vo][key]" % TOTAL)
# Müzik: açılışta cızırtıya yer bırakmak için alçak başlar, "Ama" dönüşünde kısa bir nefes (dip), sonda yükselip söner
dip = S["donus"]
fc.append(
    "[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.3f,asetpts=N/SR/TB,"
    "volume='if(lt(t,2.2),0.55+0.45*t/2.2,1)*if(between(t,%.2f,%.2f),0.35,1)':eval=frame,"
    "afade=t=in:d=1.2,afade=t=out:st=%.3f:d=2.2,volume=-6dB[mus]" % (TOTAL, dip - 0.35, dip + 0.9, TOTAL - 2.2)
)
fc.append("[mus][key]sidechaincompress=threshold=0.035:ratio=6:attack=25:release=420:makeup=1[musd]")
# Sac cızırtısı: açılışta önde, anlatım başlayınca geri çekilir, yağ sahnesi bitince söner
sz_end = S["tabla"] + 0.6
fc.append(
    "[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.3f,asetpts=N/SR/TB,"
    "volume='if(lt(t,0.45),1.0,if(lt(t,1.2),1.0-0.45*(t-0.45)/0.75,0.55))':eval=frame,"
    "afade=t=in:d=0.08,afade=t=out:st=%.3f:d=1.4,volume=-7dB[siz]" % (sz_end, sz_end - 1.4)
)
amb_st, amb_end = S["eller"] - 0.3, S["final"] + 0.4
fc.append(
    "[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.3f,asetpts=N/SR/TB,"
    "afade=t=in:d=1.5,afade=t=out:st=%.3f:d=1.6,volume=-22dB,adelay=delays=%d:all=1[amb]"
    % (amb_end - amb_st, amb_end - amb_st - 1.6, round(amb_st * 1000))
)
labels = ["[vo]", "[musd]", "[siz]", "[amb]"]
for k, (f, st, g, (ss, d), fi, fo) in enumerate(events):
    idx = 4 + k
    lab = "[e%d]" % k
    fc.append(
        "[%d:a]aresample=48000,aformat=channel_layouts=stereo,atrim=%.3f:%.3f,asetpts=N/SR/TB,"
        "afade=t=in:d=%.3f,afade=t=out:st=%.3f:d=%.3f,volume=%ddB,adelay=delays=%d:all=1%s"
        % (idx, ss, ss + d, max(fi, 0.001), d - fo, fo, g, round(max(st, 0) * 1000), lab)
    )
    labels.append(lab)
fc.append(
    "%samix=inputs=%d:normalize=0:duration=longest,atrim=0:%.3f,"
    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary,alimiter=limit=0.89:level=false,aresample=48000[out]"
    % ("".join(labels), len(labels), TOTAL)
)
out = A("mix.wav")
cmd = ["ffmpeg", "-y", "-hide_banner"] + inputs + ["-filter_complex", ";".join(fc), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_s16le", out]
subprocess.run(cmd, check=True)
print("yazıldı:", out)
print({k: round(v, 2) for k, v in S.items()})
