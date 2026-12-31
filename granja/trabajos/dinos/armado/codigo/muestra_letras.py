import sys; sys.path.insert(0,'/root/w/mont'); from letras import *; from plan import *
E='/home/claude/granja-de-renders/granja/trabajos/dinos/letras/trex_apple.png'
t,box=titulo([('Ya sé cómo se ',0),('extinguieron',1)],[('los dinosaurios de verdad',0)],'How the dinosaurs REALLY went extinct',E); print(box); t.save('titulo.png')
mx=0
for i,(a,b,es,en) in enumerate(SUBS): s,h,g=sub(es,en); mx=max(mx,h,g); s.save(f'sub_{i:02d}.png')
print('ancho max',mx)
