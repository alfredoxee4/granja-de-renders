# Las computadoras de Oracle en la granja

Refuerzan a las de GitHub hasta que venza el crédito de regalo (2 de enero de 2027). Toman pedacitos de una cola, de un cuadro cada uno, y suben lo que hacen: las rápidas toman más, y si una se apaga a mitad, otra termina lo suyo. Un problema en Oracle nunca detiene un video: lo que no hagan se reparte entre las máquinas de GitHub (los trabajos «refuerzo»). Se deja de esperar apenas ninguna siga trabajando, o si pasan 15 minutos sin un cuadro nuevo.

**Preparar el depósito** (una vez, en Cloud Shell de Oracle con la red en «Public Network»): `bash oracle.sh preparar`. El enlace de LEER que enseña va en `granja/oracle/deposito.txt`. El de SUBIR se queda solo dentro de Oracle: nunca va en el proyecto. Todo lo que entra ahí es de animaciones públicas.

La cuenta de regalo solo deja gastar unos 42 centavos de dólar por hora en máquinas, pero ese tope no frena a las funciones. Las dos formas usan la misma cola y se pueden combinar.

## Funciones: muchas a la vez

Cada una tiene 2 hilos, 3 GB de memoria y una hora como máximo. Solo hacen trabajos de Blender, con la imagen que ya trae Blender 5.3.1 (no trae curl ni git, y no se le puede instalar nada). Entre todas se reparten los procesadores: con más de 50 a la vez, un cuadro pesado les toma 6 o 7 minutos.

1. Desde Cloud Shell, llamar a las que se quieran (corrieron 56 a la vez), todas con este mismo bash y los dos enlaces en su entorno. Quedan **de guardia**:

   ```bash
   python3 -c "import urllib.request as u; u.urlretrieve('https://raw.githubusercontent.com/alfredoxee4/granja-de-renders/main/granja/oracle/funcion.py', '/tmp/funcion.py')" && python3 /tmp/funcion.py
   ```

2. Lanzar los videos como siempre, con `ORACLE=número` delante: `ORACLE=12 granja/lanzar.sh gokart gokart-v1`. Las que estén de guardia lo ven en medio minuto, ayudan en todos los lanzamientos abiertos, uno tras otro, y se van solas después de 10 minutos sin nada que hacer (`GRANJA_OCIO` cambia ese tiempo). Para que ayuden en uno solo: `funcion.py ETIQUETA SHA`, los dos datos que dice `lanzar.sh` al final.
3. No hay que apagarlas: también terminan si se frena el lanzamiento con `granja/parar.sh`, o antes de que se les acabe la hora. Un cuadro que no les cabe en la memoria lo anotan en `ETIQUETA/error/` y lo hace GitHub.

## Una máquina

Con el tope alcanza justo para una E5 de 12 núcleos, que vale por 6 de GitHub: 6 cuadros a la vez, uno cada 18 segundos, sin que la frenen. No sirven las de ráfaga (`E5b`: nacen frenadas, más de 230 segundos por cuadro) ni las interrumpibles (`E5p`: el tope las cuenta a precio completo y las rechaza).

1. `bash oracle.sh encender E5:12:1` (familia:núcleos:zona). A los 2 o 3 minutos aparece en `bash oracle.sh ver`, y toma sola lo que se lance con `ORACLE=6`.
2. `bash oracle.sh apagar` cuando no haya trabajo; `prender` la devuelve en un minuto. Al final, `bash oracle.sh borrar`.
