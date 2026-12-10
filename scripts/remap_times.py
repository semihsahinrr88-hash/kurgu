"""edl_old.json → edl.json değişince spec/sfx/embed zamanlarını kaydır. python3 remap_times.py <edit_dir>"""
import json,sys,glob
from pathlib import Path
E=Path(sys.argv[1])
o=json.load(open(E/'edl_old.json'))['ranges']; n=json.load(open(E/'edl.json'))['ranges']
def eo(R):
    out=[];t=0
    for r in R: out.append(t); t+=r['end']-r['start']
    return out
eo_o,eo_n=eo(o),eo(n)
def m(t):
    i=max(k for k in range(len(o)) if eo_o[k]<=t+1e-6)
    src=o[i]['start']+t-eo_o[i]
    return round(eo_n[i]+src-n[i]['start'],3)
for p in glob.glob(str(E/'specs/*.json')):
    s=json.load(open(p))
    if 'win' in s:
        a,d=s['win']; b=m(a+d); a2=m(a); s['win']=[a2,round(b-a2,3)]
    if isinstance(s.get('start'),(int,float)): s['start']=m(s['start'])
    json.dump(s,open(p,'w'),ensure_ascii=False,indent=1)
c=json.load(open(E/'sfx_cues.json'))
for x in c: x['t']=m(x['t'])
json.dump(c,open(E/'sfx_cues.json','w'),indent=1)
ep=json.load(open(E/'embed_plan.json')); a,d=ep['win']; a2=m(a); ep['win']=[a2,round(m(a+d)-a2,3)]
json.dump(ep,open(E/'embed_plan.json','w'),ensure_ascii=False)
print('kaydırıldı; örnek 90.0 ->',m(90.0) if eo_o[-1]>90 else m(50.0))
