"""STANDART BANT KARTLARI (28.12.2026, Semih onayladı: "yeni stili de kaydet, Stüdyo 1 böyle devam etsin").
Buzlu koyu cam, tek ışık yönü (sol üst), piksel altı akıcı hareket: kart hafif eğik gelir, yayla oturur, içerik sırayla yükselir, rakam sayar.
Kart içinde kutu/rozet yok; ince çizgi ve tek baskın rakam var. fx.py'ye kayıtlı; at/at2 saniyeleri kart başına göredir.
  deal2  başlık + değer · stat2 tek rakam · bol2 para bölüşümü (tek çubuk) · yil2 bir kerelik gelir (dolu/boş yıl)
  soru2  iki soru, söylenen parlar · asil2 iki satır karşılaştırma, ikincisi "?" ile bekler · oy2 kapanış sorusu
  stock_card2 hisseler + mini çizgi (spark GERÇEK veri) · bars2 dev sonuç + iki ince çubuk
Yeni kart: Glass'tan türet, height() + content(c,d,t) yaz. Yazı çakışmasını --still ile kontrol et.
"""
import math, numpy as np, cv2
from PIL import Image, ImageDraw
from fx import fx, Base, font, ramp, out3, inout3, hexrgb
S=2; WH=(255,255,255); MU=(166,184,187); UP=(74,214,142); DN=(255,112,108); AC=(53,194,210)
def T(d,x,y,s,f,sz,col,a=1.0,right=False,clip=None):
    """y = taban çizgisi; clip: yazı bu çizginin altından yükselir"""
    F=font(f,int(sz*S)); d.text((x*S,y*S),s,font=F,fill=col+(int(255*max(0,min(1,a))),),anchor="rs" if right else "ls",features=["tnum"])
    return F.getlength(s,features=["tnum"])/S
def rise(t,t0,d=.45):
    p=ramp(t,t0,d); e=1-(1-p)**4; return e,(1-e)*22
def spring(t,f=2.1,z=.72):
    if t<=0: return 0.
    w=2*math.pi*f; wd=w*math.sqrt(1-z*z)
    return 1-math.exp(-z*w*t)*(math.cos(wd*t)+z*w/wd*math.sin(wd*t))
def tri(d,x,y,s,up,col,a):
    p=[(x,y),(x+s,y),(x+s/2,y-s*.86)] if up else [(x,y-s*.86),(x+s,y-s*.86),(x+s/2,y)]
    d.polygon([(a_*S,b*S) for a_,b in p],fill=col+(int(255*a),))
def poly(c,pts,col,w,a):
    if len(pts)<2 or a<=0: return
    L=np.zeros((c.height,c.width),np.uint8); q=np.round(np.array(pts)*S*16).astype(np.int32).reshape(-1,1,2)
    cv2.polylines(L,[q],False,255,int(w*S),cv2.LINE_AA,4)
    im=Image.new("RGBA",c.size,col+(0,)); im.putalpha(Image.fromarray((L*a).astype(np.uint8))); c.alpha_composite(im)
