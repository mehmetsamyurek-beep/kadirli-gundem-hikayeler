#!/usr/bin/env bash
# Sessiz Full HD render + miks → teslim dosyaları
set -euo pipefail
cd "$(dirname "$0")/.."
O=out
ffmpeg -hide_banner -loglevel error -y -i $O/silent_1080.mp4 -i public/audio/mix.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart \
  $O/Kadirli_Lezzetleri_Instagram_1080p.mp4
npx remotion still Kapak $O/Kadirli_Lezzetleri_Kapak.png --scale=2 --image-format=png
ls -la $O
