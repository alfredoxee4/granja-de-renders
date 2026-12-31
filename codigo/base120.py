import cv2,os,sys
from concurrent.futures import ProcessPoolExecutor
E=['1_explota','2_pasta','3_salsa','4_queso','5_guantes','6_pollo']
def f(a):
    e,i=a; im=cv2.imread(f'/root/w/f24/{e}/{i:03d}.png'); os.makedirs(f'/root/w/f120/{e}',exist_ok=True)
    cv2.imwrite(f'/root/w/f120/{e}/{i*5:04d}.jpg',im,[1,98])
    for k in range(1,5):
        q=i*5+(k if k<3 else k-5)
        p=f'/root/w/f120/{e}/{i*5+ (k if k<3 else k-5):04d}.jpg'
        if 0<=q<=595: 
            if os.path.lexists(p): os.remove(p)
            os.symlink(f'{i*5:04d}.jpg',p)
with ProcessPoolExecutor(4) as x: list(x.map(f,[(e,i) for e in E for i in range(120)],chunksize=20))
