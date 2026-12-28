import sys,json; sys.argv=['x','none']; sys.path.insert(0,'/root/studio/v5')
import film as f
A=f.at; c=[]
def q(t,k,db): c.append(dict(t=round(max(0,t),3),type=k,db=db))
q(0,'impact-bass-2',-14); q(f.WORDS[0][0],'impact-bass-1',-16); q(f.B[0][1]-.1,'whoosh',-20)
for b in f.B[1:]: q(b[1],'click-soft',-20)
for n,a,b,_ in f.K: q(a,'whoosh-short',-22)
q(A(7943,1.9),'ping',-23)
for n,t in ((7944,4.16),(7953,1.6),(7951,2.65),(7958,4.0),(7959,4.05)): q(A(n,t),'tick',-17)
q(A(7960,2.97),'impact-bass-1',-20)
for k in range(4): q(A(7962,1.25)+.13*k,'pop',-22)
json.dump(sorted(c,key=lambda x:x['t']),open(f.E/'sfx_cues.json','w'),indent=1); print(len(c),'ses')