class Glass(Base):
    R=30
    def setup(self):
        self.w=int(self.g("w",960)); self.h=self.height(); w,h=self.w,self.h
        m=Image.new("L",(w*S,h*S),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],self.R*S,fill=255)
        self.m=np.asarray(m,np.float32)/255
        yy,xx=np.mgrid[0:h*S,0:w*S].astype(np.float32); yy/=h*S; xx/=w*S
        l=np.clip(1-(xx*.55+yy*1.1),0,1)[...,None]          # ışık sol üstten
        self.tint=np.array([13,27,31],np.float32)+l*np.array([16,28,32],np.float32)
        self.tint+=np.random.default_rng(3).normal(0,1.6,(h*S,w*S,1)).astype(np.float32)
        e=cv2.erode(self.m,np.ones((3,3)),iterations=1); edge=np.clip(self.m-e,0,1)
        self.edge=edge*(.16+.75*np.clip(1-(xx*.5+yy*1.5),0,1)); self.xx,self.yy=xx,yy
        P=self.P=110; a=np.zeros((h+2*P,w+2*P),np.float32); a[P:-P,P:-P]=cv2.resize(self.m,(w,h),interpolation=cv2.INTER_AREA)
        self.sh=np.clip(.34*cv2.GaussianBlur(a,(0,0),34)+.22*cv2.GaussianBlur(a,(0,0),8),0,1)
    def frame(self,i,t,img,mk):
        w,h=self.w,self.h; s=1. if self.g("devam") else spring(t-.03); q=0. if self.g("kal") else inout3(ramp(t,self.dur-.26,.26))
        op=(1. if self.g("devam") else min(1,ramp(t,.03,.16)))*(1-q)   # devam/kal: aynı kart kesintisiz sürer (ardışık basamaklar)
        if op<=.003: return img.copy()
        x=self.g("x",60); y=self.g("y",225)
        sc=(.93+.07*s)*(1+.004*t)*(1-.03*q); rx=(1-s)*.30
        cx=x+w/2+2.5*math.sin(t*.9); cy=y+h/2+(1-s)*46-14*q+1.5*math.sin(t*1.3)
        def quad(p):
            o=[]
            for px,py in ((-w/2-p,-h/2-p),(w/2+p,-h/2-p),(w/2+p,h/2+p),(-w/2-p,h/2+p)):
                z=1400/(1400-py*math.sin(rx)); o.append((cx+px*sc*z,cy+py*math.cos(rx)*sc*z))
            return np.float32(o)
        H,W=img.shape[:2]
        def warp(a,p):
            hh,ww=a.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),quad(p))
            return cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_LINEAR)
        out=img*(1-warp(np.roll(self.sh,16,0),self.P)[...,None]*op)
        c=Image.new("RGBA",(w*S,h*S),(0,0,0,0)); self.content(c,ImageDraw.Draw(c),t)
        a=np.asarray(c,np.float32); al=a[...,3:]/255
        A=.86; prem=self.tint*A*(1-al)+a[...,:3]*al; cov=A*(1-al[...,0])+al[...,0]
        sweep=np.exp(-((self.xx+self.yy*.25-(-.3+1.7*ramp(t,.25,.9)))/.09)**2)
        e=(self.edge*(1+1.1*sweep))[...,None]; prem=prem*(1-e)+255*e; cov=cov*(1-e[...,0])+e[...,0]
        lay=warp(np.dstack([prem*self.m[...,None],cov*self.m,self.m]),0)
        sm=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); bl=cv2.resize(cv2.GaussianBlur(sm,(0,0),9),(W,H))
        mm=lay[...,4:5]; g=out*(1-mm)+bl*(mm-lay[...,3:4])+lay[...,:3]
        return out*(1-op)+g*op
@fx("stock_card2","v2 sektör kartı; tickers[{code,change,spark:[gerçek veri]}]")
class Stock2(Glass):
    def height(self): return 390
    def content(self,c,d,t):
        w=self.w
        e,o=rise(t,.14); T(d,44,60+o,self.g("eyebrow",""),"semi",28,MU,e)
        e,o=rise(t,.19); T(d,42,132+o,self.g("title",""),"xb",70,WH,e)
        e,o=rise(t,.30); b=self.g("badge","").rsplit(" ",1); T(d,w-44,60+o,b[0],"semi",28,MU,e,True); T(d,w-44,132+o,b[1],"bold",56,WH,e,True)
        L=(w-88)*out3(ramp(t,.28,.5)); d.rectangle([44*S,166*S,(44+L)*S,166*S+2],fill=WH+(44,))
        tk=self.g("tickers"); n=len(tk); cw=(w-88)/n
        for k,it in enumerate(tk):
            t0=.38+.09*k; x=44+k*cw+(32 if k else 0); e,o=rise(t,t0)
            if k: d.rectangle([(x-32)*S,196*S,(x-32)*S+2,(196+150*e)*S],fill=WH+(36,))
            v=float(it["change"].replace(",",".")); up=v>=0; col=UP if up else DN
            T(d,x,222+o,it["code"],"bold",32,WH,e)
            p=out3(ramp(t,t0+.05,.7)); tri(d,x+1,271+o,20,up,col,e)
            T(d,x+30,274+o,"%"+f"{abs(v)*p:.1f}".replace(".",","),"bold",42,col,e)
            sp=np.array(it["spark"],float); sp=(sp-sp.min())/(np.ptp(sp) or 1); ww=cw-64
            X=np.linspace(0,1,90); Y=np.interp(X,np.linspace(0,1,len(sp)),sp); Y=np.convolve(np.pad(Y,4,"edge"),np.hanning(11)[1:-1]/np.hanning(11).sum(),"valid")
            m=max(1,int(90*inout3(ramp(t,t0+.12,.85)))); pts=[(x+a*ww,348-b*42) for a,b in zip(X[:m],Y[:m])]
            poly(c,pts,col,3.2,.95*e)
            if m>2: r=5.5; px,py=pts[-1]; ImageDraw.Draw(c).ellipse([(px-r)*S,(py-r)*S,(px+r)*S,(py+r)*S],fill=col+(255,))
