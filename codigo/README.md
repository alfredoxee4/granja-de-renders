# Sonido del reel 1 · 31 de diciembre

## Archivos entregados

Los tres WAV duran 1.624.000 muestras por canal, 800 muestras por cuadro. Tienen 48 kHz, 24 bits y dos canales. La mezcla se puede usar desde la primera muestra con ganancia unitaria.

Para reconstruirla desde las pistas, colocar `voz.wav` y `musica.wav` en cero y sumar cada archivo de `efectos/` a partir de la muestra más próxima a su tiempo de entrada. Los niveles y el panorama ya están aplicados. Cada fila de `efectos` en [niveles.json](niveles.json) contiene, en orden, nombre, inicio en segundos, duración en segundos y pico en dBFS. Las [notas](../sonido/NOTAS.md) describen los 42 sonidos y las decisiones de montaje.

## Repetir la mezcla en esta Mac

Ejecutar desde la raíz de reel1, una tarea a la vez. Antes de cada orden con carga, comprobar más de 35 % de memoria libre y al menos 5 GB disponibles. Se necesitan FFmpeg y Python con NumPy, SciPy, SoundFile y pyloudnorm. Ningún paso reproduce audio por los altavoces.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHON_AUDIO=/Users/alfredoxee4/piano-build/venv/bin/python
comprobar_recursos_reel() {
  libre=$(memory_pressure | awk '/free percentage/{print int($NF)}')
  disco=$(df -k . | awk 'NR==2{print $4}')
  [ "$libre" -gt 35 ] && [ "$disco" -ge 5242880 ]
}
comprobar_recursos_reel && nice -n 15 "$PYTHON_AUDIO" entrega/codigo/entregar.py --entrega
comprobar_recursos_reel && nice -n 15 "$PYTHON_AUDIO" entrega/codigo/mezcla.py 31
comprobar_recursos_reel && nice -n 15 "$PYTHON_AUDIO" entrega/codigo/revisar.py 31
comprobar_recursos_reel && nice -n 15 "$PYTHON_AUDIO" entrega/codigo/entregar.py
```

- `entregar.py --entrega` comprueba los archivos que ya están en entrega, incluida la suma, los bips y el silencio de la voz y la música desde 31,950 s.
- `mezcla.py` vuelve a montar los originales locales y deja los WAV de prueba en `trabajo/sonido/dic31/`. Para el cierre de "mismo" se necesitan 112 ms de la nota de voz de Alfredo. La fuente permanece fuera de la entrega.
- `revisar.py` prepara las pruebas de pantalla negra en `trabajo/sonido/`. Incluye la palabra en bucle, la frase aislada, mono de 350 a 7000 Hz, los efectos solos y el empalme del reel.
- `entregar.py` valida esa copia de prueba. Para reemplazar las pistas tras la escucha se usa la opción `--guardar`. La mezcla se sustituye en último lugar.

## Video

La pista visual va por copia. La escala de tiempo del contenedor permite representar exactamente la duración de los dos flujos. Con los archivos locales se puede hacer una copia de control sin sobrescribir el MP4 revisado.

```sh
comprobar_recursos_reel && nice -n 15 ffmpeg -nostdin -n -threads 1 -i imagen_final.mp4 -threads 1 -i entrega/sonido/mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -aac_tns 0 -aac_pns 0 -threads:a 1 -movie_timescale 48000 -movflags +faststart "trabajo/control_v2.mp4"
```

Desde la carpeta `para_ver_v2.partes` se recupera el MP4 idéntico concatenando `paa`, `pab` y `pac` en ese orden. [md5.txt](../para_ver_v2.partes/md5.txt) contiene el MD5 del archivo completo y el de cada parte.

```sh
test ! -e "PARA VER v2.mp4" && nice -n 15 cat paa pab pac > "PARA VER v2.mp4"
nice -n 15 md5 -q "PARA VER v2.mp4"
```
