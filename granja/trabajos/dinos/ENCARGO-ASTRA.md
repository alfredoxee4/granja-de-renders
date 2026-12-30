# Encargo para Astra: las escenas 3D del reel «Ya sé cómo se extinguieron los dinosaurios de verdad»

Tú haces las escenas (código de Blender, pruebas y revisión con tu visor nativo). Claude dirige y une todo. Trabaja solo, hasta el final, sin esperar respuestas: si algo es dudoso, escoge lo más realista y lo más gracioso.

## La historia (37 s, 1080x1920, 60 cuadros por segundo)
Documental de naturaleza de mentira, narrado muy en serio por el papá. Los Dino Nuggets del plato están VIVOS. Los gigantes que los extinguen son sus hijos. El humor está en la actuación de los nuggets: ingenuos, serios, asustados. Fotorrealista, como si de verdad pasara en la cocina. Nada infantil, nada de plástico, nada de caricatura, sin boca, sin brazos inventados, sin letras.

Voz (carpeta `voz/`, palabras exactas; las horas son del reel):
| hora | archivo | frase |
|---|---|---|
| 0,35 | 01 | Dicen que a los dinosaurios los extinguió un meteorito. Mentira. (3,3) Fueron mis hijos. |
| 4,55 | 02 | Ellos vivían tranquilitos en la era de hielo. (6,3) O sea... en el congelador de Target. |
| 8,70 | 03 | Hasta que Archie los descubrió. |
| 11,4 | 04 | Ahí empezó a subir la temperatura... y en poquitos minutos, se acabó la era de hielo. Y yo ni cociné. |
| 16,4 | 05 | Cuando despertaron, todo era blanco. (18,35) Y al fondo... un lago de salsa. |
| 20,6 | 06 | Pero no estaban solos. |
| 22,4 | 07 | Su única defensa era hacerse los muertos. (24,75) No les funcionó. |
| 26,2 | 08 | Cayeron uno por uno. Eso sí, se fueron con honores: veinte gramos de proteína. |
| 30,4 | 09 | Y por eso aquí nunca van a encontrar los huesos. Es que no tenían. |
| 33,8 | 10 | Menos mal que todavía me quedan más en el congelador. |

## CAMBIOS DE LA DIRECCIÓN (30 dic, tras la investigación de virales; mandan sobre lo de abajo)
1. Que dé RISA, nunca lástima. Nada de llanto, ojos húmedos ni temblores largos: son dignos, tercos y un poco torpes. El susto es un brinquito seco y quedarse tiesos con cara de «yo no fui». Ninguno se mueve mientras lo agarran o lo muerden.
2. El primer movimiento de E1 y de E5 es chiquito y parece accidental: una cola que empuja una miga, un ojo que se abre. Luego viene lo grande.
3. E7 es la toma del chiste: «se hacen los nuggets». Caen tiesos de golpe, uno por uno, y el chiquito cae tarde, medio segundo después que todos.
4. E8 cambia y dura 270 cuadros (4,5 s): el chiquito (4) SOLO entra corriendo al congelador, se esconde al lado de la bolsa de Real Good Foods, se acomoda, suspira y cierra los ojos, tranquilísimo: «el lugar más seguro de la casa». A los 215 cuadros se abre la puerta: luz cálida, sombra de la niña, él abre un solo ojo. Corte al rugido de E1.
5. Deja huecos para oír el crujido y las patitas: actúa también en los silencios, no solo encima de la voz.

