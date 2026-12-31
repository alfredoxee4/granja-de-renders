# Dinosaurios

Las fuentes se ejecutan en esta Mac desde la carpeta dinos con `../../../../herramientas/blender1.sh escenas/eN.py`. E1 contiene también las funciones comunes. Cada ejecución parte de una escena vacía, usa dinolib y empaca las imágenes. La granja solo necesita el .blend. Renderizar del cuadro 1 al último a 1080 × 1920 y 60 fps, Cycles 32, OpenImageDenoise, obturador 0,5, vista Standard. Para las tomas reales, conservar PNG RGBA con alfa recto. Los .blend no llevan sonido.

Para unir E1, E5 y E7 se usa `python escenas/une_real.py 1 carpeta_png carpeta_salida --base /ruta/a/trabajo3d`, sustituyendo el número según corresponda. Requiere numpy, cv2 y los JPEG de cámara en H y A. Los PNG empiezan en 1. Se puede limitar el intervalo con --desde y --hasta. El programa usa los mapas de cámara, el contorno de las mallas, luz y grano del plato, sombras y corrección radial. La salida es RGB de 8 bits. Conservar los originales por separado.

Las muestras son pruebas a 270 × 480, 8 muestras, con cuadros salteados y voz de referencia a 30 fps. La cadencia intermedia y el ruido de sombra no son los del render completo. No llevan efectos ni sonido directo.

## E1 · 190 cuadros

H 78 a 267, corte en H 268. Un ojo, la cola, el brinco y la pausa antes del choque de hocicos y la carrera. El reencuadre del plano completo en une_real sigue el plato a partir de H 85 y deja la boca fuera a tiempo para evitar la mueca y el posible chicle. La cámara regresa a su encuadre nativo. Usar el rugido de sonido, Bella solo hace el gesto en el original.

## E3 y E8 · hechas en la nube por Claude

Comparten congelador.py (nieve, bolsa con la etiqueta real en tex/bolsa.jpg, hielo, copos). E3 120 cuadros; E8 270: la sombra de la niña es una silueta detrás de la cámara. Astra no tiene que hacerlas.
