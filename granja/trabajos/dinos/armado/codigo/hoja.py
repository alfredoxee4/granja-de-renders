import sys,subprocess,numpy as np,cv2; sys.path.insert(0,'/root/w/mont'); from plan import T
def cuadros(clip,ns,w=162,h=288):
    ns=sorted(ns); a=ns[0]; 
    p=subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,a/59.94-.004)),'-i',T[clip],'-t',str((ns[-1]-a)/59.94+.05),'-vf',"select='"+'+'.join(f'eq(n,{n-a})' for n in ns)+f"',scale={w}:{h}",'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return list(np.frombuffer(p,np.uint8).reshape(-1,h,w,3))
def hoja(L,out,C=9,**k):
    R=[]
    for c,a,b,n in L:
        N=[round(a*60+(b-a)*60*i/max(1,n-1)) for i in range(n)]
        for q,im in zip(N,cuadros(c,N,**k)): im=im.copy(); cv2.putText(im,f'{c[1:]} {q/60:.2f}',(4,16),0,.45,(0,0,0),3); cv2.putText(im,f'{c[1:]} {q/60:.2f}',(4,16),0,.45,(0,255,255),1); R.append(im)
    while len(R)%C: R.append(np.zeros_like(R[0]))
    cv2.imwrite(out,np.vstack([np.hstack(R[i:i+C]) for i in range(0,len(R),C)]),[1,82]); print(len(R))
if __name__=='__main__': hoja([('i9047',24,32,9),('i0349',15.5,19,4),('i0211',2.5,6,5),('i0211',15,18.5,5),('i0214',0.5,6,4),('i0215',7,11,5),('i0216',33.4,36.5,5),('i0242',.5,17,8)],'h1.jpg')