## Lo que ya está hecho (no lo rehagas)
- `dinolib.py`: `dino(i, escena, frio=False)` crea cada nugget con su forma y textura REALES, esqueleto y ojos. 1 = T. rex, 2 y 6 = triceratops, 3 y 5 = estegosaurio, 4 = el chiquito. Los que mejor se leen: 5, 6 y 1 (protagonistas), luego 3 y 4. Mira `ref/elenco.png`.
  - Unidad: 1 = 1 cm. De pie: x = hacia donde mira, z = arriba, y = costado, origen en el suelo entre las patas. Miden unos 4 cm de alto, 6 a 7 de largo y 1,3 de grueso.
  - `d['ar']` es el esqueleto: su `matrix_basis` lo mueve entero; `d['acostado']` lo deja EXACTO donde está el nugget real en el plato (1 a 4: plato de Avril; 5 y 6: plato de Bella).
  - Huesos: cuerpo, cuello, cabeza, cola1 (cola2), pataA (atrás), pataB (adelante), brazo, placa, cuerno. En modo pose, rotación XYZ: Z dobla en el plano del dibujo (caminar, subir la cabeza), Y o X tuercen hacia el costado (mirar a la cámara, a un amigo). Pruébalo y mira.
  - `parpado(d, abierto, cuadro)`: 1 abierto, 0 cerrado. Parpadeos de 6 a 8 cuadros. Los ojos muy abiertos y quietos son el chiste.
  - `frio=True` les pone escarcha.
- `poseA.npz`/`poseH.npz` y `camara_real()`, `lente()`, `suelo()`, `geo.py`, `geoH.py`: la cámara del iPhone calcada en cada cuadro. A = IMG_0216_dic25 desde 6,4 s (768 cuadros); H = IMG_0215_dic25 desde 0 s (300 cuadros). Sácalos así: `ffmpeg -ss 6.4 -i IMG_0216_dic25.MOV -frames:v 768 -q:v 1 A/%05d.jpg` y `ffmpeg -i IMG_0215_dic25.MOV -frames:v 300 -q:v 1 H/%05d.jpg`, y comprueba el número de cuadro contra `ref/A_00130.jpg`, `ref/H_00200.jpg`, etc. (tienen que ser el mismo cuadro). Para H usa el marco de `geoH.py` (B, O, u, co) en `camara_real(..., pz=, B=, O=, U=)` y el suelo con `co`; la distorsión radial del lente (K, D en los npz) se aplica al 3D al unirlo con el video.
- Color: vista Standard; `GAN` ya calibra los nuggets con el video real. Si cambias la luz, compara contra la foto real y mantén ese dorado.

## Las escenas (guion de tomas)
**E1, real + 3D, H 78 a 268 (190 cuadros).** Bella ruge a la cámara desde el primer cuadro y la cámara baja hasta su plato, donde están 5 y 6. Al rugido pegan un brinquito del susto, se ponen de pie, miran hacia ella; al llegar la cámara están temblando, se miran entre ellos y del cuadro 235 en adelante salen corriendo como patos, chocando, fuera de cuadro.
**E2, todo 3D, 72 cuadros.** «Fueron mis hijos.» A ras del plato: 5 y 6 pegaditos, congelados del miedo, mirando hacia arriba. Una sombra gigante de niña les cae encima y les tapa la luz. Uno traga (el cuello baja y sube); parpadeo.
**E3, todo 3D, 135 cuadros.** La era de hielo: ventisca, escarcha, luz azul fría, bultos de nieve, niebla, y 6, 5, 1 y 4 con escarcha caminando en fila, muy dignos, el chiquito de último resbalando. Plano de documental, cámara baja que acompaña. Al fondo se insinúa la pared de un congelador y una bolsa de Real Good Foods medio enterrada en hielo (`ref/bolsa.jpg`; mejor sacarla de IMG_0349, 16 a 19 s: la etiqueta tiene que quedar idéntica, sin deformar).
**E4, todo 3D, 300 cuadros.** «Ahí empezó a subir la temperatura…» Dentro de la freidora de aire: canasta oscura con huequitos, resistencia al rojo arriba como si fuera el sol. Primero ven el resplandor naranja y se les derrite la escarcha; se van acostando como en la playa, cada uno más a gusto, y se doran (de pálido con escarcha a dorado crujiente, con aceitito chispeando y vaho). Al final 1 abre un ojo. Es la toma que tiene que dar HAMBRE.
**E5, real + 3D, A 96 a 220 (125 cuadros).** «Cuando despertaron, todo era blanco.» Los cuatro nuggets reales del plato de Avril (1 a 4) abren los ojos acostados, se paran uno tras otro, se sacuden una miguita y miran alrededor. Primer cuadro idéntico al video real.
**E6, todo 3D, 234 cuadros.** «Y al fondo… un lago de salsa.» Cámara baja sobre la salsa (rosada anaranjada, espesa, con remolinos y brillo) dentro de la cajita crema de 5 cm; en el borde de atrás asoman las cabezas: el chiquito 4 subido sobre 6, y 1 dando saltitos porque no alcanza. Vaho como niebla de lago. A los 135 cuadros («Pero no estaban solos») el enfoque pasa al fondo: Avril, gigante, borrosa y luego nítida, con su cuchara de macarrones. Usa cuadros REALES de ella, sin deformarle ni cambiarle la cara (A 545 a 640 o el momento más de frente). Ellos giran la cabeza despacito hacia ella.
**E7, real + 3D, A 545 a 640 (96 cuadros).** Avril come de su tazón; en su plato los cuatro andan curioseando (uno asomado a la salsa). Cuando ella levanta la vista (mira el cuadro exacto, cerca de 600 a 620) se tiran al plato «muertos» y quedan EXACTAMENTE en la posición real (`d['acostado']`), quietos antes de que la mano entre. Desde ahí sigue el video real, en el que agarra uno.
**E8, todo 3D, 204 cuadros.** El congelador otra vez, oscuro, 5, 6 y 4 con escarcha junto a la bolsa. Oyen a papá (alzan la cabeza). Se miran lentamente. Ojos enormes. A los 160 cuadros se abre la puerta: entra una luz cálida y la sombra de una niña con la boca abierta. Queda listo para saltar al rugido de E1.

