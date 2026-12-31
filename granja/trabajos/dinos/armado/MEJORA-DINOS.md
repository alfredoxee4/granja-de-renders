# QUE SE VEAN DINOSAURIOS — encargo para Astra 6.3 en máximo (reel 2)
Alfredo vio un cuadro de la escena 6 y dijo: «no se entienden los dinosaurios para nada». Tiene razón: calcamos nuggets reales, que son bultos, y encima salen recortados o de frente. **Meta: que en el teléfono, en medio segundo y sin explicación, cualquiera diga «¡dinosaurios de pollo!».** Tú decides cómo (código en Blender, Tripo AI con los puntos de Alfredo, o mezcla): lo que salga mejor. Revisa tu propio trabajo hasta que quede perfecto.

## Cómo deben ser
- Cuatro personajes que se distingan por la SILUETA: **T. rex** (cabezota con boca, bracitos, dos patas, cola larga), **triceratops** (tres cuernos y gola, cuatro patas), **cuello largo** (cuello y cola largos, cuatro patas) y **estegosaurio** (placas en el lomo). Cada actor conserva su número y su papel; el que escapa en la escena 8 es el más tierno y reconocible.
- Siguen siendo NUGGETS: mismo empanizado, color, tamaño y grosor (parten de `dinolib.py` y su textura real), bordes redondeados, gorditos. Ni plástico, ni piel de reptil, ni caricatura infantil. Ojitos negros brillantes un poco más grandes, siempre dos cuando se vea la cara.
- **Transformación** (escenas 1, 5 y 7, sobre el plato real): acostados y quietos son el nugget real, idéntico; al despertar se inflan y les salen cuello, patas y cola (0,2 s, con rebote); en la 7, al «hacerse los nuggets», vuelven a ser el bulto real antes de tocar el plato. Así el chiste se entiende mejor y el pase al video real no salta. No tapes ni alteres a los niños.

## Por escena (mismos cuadros y mismos tiempos SIEMPRE: la voz y el sonido ya están puestos)
| Escena | Cambio |
|---|---|
| 1 (187 útiles) | al pararse, de perfil a la cámara; se ven patas y cola al correr |
| 2 | los dos de lado, cuerpo entero, silueta contra el fondo claro; la sombra de la niña les cae encima |
| 3 | desfile de perfil, uno detrás de otro sin taparse, cuerpos enteros contra el fondo claro; es la escena que presenta quiénes son |
| 4 | mucha menos escarcha (ahora parecen piedras), de lado, contraluz naranja que dibuje el contorno |
| 5 | al brincar quedan de perfil, separados entre sí |
| 6 | **la peor**: la salsa ocupa máximo un tercio del cuadro; tres dinos de medio cuerpo o cuerpo entero asomados, con cuello, cuernos y hocico contra el fondo; Avril sigue nítida al final (fondo transparente, la une `une6.py`) |
| 7 | parados y de perfil hasta que caen tiesos |
| 8 | cuerpo entero de tres cuartos, con cola y patas a la vista; al dormir, enroscado como perrito; el final con el ojo abierto y la sombra se queda |
Luz que los separe del fondo (borde claro), más grandes en cuadro, y que nunca queden detrás del renglón de subtítulos (y 1150 a 1240 de 1920) con la cara. Zona segura: x 150–930, y 285–1248.

## Prueba obligatoria antes de dibujar todo
Un cuadro por escena en tamaño de teléfono, a una conversación NUEVA que no sepa nada, preguntando solo: «¿qué ves?». Si no dice dinosaurios (y nuggets o pollo en al menos 5 de las 8), se rehace esa escena. Guarda las respuestas en `prueba-que-ves.md`.

## Dónde trabajar
- Escenas: `../escenas/eN.py`, `../blend/eN.blend`; modelos: `../dinolib.py`. Trabajo de la granja: `granja/trabajos/dinos-eN/`.
- La MacBook Pro no dibuja: ahí solo piensas, escribes y miras. Las pruebas y el dibujo final van en las 40 máquinas: `granja/lanzar.sh dinos-eN ETIQUETA "Dinos EN:30;…" MAQUINAS` y `granja/recoger.sh ETIQUETA CARPETA` (antes pasa cada .blend por `granja/sombras_limpias.py`, como hace `codigo/lanza.sh`). Una etiqueta frenada no se vuelve a usar.
- Final: etiquetas `dinos-e1-f`, `dinos-e2-f` … `dinos-e8-f`, todos los cuadros (1: 178, 2: 78, 3: 120, 4: 300, 5: 125, 6: 234, 7: 96, 8: 352). Las 1, 5, 6 y 7 con fondo transparente. Lanza cada una apenas pase la prueba, sin esperar a las demás.
- Al terminar escribe `dinos-listos.txt` con las etiquetas buenas y súbelo. Claude solo mira un cuadro de cada escena y arma la imagen en la nube; después sigues tú con `TERMINAR.md` sobre la imagen nueva (la de `imagen/` se reemplaza) y revisas el reel entero hasta que quede limpio.