@fx("bars2","v2 kıyas: solda dev sonuç, sağda ince çubuklar")
class Bars2(Glass):
    def height(self): return 350
    def content(self,c,d,t):
        w=self.w; rows=self.g("rows"); at=self.g("at"); mx=max(float(r["num"]) for r in rows)
        e,o=rise(t,.14); T(d,44,62+o,self.g("eyebrow",""),"semi",28,MU,e)
        X=400; bw=w-44-X
        for k,r in enumerate(rows):
            y=116+126*k; e,o=rise(t,at[k]-.1); p=1-(1-ramp(t,at[k],.8))**4; mu=r.get("muted")
            T(d,X,y+o,r["label"],"semi",28,MU,e); T(d,w-44,y+o,"%"+str(round(r["num"]*p)),"xb",46,(205,216,218) if mu else WH,e,True)
            d.rounded_rectangle([X*S,(y+22)*S,(X+bw)*S,(y+36)*S],7*S,fill=WH+(int(26*e),))
            L=bw*r["num"]/mx*p
            if L>14: d.rounded_rectangle([X*S,(y+22)*S,(X+L)*S,(y+36)*S],7*S,fill=((128,146,150) if mu else AC)+(255,))
        t0=float(self.g("badge_at",1.45)); e,o=rise(t,t0,.4); b=self.g("badge").split(" ",1)
        ww=T(d,38,254+o,b[0],"black",190,WH,e); T(d,38+ww+14,254+o,b[1],"bold",52,AC,e)
        e,o=rise(t,t0+.1,.4); T(d,46,300+o,"fark","semi",28,MU,e)

# ── 28.12.2026: Vestel/Togg kurgusuyla gelen v2 kartlar (at/… hepsi kart başına göre sn) ──
def rr(d,x0,y0,x1,y1,r,fill=None,outline=None,width=1):
    if x1-x0>1: d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],min(r,(x1-x0)/2)*S,fill=fill,outline=outline,width=width)
def L(s,f,sz): return font(f,int(sz*S)).getlength(s,features=["tnum"])/S
def tr1(v): return f"{v:.1f}".replace(".",",")
@fx("deal2","v2 başlık kartı: eyebrow, title, value, note")
class Deal2(Glass):
    def height(self): return 184
    def content(self,c,d,t):
        w=self.w; e,o=rise(t,.12); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        e,o=rise(t,.18); T(d,42,136+o,self.g("title",""),"xb",56,WH,e)
        e,o=rise(t,.28); T(d,w-44,136+o,self.g("value",""),"black",92,AC,e,True)
@fx("stat2","v2 tek rakam: eyebrow, num, dec, sign, unit, note, at, col(up|down|white)")
class Stat2(Glass):
    def height(self): return 240
    def content(self,c,d,t):
        w=self.w; at=self.g("at",.2); col={"up":UP,"down":DN,"white":WH}[self.g("col","white")]
        e,o=rise(t,.12); T(d,44,62+o,self.g("eyebrow",""),"semi",28,MU,e)
        e,o=rise(t,at-.1); p=1-(1-ramp(t,at,.8))**4; v=self.g("num")*p; s=self.g("sign","")+(tr1(v) if self.g("dec",0) else f"{round(v):,}".replace(",","."))
        ww=T(d,40,190+o,s,"black",140,col,e); T(d,40+ww+18,190+o,self.g("unit",""),"bold",48,WH,e)
        if self.g("note"): e,o=rise(t,at+.3); T(d,w-44,62+o,self.g("note"),"semi",28,MU,e,True)
@fx("bol2","v2 bölüşüm: tek çubuk ikiye ayrılır. eyebrow, frac, left{value,label}, right{value,label}, at, at2")
class Bol2(Glass):
    def height(self): return 300
    def content(self,c,d,t):
        w=self.w; X0,X1=44,w-44; f=self.g("frac"); at,a2=self.g("at"),self.g("at2",self.g("at")+.6)
        e,o=rise(t,.12); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        l,r=self.g("left"),self.g("right"); e,o=rise(t,at-.05); T(d,42,146+o,l["value"],"black",68,WH,e)
        e2,o2=rise(t,a2); T(d,X1,146+o2,r["value"],"bold",46,(205,216,218),e2,True)
        g=out3(ramp(t,.2,.5)); cut=X0+(X1-X0)*f; rr(d,X0,176,X0+(X1-X0)*g,204,14,fill=WH+(46,))
        p=1-(1-ramp(t,at,.9))**4; rr(d,X0,176,X0+(cut-X0-5)*p,204,14,fill=AC+(255,))
        T(d,44,252+o,l["label"],"semi",28,MU,e); T(d,X1,252+o2,r["label"],"semi",28,MU,e2,True)
