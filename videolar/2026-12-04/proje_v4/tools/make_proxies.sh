#!/usr/bin/env bash
# Full HD render için yüksek kaliteli 1080×1920 kopyalar + önceden bulanıklaştırılmış arka planlar
set -euo pipefail
cd "$(dirname "$0")/../public"; mkdir -p hd
for n in t_dovme t_lohusa t_yayla t_eller t_defter; do
  ffmpeg -hide_banner -loglevel error -y -i video/$n.mp4 -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -preset slow -crf 12 -g 12 -pix_fmt yuv420p -an hd/$n.mp4 &
done; wait
ffmpeg -hide_banner -loglevel error -y -i video/sac_kullanici.mp4 -c:v libx264 -preset slow -crf 12 -g 12 -pix_fmt yuv420p -an hd/sac_kullanici.mp4
ffmpeg -hide_banner -loglevel error -y -i img/sabir_sucuk_ekmek.jpg -vf "scale=5000:-2:flags=lanczos" -q:v 2 hd/sabir_sucuk_ekmek.jpg
ffmpeg -hide_banner -loglevel error -y -i img/sabir_sucuk_ekmek.jpg -vf "scale=1800:-2:flags=lanczos" -q:v 2 hd/sabir_sucuk_tile.jpg
# CSS blur yerine önceden işlenmiş bulanık katmanlar
ffmpeg -hide_banner -loglevel error -y -i video/sac_kullanici.mp4 -vf "scale=360:-2,gblur=sigma=16,scale=720:-2" -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -an video/sac_bg.mp4
ffmpeg -hide_banner -loglevel error -y -i img/sabir_festival.jpg -vf "scale=430:-2,gblur=sigma=14,scale=860:-2" -q:v 3 img/festival_bg.jpg
ffmpeg -hide_banner -loglevel error -y -i img/sabir_sucuk_ekmek.jpg -vf "scale=2064:-2,gblur=sigma=13" -q:v 3 img/sucuk_blur.jpg
