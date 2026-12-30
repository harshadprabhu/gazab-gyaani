# Builds our Mummy on top of the Blender Studio rig "Rain" (CC-BY) and saves mummy.blend
import bpy,math,random,sys
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=__import__('os').environ.get('BL_DIR','/tmp/bl')+'/'
bpy.ops.wm.open_mainfile(filepath=P+"rigs/rain/f.blend",use_scripts=False)
s=bpy.context.scene; D=bpy.data; O=D.objects; rig=O["RIG-rain"]; random.seed(4)
def mat(n,col,rough=.6,metal=0,sheen=0,bump=None):
    m=D.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if sheen: b.inputs["Sheen Weight"].default_value=sheen
    if bump:
        nt=m.node_tree; t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=bump; u=nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value=.12; u.inputs["Distance"].default_value=.002
        c=nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(c.outputs["Object"],t.inputs["Vector"]); nt.links.new(t.outputs[0],u.inputs["Height"]); nt.links.new(u.outputs[0],b.inputs["Normal"])
    return m
HAIR=mat("hair",(.012,.008,.007),.34); GOLD=mat("gold",(.95,.58,.16),.25,1); RED=mat("bindi",(.55,.005,.012),.4)
SAR=mat("saree",(.74,.27,.012),.75,0,.4,900); BOR=mat("border",(.26,.008,.03),.55,.1,.3,900); BLO=mat("blouse",(.30,.010,.035),.75,0,.3,900); GLASS=mat("bangle",(.02,.28,.07),.12)
WOOD=mat("wood",(.55,.30,.12),.5,0,0,60)
def new(n,vs,fs,ms,smooth=True,sub=0):
    me=D.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],fs); o=D.objects.new(n,me); s.collection.objects.link(o)
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set("use_smooth",[smooth]*len(me.polygons)); me.update()
    if sub: x=o.modifiers.new("s","SUBSURF"); x.levels=x.render_levels=sub
    return o
def bone(o,b,mw=None):
    g=o.vertex_groups.new(name=b); g.add(range(len(o.data.vertices)),1,"REPLACE"); a=o.modifiers.new("A","ARMATURE"); a.object=rig
    while o.modifiers[0]!=a: 
        with bpy.context.temp_override(object=o): bpy.ops.object.modifier_move_up(modifier="A")
def tube(n,path,r,mat_,seg=8,close=False):
    vs=[];fs=[];N=len(path); up=Vector((0,0,1))
    for i,p in enumerate(path):
        t=(path[(i+1)%N if close else min(i+1,N-1)]-path[(i-1)%N if close else max(i-1,0)]).normalized(); a=t.cross(up if abs(t.z)<.95 else Vector((0,1,0))).normalized(); b=t.cross(a)
        q=r(i/(N-1)) if callable(r) else r
        for k in range(seg): w=2*math.pi*k/seg; vs.append(p+(a*math.cos(w)+b*math.sin(w))*q)
    for i in range(N if close else N-1):
        for k in range(seg): j=(i+1)%N; fs.append((i*seg+k,i*seg+(k+1)%seg,j*seg+(k+1)%seg,j*seg+k))
    if not close: fs+= [tuple(range(seg))[::-1],tuple((N-1)*seg+k for k in range(seg))]
    return new(n,vs,fs,[mat_])
def join(os,n):
    with bpy.context.temp_override(active_object=os[0],selected_editable_objects=os,object=os[0],selected_objects=os): bpy.ops.object.join()
    os[0].name=n; return os[0]
# --- away with her own hair, scarf and trousers
for n in("GEO-rain-hair_main","GEO-rain-hair_ponytail","GEO-rain-hair_strand","GEO-rain-hairband","GEO-rain-scarf","GEO-rain-eye_dots","GEO-rain-shoes","GEO-rain-jeans"):
    o=O[n]; 
    if n in("GEO-rain-hair_main",): continue
    D.objects.remove(o)
