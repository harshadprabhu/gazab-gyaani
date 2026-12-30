"""Take the slack out of the voices: usage tight.py OUT.wav (the pieces OUT.wav.<line>.<part>.npy of voice_fun.py). Run it once, then join them with voice_fun.py ... -1 0.
Long pauses inside a line get short, the speech a little quicker and clearer, all voices equally loud."""
import numpy as np,glob,subprocess,tempfile,soundfile as sf,sys
SR=24000; T=tempfile.mkdtemp()
for f in sorted(glob.glob(sys.argv[1]+".*.npy")):
    x=np.load(f).astype(np.float32); n0=len(x)
    sf.write(T+"/i.wav",x,SR); subprocess.run(f"ffmpeg -y -loglevel error -i {T}/i.wav -af highpass=f=85,afftdn=nr=8:nf=-45,atempo=1.07,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=90,treble=g=2.5:f=5500 -ar 24000 -c:a pcm_f32le {T}/o.wav",shell=True,check=True); x,_=sf.read(T+"/o.wav",dtype="float32")
    h=240; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x),h)]); q=e<e.max()*.05; out=[]; i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]==q[i]: j+=1
        s=x[i*h:j*h]; K=(12 if i and j<len(q) else 5)*h
        if q[i] and len(s)>K:
            k=K//2; w=np.linspace(0,1,k,dtype=np.float32); s=np.concatenate([s[:K-k],s[K-k:K]*(1-w)+s[-k:]*w])
            if j==len(q): s=s*np.linspace(1,0,len(s))**2
        out.append(s); i=j
    y=np.concatenate(out); y=y*(.11/np.sqrt(np.mean(y**2))); np.save(f,y); print(f[-8:],round(n0/SR,2),"->",round(len(y)/SR,2))
