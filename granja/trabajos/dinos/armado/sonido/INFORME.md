# Reel 2 · La extinción de los dinosaurios

**Usar [mezcla.wav](mezcla.wav) desde el cuadro 0.** Dura 39,366667 s y termina justo antes del cuadro 2362. Para la repetición, unir el final al principio sin añadir silencio ni fundido. La aspiración de la sombra y el pulso musical continúan a través de esa unión.

**El remate está en 23,7167 s.** Los tres primeros nuggets chocan contra el plato en 23,3167, 23,3500 y 23,4167 s. Tras el tercero quedan 240 ms sin efectos. Se extingue la última sílaba de "peligro", cae el cuarto y Alfredo dice "se hacen los nuggets". La música sigue fuera durante la mano de Avril.

**Revisión visual prioritaria.** En 28,0333–28,1000 s se distingue algo turquesa entre los dedos y la boca de Bella. No puedo confirmar que muerda pollo. Conservé el plano y situé el crujido en el cierre que se ve a continuación. La imagen original permanece intacta.

## Qué se entrega y cómo se midió

| Concepto | Resultado |
|---|---|
| Cuatro WAV alineados | Estéreo PCM lineal de 24 bits, 48 000 Hz, 1 889 600 muestras por canal en cada archivo |
| Duración | 2362 cuadros a 60 fps, 800 muestras por cuadro |
| [Mezcla final](mezcla.wav) | **−14,0 LUFS integrados · −1,0 dBTP · 2,2 LU de rango** con FFmpeg EBU R128 |
| Segunda medición | Cálculo BS.1770 a 48 kHz de −13,954 LUFS. FFmpeg loudnorm midió −14,05 LUFS. Pico interpolado a 4× de −1,005 dBTP |
| [Voz](voz.wav) y [música](musica.wav) entre 350 y 7000 Hz | Con ambas activas, −23,18 y −31,38 dBFS RMS. La voz lleva **8,20 dB** de ventaja en estéreo y **8,44 dB** al sumar a mono |
| Con los silencios musicales incluidos | La ventaja sobre todo el tiempo hablado es 8,90 dB en estéreo |
| Música sin locución | −22,85 dBFS RMS en la pista durante las pausas de voz con música programada. En la suma final la contribución equivale a −20,89 dBFS RMS |
| [Efectos](efectos.wav) | 106 WAV individuales en [efectos/](efectos/). Al sumarlos en sus posiciones el error máximo frente a la pista es −132,45 dBFS |

Para medir la separación usé un filtro Butterworth de 350 a 7000 Hz por canal y comparé energías RMS durante los mismos 24,15 s. Detecté voz por cuadros de 1/60 s sobre −42 dBFS, uní huecos de hasta seis cuadros e incluí un cuadro de margen. Excluí los cortes intencionales de música de la medición simultánea. Tras aplicar a las pistas la ganancia común del máster, el margen simultáneo queda en 8,07 dB estéreo y 8,31 dB mono.

Las tres pistas separadas están **antes del máster**, a su nivel de mezcla. La voz ocupa el centro con la misma señal a izquierda y derecha. Para remezclar, alinear las tres a cero y mantener los faders a 0 dB. La mezcla final añade 1,96 dB en conjunto y un limitador estéreo enlazado con detección de pico real a 4×, hasta 2,85 dB de reducción. Para montar el reel basta el WAV de mezcla. No sumar las pistas encima de él.

## Música y ritmo

Escuché completas las cuatro pistas locales de Giulio Cercato, copiando el audio original a vídeos negros para el visor. Elegí **"Spicy"**. Sus primeras cuatro marcas de reloj dan gravedad a la espera. El piano corto sigue el paso de la manada y el cambio de instrumentación permite que la persecución arranque con fuerza después del silencio. "Coffee Break" sonaba a charla de café por la guitarra y el balanceo. "Shining Sun" y "Summer Feeling" tienen fragmentos vocales que compiten con las palabras. No incorporé otra canción.

