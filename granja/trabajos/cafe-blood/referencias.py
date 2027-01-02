"""Reduce los cuadros de referencia a rejillas BGR de 27 x 48 para el test CPU/GPU."""
import cv2,numpy as np,sys
from pathlib import Path
ref=Path(sys.argv[1])
cv2.setNumThreads(2)
def cuadro(v,f):
    p=ref/str(v)/f'{f:05d}.png'
    im=cv2.imread(str(p),cv2.IMREAD_COLOR)
    assert im.shape==(1920,1080,3)
    return cv2.resize(im,(27,48),interpolation=cv2.INTER_AREA)
arr=np.array([[cuadro(v,f) for f in range(360)] for v in range(2)])
np.savez_compressed(Path(sys.argv[2])/'referencia.npz',bgr=arr)
print(arr.shape)
