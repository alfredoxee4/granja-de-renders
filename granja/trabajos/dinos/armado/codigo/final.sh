#!/bin/bash
# final.sh : trae las escenas que faltan, las une, arma la imagen final y la sube al repo en partes. Se puede repetir.
. /root/w/venv/bin/activate; cd /home/claude/granja-de-renders
FIN=$((SECONDS+${1:-540}))
while :; do
  for e in "e8-u3 p8b" "e5-u3 p5" "e7-u3 p7" "e4-u3 p4"; do set -- $e; [ -f /root/w/cg/$2.ok ] && continue
    git ls-remote --heads origin "resultados/dinos-$1" | grep -q . && /root/w/junta.sh dinos-$1 $2 | tail -1 && touch /root/w/cg/$2.ok && rm -rf /root/w/cg/raw_dinos-$1; done
  [ $(ls /root/w/cg/p4.ok /root/w/cg/p5.ok /root/w/cg/p7.ok /root/w/cg/p8b.ok 2>/dev/null | wc -l) = 4 ] && break
  [ $SECONDS -gt $FIN ] && { echo FALTAN; ls /root/w/cg/*.ok; exit 1; }; sleep 20
done
cd /root/w; mkdir -p cg/e4; for i in $(seq -f %04g 1 300); do ln -sf ../p4/c_$i.png cg/e4/$i.png; done; for i in $(seq -f %04g 205 352); do ln -sf ../p8b/c_$i.png cg/e8/$i.png; done
python mont/une.py 5 cg/p5 >/dev/null 2>&1; python mont/une.py 7 cg/p7 >/dev/null 2>&1
for n in "1 192" "2 72" "3 118" "4 300" "5 125" "6 234" "7 96" "8 352"; do set -- $n; [ $(ls -L cg/e$1 | wc -l) -ge $2 ] || echo "OJO e$1 incompleta"; done
python mont/arma.py /root/w/imagen_final.mp4 1080 12 2>/dev/null; ffprobe -v error -count_packets -show_entries stream=nb_read_packets,r_frame_rate,width,height -of csv imagen_final.mp4; ls -la imagen_final.mp4; echo LISTO
