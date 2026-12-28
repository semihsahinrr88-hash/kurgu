import json
E='v2/edit/'; e=json.load(open(E+'edl.json')); R=[]
def tr(n): return E+f'transcripts/IMG_{n}.json'
for n,end in ((7894,3.63),(7901,3.81)):
    j=json.load(open(tr(n))); j['words'][-1]['end']=end
    json.dump(j,open(tr(n),'w'),ensure_ascii=False,indent=1)
j=json.load(open(tr(7901))); [w.update(start=2.12) for w in j['words'] if w['text']=='100']; json.dump(j,open(tr(7901),'w'),ensure_ascii=False,indent=1)
def a(n,s,en,b,**k):
    ws=[w['text'] for w in json.load(open(tr(n)))['words'] if s<=w['start']<en]; R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=b,quote=' '.join(ws),reason='',**k))
a(7893,.51,4.45,'HOOK',push=.04)
a(7894,.57,3.78,'SONUÇ',zoom=1.07)
a(7895,.32,3.67,'KURULUM')
a(7898,.15,3.65,'BİR',zoom=1.05)
a(7899,.32,4.44,'BİR2',push=.03)
a(7901,.0,1.85,'İKİ',zoom=1.07)
a(7901,2.02,3.96,'İKİ1',zoom=1.07)
a(7902,.62,5.21,'İKİ2')
a(7903,.38,1.60,'İKİ3',zoom=1.06)
a(7903,1.99,5.03,'İKİ3B',zoom=1.06)
a(7903,5.03,7.83,'ZİRVE',push=.03)
a(7904,.06,2.30,'AMA',zoom=1.08)
a(7904,2.30,4.46,'AMA2')
a(7905,.33,3.84,'KARŞI',zoom=1.06)
a(7906,.39,4.21,'UYARI',push=.04)
a(7907,.49,4.25,'PLAN',zoom=1.06)
a(7908,.27,3.15,'SORU',push=.03)
e['ranges']=R; e['total_duration_s']=round(sum(r['end']-r['start'] for r in R),2)
json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1); print(e['total_duration_s'])
