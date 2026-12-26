# Las computadoras de Oracle en la granja

Refuerzan a las de GitHub hasta que venza el crédito de regalo (2 de enero de 2027). Cada una toma pedazos chicos de una cola y sube lo que hace; las rápidas toman más, y si una se apaga a mitad, otra termina lo suyo.

1. **Prepararlas** (una vez, en Cloud Shell de Oracle con la red en «Public Network»): `bash oracle.sh preparar`. El enlace de LEER que enseña va en `granja/oracle/deposito.txt`. El de SUBIR se queda solo dentro de las máquinas: nunca va en el proyecto.
2. **Encenderlas**: `bash oracle.sh encender E5:12:1` (familia:núcleos:zona). A los 2 o 3 minutos aparecen en `bash oracle.sh ver`. La cuenta de prueba no limita por máquinas sino por gasto: unos 42 centavos de dólar por hora entre todo lo encendido. Por eso rinden más las de ráfaga (`E5b`, cobran la octava parte de los núcleos y los usan todos hasta una hora seguida) y las interrumpibles (`E5p`, a mitad de precio).
3. **Lanzar un trabajo** con GitHub y Oracle a la vez: `ORACLE=20 granja/lanzar.sh gokart gokart-v1`. El número es a cuántas máquinas de GitHub equivalen las encendidas (se afina con el `resumen.json` del trabajo anterior). Con `MAQUINAS` en 0 lo hace todo Oracle.
4. **Apagarlas** cuando no haya trabajo: `bash oracle.sh apagar`. Apagadas dejan de gastar el crédito; `prender` las devuelve en un minuto.
5. **Al final**: `bash oracle.sh borrar`.

Una máquina de GitHub recibe los pedazos de Oracle mientras las demás trabajan. Si ninguna de Oracle da señales de vida, o pasan 12 minutos sin que llegue nada, lo que falte se reparte entre las de GitHub (los trabajos «refuerzo»): un problema en Oracle nunca detiene un video. Todo lo que entra al depósito es de animaciones públicas.