D.objects.remove(O["GEO-rain-hair_main"])
head=O["GEO-rain-head"]; mw=head.matrix_world
_b=[v.co.copy() for v in head.data.vertices]; _d=[]
def bump(d,r): return max(0,1-(d/r)**2)**2
for c in _b:
    q=Vector((0,0,0)); 
    w=bump((Vector((c.x*.9,(c.y+.165)*.7,c.z-1.445))).length,.052); q.x-=c.x*.30*w; q.y+=.004*w
    w=bump((Vector((c.x*.55,(c.y+.145)*.6,c.z-1.398))).length,.040); q.z-=(c.z-1.398)*.24*w; q.y+=.004*w; q.x-=c.x*.06*w
    for x in(-1,1): w=bump((c-Vector((x*.075,-.105,1.415))).length,.055); q+=Vector((x*.005,-.004,0))*w
    _d.append(q)
for k in head.data.shape_keys.key_blocks:
    for i,q in enumerate(_d): k.data[i].co+=q
for i,q in enumerate(_d): head.data.vertices[i].co+=q
HV=[mw@v.co for v in head.data.vertices]
bv=BVHTree.FromPolygons(HV,[tuple(p.vertices) for p in head.data.polygons])
C=Vector((0,-.02,1.51))            # middle of the skull
_ear=lambda c: abs(c.x)>.104 and c.z<1.555
bs_=BVHTree.FromPolygons(HV,[tuple(p.vertices) for p in head.data.polygons if not any(_ear(HV[i]) for i in p.vertices)])
def on(d,off):                     # a point on the head in direction d, off metres outside
    d=d.normalized(); h=bs_.ray_cast(C+d*.5,-d); e=1/math.sqrt((d.x/.119)**2+(d.y/.118)**2+(d.z/.119)**2); L=(h[0]-C).length if h[0] and (h[0]-C).dot(d)>0 else e
    return C+d*(max(min(L,e*1.06),e*.97)+off)
# --- hair: hundreds of combed locks from the centre parting, over the ears, to the plait
def sl(a,b,t):
    a=a.normalized(); b=b.normalized(); w=math.acos(max(-1,min(1,a.dot(b)))); 
    return (a*math.sin((1-t)*w)+b*math.sin(t*w))/math.sin(w) if w>1e-4 else a
part=lambda u: Vector((0,-math.cos(math.radians(33+u*105)),math.sin(math.radians(33+u*105))))   # forehead -> back of the crown
nape=Vector((0,.93,-.42)); locks=[]
for side in(-1,1):
    for k in range(230):
        u=(k+random.random()*.8)/230; a=part(u)+Vector((side*.035,0,0)); m=Vector((side*(1.0-.25*u),-.50+1.0*u,.30+.35*u)); e=nape+Vector((side*.10,0,.10*(random.random()-.5)))
        path=[]
        for i in range(17):
            t=i/16; d=sl(sl(a,m,min(1,t*1.15)),sl(m,e,t),t); vol=min(1,u*4+.25); lift=.004+(.004+.017*vol)*math.sin(math.pi*min(1,.12+t*.95))**.8+random.uniform(-.0016,.0016)+.0015*math.sin(t*9+k)
            path.append(on(d,lift))
        locks.append(tube("l",path,lambda q:.0040*(1-.25*q)+.0004,HAIR,6))
# a dark cap below, so that no skin shows between the locks
cv=[];cf=[];NA=48;NB=22
for i in range(NA):
    az=2*math.pi*i/NA
    for j in range(NB):
        front=max(0,-math.cos(az)); low=math.radians(-20+58*front**1.4+ (4 if front<.2 else 0)); el=math.pi/2-(math.pi/2-low)*j/(NB-1)
        cv.append(on(Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))),.0045))
for i in range(NA):
    for j in range(NB-1): cf.append((i*NB+j,i*NB+j+1,(i+1)%NA*NB+j+1,(i+1)%NA*NB+j))
locks.append(new("cap",cv,cf,[HAIR])); hair=join(locks,"MUM-hair"); bone(hair,"DEF-Head")
# --- the long plait, from the nape over her left shoulder to the front
K=[(0,.085,1.445),(.045,.105,1.39),(.10,.085,1.345),(.125,.02,1.325),(.118,-.055,1.29),(.105,-.105,1.22),(.100,-.128,1.13),(.100,-.130,1.03),(.102,-.128,.95)]; K=[Vector(k) for k in K]
def spline(t):
    x=t*(len(K)-1); i=min(int(x),len(K)-2); f=x-i; p=[K[max(0,i-1)],K[i],K[i+1],K[min(len(K)-1,i+2)]]
    return .5*((2*p[1])+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)
