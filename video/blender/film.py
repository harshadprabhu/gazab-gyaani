# film.py ACTION W H SAMPLES START STEP OUTDIR THREADS [END]
import sys,os; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import act,importlib,numpy as np; from act import *
A=importlib.import_module(sys.argv[1]); w,h,sm,a,st=map(int,sys.argv[2:7]); out=sys.argv[7]; act.load(); A.keys(); act.s.frame_set(1); act.kitchen(); act.belan(); Z={k:v for k,v in np.load(act.P+"saree.npz").items()}
class D(dict):
    files=property(lambda s:list(s))
Z=D(Z); c=act.stage(w,h,sm); r=act.s.render; r.threads_mode="FIXED"; r.threads=int(sys.argv[8]); os.makedirs(out,exist_ok=True); end=int(sys.argv[9]) if len(sys.argv)>9 else A.N; t0=time.time(); n=0
for f in range(a,end+1,st):
    p=f"{out}/{f:04d}.png"
    if os.path.exists(p): continue
    act.s.frame_set(f); act.dress(Z,f-1); A.shot(c,(f-1)/30); act.s.cycles.seed=f; r.filepath=p; bpy.ops.render.render(write_still=True); n+=1
print("frames",n,"secs each",round((time.time()-t0)/max(1,n),1))
