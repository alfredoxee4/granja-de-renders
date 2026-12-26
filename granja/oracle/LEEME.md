# Las computadoras de Oracle en la granja

Refuerzan a las de GitHub hasta que venza el crédito de regalo (2 de enero de 2027). Toman pedacitos de una cola, de un cuadro cada uno, y suben lo que hacen: las rápidas toman más, y si una se apaga a mitad, otra termina lo suyo. Un problema en Oracle nunca detiene un video: lo que no hagan se reparte entre las máquinas de GitHub (los trabajos «refuerzo»). Se deja de esperar apenas ninguna siga trabajando, o si pasan 15 minutos sin un cuadro nuevo.

**Preparar el depósito** (una vez, en Cloud Shell de Oracle con la red en «Public Network»): `bash oracle.sh preparar`. El enlace de LEER que enseña va en `granja/oracle/deposito.txt`. El de SUBIR se queda solo dentro de Oracle: nunca va en el proyecto. Todo lo que entra ahí es de animaciones públicas.

La cuenta de regalo solo deja gastar unos 42 centavos de dólar por hora en máquinas propias, pero ese tope no frena a Batch, a Data Flow ni a las funciones. Todas usan la misma cola, y se pueden mezclar hasta dentro de una misma escena: la imagen sale igual.

| Qué | Puestos a la vez | Un cuadro del go-kart | Vale por (`ORACLE=`) | Cuesta por cuadro | Hace |
|---|---|---|---|---|---|
| Batch, por máquina de 16 núcleos | 8 de 4 hilos | 74 s (procesador 9J45) o 110 s (9J14) | 7 | 0,3 centavos | Blender y código |
| Data Flow | 15 de 4 hilos | 119 s (de 73 a 200 según la familia) | 11 | sin medir aparte | Blender y código |
| Funciones | 56 de 2 hilos | 350 s | 15 | 1,5 centavos | solo Blender |
| Una máquina E5 de 12 núcleos | 6 de 4 hilos | 108 s | 6 | el tope de la cuenta | Blender y código |

Medido el 26 de diciembre de 2026: 7 máquinas de Batch y los 15 puestos de Data Flow hicieron 176 cuadros en 6 minutos. El cupo de Batch es de 200 núcleos. Primero Batch, luego Data Flow, y las funciones solo si hay mucha prisa.

## Encender, mirar y apagar

Todo se corre en Cloud Shell, desde la carpeta principal, donde ya están estos guiones. Los lleva el hilo «Buscar supercomputadoras en mis cuentas» del proyecto Estudio de Reels: lo normal es escribirle la etiqueta y cuántos cuadros son, y él decide qué encender.

1. `bash prende.sh BATCH FAMILIAS FUNCIONES [MIN]`: cuántas máquinas de Batch, cuántas familias de Data Flow (de 0 a 5, tres puestos cada una) y cuántas funciones (de 0 a 56). Toman solas lo que se lance con `ORACLE=número` y se apagan tras MIN minutos sin trabajo (3 si no se dice). Batch y Data Flow tardan uno o dos minutos en empezar.
2. `bash va.sh ETIQUETA`: cuántos pedazos hay hechos, tomados y con error, y cuántos puestos siguen trabajando.
3. `python3 mide.py ETIQUETA`: segundos por escena y por procesador.
4. `. ~/granja.env; T=$T python3 gasto.py`: lo gastado, con los precios de Oracle.
5. `bash apaga.sh`: apaga solo lo de la granja, nunca lo de otros proyectos.

`cambia.sh` y `flotas.json` son para cambiar el tipo de máquinas de Batch. **No hacerlo si hay trabajo cerca**: mientras dura no hay Batch, y va para largo. El 26 de diciembre borrar las viejas tomó 32 minutos, Oracle no soltó el cupo enseguida, y crear las primeras había tomado 63.

## El programa de los puestos

Es el mismo en todos, [funcion.py](funcion.py), y queda **de guardia**: mira cada medio minuto qué lanzamientos hay abiertos, ayuda en ellos uno tras otro y se va solo cuando pasa un rato sin nada que hacer.

```bash
python3 -c "import urllib.request as u; u.urlretrieve('https://raw.githubusercontent.com/alfredoxee4/granja-de-renders/main/granja/oracle/funcion.py', '/tmp/funcion.py')" && python3 /tmp/funcion.py
```

Se le dice todo por el entorno:

- `GRANJA_SUBIR` y `GRANJA_LEER`: los dos enlaces del depósito.
- `GRANJA_HILOS`: hilos de cada puesto (2). En Batch y Data Flow, 4, y se abren tantos puestos como hilos tenga la máquina entre 4, con unos 4 GB para cada uno.
- `GRANJA_OCIO`: minutos sin nada que hacer antes de irse (10). Donde se paga por tiempo encendido, 3.
- `GRANJA_MINUTOS`: cuánto puede durar el puesto (57, lo que aguanta una función).
- `GRANJA_NOMBRE`: `batch`, `dataflow`… Sale en `resumen.json`, así se sabe quién hizo cada cuadro.
- `GRANJA_LIBRERIAS`: las librerías que esa imagen ya trae, con sus nombres de Ubuntu. Un trabajo que en `librerias` pida otra se lo dejan a GitHub.

Donde hay `git` y `uv`, los puestos de una misma máquina comparten lo que bajan (`/tmp/granja-comun`), cada uno se queda con sus propios núcleos, y también hacen animaciones de código con un Python igual al que arma GitHub. Lo que no cabe en un puesto de menos de 4 hilos lo toma uno grande (queda anotado en `ETIQUETA/chico/`), y lo que falla por otra cosa va a `ETIQUETA/error/` y lo hace GitHub.

## Funciones: muchas a la vez

Cada una tiene 2 hilos, 3 GB de memoria y una hora como máximo. Solo hacen trabajos de Blender, con la imagen que ya trae Blender 5.3.1 (no trae curl ni git, y no se le puede instalar nada). Entre todas se reparten los procesadores: con más de 50 a la vez, un cuadro pesado les toma 6 o 7 minutos.

1. Desde Cloud Shell, llamar a las que se quieran (corrieron 56 a la vez), con la orden de arriba y los dos enlaces en su entorno.
2. Lanzar los videos como siempre, con `ORACLE=número` delante: `ORACLE=15 granja/lanzar.sh gokart gokart-v1`. Las que estén de guardia lo ven en medio minuto. Para que ayuden en uno solo: `funcion.py ETIQUETA SHA`, los dos datos que dice `lanzar.sh` al final.
3. No hay que apagarlas: también terminan si se frena el lanzamiento con `granja/parar.sh`, o antes de que se les acabe la hora.

## Una máquina

Con el tope alcanza justo para una E5 de 12 núcleos, que vale por 6 de GitHub: 6 cuadros a la vez, uno cada 18 segundos, sin que la frenen. No sirven las de ráfaga (`E5b`: nacen frenadas, más de 230 segundos por cuadro) ni las interrumpibles (`E5p`: el tope las cuenta a precio completo y las rechaza).

1. `bash oracle.sh encender E5:12:1` (familia:núcleos:zona). A los 2 o 3 minutos aparece en `bash oracle.sh ver`, y toma sola lo que se lance con `ORACLE=6`.
2. `bash oracle.sh apagar` cuando no haya trabajo; `prender` la devuelve en un minuto. Al final, `bash oracle.sh borrar`.
