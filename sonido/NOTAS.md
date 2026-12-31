# Reel 1 · Notas de sonido

[Mezcla para montaje](mezcla.wav) · [Voz](voz.wav) · [Música](musica.wav) · [Informe de revisión](../INFORME.md)

**33,400 s exactos · 1.603.200 muestras por canal · 48 kHz · PCM de 24 bits · estéreo.** Colocar la mezcla desde el cuadro 0, a ganancia unitaria. Los tres bips ya llevan los 7 dB extra.

## Música y niveles

Elegí "Spicy", de Giulio Cercato, por los acentos cortos de piano y las pausas que dejan respirar la confesión. Usé el archivo local `material/musica/Spicy.mp4` a velocidad original.

| Entrada y salida en el reel | Fragmento de la canción | Música por debajo de la voz |
|---|---|---:|
| 0,000–9,650 s | 2,393–12,043 s | 8,36 dB |
| 12,350–31,950 s | 11,890–31,490 s | 8,47 dB |

Diferencia RMS entre las pistas estéreo de voz y música filtradas de 350 a 7000 Hz en cada tramo completo. Los metales ceden espacio al giro del pollo y a las vocales finales. No hay subidas automáticas en las pausas.

| Medición sobre el WAV final | Resultado |
|---|---:|
| Sonoridad integrada | -14,01 LUFS |
| Pico real | -1,02 dBTP |
| Pico de muestra | -1,125 dBFS |
| Rango de sonoridad | 2,7 LU |
| Pico de cada bip | -14,7268 dBFS |
| Duración de cada bip | 0,280 s |

Verifiqué sonoridad y pico real con FFmpeg. Al primer bip se cortan música, burbujeo y ambiente. Hay silencio digital entre señales. La cinta termina en 12,300 s. La música se detiene en 31,950 s y queda sólo la reacción real. Escuché también el empalme del final con el inicio. En el visor los bips sorprenden sin resultar molestos.

## Voz

A, B y C se entienden completas. Conservé la voz y el grito de los archivos originales. No oigo sílabas cortadas ni frases que necesiten reemplazo. Apliqué ecualización moderada respecto de DJI_143948, compresión suave y fundidos cortos sin puerta de ruido.

- **0,03 y 9,26–9,43 s.** En A el primer "Le" entra casi sobre el golpe y "dedo" cae de volumen al final. Aparté el piano y las burbujas y conservé la cola disponible.
- **16,20–20,40 s.** Al pasar a la cámara se percibe algo más de habitación. En 19,52–19,83 s atenué el tono de fondo de la toma bajo "cuando estás". Se conserva el timbre de Alfredo y la sincronía con los labios.
- **23,67–24,06 y 25,49–25,68 s.** Se conservan los dos finales de "pollo", incluido el primero más allá del límite nominal de B. En la segunda mención hay un acento de metal muy cerca de la última vocal. Lo atenué para que se entienda la palabra.
- **25,89–27,60 s.** Antes se juntaban "proteína" e "Y ella". Quité 170 ms del silencio de B entre 11,765 y 11,935 s para adelantar sólo "Por eso trae veintiséis gramos de proteína". Dejé la entrada de C en su posición original.
- **30,66–31,26 s.** C estira la última vocal de "quiere". Se oye como vacilación cómica. Mantuve la vocal completa y la pausa antes de "que le enseñe a amasar".
- **31,950–33,400 s.** Grito y reacción de DJI_143928 desde 8,170 s. Dejé terminar "amasar" antes del grito. La salida cae a cero para volver al salto sin clic.

## Efectos

Cada archivo está impreso al volumen y con el panorama de la mezcla. El segundo indica el inicio del archivo en el reel. La columna de pico expresa el máximo de muestra entre los dos canales. La nota es mi valoración de naturalidad, sincronía y claridad en contexto, sobre 10.

