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
    # Fragmentos de 100 ms de la propia cocina. Excluir voces y golpes
    # comparando contra el piso espectral de los huecos más silenciosos.
    x=filt(fuentes[0],[102,3400])
    k=n(.1)
    banco=np.array([x[i:i+k] for a,b in [(.46,.865),(1.81,2.26),(6.61,7.23),(9.91,10.28)]
                    for i in range(n(a),n(b)-k,n(.009))])
    win=np.hanning(k)
    z=np.fft.rfft(banco*win,axis=1)
    ref=np.quantile(abs(z),.36,axis=0)
    ruido=np.mean(np.log1p(abs(z[:,25:240])/(ref[25:240]+1e-8)),axis=1)
    uso=np.argsort(ruido)[:len(z)//2]
    z=z[uso]*np.minimum(1,1.8*ref/(abs(z[uso])+1e-10))
    trozos=np.fft.irfft(z,n=k,axis=1)
    y=np.zeros(n(4.25))
    for j,i in enumerate(range(0,len(y)-k,k//4)):
        if j%len(trozos)==0: orden=rng.permutation(len(trozos))
        y[i:i+k]+=trozos[orden[j%len(trozos)]]
    y=y[n(.15):n(4.05)]
    # Una sola fricción de plato en la recogida, tomada del mismo clip.
    roce=fade(x[n(9.74):n(10.28)],.09,.13)
    paste(y,norm(roce)*rms(y)*1.25,.365)
    return fade(y,.06,.21)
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
def brillo(f=868):
    t=time(.48)
    # Resonancia de cerámica amortiguada. Parciales simultáneos, no una escala.
    x=np.zeros(len(t))
    for r,g,h in [(1,.42,7.3),(1.008,.27,10),(2.58,.20,7),(3.92,.14,10),(5.78,.07,22)]:
        x+=g*np.sin(2*np.pi*f*r*t)*np.exp(-t*h)
    return fade(x+.32*aire(.48,1560,6840,.33),.009,.075)
def gota(f,j):
    t=time(.118)
    a=.008+.001*j
    z=seno(f*.97*(1+.37*(1-np.exp(-t*72))))*np.exp(-t*105)
    x=rebanada(4,.49+j*.063,.619+j*.063,1.22)
    return capas(.118,(0,.71,fade(z,.0017,.014)),(.001,1,burbuja(f*.82)),
        (.004,.48,filt(x,[265,2520])),(a,.32,burbuja(f*1.69)))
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
    add('01_salto_aire',0,capas(.536,(0,1,golpe(140,.16,.25)),(0,.69,aire(.44,140,1240,.41)),(.08,.38,r(3,.32,.76,1.12))),-19.6)
    add('02_pop_jugoso',.033,capas(.20,(0,.87,burbuja(330)),(.012,1,r(3,2.21,2.39,.98)),(.042,.37,burbuja(645))),-22.3)
    add('03_capas',.115,capas(.535,*[(t,g,r(3,2.01+t,2.19+t,v)) for t,g,v in [(0,.62,.98),(.122,.86,1.14),(.226,.97,1.21),(.327,.79,1.38)]],(.03,.25,migas(.421,38,680,4800))),-20.8,(-.17,.21))
    add('04_compresion',1.95,capas(.49,(0,1,aire(.49,145,1230,.81)),(.076,.38,r(4,.12,.61,1.21,True)),(.23,.44,r(3,1.9,2.3,1.59,True))),-18.4)
    # A los 2,1 s la harina asoma antes del máximo. Mantener el golpe en 2,44.
    add('04b_polvo',2.10,capas(.34,(0,.68,aire(.34,270,2320,.54)),(.026,1,r(1,1.83,2.26,1.31))),-22.7,(-.12,.22))
    harina=capas(.366,(0,1,golpe(117,.2,.55)),(.002,.9,ruido(.25,120,992)*np.exp(-time(.25)*24)),(.014,.76,aire(.335,442,3964,.12)),(.004,.26,migas(.25,64)))
    add('05_harina',2.44,harina,-13.2)
    add('06_rodillo_gira',2.60,capas(.15,(0,.82,aire(.149,244,1700,.54)),(.032,.72,golpe(420,.06,.47)),(.094,1,golpe(302,.055,.38))),-18.6,(-.34,.22))
    madera=capas(.242,(0,1,golpe(176)),(.002,.68,golpe(363,.11,1.53)),(.006,.55,golpe(98,.213,.2)),(.034,.31,golpe(422,.12,.51)))
    add('07_rodillo_masa',2.86,madera,-12.6)
    add('08_huevo_1',2.951,capas(.151,(0,.78,migas(.042,23,1730,8720)),
        (.003,1,r(2,2.696,2.86,1.18)),(.001,.48,golpe(682,.06,1.3))),-17.3,-.26)
    add('09_huevo_2',3.06,capas(.207,(0,.67,golpe(465,.068,.84)),(.005,.87,migas(.062,29,840,7030)),
        (.016,1,r(2,2.71,2.883,.92)),(.071,.54,r(3,2.24,2.40,1.21))),-16.5,.26)
    add('10_salida_derecha',4.1,capas(.2,(0,1,r(3,.16,.72,2.81)),(.013,.64,aire(.18,410,2530))),-16.6,(-.68,.92))
    add('11_olla',4.62,capas(.42,(0,1,golpe(197)),(.002,.73,metal(.395,534,1.35)),(.002,.58,r(3,1.675,1.915,1.14)),(.061,.41,metal(.24,672,.67))),-13.1)
    add('12_tomates',4.65,capas(.276,(0,.5,golpe(171,.118,.29)),(.026,.8,burbuja(255)),
        (.008,1,r(4,.635,.902,1.05)),(.089,.55,r(3,2.2,2.39,1.08)),(.153,.55,burbuja(309))),-17,.19)
    add('13_espiral',4.87,capas(.43,(0,1,r(3,2.12,2.81,1.63)),(.03,.62,r(4,.125,.738,1.71)),(.07,.4,aire(.36,640,2720,.58))),-17,(-.26,.34))
    add('14_succion_olla',5.90,capas(.25,(0,1,r(4,.50,1.19,2.79)),(0,.53,aire(.232,187,1756,.79)),(.172,.59,burbuja(233))),-16.9)
    add('15_freno_metal',6.2,capas(.16,(0,.7,aire(.091,1030,6300)),(.035,1,metal(.125,955,.61)),(.052,.52,metal(.1,1255,.52)),(.031,.38,golpe(598,.07))),-18.6)
    add('16_rallador',6.60,capas(1.40,(0,1,r(4,1.78,3.39,1.16)),*[(s,.33,aire(.153,865,4520,.32)) for s in [.075,.37,.644,.918,1.2]]),-17.7,.1)
    add('17_nevada',6.72,capas(1.28,(0,.27,migas(1.28,185,1240,5600)),(0,1,r(4,3.54,4.97,1.12)),(0,.3,aire(1.28,2700,6000,.31))),-24,(-.16,.18))
    add('18_remolino',8.2,capas(.62,(0,.73,aire(.607,265,2550,.66)),(.05,.74,r(5,.78,2.05,2.25)),(.135,.46,migas(.48,152))),-17.3,(.36,-.4))
    add('19_brillo',8.90,brillo(),-26.6)
    q=queso(.75)*db(np.interp(time(.75),[0,.19,.35,.48,.66,.75],[-1,-2,-4,-4,0,0]))
    add('20_burbujas',8.90,q,-24.4)
    add('21_guantes',9.12,capas(.286,(0,.68,r(4,1.8,2.065,1.32)),(.012,.88,aire(.126,410,2150,.29)),
        (.018,.87,golpe(302,.13,.13)),(.026,.45,metal(.14,932,.45)),(.059,.45,aire(.155,370,2317,.26))),-20.8)
    for j,s in enumerate([9.65,10.1,10.55]): add(f'{22+j}_bip_{j+1}',s,micro(),-14.7268)
    fx=np.zeros(n(9.65))
    for _,s,x in L: paste(fx,x.mean(1),s)
    add('25_rebobinado',11.05,cinta(fx),-15.3)
    add('26_cocina',12.3,cocina(),-40)
    t=time(2.96); u=t/2.96
    tens=(ruido(2.96,142,850)+.109*seno(178+68*u**2)+.092*seno(354+141*u**2))*(.18+.82*u**1.65)
    add('27_tension',20.4,fade(tens,.16,.073),-26.2)
    for j,(s,f) in enumerate([(20.96,425),(21.98,354),(22.74,539),(23.26,368)]):
        add(f'{28+j}_gota_{j+1}',s,gota(f,j),[-21,-19.8,-22.4,-20.6][j],(-1)**j*.15)
    add('32_lamina',23.4,capas(.2,(0,1,r(6,1.39,1.78,1.97)),(0,.71,aire(.197,322,2700,.6))),-15.6,(-.37,.31))
    add('33_pollo',23.6,capas(.32,(0,1,golpe(149,.16,.45)),(.001,.9,r(3,2.28,2.61,1.09)),(.003,.86,ruido(.16,430,3200)*np.exp(-time(.16)*45)),(.022,.47,burbuja(375)),(.04,.3,migas(.19,27,1250,5800))),-12.8)
    add('34_queso_final',27.55,fade(queso(2.15),.108,.22),-22.7)
    add('35_vapor',27.56,fade(ruido(1.95,1610,9000),.22,1.25),-29)
    add('36_destello',27.99,brillo(973),-26.4)
    add('37_harina_corta',31.15,fade(harina[:n(.168)],.0004,.057),-15)
    add('38_rodillo_final',31.72,capas(.23,(0,1,madera),(.005,.64,golpe(123,.22,.52)),(.038,.34,golpe(419,.098,.76)),(.003,.43,r(2,1.762,1.94,1.16))),-10.3)
    # Aliviar el último raspado sólo bajo la sílaba final de "mismo".
    for nombre,s,x in L:
        if nombre=='38_rodillo_final':
            x*=db(np.interp(np.arange(len(x))/F,[0,.036,.13,.23],[-2.7,-3.5,-2.2,-1.5]))[:,None]
        if nombre in ('16_rallador','17_nevada'):
            x*=db(np.interp(s+np.arange(len(x))/F,
                [7.61,7.745,7.91,8],[0,-2.9,-3.2,0]))[:,None]
    # No se usa la toma de la reacción ni siquiera a bajo volumen.
    # Se continúa el ambiente limpio de la cocina, fuera del roce de plato.
    room=next(x for name,s,x in L if name=='26_cocina')
    largo=N-n(31.95)
    y=room[n(1.39):n(1.39)+largo].copy()
    L.append(('39_ambiente_pausa',31.95,fade(y*db(-1.8),.017,.069)))
    # Un solo contacto seco, corto y hueco, en el primer cuadro de la pregunta.
    add('40_toque',1937/60,toque(1),-27.4)
    # El roce llega antes del giro. La cola acompaña el regreso al primer golpe.
    add('41_salida',33.35,salida(),-25.35,(.10,-.26))
    return L

def toque(var):
    t=time(.183)
    if var==1:
        # Tapa hueca de madera con un apoyo leve, sin campanilla.
        caja=golpe(382,.125,.85)
        cup=seno(464+173*(1-np.exp(-t*106)))*np.exp(-t*60)
        return capas(.183,(0,.91,caja),(.001,.62,cup),(.002,.42,golpe(635,.103,.3)),
                    (.003,.44,golpe(202,.156,.2)),(.001,.22,rebanada(3,1.677,1.816,1.5)))
    if var==2:
        tap=ruido(.183,535,3610)*np.exp(-t*235)
        cup=seno(485+236*(1-np.exp(-t*97)))*np.exp(-t*55)
        return capas(.183,(0,.63,tap),(.001,.91,cup),(.004,.57,golpe(298,.125,.34)))
    return capas(.183,(0,.44,golpe(244,.136,.32)),(.002,.95,metal(.177,915,.60)),
                   (.003,.72,rebanada(3,1.668,1.826,1.51)))

def salida():
    d=(N-n(33.35))/F
    t=time(d)
    # Roce de manga y desplazamiento de aire. Se acelera hacia el cambio de plano.
    tela=fade(filt(rebanada(4,1.84,2.53,1.40),[335,7050]),.048,.041)[:len(t)]
    tela*=np.interp(t,[0,.067,.135,.219,.27,.361,.438,d],[0,.11,.46,.31,.58,1,.39,0])
    aire1=aire(d,137,1070,.734)
    aire2=fade(filt(rebanada(3,.298,.837,1.12),[156,1350]),.04,.066)
    cerca=aire(.275,190,1650,.56)
    return fade(capas(d,(0,.76,tela),(0,.88,aire1),(.034,.65,aire2),
                       (.211,.54,cerca),(.162,.064,migas(.299,37,720,4900))),.019,.024)
