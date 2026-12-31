#!/usr/bin/env python3
"""rife_pro.py ENTRADA.mp4 SALIDA.mp4 [cuadros] -> RIFE 4.25 x5 en la tarjeta gráfica de la Mac: de 24 a 120 cuadros/s.
Python: ~/piano-build/venv/bin/python. Lee BT.601 (así vienen las escenas de Flow) y guarda BT.709, H.264 10 bits crf 8."""
import os,pathlib,subprocess,sys,time
R=pathlib.Path.home()/'piano-build/rife425/RIFE_v4.25'; sys.path[:0]=[str(R)]; sys.dont_write_bytecode=True; os.environ['PYTORCH_MPS_HIGH_WATERMARK_RATIO']='0.6'; os.environ['PYTORCH_MPS_LOW_WATERMARK_RATIO']='0.4'
import numpy as np,torch,torch.nn.functional as F
import model.warplayer as wl
D=torch.device('mps'); wl.device=D
from train_log.IFNet_HDv3 import IFNet
n=IFNet(); n.load_state_dict({k.replace('module.',''):v for k,v in torch.load(R/'train_log/flownet.pkl',map_location='cpu').items()},False); n=n.eval().to(D).float()
ent,sal=sys.argv[1:3]; tope=int(sys.argv[3]) if len(sys.argv)>3 else 10**9; W,H=1080,1920; ph,pw=(-H)%128,(-W)%128; tmp=sal.replace('.mp4','.tmp.mp4')
a=subprocess.Popen(['ffmpeg','-v','error','-i',ent,'-an','-vf','scale=in_color_matrix=bt601:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
b=subprocess.Popen(['nice','-n','5','ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','120','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p10le,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv','-c:v','libx264','-preset','medium','-crf','8','-g','30','-threads','4','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
def lee():
    x=a.stdout.read(W*H*3); return np.frombuffer(x,np.uint8).reshape(H,W,3) if len(x)==W*H*3 else None
ten=lambda x:F.pad(torch.from_numpy(x.copy()).to(D).permute(2,0,1)[None].float()/255,(0,pw,0,ph),mode='replicate')
esc=[16,8,4,2,1]; t0=time.time(); p=lee(); P=ten(p); b.stdin.write(p.tobytes()); k=1
with torch.no_grad():
    while k<tope and (q:=lee()) is not None:
        Q=ten(q)
        for j in range(1,5):
            r=n(torch.cat((P,Q),1),j/5,esc)[2][-1]; b.stdin.write((r[0,:,:H,:W].clamp(0,1)*255).round().byte().permute(1,2,0).contiguous().cpu().numpy().tobytes())
        b.stdin.write(q.tobytes()); P=Q; k+=1
b.stdin.close(); a.stdout.close(); assert b.wait()==0; os.replace(tmp,sal); print(f'{sal}: {k} cuadros -> {(k-1)*5+1}, {time.time()-t0:.0f} s, memoria de la gráfica {torch.mps.driver_allocated_memory()/1e9:.1f} GB',flush=True)