| Tiempo del reel | Montaje desde el archivo de la marca |
|---|---|
| 37,3180 → fin → 0,0000–6,3000 | Inicio original desde 0,0000 s. Los tics entran al dormir. El piano aparece en su propio tiempo fuerte, bajo la entrada del narrador. Una sola lectura de la pista cruza la unión. |
| 6,3000–6,9000 | Corte de música. La ventisca acaba a 6,3000 s. Queda despejado "O sea…". |
| 6,9000–20,6000 | Retoma desde 7,7370 s del original, justo antes del pulso. El piano grave prepara el cambio de foco. |
| 20,6000–26,1000 | Silencio musical continuo, incluidos los golpes de 23,3000–23,7500 s. La presión grave y el aire de la amenaza están en efectos. |
| 26,1000–30,8550 | Vuelta fuerte desde 21,3890 s del original. |
| 30,8400–37,3200 | Breve cruce al cierre instrumental desde 40,3970 s. Decae hasta dejar al dinosaurio con el motor y la respiración. |

## Continuidad de voz y fuentes de los efectos

**Se oye un solo narrador.** El último tramo real sigue teniendo una dicción más pausada y una cercanía ligeramente distinta, sobre todo en "más seguro". Aislada se nota más la transición que dentro de la escena. Los niveles de partida ya eran próximos. Las mayores diferencias estaban en la altura y las eses.

- En 0,3000–20,3000 y 26,2000–33,7000 s ajusté la altura de HeyGen en −0,53 y −0,94 semitonos respectivamente, con formantes y duración conservados. Atenué hasta 2,5 dB la zona brillante de las eses, añadí reflexiones cortas y recuperé el RMS de cada fragmento. La compensación temporal del algoritmo fue de 0 y 1 ms.
- En **20,3000–26,2000 y 33,7000–fin** comprobé igualdad muestra por muestra de ambos canales de voz.wav con voz_sola.wav. Esto incluye las tomas de Alfredo y "Pero no estaban solos", cuyo origen no se especificaba. En el solape indicado para 33,7–33,8 s di prioridad al original. En la carpeta de trabajo quedó ganancia_entrega.npy con el factor lineal común, muestra por muestra, por si se necesita comprobar la suma.
- El rugido combina la toma animal de Sound, una capa grave y una exclamación aguda **ya grabada** en IMG_9047, 27,395–27,797 s. No puedo atribuir esa exclamación a Bella ni verificar la edad por el sonido. No generé voz humana ni imité a Alfredo. La aspiración está dividida en los archivos 104 y 03 para que la forma de onda continúe al repetir.
- En Target usé el fondo filtrado de IMG_9047 y los pliegues de 30,315, 16,625 y 31,185 s. En la caja entran las bolsas de IMG_0349 de 16,985 y 17,605 s. Quité el diálogo y dejé fuera los pitidos del lector.
- Las tomas de comida tienen conversación, vajilla y roces. No encontré tres mordidas limpias aislables. Usé fragmentos reales como ataques y fricción, más corteza quebrada y pulpa húmeda de Sound. La cuchara gigante incorpora IMG_0216_dic25 en 14,807–15,451 s. Para Avril usé fragmentos de ese mismo clip en torno a 39,32 y 39,69 s. Para Bella usé IMG_0215_dic25 en 6,635 y 9,69 s. Para Alvin usé IMG_0211_dic25 en 17,230, 5,150 y 19,180 s. El doble tintineo procede de 18,270 y 18,415 s de ese último clip.
- Recorté las tomas de Sound de animal, corteza, fruta, nieve, aire, calor y sello. Construí por código los golpes graves, resonancias de plato y bandeja, motores, gotas, burbujas, migas, copos y aire de la respiración. El suspiro es aire filtrado sin voz. Los sonidos de plato son breves y tienen poca resonancia porque el plato visible parece desechable.

## Escuchas críticas

En cada vuelta escuché los 39,37 s completos en banda completa y con simulación de bocina de teléfono. Para esta última sumé a mono, limité la banda a 350–7000 Hz, resalté la presencia de 1,35 a 3,84 kHz y apliqué saturación suave. También escuché los tres segundos de cada lado del bucle seguidos. La prueba de teléfono es una simulación, sin reproducción por altavoces.

