"""«Fueron mis hijos.» Dos nuggets a ras del plato miran hacia arriba y la sombra gigante de una niña les cae encima."""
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
    sc,cam=setup(2,N,(.20,.19,.18));plato(sc)
    mad=mat('Mesa',(.66,.54,.39),.34);box('Mesa',(0,0,-.55),(160,160,1),mad)
    par=mat('Cuarto',(.36,.33,.30),.8);box('Pared',(0,85,40),(260,2,140),par);sil=mat('Silla',(.13,.06,.03),.5);box('Silla',(-26,48,8),(26,3,30),sil,2);box('Persiana',(16,83,52),(80,2,50),mat('Persiana',(.52,.45,.37),.8))
    area(sc,'Techo',(9,-26,44),(0,0,0),1.5,30000,(1.,.955,.89));area(sc,'Suave',(-22,-12,26),(0,0,1),22,1900,(.95,.97,1.));area(sc,'Contra',(6,26,16),(0,0,1.5),9,1500,(1.,.86,.68))
    # la sombra: la misma silueta de la niña rugiendo, entre la lámpara y el plato
    e8.N=N;nina(sc);e=bpy.data.objects['Nina'];e.animation_data_clear();e.scale=(1.05,)*3
    L=Vector((9,-26,44));T_=Vector((.1,2.6,.3))
    for f in range(1,N+1):
        a=k(f,(1,0),(12,0),(40,1),(78,1.06));t=T_+Vector((1.5*(1-a),-19*(1-a),0));e.location=L.lerp(t,.60);n=(L-t).normalized();z_=(Vector((0,0,1))-n*n.z).normalized();z_=Vector((z_.x,z_.y,z_.z));x_=n.cross(z_);e.rotation_euler=Matrix(((x_.x,n.x,z_.x),(x_.y,n.y,z_.y),(x_.z,n.z,z_.z))).to_euler();e.location+=e.rotation_euler.to_matrix()@Vector((0.12*sin(f*.4)*a,0,-1.2))
        e.keyframe_insert('location',frame=f);e.keyframe_insert('rotation_euler',frame=f)
    for i,x0,y0,yw,eye in ((5,-2.35,.55,-52,1.45),(6,2.45,.75,-132,1.45)):
        d=actor(sc,i,None,False,1,eye);s_=1 if i==5 else -1
        for f in range(1,N+1):
            t=f-(0 if i==5 else 4);up=.35+.65*ramp(t,22,44);enc=ramp(t,34,54);tr=enc*.055*sin(f*2.3+i);sw=pulse(t,59,6)
            pose(d,f,x0+s_*.62*enc+tr,y0+.05*enc,yw+s_*5*enc,roll=2*tr*10,pitch=3+7*up-2*enc,neck=5+17*up-15*sw,head=3+13*up-4*sw,turn=s_*(10-6*up),tail=-9*enc+4*tr*10,step=3*tr*10,eye=blink(f,9 if i==5 else 14,50 if i==5 else 47)*(1+.10*up),z=0)
    for f in range(1,N+1):
        q=ramp(f,1,78);look(cam,(.15,-16.8+1.7*q,9.6-.9*q),(.05,2.2,.55+.15*q),lens=30,fstop=1.0,focus=(0,0,1.8),f=f)
    finish(sc,2)
if __name__=='__main__':escena()
