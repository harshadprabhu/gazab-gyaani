import bpy,math,sys,time,json
from mathutils import Vector,Matrix,Quaternion,Euler
P=__import__('os').environ.get('BL_DIR','/tmp/bl')+'/'; s=bpy.context.scene
def load():
    global s,rig,pb
    bpy.ops.wm.open_mainfile(filepath=P+"mummy.blend",use_scripts=False); s=bpy.context.scene; rig=bpy.data.objects["RIG-rain"]; pb=rig.pose.bones
    rig.animation_data_create()
    q=pb["Properties_IKFK"]
    for k in("ik_arm_left","ik_arm_right"): q[k]=0.0
    pb["Properties_Face"]["eye_target_parents"]=0
    for b in pb:
        if b.name.startswith(("FK-","ACT-","MSTR-")): b.rotation_mode="QUATERNION"
def turn(b,axis,deg):            # turn a bone about a world axis, from where it is now
    bpy.context.view_layer.update(); p=pb[b]; m=p.matrix.copy(); t=m.translation.copy(); p.matrix=Matrix.Translation(t)@Matrix.Rotation(math.radians(deg),4,Vector(axis))@Matrix.Translation(-t)@m
def arms():
    # her right arm (-x): upper arm down, forearm up, belan in the fist
    turn("FK-Upperarm.R",(0,1,0),-62); turn("FK-Upperarm.R",(0,0,1),18); turn("FK-Forearm.R",(1,.25,0),-108); 
    # her left arm (+x): hand on the hip
    turn("FK-Upperarm.L",(0,1,0),50); turn("FK-Upperarm.L",(0,0,1),18); turn("FK-Forearm.L",(0,1,0),62); turn("FK-Forearm.L",(0,0,1),-22)
def fingers(side,deg):
    for f in("Index","Middle","Ring","Pinky"):
        for k in(1,2,3):
            n=f"FK-{f}{k}.{side}"
            if n in pb: pb[n].rotation_mode="XYZ"; pb[n].rotation_euler=(math.radians(deg),0,0)
def belan():
    bpy.context.view_layer.update(); W=rig.matrix_world; h=lambda n:W@pb[n].head
    a=(h("DEF-Index2.R")+h("DEF-Index3.R"))/2; b=(h("DEF-Pinky2.R")+h("DEF-Pinky3.R"))/2; k=h("DEF-Hand.R"); ax=(a-b).normalized(); c=(a+b)/2; pal=(h("DEF-Middle1.R")+k)/2; c=c.lerp(pal,.35)
    prof=[(-.075,.004),(-.070,.010),(-.055,.012),(-.02,.010),(.045,.011),(.052,.021),(.062,.0245),(.14,.0265),(.218,.0245),(.228,.021),(.235,.011),(.28,.011),(.30,.012),(.312,.004)]
    q=ax.to_track_quat("Z","Y"); vs=[];fs=[];N=28
    for z,r in prof:
        for i in range(N): vs.append(c+q@Vector((r*math.cos(2*math.pi*i/N),r*math.sin(2*math.pi*i/N),z)))
    for j in range(len(prof)-1):
        for i in range(N): fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    me=bpy.data.meshes.new("belan"); me.from_pydata(vs,[],fs); o=bpy.data.objects.new("belan",me); s.collection.objects.link(o); put(o,M("belanwood",(.50,.25,.09),.5)); 
    o.parent=rig; o.parent_type="BONE"; o.parent_bone="DEF-Hand.R"; bpy.context.view_layer.update(); B=pb["DEF-Hand.R"]; o.matrix_parent_inverse=(W@B.matrix@Matrix.Translation((0,B.length,0))).inverted()
    return o
