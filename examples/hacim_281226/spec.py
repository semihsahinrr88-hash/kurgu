import json
D='/root/studio/v4/edit/s2/'; edl=json.load(open('/root/studio/v4/edit/edl.json'))['ranges']; off=json.load(open('/root/studio/v4/edit/offs.json')); O=off['offs']
def A(n,t):
    for i,r in enumerate(edl):
        if r['source']==f'IMG_{n}' and r['start']-.01<=t<r['end']+.01: return O[i]+t-r['start']
    raise SystemExit((n,t))
S0,S1,END=O[3],O[10],off['end']
def T(b): return lambda n,t: round(max(.05,A(n,t)-b),3)
def y(t,m,x,yy,boy,renk="lacivert",**k): return dict(tip="yazi",t=t,metin=m,x=x,y=yy,boy=boy,renk=renk,**k)
def kart(t,x,yy,w,h,renk,**k): return dict(tip="kart",t=t,x=x,y=yy,w=w,h=h,renk=renk,**k)
h=T(0)
hook=[kart(h(7926,1.22),90,235,900,250,"gri",cam=True), y(h(7926,1.40),"herkesin güvendiği kural",540,310,68), y(h(7926,3.0),"sisteme ekledim",540,410,62,"sari"),
 dict(tip="temizle",t=O[1]+.02),
 kart(O[1]+.05,90,235,900,250,"gri",cam=True), y(h(7926,4.23),"kâr",330,360,130,"yesil"), dict(tip="ok",t=h(7926,4.95),bas=[455,362],uc=[590,362],bukum=0,renk="lacivert",kalinlik=8), y(h(7926,5.15),"zarar",765,360,130,"kirmizi"),
 dict(tip="temizle",t=O[2]+.02),
 kart(h(7927,2.0),90,235,900,250,"altin",cam=True), y(h(7927,2.35),"“hacimle gelen yükseliş",540,310,68), y(h(7927,3.5),"güvenilirdir”",540,410,72,"sari")]
json.dump(dict(mod="video",ogeler=hook),open(D+'hook.json','w'),ensure_ascii=False,indent=1)
t=T(S0); b=lambda n,s:t(n,s)
P2=round(O[4]-S0,3); P3=round(O[8]-S0,3)
t1=[y(.55,"elimdeki test",540,275,66,"sari"),
 kart(b(7928,3.1),90,345,430,230,"mavi"), y(b(7928,3.23),"29",305,430,140), dict(tip="not",t=b(7928,3.73),metin="hisse",x=305,y=530,boy=50),
 kart(b(7928,6.0),560,345,430,230,"altin"), y(b(7928,6.16),"277",775,430,140), dict(tip="not",t=b(7928,7.08),metin="işlem",x=775,y=530,boy=50),
 y(b(7928,4.40),"gerçek borsa verisi",540,665,62,"yesil"),
 dict(tip="temizle",t=P2),
 y(b(7929,.33),"her işlemde riske atılan",540,300,66,"sari",bit=b(7929,2.84)), y(b(7929,.87),"1.000 TL",540,460,170,bit=b(7929,2.84)),
 dict(tip="not",t=b(7929,2.9),metin="her işlemde 1.000 TL risk",x=540,y=265,boy=54),
 y(b(7929,2.94),"100 işlemde ortalama",540,352,66,"sari"),
 dict(tip="sayac",t=b(7929,4.0),deger=18000,yeni=-20000,yeni_t=b(7931,1.77),x=540,y=485,boy=160),
 kart(b(7930,.72),120,600,840,120,"altin",baslik="+ hacim şartı",baslik_boy=62,baslik_h=120),
 dict(tip="not",t=b(7930,2.08),metin="hacim onaylamıyorsa işlem yok",x=540,y=770,boy=50),
 dict(tip="temizle",t=P3),
 y(b(7932,.22),"şans mıydı?",540,275,76,"sari"),
 kart(b(7932,1.75),90,345,430,210,"gri",baslik="1. dönem",baslik_boy=50,baslik_h=78), kart(b(7932,2.02),560,345,430,210,"gri",baslik="2. dönem",baslik_boy=50,baslik_h=78),
 y(b(7932,2.97),"zarar",305,487,88,"kirmizi"), y(b(7932,3.45),"zarar",775,487,88,"kirmizi"),
 y(b(7936,.78),"benim sistemim, bu dönem",540,650,58), y(b(7936,2.81),"başka sistemde farklı çıkabilir",540,742,54,"mavi")]
json.dump(dict(mod="tahta",giris="kucul",cikis="buyu",kisi=dict(olcek=.64),ogeler=t1),open(D+'tahta1.json','w'),ensure_ascii=False,indent=1)
t=T(S1)
son=[kart(.15,90,235,900,250,"gri",cam=True), y(t(7937,.85),"hacim patladı",540,310,76), y(t(7937,1.81),"hisseye atlama",540,410,68,"kirmizi"),
 dict(tip="temizle",t=round(O[11]-S1+.02,3)),
 kart(round(O[11]-S1+.06,3),90,235,900,250,"yesil",cam=True), y(t(7938,.80),"önce KAP'ı aç",540,310,76,"yesil"), y(t(7938,1.9),"hacmi artıran haber var mı?",540,410,60),
 dict(tip="temizle",t=round(O[12]-S1+.02,3)),
 kart(round(O[12]-S1+.08,3),90,235,900,250,"altin",cam=True), y(t(7939,.88),"sen hacme bakıyor musun?",540,315,68,"sari"),
 dict(tip="not",t=t(7939,1.2),metin="geçmiş veri, komisyon hariç",x=540,y=395,boy=42), dict(tip="not",t=t(7939,1.4),metin="yatırım tavsiyesi değildir",x=540,y=445,boy=42)]
json.dump(dict(mod="video",ogeler=son),open(D+'son.json','w'),ensure_ascii=False,indent=1)
print(f"H 0 {S0:.3f}\nT {S0:.3f} {S1-S0:.3f}\nS {S1:.3f} {END-S1:.3f}")
