"""Sobre el plato, la sombra crece y ellos se quedan tiesos."""
from e1 import *
from e8 import nina
import e8
N=78
def plato(sc):
    m=mat('Foam',(.74,.735,.72),.45,**{'Subsurface Weight':.12,'Subsurface Scale':.35,'Specular IOR Level':.5});m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value=(1,.95,.9)
    nt=m.node_tree;v=nt.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=5.5;nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['Object'],v.inputs['Vector']);b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=.045;b.invert=True;nt.links.new(v.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    perf=[(0,0),(3,0),(6,.0),(8.0,.02),(8.6,.10),(9.0,.32),(9.5,.95),(10.1,1.45),(10.8,1.62),(11.3,1.6),(11.45,1.45),(11.3,1.38)];n=192
    P=[(r*cos(t*2*pi/n),r*sin(t*2*pi/n),z+(.018*sin(t*2*pi/n*96) if 9.2<r<11.2 else 0)) for r,z in perf for t in range(n)];F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(perf)-1) for j in range(n)]
    o=mesh(sc,'Plato',P,F,m);o.data.shade_smooth();s=o.modifiers.new('S','SUBSURF');s.levels=s.render_levels=1;return o
def escena():
    sc,cam=setup(2,N,(.36,.37,.412));plato(sc)
    mad=mat('Mesa',(.66,.54,.39),.34);box('Mesa',(0,0,-.55),(160,160,1),mad)
    par=mat('Cuarto',(.76,.751,.694),.8);box('Pared',(0,85,40),(260,2,140),par);sil=mat('Silla',(.56,.36,.212),.5);box('Silla',(-26,48,8),(26,3,30),sil,2);box('Persiana',(16,83,52),(80,2,50),mat('Persiana',(.52,.45,.37),.8))
    area(sc,'Techo',(9,-26,44),(0,0,0),1.8,21300,(1.,.955,.89));area(sc,'Suave',(-22,-12,26),(0,0,1),19,3340,(.95,.97,1.));area(sc,'Contra',(6,26,16),(0,0,1.5),10,4010,(1.,.86,.68))
    # la sombra: la misma silueta de la niña rugiendo, entre la lámpara y el plato
    e8.N=N;nina(sc);e=bpy.data.objects['Nina'];e.animation_data_clear();e.scale=(1.35,)*3
    for o in e.children:o.visible_camera=False
    # Fuera de foco, la pared de la cocina y sus franjas de luz.
    vidrio=mat('Vidrio mate',(.62,.731,.815),.53,**{'Emission Color':(.66,.812,1,1),'Emission Strength':.51})
    box('Ventana fondo',(16,72,25),(53,2,65),vidrio,.3)
    for x in (-8,6,35):
        box('Listón',(x,70,26),(1.5,1.,64),par,.17)
    for z in (4,23,38):box('Lama',(14,70,z),(51,1.5,.9),par,.17)
    area(sc,'Brillo de ojos',(-1,-13,8),(0,.5,2),5,1010,(1,.948,.884))
    L=Vector((9,-26,44));T_=Vector((-.68,2.1,.3))
    for f in range(1,N+1):
        a=k(f,(1,0),(12,0),(40,1),(78,1.06));t=T_+Vector((1.5*(1-a),-20*(1-a),0));e.location=L.lerp(t,.60);n=(L-t).normalized();z_=(Vector((0,0,1))-n*n.z).normalized();z_=Vector((z_.x,z_.y,z_.z));x_=n.cross(z_);e.rotation_euler=Matrix(((x_.x,n.x,z_.x),(x_.y,n.y,z_.y),(x_.z,n.z,z_.z))).to_euler();e.location+=e.rotation_euler.to_matrix()@Vector((0.12*sin(f*.4)*a,0,-1.2))
        e.keyframe_insert('location',frame=f);e.keyframe_insert('rotation_euler',frame=f)
    # El contraste del contraluz sobrevive incluso al cubrirse la ventana.
    for i,x0,y0,yw in ((5,-3.99,.2,-16),(6,4.10,.8,188)):
        d=actor(sc,i,eye=1.115);s_=1 if i==5 else -1
        for f in range(1,N+1):
            t=f-(0 if i==5 else 4);up=ramp(t,22,44);enc=ramp(t,34,54)
            tr=pulse(t,41,6)*.053*sin(t*1.4);sw=pulse(t,59,6)
            pose(d,f,x0+s_*.14*enc+tr,y0+.05*enc,yw+s_*5*enc,
                 pitch=1+1.5*up,neck=(15 if i==5 else 6)+(19 if i==5 else 13)*up-14*sw,
                 head=4+7*up-4*sw,turn=-s_*(2+1.5*up),tail=4-9*enc+tr*30,
                 step=3*tr*10,encoge=.075*enc,eye=blink(f,9 if i==5 else 14,50 if i==5 else 47))
    for f in range(1,N+1):
        q=ramp(f,1,N)
        look(cam,(-.17,-26.9+1.17*q,13.65-1.05*q),(-.17,1.5,.52+.045*q),
             lens=19.6,fstop=.033,focus=(0,.4,1.95),f=f)
    finish(sc,2)
if __name__=='__main__':escena()
