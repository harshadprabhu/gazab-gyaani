# lets the saree fall and follow the movement; keeps every frame in saree.npz.  sim.py ACTION N
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import act,numpy as np,importlib; from act import *
A=importlib.import_module(sys.argv[1]); N=int(sys.argv[2]); act.load(); A.keys(); s=act.s; O=bpy.data.objects
for o in s.objects:                    # only what the cloth can touch
    for m in o.modifiers:
        if m.type in("SUBSURF","CORRECTIVE_SMOOTH"): m.show_viewport=False
for n in("GEO-rain-body","MUM-blouse"):
    o=O[n]; [setattr(m,"show_viewport",False) for m in o.modifiers if m.type=="SOLIDIFY"]; c=o.modifiers.new("col","COLLISION"); o.collision.thickness_outer=.004; o.collision.cloth_friction=12; o.collision.damping=.5
cl=[]
for n in("MUM-skirt","MUM-pallu"):
    o=O[n]; m=o.modifiers.new("cl","CLOTH"); q=m.settings; q.quality=7; q.mass=.18; q.air_damping=1.6; q.tension_stiffness=q.compression_stiffness=14; q.shear_stiffness=4; q.bending_stiffness=.06; q.tension_damping=q.compression_damping=6; q.bending_damping=.6
    q.vertex_group_mass="pin"; m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.005; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=-40; m.point_cache.frame_end=N; cl.append(o)
s.frame_start=-40; s.frame_end=N; out={o.name:[] for o in cl}; t=time.time()
for f in range(-40,N+1):
    s.frame_set(f)
    if f<1: continue
    dg=bpy.context.evaluated_depsgraph_get()
    for o in cl:
        e=o.evaluated_get(dg); me=e.data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",a); out[o.name].append(a)
np.savez_compressed(act.P+"saree.npz",**{k:np.stack(v) for k,v in out.items()}); print("sim secs",round(time.time()-t),{k:np.stack(v).shape for k,v in out.items()},[ (round(float(v[-1][2::3].min()),2),round(float(v[-1][2::3].max()),2)) for v in out.values()])