br=[]
for q in range(3):
    path=[]
    for i in range(150):
        t=i/149; p=spline(t); tg=(spline(min(1,t+.01))-spline(max(0,t-.01))).normalized(); out=Vector((p.x*.6,p.y,0)); a=tg.cross(out-tg*out.dot(tg)).normalized(); b=tg.cross(a); w=2*math.pi*(t*11+q/3); r=.016*(1-.45*t)
        path.append(p+a*math.sin(w)*r+b*math.sin(2*w)*r*.5)
    br.append(tube("b",path,lambda x:.0125*(1-.5*x),HAIR,10))
end=[spline(1)+Vector((math.sin(i)*.001,0,-.011*i)) for i in range(9)]; br.append(tube("b",end,lambda x:.013*(1-x)**.6+.001,HAIR,10)); tie=tube("tie",[spline(.985),spline(1),spline(1)+Vector((0,0,-.012))],.0125,RED,12)
plait=join(br,"MUM-plait")
def weights_from(o,src):
    m=o.modifiers.new("dt","DATA_TRANSFER"); m.object=src; m.use_vert_data=True; m.data_types_verts={"VGROUP_WEIGHTS"}; m.vert_mapping="POLYINTERP_NEAREST"; m.layers_vgroup_select_src="ALL"
    with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.datalayout_transfer(modifier="dt"); bpy.ops.object.modifier_apply(modifier="dt")
    a=o.modifiers.new("A","ARMATURE"); a.object=rig
top=O["GEO-rain-top"]
def rest_copy(o):                 # the bare mesh in rest pose, with its weights
    c=o.copy(); c.data=o.data.copy(); s.collection.objects.link(c); c.modifiers.clear(); c.shape_key_clear() if c.data.shape_keys else 0; return c
TR=rest_copy(top)
for o in(plait,tie): weights_from(o,TR)
# plait: near the nape it follows the head
gh=plait.vertex_groups.get("DEF-Head") or plait.vertex_groups.new(name="DEF-Head")
for v in plait.data.vertices:
    z=v.co.z; w=max(0,min(1,(z-1.33)/.10))
    if w>0 and v.co.y>0:
        for g in v.groups:
            if g.group!=gh.index: g.weight*=(1-w)
        gh.add([v.index],w,"REPLACE")
# --- the blouse: ONE garment, body and sleeves together, cut from her own shape
import bmesh
nb=O["GEO-rain-body"]; bl=rest_copy(nb); bl.name="MUM-blouse"
bm=bmesh.new(); bm.from_mesh(bl.data); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.verts[0].co.z>1.0 and abs(e.verts[0].co.x)<.3],cuts=1,use_grid_fill=True); bm.normal_update()
def cut(f):
    q=f.calc_center_median(); x=abs(q.x)
    if q.z<1.075 or x>.268: return True
    if x<.15 and q.z>1.2:
        return (x/.082)**2+((1.36-q.z)/(.105 if q.y<0 else .10))**2<1 or q.z>1.338
    return False
bmesh.ops.delete(bm,geom=[f for f in bm.faces if cut(f)],context="FACES"); bm.normal_update()
nor={v:v.normal.copy() for v in bm.verts}; ed={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary}
for _ in range(14):
    n_={v:v.co*.4+sum((w.co for w in q),Vector())*(.6/len(q)) for v,q in ed.items() if len(q)==2}
    for v,q in n_.items(): v.co=q
for v in bm.verts: v.co+=nor[v]*.006
rim={f.index for f in bm.faces}; bm.faces.ensure_lookup_table(); edge=[f.index for f in bm.faces if any(v.is_boundary for v in f.verts)]
bm.to_mesh(bl.data); bm.free(); bl.data.materials.clear(); bl.data.materials.append(BLO); bl.data.materials.append(GOLD)
for q in bl.data.polygons: q.use_smooth=True; q.material_index=0
for i in edge:
    if abs(bl.data.polygons[i].center.x)>.2: bl.data.polygons[i].material_index=1
