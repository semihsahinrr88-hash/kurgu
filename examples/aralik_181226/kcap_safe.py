import subprocess,sys,numpy as np
f=sys.argv[1]
raw=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-vf','fps=4,alphaextract,scale=540:960','-f','rawvideo','-pix_fmt','gray','-'])
a=np.frombuffer(raw,np.uint8).reshape(-1,960,540); worst={'bottom':9e9,'right':9e9,'left':9e9}; bad=[]
for i,fr in enumerate(a):
    m=fr>8
    if not m.any(): continue
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    b=(960-ys.max())*2; r=(540-xs.max())*2; l=xs.min()*2; low=ys.max()*2>960
    worst['bottom']=min(worst['bottom'],b); worst['left']=min(worst['left'],l)
    if low: worst['right']=min(worst['right'],r)
    if b<420 or l<60 or (low and r<120): bad.append((i/4,b,l,r))
print(worst, 'ihlal:',bad[:10])
