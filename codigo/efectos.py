"""Foley seco para Reel 1. Todas las posiciones se resuelven a la muestra más próxima."""
from base import *
from fuentes import cargar
rng=np.random.default_rng(62711)
def time(d): return np.arange(n(d))/F
def seno(hz):
    return np.sin(2*np.pi/F*np.cumsum(hz))
def ruido(d,lo,hi): return norm(filt(rng.normal(size=n(d)),[lo,hi]))
def capas(d,*args):
    x=np.zeros(n(d))
    for s,gan,y in args: paste(x,norm(y)*gan,s)
    return fade(x,.00015,min(.012,d/6))
def aire(d,lo,hi,u=.6):
    t=time(d)/d
    amp=np.minimum(t/u,(1-t)/(1-u))**1.65
    return (ruido(d,lo,hi)*amp+.46*ruido(d,lo*1.6,hi*2.6)*amp**1.4)
def golpe(f=152,d=.20,duro=1):
    t=time(d)
    y=.95*seno(f*(1+.56*np.exp(-t*260)))*np.exp(-t*39)
    y+=.61*ruido(d,f*.77,f*3.2)*np.exp(-t*39)
    y+=duro*(.44*np.sin(2*np.pi*3.28*f*t)*np.exp(-t*69)+1.6*ruido(d,840,4800)*np.exp(-t*221))
    return y
def metal(d,root,q=1):
    t=time(d)
    return sum(a*np.sin(2*np.pi*f*root*t+p)*np.exp(-t*l/q) for f,a,l,p in
      [(1,.72,24,.1),(1.48,.36,14,.4),(2.71,.48,25,.25),(3.9,.29,38,.02),(4.02,.33,32,.3),(5.66,.17,40,0),(7.6,.12,57,.05)])
def burbuja(f=420,d=.075):
    # Una gota de salsa espesa se amortigua mucho antes que una de agua.
    t=time(d)
    z=seno(f*(1+.22*(1-np.exp(-t*114))))*np.exp(-t*143)
    a=ruido(d,f*.74,f*2.20)*np.exp(-t*86)
    b=ruido(d,880,4340)*np.exp(-t*161)
    return (.45*z+1.75*a+.92*b)*np.minimum(1,t/.00085)
def migas(d,num,lo=1300,hi=8400):
    y=np.zeros(n(d))
    base=ruido(d+.04,lo,hi)
    for i in range(num):
        a=int(rng.uniform(0,n(d)))
        k=int(rng.uniform(90,700))
        z=base[a:a+k]*np.exp(-np.arange(k)*rng.uniform(.005,.03))*rng.uniform(.1,1)**2
        paste(y,z,a/F)
    return fade(y,.002,.009)
def rebanada(k,a,b,vel=1,rev=False):
    x=fuentes[k][n(a):n(b)]
    if rev: x=x[::-1]
    x=np.interp(np.arange(0,len(x)-1,vel),np.arange(len(x)),x)
    return fade(filt(x,[88,12600]),.0015,.012)
def cocina():
    # Sólo el aire real de Video_267440. Encadenar trozos de tomas tranquilas
    # con fundidos de potencia constante. No copiar gritos, golpes ni risas.
    x=filt(fuentes[0],[116,2450])
    partes=[(.467,.854),(1.82,2.264),(6.57,7.22),(9.927,10.319)]
    y=np.zeros(n(3.9))
    pos=0
    for j in [0,2,1,3,2,0,1,2,3,1,0,3,2,0,1]:
        a,b=partes[j]
        z=x[n(a+rng.uniform(0,.052)):n(b-rng.uniform(0,.05))].copy()
        if pos>1.4 and j in (0,1,2): z=z[::-1]
        z=z/max(1e-8,rms(z))
        k=n(.115)
        w=np.sin(np.linspace(0,np.pi/2,k))
        z[:k]*=w
        z[-k:]*=w[::-1]
        paste(y,z,pos)
        pos+=(len(z)-k)/F
        if pos>3.9: break
    return fade(y,.05,.23)
def micro():
    # Piezoeléctrico a frecuencia fija, armónicos contenidos y resonancia corta de la carcasa.
    t=time(.28)
    w=2*np.pi*2048*t+.027*np.sin(2*np.pi*60*t)
    x=np.sin(w)+.115*np.sin(2*w+.14)+.092*np.sin(3*w-.21)+.02*np.sin(5*w)
    x*=1+.024*np.sin(2*np.pi*119*t)+.12*np.exp(-t*235)
    y=fade(x,.001,.006)+.08*ruido(.28,1200,3600)*np.exp(-t*250)
    y+=.07*np.sin(2*np.pi*1911*t)*np.exp(-t*113)
    return fade(y,.00025,.002)