| Inicio (s) | Archivo | Acción | Duración (s) | Pico (dBFS) | Nota / 10 |
|---:|---|---|---:|---:|---:|
| 0,000 | [01_salto_aire.wav](efectos/01_salto_aire.wav) | Salto y aire | 0,536 | -15,55 | 8,6 |
| 0,033 | [02_pop_jugoso.wav](efectos/02_pop_jugoso.wav) | Despegue húmedo | 0,200 | -18,59 | 8,4 |
| 0,115 | [03_capas.wav](efectos/03_capas.wav) | Capas que se separan | 0,535 | -16,75 | 8,6 |
| 1,950 | [04_compresion.wav](efectos/04_compresion.wav) | Compresión y succión | 0,490 | -14,36 | 8,3 |
| 2,100 | [04b_polvo.wav](efectos/04b_polvo.wav) | Polvo previo al golpe | 0,340 | -18,65 | 8,4 |
| 2,440 | [05_harina.wav](efectos/05_harina.wav) | Golpe sordo de harina | 0,366 | -9,15 | 9,0 |
| 2,600 | [06_rodillo_gira.wav](efectos/06_rodillo_gira.wav) | Giro del rodillo | 0,150 | -14,55 | 8,2 |
| 2,860 | [07_rodillo_masa.wav](efectos/07_rodillo_masa.wav) | Madera contra masa y mesa | 0,242 | -8,55 | 9,0 |
| 2,951 | [08_huevo_1.wav](efectos/08_huevo_1.wav) | Primera cáscara | 0,151 | -13,25 | 8,6 |
| 3,060 | [09_huevo_2.wav](efectos/09_huevo_2.wav) | Segunda cáscara y yema | 0,207 | -12,45 | 8,7 |
| 4,100 | [10_salida_derecha.wav](efectos/10_salida_derecha.wav) | Barrido a la derecha | 0,200 | -12,55 | 8,6 |
| 4,620 | [11_olla.wav](efectos/11_olla.wav) | Olla de peltre en la mesa | 0,420 | -9,34 | 9,1 |
| 4,650 | [12_tomates.wav](efectos/12_tomates.wav) | Tomates que caen en la olla | 0,276 | -12,95 | 8,6 |
| 4,870 | [13_espiral.wav](efectos/13_espiral.wav) | Espiral de salsa | 0,430 | -13,00 | 8,7 |
| 5,900 | [14_succion_olla.wav](efectos/14_succion_olla.wav) | Succión y salida de la olla | 0,250 | -12,85 | 8,6 |
| 6,200 | [15_freno_metal.wav](efectos/15_freno_metal.wav) | Freno del rallador | 0,160 | -15,94 | 8,3 |
| 6,600 | [16_rallador.wav](efectos/16_rallador.wav) | Pasadas del rallador | 1,400 | -13,65 | 9,2 |
| 6,720 | [17_nevada.wav](efectos/17_nevada.wav) | Caída del queso rallado | 1,280 | -19,95 | 8,3 |
| 8,200 | [18_remolino.wav](efectos/18_remolino.wav) | Remolino ascendente | 0,620 | -13,25 | 8,5 |
| 8,900 | [19_brillo.wav](efectos/19_brillo.wav) | Brillo del molde | 0,480 | -22,55 | 8,2 |
| 8,900 | [20_burbujas.wav](efectos/20_burbujas.wav) | Queso caliente hasta el corte | 0,750 | -20,35 | 8,7 |
| 9,120 | [21_guantes.wav](efectos/21_guantes.wav) | Guantes sobre cerámica | 0,286 | -16,75 | 8,3 |
| 9,650 | [22_bip_1.wav](efectos/22_bip_1.wav) | Microondas, primer bip | 0,280 | -14,73 | 9,5 |
| 10,100 | [23_bip_2.wav](efectos/23_bip_2.wav) | Microondas, segundo bip | 0,280 | -14,73 | 9,5 |
| 10,550 | [24_bip_3.wav](efectos/24_bip_3.wav) | Microondas, tercer bip | 0,280 | -14,73 | 9,5 |
| 11,050 | [25_rebobinado.wav](efectos/25_rebobinado.wav) | Rebobinado y freno de cinta | 1,250 | -11,25 | 8,6 |
| 12,300 | [26_cocina.wav](efectos/26_cocina.wav) | Ambiente real de cocina | 3,900 | -35,95 | 8,5 |
| 20,400 | [27_tension.wav](efectos/27_tension.wav) | Tensión ascendente | 2,960 | -22,15 | 8,3 |
| 20,960 | [28_gota_1.wav](efectos/28_gota_1.wav) | Gota de salsa 1 | 0,118 | -17,01 | 8,5 |
| 21,980 | [29_gota_2.wav](efectos/29_gota_2.wav) | Gota de salsa 2 | 0,118 | -15,75 | 8,6 |
| 22,740 | [30_gota_3.wav](efectos/30_gota_3.wav) | Gota de salsa 3 | 0,118 | -18,35 | 8,4 |
| 23,260 | [31_gota_4.wav](efectos/31_gota_4.wav) | Gota de salsa 4 | 0,118 | -16,55 | 8,5 |
| 23,400 | [32_lamina.wav](efectos/32_lamina.wav) | Volteo de la lámina | 0,200 | -11,55 | 8,8 |
| 23,600 | [33_pollo.wav](efectos/33_pollo.wav) | Caída del pollo | 0,320 | -8,75 | 9,1 |
| 27,550 | [34_queso_final.wav](efectos/34_queso_final.wav) | Queso caliente del regreso | 2,150 | -18,65 | 8,8 |
| 27,560 | [35_vapor.wav](efectos/35_vapor.wav) | Vapor | 1,950 | -24,95 | 8,2 |
| 27,990 | [36_destello.wav](efectos/36_destello.wav) | Destello sobre la lasaña | 0,480 | -22,35 | 8,2 |
| 31,150 | [37_harina_corta.wav](efectos/37_harina_corta.wav) | Explosión corta de harina | 0,168 | -10,95 | 8,9 |
| 31,720 | [38_rodillo_final.wav](efectos/38_rodillo_final.wav) | Golpe final de rodillo | 0,230 | -6,25 | 9,1 |

Se mantienen todos los golpes. Añadí sólo la entrada de polvo a 2,100 s para acompañar la apertura visible antes del impacto de 2,440 s. El ambiente sale de los huecos de Video_267440. Los demás efectos combinan fragmentos de las escenas, fricciones, resonancias y ruido filtrado por código. Los bips simulan un avisador piezoeléctrico de 2048 Hz.

Escuché los 39 efectos por separado, la mezcla completa por ventanas de 3 a 5 s, una simulación en mono de 350 a 7000 Hz y la mezcla unida al video de Claude. La prueba de teléfono fue en el visor. No usé el altavoz físico. El error máximo entre el WAV final y la suma de los archivos colocados a ganancia unitaria fue de -126,43 dBFS.
