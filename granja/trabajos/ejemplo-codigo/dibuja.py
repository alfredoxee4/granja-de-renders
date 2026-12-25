"""Ejemplo de animacion hecha solo con codigo: una pelota que rebota.   python dibuja.py ESCENA "1-5,9" CARPETA"""
import sys

import cv2
import numpy as np

ANCHO, ALTO, FPS = 1080, 1920, 60


def rango(texto):
    r = []
    for q in texto.split(','): a, _, b = q.partition('-'); r += range(int(a), int(b or a) + 1)
    return r


def cuadro(f):
    t = (f % FPS) / FPS; y = 1500 - 3000 * t * (1 - t); alto = (1500 - y) / 750
    im = np.zeros((ALTO, ANCHO, 4), 'u1'); sombra = np.zeros((ALTO, ANCHO), 'u1')
    cv2.ellipse(sombra, (540, 1610), (int(150 - 50 * alto), int(34 - 12 * alto)), 0, 0, 360, int(150 - 90 * alto), -1, cv2.LINE_AA); im[..., 3] = cv2.GaussianBlur(sombra, (0, 0), 14)
    pelota = np.zeros((ALTO, ANCHO), 'u1'); cv2.circle(pelota, (540, int(y)), 110, 255, -1, cv2.LINE_AA)
    luz = np.clip(1.15 - np.hypot(*np.ogrid[-y + 45:ALTO - y + 45, -500:ANCHO - 500]) / 260, .35, 1)[..., None]; color = np.uint8(np.float32([40, 140, 250]) * luz)
    a = pelota[..., None] / 255; im[..., :3] = im[..., :3] * (1 - a) + color * a; im[..., 3] = np.maximum(im[..., 3], pelota)
    return im


if __name__ == '__main__':
    _, escena, cuadros, salida = sys.argv
    for f in rango(cuadros): cv2.imwrite(f'{salida}/c_{f:04d}.png', cuadro(f))
