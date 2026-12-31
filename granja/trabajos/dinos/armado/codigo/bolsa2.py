import cv2,numpy as np
from scipy.interpolate import RBFInterpolator as R
P=[((127,622),(0,0)),((230,527),(.5,0)),((335,431),(1,0)),((157,641),(0,.105)),((255,560),(.5,.115)),((352,478),(1,.115)),((240,730),(0,.47)),((330,816),(0,.80)),((283,742),(.1,.5)),((352,635),(.56,.5)),((365,820),(.1,.76)),((415,705),(.56,.76)),((372,560),(.93,.30)),((410,612),(.93,.45)),((475,632),(.93,.62)),((470,822),(.42,.97)),((530,700),(.80,.85)),((608,632),(1,.98)),((520,862),(.33,1.08))]
W,H=1100,1400; a=np.array([p for p,_ in P])/.35; b=np.array([q for _,q in P],float)*[W,W]
f=R(b,a,kernel='thin_plate_spline',smoothing=20)
u,v=np.meshgrid(np.arange(0,W,4),np.arange(0,H,4)); m=f(np.c_[u.ravel(),v.ravel()]).reshape(*u.shape,2).astype('f'); m=cv2.resize(m,(W,H))
o=cv2.remap(cv2.imread('/root/w/mont/bolsa_c.png'),m,None,cv2.INTER_CUBIC,borderValue=(235,235,235)); cv2.imwrite('/root/w/mont/bolsa_plana.png',o[:1050]); cv2.imwrite('/root/w/mont/v.jpg',cv2.resize(o,(440,560),interpolation=cv2.INTER_AREA),[1,88])
