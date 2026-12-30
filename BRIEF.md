# Reel 1 de Real Good Foods: “Le dije a mi esposa que cociné 3 horas”
Encargo completo para Astra 6.3 máximo. Claude dirige y revisa los cortes clave; tú haces el trabajo pesado (mirar, oír, código, sonido, repetir pruebas). Trabaja con tu visor nativo de video y con oído, no con fotos sueltas.

## Qué debe sentir la gente
Un papá latino confesando una mentirita graciosa, con imágenes imposibles de dejar de mirar. NUNCA un anuncio: el producto es la prueba del chiste. Vertical 1080x1920, 60 cuadros, entre 31 y 36 s, en bucle con el inicio.

## Material (todo es de Alfredo o hecho para él)
- `escenas/N_nombre_1080.mp4` (24 cuadros/s, 120 cuadros, 1080x1920, sin sonido útil). Son UNA sola toma continua: el último cuadro de cada una es el primero de la siguiente (1→2→3→4→5). La 6 es aparte. El primer cuadro de la 1 es el cuadro real 12,50 s de Video_267440.
- Clips reales limpios 1080x1920 a 60: Video_267440, Video_267408, DJI_143948, DJI_143928 (los originales y limpios ya están en la Pro).
- Voz de Alfredo: `voz/A.wav`, `B.wav`, `C.wav` y `voz/palabras.json` (inicio y fin de cada palabra).
- Música (solo Giulio Cercato): escoge entre Shining Sun, Spicy, Summer Feeling y Coffee Break; la más pícara, con ritmo, nada infantil. Código de mezcla y letras para reusar: repo proyectos-con-claude, rama claude/project-thread-ywl3qu, carpeta `hamburguesa/` (`montaje/mezcla.py`, `musica.py`, `reel/src/*.tsx`).

## Paso 1. Oye la voz
¿Suena natural y con las palabras completas? Si alguna frase suena rara, dilo con el segundo exacto. No se puede volver a grabar con IA (sin créditos): se quita la frase o se busca otra solución. Límpiala con la receta de estudio que ya usamos si hace falta, sin cambiar su timbre.

## Paso 2. Fluidez
Pasa las 6 escenas a 120 cuadros/s con RIFE (x5) y arma a 60. Mira cada escena cuadro por cuadro: marca cualquier cuadro donde algo aparezca de la nada, se derrita, se doble la mesa o la ventana, y esquívalo con el ritmo (pasar rápido por ahí) o corrígelo. Al acelerar, desenfoque de movimiento promediando cuadros intermedios. Nunca parpadeo ni imágenes dobles.
Encuadre de TODAS las escenas de la mesa (1 a 6 y el cuadro real de la mesa): bajar la imagen 190 px y completar arriba con la misma persiana (reflejar solo las rayas de la persiana, filas 0 a 110 aprox., o pintarla), sin que se note la unión. Así el título cabe sobre la pared sin tapar la comida. El desplazamiento se deshace con suavidad durante el rebobinado.

## Paso 3. Montaje (tiempos del reel; ajusta ±3 cuadros para que cada golpe caiga en la palabra)
Voz A empieza en el reel en −0,25 s respecto a su archivo (su primera palabra suena en 0,05 s).
| Reel | Se oye | Se ve |
|---|---|---|
| 0,00–1,80 | “Le dije a mi esposa que cociné tres horas.” | Escena 1. El PRIMER cuadro ya tiene la lasaña saltando (cuadro 12 de 24). Explota en capas en 0,6 s y queda flotando en cámara lenta |
| 1,80–4,00 | “Le dije que la pasta la amasé yo… a mano.” | Escena 2. La torre se comprime y revienta en harina justo en “pasta”; la bola de masa y el rodillo caen en “amasé”; cámara lenta en “yo… a mano” |
| 4,00–5,85 | “Que la salsa es receta secreta de mi abuela.” | Escena 3. La masa sale volando, la olla cae en “salsa”, tomates, y la espiral sube en “receta secreta” |
| 5,85–8,10 | “Y que el queso, pues, lo rallé yo mismito.” | Escena 4. La salsa se mete en la olla, el rallador cae en “queso”, nevada en “lo rallé” |
| 8,10–9,65 | “Hasta le dije que me quemé un dedo.” | Escena 5. Remolino de queso, la lasaña aparece y los guantes la atrapan en “quemé”, temblando de lo caliente |
| 9,65–11,05 | BIP · BIP · BIP de microondas (suena de verdad, no juguete). La música se corta en seco | TODO se congela en el aire en el primer BIP. Nada de texto |
| 11,05–12,10 | Rebobinado rapidísimo | Escenas 5→1 al revés, a toda velocidad, llegan al plato real en la mesa y SIN CORTE siguen al revés por Video_267440 (12,50 s → 1,0 s) hasta el plato dentro del microondas. Un solo rebobinado continuo |
| 12,10–14,60 | “Bueno… fueron seis minutos. En el microondas.” (B 0,26–2,63) | Video_267440 hacia adelante desde 1,2 s: la mano saca el plato y lo acerca. Vuelve la música, bajita. Tapa el código QR y la etiqueta de arriba del microondas |
| 14,60–15,95 | “O sea, ni una olla ensucié.” (B 4,93–6,12) | Sigue la misma toma, el plato camino a la mesa, un poco acelerado |
| 15,95–20,10 | Alfredo de verdad: “La verdad es que esto resuelve el almuerzo bien rápido cuando estás apurado.” | DJI_143948, de 4,66 a 8,82 s, con SU voz y sus labios, caja en la mano. Limpia su voz para que suene como la otra (mismo “micrófono”) |
| 20,10–23,65 | “Y la pasta que supuestamente amasé… ni siquiera es pasta. Es pollo.” (B 6,24–9,70) | Escena 6: la lámina flota; se voltea y cae como pollo EXACTO en “Es pollo” |
| 23,65–27,00 | “De verdad, las capas son de pollo. Por eso trae veintiséis gramos de proteína.” (B 10,10–13,44) | Primero sigue el pollo flotando; en “veintiséis gramos” la caja de frente donde se lee 26g (DJI_143928, 3,0–6,5 s, o DJI_143948; que su boca no se vea hablando otra cosa: encuadre en la caja) |
| 27,00–29,10 | “Y ella, feliz. Me dijo que le encantó.” (C 0,26–2,30) | Los guantes presentando la lasaña con vapor (final de la escena 5): la mentira sigue viva |
| 29,10–30,35 | “El problema es que ahora quiere…” (C 2,63–3,64) | Alfredo serio, boca cerrada (busca el mejor: DJI_143928 0,0–1,2; 143948 cerca de 7,0 o 10,4) |
| 30,35–31,40 | “que le enseñe a amasar.” (C 4,19–4,86) | Escena 2: la masa y el rodillo cayendo de golpe, ¡PUM! |
| 31,40–32,80 | El GRITO REAL del clip (el que tú encontraste en DJI_143928, hacia 8,4–8,9 s), como si lo llamaran a amasar | DJI_143928 8,4–9,6 s: oye el grito, mira a un lado y se va del cuadro. Que no se le vea hablando antes. Corta directo al salto de la lasaña del inicio |
Si dura menos de 30,5 s, alarga las pausas cómicas, nunca rellenes. La marca pide mínimo 30.

