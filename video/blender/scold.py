# "Paanch minute bola tha na? ... Ab khaana bhi paanch minute mein hi aayega!"
import act,json,math; from act import *
E=json.load(open(act.P+"v1/said.json"))["env"]; N=171
def curve(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return x+(y-x)*u
    return keys[-1][1]
K=dict(
chestY=[(0,-26),(.13,-29),(.44,5),(.62,0),(2.1,0),(2.45,-5),(3.3,5),(4.2,-2),(4.8,-4),(5.7,-3)],
chestX=[(0,4),(.4,-2),(.7,3),(1.6,1),(2.2,0),(2.5,5),(3.0,1),(3.2,6),(3.7,2),(4.1,6),(4.7,-3),(5.7,-2)],
headY=[(0,-32),(.06,-35),(.34,8),(.5,2),(1.3,6),(1.9,4),(2.2,-4),(3.0,5),(3.6,-4),(4.3,2),(4.8,5),(5.7,5)],
headX=[(0,15),(.08,17),(.38,-5),(.58,7),(.78,1),(.95,6),(1.12,0),(1.28,6),(1.6,-3),(2.0,-2),(2.28,3),(2.55,9),(2.85,2),(3.2,10),(3.45,2),(3.8,7),(3.95,1),(4.2,9),(4.6,3),(5.7,5)],
headZ=[(0,0),(.4,3),(1.2,2),(1.6,9),(2.0,9),(2.35,0),(3.1,-5),(4.0,4),(4.75,10),(5.7,11)],
browL=[(0,0),(.34,.012),(.55,-.004),(1.25,0),(1.5,.017),(2.0,.017),(2.25,-.012),(4.35,-.010),(4.72,.018),(5.7,.018)],
browR=[(0,0),(.36,-.012),(2.0,-.010),(2.3,-.015),(4.35,-.013),(4.75,-.006),(5.7,-.006)],
lid=[(0,-.010),(.36,.013),(.9,.002),(1.5,-.002),(2.25,-.007),(3.15,.006),(3.5,-.004),(4.6,-.003),(5.7,-.004)],
low=[(0,0),(2.1,.002),(2.4,.005),(4.4,.004),(4.8,.005),(5.7,.005)],
smile=[(0,0),(.4,-.008),(1.7,-.009),(2.3,-.006),(4.3,-.003),(4.85,.012),(5.7,.013)],
arm=[(0,2),(.4,17),(.58,0),(.8,3),(.93,15),(1.08,0),(1.3,11),(1.45,2),(2.2,6),(2.42,19),(2.58,0),(3.0,20),(3.16,0),(3.6,13),(3.76,0),(4.0,17),(4.16,1),(4.7,4),(4.92,14),(5.05,2),(5.22,14),(5.35,2),(5.7,4)])
BL=(.20,2.06,3.02,4.52)
V={"a":(1,0),"i":(.32,.7),"e":(.52,.5),"o":(.62,-1),"_":(0,0)}
WD=[(.5,.8,"_aa"),(.8,1.08,"_ia"),(1.08,1.36,"_oa"),(1.36,1.72,"aaa"),(2.17,2.41,"aa_"),(2.41,2.81,"aaaa"),(2.81,3.0,"_i"),(3.09,3.4,"_aa"),(3.4,3.65,"_ia"),(3.65,3.93,"_ei"),(3.93,4.62,"aeaa")]
def mouth(t):
    for a,b,s in WD:
        if a<=t<b: return V[s[min(len(s)-1,int((t-a)/(b-a)*len(s)))]]
    return (0,0)
def lips(t):
    o=w=n=0
    for k,q in((-.05,.2),(-.02,.6),(.015,1),(.05,.6),(.08,.2)): m=mouth(t+k); o+=m[0]*q; w+=m[1]*q; n+=q
    c=mouth(t)==(0,0); e=E[max(0,min(len(E)-1,round(t*30)))]; o=o/n*(.5+.5*e)*(.35 if c else 1); return o,w/n
def keys():
    s=act.s; pb=act.pb; arm=[b.name for b in pb if b.name.startswith(("FK-Upperarm","FK-Forearm","FK-Hand"))]
    for n in arm: pb[n].keyframe_insert("rotation_quaternion",frame=-40)
    s.frame_set(-40); arms(); q0=pb["FK-Forearm.R"].rotation_quaternion.copy(); turn("FK-Forearm.R",(1,.25,0),-22); q1=pb["FK-Forearm.R"].rotation_quaternion.copy(); pb["FK-Forearm.R"].rotation_quaternion=q0
    if q0.dot(q1)<0: q1.negate()
    for n in arm: pb[n].keyframe_insert("rotation_quaternion",frame=-15)
    fingers("R",55); fingers("L",18); te=pb["TGT-Eyes"]
    for c in te.constraints: c.mute=True
    R=te.bone.matrix_local; D=math.radians
    Q=lambda x,y,z:Quaternion((0,1,0),D(y))@Quaternion((1,0,0),D(x))@Quaternion((0,0,1),D(z))
    def setq(b,q,f): pb[b].rotation_quaternion=q; pb[b].keyframe_insert("rotation_quaternion",frame=f)
    def setl(b,v,f): pb[b].location=v; pb[b].keyframe_insert("location",frame=f)
    setq("MSTR-Chest",Quaternion(),-15); setq("FK-Head",Quaternion(),-15)
    for f in range(-3,N+1):
        t=max(0,(f-1)/30); g={k:curve(v,t) for k,v in K.items()}; br=math.sin(t*2.1)*.7
        setq("MSTR-Chest",Q(g["chestX"]*.6+br,g["chestY"],0),f); setq("FK-Head",Q(g["headX"],g["headY"]-g["chestY"]*.1,g["headZ"]),f)
        setq("FK-Forearm.R",q0.slerp(q1,g["arm"]/22),f)
        b=max([max(0,1-abs(t-x)/.085) for x in BL]); lid=g["lid"]*(1-b)-.031*b
        for x,sg in(("L",1),("R",-1)):
            setl("ACT-Eyelid_Upper."+x,(0,lid,0),f); setl("ACT-Eyelid_Lower."+x,(0,g["low"]+.004*b,0),f); setl("MSTR-Eyebrow."+x,(-sg*.006*(1 if g["browR"]<-.009 else .3),g["brow"+x],0),f)
            o,w=lips(t); setl("ACT-Lips_Corner."+x,(sg*(.006*w if w>0 else .017*w),g["smile"]*(1.25 if x=="L" else .7)+.004*max(0,w),0),f)
        setq("MSTR-Jaw",Quaternion((1,0,0),D(17*o)),f)
        e=Vector((-.9,-1.4,1.05)).lerp(Vector((.12,-2.2,1.5)),curve([(0,0),(.16,1)],t)); d=(R.to_3x3().inverted()@(e-R.translation)); setl("TGT-Eyes",d,f)
def shot(c,t):
    if t<2.0: u=t/2; aim(c,(.30-.05*u,-2.05+.12*u,1.42),(-.03,0,1.205),50)
    else: u=(t-2)/3.7; u=u*u*(3-2*u); aim(c,(.16-.04*u,-1.68+.26*u,1.47),(-.045,0,1.335+.025*u),56)
    c.data.dof.focus_distance-=.10
