# Reel 1: cambios que pidió Alfredo (31 dic)

Le encantó. Pidió dos cosas. La imagen y las letras ya están hechas; a ti te toca SOLO el sonido y mirar el resultado. Lo demás no se toca.

Imagen final con letras y sin sonido: `cat imagen.partes/* > imagen_final.mp4` (33,8333 s, 2030 cuadros). Hasta 31,95 s está idéntica en tiempos; solo cambia la cola.

## 1. “Mismito” pasa a “mismo” (6,84 a 7,99 s del reel)
“Son muchos diminutivos”. Tiene que decir **“Y que el queso, pues lo rallé yo mismo”**, con su misma voz.
- En `voz/A.wav`: “yo” 7,90–7,94 y “mismito” 7,98–8,24 (reel = archivo − 0,25). Prueba “mism” más la “o” final de la misma palabra, respetando tono y caída de frase. Si no, busca un “mismo” suyo en sus otros clips.
- Nada de voz inventada ni de otra persona. Óyelo aislado, en frase, en teléfono y en bucle hasta que no se note.
- Si se nota, no lo dejes pasar: escribe **PEDIR GRABACIÓN** arriba del informe y entrega de repuesto la frase terminada en “pues lo rallé yo”, que también suena completa.

## 2. Final sin el grito de los niños (31,95 a 33,83 s)
No se entendía. Quita todo el audio real de esa cola (grito y voz). Ahora él se queda pensando a media velocidad, aparece “¿Y ahora qué le digo? 😅” en 32,28 s, en 33,35 s se acerca al teléfono y se va.
- La música se corta en seco en 31,95 s, justo después de “amasar”, y queda un silencio incómodo con un poquito de ambiente. Un solo toque gracioso y discreto con el letrero, si suma. Un movimiento corto cuando se va, y que empalme con el primer golpe del reel.

## 3. Entregar
1. Guarda `sonido/mezcla.wav` nueva: 1.624.000 muestras a 48 kHz, −14 LUFS, pico −1 dB.
2. `ffmpeg -i imagen_final.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -aac_tns 0 -aac_pns 0 -movflags +faststart "PARA VER v2.mp4"`. Para subirlo a la rama, en partes: `split -b 45m`.
3. Míralo completo con sonido. `INFORME.md` con **LISTO**, **PEDIR GRABACIÓN** o **FALTA** arriba y, si algo falla, el segundo exacto.
