# letras.py : tarjeta del título (mismo diseño aprobado del go-kart) y subtítulos pequeños ES + EN, en PNG de 1080x1920 con transparencia
import os,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/root/w/fuentes/'; CREMA=(255,252,247,250); NEGRO=(28,23,20); FUEGO=(242,90,0)
S=3
def fu(t,b=True): return ImageFont.truetype(F+('Geist-Bold.ttf' if b else 'Geist-SemiBold.ttf'),round(t))
def ancho(s,f,ls): return sum(f.getlength(c) for c in s)+ls*(len(s)-1) if ls else f.getlength(s)
def pinta(d,x,y,s,f,ls,col):
    for i,c in enumerate(s):
        d.text((x,y),c,font=f,fill=col,anchor='ls'); x+=f.getlength(s[i:i+2])-f.getlength(s[i+1:i+2])+ls if i+1<len(s) else f.getlength(c)
    return x
def med(s,f,ls): return f.getlength(s)+ls*(len(s)-1)
def titulo(r1,r2,en,emo,cy=382,W=640):
    """r1, r2: listas de (texto, clave?)"""
    im=Image.new('RGBA',(1080*S//1,1920*S//4),(0,0,0,0)); d=ImageDraw.Draw(im); oy=0
    def tam(r):
        s=''.join(a for a,_ in r); f=fu(100); return 100*W/(med(s,f,-2))
    t1,t2=tam(r1),tam(r2); te=25
    f1,f2,fe=fu(t1*S),fu(t2*S),fu(te*S,False)
    h1,h2=t1*1.10,t2*1.14; H=15+h1+h2+te*1.35+17; X=540-W/2-37; Y=(cy-H/2); w=W+74
    top=Y-200
    sh=Image.new('L',im.size,0); ds=ImageDraw.Draw(sh); box=[X*S,(Y-top)*S,(X+w)*S,(Y-top+H)*S]
    ds.rounded_rectangle([box[0],box[1]+12*S,box[2],box[3]+12*S],32*S,fill=66); sh=sh.filter(ImageFilter.GaussianBlur(17*S))
    im.paste((20,12,6,255),(0,0),sh); d=ImageDraw.Draw(im)
    d.rounded_rectangle(box,32*S,fill=CREMA)
    def ren(r,f,t,yb):
        s=''.join(a for a,_ in r); x=540*S-med(s,f,-.02*t*S)/2
        for a,k in r: 
            x0=x; x=pinta(d,x,yb,a,f,-.02*t*S,FUEGO if k else NEGRO)+(-.02*t*S)
    b1=(Y-top+15+h1*.80)*S; ren(r1,f1,t1,b1); b2=(Y-top+15+h1+h2*.80)*S; ren(r2,f2,t2,b2)
    d.text((540*S,(Y-top+15+h1+h2+te*.95)*S),en,font=fe,fill=(28,23,20,165),anchor='ms')
    o=Image.new('RGBA',(1080,1920),(0,0,0,0)); q=im.resize((1080,im.size[1]//S),Image.LANCZOS)
    e=Image.open(emo).convert('RGBA'); e=e.crop(e.getbbox()); k=92/max(e.size); e=e.resize((round(e.width*k),round(e.height*k)),Image.LANCZOS).rotate(-10,expand=True,resample=Image.BICUBIC)
    o.alpha_composite(q,(0,round(top)) if top>=0 else (0,0))
    o.alpha_composite(e,(round(X+w-e.width*.66),round(Y-e.height*.52))); return o,(X,Y,X+w,Y+H)
def sub(es,en,yb=1196,t=41,te=25):
    """blanco con sombra suave, sin recuadro: pequeño y centrado"""
    o=Image.new('RGBA',(1080*2,400),(0,0,0,0)); d=ImageDraw.Draw(o); f=fu(t*2); fe=fu(te*2,False)
    L=Image.new('L',o.size,0); dl=ImageDraw.Draw(L)
    for q in (dl,): 
        q.text((1080,130),es,font=f,fill=255,anchor='ms',stroke_width=3); q.text((1080,130+36*2),en,font=fe,fill=235,anchor='ms',stroke_width=2)
    s1=L.filter(ImageFilter.GaussianBlur(4)).point(lambda v:min(255,int(v*1.15))); s2=L.filter(ImageFilter.GaussianBlur(16)).point(lambda v:min(255,int(v*.9)))
    o.paste((18,11,6,170),(0,4),s2); u=Image.new('RGBA',o.size,(0,0,0,0)); u.paste((18,11,6,215),(0,2),s1); o=Image.alpha_composite(o,u); d=ImageDraw.Draw(o)
    d.text((1080,130),es,font=f,fill=(255,253,249,255),anchor='ms'); d.text((1080,130+36*2),en,font=fe,fill=(255,253,249,225),anchor='ms')
    q=o.resize((1080,200),Image.LANCZOS); r=Image.new('RGBA',(1080,1920),(0,0,0,0)); r.alpha_composite(q,(0,yb-65)); return r,f.getlength(es)/2,fe.getlength(en)/2
if __name__=='__main__':
    a=sorted(p for p in os.listdir('/root/w/A') if p.endswith('jpg') or p.endswith('png'))
    print(a[:2])