@fx("yil2","v2 bir kerelik gelir: sol yıl dolu sütun, sağ yıl boş kesikli. eyebrow, y1,v1,y2,v2, at, at2")
class Yil2(Glass):
    def height(self): return 340
    def content(self,c,d,t):
        w=self.w; m=w/2; a1,a2=self.g("at"),self.g("at2")
        e,o=rise(t,.12); T(d,44,62+o,self.g("eyebrow",""),"semi",28,MU,e)
        base=296; H=196
        d.rectangle([44*S,base*S,(44+(w-88)*out3(ramp(t,.15,.5)))*S,base*S+2],fill=WH+(70,))
        e,o=rise(t,a1-.1); p=1-(1-ramp(t,a1,.8))**4; h=H*p
        if h>24: rr(d,52,base-h,172,base-1,12,fill=AC+(255,)); d.rectangle([52*S,(base-12)*S,172*S,(base-1)*S],fill=AC+(255,))
        T(d,198,196+o,self.g("y1"),"semi",30,MU,e); T(d,196,248+o,self.g("v1"),"xb",42,WH,e); T(d,198,284+o,self.g("n1",""),"semi",26,MU,e)
        e,o=rise(t,a2); X=m+42
        if e>0:
            y0=base-H; seg=[((X,base),(X,y0)),((X,y0),(X+120,y0)),((X+120,y0),(X+120,base))]; tot=2*H+120; go=tot*inout3(ramp(t,a2,.7)); pos=0
            for (ax,ay),(bx,by) in seg:
                n=math.hypot(bx-ax,by-ay); k=0
                while k<n:
                    if pos+k<go:
                        q=min(k+9,n); d.line([((ax+(bx-ax)*k/n)*S,(ay+(by-ay)*k/n)*S),((ax+(bx-ax)*q/n)*S,(ay+(by-ay)*q/n)*S)],fill=(190,204,206,220),width=5)
                    k+=17
                pos+=n
        T(d,X+146,196+o,self.g("y2"),"semi",30,MU,e); T(d,X+144,248+o,self.g("v2"),"xb",42,WH,e); T(d,X+146,284+o,self.g("n2",""),"semi",26,MU,e)
@fx("soru2","v2 iki soru: eyebrow, items[2], at[2]; söylenen soru parlar")
class Soru2(Glass):
    def height(self): return 296 if len(self.g("items"))<3 else (280 if self.g("dar") else 340)
    def content(self,c,d,t):
        w=self.w; at=self.g("at"); e,o=rise(t,.12); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        d.rectangle([44*S,92*S,(44+(w-88)*out3(ramp(t,.2,.5)))*S,92*S+2],fill=WH+(44,))
        for k,s in enumerate(self.g("items")):
            y=(160+92*k) if len(self.g("items"))<3 else ((138+56*k) if self.g("dar") else (154+72*k)); e,o=rise(t,.25+.1*k); on=ramp(t,at[k],.25); off=ramp(t,at[k+1],.25) if k+1<len(at) else 0
            q=on*(1-.5*off); a=e*(.38+.62*q); n=str(k+1)
            col=tuple(int(MU[i]+(AC[i]-MU[i])*q) for i in range(3)); z=.8 if self.g("dar") else 1; T(d,46,y+o,n,"black",56*z,col,a); T(d,112,y-3+o,s,"xb",46*z,WH,a)
@fx("asil2","v2 bir kerelik ↔ asıl iş. rows[2]{label,sub,num,sign,col}, at[2]; ikinci satır at'e kadar '?' durur")
class Asil2(Glass):
    def height(self): return 312
    def content(self,c,d,t):
        w=self.w; at=self.g("at"); C_={"up":UP,"down":DN,"white":WH}
        for k,r in enumerate(self.g("rows")):
            y=82+146*k; e,o=rise(t,.14+.14*k)
            if k: d.rectangle([44*S,156*S,(44+(w-88)*out3(ramp(t,.25,.5)))*S,156*S+2],fill=WH+(44,))
            T(d,44,y+o,r["label"],"xb",42,WH,e); T(d,45,y+40+o,r["sub"],"semi",26,MU,e)
            if t<at[k]: 
                if r.get("wait"): T(d,w-44,y+24+o,"?","black",84,MU,e,True)
                continue
            p=1-(1-ramp(t,at[k],.8))**4; e2,o2=rise(t,at[k]-.02,.35); u="milyar TL"
            ux=L(u,"bold",30); T(d,w-44,y+22+o2,u,"bold",30,WH,e2,True); T(d,w-44-ux-14,y+22+o2,r["sign"]+tr1(r["num"]*p),"black",80,C_[r["col"]],e2,True)
