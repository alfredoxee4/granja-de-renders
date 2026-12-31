import cv2,numpy as np
I=[cv2.imread(f'/root/w/mont/b{i}.png') for i in range(4)]
def pol(i): # zona de la bolsa de dinosaurios en cada cuadro (en px de 400 de ancho)
    P={0:[(60,330),(120,470),(330,480),(345,600),(260,711),(0,711),(0,420)],1:[(180,350),(210,440),(250,515),(400,520),(400,711),(120,711),(0,600),(0,480)],2:[(245,345),(265,440),(310,535),(400,540),(400,711),(170,711),(10,560),(15,535)],3:[(235,365),(255,440),(400,545),(400,711),(190,711),(5,600),(8,590)]}[i]
    m=np.zeros((1920,1080),np.uint8); cv2.fillPoly(m,[np.int32(np.array(P)*2.7)],255); return m
S=cv2.SIFT_create(9000); K=[S.detectAndCompute(im,pol(i)) for i,im in enumerate(I)]
def H(a,b):
    m=cv2.BFMatcher().knnMatch(K[a][1],K[b][1],k=2); g=[x for x,y in m if x.distance<.72*y.distance]
    A=np.float32([K[a][0][x.queryIdx].pt for x in g]); B=np.float32([K[b][0][x.trainIdx].pt for x in g]); h,q=cv2.findHomography(A,B,cv2.RANSAC,6); print(a,b,len(g),int(q.sum())); return h
T=np.float64([[1,0,300],[0,1,300],[0,0,1]]); W=(1900,2900)
out=np.zeros((W[1],W[0],3),'f'); w=np.zeros((W[1],W[0],1),'f')
for i,pr in ((2,1.),(1,.05),(0,.002)):
    h=T@(np.eye(3) if i==2 else H(i,2)); m=cv2.erode(pol(i),np.ones((15,15))); m=cv2.GaussianBlur(m.astype('f')/255,(0,0),9)[...,None]*pr
    out+=cv2.warpPerspective(I[i].astype('f')*m,h,W); w+=cv2.warpPerspective(m,h,W)[...,None] if m.ndim==2 else cv2.warpPerspective(m,h,W).reshape(W[1],W[0],1)
im=(out/np.maximum(w,1e-5)).clip(0,255).astype(np.uint8); im[w[...,0]<1e-4]=0; cv2.imwrite('/root/w/mont/bolsa_c.png',im)
v=cv2.resize(im,None,fx=.35,fy=.35,interpolation=cv2.INTER_AREA)
for k in range(0,v.shape[1],100): cv2.putText(v,str(round(k/.35)),(k,12),0,.4,(255,255,255),1)
for k in range(0,v.shape[0],100): cv2.putText(v,str(round(k/.35)),(0,k+12),0,.4,(255,255,255),1)
cv2.imwrite('/root/w/mont/v.jpg',v,[1,88]); print(v.shape)
