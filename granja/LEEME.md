# Granja de renders

Reparte los cuadros de una animación entre muchas máquinas y los vuelve a juntar, comprobando que unan perfecto. Sirve para Blender y para cualquier programa que dibuje cuadros, igual en GitHub, en la nube de Claude, en una Mac o en una máquina con tarjeta gráfica.

## Usarla (GitHub, hasta 40 máquinas a la vez)

0. **Limpia la escena.** Este repositorio es público y un `.blend` suele traer dentro las fotos que se usaron de referencia:

   ```bash
   v/bin/python granja/limpiar.py original.blend limpio.blend
   ```

   Quita las fotos de referencia, los textos y lo que no se usa, empaca lo demás, avisa si ve correos, llaves o carpetas personales, y deja `limpio.imagenes.jpg` con todas las imágenes que se quedan dentro. **Hay que mirar esa hoja antes de subir nada.**

   Si algo vuela o se posa sobre una toma real y la escena tiene piezas que **solo recogen sombra** («shadow catcher»), antes de limpiar: `v/bin/python granja/sombras_limpias.py escena.blend salida.blend`. Sin eso salen puntitos negros que cambian de sitio en cada cuadro, sobre todo en plástico oscuro o brillante, y subir las muestras no los quita.

   Si una pieza con muchos triángulos lleva un modificador **«Subdivision»** encendido, aplicarlo antes de limpiar. En los globos de «2027» subía cada cuadro de 0,9 a 4,4 GB de memoria, y la preparación de 2 a 18 segundos: así no cabe en los puestos chicos de Oracle (3 GB) y todas las máquinas pierden ese rato en cada cuadro.

1. **Deja la escena** en `granja/trabajos/NOMBRE/`: el `.blend` con todo empacado (`bpy.ops.file.pack_all()`, menos de 100 MB) y su `trabajo.json`:

   ```json
   {"nombre": "gokart", "archivo": "gokart.blend", "blender": "5.3.1", "formato": "PNG", "bits": 16, "fps": 60,
    "ancho": 1080, "alto": 1920, "muestras": 32, "semilla": 7,
    "escenas": [{"escena": "01_chasis", "cuadros": "1-120"}, {"escena": "02_ruedas", "cuadros": "1-90"}]}
   ```

   Con el limpiador de ruido de Blender encendido, 32 muestras se ven igual que 64 y tardan la mitad (16, la cuarta parte: comparar antes un cuadro). Cada `escena` es el nombre de una escena dentro del `.blend`. Lo que no se ponga (muestras, tamaño) se queda como está en el archivo.

2. **Lánzala.** Sube la escena, prende las máquinas y dice qué corrida es:

   ```bash
   granja/lanzar.sh gokart gokart-prueba "01_chasis:1;02_ruedas:45"     # primero unos cuadros sueltos
   granja/lanzar.sh gokart gokart-v1                                    # el trabajo entero, 40 máquinas
   granja/ver.sh                                                        # cómo va
   granja/parar.sh gokart-v1                                            # frenarla si ya no hace falta: suelta las máquinas en menos de un minuto
   ```

   Lo que hace es escribir `granja/LANZAR.json` y subirlo (se puede hacer a mano):

   ```json
   {"trabajo": "granja/trabajos/gokart/trabajo.json", "maquinas": 40, "etiqueta": "gokart-v1", "solo": "", "entrega": "ffv1"}
   ```

   - `maquinas`: cuántas abrir a la vez. La cuenta permite 40 sumando todos sus repositorios; cada lanzamiento usa 38 como mucho, y así el que llega después arranca enseguida y se van turnando. Las hay el doble de rápidas que otras, así que en trabajos de 5 cuadros o más por máquina el reparto va en tres tandas (pedazos grandes, medianos y chicos): las rápidas toman más pedazos y ayudan a las lentas.
   - `solo`: para repetir cuadros sueltos, `"01_chasis:12-20,33;02_ruedas:7"`. Vacío hace el trabajo entero.
   - `entrega`: `ffv1` (un video por escena, con transparencia y sin pérdida), `prores` (ProRes 4444), `cuadros` (los PNG tal cual) o varios con coma. `nada` es solo para medir velocidades: deja `resumen.json` con lo que se alcanzó a hacer.

