#!/usr/bin/env python3
"""timing.json'dan tam seslendirme metniyle SRT üretir (en fazla 2 satır, ~42 karakter/satır)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(ROOT, "src/timing.json"), encoding="utf-8"))["words"]
# Altyazı blokları (kelime indeksleri, dahil)
BLOCKS = [(0,5),(6,10),(11,15),(16,22),(23,29),(30,36),(37,39),(40,47),(48,56),(57,63),(64,67),(68,70),(71,73),
          (74,79),(80,84),(85,87),(88,93),(94,98),(99,106),(107,109)]
def ts(t):
    ms = int(round(t*1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def wrap(words, n=42):
    text = " ".join(words)
    if len(text) <= n: return text
    best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return " ".join(words[:best]) + "\n" + " ".join(words[best:])
out = []
for k, (a, b) in enumerate(BLOCKS):
    st = W[a]["s"] - 0.05
    en = min(W[b]["e"] + 0.35, W[BLOCKS[k+1][0]]["s"] - 0.08) if k + 1 < len(BLOCKS) else W[b]["e"] + 1.2
    out.append(f"{k+1}\n{ts(st)} --> {ts(en)}\n{wrap([w['w'] for w in W[a:b+1]])}\n")
p = os.path.join(ROOT, "out/Kadirli_Lezzetleri.srt")
open(p, "w", encoding="utf-8").write("\n".join(out))
print(open(p, encoding="utf-8").read())
