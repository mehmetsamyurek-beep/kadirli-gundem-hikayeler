#!/usr/bin/env bash
# Sessiz 4K render + miks → teslim dosyaları
set -euo pipefail
cd "$(dirname "$0")/.."
O=out
ffmpeg -hide_banner -loglevel error -y -i $O/silent_4k.mp4 -i public/audio/mix.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart \
  $O/Kadirli_Lezzetleri_4K.mp4
ffmpeg -hide_banner -loglevel error -y -i $O/Kadirli_Lezzetleri_4K.mp4 \
  -vf "scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 17 -profile:v high -level 4.1 \
  -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $O/Kadirli_Lezzetleri_Instagram_1080p.mp4
npx remotion still Kapak $O/Kadirli_Lezzetleri_Kapak.png --scale=2 --image-format=png
ls -la $O
