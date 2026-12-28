import json
E='v3/edit/'; e=json.load(open(E+'edl.json')); R=[]; tr=lambda n:E+f'transcripts/IMG_{n}.json'
def fix(n,d):
    j=json.load(open(tr(n)))
    for w in j['words']:
        if w['text'] in d: w.update(d[w['text']])
    json.dump(j,open(tr(n),'w'),ensure_ascii=False,indent=1)
fix(7911,{'girdi':dict(end=5.14,text='girdi,'),'ama':dict(start=5.64)}); fix(7912,{'olmalı.':dict(end=5.68)}); fix(7917,{'Birincisi,':dict(start=3.17),'bak.':dict(end=2.93)})
fix(7922,{'İkincisi,':dict(start=.15,end=.88),'üçüncüsü,':dict(start=2.85,end=3.6,text='Üçüncüsü,')}); fix(7918,{'Ve':dict(start=3.80,end=3.96)}); fix(7923,{'dene.':dict(end=3.58)}); fix(7925,{'dayanırsın?':dict(end=2.52)})
def a(n,s,en,b,**k):
    ws=[w['text'] for w in json.load(open(tr(n)))['words'] if s<=w['start']<en]; R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=b,quote=' '.join(ws),reason='',**k))
a(7911,.66,2.96,'HOOK',push=.03)
a(7911,3.47,5.26,'SIFIR',zoom=1.06)
a(7911,5.57,7.54,'KİRA',zoom=1.06)
a(7912,.93,5.82,'HESAP',push=.03)
a(7912,6.15,9.37,'12AY',zoom=1.05)
a(7913,.34,2.63,'KİLİT')
a(7914,.0,2.36,'ÇARP',zoom=1.05)
a(7915,.42,4.22,'EKSİ')
a(7915,4.29,6.0,'EKSİ2')
a(7916,.23,2.24,'BEN',zoom=1.06)
a(7916,2.24,5.2,'KİRA2',push=.03)
a(7917,.94,3.05,'ÜÇ')
a(7917,3.05,6.15,'1',zoom=1.05)
a(7922,.08,.95,'2')
a(7918,.46,3.72,'2b')
a(7922,2.80,3.67,'3',zoom=1.05)
a(7918,3.97,5.52,'3b',zoom=1.05)
a(7923,.22,3.72,'HAYIR',push=.04)
a(7924,.35,2.42,'DENE',zoom=1.05)
a(7924,2.83,5.02,'BIRAK',zoom=1.05)
a(7925,.24,2.66,'SORU',push=.03)
e['ranges']=R; e['total_duration_s']=round(sum(r['end']-r['start'] for r in R),2); json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1); print(e['total_duration_s']); [print(i,r['quote']) for i,r in enumerate(R)]
