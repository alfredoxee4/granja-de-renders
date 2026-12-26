# lluvia.py : billetes de juguete que caen, revientan desde una nube, se posan en el piso o quedan en el arbol. verts(t) = vertices en el segundo t
import numpy as np
from camara import piso, proy, R, ALT, C, F
L,A=.166,.0724                                                     # tamano del billete (m)
NU,NV=12,5; u,v=np.meshgrid(np.linspace(-.5,.5,NU+1),np.linspace(-.5,.5,NV+1)); U,V=u.ravel(),v.ravel(); NP=U.size
caras=np.array([[j*(NU+1)+i,j*(NU+1)+i+1,(j+1)*(NU+1)+i+1,(j+1)*(NU+1)+i] for j in range(NV) for i in range(NU)])
def dentro(p,poli):
    x,y=p[:,0],p[:,1]; r=np.zeros(len(p),bool); n=len(poli)
    for i in range(n):
        (x1,y1),(x2,y2)=poli[i],poli[(i+1)%n]; r^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1+1e-9)+x1)
    return r
PISO=[(395,1300),(640,1235),(880,1232),(1085,1240),(1085,1930),(-10,1930),(-10,1490),(300,1455),(335,1340)]
PISO_FIN=[(-10,1500),(300,1460),(335,1360),(560,1345),(800,1345),(830,1240),(1085,1245),(1085,1930),(-10,1930)]
FONDO=[(985,1005),(1085,1000),(1085,1080),(1000,1085)]
def suave(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def rot(ax,ang):
    c,s=np.cos(ang),np.sin(ang); o,z=np.ones_like(c),np.zeros_like(c)
    M={'x':[[o,z,z],[z,c,-s],[z,s,c]],'y':[[c,z,s],[z,o,z],[-s,z,c]],'z':[[c,-s,z],[s,c,z],[z,z,o]]}[ax]; return np.stack([np.stack(r,-1) for r in M],-2)
def puntos_piso(r,n,region,sep=.045):
    x0,y0=np.min(region,0); x1,y1=np.max(region,0); q=np.stack([r.uniform(x0,x1,n*60),r.uniform(y0,y1,n*60)],1); q=q[dentro(q,region)]
    k=(q[:,1]-512)**-3; q=q[r.random(len(q))<k/k.max()]; w=piso(q)[:,:2]; sel=[0]
    for i in range(1,len(w)):
        if len(sel)>=n: break
        if np.min(np.hypot(*(w[sel]-w[i]).T))>sep: sel.append(i)
    return w[sel]
class Billetes:
    """p0,v0 (n,3): salida; ts: segundo en que sale; vt: caida estable; der: deriva (n,2). apoyo: None = piso (z=0) o (pos,normal,giro) ya resueltos"""
    def __init__(s,r,p0,v0,ts,vt,tau,der,tl=None,apoyo=None):
        n=len(p0); s.n=n; s.p0,s.v0,s.ts,s.vt,s.tau=p0,v0,ts,vt,tau; s.vf=np.concatenate([der,-vt[:,None]],1)
        if tl is None:
            z=np.linspace(0,6,2401); P=np.stack([s.lib(np.full(n,d))[:,2] for d in z]); tl=np.array([z[np.argmax(P[:,i]<=0)] if (P[:,i]<=0).any() else 9 for i in range(n)])
        s.dur=tl; s.tl=ts+tl; s.fin=s.lib(tl); s.apoyo=apoyo
        s.yaw=r.uniform(0,2*np.pi,n); s.dyaw=r.normal(0,1.5,n); s.tip=r.random(n)<.5; s.w=np.where(s.tip,r.uniform(8,15,n),r.uniform(5.5,8.5,n))*r.choice([-1,1],n); s.f=r.uniform(0,2*np.pi,n); s.amp=r.uniform(.7,1.2,n); s.cab=r.normal(0,.32,n)
        s.lat=r.uniform(.04,.11,n); s.dl=r.uniform(0,2*np.pi,n); s.k0=r.normal(0,2.4,n); s.k1=r.uniform(1.5,5.0,n); s.tw=r.normal(0,.5,n); s.kr=r.normal(.8,1.3,n); s.fk=r.uniform(6,12,n)
        s.res=r.uniform(.03,.13,n)*(apoyo is None); s.capa=np.argsort(np.argsort(s.tl))*2.0e-4; s.cara=r.random(n)<.78; s.vivo=np.ones(n,bool)
    def lib(s,q): e=(s.tau*(1-np.exp(-q/s.tau)))[:,None]; return s.p0+s.vf*q[:,None]+(s.v0-s.vf)*e
    def centro(s,t):
        q=np.clip(t-s.ts,0,s.dur); c=s.lib(q); falta=np.maximum(s.tl-t,0); ec=suave(falta/.35)*suave((t-s.ts)/.3); lt=s.lat*np.sin(s.w*.5*(t-s.tl)+s.f)*ec
        c[:,0]+=np.cos(s.dl)*lt; c[:,1]+=np.sin(s.dl)*lt; d=s.vf[:,:2]/(np.hypot(*s.vf[:,:2].T)[:,None]+1e-6); c[:,:2]+=d*(s.res*(1-np.exp(-np.maximum(t-s.tl,0)/.10)))[:,None]; return c,falta
    def evitar(s,cajas,t0,t1,mx=42,my=36):
        for t in np.arange(t0,t1,1/30):
            c,_=s.centro(t); p,d=proy(c); aire=(t<s.tl+.02)&(t>=s.ts)
            for (x0,y0,x1,y1,pm) in cajas: s.vivo&=~(aire&(d<pm)&(p[:,0]>x0-mx)&(p[:,0]<x1+mx)&(p[:,1]>y0-my)&(p[:,1]<y1+my))
        return s
    def verts(s,t):
        n=s.n; c,falta=s.centro(t); aire=suave(falta/.20); k=(s.k0+s.k1*np.sin(s.fk*t+s.f))*aire+s.kr*(1-aire); tw=s.tw*np.sin(s.fk*.7*t+s.f*2)*2*aire
        X=np.broadcast_to(U[None]*L,(n,NP)); k_=np.where(abs(k)<1e-3,1e-3,k)[:,None]; lx=np.sin(X*k_)/k_; lz=(1-np.cos(X*k_))/k_+tw[:,None]*(U*V)[None]*A*2; lz=lz-lz.mean(1,keepdims=True); P=np.stack([lx,np.broadcast_to(V[None]*A,(n,NP)),lz],-1)
        a=suave(falta/.26); gi=np.where(s.tip,-s.w*falta,s.amp*np.sin(s.w*(t-s.tl))*a)+np.where(s.cara,0,np.pi)
        M=rot('z',s.yaw-s.dyaw*falta)@rot('y',s.cab*a)@rot('x',gi)
        if s.apoyo is not None: M=np.einsum('nij,njk->nik',np.where(aire[:,None,None]>0,(1-aire)[:,None,None]*s.apoyo+aire[:,None,None]*np.eye(3),s.apoyo),M)
        W=np.einsum('nij,nkj->nki',M,P)+c[:,None,:]
        if s.apoyo is None: b=W[...,2].min(1); W[...,2]+=np.where(c[:,2]<.09,np.maximum(.0012+s.capa-b,0),0)[:,None]
        W[(t<s.ts)|~s.vivo]=[0,-50,-50]; return W
def rafaga(r,fuerte,n1,hasta,tasa): return np.concatenate([fuerte*r.beta(1.5,2.3,n1),r.uniform(fuerte*.5,hasta,int((hasta-fuerte*.5)*tasa))])
def del_techo(r,ts,region,vel=(3.0,5.2)):
    w=puntos_piso(r,len(ts),region); n=len(w); ts=r.permutation(ts)[:n]; vt=r.uniform(1.05,1.75,n); tau=r.uniform(.22,.42,n); v0=r.uniform(*vel,n); h=2.05+.13*w[:,1]+r.uniform(0,.12,n)
    z=np.linspace(0,5,2001); K=np.stack([vt*d+(v0-vt)*tau*(1-np.exp(-d/tau)) for d in z]); dur=np.array([np.interp(h[i],K[:,i],z) for i in range(n)])
    an=r.uniform(0,2*np.pi,n); de=np.stack([np.cos(an),np.sin(an)],1)*r.uniform(.05,.32,n)[:,None]; av=de*(dur-tau*(1-np.exp(-dur/tau)))[:,None]
    p0=np.concatenate([w-av,h[:,None]],1); v=np.zeros((n,3)); v[:,2]=-v0; return Billetes(r,p0,v,ts,vt,tau,de)
def rayo_px(px,prof):                                              # punto 3D sobre el rayo de un pixel, a una profundidad Y del cuarto
    d=np.concatenate([np.asarray(px,float)-C,np.full((len(px),1),F)],1)@R; return np.array([0,0,ALT])+d*(prof/d[:,1])[:,None]
def en_arbol(r,ts,yar=5.35):
    n=len(ts); y=r.uniform(235,770,n)**1.0; y=235+(770-235)*np.sqrt(r.random(n)); hw=(y-165)*.33; dx=r.uniform(-.82,.82,n)*hw; m=hw*yar/F; prof=yar-np.sqrt(np.maximum(m**2-(dx*yar/F)**2,0))*.92; q=rayo_px(np.stack([438+dx,y],1),prof)
    vt=r.uniform(1.1,1.7,n); tau=r.uniform(.22,.4,n); v0=r.uniform(3,5,n); h=2.75-q[:,2]; z=np.linspace(0,4,1601); K=np.stack([vt*d+(v0-vt)*tau*(1-np.exp(-d/tau)) for d in z]); dur=np.array([np.interp(max(h[i],.05),K[:,i],z) for i in range(n)])
    p0=q.copy(); p0[:,2]=2.75; v=np.zeros((n,3)); v[:,2]=-v0; az=np.arctan2(-(1.0),0)+dx/hw*1.1; nor=rot('z',az+np.pi/2)@rot('x',r.uniform(.55,1.05,n)); b=Billetes(r,p0,v,ts,vt,tau,np.zeros((n,2)),tl=dur,apoyo=nor); b.kr=r.normal(-3.0,2.0,n); return b
def estallido(r,n,px,prof,t0,region,vel=(2.2,5.2),arriba=.35,dt=.10):
    o=rayo_px([px],prof)[0]; m=n*30; an=r.uniform(0,2*np.pi,m); el=np.arcsin(r.uniform(-.25,1,m)); d=np.stack([np.cos(el)*np.cos(an),np.cos(el)*np.sin(an)*.9-.12,np.sin(el)+arriba],1); v=d*r.uniform(*vel,m)[:,None]; tau=r.uniform(.24,.42,m); vt=r.uniform(1.0,1.6,m)
    p0=o+r.normal(0,1,(m,3))*[.12,.07,.04]; de=v[:,:2]*.10; b=Billetes(r,p0,v,t0+r.uniform(0,dt,m),vt,tau,de); p,_=proy(np.concatenate([b.fin[:,:2],np.zeros((m,1))],1)); k=np.where(dentro(p,region))[0][:n]; return Billetes(r,p0[k],v[k],b.ts[k],vt[k],tau[k],de[k])
def cerca(r,ts,lado):                                              # billetes que pasan pegados al lente
    n=len(ts); prof=r.uniform(.75,1.35,n); x=np.where(np.asarray(lado)<0,r.uniform(-60,230,n),r.uniform(850,1140,n)); p0=rayo_px(np.stack([x,np.full(n,-160.)],1),prof); vt=r.uniform(1.3,1.9,n); v=np.zeros((n,3)); v[:,2]=-r.uniform(2.4,3.4,n); return Billetes(r,p0,v,np.asarray(ts,float),vt,r.uniform(.3,.5,n),r.normal(0,.12,(n,2)))
