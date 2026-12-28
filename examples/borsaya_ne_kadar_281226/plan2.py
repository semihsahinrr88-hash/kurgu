import json
E='v5/edit/'; e=json.load(open(E+'edl.json')); R=[]; tr=lambda n:E+f'transcripts/IMG_{n}.json'
j=json.load(open(tr(7957))); j['words'][0]['text']='6'; json.dump(j,open(tr(7957),'w'),ensure_ascii=False,indent=1)
def a(n,s,en,b,**k):
    ws=[w['text'] for w in json.load(open(tr(n)))['words'] if s<=w['start']<en]; R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=b,quote=' '.join(ws),reason='',**k))
a(7941,.75,3.50,'HOOK',push=.03); a(7941,3.50,7.29,'KİRA',zoom=1.07); a(7942,.28,3.63,'BİL',push=.03)
a(7943,.32,3.68,'GİDER',zoom=1.06)
a(7944,.34,5.06,'1'); a(7945,.52,3.68,'1b',zoom=1.06)
a(7953,.38,1.30,'2'); a(7957,.47,2.52,'2a',zoom=1.05); a(7953,1.38,5.33,'2b'); a(7953,5.43,7.57,'2c',zoom=1.06)
a(7956,.45,5.31,'3'); a(7951,.67,4.72,'3b',zoom=1.05); a(7952,.83,3.33,'%10',push=.03)
a(7958,.44,3.20,'4',zoom=1.05); a(7958,3.55,7.46,'4b')
a(7959,.16,2.88,'İTİRAZ',zoom=1.06); a(7959,3.28,5.61,'GELİR',zoom=1.06); a(7960,.18,3.89,'GELMEZ',push=.03)
a(7961,.52,3.87,'LAZIM',zoom=1.05); a(7961,3.97,5.95,'EV'); a(7962,.46,2.95,'SORU',push=.03)
e['ranges']=R; e['total_duration_s']=round(sum(r['end']-r['start'] for r in R),2); json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1); print(e['total_duration_s'])
