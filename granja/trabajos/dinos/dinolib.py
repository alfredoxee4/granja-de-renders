import bpy,numpy as np,json,math,os
from mathutils import Matrix,Vector,Quaternion,Euler
W=os.path.dirname(os.path.abspath(__file__))+'/'
Z={**np.load(W+'mallas.npz'),**np.load(W+'mallasH.npz')};META=json.load(open(W+'tex/meta.json'));T=.62
GAN=(.88,.84,.45)
pz=np.load(W+'poseA.npz');mk=np.load(W+'marco3.npz');B=mk['B'];O=mk['O'];U=float(mk['u'])
FL=np.array([0.,.0905,-1.21])
Gm=.01
def P(p,i=1):
    x0m,y1m=(-2.6,8.2) if i<5 else (-5.4,4.8)
    return np.array([x0m+p[0]*Gm,y1m-p[1]*Gm])
SPEC={
1:dict(nombre='rex',dn=(.905,.424),fw=(.424,-.905),
  huesos=dict(cuerpo=((330,900),(335,1060),.95),cuello=((335,1060),(352,1190),.75),cabeza=((352,1190),(390,1350),.8),cola1=((330,900),(220,800),.75),cola2=((220,800),(100,670),.7),pataA=((400,830),(505,715),.55),pataB=((450,925),(610,942),.6),brazo=((440,1060),(505,1105),.4)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',cola2='cola1',pataA='cuerpo',pataB='cuerpo',brazo='cuerpo'),ojo=(372,1262),rojo=.17),
2:dict(nombre='trice',dn=(0,-1),fw=(1,0),
  huesos=dict(cuerpo=((560,570),(780,540),1.15),cuello=((780,540),(880,505),.7),cabeza=((880,505),(1030,490),.8),cola1=((560,570),(405,500),.7),pataA=((560,690),(560,800),.55),pataB=((715,690),(712,800),.55)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(955,458),rojo=.16),
 # Anclaje del ojo sobre la cara superior del nugget acostado, por encima del texto al despertar.
3:dict(nombre='estego',dn=(.707,-.707),fw=(-.707,-.707),
  huesos=dict(cuerpo=((960,860),(840,960),1.1),cuello=((840,960),(730,1020),.8),cabeza=((730,1020),(570,1120),.8),cola1=((960,860),(1110,815),.6),pataA=((1010,920),(1120,935),.5),pataB=((895,1000),(945,1098),.55),brazo=((790,1050),(790,1135),.5),placa=((940,740),(965,600),.65)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo',brazo='cuello',placa='cuerpo'),ojo=(704,910),rojo=.16),
4:dict(nombre='chico',dn=(0,-1),fw=(-1,0),
  huesos=dict(cuerpo=((650,290),(500,280),.95),cuello=((500,280),(400,230),.65),cabeza=((400,230),(245,185),.75),cola1=((650,290),(815,205),.65),pataA=((665,330),(668,428),.5),pataB=((455,330),(452,428),.5)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(318,178),rojo=.15),
5:dict(nombre='estego2',dn=(.47,-.883),fw=(-.883,-.47),
  huesos=dict(cuerpo=((470,780),(330,830),1.1),cuello=((330,830),(240,900),.8),cabeza=((240,900),(125,965),.85),cola1=((470,780),(650,730),.8),pataA=((450,860),(480,935),.5),pataB=((320,930),(335,1010),.5)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo'),ojo=(188,900),rojo=.165),
6:dict(nombre='trice2',dn=(.438,-.899),fw=(.899,.438),
  huesos=dict(cuerpo=((760,500),(900,430),1.05),cuello=((900,430),(985,370),.8),cabeza=((985,370),(1110,320),.85),cola1=((760,500),(590,650),.8),pataA=((800,570),(812,650),.5),pataB=((950,490),(975,572),.5),cuerno=((930,270),(940,105),.6)),
  padre=dict(cuello='cuerpo',cabeza='cuello',cola1='cuerpo',pataA='cuerpo',pataB='cuerpo',cuerno='cuello'),ojo=(1052,322),rojo=.165)}
def marcos():
    for i,s in SPEC.items():
        dn=np.array(s['dn'],float);dn/=np.linalg.norm(dn);fw=np.array(s['fw'],float);fw/=np.linalg.norm(fw)
        V=Z[f'v{i}'].astype(float);gd=np.percentile(V[:,:2]@dn,99.9)
        fA,fB=P(s['huesos']['pataA'][1],i),P(s['huesos']['pataB'][1],i);c=((fA+fB)/2)@fw
        p0=fw*c+dn*gd                       # punto del suelo entre las patas, en cm del plato
        up=np.r_[-dn,0];f3=np.r_[fw,0];lat=np.cross(up,f3)
        s['R']=np.c_[f3,lat,up];s['p0']=np.r_[p0,0]
marcos()
def img(path,cs='sRGB'):
    im=bpy.data.images.load(path,check_existing=True);im.colorspace_settings.name=cs;return im
def mat_nugget(i,gan=1.0,frio=False,vivo=False):
    m=bpy.data.materials.new(f'nugget{i}');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links
    b=N['Principled BSDF'];n=lambda t,**k:(lambda x:[setattr(x,a,v) for a,v in k.items()] and x or x)(N.new(t))
    at=n('ShaderNodeAttribute',attribute_name='reposo');nr=n('ShaderNodeAttribute',attribute_name='nreposo')
    x0,y1,w,h=META[f'n{i}']
    mp=n('ShaderNodeMapping');mp.inputs['Location'].default_value=(-x0/w,-(y1-h)/h,0);mp.inputs['Scale'].default_value=(1/w,1/h,1)
    L.new(at.outputs['Vector'],mp.inputs['Vector']);t=n('ShaderNodeTexImage',image=img(W+f'tex/n{i}.png'),extension='EXTEND',interpolation='Cubic');L.new(mp.outputs[0],t.inputs[0])
    c=img(W+'tex/costra.png');s=1/6.96
    sp=n('ShaderNodeSeparateXYZ');L.new(at.outputs['Vector'],sp.inputs[0])
    def lado(a,bb,off):
        cb=n('ShaderNodeCombineXYZ');L.new(sp.outputs[a],cb.inputs[0]);L.new(sp.outputs[bb],cb.inputs[1])
        q=n('ShaderNodeMapping');q.inputs['Location'].default_value=(off,off*.7,0);q.inputs['Scale'].default_value=(s,s,s);L.new(cb.outputs[0],q.inputs['Vector'])
        k=n('ShaderNodeTexImage',image=c,interpolation='Cubic');L.new(q.outputs[0],k.inputs[0]);return k
    kx=lado(1,2,.13*i);ky=lado(0,2,.29*i)
    sn=n('ShaderNodeSeparateXYZ');L.new(nr.outputs['Vector'],sn.inputs[0])
    def mr(sock,a,bb,ab=True):
        v=n('ShaderNodeMath',operation='ABSOLUTE');L.new(sock,v.inputs[0]);r=n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');r.inputs['From Min'].default_value=a;r.inputs['From Max'].default_value=bb;L.new(v.outputs[0],r.inputs['Value']);return r.outputs['Result']
    def mix(f,A,Bb):
        x=n('ShaderNodeMix',data_type='RGBA');L.new(f,x.inputs[0]);L.new(A,x.inputs[6]);L.new(Bb,x.inputs[7]);return x.outputs[2]
    side=mix(mr(sn.outputs[0],.4,.9),ky.outputs[0],kx.outputs[0]);col=mix(mr(sn.outputs[2],.18,.5),side,t.outputs[0])
    if vivo:
        # El mismo pan de los cantos reales proyectado en tres direcciones.
        # Las coordenadas se guardan antes de la pose para que la miga no patine.
        kz=lado(0,1,.162*i)
        col=mix(mr(sn.outputs[2],.23,.79),side,kz.outputs[0])
        gan*=1.08
    hs=n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');hs.inputs[0].default_value=1;hs.clamp_result=False;L.new(col,hs.inputs[6]);hs.inputs[7].default_value=(*[c*gan for c in GAN],1);out=hs.outputs[2]
    # relieve: alta frecuencia de la propia foto + ruido
    bw=n('ShaderNodeRGBToBW');L.new(col,bw.inputs[0])
    nz=n('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=5.5;nz.inputs['Detail'].default_value=9;nz.inputs['Roughness'].default_value=.62;L.new(at.outputs['Vector'],nz.inputs['Vector'])
    ad=n('ShaderNodeMath',operation='MULTIPLY_ADD');L.new(bw.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=2.2;L.new(nz.outputs[0],ad.inputs[2])
    bp=n('ShaderNodeBump');bp.inputs['Strength'].default_value=.8;bp.inputs['Distance'].default_value=.10;L.new(ad.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    if frio:
        vz=n('ShaderNodeTexNoise');vz.inputs['Scale'].default_value=1.3;vz.inputs['Detail'].default_value=8;vz.inputs['Roughness'].default_value=.7;L.new(at.outputs['Vector'],vz.inputs['Vector'])
        r=n('ShaderNodeMapRange');r.inputs['From Min'].default_value=.38;r.inputs['From Max'].default_value=.68;r.inputs['To Max'].default_value=.85;L.new(vz.outputs[0],r.inputs['Value'])
        x=n('ShaderNodeMix',data_type='RGBA');x.name='escarcha';L.new(r.outputs[0],x.inputs[0]);L.new(out,x.inputs[6]);x.inputs[7].default_value=(.80,.88,.95,1);out=x.outputs[2]
    L.new(out,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.58;b.inputs['Specular IOR Level'].default_value=.16
    b.inputs['Subsurface Weight'].default_value=.06;b.inputs['Subsurface Radius'].default_value=(.2,.12,.03);b.inputs['Subsurface Scale'].default_value=.6
    return m
def mat(n,c,r=.5,**k):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    for a,v in k.items(): b.inputs[a].default_value=v
    return m
def camara_real(sc,cam,n,pz=pz,B=B,O=O,U=U,parent=None):
    M=pz['M'][n];R=M[:,:3]@B;t=(M[:,:3]@O+M[:,3])*U
    C=-R.T@t;Rb=R.T@np.diag([1,-1,-1]);m=np.eye(4);m[:3,:3]=Rb;m[:3,3]=C;return Matrix(m.tolist())
def lente(cam,sc,K=pz['K'],w=1080,h=1920):
    cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.lens=K[0,0]/h*24;cam.data.clip_start=.05;cam.data.clip_end=5000
def suelo(padre='plato',sc=None):
    e=bpy.data.objects.new(padre,None);sc.collection.objects.link(e);n=Vector((-FL[0],-FL[1],1)).normalized();ex=Vector((1,0,FL[0]));ex=(ex-ex.dot(n)*n).normalized();ey=n.cross(ex)
    e.matrix_world=Matrix.Translation((0,0,FL[2]))@Matrix(((ex.x,ey.x,n.x),(ex.y,ey.y,n.y),(ex.z,ey.z,n.z))).to_4x4();return e
def motor(sc,muestras=32,w=1080,h=1920,res=100):
    r=sc.render;r.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=muestras;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.02;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=8;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.cycles.sample_clamp_indirect=4
    r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=res;r.fps=60;sc.view_settings.view_transform='Standard';r.image_settings.file_format='PNG'
def area(sc,nm,loc,mira,tam,w,col=(1,1,1)):
    l=bpy.data.lights.new(nm,'AREA');l.shape="DISK";l.size=tam;l.energy=w;l.color=col;o=bpy.data.objects.new(nm,l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(mira)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o

# Escultura de los cuatro moldes. Centímetros, hocico a +X, suelo en z=0.
# Cada parte contribuye a un mismo volumen, con transiciones suaves. No hay
# casquetes ni uniones rígidas entre patas, cola y cuerpo.
class Molde:
    def __init__(self, paso=.041):
        self.paso=paso
        self.origen=np.array([-4.6,-1.65,-.35])
        self.dims=tuple(np.ceil((np.array((4.65,1.65,5.45))-self.origen)/paso).astype(int))
        self.campo=np.full(self.dims,3,np.float32)
        self.huesos={}
        self.partes={}
    def hueso(self,n,p,padre='cuerpo'):
        self.huesos[n]=(p,padre)
        self.partes[n]=np.full_like(self.campo,3)
    def pon(self,n,c,r,giro=0,k=.16,p=2,fin=None,esc=1,corta=False):
        c=np.asarray(c,float)
        r=np.asarray(r,float)
        d=np.asarray(fin)-c if fin is not None else np.zeros(3)
        t=np.radians(giro)
        radio=r.max()*max(1,esc)+max(.46,k)
        lo=np.maximum(np.floor((np.minimum(c,c+d)-radio-self.origen)/self.paso).astype(int),0)
        hi=np.minimum(np.ceil((np.maximum(c,c+d)+radio-self.origen)/self.paso).astype(int),self.dims)
        ss=tuple(slice(a,b) for a,b in zip(lo,hi))
        x,y,z=[((np.arange(a,b,dtype='f')*self.paso+o-m).reshape(tuple(-1 if i==j else 1 for j in range(3)))) for i,(a,b,o,m) in enumerate(zip(lo,hi,self.origen,c))]
        if fin is not None:
            u=np.clip((x*d[0]+y*d[1]+z*d[2])/(d@d),0,1).astype('f')
            x,y,z=(x-u*d[0],y-u*d[1],z-u*d[2])
            a=1+(esc-1)*u
        else:a=1.
        if giro:x,z=x*math.cos(t)+z*math.sin(t),z*math.cos(t)-x*math.sin(t)
        x,y,z=x/float(r[0]),y/float(r[1]),z/float(r[2])
        v=np.sqrt(x*x+y*y+z*z) if p==2 else (abs(x)**p+abs(y)**p+abs(z)**p)**(1/p)
        v=(v-a)*float(r.min())
        f=self.campo[ss]
        if corta:
            f[:]=np.maximum(f,-v)+np.maximum(k-abs(f+v),0)**2/(4*k)
        else:
            j=self.partes[n][ss];np.minimum(v,j,out=j)
            f[:]=np.minimum(f,v)-np.maximum(k-abs(f-v),0)**2/(4*k)
    def tramo(self,n,A,B,r,q=1,k=.17):
        self.pon(n,A,(r,)*3 if np.isscalar(r) else r,fin=B,esc=q,k=k)
    def piel(self,i):
        # Un vértice por celda que corta el contorno. Cada arista que entra
        # en la masa o sale de ella enlaza sus cuatro celdas vecinas.
        from scipy.ndimage import map_coordinates
        f=self.campo
        f[:]=np.maximum(f,-self.origen[2]-self.paso*np.arange(self.dims[2],dtype='f'))
        dentro=f<0
        faces=[];co=[]
        E=np.eye(3,dtype=int)
        for j in range(3):
            q=np.stack(np.where(np.diff(dentro,axis=j)),-1)
            A=f[tuple(q.T)];B=f[tuple((q+E[j]).T)]
            t=A/(A-B)
            a,b=E[(j+1)%3],E[(j+2)%3]
            I=q[:,None,:]+np.array([[0,0,0],-a,-a-b,-b])
            I[A>0]=I[A>0,::-1,:]
            faces.append(np.ravel_multi_index(I.transpose(2,0,1),self.dims))
            co.append(q+E[j]*t[:,None])
        ix,F=np.unique(np.concatenate(faces),return_inverse=True)
        F=F.reshape(-1,4);ds=np.bincount(F.ravel())
        V=np.stack([np.bincount(F.ravel(),np.repeat(col,4))/ds for col in np.concatenate(co).T],1)
        def alisa(X):
            return np.stack([np.bincount(F.ravel(),col[np.roll(F,-1,axis=1)].ravel())/ds for col in X.T],1)
        for _ in range(2):V=.57*V+.43*alisa(V)
        wt=np.array([map_coordinates(v,V.T,order=1) for v in self.partes.values()])
        wt=np.exp(-np.maximum(wt-wt.min(0),0)*16)
        wt[wt<.008]=0
        for _ in range(3):wt=.42*wt+.58*alisa(wt.T).T
        wt/=wt.sum(0)
        grad=np.stack([map_coordinates(g,V.T,order=1) for g in np.gradient(f)],1)
        grad/=np.maximum(1e-8,np.linalg.norm(grad,axis=1,keepdims=True))
        V=V*self.paso+self.origen
        rng=np.random.default_rng(i*405)
        gr=0
        for tam,alt in ((.32,.024),(.112,.018),(.053,.013)):
            gr+=map_coordinates(rng.normal(size=(36,36,36)),(V/tam).T,order=2,mode='grid-wrap')*alt
        V+=grad*(np.clip(gr,-.059,.059)*np.clip(V[:,2]*6,0,1))[:,None]
        V[:,2]=np.maximum(0,V[:,2])
        return V,F,wt

def molde(i):
    m=Molde()
    b,o,t=m.hueso,m.pon,m.tramo
    rex=i==1;trice=i in (2,6);estego=i in (3,5);peque=i==4
    b('cuerpo',(0,0,1.67),None)
    if rex:
        o('cuerpo',(-.26,0,1.95),(1.57,.79,1.01),24,.3,2.25)
        o('cuerpo',(.44,0,2.35),(.88,.71,1.04),-26,.33)
        b('cuello',(.48,0,2.53));b('cabeza',(1.19,0,3.60),'cuello')
        t('cuello',(.64,0,2.52),(1.15,0,3.67),(.67,.60,.61),.93,.39)
        o('cabeza',(1.68,0,3.91),(.95,.74,.84),-6,.27,2.45)
        o('cabeza',(2.57,0,4.01),(1.14,.642,.537),-4,.22,3.4)
        o('cabeza',(1.71,0,3.58),(.58,.65,.58),k=.14)
        # Mandíbula en dos planos. La cuña de aire llega hasta la comisura.
        o('cabeza',(2.49,0,3.018),(.994,.504,.211),-17,.105,2.9)
        for x,z,r in ((2.60,3.465,.108),(3.07,3.406,.104),(3.43,3.387,.077)):
            t('cabeza',(x,0,z+.08),(x-.013,0,z-.136),(.13,.36,r),.34,.052)
        for s in (-1,1):o('cabeza',(3.33,.622*s,4.11),(.095,.087,.086),k=.026,corta=True)
        ojo=(1.94,4.135,.237)
        for s in (-1,1):
            n='brazo'+str(s);x=.95-s*.14;z=2.22+s*.10
            b(n,(x-.20,s*.47,z+.13))
            t(n,(x-.18,s*.45,z+.16),(x+.15,s*.70,z-.15),.219,.8,.13)
            t(n,(x+.12,s*.70,z-.15),(x+.64,s*.77,z-.012),.163,.78,.115)
            t(n,(x+.64,s*.77,z),(x+.73,s*.77,z-.18),.13,.58,.074)
        cola=[(-1.08,1.72,.71),(-2.12,1.49,.451),(-3.14,1.68,.268),(-4.06,2.20,.087)]
    elif trice:
        o('cuerpo',(-.30,0,1.85),(1.94,.811,1.144),-2,.26,2.34)
        b('cuello',(.70,0,2.01));b('cabeza',(1.34,0,2.08),'cuello')
        t('cuello',(.77,0,2.10),(1.67,0,2.09),(.71,.642,.72),1,.35)
        # Gola en abanico inclinada hacia atrás, con ondas en el borde.
        o('cabeza',(1.30,0,2.81),(.434,1.05,1.34),24,.23,2.35)
        for a in np.arange(-84,85,28):
            u=math.radians(a);h=math.cos(u)
            o('cabeza',(1.24-.49*h,.90*math.sin(u),2.94+1.034*h),(.29,.31,.34),23,.10)
        o('cabeza',(2.09,0,2.03),(.98,.743,.95),-17,.29,2.32)
        o('cabeza',(2.88,0,1.81),(.756,.576,.51),-15,.22,2.5)
        o('cabeza',(3.39,0,1.58),(.24,.477,.346),10,.15)
        for s in (-1,1):
            t('cabeza',(1.925+s*.09,.421*s,2.59),(2.938+s*.295,.63*s,3.817-s*.29),(.274,.231,.263),.185,.122)
            o('cabeza',(3.317,.46*s,1.904),(.088,.092,.071),k=.025,corta=True)
        t('cabeza',(3.029,0,2.14),(3.47,0,2.889),(.222,.24,.273),.21,.089)
        ojo=(2.37,2.272,.217)
        cola=[(-1.48,1.99,.662),(-2.36,1.80,.442),(-3.12,1.83,.257),(-3.83,2.15,.092)]
    elif estego:
        o('cuerpo',(-.28,0,1.758),(1.96,.8,1.18),-9,.28,2.25)
        o('cuerpo',(-.53,0,2.24),(1.43,.70,.958),-8,.33)
        b('cuello',(.87,0,1.82));b('cabeza',(2.14,0,1.325),'cuello')
        t('cuello',(1.04,0,1.77),(2.43,0,1.20),(.648,.537,.64),.60,.32)
        o('cabeza',(2.63,0,1.25),(.688,.57,.605),-8,.21,2.2)
        o('cabeza',(3.128,0,1.112),(.502,.493,.363),-8,.17,2.59)
        ojo=(2.754,1.364,.198)
        cola=[(-1.57,1.96,.616),(-2.456,1.613,.404),(-3.38,1.74,.239),(-4.063,2.075,.113)]
        b('cola1',(-1.57,0,1.96))
        # Placas de pan, altas en el centro, más pequeñas al llegar a la cola.
        for x,z,w,h,g in [(-2.65,2.08,.29,.59,41),(-2.092,2.49,.42,.85,32),(-1.45,2.884,.55,1.09,22),(-.608,3.061,.58,1.29,6),(.24,2.961,.527,1.13,-10),(.949,2.557,.427,.94,-21),(1.548,2.109,.318,.68,-37),(2.014,1.741,.22,.406,-44)]:
            u=math.radians(g)
            n='cola1' if x<-2 else 'cuello' if x>1.38 else 'cuerpo'
            a=np.array([x,0,z-.16]);d=np.array([-math.sin(u),0,math.cos(u)])*h
            t(n,a,a+.52*d,(w*.655,.18,.23),1.46,.08)
            t(n,a+.50*d,a+1.06*d,(w*.78,.241,.23),.25,.128)
    else:
        o('cuerpo',(-.10,0,1.576),(1.635,.763,1.03),1,.25,2.22)
        b('cuello',(.831,0,1.86));b('arco',(1.502,0,2.535),'cuello')
        b('nuca',(1.637,0,3.399),'arco');b('cabeza',(1.95,0,4.077),'nuca')
        t('cuello',(.73,0,1.805),(1.493,0,2.544),(.63,.588,.632),.785,.334)
        t('arco',(1.493,0,2.544),(1.637,0,3.452),(.5,.468,.514),.813,.186)
        t('nuca',(1.637,0,3.424),(1.97,0,4.052),.405,1.028,.151)
        o('cabeza',(2.315,0,4.238),(.736,.636,.708),-6,.19,2.23)
        o('cabeza',(2.889,0,4.085),(.589,.585,.418),-6,.202,2.26)
        for s in (-1,1):o('cabeza',(3.214,.403*s,4.253),(.074,.077,.067),k=.024,corta=True)
        ojo=(2.415,4.315,.232)
        cola=[(-1.01,1.658,.598),(-1.982,1.24,.43),(-2.82,1.208,.256),(-3.679,1.756,.093)]
    for j,((x,z,r),(xx,zz,rr)) in enumerate(zip(cola,cola[1:])):
        n='cola%d'%(j+1)
        if n not in m.huesos:b(n,(x,0,z),'cola%d'%j if j else 'cuerpo')
        t(n,(x,0,z),(xx,0,zz),r,rr/r,.255 if not j else .108)
    if estego:
        for x,z in [(-3.48,1.811),(-3.853,1.987)]:t('cola3',(x,0,z),(x-.21,0,z+.595),.135,.28,.06)
    for j in range(1 if rex else 2):
        for s in (-1,1):
            n=('pataA','pataB','pataC','pataD')[2*j+int(s>0)]
            if rex:
                x=-.53+.457*s;y=.41*s
                b(n,(x,y,1.71))
                o(n,(x+.049,y,1.438),(.565,.49,.857),23,.23)
                t(n,(x+.179,y,1.29),(x-.19,y,.519),.39,.699,.18)
                o(n,(x+.145,y,.233),(.556,.377,.259),k=.157,p=2.35)
                for l in (-1,1):o(n,(x+.537,y+.143*l,.189),(.285,.174,.179),k=.095)
            else:
                x0=((-1.19,.911) if trice else (-1.161,1.019) if estego else (-.91,.885))[j]
                x=x0+s*(.237 if j==0 else -.216);y=s*.412
                b(n,(x,y,1.226))
                o(n,(x,y,1.263),(.469,.409,.735),-6 if j else 6,.236)
                t(n,(x,y,1.097),(x-.041,y,.234),(.395,.328,.374),.824,.162)
                o(n,(x+.056,y,.207),(.411,.328,.244),k=.144,p=2.59)
    return m,ojo

def malla(sc,nm,V,F,material,coords,M):
    me=bpy.data.meshes.new(nm)
    nv=len(V);nf=len(F);q=F.shape[1]
    me.vertices.add(nv);me.vertices.foreach_set('co',np.float32(V).ravel())
    me.loops.add(nf*q);me.loops.foreach_set('vertex_index',np.int32(F).ravel())
    me.polygons.add(nf);me.polygons.foreach_set('loop_start',np.arange(0,nf*q,q,dtype='i'))
    me.update(calc_edges=True);me.validate()
    vol=np.einsum('ij,ij->i',V[F[:,0]],np.cross(V[F[:,1]],V[F[:,2]])).sum()
    if vol<0:me.flip_normals()
    me.shade_smooth()
    nn=np.empty(nv*3,'f');me.vertices.foreach_get('normal',nn)
    for nombre,datos in [('reposo',coords),('nreposo',nn.reshape(-1,3)@M)]:
        a=me.attributes.new(nombre,'FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',np.float32(datos).ravel())
    ob=bpy.data.objects.new(nm,me);sc.collection.objects.link(ob);me.materials.append(material)
    return ob

def dino(i,sc,nombre=None,frio=False,ojos=True,real=False):
    s=SPEC[i];nm=nombre or s['nombre']
    mo,(ox,oz,r)=molde(i)
    V,F,pesos=mo.piel(i)
    ob=malla(sc,nm+'_pan',V,F,mat_nugget(i,frio=frio,vivo=True),V[:,[0,2,1]],np.eye(3)[:,[0,2,1]])
    ar=bpy.data.armatures.new(nm);ao=bpy.data.objects.new(nm,ar);sc.collection.objects.link(ao)
    bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for h,(p,padre) in mo.huesos.items():
        e=ar.edit_bones.new(h);e.head=p;e.tail=Vector(p)+Vector((.36,0,0));e.align_roll(Vector((0,1,0)))
        if padre:e.parent=ar.edit_bones[padre]
    bpy.ops.object.mode_set(mode='OBJECT')
    for h,a in zip(mo.huesos,pesos):
        g=ob.vertex_groups.new(name=h);w=np.rint(a*100).astype('i')
        for v in np.unique(w):
            if v>0:g.add(np.flatnonzero(w==v).tolist(),int(v)/100,'REPLACE')
    md=ob.modifiers.new('Articulaciones','ARMATURE');md.object=ao;ob.parent=ao
    d=dict(i=i,ob=ob,ar=ao,s=s,ojos=[],reposo=None,ojo_plano=[],centro=np.array([-.25,0,1.78 if i!=4 else 1.55]))
    if real:
        scan=Z[f'v{i}'].astype(float);loc=(scan-s['p0'])@s['R']
        plano=malla(sc,nm+'_original',loc,Z[f'f{i}'],mat_nugget(i),scan,s['R'].T)
        plano.parent=ao;d['reposo']=plano;d['loc']=loc
    if ojos:
        negro=bpy.data.materials.get('Ojo tostado') or mat('Ojo tostado',(.003,.0016,.0011),.115,**{'Specular IOR Level':.48,'Coat Weight':.28,'Coat Roughness':.09})
        for sg in (1,-1):
            cerca=((V[:,0]-ox)**2+(V[:,2]-oz)**2<.103**2)&(V[:,1]*sg>0)
            y=float(np.mean(V[cerca,1]))
            c=Vector((ox,y-sg*r*.225,oz))
            bpy.ops.mesh.primitive_uv_sphere_add(segments=36,ring_count=22,radius=r,location=c)
            o=bpy.context.object;o.name=nm+'_ojo'+str(sg);o.data.shade_smooth();o.data.materials.append(negro)
            o.parent=ao;o.parent_type='BONE';o.parent_bone='cabeza'
            o.matrix_world=Matrix.Translation(c);o['fuera']=float(sg)
            d['ojos'].append((o,sg,o.matrix_basis.copy()))
            if real:
                xy=P(s['ojo'],i);cerca=np.linalg.norm(scan[:,:2]-xy,axis=1)<.14
                z0=(scan[cerca,2]*sg*s['R'][2,1]).max()*sg*s['R'][2,1]
                p=(np.r_[xy,z0]-s['p0'])@s['R'];p[1]-=sg*r*.22
                a=bpy.data.objects.new(nm+'_despertar'+str(sg),o.data)
                sc.collection.objects.link(a);a.parent=ao;a.location=p;d['ojo_plano'].append((a,sg))
    R=Matrix(s['R'].tolist()).to_4x4();pp=s['p0'];d['acostado']=Matrix.Translation((pp[0],pp[1],T))@R
    ao.rotation_mode='QUATERNION';ao.matrix_basis=d['acostado']
    for pb in ao.pose.bones:pb.rotation_mode='XYZ'
    return d

def fijar(o,f,prop,val):
    setattr(o,prop,val)
    if f is not None:o.keyframe_insert(prop,frame=f)

def volumen(a):
    # En el cruce ambos perfiles conservan al menos cuatro quintos
    # del largo. La costra ya envuelve el cuerpo antes de abrir los ojos.
    b=float(np.clip((a-.055)/.805,0,1))
    g=float(np.clip((a-.245)/.696,0,1))
    return .018+.982*(1-(1-b)**2.35), .018+.982*(1-g**2.25)

def despertar(d,a,f):
    # El bulto y el cuerpo brotan uno del otro. En cada extremo la otra
    # malla queda enteramente dentro. En el plato se usan los vértices y la
    # foto del escaneo sin deformar, a escala 1 y en la matriz original.
    if d['reposo'] is None:return
    c=d['centro']
    u,v=volumen(a)
    for ob,s in ((d['ob'],u),(d['reposo'],v)):
        fijar(ob,f,'scale',(s,s,s))
        fijar(ob,f,'location',tuple(c*(1-s)))

def parpado(d,ab,f=None,a=1.,guino=0):
    # Los dos ojos van anclados al mismo hueso que el hocico. El ojo
    # se cierra en una ranura, sin que un párpado vuele al girar la cabeza.
    radio=d.get('radio',1.)
    for o,sg,mb in d['ojos']:
        luz=ab if not guino or sg==guino else 0.
        h=radio*float(np.clip((a-.70)/.23,0,1))
        fijar(o,f,'scale',(h*(.82+.18*luz),h,h*(.082+.918*luz)))
    for o,sg in d['ojo_plano']:
        l=ab*float(np.clip(1-a/.16,0,1)) if d['s']['R'][2,1]*sg>0 else 0
        fijar(o,f,'scale',(.88*min(l*3,1),.84*min(l*3,1),.86*l))