def cinta(origen):
    d=1.25
    t=time(d)
    v=t/d
    rpm=9+44*(1-np.exp(-2.1*v))
    motor=seno(161+477*(1-np.exp(-3.1*v))+8*seno(rpm))
    rueda=seno(488+1640*v**1.26+45*seno(rpm*1.26))
    r=origen[::-1]
    p=np.cumsum(1.5+8.4*v**1.65)
    s=np.interp(p/p[-1]*(len(r)-1),np.arange(len(r)),r)
    s=norm(filt(s,[370,7800]))
    roces=ruido(d,460,5250)*(.48+.25*seno(rpm))
    cabeza=ruido(d,1000,3500)*np.maximum(0,seno(.76*rpm))**5
    x=np.tanh(3*s)+.109*motor+.048*rueda+.71*roces+.32*cabeza
    return capas(d,(0,.52,golpe(317,.064)),(0,1,fade(x,.022,.073)),
        (1.19,.28,metal(.06,581,.28)),(1.201,.86,golpe(310,.049)))
def brillo():
    t=time(.48)
    x=np.zeros(len(t))
    for f,s,g in [(1321,0,.72),(1968,.021,.42),(2631,.05,.23),(3917,.06,.12)]:
        a=np.maximum(0,t-s)
        x+=g*np.sin(2*np.pi*f*a)*(1-np.exp(-a*106))*np.exp(-a*12)
    return fade(x+.21*aire(.48,2400,5800,.17),.007,.041)
def queso(d):
    # Crujido de la costra y hervor irregular. Nada de osciladores en el hervido.
    s=2.47 if d<1 else 2.8
    fondo=rebanada(5,s,4.99,.94)
    y=capas(d,(0,.76,fondo),(0,.48,rebanada(6,2.53,4.98,.89)),
            (0,.34,migas(d,int(96*d),1600,7300)),(0,.10,ruido(d,2500,8700)))
    for pos in rng.uniform(0,d,int(17*d)):
        dt=rng.uniform(.012,.055)
        f=rng.uniform(640,1490)
        a=ruido(dt,f*.49,1.52*f)*np.exp(-time(dt)*5.4/dt)
        paste(y,fade(a,.00047,.0014)*rng.uniform(.32,1.23),pos)
    return fade(y,.021,.004)
