import numpy as np,cv2,os
_W=os.path.dirname(os.path.abspath(__file__))+'/'
z=np.load(_W+'poseA.npz');M=z['M'];K=z['K'];D=z['D'];m=np.load(_W+'marco3.npz');B=m['B'];O=m['O'];u=float(m['u'])
co=np.array([0.0,0.0905,-1.21])
floor=lambda x,y:co[0]*x+co[1]*y+co[2]
def proj(q,n):
    W=O+(np.asarray(q,float).reshape(-1,3)/u)@B.T
    p,_=cv2.projectPoints(W,cv2.Rodrigues(M[n][:,:3])[0],M[n][:,3],K,D);return p.reshape(-1,2)
def plano(n,h,x0,x1,y0,y1,G,interp=cv2.INTER_CUBIC):
    xs=np.arange(x0,x1,G);ys=np.arange(y1,y0,-G);gx,gy=np.meshgrid(xs,ys)
    p=proj(np.c_[gx.ravel(),gy.ravel(),(floor(gx,gy)+h).ravel()],n).astype(np.float32).reshape(gx.shape+(2,))
    return cv2.remap(cv2.imread(f_W+'A/{n:05d}.jpg'),p[...,0]-.5,p[...,1]-.5,interp,borderValue=(0,0,0))