3. **Recoge el resultado**, que queda en la rama `resultados/ETIQUETA`: un `.mov` por escena, `muestra.mp4`, `hoja.jpg` y `resumen.json` (qué hizo cada máquina, y avisos de posibles parpadeos):

   ```bash
   granja/recoger.sh gokart-v1 carpeta                          # baja y une los archivos que vinieron en pedazos
   python granja/juntar.py sacar carpeta/01_chasis.mov cuadros  # si hacen falta los PNG de 16 bits con transparencia
   ```

   El `.mov` guarda el tiempo exacto de cada cuadro y se monta tal cual. **No lo pases a `.mkv`**, que redondea el tiempo a milésimas: encima de una toma a 60 cuadros, `overlay` de ffmpeg repetiría uno de cada tres y el movimiento iría a tirones sin que nada avise (medido: de 79 cuadros quedan 53 distintos). Las entregas de antes del 26 de diciembre de 2026 vinieron en `.mkv`: con esas, pon `-r 60` (los cuadros por segundo del trabajo) justo antes de cada `-i escena.mkv`.

   La carpeta compartida del proyecto (`/mnt/project-files`) no acepta archivos de más de 500 MB. Si un video pesa más, `recoger.sh` lo deja ahí en partes (`escena_parte1.mov`, `escena_parte2.mov`…), cortado entre dos cuadros y sin volver a comprimirlo. Pasa con lo que lleva mucho brillo y confeti: los 7 segundos de globos de «2027» pesan 830 MB.

Primero lanza una prueba con `solo` y 3 o 4 cuadros: tarda unos minutos y evita gastar 40 máquinas en una escena con un error.

Los registros de cada máquina se leen cuando termina: `gh api repos/OWNER/REPO/actions/jobs/ID/logs`. Los «artifacts» no se pueden bajar desde la nube de Claude; por eso la entrega va en una rama.

## Animaciones que no son de Blender

Con `"tipo": "comando"` la granja reparte cualquier programa que dibuje cuadros:

```json
{"nombre": "bolita", "tipo": "comando", "formato": "PNG", "fps": 60, "paquetes": ["skia-python==144.1"], "librerias": ["libfontconfig1"],
 "comando": ["{python}", "dibuja.py", "{escena}", "{cuadros}", "{salida}"], "escenas": [{"escena": "pelota", "cuadros": "0-599"}]}
```

La orden corre dentro de la carpeta del trabajo y tiene que dejar `c_0000.png`, `c_0001.png`… en `{salida}`. Huecos disponibles: `{python}`, `{escena}`, `{cuadros}` (`1-5,9`), `{desde}`, `{hasta}`, `{salida}`. Con `"seguidos": true` cada máquina recibe un tramo corrido en vez de cuadros salteados, para programas que necesitan ir en orden. Si la animación entera sale en menos de 20 minutos en una sola máquina, no vale la pena repartirla.

## Cuánto tarda

`granja/MEDIR.json` prende una máquina de cada clase y mide unos cuadros (`.github/workflows/medir.yml`). La cuenta para saber cuánto tardará un trabajo: cuadros × segundos por cuadro ÷ máquinas, más unos 3 minutos de prender y juntar.

Referencia, el go-kart de diciembre de 2026: cuadros de 1080x1920, 32 muestras y limpieza de ruido.

| Qué | Con qué | Tiempo | En una sola máquina |
|---|---|---|---|
| Primera vuelta, 854 cuadros | 38 máquinas de GitHub y 20 hilos de Claude | 36 minutos | 21 horas |
| Segunda vuelta, 721 cuadros | GitHub (12 minutos tarde, había otro video en la fila), 13 hilos, 56 funciones y 15 puestos de Data Flow | 32 minutos | 23 horas |
| Dos escenas, 176 cuadros | solo Oracle: 7 máquinas de Batch y 15 puestos de Data Flow | 6 minutos | 5 horas |

Segundos por cuadro: una máquina de GitHub, 91 en promedio (de 65 a 139 según la que toque); un hilo, 85 en las escenas más pesadas. Lo que rinde Oracle está en [oracle/LEEME.md](oracle/LEEME.md).

## Con Oracle además (hasta el 2 de enero de 2027)

Las computadoras de Oracle toman pedazos chicos de una cola y GitHub los junta con los suyos en el mismo video. Cómo encenderlas: [oracle/LEEME.md](oracle/LEEME.md). Con ellas encendidas solo cambia el lanzamiento:

```bash
ORACLE=50 granja/lanzar.sh gokart gokart-v1           # Oracle y GitHub se reparten el trabajo
ORACLE=50 granja/lanzar.sh gokart gokart-v1 "" 0      # todo para Oracle: útil cuando GitHub está ocupado
```

El número es a cuántas máquinas de GitHub equivale lo que haya encendido en Oracle: cada máquina de Batch, 7; los 15 puestos de Data Flow, 11; 50 funciones, 13. Si Oracle falla, GitHub reparte entre sus máquinas lo que falte. Batch y Data Flow también hacen animaciones de código; las funciones, solo Blender.

