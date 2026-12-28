import sys,json; sys.argv=['x','none']; sys.path.insert(0,'/root/studio/v1')
import film as f
c=[]
def q(t,k,db): c.append(dict(t=round(max(0,t),3),type=k,db=db))
q(0,'impact-bass-2',-14)
q(f.EMB[0],'impact-bass-1',-16)
for b in f.B: q(b[1]-.1,'whoosh',-20)
for n,a,b,_ in f.K:
    if n!='stat2' or a>9: q(a,'whoosh-short',-22)
q(f.at(7878,2.5),'ping',-22); q(f.at(7881,3.05),'ping',-22)
q(f.at(7886,3.15),'tick',-18); q(f.at(7887,.6),'tick',-18)
q(f.at(7889,1.32),'impact-bass-1',-15); q(f.at(7891,.95),'pop',-20); q(f.at(7891,2.05),'pop',-20)
json.dump(sorted(c,key=lambda x:x['t']),open(f.E/'sfx_cues.json','w'),indent=1); print(len(c),'ses')
