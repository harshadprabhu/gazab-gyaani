# Original upbeat track: 112 bpm, funky bass, claps, hats, bright pluck hook. Generated from scratch.
import numpy as np, soundfile as sf, sys
SR=48000; T=float(sys.argv[2]); N=int(T*SR); bpm=112; beat=60/bpm; step=beat/4
out=np.zeros(N); rng=np.random.default_rng(3)
def add(sig,t0,g=1.0):
    s=int(t0*SR); e=min(N,s+len(sig))
    if s<N: out[s:e]+=g*sig[:e-s]
def env(n,d): return np.exp(-np.arange(n)/SR/d)
def kick():
    n=int(0.3*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(48+110*np.exp(-x*30))*x)*env(n,0.12)
def clap():
    n=int(0.2*SR); return rng.standard_normal(n)*env(n,0.05)*0.6
def hat(open_=False):
    n=int((0.12 if open_ else 0.04)*SR); h=rng.standard_normal(n); h=h-np.convolve(h,np.ones(4)/4,'same'); return h*env(n,0.05 if open_ else 0.012)
def pluck(f,d=0.22):
    n=int(d*SR); x=np.arange(n)/SR; w=np.sign(np.sin(2*np.pi*f*x))*0.4+np.sin(2*np.pi*f*x)
    return w*env(n,0.09)
def bass(f,d):
    n=int(d*SR); x=np.arange(n)/SR; w=np.sin(2*np.pi*f*x)+0.35*np.sin(4*np.pi*f*x)
    return w*np.minimum(1,x/0.005)*env(n,0.25)
# progression Dm - Bb - F - C (bass roots) and hook notes
roots=[73.42,58.27,87.31,65.41]
hook=[[587.3,0,698.5,659.3,0,587.3,523.3,0],[466.2,0,587.3,523.3,0,466.2,440,0],
      [523.3,0,659.3,587.3,0,523.3,440,0],[523.3,0,587.3,659.3,0,698.5,659.3,0]]
nbars=int(T/(beat*4))+1
for b in range(nbars):
    t0=b*beat*4; r=roots[b%4]
    for k in range(4):
        add(kick(),t0+k*beat,0.9)
        if k in (1,3): add(clap(),t0+k*beat,0.55)
    for s16 in range(16):
        add(hat(s16%4==2),t0+s16*step,0.25)
    # syncopated funky bass
    for s16,mul,d in [(0,1,0.3),(3,1,0.12),(6,2,0.12),(8,1,0.3),(11,1.5,0.12),(14,2,0.12)]:
        add(bass(r*mul,d),t0+s16*step,0.55)
    if b>=2:  # hook enters after 2 bars
        for i,f in enumerate(hook[b%4]):
            if f: add(pluck(f),t0+i*beat/2,0.18)
out=np.convolve(out,np.ones(3)/3,'same'); out/=np.abs(out).max()
fl=int(1.5*SR); out[-fl:]*=np.linspace(1,0,fl); out[:int(0.05*SR)]*=np.linspace(0,1,int(0.05*SR))
sf.write(sys.argv[1],out*0.9,SR)