@fx("oy2","v2 kapanış sorusu: eyebrow, a, b, note, at[2]")
class Oy2(Glass):
    def height(self): return 290
    def content(self,c,d,t):
        w=self.w; at=self.g("at"); e,o=rise(t,.12); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        bw=(w-88-24)/2
        for k,s in enumerate((self.g("a"),self.g("b"))):
            q=spring(t-at[k],2.4,.75); e,_=rise(t,at[k],.3)
            if t<at[k]: continue
            x=44+k*(bw+24); y=94+(1-q)*20; rr(d,x,y,x+bw,y+100,22,fill=(AC if k==0 else (236,241,242))+(int(255*e),))
            tw=L(s,"xb",42); T(d,x+(bw-tw)/2,y+65,s,"xb",42,(14,32,37),e)
        e,o=rise(t,at[1]+.25); T(d,44,246+o,self.g("note",""),"semi",26,MU,e)

# ── 28.12.2026: "iki kişi aynı hisse" kurgusuyla gelen kartlar ──
def nk(v): return f"{int(round(v)):,}".replace(",",".")
def key(t,ks,ease=inout3):
    """ks=[(t,değer,geçiş_sn)...]: t'de o değere doğru geçer"""
    v=ks[0][1]
    for t0,x,d in ks[1:]: v+= (x-v)*ease(ramp(t,t0,d))
    return v
def dash(d,a,b,go,col,w=5,on=9,step=17):
    n=math.hypot(b[0]-a[0],b[1]-a[1]); k=0
    while k<min(n,go):
        q=min(k+on,n,go); f=lambda u:((a[0]+(b[0]-a[0])*u/n)*S,(a[1]+(b[1]-a[1])*u/n)*S); d.line([f(k),f(q)],fill=col,width=w); k+=step
@fx("fiyat2","v2 fiyat çizgisi. eyebrow, pts[(x0-1,fiyat)], at[] (her noktaya varış), unit, label (rakam yerine yazı)")
class Fiyat2(Glass):
    def height(self): return 300
    def content(self,c,d,t):
        w=self.w; P=self.g("pts"); at=self.g("at"); e,o=rise(t,.1); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        X0,X1,Y0,Y1=48,(620 if not self.g("label") else 560),258,104; mx=max(p[1] for p in P); mn=min(p[1] for p in P)
        pos=lambda p:(X0+(X1-X0)*p[0],Y0-(Y0-Y1)*(p[1]-mn)/((mx-mn) or 1))
        pts=[pos(P[0])]; val=P[0][1]; down=False
        for k in range(1,len(P)):
            d0=max(.15,at[k]-at[k-1]) if k>1 else max(.15,min(.7,at[k]-.3)); u=inout3(ramp(t,at[k]-d0,d0))
            if u<=0: break
            a,b=pos(P[k-1]),pos(P[k])
            for q in np.linspace(0,u,max(2,int(40*u)))[1:]:
                pts.append((a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*inout3(q)))
            val=P[k-1][1]+(P[k][1]-P[k-1][1])*inout3(u); down=P[k][1]<P[k-1][1] if P[k][1]!=P[k-1][1] else down
        col=DN if down else (UP if val>=P[0][1] and len(pts)>2 and max(at)<t+.8 else AC)
        if len(pts)>1: poly(c,pts,col,5,e)
        D=ImageDraw.Draw(c); px,py=pts[-1]; D.ellipse([(px-10)*S,(py-10)*S,(px+10)*S,(py+10)*S],fill=col+(int(255*e),))
        if self.g("label"):
            e2,o2=rise(t,float(self.g("label_at",at[-1]-.35))); T(d,w-44,196+o2,self.g("label"),"xb",48,WH,e2,True)
        else:
            u=self.g("unit","TL"); ux=L(u,"bold",40); T(D,w-44,206+o,u,"bold",40,WH,e,True); T(D,w-44-ux-14,206+o,nk(val),"black",104,WH if not down else DN,e,True)
