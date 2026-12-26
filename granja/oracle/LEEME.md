# Las computadoras de Oracle en la granja

Refuerzan a las de GitHub hasta que venza el crédito de regalo (2 de enero de 2027). Cada una toma pedazos chicos de una cola y sube lo que hace; las rápidas toman más, y si una se apaga a mitad, otra termina lo suyo.

1. **Prepararlas** (una vez, en Cloud Shell de Oracle con la red en «Public Network»): `bash oracle.sh preparar`. El enlace de LEER que enseña va en `granja/oracle/deposito.txt`. El de SUBIR se queda solo dentro de las máquinas: nunca va en el proyecto.
2. **Encenderlas**: `bash oracle.sh encender E5:12:1` (familia:núcleos:zona). A los 2 o 3 minutos aparecen en `bash oracle.sh ver`. La cuenta de prueba no limita por máquinas sino por gasto: unos 42 centavos de dólar por hora entre todo lo encendido. Eso alcanza justo para una E5 de 12 núcleos, y es lo que rinde: 6 pedazos a la vez, un cuadro cada 18 segundos, sin que la frenen. No sirven las de ráfaga (`E5b`: nacen frenadas, más de 230 segundos por cuadro) ni las interrumpibles (`E5p`: el tope las cuenta a precio completo y las rechaza).
3. **Lanzar un trabajo** con GitHub y Oracle a la vez: `ORACLE=6 granja/lanzar.sh gokart gokart-v1`. El número es a cuántas máquinas de GitHub equivale la encendida. Con `MAQUINAS` en 0 lo hace todo Oracle.
4. **Apagarlas** cuando no haya trabajo: `bash oracle.sh apagar`. Apagadas dejan de gastar el crédito; `prender` las devuelve en un minuto.
5. **Al final**: `bash oracle.sh borrar`.

Una máquina de GitHub recibe los pedazos de Oracle mientras las demás trabajan. Si ninguna de Oracle da señales de vida, o pasan 12 minutos sin que llegue nada, lo que falte se reparte entre las de GitHub (los trabajos «refuerzo»): un problema en Oracle nunca detiene un video. Todo lo que entra al depósito es de animaciones públicas.
