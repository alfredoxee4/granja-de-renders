# camara.py : perspectiva de la sala (tripode fijo) a partir de tres puntos de fuga medidos. Ejes: X derecha a lo largo de las tablas, Y hacia el fondo, Z arriba; piso en Z=0; metros.
import numpy as np
W,H=1080,1920; C=np.array([540.,960.]); F=1760.; ALT=1.45
def _n(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
fondo=_n([768-540,512-960,F]); abajo=_n([775-540,7950-960,F])
Yc=fondo; Zc=-_n(abajo-np.dot(abajo,Yc)*Yc); Xc=np.cross(Yc,Zc)          # ejes del mundo vistos en la camara (x der, y abajo, z adelante)
if Xc[0]<0: Xc=-Xc
R=np.stack([Xc,Yc,Zc],1)                                                 # mundo -> camara
def proy(P):
    P=np.asarray(P,float); q=(P-np.array([0,0,ALT]))@R.T; return np.stack([F*q[...,0]/q[...,2]+C[0],F*q[...,1]/q[...,2]+C[1]],-1), q[...,2]
def piso(xy,z=0.):
    xy=np.asarray(xy,float); d=np.concatenate([xy-C,np.full(xy.shape[:-1]+(1,),F)],-1)@R; k=(z-ALT)/d[...,2]; return np.array([0,0,ALT])+d*k[...,None]
def matriz_blender():                                                    # camara de Blender: x der, y arriba, mira hacia -z
    M=np.eye(4); M[:3,0]=R.T@[1,0,0]; M[:3,1]=R.T@[0,-1,0]; M[:3,2]=R.T@[0,0,-1]; M[2,3]=ALT; return M
if __name__=='__main__':
    print(np.round(R,4), np.linalg.det(R)); print('Bella pies',piso([725,1175])); print('pared fondo',piso([950,926])); print('piso abajo',piso([540,1915]))
    from PIL import Image, ImageDraw
    im=Image.open('/home/claude/dinero/cuadros/mediana.png').convert('RGB'); d=ImageDraw.Draw(im); y0=piso([768,1866])[1]
    for k in range(0,26):
        a,b=proy([[-3,y0+k*.178,0],[4,y0+k*.178,0]])[0]; d.line([tuple(a),tuple(b)],fill=(255,0,0),width=2)
    for x in np.arange(-3,4.01,.5):
        a,b=proy([[x,1.55,0],[x,6.15,0]])[0]; d.line([tuple(a),tuple(b)],fill=(0,120,255),width=2)
    yf=piso([950,926])[1]
    for x in np.arange(-3,4.01,.5): a,b=proy([[x,yf,0],[x,yf,2.7]])[0]; d.line([tuple(a),tuple(b)],fill=(0,200,80),width=1)
    a,b=proy([[-3,yf,2.7],[4,yf,2.7]])[0]; d.line([tuple(a),tuple(b)],fill=(0,200,80),width=2)
    im.save('comprobacion.jpg',quality=88)
