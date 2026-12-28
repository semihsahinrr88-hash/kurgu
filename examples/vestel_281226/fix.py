import json
p='v1/edit/edl.json'; e=json.load(open(p)); Z={1:1.07,3:1.06,5:1.08,7:1.06,9:1.07,12:1.08}
for i,r in enumerate(e['ranges']):
    r.pop('zoom',None)
    if i in Z: r['zoom']=Z[i]
    if i==11: r['push']=.02
json.dump(e,open(p,'w'),ensure_ascii=False,indent=1)
