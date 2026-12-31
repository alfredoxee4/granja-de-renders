import cv2,numpy as np,sys
def tira(mp4,L,out,C=8,w=236,ini=0):
    c=cv2.VideoCapture(mp4); F=[]
    while 1:
        o,f=c.read()
        if not o: break
        F.append(f)
    h=round(w*F[0].shape[0]/F[0].shape[1]); R=[]
    for i in L:
        f=cv2.resize(F[min(i,len(F)-1)],(w,h),interpolation=cv2.INTER_AREA); cv2.putText(f,str(i),(5,18),0,.55,(0,0,0),3); cv2.putText(f,str(i),(5,18),0,.55,(0,255,255),1); R.append(f)
    while len(R)%C: R.append(np.zeros_like(R[0]))
    cv2.imwrite(out,np.vstack([np.hstack(R[j:j+C]) for j in range(0,len(R),C)]),[1,86]); print(len(F))
if __name__=='__main__':
    a=sys.argv; tira(a[1],[int(x) for x in a[3].split(',')],a[2],int(a[4]) if len(a)>4 else 8,int(a[5]) if len(a)>5 else 236)
