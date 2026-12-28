import json
E='v4/edit/'; e=json.load(open(E+'edl.json')); R=[]; tr=lambda n:E+f'transcripts/IMG_{n}.json'
for n,end in ((7931,3.37),(7932,4.09)):
    j=json.load(open(tr(n))); j['words'][-1]['end']=end; json.dump(j,open(tr(n),'w'),ensure_ascii=False,indent=1)
def a(n,s,en,b,**k):
    ws=[w['text'] for w in json.load(open(tr(n)))['words'] if s<=w['start']<en]; R.append(dict(source=f'IMG_{n}',start=s,end=en,beat=b,quote=' '.join(ws),reason='',**k))
a(7926,.60,4.15,'HOOK',push=.03); a(7926,4.15,6.08,'ZARAR',zoom=1.06); a(7927,.66,4.34,'KURAL')
a(7928,2.78,8.53,'TEST'); a(7929,.08,2.60,'RİSK'); a(7929,2.82,6.41,'KÂR'); a(7930,.27,4.13,'ŞART'); a(7931,.21,3.53,'DÖNÜŞ')
a(7932,.09,4.25,'DÖNEM'); a(7936,.63,4.94,'KAYIT')
a(7937,.49,2.76,'AMA',zoom=1.06); a(7938,.50,3.69,'KAP',push=.03); a(7939,.33,3.15,'SORU',zoom=1.05)
e['ranges']=R; e['total_duration_s']=round(sum(r['end']-r['start'] for r in R),2); json.dump(e,open(E+'edl.json','w'),ensure_ascii=False,indent=1); print(e['total_duration_s'])
