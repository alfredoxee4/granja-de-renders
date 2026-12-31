# Reel 1: encargo completo para que Astra lo termine sola

“Le dije a mi esposa que cociné 3 horas”, 33,40 s, 1080x1920 a 60 cuadros. La imagen y las letras ya están armadas y revisadas. Falta tu oído, tu revisión de todos los cuadros y la unión final. Si Claude no contesta, sigue sola hasta el final con esta hoja.

## Qué hay en la rama `apoyo/real-good-reel1`
- `video_v1_con_sonido.mp4`: imagen, letras y tu mezcla1 con los tres bips 7 dB más fuertes. Es lo que se revisa.
- `limpio.partes/`: la imagen sin letras en máxima calidad. Se une con `cat limpio.partes/* > limpio.mp4`.
- `letras/` (Remotion) y `letras.partes/`, las letras con transparencia: `cat letras.partes/* > letras.mov`. Textos y tiempos en `letras/src/linea.json`: `a` y `b` son cuadros, `y` es la altura.
- `codigo/`: `montaje.py`, `arma.sh`, `une.sh`.
- `REVISION.md`: cómo revisar.

## Pasos
1. Termina de oír tus efectos uno por uno y pule la mezcla. Bips con pico cerca de −14,5 dB, volumen total −14 LUFS, pico máximo −1 dB, 33,40 s exactos. La voz siempre manda.
2. Haz la prueba a ciegas y mira todos los cuadros con sonido (`REVISION.md`). Escribe `INFORME.md`, con **LISTO** o **FALTA** arriba.
3. Arregla lo que encuentres:
   - Sonido: tus archivos de `codigo/`.
   - Un texto o su tiempo: cambia `linea.json`, instala con `npm ci` y renderiza con `npx remotion render src/index.tsx Letras letras.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --concurrency=2`. Los emojis van en `letras/public/emoji/`.
   - Imagen: no la rehagas entera. Si un fallo es grave, apúntalo con el segundo exacto.
4. Une la versión final:
   ```
   ffmpeg -i limpio.mp4 -i letras.mov -i mezcla.wav -filter_complex "[0:v]format=yuv444p[b];[1:v]format=yuva444p[l];[b][l]overlay=0:0:format=yuv444,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 12 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 60 -c:a aac -b:a 320k -ar 48000 -aac_tns 0 -aac_pns 0 -movflags +faststart "final.mp4"
   ```
5. Comprueba: 2004 cuadros, 33,40 s, volumen, y míralo otra vez completo con sonido.
6. Guárdalo como `Le dije a mi esposa que cocine 3 horas - PARA VER.mp4` en `~/Documents/real-good-cuatro.noindex/reel1/entrega/` y súbelo a `entrega/real-good-reel1`. Si pesa más de 95 MB, en partes con `split -b 90m`.

## Lo que no se toca
- No publiques nada, ni lo mandes a la marca, ni lo pongas en Jottacloud: primero Alfredo tiene que verlo y decir que sí.
- Los datos de la caja están comprobados: 26 g de proteína, 6 minutos en el microondas, las capas son de pollo.
- Nada tapa caras, comida ni caja. Los niños no se ven, solo se oye el grito real del final.
- Música: “Spicy”, de Giulio Cercato. La misma en todas las redes. La marca pide el enlace.
- Pro con cuidado: una sola Astra en este hilo, más de 35 % de memoria libre antes de renderizar, `nice -n 15` y pocas tareas a la vez.
- Tripo AI: Alfredo dio permiso (31 dic) para usar sus puntos en 3D si aportan algo. Aquí la imagen ya está bien: úsalo solo si tu revisión encuentra un objeto que haya que rehacer.
