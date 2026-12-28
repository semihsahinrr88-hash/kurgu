import json
E='v1/edit/'; e=json.load(open(E+'edl.json'))
R=[]
def a(n,s,en,beat,why,**k):
    ws=[w['text'] for w in json.load(open(E+f'transcripts/IMG_{n}.json'))['words'] if s<=w['start']<en]
    R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=beat,quote=' '.join(ws),reason=why,**k))
a(7879,1.16,3.48,'HOOK','açılış',push=.05)
a(7879,3.48,7.15,'VURGU','%90',zoom=1.10)
a(7878,.84,7.59,'RAKAM','184 / 165',push=.03)
a(7881,.24,5.30,'RAKAM','6,3 milyar',zoom=1.08)
a(7884,.52,4.34,'YORUM','coştu diyenler',push=.03)
a(7885,.34,2.75,'AMA','bir kere',zoom=1.12)
a(7885,2.75,5.53,'YIL','gelecek sene yok')
a(7886,.02,3.07,'DERS','iki şeye bak',zoom=1.08)
a(7886,3.07,6.65,'SORU1','nereye gidiyor')
a(7887,.46,2.51,'SORU2','seneye de?',zoom=1.10)
a(7888,.29,3.34,'DENGE','faiz yükü',push=.03)
a(7888,3.34,7.95,'ASIL','asıl iş',zoom=1.08)
a(7889,.35,3.14,'CEVAP','esas faaliyet',zoom=1.14)
a(7891,.10,3.21,'SORU','yorum sorusu',push=.03)
for n,end in ((7881,5.19),(7886,6.50),(7889,2.99),(7891,3.06)):
    f=E+f'transcripts/IMG_{n}.json'; j=json.load(open(f)); j['words'][-1]['end']=end; json.dump(j,open(f,'w'),ensure_ascii=False,indent=1)
e['ranges']=R; e['sources']={f'IMG_{k}':f'/root/studio/v1/raw/IMG_{k}.mov' for k in (7878,7879,7881,7884,7885,7886,7887,7888,7889,7891)}
t=0
for i,r in enumerate(R): print(i,round(t,2),r['quote'][:70]); t+=r['end']-r['start']
e['total_duration_s']=round(t,2); print(t); json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1)