a=bl.modifiers.new("A","ARMATURE"); a.object=rig; x=bl.modifiers.new("so","SOLIDIFY"); x.thickness=.003; x.offset=1; x=bl.modifiers.new("s","SUBSURF"); x.levels=0; x.render_levels=1
for o in(top,O["GEO-rain-body_nomask"]):
    for d in("hide_render","hide_viewport"): o.driver_remove(d); setattr(o,d,True)
for d in("hide_render","hide_viewport"): nb.driver_remove(d); setattr(nb,d,False)
nb.hide_set(False)
bl.animation_data_clear(); s.collection.objects.link(nb) if nb.name not in s.collection.objects else 0
for o in(nb,bl): o.hide_render=o.hide_viewport=False; o.hide_set(False)
for m in list(nb.modifiers):
    if m.type in('MASK','VERTEX_WEIGHT_MIX'): nb.modifiers.remove(m)
# --- saree: real cloth. Both pieces are only laid out here; sim.py lets them fall and move
bdv=[nb.matrix_world@v.co for v in nb.data.vertices]; bb=BVHTree.FromPolygons(bdv,[tuple(p.vertices) for p in nb.data.polygons])
def fit(p,axis,off):
    d=(p-axis); d.z*=.15; d.normalize(); h=bb.ray_cast(axis+d*.6,-d); r=(h[0]-axis).dot(d) if h[0] else (p-axis).length
    return axis+d*(max(r,.03)+off)
vs=[];fs=[];NA=220;NB=44; W=[]
for j in range(NB):
    t=j/(NB-1); z=1.035-t*1.0; g=math.sin(min(1,t*4)*math.pi/2); rx=.128+.062*g+.035*t; ry=.100+.052*g+.035*t
    for i in range(NA):
        a=2*math.pi*i/NA; f=max(0,-math.cos(a-.10))**8; ple=math.sin(a*58)*.017*f*min(1,t*3+.35); sw=math.sin(a*17)*.007*t*(1-f)
        q=Vector(((rx+ple+sw)*math.sin(a),-.022+(ry+ple+sw+.022*f)*math.cos(a),z)); w=max(0,1-j/5); vs.append(q.lerp(fit(q,Vector((0,-.02,z)),.007+max(0,ple)*.5),w**.5) if w else q); W.append(1 if j<2 else 0)
for j in range(NB-1):
    for i in range(NA): fs.append((j*NA+i,(j+1)*NA+i,(j+1)*NA+(i+1)%NA,j*NA+(i+1)%NA))
sk=new("MUM-skirt",vs,fs,[SAR,BOR])
for k,p in enumerate(sk.data.polygons): p.material_index=1 if k//NA>NB-6 else 0
bone(sk,"DEF-Pelvis"); g=sk.vertex_groups.new(name="pin"); [g.add([i],w,"REPLACE") for i,w in enumerate(W) if w]
UP=[(-.165,-.02,1.03),(-.13,-.12,1.09),(-.055,-.15,1.17),(.02,-.14,1.245),(.062,-.095,1.305),(.074,-.03,1.345),(.075,.045,1.325),(.05,.10,1.20),(.03,.14,.95),(.02,.17,.62)]
LO=[(-.170,.03,.95),(-.15,-.11,.97),(-.05,-.165,.99),(.07,-.16,1.03),(.150,-.105,1.15),(.150,-.03,1.318),(.150,.045,1.300),(.155,.10,1.18),(.165,.14,.95),(.185,.17,.62)]
def cr(Q,t):
    x=t*(len(Q)-1); i=min(int(x),len(Q)-2); f=x-i; p=[Vector(Q[max(0,i-1)]),Vector(Q[i]),Vector(Q[i+1]),Vector(Q[min(len(Q)-1,i+2)])]
    return .5*((2*p[1])+(p[2]-p[0])*f+(2*p[0]-5*p[1]+4*p[2]-p[3])*f*f+(3*p[1]-p[0]-3*p[2]+p[3])*f**3)
