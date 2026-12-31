#!/bin/bash
# arma la imagen completa en 4 pedazos y le pone las letras
cd /root/w; C=(0 501 1002 1503 2004)
for i in 0 1 2 3; do OMP_NUM_THREADS=1 rv/bin/python montaje.py sal/p$i.mp4 ${C[$i]} ${C[$((i+1))]} & done; wait
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > sal/l.txt
ffmpeg -v error -y -f concat -safe 0 -i sal/l.txt -c copy sal/limpio.mp4
ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,r_frame_rate -of csv=p=0 sal/limpio.mp4
