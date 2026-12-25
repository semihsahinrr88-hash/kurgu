import json
D='/root/studio/destek/edit/s2/'
def y(t,m,x,yy,boy,renk="lacivert",**k): return dict(tip="yazi",t=t,metin=m,x=x,y=yy,boy=boy,renk=renk,**k)
def kart(t,x,yy,w,h,renk,**k): return dict(tip="kart",t=t,x=x,y=yy,w=w,h=h,renk=renk,**k)
hook=[kart(.2,90,235,900,290,"gri",cam=True),
 y(.35,"stopun çalıştı",130,320,70,"kirmizi",hiza="l"), y(2.25,"hisse yukarı gitti",130,430,64,"yesil",hiza="l"),
 dict(tip="seviye",x=640,y=290,w=310,h=190,boy=34,fiyat=[[0,46],[.22,43],[.34,44.2],[.52,39.6],[1,48]],
  asama=[dict(t=.3,son=3,sure=.8),dict(t=2.25,son=4,sure=1.1,renk="yesil")],seviye=dict(fiyat=40.5,t=.25,metin="stop"),alt=38,ust=48),
 dict(tip="temizle",t=3.65),
 kart(3.95,90,235,900,290,"gri",cam=True),
 y(4.02,"şanssızlık",540,315,72,ustu_t=5.45), y(6.0,"stopun herkesle aynı yerde",540,435,70,"sari",alti="sari",alti_t=7.0)]
json.dump(dict(mod="video",ogeler=hook),open(D+'hook.json','w'),ensure_ascii=False,indent=1)
B=275
t1=[y(1.05,"3 kez 40'a indi, 3'ünde de döndü",540,B,60,bit=4.4),
 y(4.6,"bunu herkes gördü",470,B,66,"sari",bit=6.35), dict(tip="ikon",t=5.1,ad="kisiler",x=800,y=B,boyut=110,renk="sari",bit=6.35),
 y(6.5,"40'tan al, stopu hemen altına koy",540,B,60,bit=11.1),
 y(13.1,"stoplar satışa dönüşüyor",540,B,66,"kirmizi",bit=16.5), y(16.65,"satış satışı çağırıyor",540,B,66,"kirmizi",bit=20.3),
 y(20.85,"bazen de geri dönüyor",540,B,66,"yesil",bit=22.95), y(23.15,"sen sattın, hisse sensiz gidiyor",540,B,62,bit=25.7),
 dict(tip="seviye",t=.4,x=90,y=370,w=880,h=400,boy=44,
  fiyat=[[0,46],[.09,40.2],[.2,44.6],[.31,40.2],[.43,44.2],[.55,40.2],[.65,42.6],[.73,39.2],[.81,37.4],[.86,35.8],[1,44.5]],
  asama=[dict(t=.95,son=6,sure=2.6),dict(t=11.9,son=7,sure=.8,renk="kirmizi"),dict(t=16.7,son=8,sure=1.0,renk="kirmizi"),dict(t=19.4,son=9,sure=.45,renk="kirmizi"),dict(t=21.9,son=10,sure=1.3,renk="yesil")],
  seviye=dict(fiyat=40,t=1.4,metin="destek 40"),
  stoplar=dict(fiyatlar=[39.1,38.2,39.1,38.2],t=7.7,zamanlar=[7.7,8.85,10.05,10.4],metinler=["39,90","39,50","stop","stop"],patla_t=13.7),alt=35.3,ust=46.5),
 dict(tip="not",t=23.2,metin="burada sattın",x=330,y=725,boy=48,renk="kirmizi"), dict(tip="ok",t=23.55,bas=[465,722],uc=[722,636],bukum=.15,renk="kirmizi",kalinlik=5),
 dict(tip="temizle",t=25.75),
 y(25.9,"peki ne yapacaksın?",540,290,76,"sari"),
 kart(26.9,120,400,840,150,"yesil"), dict(tip="ok",t=27.45,bas=[190,430],uc=[190,522],bukum=0,renk="yesil"), y(27.0,"stopunu biraz aşağı koy",560,475,66),
 kart(28.2,120,590,840,150,"altin"), dict(tip="ikon",t=28.35,ad="hesap_makinesi",x=195,y=665,boyut=90,renk="sari"), y(28.25,"lotunu küçült",560,665,66),
 dict(tip="temizle",t=29.6),
 y(29.75,"alış 40 TL",540,262,58),
 kart(30.05,70,325,450,390,"kirmizi",baslik_h=110), y(32.1,"stop 39,50",295,380,62), y(30.15,"2.000 lot",295,500,88),
 dict(tip="not",t=33.3,metin="lot başı 0,50 TL",x=295,y=585,boy=44), y(35.0,"kayıp 1.000 TL",295,658,58,"kirmizi"),
 kart(36.05,560,325,450,390,"yesil",baslik_h=110), y(36.45,"stop 39",785,380,62), y(37.9,"1.000 lot",785,500,88),
 dict(tip="not",t=37.2,metin="lot başı 1 TL",x=785,y=585,boy=44), y(38.75,"kayıp 1.000 TL",785,658,58,"kirmizi"),
 y(39.5,"kayıp aynı,",400,785,72,"sari"), y(41.2,"yerin farklı",700,785,72,"yesil")]
json.dump(dict(mod="tahta",ogeler=t1),open(D+'tahta1.json','w'),ensure_ascii=False,indent=1)
son=[kart(.3,90,235,900,260,"gri",cam=True), y(.37,"senin stopunu alıp",540,315,66,"kirmizi"), y(1.0,"yukarı giden hisse oldu mu?",540,420,66,"yesil"),
 dict(tip="temizle",t=3.55),
 kart(5.0,90,235,900,230,"altin",cam=True,baslik="kaç lot alman gerekiyor?",alt="sıradaki videoda",alt_t=7.2,baslik_boy=68,alt_boy=48,baslik_h=230),
 dict(tip="not",t=5.2,metin="yatırım tavsiyesi değildir",x=540,y=500,boy=32,renk="lacivert",kontur="koyu")]
json.dump(dict(mod="video",ogeler=son),open(D+'son.json','w'),ensure_ascii=False,indent=1)
# hesap bölümü ayrı segment (kafa kadraja daha yakın): sınır = klip geçişi 38.05
C=38.05-8.517
A=[o for o in t1 if o["t"]<29.55]; Bx=[]
for o in t1:
    if o["t"]>=29.7:
        o=dict(o); o["t"]=round(max(.08,o["t"]-C),3); Bx.append(o)
json.dump(dict(mod="tahta",giris="kucul",cikis="kesme",ogeler=A),open(D+'tahta1.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(mod="tahta",giris="kesme",cikis="buyu",kisi=dict(olcek=.64),ogeler=Bx),open(D+'tahta2.json','w'),ensure_ascii=False,indent=1)
for n in ('tahta1','tahta2'):
    d=json.load(open(D+n+'.json')); d.setdefault('kisi',{})['koltuk_sil']=True; json.dump(d,open(D+n+'.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(mod="video",ogeler=son[:3]),open(D+'soru.json','w'),ensure_ascii=False,indent=1)
K=54.983-51.133
json.dump(dict(mod="video",ogeler=[kart(5.0-K,90,235,900,265,"altin",cam=True,baslik="kaç lot alman gerekiyor?",alt="sıradaki videoda",alt_t=7.2-K,baslik_boy=68,alt_boy=46,baslik_h=195),
 dict(tip="not",t=5.3-K,metin="yatırım tavsiyesi değildir",x=540,y=464,boy=36)]),open(D+'kapanis.json','w'),ensure_ascii=False,indent=1)
