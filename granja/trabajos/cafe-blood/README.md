# Prueba de Bloodshot y Cycles en CPU

Prueba de integración del lector de escenas de Bloodshot con el reparto de cuadros de la granja. El objetivo es cuantificar la diferencia entre Cycles 5.3.1 en CPU y en CUDA para una animación de cámara continua con materiales, desenfoque, vapor y oclusiones en movimiento. Se evalúan dos variantes de 360 fotogramas con una semilla fija, a 1080 × 1920, 60 Hz y un máximo de 128 muestras adaptativas.

## Entradas

* Los seis archivos de `desayuno/` describen la escena. Los dos archivos `.dat.gz` son las exportaciones de esa misma escena en Bloodshot 0.1.2 y contienen exclusivamente geometría, materiales, cámara y animación. La variante Texturas también incluye trece pares de mapas de color y relieve.
* `fotografia.py` contiene el mismo lector, materiales, luces y trayectorias que utiliza la versión de GPU.
* `referencias.py` calcula el patrón de control a partir de las imágenes de GPU, en carpetas 0 y 1 con nombres de cinco cifras desde 00000.png. El archivo `referencia.npz` incluye 27 × 48 promedios de color por fotograma.
* `comparar.py` verifica los datos de entrada, arma la escena en CPU y evalúa cada imagen. Una diferencia media mayor que 4 o un percentil 99 mayor que 25 niveles sobre 255 indica una discrepancia. El informe de la granja comprueba además la continuidad y los fotogramas repetidos.

## Verificación local

Desde esta carpeta, con Python 3.13, bpy 5.3.1, numpy y Pillow, la siguiente prueba arma y recorre la escena sin calcular los píxeles.

```sh
python comparar.py Texturas 0,104,144,324 /tmp/cafe-prueba --solo-montaje
```

Para probar el cálculo de píxeles, se omite `--solo-montaje`. Los PNG completos de la prueba en paralelo se guardan en los artefactos de cada tarea. El resumen queda en la rama de resultados y permite comparar el tiempo de cálculo con el tiempo total de Actions.
