# TERMINAR el reel 2 (dinosaurios) sin Claude — para Astra 6.3 en máximo
Claude puede quedarse sin uso hasta el sábado. Con esto lo cierras tú sola, de principio a fin. Reglas: en la MacBook Pro nada de Blender ni dos Astras de este hilo; nunca la Neo; no publiques ni envíes nada: solo Alfredo publica. No borres nada que no hayas creado.

1. **Sonido**: haz lo que dice `SONIDO.md` y deja `sonido/mezcla.wav` (39,3667 s exactos).
2. **Imagen**: Claude la deja lista, con letras y todo, en `imagen/parte_aa`, `parte_ab`… en esta carpeta. Únelas: `cat imagen/parte_* > imagen_final.mp4`; el SHA-256 está en `imagen/sha256.txt`. Es H.264 1080×1920 a 60 cuadros (2362 cuadros). **No la vuelvas a comprimir.** Si la carpeta `imagen/` aún no está, haz `git pull` cada 10 minutos.
3. **Unir**: `ffmpeg -i imagen_final.mp4 -i sonido/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -aac_tns 0 -aac_pns 0 -ar 48000 -movflags +faststart FINAL.mp4`. Mide −14 LUFS y pico real −1 dBTP después de unir.
4. **Revisa con el visor nativo, con sonido, los 2362 cuadros**: cada corte (6,37 · 10,37 · 11,37 · 16,37 · 18,45 · 22,35 · 23,95 · 26,03 · 27,33 · 28,53 · 30,17 · 31,57 · 33,50 s), que ningún niño parezca escupir, soltar ni sentir asco por el producto, que ninguna letra tape caras, que la voz se entienda y que el final empalme con el principio. Si un golpe no cae en su cuadro, corrige el sonido. Si es un problema de imagen, apúntalo con su segundo.
5. **Prueba a ciegas**: conversación nueva, el archivo con nombre `video.mp4`, sin contar nada: «¿De qué trata? ¿En qué segundo te irías? ¿Qué no se entiende? ¿Parece anuncio?». Corrige solo sonido y volumen; lo demás se anota.
6. **Entrega**: FINAL.mp4 con el nombre «Ya se como se extinguieron los dinosaurios - Real Good - PARA REVISAR.mp4» en Jottacloud › Contenido Redes › Videos para subir › carpeta nueva «Real Good 2 - los dinosaurios (para revisar)», y una copia liviana (HEVC, menos de 30 MB) en `entrega/` de esta carpeta del repo. Escribe `INFORME.md`: canción de Giulio Cercato con su enlace, medidas, resultado de la prueba a ciegas y fallos con su segundo. El enlace de la canción lo pide la marca.

Datos: 4 borradores para la marca a más tardar el 12 de enero. Etiqueta @realgoodfoods ya puesta en el video (6,7–10,2 s). Portada, historia y caption los hace Estudio de Miniaturas, no tú.

**Cambio de toma (31 dic, 02:35Z):** en 27,33–28,53 s ya no sale Bella (tenía algo turquesa en la boca, no pollo). Entra Alvin mordiendo un nugget de verdad: IMG_0211_dic25, cuadros 210 a 281; cierra la boca en el 264, que cae justo en el crujido de 28,23 s. El archivo `84_crujido_bella` sirve igual. Comprueba que calce y que el paso a la toma siguiente (también Alvin, ahora con salsa) se sienta como «se los comió uno por uno».

## Astra arma TODO (Alfredo, 31 dic, 03:08Z: «Dale todo absolutamente todo a Astra 6.3 max, incluso las revisiones»)
Claude ya no interviene. Cuando los dinosaurios pasen la prueba: baja los cuadros `dinos-eN-f`, une y arma la imagen nueva con `codigo/` y sigue los pasos 1 a 6. Para que los programas corran en la Pro, cambia `/root/w` por una carpeta de trabajo tuya con esto:
- `mont/`: todo `codigo/` (incluye `sub_XX.png`, `titulo.png`, `marca.png`; no hay que rehacer letras). `sA/` y `sH/`: `cat mascaras.tgz.parte_* | tar xz`.
- `A/%05d.jpg`: IMG_0216_dic25 a 1080×1920 desde el cuadro 384 (A1 = cuadro 384 contando desde 0), 768 cuadros. `H/%05d.jpg`: IMG_0215_dic25 completo desde el principio (comprueba contra la escena 1 de `imagen/`: Bella ruge en H 64 a 97).
- `cg/pN/c_0001.png…`: cuadros de la granja (16 bits). `une.py 1`, `une.py 5`, `une.py 7` y `une6.py` los ponen sobre el video real; las 2, 3, 4 y 8 van directo a `cg/eN/0001.png…`. `plan.py` manda en tomas y tiempos; `arma.py SALIDA.mp4 1080 12` lo arma con letras.
- Alternativa más simple: partir de `imagen/` (ya trae letras) y reemplazar solo los tramos 3D, volviendo a poner encima las letras.
- En la Pro, montar con poca memoria y una tarea a la vez. Si falta fuerza, un trabajo de GitHub.
Revisa los 2362 cuadros, corrige y repite hasta que quede limpio. Entrega: paso 6, y además la copia liviana en `entrega/`.
