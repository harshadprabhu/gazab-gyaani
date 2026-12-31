# Picture of every spoken part (0 to 9 kHz): grey after the last word is noise. usage: sound_picture.py v.wav said.json out.png (times of said.json; for a finished sound first cut .3 s off its start)
import sys,json,numpy as np,subprocess
from PIL import Image,ImageDraw
x=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-i',sys.argv[1],'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32); W=json.load(open(sys.argv[2])); H=[]
for w in W:
    y=np.r_[x[int(w['a']*24000):int((w['b']+.1)*24000)],np.zeros(720)]; k=(len(y)-720)//240; X=np.abs(np.fft.rfft(np.stack([y[i*240:i*240+720]*np.hanning(720) for i in range(k)])))[:,:270]
    z=np.clip((20*np.log10(X+1e-4)+30)/65,0,1).T[::-1]; im=Image.fromarray((z*255).astype('uint8')).resize((k*3,150)); c=Image.new('L',(1750,170),40); c.paste(im,(0,20)); d=ImageDraw.Draw(c); d.text((2,3),f"{w['line']} {w['who']}",fill=255)
    for t in range(0,int((w['b']-w['a'])*4)+1): d.line((t*75,14,t*75,20),fill=255); d.text((t*75+2,8),f"{t/4:g}",fill=160)
    H.append(c)
n=(len(H)+1)//2; o=Image.new('L',(3500,170*n))
for i,c in enumerate(H): o.paste(c,(1750*(i//n),170*(i%n)))
o.save(sys.argv[3])
