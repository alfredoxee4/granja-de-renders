# etiqueta pequeña @realgoodfoods, misma familia que la tarjeta del título
import sys; sys.path.insert(0,'/root/w/mont'); from letras import *
def marca(cx=322,cy=332,t=31):
    f=fu(t*S); a,b='@','realgoodfoods'; w=(f.getlength(a)+f.getlength(b))/S; W=w+44; H=t*1.62
    im=Image.new('RGBA',(1080*S,240*S),(0,0,0,0)); y0=cy-120; box=[(cx-W/2)*S,(cy-H/2-y0)*S,(cx+W/2)*S,(cy+H/2-y0)*S]
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rounded_rectangle([box[0],box[1]+5*S,box[2],box[3]+5*S],H/2*S,fill=70); im.paste((20,12,6,255),(0,0),sh.filter(ImageFilter.GaussianBlur(9*S)))
    d=ImageDraw.Draw(im); d.rounded_rectangle(box,H/2*S,fill=CREMA); x=(cx-w/2)*S; y=(cy-y0+t*.345)*S
    d.text((x,y),a,font=f,fill=FUEGO,anchor='ls'); d.text((x+f.getlength(a),y),b,font=f,fill=NEGRO,anchor='ls')
    o=Image.new('RGBA',(1080,1920),(0,0,0,0)); o.alpha_composite(im.resize((1080,240),Image.LANCZOS),(0,round(y0))); return o
marca().save('/root/w/mont/marca.png')