NU=110;NV=46;vs=[];W=[]
for i in range(NU):
    u=i/(NU-1); A=cr(UP,u); B=cr(LO,u)
    for j in range(NV):
        v=j/(NV-1); p=A.lerp(B,v); deep=.010 if u<.42 else .013; fold=math.sin(v*math.pi*11)*deep; off=.022+fold
        if u<=.47: p=fit(p,Vector((0,-.02,p.z)),off)
        elif u<.70:
            h=bb.ray_cast(Vector((p.x,p.y,1.6)),Vector((0,0,-1))); q=Vector((p.x,p.y,max(h[0].z,1.2)+off)) if h[0] else p; f_=fit(p,Vector((0,-.02,p.z)),off); w=max(0,min(1,(u-.47)/.05,(.70-u)/.06)); p=f_.lerp(q,w)
        else: p=p+Vector((0,.012+fold,0))
        vs.append(p); W.append(1 if i<3 or .535<u<.60 else .35*(1-v)**3 if u<.535 else 0)
fs=[(i*NV+j,i*NV+j+1,(i+1)*NV+j+1,(i+1)*NV+j) for i in range(NU-1) for j in range(NV-1)]
pa=new("MUM-pallu",vs,fs,[SAR,BOR])
for k,p in enumerate(pa.data.polygons):
    j=k%(NV-1); i=k//(NV-1); p.material_index=1 if j<3 or j>NV-5 or i>NU-10 else 0
weights_from(pa,TR); g=pa.vertex_groups.new(name="pin"); [g.add([i],w,"REPLACE") for i,w in enumerate(W) if w]
D.objects.remove(TR)
# --- piping and mangalsutra
bm=bmesh.new(); bm.from_mesh(bl.data); st=[v for v in bm.verts if v.is_boundary and abs(v.co.x)<.15 and v.co.z>1.2]; loop=[]
if st:
    v=max(st,key=lambda v:v.co.y); seen=set()
    while v and v not in seen: seen.add(v); loop.append(v.co.copy()); v=next((e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) not in seen),None)
bm.free(); print("neck loop",len(loop))
n=len(loop)
for _ in range(25): loop=[loop[i]*.5+(loop[i-1]+loop[(i+1)%n])*.25 for i in range(n)]
pip=tube("MUM-piping",loop,.0032,GOLD,8,True)
BLACK=mat("beads",(.01,.01,.01),.25); hb=BVHTree.FromPolygons(bdv,[tuple(q.vertices) for q in nb.data.polygons]); pts=[]
for i in range(72):
    a=2*math.pi*i/72; f=max(0,-math.cos(a)); d=Vector((math.sin(a),math.cos(a),0)); z=1.318-.075*f**3; q=Vector((0,-.015,z)); best=None
    for tr in(hb,bv):
        h=tr.ray_cast(q+d*.4,-d)
        if h[0] and (best is None or (h[0]-q).length>best): best=(h[0]-q).length
    pts.append(q+d*min(best or .05,.13)+d*(.005+.011*f))
for _ in range(6): pts=[pts[i]*.5+(pts[i-1]+pts[(i+1)%72])*.25 for i in range(72)]
bd=[]
for i in range(72):
    for h in(0,.5):
        p_=pts[i].lerp(pts[(i+1)%72],h); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0036,segments=8,ring_count=6,location=p_); o=bpy.context.object; o.data.materials.append(GOLD if (2*i+int(h*2))%6==0 else BLACK); bd.append(o)
