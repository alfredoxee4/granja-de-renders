# Las computadoras de Oracle en la granja

Refuerzan a las de GitHub hasta que venza el crédito de regalo (2 de enero de 2027). Cada una toma pedazos chicos de una cola y sube lo que hace; las rápidas toman más, y si una se apaga a mitad, otra termina lo suyo.

1. **Prepararlas** (una vez, en Cloud Shell de Oracle con la red en «Public Network»): `bash oracle.sh preparar`. El enlace de LEER que enseña va en `granja/oracle/deposito.txt`. El de SUBIR se queda solo dentro de las máquinas: nunca va en el proyecto.
2. **Encenderlas**: `bash oracle.sh encender`. A los 2 o 3 minutos aparecen en `bash oracle.sh ver`.
3. **Lanzar un trabajo** con GitHub y Oracle a la vez: `ORACLE=20 granja/lanzar.sh gokart gokart-v1`. El número es a cuántas máquinas de GitHub equivalen las encendidas (se afina con el `resumen.json` del trabajo anterior). Con `MAQUINAS` en 0 lo hace todo Oracle.
4. **Apagarlas** cuando no haya trabajo: `bash oracle.sh apagar`. Apagadas dejan de gastar el crédito; `prender` las devuelve en un minuto.
5. **Al final**: `bash oracle.sh borrar`.

GitHub espera los pedazos de Oracle en el paso de juntar. Si pasan 12 minutos sin que llegue ninguno, termina él los que falten. Todo lo que entra al depósito es de animaciones públicas.