Da igual quién haga cada cuadro: los mismos 176 hechos dos veces, en máquinas de Oracle distintas, salieron 44 idénticos y los demás con una diferencia media de 0,00014 niveles de 255.

## Con hilos de Claude además

Cada hilo tiene su propia computadora de 4 núcleos, que rinde como 1,3 de GitHub. Los hilos hacen escenas completas y GitHub (con Oracle) las demás, para que terminen a la vez:

```bash
python granja/hilos.py avisar                                                            # opcional: los hilos se abren ya y van instalando Blender mientras se termina la escena
python granja/hilos.py preparar gokart gokart-v1 --hilos 15 --oracle 12 --segundos 91    # reparte y dice qué lanzar en GitHub
bash /mnt/project-files/granja/hilos/obrar.sh NUMERO                                     # lo corre cada hilo, con su número
python granja/hilos.py ver gokart-v1                                                     # cómo van
python granja/hilos.py juntar gokart-v1 SALIDA                                           # une y revisa lo de los hilos
python granja/hilos.py juntar gokart-v1 SALIDA --escenas 03_rueda                        # solo esa, para entregarla apenas esté
python granja/hilos.py parar gokart-v1                                                   # ya no hacen falta: se van en medio minuto
```

**No más de 15 hilos, y menos si hay otros trabajos en marcha.** La cuenta deja unas 30 computadoras de hilos encendidas a la vez, sumando todos los proyectos: el 26 de diciembre de 2026 se abrieron 40, solo encendieron 21 y otro reel se quedó sin la suya. Si encienden menos de los que se abrieron, o se cierran algunos a mitad, se reparte otra vez con una etiqueta nueva, solo entre los que están y sin perder lo hecho: `preparar gokart gokart-v1b --numeros 0-11,17 --sigue gokart-v1`.

Los hilos los abre el coordinador del proyecto. A cada uno se le da exactamente este encargo, cambiando solo la N (15 hilos = del 0 al 14):

> Eres un obrero de render. Tu número es el N. Corre esto con Bash, con timeout de 600000 ms: `bash /mnt/project-files/granja/hilos/obrar.sh N`. Si la última línea dice REPITE, vuelve a correr exactamente la misma orden. Cuando diga TERMINE, marca este hilo como resuelto sin escribirle a nadie. No leas la memoria, no revises nada más y no publiques lista de avances: tu computadora es lo que hace falta.

Cada hilo repite la misma orden mientras diga REPITE (ninguna dura más de 10 minutos). La orden sirve para todas las animaciones: siempre trabaja en la última que se preparó. `--segundos` es lo que tarda un cuadro de esa animación en la media de GitHub.

## En cualquier otra máquina

```bash
uv venv --python 3.13 v && uv pip install --python v bpy==5.3.1 numpy opencv-python-headless imageio-ffmpeg OpenEXR
v/bin/python granja/obrero.py trabajo.json --medir 3 --salida fuera              # cuánto tarda esta máquina
v/bin/python granja/obrero.py trabajo.json --parte 0 --de 4 --salida fuera       # la primera de cuatro partes
v/bin/python granja/obrero.py trabajo.json --parte 0 --de 3 --pesos 6,1,1 ...    # la primera es seis veces más rápida
v/bin/python granja/juntar.py faltan trabajo.json --cuadros fuera                # lo que falta, listo para --solo
v/bin/python granja/juntar.py unir trabajo.json --cuadros fuera --salida entrega
v/bin/python granja/juntar.py comparar carpetaA carpetaB                         # los mismos cuadros hechos en dos máquinas
```

Usa la tarjeta gráfica si la encuentra (`--equipo cpu` para no usarla). Si se corta, se vuelve a lanzar igual y sigue donde iba.

## Por qué los pedazos unen perfecto

- Los cuadros van salteados (1, 41, 81…): los pesados y los livianos quedan parejos entre todas.
- La misma versión de Blender, la misma semilla, las mismas muestras y el limpiador de ruido siempre en el procesador. Si la versión no coincide, el obrero se detiene.
- Si a la escena le falta un archivo o una textura, se detiene en vez de dibujarla mal.
- Cada cuadro se guarda entero o no se guarda, con su huella digital; al juntar se comprueba una por una.
- Se mide la luz de cada cuadro contra la de sus vecinos: así salta a la vista un parpadeo o una máquina que no da la misma imagen.
- Si una animación sale congelada (cuadros repetidos), el obrero se detiene y la revisión avisa. En un archivo con varias escenas, Blender solo mueve la que está activa: por eso el obrero activa cada una antes de hacerla.
- Nunca se pegan pedazos de MP4 ya comprimidos: se juntan los cuadros y se comprime una sola vez al final.