| Vuelta | Nota | Juicio y corrección |
|---|---|---|
| 1 | **7,5/10** | La frase inicial se entendía. En las pruebas iniciales la carrera era rígida. Las caídas rápidas se perdían bajo "peligro" y el mordisco sonaba seco. En mono la música perdía demasiado centro y la diferencia llegaba a 10,93 dB. Varié los apoyos, separé el timbre de cada caída y reduje la anchura de la música. |
| 2 | **8,5/10** | El cuarto golpe ya quedaba solo y la diferencia en mono se redujo a 8,54 dB. El mordisco de la cuchara aún se parecía a una rotura y el de Alvin restaba claridad al final de "honores". Recorté los arranques de las bolsas, añadí pulpa al ataque y abrí un hueco para la ese. |
| 3 | **9/10** | Se oye el rugido y se entiende "Dicen". El cambio a la tienda, la espera y el cuarto golpe funcionan en el filtro de móvil. El rugido vuelve sin clic. La entrega conserva dos límites perceptibles, la cadencia más lenta al final y el gesto ambiguo de Bella. |
| Comprobación de entrega | **9/10** | Tras bajar el ajuste general 0,05 dB verifiqué otra vez los dos canales, la escucha completa, la versión de móvil y la unión. La diferencia RMS entre canales es de solo 0,07 dB y la correlación L/R es +0,990. No oí una palabra ajena a la narración. |

## Imagen que conviene revisar

Vi el armado completo con sonido y volví a los contactos a 60 cuadros/s. Estas observaciones se refieren a lo que se ve en esa copia. Dejé fuera la falta de nitidez y la repetición de cuadros del borrador 3D.

| Segundo y cuadro | Observación |
|---|---|
| 0,0000 · c0 | La tarjeta dice "Ya sé cómo se extinguieron los dinosaurios de verdad". Alfredo empieza con "Dicen que a los dinosaurios los extinguió un meteorito". La tarjeta funciona como título, no como transcripción. |
| 3,2000 · c192 | Al volver al plato de frente asoma una pequeña franja marrón vertical por la esquina superior izquierda. Revisar si es un elemento del fondo que debe quedar en campo. |
| 7,0667 · c424 y 9,7333 · c584 | Por el borde derecho entra otra bolsa sostenida por una mano. En 9,1333 s · c548 el texto cruza justo el borde inferior de la bolsa que va a tocar Archie. Por momentos cuesta distinguir el primer contacto. |
| 10,4000 · c624 | En la caja queda visible a la derecha un envase distinto con una foto de pizza. La bolsa protagonista está en primer plano. |
| 21,9500 · c1317 y 22,9000 · c1374 | La gigante come una cucharada de pasta amarilla. En el plano siguiente se ve comida en la boca antes de que levante la vista. El golpe enorme corresponde a la perspectiva de los dinosaurios. |
| 23,2500 · c1395 | Al girar, el dinosaurio de la izquierda queda de canto y parece rozar el lateral de la salsera. Se resuelve a 23,3167 s. |
| 25,4000 · c1524 | El subtítulo dice "Pero no les funcionó". En la grabación se percibe "le funcionó" o una ese muy suave. Lo señalo como duda de dicción. |
| 26,0333 · c1562 | El corte salta de tener la pieza junto al recipiente a mostrarla en las dos manos. También cambia la posición de la cuchara blanca. |
| 27,3167 · c1639 | La toma de Avril termina con la pieza aún entre los dientes. No se ve el desprendimiento del bocado. |
| **28,0333–28,1000 · c1682–1686** | **Objeto turquesa en la boca de Bella**, posible chicle. En c1682 se ven las piezas de pollo sobre el plato. El sonido acompaña el gesto y no permite asegurar qué come. |
| 29,6000 · c1776 | Alvin ya separó la mano. En 30,0000 s · c1800 quedan piezas sobre su plato. A 30,1667 s · c1810 se pasa a otra escena con distinta ropa e iluminación de día. |
| 31,5667 · c1894 y 32,2000 · c1932 | El plato de Bella empieza boca abajo. Al alzarlo se ven migas y una pinza amarilla en la mesa. Es fácil confundirla con un resto de comida. |
| 36,4167 · c2185 y 38,0167 · c2281 | El último baja la cabeza y cierra el ojo. Aún parece apoyado en las patas, así que el suspiro acompaña el cabeceo sin un golpe de cuerpo entero. |