## Actuación
Caminan como patos: se mecen de lado, patitas cortas, cabeza con retraso, cola de contrapeso, peso de verdad, anticipación y rebote chiquito al parar. Cada uno con su carácter: 1 se cree peligroso y no lo es; 6 es el líder nervioso; 5 el lento; 4 el bebé. Nada flota, nada atraviesa el plato ni a otro. Curvas suaves, sin tirones a 60 cuadros.

## Mirada
Plato de foam blanco de 22,9 cm (borde con rayitas en diagonal, granitos y brillitos), mesa de madera clara, cocina cálida borrosa. Poca profundidad de campo, como un macro de verdad (sin pasarse: los protagonistas nítidos). Luz de cocina real en las tomas con video: compara sombras y dirección con la foto. Vaho y polvo sutiles.
Zona segura: lo importante entre x 182 y 898, y 341 y 1224. En los primeros 3,2 s va un título arriba (y 285 a 470): no pongas acción ahí.

## Tomas con video real (E1, E5, E7)
1. Plato limpio: borra los nuggets reales solo donde haga falta, en coordenadas del plato, rellenando con la luz suave del borde y el granito del MISMO plato y cuadro (que no parpadee ni se vea un parche). Fundido de 3 a 5 cuadros entre el nugget real y el 3D cuando están iguales.
2. 3D con fondo transparente y receptor de sombras; aplica la distorsión del lente, y que el desenfoque, el barrido y el grano sean los del video.
3. Nunca toques las caras ni las manos. Lo que pase por delante del plato (manos, cuchara) tapa al 3D.

## Qué entregas
En `escenas/`: `e1.py` … `e8.py` (cada uno arma su escena desde cero con dinolib y guarda `blend/eN.blend`, imágenes empacadas, UNA sola escena por archivo, cuadros desde 1, Cycles, 32 muestras + OpenImageDenoise, barrido de movimiento 0.5), `une_real.py` (une E1, E5 y E7 con el video) y `NOTAS.md` (qué hace cada uno y cuántos cuadros). Los .blend de menos de 90 MB. No hagas el render final: lo hace la granja de GitHub.
Pruebas: 270x480, 8 a 12 muestras, saltando cuadros; y un video de cada escena a 30 cuadros con su voz encima para juzgar el ritmo. MÍRALAS con tu visor de video de principio a fin y corrige hasta que: se entienda sin explicación, dé risa, se vea real, nada tiemble ni atraviese, y el primer y último cuadro peguen con la toma vecina. Mínimo dos vueltas de crítica dura por escena. Orden: E1, E6, E5, E7, E4, E8, E3, E2.
Máquina: la MacBook Pro la usan otros. Un solo Blender a la vez, menos de 5 GB, y para si queda menos de 25 % de memoria o de 8 GB de disco.