def crear():
    global fuentes,rng
    rng=np.random.default_rng(62711)
    fuentes=[cargar(i) for i in range(7)]
    L=[]
    def add(nombre,s,y,vol,pan=0):
        y=norm(fade(filt(y,69,'highpass'),.00018,.002))
        # Curva suave para conservar cuerpo en transitorios muy breves.
        y=norm(np.tanh(y*1.42))*db(vol)
        p=np.linspace(*pan,len(y)) if isinstance(pan,tuple) else np.full(len(y),pan)
        z=np.stack([y*(1-np.maximum(p,0)),y*(1+np.minimum(p,0))],axis=1)
        L.append((nombre,s,z))
    r=rebanada
    add('01_salto_aire',0,capas(.536,(0,.6,golpe(140,.16,.25)),(0,1,aire(.47,156,1940,.29)),(.08,.37,r(3,.32,.76,1.12))),-18)
    add('02_pop_jugoso',.033,capas(.20,(0,1,burbuja(322)),(.012,.6,r(3,1.88,2.06,1.23)),(.042,.41,burbuja(665))),-16.7)
    add('03_capas',.115,capas(.535,*[(t,g,r(3,2.01+t,2.19+t,v)) for t,g,v in [(0,1,.98),(.122,.86,1.14),(.226,.75,1.21),(.327,.67,1.38)]],(.03,.35,migas(.421,38,680,4800))),-18.3,(-.17,.21))
    add('04_compresion',1.95,capas(.49,(0,1,aire(.49,145,1600,.89)),(.076,.43,r(4,.12,.61,1.21,True)),(.23,.62,r(3,1.9,2.3,1.59,True))),-17.4)
    harina=capas(.366,(0,1,golpe(117,.2,.55)),(.002,.9,ruido(.25,120,992)*np.exp(-time(.25)*24)),(.014,.76,aire(.335,442,3964,.12)),(.004,.26,migas(.25,64)))
    add('05_harina',2.44,harina,-13.2)
    add('06_rodillo_gira',2.60,capas(.15,(0,1,aire(.149,244,1700,.54)),(.037,.46,golpe(395,.06,.27)),(.089,.49,golpe(302,.06,.34))),-19,(-.34,.22))
    madera=capas(.242,(0,1,golpe(176)),(.002,.68,golpe(363,.11,1.53)),(.006,.55,golpe(98,.213,.2)),(.034,.31,golpe(422,.12,.51)))
    add('07_rodillo_masa',2.86,madera,-12.6)
    for j,s in enumerate([2.951,3.06]):
        add('0'+str(8+j)+'_huevo_'+str(j+1),s,capas(.151,(0,.88,migas(.075,48,1440,9490)),(.004,1,r(2,2.65,2.87,1.54+j*.17)),(0,.41,golpe(552,.07,.8))),-16.4,[-.25,.27][j])
    add('10_salida_derecha',4.1,capas(.2,(0,1,r(3,.16,.72,2.81)),(.013,.64,aire(.18,410,2530))),-16.6,(-.68,.92))
    add('11_olla',4.62,capas(.42,(0,1,golpe(197)),(.002,.73,metal(.395,534,1.35)),(.002,.58,r(3,1.675,1.915,1.14)),(.061,.41,metal(.24,672,.67))),-13.1)
    add('12_tomates',4.65,capas(.276,(0,.65,golpe(171,.118,.29)),(.037,1,burbuja(255)),(.06,.64,r(4,.17,.52,1.68)),(.116,.75,burbuja(442)),(.165,.46,burbuja(308))),-16.2,.19)
    add('13_espiral',4.87,capas(.43,(0,1,r(3,2.12,2.81,1.63)),(.03,.62,r(4,.125,.738,1.71)),(.07,.4,aire(.36,640,2720,.58))),-17,(-.26,.34))
    add('14_succion_olla',5.90,capas(.25,(0,1,r(4,.50,1.19,2.79)),(0,.53,aire(.232,187,1756,.79)),(.172,.59,burbuja(233))),-16.9)
    add('15_freno_metal',6.2,capas(.16,(0,.7,aire(.091,1030,6300)),(.035,1,metal(.125,955,.61)),(.052,.52,metal(.1,1255,.52)),(.031,.38,golpe(598,.07))),-18.6)
    add('16_rallador',6.60,capas(1.40,(0,1,r(4,1.78,3.39,1.16)),*[(s,.33,aire(.153,865,4520,.32)) for s in [.075,.37,.644,.918,1.2]]),-17.7,.1)
    add('17_nevada',6.72,capas(1.28,(0,.97,migas(1.28,350,1150,8000)),(0,.54,r(4,3.31,4.97,1.3))),-24.6,(-.16,.18))
    add('18_remolino',8.2,capas(.62,(0,.73,aire(.607,265,2550,.66)),(.05,.74,r(5,.78,2.05,2.25)),(.135,.46,migas(.48,152))),-17.3,(.36,-.4))
    add('19_brillo',8.90,brillo(),-24.1)
    add('20_burbujas',8.90,queso(.75),-20.6)
    add('21_guantes',9.12,capas(.286,(0,.74,aire(.19,614,4210,.21)),(.021,.55,r(5,2.01,2.31,1.45)),(.032,.8,golpe(360,.12,.46)),(.042,.38,metal(.16,1106,.42)),(.076,.43,aire(.17,402,1700,.33))),-18.9)
    for j,s in enumerate([9.65,10.1,10.55]): add(f'{22+j}_bip_{j+1}',s,micro(),-26.0)
    fx=np.zeros(n(9.65))
    for _,s,x in L: paste(fx,x.mean(1),s)
    add('25_rebobinado',11.05,cinta(fx),-15.75)
    add('26_cocina',12.3,cocina(),-39)
    t=time(2.96); u=t/2.96
    tens=(ruido(2.96,167,722)+.23*seno(178+68*u**2)+.15*seno(354+141*u**2))*(.16+.84*u**1.6)
    add('27_tension',20.4,fade(tens,.16,.073),-25.6)
    for j,(s,f) in enumerate([(20.96,425),(21.98,354),(22.74,539),(23.26,368)]):
        add(f'{28+j}_gota_{j+1}',s,capas(.118,(0,1,burbuja(f)),(.006,.49,r(3,2.39+j*.071,2.51+j*.071,1.11))),-21.4,(-1)**j*.15)
    add('32_lamina',23.4,capas(.2,(0,1,r(6,1.39,1.78,1.97)),(0,.71,aire(.197,322,2700,.6))),-15.6,(-.37,.31))
    add('33_pollo',23.6,capas(.32,(0,1,golpe(149,.16,.45)),(.001,.9,r(3,2.28,2.61,1.09)),(.003,.86,ruido(.16,430,3200)*np.exp(-time(.16)*45)),(.022,.47,burbuja(375)),(.04,.3,migas(.19,27,1250,5800))),-12.8)
    add('34_queso_final',27.55,fade(queso(2.15),.045,.22),-19.6)
    add('35_vapor',27.56,fade(ruido(1.95,1610,9000),.22,1.25),-28)
    add('36_destello',27.99,brillo(),-24.8)
    add('37_harina_corta',31.15,fade(harina[:n(.168)],.0004,.057),-15)
    add('38_rodillo_final',31.72,capas(.23,(0,1,madera),(.005,.64,golpe(123,.22,.52)),(.038,.32,golpe(319,.09,.6))),-12.1)
    return L
