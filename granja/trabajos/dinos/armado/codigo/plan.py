# plan.py : línea de tiempo del reel (60 cuadros por segundo) y subtítulos
FPS=60; C='/mnt/user-data/uploads/Documents/real-good-compras.noindex/crudos/'
T=dict(i0211=C+'dic25-nuevos/IMG_0211_dic25.MOV',i0214=C+'dic25-nuevos/IMG_0214_dic25.MOV',i0215=C+'dic25-nuevos/IMG_0215_dic25.MOV',i0216=C+'dic25-nuevos/IMG_0216_dic25.MOV',i0242=C+'nov-realgood/IMG_0242.MOV',i9047=C+'dic16-iphone/IMG_9047.MOV',i0349=C+'dic16-target/IMG_0349.MOV')
# (nombre, fuente, cuadro inicial, cuantos cuadros). fuente eN = escena 3D; hN/aN = video real + 3D
TOMAS=[('e1','E1',1,192),('e2','E2',1,72),('e3','E3',1,118),
 ('archie','i9047',1678,240),('bolsa','i0349',1038,60),
 ('e4','E4',1,300),('e5','E5',1,125),('e6','E6',1,234),('e7','E7',1,96),('agarra','A',641,125),
 ('avril','i0216',2114,78),('alvin1','i0211',210,72),('alvin','i0211',1002,98),
 ('plato1','i0242',405,84),('plato2','i0242',693,116),('e8','E8',1,352)]
# voz: (archivo, desde, hasta, segundo del reel). Los cortes van siempre en silencio medido
VOZ=[('01',.18,2.80,.35),('01',3.10,3.90,3.30),('02',.18,1.85,4.55),('02',1.94,3.90,6.30),('03',.20,2.05,8.70),('04',.20,5.20,11.40),('05',.20,2.0,16.40),('05',2.10,3.95,18.35),
 ('06',.06,1.15,20.60),('A',.80,2.12,22.36),('A',2.54,3.70,23.80),('A',4.12,5.24,25.06),('08',.20,4.42,26.24),('09',.20,3.50,30.40),('A',6.72,8.45,33.75),('A',8.74,11.86,35.60)]
# subtítulos: (archivo, desde, hasta, español, inglés) en segundos del archivo de voz. El primero espera a que se vaya el título
S=[('01',3.25,3.77,'Fueron mis hijos.','It was my kids.'),
('02',.24,1.08,'Ellos vivían tranquilitos','They were living the good life'),('02',1.09,1.73,'en la era de hielo.','in the ice age.'),
('02',2.01,2.60,'O sea...','I mean...'),('02',2.86,3.79,'en el congelador de Target.','in the freezer aisle at Target.'),
('03',.27,1.89,'Hasta que Archie los descubrió.','Until Archie found them.'),
('04',.26,.93,'Ahí empezó a subir','That’s when things'),('04',.94,1.62,'la temperatura...','started heating up...'),
('04',1.98,2.84,'y en poquitos minutos,','and in just a few minutes,'),('04',3.03,4.05,'se acabó la era de hielo.','the ice age was over.'),('04',4.45,5.04,'Y yo ni cociné.','And I didn’t even cook.'),
('05',.27,1.04,'Cuando despertaron,','When they woke up,'),('05',1.25,1.84,'todo era blanco.','everything was white.'),
('05',2.19,2.73,'Y al fondo...','And in the distance...'),('05',3.02,3.79,'un lago de salsa.','a lake of sauce.'),
('06',.10,1.0,'Pero no estaban solos.','But they were not alone.'),
('A',.87,2.04,'Cuando sienten peligro...','When they sense danger...'),('A',2.60,3.61,'se hacen los nuggets.','they play nugget.'),('A',4.19,5.15,'Pero no les funcionó.','But it did not work.'),
('08',.27,1.28,'Cayeron uno por uno.','They fell one by one.'),('08',1.70,2.99,'Eso sí, se fueron con honores:','But they went out with honors:'),('08',3.18,4.33,'veinte gramos de proteína.','20 grams of protein.'),
('09',.26,1.12,'Y por eso aquí nunca','And that’s why around here'),('09',1.13,2.12,'van a encontrar los huesos.','they’ll never find the bones.'),('09',2.54,3.34,'Es que no tenían.','They didn’t have any.'),
('A',6.79,8.37,'Solo uno logró escapar.','Only one got away.'),('A',8.81,10.09,'Y se escondió en el lugar','And he hid in the safest'),('A',10.18,11.76,'más seguro de la casa.','place in the house.')]
def reel(a,t):
    for f,x,y,h in VOZ:
        if f==a and x-.05<=t<=y+.1: return h+t-x
    raise ValueError((a,t))
TIT=190
SUBS=[]
for a,x,y,es,en in S:
    SUBS.append([max(TIT,round((reel(a,x)-.05)*60)),round((reel(a,y)+.22)*60),es,en])
for i in range(len(SUBS)-1): 
    if SUBS[i][1]>SUBS[i+1][0]-1 or SUBS[i+1][0]-SUBS[i][1]<14: SUBS[i][1]=SUBS[i+1][0]
def reen7(im,f):
    """E7 y lo que sigue: empieza cerca del plato y se abre hasta ver la mirada de Avril (3.16 a 1.3 a 1)."""
    import cv2,numpy as np
    s=lambda a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(f-a)/(b-a))))
    K=lambda z,c,t:np.array([z,t[0]-c[0]*z,t[1]-c[1]*z]); A,B,C=K(3.16,(.54,.711),(.5,.393)),K(1.3,(.5,.52),(.559,.52)),K(1.,(0,0),(0,0))
    z,x,y=(A+(B-A)*s(18,50))if f<110 else B+(C-B)*s(118,200)
    if abs(z-1)<1e-4:return im
    h,w=im.shape[:2]; o=cv2.warpAffine(im,np.float32([[z,0,x*w+(z-1)/2],[0,z,y*h+(z-1)/2]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(o,1+.35*(z-1),cv2.GaussianBlur(o,(0,0),1.6*w/1080),-.35*(z-1),0)
