import sys,json; sys.argv=['x','none']; sys.path.insert(0,'/root/studio/v2')
import film as f
A=f.at; c=[]
def q(t,k,db): c.append(dict(t=round(max(0,t),3),type=k,db=db))
q(0,'impact-bass-2',-14)
q(f.WORDS[0][0],'click-soft',-18); q(f.WORDS[1][0],'impact-bass-1',-16)
for b in f.B: q(b[1]-.1,'whoosh',-20)
for n,a,b,_ in f.K: q(a,'whoosh-short',-22)
q(A(7895,2.85),'tick',-18); q(A(7899,1.4),'ping',-24)
for n,t in ((7901,2.75),(7902,4.17),(7903,3.86)): q(A(n,t),'pop',-19)
q(A(7903,7.03),'impact-bass-1',-15); q(A(7904,2.55),'tick',-18); q(A(7907,2.87),'tick',-18)
q(A(7908,1.0),'pop',-20); q(A(7908,2.2),'pop',-20)
json.dump(sorted(c,key=lambda x:x['t']),open(f.E/'sfx_cues.json','w'),indent=1); print(len(c),'ses')