def M(n,col,rough=.6,metal=0,emit=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=emit
    return m
def put(o,m,bev=0):
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    if bev: x=o.modifiers.new("b","BEVEL"); x.width=bev; x.segments=3; x.harden_normals=True
    return o
def box(c,d,m,bev=.004): bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=d; bpy.ops.object.transform_apply(location=False,rotation=False); return put(o,m,bev)
def cyl(c,r,h,m,bev=.004,v=40): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=c,vertices=v); return put(bpy.context.object,m,bev)
def kitchen():
    wall=M("wall",(.62,.30,.11),.9); tile=M("tile",(.80,.84,.78),.25); steel=M("steel",(.75,.75,.76),.22,1); top=M("granite",(.045,.05,.05),.18); wood=M("cab",(.20,.075,.035),.45); fl=M("floor",(.36,.17,.09),.35); blk=M("blk",(.02,.02,.02),.4)
    Y=1.35
    box((2.0,0,1.4),(.1,3,2.8),wall,0); box((-2.0,0,1.4),(.1,3,2.8),wall,0)
    box((0,Y+.05,1.4),(5,.1,2.8),wall,0); box((0,0,-.05),(6,6,.1),fl,0)
    for i in range(-9,10):
        for j in range(4): box((i*.20,Y-.008,.98+j*.15),(.193,.016,.143),tile,.004)
    box((0,Y-.3,.88),(4,.62,.05),top,.008); box((0,Y-.27,.43),(4,.5,.84),wood,.004)
    for i in range(-4,5): box((i*.45,Y-.53,.43),(.42,.02,.74),wood,.01); cyl((i*.45+.15,Y-.55,.70),.012,.03,steel)
    box((0,Y-.14,1.72),(3.6,.28,.035),wood,.006)                     # shelf with steel dabbas
    for i,(x,r,h) in enumerate(((-.95,.085,.20),(-.74,.075,.16),(-.55,.095,.24),(.34,.09,.22),(.56,.08,.18),(.77,.10,.25),(1.0,.08,.19),(-1.18,.09,.22))):
        cyl((x,Y-.14,1.74+h/2),r,h,steel,.008); cyl((x,Y-.14,1.74+h+.012),r*1.03,.024,steel,.006); 
    cyl((.62,Y-.32,.995),.125,.17,steel,.02); cyl((.62,Y-.32,1.095),.13,.03,steel,.012); cyl((.62,Y-.32,1.135),.018,.05,blk); box((.80,Y-.36,1.085),(.24,.035,.028),blk,.01)  # pressure cooker
    cyl((.62,Y-.32,.915),.15,.02,blk); 
    for i,c in enumerate(((.75,.25,.02),(.6,.05,.03),(.15,.35,.08),(.8,.55,.1))): cyl((-.35-i*.12,Y-.2,.97),.042,.12,M("jar%d"%i,c,.35),.008); cyl((-.35-i*.12,Y-.2,1.04),.044,.022,steel)
    cal=box((-.12,Y-.012,1.52),(.24,.012,.30),M("paper",(.9,.87,.78),.8),0); box((-.12,Y-.022,1.62),(.24,.012,.09),M("red",(.6,.03,.03),.7),0)
    for i in range(7):
        for j in range(4): box((-.21+i*.03,Y-.022,1.55-j*.04),(.016,.004,.018),blk,0)
def dress(Z,i):           # put the finished cloth on for frame i
    for n in Z.files:
        o=bpy.data.objects[n]
        if o.modifiers.get("A"):
            o.modifiers.clear(); o.vertex_groups.clear(); m=o.modifiers.new("cs","SMOOTH"); m.factor=.5; m.iterations=2; m=o.modifiers.new("so","SOLIDIFY"); m.thickness=.0022; m.offset=1; m=o.modifiers.new("s","SUBSURF"); m.levels=m.render_levels=1
        o.data.vertices.foreach_set("co",Z[n][i]); o.data.update()
def light(loc,at,size,e,col):
    l=bpy.data.lights.new("a","AREA"); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new("a",l); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
def stage(w,h,samples):
    light((-1.7,-1.9,2.4),(0,0,1.4),1.2,105,(1,.86,.70)); light((1.9,-1.7,1.7),(0,0,1.3),1.8,20,(.72,.84,1)); light((.9,1.0,2.5),(0,0,1.45),.6,38,(1,.75,.5)); light((0,.2,2.7),(0,1.3,1.2),2,45,(1,.86,.68))
    w_=bpy.data.worlds.new("w"); s.world=w_; w_.use_nodes=True; b=w_.node_tree.nodes["Background"]; b.inputs[0].default_value=(1,.8,.6,1); b.inputs[1].default_value=.16
    c=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); s.collection.objects.link(c); s.camera=c; c.data.dof.use_dof=True; c.data.dof.aperture_fstop=2.2
    r=s.render; r.engine="CYCLES"; s.cycles.device="CPU"; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.04; r.use_persistent_data=True
    r.use_compositing=False; r.use_sequencer=False; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; s.view_settings.view_transform="AgX"
    try: s.view_settings.look="AgX - Medium High Contrast"
    except Exception as e: print(e)
    return c
def aim(c,frm,at,lens): c.location=frm; c.rotation_euler=(Vector(at)-Vector(frm)).to_track_quat("-Z","Y").to_euler(); c.data.lens=lens; c.data.dof.focus_distance=(Vector(at)-Vector(frm)).length