## Sincronía y archivos sueltos

Cada cuadro se cuenta desde cero. El segundo se refiere a la entrada del archivo en la línea de tiempo y se redondea a cuatro decimales. Para situarlo sin redondeo se puede usar la columna de muestras. En los ambientes se indica la entrada de la capa, en los golpes se alineó el ataque y después se dejó sonar la resonancia.

- **Sombra y frío.** La sombra entra a 3,2000 s y alcanza los cuerpos en 3,6167 s. En la nieve, las piezas del primer término ocultan por momentos los apoyos de las de atrás. Para situar esos pasos seguí la oscilación de cada cuerpo.
- **Despertar.** En 16,9000, 17,0333, 17,2000 y 17,5000 s empieza el movimiento de cada pieza. Los cuatro "toc" se oyen al volver al plato en 17,1500, 17,3000, 17,4500 y 17,7500 s. Separé el impulso del contacto.
- **Lago.** El borde oculta las patas. Tomé como referencias la aparición y desaparición de la cabeza de la derecha. El tercer salto termina cuando ya se detuvo la música.
- **Caídas.** Los máximos de energía de 3 ms de las cuatro piezas se producen dentro de sus cuadros de contacto, en los primeros 1–3 ms. El tercer sonido termina a 23,4767 s y el cuarto entra a 23,7167 s.
- **Bucle.** La luz se insinúa con el sello en 38,6500 s. La aspiración empieza en 38,9500 s y continúa hasta 0,1833 s del nuevo pase. El rugido arranca en 0,0000 s y decae hasta 1,8500 s.

