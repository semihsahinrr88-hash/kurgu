import json
D='/root/studio/v6/edit/s2/'; edl=json.load(open('/root/studio/v6/edit/edl.json'))['ranges']; off=json.load(open('/root/studio/v6/edit/offs.json')); O=off['offs']
def A(n,t):
    for i,r in enumerate(edl):
        if r['source']==f'IMG_{n}' and r['start']-.01<=t<r['end']+.01: return O[i]+t-r['start']
    raise SystemExit((n,t))
S0,S1,END=O[3],O[13],off['end']
def T(b): return lambda n,t: round(max(.05,A(n,t)-b-.08),3)
def y(t,m,x,yy,boy,renk="lacivert",**k): return dict(tip="yazi",t=t,metin=m,x=x,y=yy,boy=boy,renk=renk,**k)
def kart(t,x,yy,w,h,renk,**k): return dict(tip="kart",t=t,x=x,y=yy,w=w,h=h,renk=renk,**k)
def nt(t,m,x,yy,boy,**k): return dict(tip="not",t=t,metin=m,x=x,y=yy,boy=boy,**k)
def sil(t): return dict(tip="temizle",t=round(t,3))
def ok(t,a,b,renk="lacivert",**k): return dict(tip="ok",t=t,bas=a,uc=b,bukum=k.pop('bukum',0),renk=renk,kalinlik=8,**k)
def dump(n,**k): json.dump(k,open(D+n,'w'),ensure_ascii=False,indent=1)
C=lambda t,r,h=250: kart(round(t,3),90,235,900,h,r,cam=True)
h=T(0)
dump('hook.json',mod="video",ogeler=[C(.12,"gri"), y(.2,"“büyük kurum topluyor”",540,310,70), y(h(7963,3.53),"sen de aldın",540,410,66,"sari"),
 sil(O[1]+.02), C(O[1]+.05,"mavi"), y(h(7963,5.16),"o kurumun arkasında",540,310,62), y(h(7963,7.12),"binlerce kişi",540,408,92,"sari"),
 sil(O[2]+.02), C(O[2]+.05,"altin"), y(O[2]+.1,"takasa bakarken",540,310,62), y(h(7964,1.5),"3 hata",540,408,104,"kirmizi")])
b=T(S0); P=lambda i:O[i]-S0
kis=[dict(tip="ikon",t=round(b(7966,4.95)+.16*i,3),ad="kisi",x=205+168*i,y=655,boyut=125,renk="lacivert") for i in range(5)]
t1=[y(b(7966,1.16) if b(7966,1.16)>.5 else .5,"1. kurumu tek kişi sanmak",540,275,70,"sari"),
 kart(b(7966,3.02),240,345,600,150,"mavi"), y(b(7966,4.07),"aracı kurum",540,420,84),
 ok(b(7966,4.80),[540,508],[540,578],"mavi")]+kis+[nt(b(7966,5.49),"binlerce müşteri",300,775,52), y(b(7966,6.35),"aynı gün aldı",755,775,58,"yesil"),
 sil(P(5)+.02), y(b(7967,.83),"2. tek güne bakmak",540,275,70,"sari"),
 kart(b(7967,2.70),90,345,430,200,"yesil",baslik="bugün",baslik_boy=48,baslik_h=74), y(b(7967,2.94),"aldı",305,480,84,"yesil"),
 kart(b(7967,3.22),560,345,430,200,"kirmizi",baslik="yarın",baslik_boy=48,baslik_h=74), y(b(7967,3.44),"sattı",775,480,84,"kirmizi"),
 y(b(7967,4.34),"en az 5 güne bak",540,625,70)]
t1+=[kart(round(b(7967,4.67)+.12*i,3),110+175*i,690,150,100,"altin",baslik=f"{i+1}. gün",baslik_boy=42,baslik_h=100) for i in range(5)]
t1+=[sil(P(7)+.02), y(b(7968,.91),"3. verinin geç geldiğini unutmak",540,275,64,"sari"),
 kart(b(7968,2.92),90,345,330,190,"yesil"), y(b(7968,3.18),"aldın",255,440,84,"yesil"),
 kart(b(7968,4.06),660,345,330,190,"mavi"), y(b(7968,4.10),"takasta",825,440,76,"mavi"),
 ok(b(7968,4.55),[440,462],[642,462]), nt(b(7968,4.60),"2 iş günü",540,415,50),
 y(b(7969,.65),"çarşamba",825,595,66,"mavi"), nt(b(7969,1.39),"gördüğün değişim",825,665,46),
 y(b(7969,2.62),"pazartesi",255,595,66,"yesil"), nt(b(7969,3.05),"asıl işlem",255,665,46),
 sil(P(10)+.02), y(round(P(10)+.12,3),"takasa yine bak",540,275,76,"sari"),
 kart(b(7971,1.13),90,345,900,175,"yesil",baslik="gösterir",baslik_boy=46,baslik_h=70), y(b(7971,1.61),"hisse hangi kurumda duruyor",540,468,62),
 kart(b(7971,4.0),90,560,900,175,"kirmizi",baslik="söylemez",baslik_boy=46,baslik_h=70), y(b(7971,4.12),"kim, neden aldı",540,683,66)]
dump('tahta1.json',mod="tahta",giris="kucul",cikis="buyu",kisi=dict(olcek=.64),ogeler=t1)
t=T(S1); Q=round(O[14]-S1,3)
dump('son.json',mod="video",ogeler=[C(.12,"kirmizi"), y(.2,"sırf takas için",540,310,72), y(t(7972,1.72),"hisse alma",540,410,84,"kirmizi"),
 sil(Q+.02), kart(round(Q+.06,3),90,226,900,322,"altin",cam=True), y(round(Q+.14,3),"sen hangisini yapıyordun?",540,268,58,"sari"),
 y(round(Q+.55,3),"1. tek kişi sanmak",150,340,50,hiza="l"), y(round(Q+.85,3),"2. tek güne bakmak",150,402,50,hiza="l"), y(round(Q+1.15,3),"3. gecikmeyi unutmak",150,464,50,hiza="l"),
 nt(round(Q+.35,3),"yatırım tavsiyesi değildir",540,516,34)])
print(f"{S0:.3f} {S1:.3f} {END:.3f}")
