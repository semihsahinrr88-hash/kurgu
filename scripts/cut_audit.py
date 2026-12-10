"""Kesim denetimi: her range sonunda/başında ses hâlâ konuşma mı? python3 cut_audit.py <edit_dir> [--fix]"""
import json,subprocess,sys
import numpy as np
from pathlib import Path
E=Path(sys.argv[1]); FIX='--fix' in sys.argv
e=json.load(open(E/'edl.json')); SR=16000; cache={}
def aud(n):
    if n not in cache:
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',e['sources'][n],'-vn','-ac','1','-ar',str(SR),'-f','f32le','-'])
        cache[n]=np.frombuffer(raw,np.float32)
    return cache[n]
def db(x,t0,t1):
    a=x[max(0,int(t0*SR)):int(t1*SR)]
    return -120 if len(a)==0 else 20*np.log10(np.sqrt((a**2).mean())+1e-9)
R=e['ranges']; out=[]; t=0
for i,r in enumerate(R):
    x=aud(r['source']); dur=len(x)/SR
    # speech floor: median level of range
    lv=np.percentile([db(x,s,s+0.02) for s in np.arange(r['start'],r['end'],0.02)],70); thr=lv-22
    nxt=R[i+1]['start'] if i+1<len(R) and R[i+1]['source']==r['source'] else dur
    # extend end while frame above thr (with 120ms silence needed)
    end=r['end']; s=end; quiet=0
    while s<min(nxt,end+1.2):
        if db(x,s,s+0.02)<thr: quiet+=0.02
        else: quiet=0
        s+=0.02
        if quiet>=0.12: break
    newend=round(min(s-quiet+0.08,nxt),3)
    prv=R[i-1]['end'] if i>0 and R[i-1]['source']==r['source'] else 0
    st=r['start']; s=st; quiet=0
    while s>max(prv,st-0.8):
        if db(x,s-0.02,s)<thr: quiet+=0.02
        else: quiet=0
        s-=0.02
        if quiet>=0.12: break
    newst=round(max(s+quiet-0.05,prv),3)
    flag=[]
    if newend-r['end']>0.10: flag.append(f"SON +{newend-r['end']:.2f}s")
    if r['start']-newst>0.10: flag.append(f"BAŞ -{r['start']-newst:.2f}s")
    if flag:
        print(f"[{i:02d}] çıkış {t:6.2f}s  {r['source']} {r['start']:.2f}-{r['end']:.2f}  {' · '.join(flag)}")
        if FIX:
            if newend-r['end']>0.10: r['end']=newend
            if r['start']-newst>0.10: r['start']=newst
    t+=r['end']-r['start']
if FIX:
    json.dump(e,open(E/'edl.json','w'),ensure_ascii=False,indent=1); print('düzeltildi')