| Archivo | Segundo | Cuadro | Muestra inicial | Duración (s) |
|---|---:|---:|---:|---:|
| [01_rugido.wav](efectos/01_rugido.wav) | 0,0000 | 0 | 0 | 1,8500 |
| [02_exclamacion_real.wav](efectos/02_exclamacion_real.wav) | 0,0000 | 0 | 0 | 0,4020 |
| [03_aspiracion_inicio.wav](efectos/03_aspiracion_inicio.wav) | 0,0000 | 0 | 0 | 0,1833 |
| [04_giro_derecha.wav](efectos/04_giro_derecha.wav) | 0,8000 | 48 | 38400 | 0,3854 |
| [05_giro_izquierda.wav](efectos/05_giro_izquierda.wav) | 1,0667 | 64 | 51200 | 0,3343 |
| [06_pata_plato_1.wav](efectos/06_pata_plato_1.wav) | 1,8333 | 110 | 88000 | 0,1200 |
| [07_pata_plato_2.wav](efectos/07_pata_plato_2.wav) | 1,9333 | 116 | 92800 | 0,1200 |
| [08_pata_plato_3.wav](efectos/08_pata_plato_3.wav) | 2,0667 | 124 | 99200 | 0,1200 |
| [09_pata_plato_4.wav](efectos/09_pata_plato_4.wav) | 2,1333 | 128 | 102400 | 0,1200 |
| [10_pata_plato_5.wav](efectos/10_pata_plato_5.wav) | 2,2000 | 132 | 105600 | 0,1200 |
| [11_pata_plato_6.wav](efectos/11_pata_plato_6.wav) | 2,8667 | 172 | 137600 | 0,1200 |
| [12_pata_plato_7.wav](efectos/12_pata_plato_7.wav) | 2,9000 | 174 | 139200 | 0,1200 |
| [13_pata_plato_8.wav](efectos/13_pata_plato_8.wav) | 2,9667 | 178 | 142400 | 0,1200 |
| [14_pata_plato_9.wav](efectos/14_pata_plato_9.wav) | 3,0333 | 182 | 145600 | 0,1200 |
| [15_pata_plato_10.wav](efectos/15_pata_plato_10.wav) | 3,0667 | 184 | 147200 | 0,1200 |
| [16_pata_plato_11.wav](efectos/16_pata_plato_11.wav) | 3,1333 | 188 | 150400 | 0,1200 |
| [17_pata_plato_12.wav](efectos/17_pata_plato_12.wav) | 3,1667 | 190 | 152000 | 0,1200 |
| [18_sombra_aire.wav](efectos/18_sombra_aire.wav) | 3,2000 | 192 | 153600 | 1,2000 |
| [19_sombra_impacto.wav](efectos/19_sombra_impacto.wav) | 3,6167 | 217 | 173600 | 0,7600 |
| [20_temblor_empanizado.wav](efectos/20_temblor_empanizado.wav) | 3,7167 | 223 | 178400 | 0,6800 |
| [21_ventisca.wav](efectos/21_ventisca.wav) | 4,4000 | 264 | 211200 | 1,9000 |
| [22_nieve_1.wav](efectos/22_nieve_1.wav) | 4,4333 | 266 | 212800 | 0,2117 |
| [23_nieve_2.wav](efectos/23_nieve_2.wav) | 4,5333 | 272 | 217600 | 0,2760 |
| [24_nieve_3.wav](efectos/24_nieve_3.wav) | 4,6500 | 279 | 223200 | 0,2374 |
| [25_nieve_4.wav](efectos/25_nieve_4.wav) | 4,8000 | 288 | 230400 | 0,2489 |
| [26_nieve_5.wav](efectos/26_nieve_5.wav) | 4,9333 | 296 | 236800 | 0,1933 |
| [27_nieve_6.wav](efectos/27_nieve_6.wav) | 5,1000 | 306 | 244800 | 0,2540 |
| [28_nieve_7.wav](efectos/28_nieve_7.wav) | 5,2500 | 315 | 252000 | 0,2825 |
| [29_nieve_8.wav](efectos/29_nieve_8.wav) | 5,4000 | 324 | 259200 | 0,2273 |
| [30_nieve_9.wav](efectos/30_nieve_9.wav) | 5,6000 | 336 | 268800 | 0,1779 |
| [31_nieve_10.wav](efectos/31_nieve_10.wav) | 5,7500 | 345 | 276000 | 0,3022 |
| [32_nieve_11.wav](efectos/32_nieve_11.wav) | 5,9000 | 354 | 283200 | 0,2580 |
| [33_nieve_12.wav](efectos/33_nieve_12.wav) | 6,0500 | 363 | 290400 | 0,2092 |
| [34_nieve_13.wav](efectos/34_nieve_13.wav) | 6,1500 | 369 | 295200 | 0,2000 |
| [35_pasillo_9047.wav](efectos/35_pasillo_9047.wav) | 6,3667 | 382 | 305600 | 4,0000 |
| [36_motor_tienda.wav](efectos/36_motor_tienda.wav) | 6,3667 | 382 | 305600 | 4,0000 |
| [37_ajuste_bolsa.wav](efectos/37_ajuste_bolsa.wav) | 7,4000 | 444 | 355200 | 0,3190 |
| [38_archie_toca.wav](efectos/38_archie_toca.wav) | 9,1333 | 548 | 438400 | 0,5260 |
| [39_archie_sujeta.wav](efectos/39_archie_sujeta.wav) | 9,3667 | 562 | 449600 | 0,3300 |
| [40_bolsa_cede.wav](efectos/40_bolsa_cede.wav) | 9,9667 | 598 | 478400 | 0,5230 |
| [41_bolsa_caja.wav](efectos/41_bolsa_caja.wav) | 10,3667 | 622 | 497600 | 0,4050 |
| [42_pliegue_caja.wav](efectos/42_pliegue_caja.wav) | 10,8333 | 650 | 520000 | 0,3690 |
| [43_rele_resistencia.wav](efectos/43_rele_resistencia.wav) | 11,3667 | 682 | 545600 | 0,1960 |
| [44_conveccion.wav](efectos/44_conveccion.wav) | 11,3667 | 682 | 545600 | 5,0000 |
| [45_dorado.wav](efectos/45_dorado.wav) | 11,9000 | 714 | 571200 | 4,4667 |
| [46_deshielo_1.wav](efectos/46_deshielo_1.wav) | 11,9167 | 715 | 572000 | 0,1860 |
| [47_deshielo_2.wav](efectos/47_deshielo_2.wav) | 12,1667 | 730 | 584000 | 0,1860 |
| [48_deshielo_3.wav](efectos/48_deshielo_3.wav) | 12,3667 | 742 | 593600 | 0,1860 |
| [49_deshielo_4.wav](efectos/49_deshielo_4.wav) | 12,7167 | 763 | 610400 | 0,1860 |
| [50_deshielo_5.wav](efectos/50_deshielo_5.wav) | 12,8167 | 769 | 615200 | 0,1860 |
| [51_vuelta_rejilla_1.wav](efectos/51_vuelta_rejilla_1.wav) | 13,2000 | 792 | 633600 | 0,1950 |
| [52_vuelta_rejilla_2.wav](efectos/52_vuelta_rejilla_2.wav) | 13,3333 | 800 | 640000 | 0,1950 |
| [53_vuelta_rejilla_3.wav](efectos/53_vuelta_rejilla_3.wav) | 13,6333 | 818 | 654400 | 0,1950 |
| [54_vuelta_rejilla_4.wav](efectos/54_vuelta_rejilla_4.wav) | 13,9000 | 834 | 667200 | 0,1950 |
| [55_sacudida.wav](efectos/55_sacudida.wav) | 16,4167 | 985 | 788000 | 0,3902 |
| [56_impulso_1.wav](efectos/56_impulso_1.wav) | 16,9000 | 1014 | 811200 | 0,2500 |
| [57_impulso_2.wav](efectos/57_impulso_2.wav) | 17,0333 | 1022 | 817600 | 0,2667 |
| [58_toc_despertar_1.wav](efectos/58_toc_despertar_1.wav) | 17,1500 | 1029 | 823200 | 0,1200 |
| [59_impulso_3.wav](efectos/59_impulso_3.wav) | 17,2000 | 1032 | 825600 | 0,2500 |
| [60_toc_despertar_2.wav](efectos/60_toc_despertar_2.wav) | 17,3000 | 1038 | 830400 | 0,1200 |
| [61_toc_despertar_3.wav](efectos/61_toc_despertar_3.wav) | 17,4500 | 1047 | 837600 | 0,1200 |
| [62_impulso_4.wav](efectos/62_impulso_4.wav) | 17,5000 | 1050 | 840000 | 0,2500 |
| [63_toc_despertar_4.wav](efectos/63_toc_despertar_4.wav) | 17,7500 | 1065 | 852000 | 0,1258 |
| [64_migas.wav](efectos/64_migas.wav) | 17,8167 | 1069 | 855200 | 0,3872 |
| [65_salsa_espesa.wav](efectos/65_salsa_espesa.wav) | 18,4500 | 1107 | 885600 | 0,2420 |
| [66_onda_salsa.wav](efectos/66_onda_salsa.wav) | 18,7667 | 1126 | 900800 | 0,1520 |
| [67_salto_lago_1.wav](efectos/67_salto_lago_1.wav) | 19,2833 | 1157 | 925600 | 0,2000 |
| [68_apoyo_lago_1.wav](efectos/68_apoyo_lago_1.wav) | 19,6333 | 1178 | 942400 | 0,1200 |
| [69_salto_lago_2.wav](efectos/69_salto_lago_2.wav) | 19,8333 | 1190 | 952000 | 0,2000 |
| [70_apoyo_lago_2.wav](efectos/70_apoyo_lago_2.wav) | 20,2333 | 1214 | 971200 | 0,1200 |
| [71_salto_lago_3.wav](efectos/71_salto_lago_3.wav) | 20,4333 | 1226 | 980800 | 0,2000 |
| [72_acecho.wav](efectos/72_acecho.wav) | 20,6000 | 1236 | 988800 | 1,3500 |
| [73_apoyo_lago_3.wav](efectos/73_apoyo_lago_3.wav) | 20,8333 | 1250 | 1000000 | 0,1200 |
| [74_cambio_foco.wav](efectos/74_cambio_foco.wav) | 21,0667 | 1264 | 1011200 | 0,4300 |
| [75_mordisco_gigante.wav](efectos/75_mordisco_gigante.wav) | 21,9500 | 1317 | 1053600 | 0,3900 |
| [76_mandibula.wav](efectos/76_mandibula.wav) | 22,0333 | 1322 | 1057600 | 0,3100 |
| [77_caida_izquierda.wav](efectos/77_caida_izquierda.wav) | 23,3167 | 1399 | 1119200 | 0,0270 |
| [78_caida_centro.wav](efectos/78_caida_centro.wav) | 23,3500 | 1401 | 1120800 | 0,0380 |
| [79_caida_derecha.wav](efectos/79_caida_derecha.wav) | 23,4167 | 1405 | 1124000 | 0,0600 |
| [80_caida_rezagado.wav](efectos/80_caida_rezagado.wav) | 23,7167 | 1423 | 1138400 | 0,1030 |
| [81_dedos.wav](efectos/81_dedos.wav) | 24,3167 | 1459 | 1167200 | 0,1870 |
| [82_roce_al_levantar.wav](efectos/82_roce_al_levantar.wav) | 24,7000 | 1482 | 1185600 | 0,4905 |
| [83_crujido_avril.wav](efectos/83_crujido_avril.wav) | 27,2333 | 1634 | 1307200 | 0,4280 |
| [84_crujido_bella.wav](efectos/84_crujido_bella.wav) | 28,2333 | 1694 | 1355200 | 0,3365 |
| [85_crujido_alvin.wav](efectos/85_crujido_alvin.wav) | 28,8833 | 1733 | 1386400 | 0,5433 |
| [86_alvin_separa.wav](efectos/86_alvin_separa.wav) | 29,4833 | 1769 | 1415200 | 0,2024 |
| [87_desierto.wav](efectos/87_desierto.wav) | 30,1667 | 1810 | 1448000 | 3,3333 |
| [88_cubierto.wav](efectos/88_cubierto.wav) | 31,9333 | 1916 | 1532800 | 0,4528 |
| [89_motor_refugio.wav](efectos/89_motor_refugio.wav) | 33,5000 | 2010 | 1608000 | 5,8130 |
| [90_hielo_1.wav](efectos/90_hielo_1.wav) | 33,7000 | 2022 | 1617600 | 0,1465 |
| [91_hielo_2.wav](efectos/91_hielo_2.wav) | 33,9000 | 2034 | 1627200 | 0,1582 |
| [92_hielo_3.wav](efectos/92_hielo_3.wav) | 34,0500 | 2043 | 1634400 | 0,1786 |
| [93_hielo_4.wav](efectos/93_hielo_4.wav) | 34,2000 | 2052 | 1641600 | 0,1465 |
| [94_hielo_5.wav](efectos/94_hielo_5.wav) | 34,3000 | 2058 | 1646400 | 0,1582 |
| [95_hielo_6.wav](efectos/95_hielo_6.wav) | 34,4500 | 2067 | 1653600 | 0,1786 |
| [96_derrape.wav](efectos/96_derrape.wav) | 34,5000 | 2070 | 1656000 | 0,6100 |
| [97_hielo_7.wav](efectos/97_hielo_7.wav) | 34,5500 | 2073 | 1658400 | 0,1465 |
| [98_freno.wav](efectos/98_freno.wav) | 34,9667 | 2098 | 1678400 | 0,1550 |
| [99_copos.wav](efectos/99_copos.wav) | 35,6000 | 2136 | 1708800 | 3,0000 |
| [100_suspiro.wav](efectos/100_suspiro.wav) | 36,0167 | 2161 | 1728800 | 0,9220 |
| [101_se_acomoda.wav](efectos/101_se_acomoda.wav) | 36,4167 | 2185 | 1748000 | 0,3056 |
| [102_sello.wav](efectos/102_sello.wav) | 38,6500 | 2319 | 1855200 | 0,3669 |
| [103_luz.wav](efectos/103_luz.wav) | 38,7000 | 2322 | 1857600 | 0,2230 |
| [104_aspiracion_fin.wav](efectos/104_aspiracion_fin.wav) | 38,9500 | 2337 | 1869600 | 0,4167 |
| [105_abre_el_ojo.wav](efectos/105_abre_el_ojo.wav) | 38,9500 | 2337 | 1869600 | 0,0573 |
| [106_regresa_sombra.wav](efectos/106_regresa_sombra.wav) | 39,0000 | 2340 | 1872000 | 0,3460 |