low=min(pts,key=lambda q:q.z)
for x in(-1,1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0085,segments=16,ring_count=10,location=low+Vector((x*.009,-.003,-.009))); o=bpy.context.object; o.data.materials.append(GOLD); bd.append(o)
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in bd]; bpy.context.view_layer.objects.active=bd[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.shade_smooth(); mg=join(bd,"MUM-mangalsutra")
TR=rest_copy(nb); TR.hide_viewport=False
for o in(pip,mg): weights_from(o,TR)
D.objects.remove(TR)
# --- jewellery
for x in(-1,1):
    ear=[v for v in HV if v.x*x>.115 and v.z<1.50]; low=min(ear,key=lambda v:v.z) if ear else Vector((x*.12,-.01,1.44))
    parts=[]
    for dz,r in((-.004,.006),(-.030,.0055)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=low+Vector((x*.004,0,dz))); parts.append(bpy.context.object)
    bpy.ops.mesh.primitive_cone_add(radius1=.015,radius2=.004,depth=.017,location=low+Vector((x*.004,0,-.018)),vertices=24); parts.append(bpy.context.object)
    for p in parts: p.data.materials.append(GOLD); bpy.ops.object.select_all(action="DESELECT"); p.select_set(True); bpy.context.view_layer.objects.active=p; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.shade_smooth()
    bone(join(parts,"MUM-jhumka"),"DEF-Head")
    f1=rig.data.bones["DEF-Forearm2.L" if x>0 else "DEF-Forearm2.R"]; h,t=f1.head_local,f1.tail_local; ax=(t-h).normalized(); u=ax.cross(Vector((0,0,1))).normalized(); w=ax.cross(u); bs=[]
    for k in range(6):
        c=h.lerp(t,.62+k*.055); bs.append(tube("bg",[c+(u*math.cos(q*math.pi/16)+w*math.sin(q*math.pi/16))*.0285 for q in range(32)],.0028,GOLD if k in(0,5) else GLASS,8,True))
    for k in range(1,6): pass
    bone(join(bs,"MUM-bangles"),f1.name)
def onhead(z,x=0):
    h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); return h[0],h[1]
p,n=onhead(1.533); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068,location=p); b=bpy.context.object; b.scale=(1,1,.28); b.rotation_euler=n.to_track_quat("Z","Y").to_euler(); b.data.materials.append(RED); bpy.ops.object.shade_smooth(); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); b.name="MUM-bindi"; bone(b,"DEF-Head")
sd=[on(part(u*.16),.0155) for u in[i/8 for i in range(9)]]; o=tube("MUM-sindoor",sd,.0032,RED,8); bone(o,"DEF-Head")
# --- finer brows, brown eyes, warm skin
eb=O["GEO-rain-eyebrows"]; cz=sum(v.co.z for v in eb.data.vertices)/len(eb.data.vertices)
import collections
cols=collections.defaultdict(list)
for v in eb.data.vertices: cols[round(abs(v.co.x)/.006)].append(v)
for q in cols.values():
    m_=sum(v.co.z for v in q)/len(q)
    for v in q: v.co.z=m_+(v.co.z-m_)*.52
eb.data.materials.clear(); eb.data.materials.append(HAIR)
def tint(m,col,k,gain=1.0,only=None):
    nt=D.materials[m].node_tree
    for b in[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"]:
        i=b.inputs["Base Color"]; src=i.links[0].from_socket; bw=nt.nodes.new("ShaderNodeRGBToBW"); mul=nt.nodes.new("ShaderNodeVectorMath"); mul.operation="SCALE"; mul.inputs[0].default_value=[c*gain for c in col]
        mix=nt.nodes.new("ShaderNodeMix"); mix.data_type="RGBA"; nt.links.new(src,bw.inputs[0]); nt.links.new(src,mix.inputs[6]); nt.links.new(bw.outputs[0],mul.inputs["Scale"]); nt.links.new(mul.outputs[0],mix.inputs[7]); nt.links.new(mix.outputs[2],i)
        if only=="colour":        # only the coloured ring of the eye, the white stays
            hs=nt.nodes.new("ShaderNodeSeparateColor"); hs.mode="HSV"; nt.links.new(src,hs.inputs[0]); r=nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value=.18; r.inputs[2].default_value=.38; nt.links.new(hs.outputs[1],r.inputs[0]); nt.links.new(r.outputs[0],mix.inputs[0])
        else: mix.inputs[0].default_value=k
tint("MAT-rain.eyes",(.55,.22,.07),1,1.5,"colour"); tint("MAT-rain.body",(1.0,.54,.31),.55,2.25)
bpy.ops.wm.save_as_mainfile(filepath=P+"mummy.blend",compress=True); print("body",nb.visible_get(),nb.hide_render,[(m.type,m.show_render) for m in nb.modifiers],"blouse",O["MUM-blouse"].visible_get(),O["MUM-blouse"].hide_render,len(O["MUM-blouse"].data.vertices)); print("saved")