@fx("cift2","v2 iki değer yan yana. a{label,value,unit}, b{...}, at[2]")
class Cift2(Glass):
    def height(self): return 210
    def content(self,c,d,t):
        w=self.w; at=self.g("at"); d.rectangle([560*S,46*S,560*S+2,(46+118*out3(ramp(t,.15,.4)))*S],fill=WH+(40,))
        for k,(x,q) in enumerate(((44,self.g("a")),(600,self.g("b")))):
            e,o=rise(t,.12+.06*k); T(d,x,68+o,q["label"],"semi",28,MU,e); e,o=rise(t,at[k]-.08); p=1-(1-ramp(t,at[k]-.05,.7))**4
            col={"up":UP,"down":DN,"white":WH}[q.get("col","white")]
            if isinstance(q["value"],str): T(d,x-2,158+o,q["value"],"black",q.get("size",62),col,e); continue
            ww=T(d,x-2,158+o,nk(q["value"]*p),"black",82,col,e); T(d,x+ww+12,158+o,q["unit"],"bold",36,WH,e)
@fx("deger2","v2 canlı hesap: lot × fiyat. eyebrow, lot, fiyat=[(t,fiyat,sn)...], at_lot, son (t: sonuç parlar)")
class Deger2(Glass):
    def height(self): return 290
    def content(self,c,d,t):
        w=self.w; lot=self.g("lot"); base=self.g("fiyat")[0][1]; f=key(t,self.g("fiyat")); e,o=rise(t,.12)
        T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e); e1,o1=rise(t,self.g("at_lot",.2)); T(d,w-44,66+o1,f"{lot} lot","xb",40,WH,e1,True)
        d.rectangle([44*S,92*S,(44+(w-88)*out3(ramp(t,.2,.5)))*S,92*S+2],fill=WH+(44,))
        r=f/base; col=WH if r>.985 else DN
        e,o=rise(t,.3); T(d,44,142+o,"Hisse","semi",28,MU,e); ww=T(d,42,216+o,nk(f),"black",72,col,e); T(d,42+ww+10,216+o,"TL","bold",34,WH,e)
        e,o=rise(t,.4); T(d,w-44,142+o,"Parası","semi",28,MU,e,True); ux=L("TL","bold",34); T(d,w-44,216+o,"TL","bold",34,WH,e,True); T(d,w-44-ux-10,216+o,nk(lot*f),"black",72,col,e,True)
        rr(d,44,244,w-44,256,6,fill=WH+(int(36*e),)); rr(d,44,244,44+(w-88)*r*out3(ramp(t,.4,.6)),256,6,fill=(AC if col==WH else DN)+(255,))
@fx("alim2","v2 bölerek alım: eyebrow, alim[{fiyat,lot}], at[] (alım anı), at_lot (toplam lot), at2 (toplam TL), son_fiyat")
class Alim2(Glass):
    def height(self): return 372
    def content(self,c,d,t):
        w=self.w; A=self.g("alim"); at=self.g("at"); n=len(A); cw=(w-88)/n; mx=max(a["lot"] for a in A); B=232; e,o=rise(t,.12)
        T(d,44,62+o,self.g("eyebrow",""),"semi",28,MU,e); d.rectangle([44*S,262*S,(44+(w-88)*out3(ramp(t,.2,.5)))*S,262*S+2],fill=WH+(50,)); lot=0
        for k,a in enumerate(A):
            x=44+k*cw; e0,o0=rise(t,.25+.08*k); on=ramp(t,at[k],.2); H=118*a["lot"]/mx; h=H*(1-(1-ramp(t,at[k],.7))**4)
            rr(d,x,B-H,x+74,B,10,fill=WH+(int(24*e0),)); rr(d,x,B-h,x+74,B,10,fill=(AC if a["fiyat"]>=A[0]["fiyat"] else UP)+(255,)) if h>6 else None
            T(d,x+94,B-50+o0,f'{a["fiyat"]} TL',"xb",38,WH,e0*(.45+.55*on)); e1,o1=rise(t,at[k]+.1); T(d,x+94,B-8+o1,f'{a["lot"]} lot',"bold",32,MU,e1); lot+=a["lot"]*out3(ramp(t,at[k],.6))
        e,o=rise(t,.35); ww=T(d,42,338+o,nk(lot),"black",62,WH,e); T(d,42+ww+12,338+o,"lot","bold",32,WH,e)
        t2=self.g("at2"); e,o=rise(t,t2-.06); p=1-(1-ramp(t,t2-.05,.7))**4; ux=L("TL","bold",34); T(d,w-44,338+o,"TL","bold",34,WH,e,True); T(d,w-44-ux-10,338+o,nk(lot*self.g("son_fiyat")*p),"black",62,UP,e,True)