## Paso 4. Letras (estilo fijo de Alfredo)
- Título completo desde el cuadro 0 y al menos 3,2 s, dos renglones de igual ancho: “Le dije a mi esposa / que cociné 3 horas”, con **3 horas** en naranja #F25A00, emoji 🤫 como sticker en la esquina, saliéndose un poco. Tarjeta clara #FFFCF7 ajustada a las letras, Geist negrita. Debajo, chiquito: “I told my wife I cooked for 3 hours”. Mientras está el título no hay otro texto.
- Va sobre la pared, encima de la torre de lasaña, dentro de x 150–930 y desde y 285. No tapa la comida.
- Subtítulos más pequeños, mismo estilo, máximo 3 palabras por segundo, centrados, con el inglés chiquito debajo. En las escenas de la mesa van arriba (y 290–380) sobre la pared; con Alfredo, en el pecho (y 1120–1248) sin tapar cara, manos ni la caja. Comillas “ ” y un solo punto final o ninguno.
- En “veintiséis gramos” resalta **26 g** en naranja. Con la caja en pantalla, chiquito: @realgoodfoods.
- Inglés: He told her he kneaded the pasta himself → en primera persona, natural de Estados Unidos (“I told her I made the pasta… by hand”, “The sauce? Grandma's secret recipe”, “And the cheese, I grated it myself”, “I even said I burned my finger”, “Okay… it was 6 minutes. In the microwave.”, “Didn't even dirty a pot”, “Honestly, this saves lunch when you're in a rush”, “And that pasta I ‘kneaded’… isn't even pasta. It's chicken.”, “For real, the layers are chicken. That's why it has 26 g of protein.”, “She loved it”, “Problem is, now she wants me to teach her to knead”).

## Paso 5. Sonido
Efectos tuyos, realistas y con cuerpo: salto y capas (aire + jugoso), harina que revienta, rodillo que golpea madera, olla que cae, salsa que gira, rallador, nieve de queso, remolino, chisporroteo del queso, guante que agarra, congelado (se corta el aire), BIP x3, rebobinado, puerta y aire de microondas real del clip, volteo de la lámina y “plaf” jugoso en “Es pollo”. Cada golpe en su cuadro exacto. Que ninguno tape la voz.
Mezcla: voz al frente; música 8 a 9 dB por debajo de la voz (350–7000 Hz) y 11 en bocina de teléfono; −14 LUFS, pico real −1. Cortes de voz sin clics ni sílabas comidas.

## Paso 6. Tu propia revisión, hasta que no encuentres nada
1. Todos los cuadros, uno por uno, con lupa en cada unión: rebobinado, congelado, volteo del pollo, entrada de Alfredo.
2. Letras: nada tapado, zona segura, ortografía, lectura cómoda.
3. Prueba a ciegas con otro Astra que no sepa nada: ¿en qué segundo se iría?, ¿parece anuncio?, ¿se entiende el chiste?, ¿algo se ve falso o da asco? Corrige y repite.
4. Datos permitidos, leídos en la caja real: 26 g de proteína, 5 g de carbohidratos netos, 240 calorías, sin gluten, 6 minutos en microondas. Nada más.
5. Nadie escupe, suelta ni rechaza la comida. Sin teléfonos legibles, códigos ni otras marcas.

## Entrega
Rama `entrega/real-good-reel1` del repo público granja-de-renders:
- `reel1_v1.mp4` 1080x1920 60, H.264 crf 18 (menos de 90 MB); `reel1_v1_sin_letras.mp4` si cabe.
- `linea.json` con cada corte (cuadro del reel, clip, cuadro de origen), `INFORME.md` corto: dudas, qué cambiaste y por qué, resultado de la prueba a ciegas.
- `codigo/` completo (sin videos). Guarda avances cada rato en esa rama: si algo se corta, otro sigue desde ahí.
