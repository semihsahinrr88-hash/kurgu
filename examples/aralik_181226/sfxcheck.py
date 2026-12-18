import json,subprocess,sys,numpy as np
E=sys.argv[1]
def aud(f):
    a=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-']); return np.frombuffer(a,np.float32)
fin=aud(f'{E}/final.mp4'); sp=aud(f'{E}/stage2a.mp4')
# match loudness: final was loudnormed; estimate gain from overall RMS ratio
g=np.sqrt((fin[:len(sp)]**2).mean())/np.sqrt((sp**2).mean()); sp=sp*g
cues=json.load(open(f'{E}/sfx_cues_adj.json'))
def env(x,t0,t1):
    s=x[int(t0*16000):int(t1*16000)]; w=320; n=len(s)//w
    return 20*np.log10(np.sqrt((s[:n*w].reshape(n,w)**2).mean(1))+1e-9)
for c in cues:
    t=c["t"]
    if t>len(sp)/16000-0.6: continue
    a=env(fin,t-0.05,t+0.5); b=env(sp,t-0.05,t+0.5); d=(a-b)
    print(f"{t:6.2f} {c['type']:14s} final max {a.max():6.1f} dB  konuşma max {b.max():6.1f} dB  fark {a.max()-b.max():+5.1f}")
