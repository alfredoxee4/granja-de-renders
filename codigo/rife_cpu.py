import sys,json,os,time; hilos=int(sys.argv[3]) if len(sys.argv)>3 else 2; os.environ['OMP_NUM_THREADS']=str(hilos)
R='/root/w/rife/RIFE_v4.25'; sys.path[:0]=[R]
import numpy as np,torch,torch.nn.functional as F,cv2
torch.set_num_threads(hilos)
import model.warplayer as wl; wl.device=torch.device('cpu')
from train_log.IFNet_HDv3 import IFNet
n=IFNet(); n.load_state_dict({k.replace('module.',''):v for k,v in torch.load(R+'/train_log/flownet.pkl',map_location='cpu').items()},False); n=n.eval().float()
E={1:'1_explota',2:'2_pasta',3:'3_salsa',4:'4_queso',5:'5_guantes',6:'6_pollo',7:'7_serio',8:'8_fin'}
L=[tuple(x) for x in json.load(open(sys.argv[4] if len(sys.argv)>4 else '/root/w/faltan.json'))]; k,N=int(sys.argv[1]),int(sys.argv[2]); L=L[k*len(L)//N:(k+1)*len(L)//N]
H,W=1920,1080; ph,pw=(-H)%128,(-W)%128; mem={}
def ten(e,i):
    if (e,i) not in mem:
        if len(mem)>3: mem.clear()
        x=cv2.imread(f'/root/w/f24/{E[e]}/{i:03d}.png')[:,:,::-1].copy(); mem[e,i]=F.pad(torch.from_numpy(x).permute(2,0,1)[None].float()/255,(0,pw,0,ph),mode='replicate')
    return mem[e,i]
t0=time.time(); hechos=0
with torch.inference_mode():
    for e,q in L:
        K=2 if e in (7,8) else 5; p=f'/root/w/f120/{E[e]}/{q:04d}.jpg'
        if os.path.exists(p) and not os.path.islink(p): continue
        i,j=divmod(q,K); r=n(torch.cat((ten(e,i),ten(e,i+1)),1),j/K,[16,8,4,2,1])[2][-1]
        im=(r[0,:,:H,:W].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()[:,:,::-1]
        if os.path.islink(p): os.remove(p)
        cv2.imwrite(p+'.t.jpg',im,[1,98]); os.replace(p+'.t.jpg',p); hechos+=1
        if hechos in(3,20) or hechos%50==0: print(k,hechos,len(L),round((time.time()-t0)/hechos,2),'s c/u',flush=True)
