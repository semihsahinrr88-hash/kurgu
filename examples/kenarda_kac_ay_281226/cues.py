import sys,json; sys.argv=['x','none']; sys.path.insert(0,'/root/studio/v3')
import film as f
A=f.at; c=[]
def q(t,k,db): c.append(dict(t=round(max(0,t),3),type=k,db=db))
q(0,'impact-bass-2',-14); q(f.WORDS[0][0],'impact-bass-1',-16)
for b in f.B: q(b[1]-.1,'whoosh',-20)
for n,a,b,_ in f.K: q(a,'whoosh-short',-22)
q(A(7911,4.28),'tick',-18); q(A(7912,4.2),'ping',-22); q(A(7915,3.15),'impact-bass-1',-20)
for n,t in ((7917,3.3),(7922,.2),(7922,2.9),(7924,.6),(7924,2.95),(7924,4.2)): q(A(n,t),'tick',-17)
q(A(7925,1.45),'pop',-20); q(A(7925,1.9),'pop',-20)
json.dump(sorted(c,key=lambda x:x['t']),open(f.E/'sfx_cues.json','w'),indent=1); print(len(c),'ses')
