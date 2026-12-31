# Reproducir el sonido del reel 1

El montaje usa los originales de `voz/`, los dos clips DJI, `Video_267440.mp4`, las pistas de audio de `escenas/` y `material/musica/Spicy.mp4`. No requiere modelos ni servicios de generación. Se necesitan FFmpeg y Python con NumPy, SciPy, SoundFile y pyloudnorm.

Ejecutar desde la raíz de reel1. Comprobar con `memory_pressure -Q` que haya más del 30 % libre antes de cada proceso de audio. Ejecutar una orden cada vez.

```sh
export PYTHONDONTWRITEBYTECODE=1
export PYTHON_AUDIO=/Users/alfredoxee4/piano-build/venv/bin/python
memory_pressure -Q
"$PYTHON_AUDIO" entrega/codigo/mezcla.py 3
memory_pressure -Q
"$PYTHON_AUDIO" entrega/codigo/revisar.py 3
memory_pressure -Q
"$PYTHON_AUDIO" entrega/codigo/entregar.py
```

- `mezcla.py` monta voz, música y efectos a 48 kHz, ajusta el nivel con detección enlazada y escribe la candidata en `trabajo/sonido/v2/`. El número del argumento identifica la copia de escucha, no cambia el audio.
- `revisar.py` comprueba la suma y genera los MP4 de pantalla negra de los efectos aislados, el filtrado de teléfono y el empalme. El archivo de efectos aislados está normalizado para escuchar detalles. Los niveles de entrega figuran en `niveles.json` y en las notas.
- `entregar.py` comprueba la candidata. Sólo la opción `--guardar` sustituye los WAV locales y el inventario de niveles tras la escucha. La mezcla se sustituye al final mediante cambio de nombre. No se toca el video original.

Para reconstruir el WAV con las pistas entregadas, colocar `voz.wav` y `musica.wav` en cero y sumar cada efecto estéreo en la muestra más cercana a su hora de inicio, sin volver a aplicar volumen, panorama ni limitador. Cada fila de `niveles.json` en `efectos` contiene el nombre sin extensión, el inicio en segundos, la duración en segundos y el pico de muestra en dBFS. Todas las pistas incluyen la misma ganancia final.