@fx("catal2","v2 iki yol: çizgi düşer, sonra ikiye ayrılır. eyebrow, a, b (metin), at[2]")
class Catal2(Glass):
    def height(self): return 300
    def content(self,c,d,t):
        w=self.w; a1,a2=self.g("at"); e,o=rise(t,.1); T(d,44,64+o,self.g("eyebrow",""),"semi",28,MU,e)
        A,M,U,V=(50,120),(210,198),(390,116),(390,262); u=inout3(ramp(t,.15,.5)); poly(c,[A,(A[0]+(M[0]-A[0])*u,A[1]+(M[1]-A[1])*u)],(205,216,218),5,e)
        for (E_,col,t0,s,y) in ((U,UP,a1,self.g("a"),130),(V,DN,a2,self.g("b"),246)):
            D=ImageDraw.Draw(c); dash(D,M,E_,math.hypot(E_[0]-M[0],E_[1]-M[1])*ramp(t,.45,.4),(150,168,172,150))
            q=inout3(ramp(t,t0,.5)); 
            if q>0: poly(c,[M,(M[0]+(E_[0]-M[0])*q,M[1]+(E_[1]-M[1])*q)],col,6,1); D=ImageDraw.Draw(c); x,yy=M[0]+(E_[0]-M[0])*q,M[1]+(E_[1]-M[1])*q; D.ellipse([(x-10)*S,(yy-10)*S,(x+10)*S,(yy+10)*S],fill=col+(255,))
            e2,o2=rise(t,.5); T(D,430,y+o2,s,"xb",38,col if t>=t0 else MU,e2*(.4+.6*ramp(t,t0,.25)))

# ── 28.12.2026: "Kenarda kaç ay" kurgusu (baş yukarıdayken kart en fazla ~285 px) ──
@fx("carp2","v2 çarpım: a × n = sonuç, altta n kutucuk dolar. label_a,a,label_s,n,birim, at[2] (a, sonuç), at2 (kutular), sure")
class Carp2(Glass):
    def height(self): return 276
    def content(self,c,d,t):
        w=self.w; a1,a3=self.g("at"); n=self.g("n"); a=self.g("a")
        e,o=rise(t,.12); T(d,44,62+o,self.g("label_a"),"semi",28,MU,e); e,o=rise(t,a1-.08); p=1-(1-ramp(t,a1-.05,.7))**4; ww=T(d,42,146+o,nk(a*p),"black",72,WH,e); T(d,42+ww+10,146+o,"TL","bold",32,WH,e)
        e,o=rise(t,a3-.1); T(d,w-44,62+o,self.g("label_s"),"semi",28,MU,e,True); ux=L("TL","bold",32); p=1-(1-ramp(t,a3-.05,.7))**4; T(d,w-44,146+o,"TL","bold",32,WH,e,True); T(d,w-44-ux-10,146+o,nk(a*n*p),"black",72,AC,e,True)
        a2=self.g("at2"); g=(w-88)/n; e,_=rise(t,.35); f=n*ramp(t,a2,self.g("sure",1.6))
        for k in range(n):
            x=44+k*g; rr(d,x+3,178,x+g-3,206,8,fill=WH+(int(34*e),)); q=max(0,min(1,f-k))
            if q>.05: rr(d,x+3,178,x+3+(g-6)*q,206,8,fill=AC+(255,))
        e,o=rise(t,a2-.1); T(d,44,248+o,self.g("not"),"semi",28,MU,e)
@fx("eksi2","v2 ilk aylar: sıfır çizgisinin altına inen sütunlar; 1. katman iş gideri, 2. katman ev gideri. eyebrow,l1,l2,at[2]")
class Eksi2(Glass):
    def height(self): return 276
    def content(self,c,d,t):
        w=self.w; a1,a2=self.g("at"); e,o=rise(t,.12); T(d,44,62+o,self.g("eyebrow"),"semi",28,MU,e); Z=96; n=6; X0=44; cw=74
        d.rectangle([44*S,Z*S,(44+500*out3(ramp(t,.15,.5)))*S,Z*S+3],fill=WH+(120,)); T(d,44+500+14,Z+9,"0 TL","bold",26,MU,rise(t,.4)[0])
        for k in range(n):
            x=X0+6+k*(cw+9); h1=(74-7*k)*(1-(1-ramp(t,a1+.07*k,.55))**4); h2=66*(1-(1-ramp(t,a2+.06*k,.55))**4)
            if h1>3: rr(d,x,Z+6,x+cw,Z+6+h1,8,fill=DN+(255,))
            if h2>3: rr(d,x,Z+10+h1,x+cw,Z+10+h1+h2,8,fill=(196,150,96,255))
        for y,l,t0,col in ((172,self.g("l1"),a1,DN),(232,self.g("l2"),a2,(222,176,120))):
            e,o=rise(t,t0); rr(d,w-318,y-24,w-294,y,6,fill=col+(int(255*e),)); T(d,w-280,y+o,l,"xb",36,WH,e)
