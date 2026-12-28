import json,subprocess,numpy as np,sys
E='v5/edit/'; SR=16000
SOZ={
7941:"Bütün paranla hisse aldın, hisse düştü, aynı hafta kira ödemesi geldi, şimdi zararına satıyorsun.",
7942:"Bunu yaşamamak için borsaya ne kadar koyacağını en başından bil.",
7943:"Evinin gideri aylık [elli bin=50.000] lira olsun, [dört=4] basamak var.",
7944:"Birincisi, kenarda [üç yüz binin=300.000'in,] yani [altı=6] aylık ev giderin yoksa borsaya girme.",
7945:"Önce o parayı istediğin gün çekebileceğin bir yerde biriktir.",
7953:"İkincisi, her ay, aynı gün, aynı tutarda bir endeks fonu al. Tek hisse değil, sepet almış ol.",
7957:"[altı=6] ay tamam, o paraya dokunma.",
7956:"Üçüncüsü, birikimin [altı yüz bin=600.000] lirayı, yani bir yıllık giderini geçti.",
7951:"[altı=6] aylık para yine kenarda, fazlasını uzun vadeye koyabilirsin.",
7952:"Tek hisse portföyünün [yüzde onunu=%10'unu] geçmesin.",
7958:"Dördüncüsü, [bir milyon sekiz yüz bini=1.800.000'i] geçtin. Artık tek tek hisse seçebilirsin ama paranın çok küçük bir kısmıyla.",
7959:"Bu kadar beklersem fırsat kaçar diyeceksin, ama fırsat tekrardan gelecek.",
7960:"Kira günü zararına sattığın hissenin parası geri gelmez.",
7961:"Bir iki yıl içerisinde lazım olacak para da borsaya girmez. Ev, araba, düğün parası gibi.",
7962:"Peki sen şu anda kaçıncı basamaktasın?"}
import re,torch,whisperx
m,meta=whisperx.load_align_model(language_code="tr",device="cpu")
ranges=[];src={}
def ada(x):
    n=len(x)//160; d=20*np.log10(np.sqrt((x[:n*160].reshape(n,160)**2).mean(1))+1e-9); on=d>-62; s=[];a=None
    for i,v in enumerate(list(on)+[False]):
        if v and a is None:a=i
        if not v and a is not None:s.append([a/100,i/100]);a=None
    r=[]
    for q in s:
        if r and q[0]-r[-1][1]<.12:r[-1][1]=q[1]
        else:r.append(q)
    return [q for q in r if q[1]-q[0]>.09 and d[int(q[0]*100):int(q[1]*100)].max()>-42]
for k,t in SOZ.items():
    n=f'IMG_{k}'; f=f'/root/studio/v5/raw/{n}.mov'; src[n]=f
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
    isl=ada(x); b0,e0=isl[0][0],isl[-1][1]
    tok=[]  # (gösterim, [kelimeler])
    for g in re.findall(r'\[[^\]]+\][.,?]?|\S+',t):
        if g[0]=='[':
            w,sh=g[1:g.index(']')].split('='); tok.append((sh+g[g.index(']')+1:],w.split()))
        else: tok.append((g,[g]))
    fl=[w for _,ws in tok for w in ws]
    res=whisperx.align([{"start":max(0,b0-.1),"end":min(len(x)/SR,e0+.1),"text":" ".join(fl)}],m,meta,x,"cpu")
    al=[w for s in res['segments'] for w in s['words']]; assert len(al)==len(fl),(k,len(al),len(fl))
    W=[];i=0
    for sh,ws in tok:
        q=al[i:i+len(ws)];i+=len(ws)
        st=[w['start'] for w in q if 'start' in w]; en=[w['end'] for w in q if 'end' in w]
        assert st,(k,sh); W.append(dict(text=sh,type='word',start=round(float(min(st)),3),end=round(float(max(en)),3)))
    # kelime sonunu bir sonraki kelimeye/ada sonuna kadar uzat (rakamlar kısa hizalanıyor)
    for a,b in zip(W,W[1:]): a['end']=round(min(b['start'],max(a['end'],next((q[1] for q in isl if q[0]-.05<=a['start']<q[1]),a['end']))),3)
    W[-1]['end']=round(e0,3)
    json.dump({"words":W,"aligned":"wav2vec2-tr"},open(E+f'transcripts/{n}.json','w'),ensure_ascii=False,indent=1)
    # aralıklar: 0.42 sn üstü sessizlikler 0.26'ya iner (sessizliğin ortasından), uçta 0.07/0.16 pay
    s=max(0,b0-.07)
    for a,b in zip(isl,isl[1:]):
        if b[0]-a[1]>.42: ranges.append((n,s,a[1]+.15)); s=b[0]-.11
    ranges.append((n,s,min(e0+.16,len(x)/SR-.02)))
    print(n,'adalar',isl); print('  ',' '.join(f"{w['text']}@{w['start']:.2f}-{w['end']:.2f}" for w in W))
R=[];t=0
for n,s,e in ranges:
    ws=[w['text'] for w in json.load(open(E+f'transcripts/{n}.json'))['words'] if s<=w['start']<e]
    r=dict(source=n,start=round(s,3),end=round(e,3),beat='',quote=' '.join(ws),reason=''); R.append(r)
    print(f"[{len(R)-1:02d}] {t:6.2f}-{t+e-s:6.2f} {n} {s:.2f}-{e:.2f} | {r['quote']}"); t+=e-s
g=f"lut3d=file=/root/studio/luts/match_b10.cube"
json.dump(dict(version=1,sources=src,ranges=R,grade=g,overlays=[],total_duration_s=round(t,2)),open(E+'edl.json','w'),ensure_ascii=False,indent=1)
