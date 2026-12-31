#!/bin/bash
# une.sh SALIDA [dB extra de los bips]
S=/root/w/son/sonido; X=${2:-6}
g=$(python3 -c "print(10**($X/20)-1)")
ffmpeg -v error -y -i $S/mezcla.wav -i $S/efectos/22_bip_1.wav -i $S/efectos/23_bip_2.wav -i $S/efectos/24_bip_3.wav -filter_complex "[1]adelay=9650:all=1,volume=$g[a];[2]adelay=10100:all=1,volume=$g[b];[3]adelay=10550:all=1,volume=$g[c];[0][a][b][c]amix=4:normalize=0:duration=first,atrim=0:33.4[o]" -map "[o]" -c:a pcm_s24le /root/w/son/mezcla_bips.wav
ffmpeg -v error -y -i /root/w/sal/video_v1.mp4 -i /root/w/son/mezcla_bips.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -aac_tns 0 -aac_pns 0 -movflags +faststart "$1"
