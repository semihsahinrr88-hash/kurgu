import json,subprocess,numpy as np,sys
v=sys.argv[1]; e=json.load(open(f'{v}/edit/edl.json')); cache={}
def aud(s):
    if s not in cache:
        a=subprocess.run(['ffmpeg','-v','error','-i',f'/root/raw/{s}.mov','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
        cache[s]=np.frombuffer(a,np.float32)
    return cache[s]
def db(x,t): s=x[int(t*16000):int((t+0.05)*16000)]; return 20*np.log10(np.sqrt((s**2).mean())+1e-9) if len(s) else -99
rs=e['ranges']
for i,r in enumerate(rs):
    x=aud(r['source']); t=r['end']; nxt=rs[i+1] if i+1<len(rs) else None
    same=nxt and nxt['source']==r['source']; lim=(nxt['start'] if same else len(x)/16000)
    # extend while speech energy continues (allow gaps <0.15s)
    q=t; quiet=0
    while q<lim-0.05:
        if db(x,q)>-42: quiet=0; last=q+0.05
        else: quiet+=0.05
        if quiet>=0.2: break
        q+=0.05
    new=locals().get('last',t); 
    if new>t+0.12: print(v,i,r['source'],'end',t,'->',round(new+0.06,2),'|',r.get('quote','')[-30:])
    if 'last' in dir(): del last
