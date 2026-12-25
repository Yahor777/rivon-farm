import ast, numpy as np
src=open('/home/claude/rivon-farm/studio/SCENES/akademia_wood/xmas_shots.py').read(); g={'np':np,'Vector':np.array,'math':__import__('math')}
for n in ast.parse(src).body:
    t=getattr(n,'targets',[None])[0]
    if (isinstance(n,ast.FunctionDef) and n.name in('flight_path','smooth_path')) or (t is not None and getattr(t,'id','') in('X61_WP','X61_END')): exec(compile(ast.Module([n],[]),'x','exec'),g)
P=g['smooth_path'](g['flight_path'](g['X61_WP'],546,floor=0.30,sigma=12.0,ease_out=40,mono=True),8.0)
L=np.array([p[0] for p in P]); v=np.diff(L,axis=0); s=np.linalg.norm(v,axis=1); a=np.degrees(np.arccos(np.clip((v[:-1]*v[1:]).sum(1)/(s[:-1]*s[1:]+1e-12),-1,1)))
D=np.array([p[1]-p[0] for p in P]); D/=np.linalg.norm(D,axis=1)[:,None]; w=np.degrees(np.arccos(np.clip((D[:-1]*D[1:]).sum(1),-1,1)))
print('max vel turn',a[:-45].max().round(2),a[:-45].argmax()+2,'view rot max',w.max().round(2),w.argmax()+1); print([(i+1,round(s[i]*1000)) for i in range(0,545,30)]); print([(i+1,tuple(L[i].round(1))) for i in (0,119,160,290,300,400,467)])
