import json
E='v6/edit/'; e=json.load(open(E+'edl.json')); R=[]; tr=lambda n:E+f'transcripts/IMG_{n}.json'
j=json.load(open(tr(7967)))
for w in j['words']:
    if w['text']=='Bugün': w['start']=2.70
    if w['text']=='bakmak.': w['end']=2.12
    if w['text']=='En': w['start']=4.34
    if w['text']=='çok.': w['end']=4.06
json.dump(j,open(tr(7967),'w'),ensure_ascii=False,indent=1)
def a(n,s,en,b,**k):
    ws=[w['text'] for w in json.load(open(tr(n)))['words'] if s<=w['start']<en]; R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=b,quote=' '.join(ws),reason='',**k))
a(7963,1.24,4.14,'HOOK'); a(7963,4.40,8.64,'BİNLERCE',zoom=1.05); a(7964,.34,2.54,'3 HATA')
a(7966,.43,2.55,'1'); a(7966,2.88,7.71,'KURUM'); a(7967,.44,2.27,'2'); a(7967,2.59,5.97,'5 GÜN')
a(7968,.28,2.57,'3'); a(7968,2.79,5.71,'T+2'); a(7969,.14,3.94,'GÜNLER')
a(7970,.46,1.59,'YİNE BAK'); a(7971,.68,3.47,'GÖSTERİR'); a(7971,3.66,5.92,'SÖYLEMEZ')
a(7972,.30,2.57,'ALMA',zoom=1.05); a(7973,.21,3.31,'SORU')
e['ranges']=R; e['total_duration_s']=round(sum(r['end']-r['start'] for r in R),2); json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1); print(e['total_duration_s'])
for r in R: print(r['source'],r['quote'])