@fx("adim2","v2 üç adım yan yana, sırayla yanar. eyebrow, items[3], at[3]")
class Adim2(Glass):
    def height(self): return 210
    def content(self,c,d,t):
        w=self.w; A=self.g("items"); at=self.g("at"); n=len(A); g=(w-88)/n; e,o=rise(t,.12); T(d,44,60+o,self.g("eyebrow"),"semi",28,MU,e)
        for k,s in enumerate(A):
            x=44+k*g; on=inout3(ramp(t,at[k],.35)); rr(d,x,88,x+g-14,98,5,fill=WH+(36,))
            if on>.02: rr(d,x,88,x+(g-14)*on,98,5,fill=(UP if k==n-1 else AC)+(255,))
            e,o=rise(t,.25+.08*k); T(d,x,160+o,s,"xb",min(38,min(38*(g-30)/L(z,"xb",38) for z in A)),WH,e*(.4+.6*on))

@fx("basamak2","v2 merdiven: n basamak, k aktif. k, ust (eşik), alt (koşul), eylem [satırlar], at[] (eşik, eylem1, eylem2..), renk, devam/kal (kesintisiz geçiş)")
class Basamak2(Glass):
    def height(self): return 316
    def content(self,c,d,t):
        w=self.w; k=int(self.g("k")); at=self.g("at"); bw,gp,B=74,8,272; dv=self.g("devam")
        for i in range(4):
            x=44+i*(bw+gp); h=52+44*i; rr(d,x,B-h,x+bw,B,10,fill=WH+(30,))
            if i<k-1: rr(d,x,B-h,x+bw,B,10,fill=(38,104,114,255))
            if i==k-1:
                q=1-(1-ramp(t,.05 if dv else .3,.5))**4
                if h*q>8: rr(d,x,B-h*q,x+bw,B,10,fill=AC+(255,))
            on=i==k-1; n=str(i+1); T(d,x+bw/2-L(n,"black",34)/2,B-14,n,"black",34,(14,32,37) if on else MU,1 if on or i<k-1 else .7)
        X=404; e,o=rise(t,max(.05,at[0]-.1)); T(d,X,84+o,self.g("alt"),"semi",28,MU,e); T(d,X-2,150+o,self.g("ust"),"black",56,WH,e)
        d.rectangle([X*S,174*S,(X+(w-44-X)*out3(ramp(t,at[0],.5)))*S,174*S+2],fill=WH+(44,)); col={"down":DN,"up":UP,"ac":AC,"white":WH}[self.g("renk","up")]
        for j,s in enumerate(self.g("eylem")):
            e,o=rise(t,at[1+j]-.05); sz=min(40,40*(w-44-X)/L(s,"xb",40)); T(d,X,222+48*j+o,s,"xb",sz,col if j==0 else WH,e)
@fx("oy4","v2 dört seçenek: eyebrow, items[4] (alt yazı), note, at")
class Oy4(Glass):
    def height(self): return 290
    def content(self,c,d,t):
        w=self.w; a0=float(self.g("at")[0]); e,o=rise(t,.12); T(d,44,64+o,self.g("eyebrow"),"semi",30,WH,e); g=(w-88+18)/4
        for k,s in enumerate(self.g("items")):
            t0=a0+.13*k; q=spring(t-t0,2.4,.75); e,_=rise(t,t0,.3)
            if t<t0: continue
            x=44+k*g; y=92+(1-q)*20; bw=g-18; rr(d,x,y,x+bw,y+124,20,fill=(AC if k%2==0 else (236,241,242))+(int(255*e),))
            n=str(k+1); T(d,x+bw/2-L(n,"black",60)/2,y+66,n,"black",60,(14,32,37),e); T(d,x+bw/2-L(s,"semi",26)/2,y+103,s,"semi",26,(14,32,37),e)
        e,o=rise(t,a0+.6); T(d,44,256+o,self.g("note",""),"semi",26,MU,e)
