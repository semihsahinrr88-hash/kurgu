"""Tek geçişte birleştirme (v2). python3 v2/film.py still t1 t2.. | render"""
import sys,json,subprocess,numpy as np,cv2,os
sys.path.insert(0,'/root/studio'); os.chdir('/root/studio')
import fx,fx_band,fx_band2
from scene import THEMES
from pathlib import Path
from PIL import Image
E=Path('/root/studio/v2/edit'); W,H,F=1080,1920,30; C=dict(THEMES['petrol'])
BASE=E/('base_t.mp4' if (E/'base_t.mp4').exists() else 'base.mp4')
edl=json.load(open(E/'edl.json'))['ranges']; o=json.load(open(E/'offs.json')); offs,END=o['offs'],o['end']; FZ=1.8
def at(n,t):
    for i,r in enumerate(edl):
        if r['source']==f'IMG_{n}' and r['start']-.01<=t<r['end']+.01: return offs[i]+t-r['start']
    raise SystemExit((n,t))
S=lambda i: offs[i]
Y=225; K=[]
def card(name,a_,b_,**s):
    a,b=a_,b_
    rel={k:([round(x-a,3) for x in v] if isinstance(v,list) else round(v-a,3)) if k in('at','at2') else v for k,v in s.items()}
    K.append((name,a,b,fx.REG[name](dict(rel,fx=name,y=s.get('y',Y)),W,H,F,b-a,C)))
A=at
card('fiyat2',A(7893,1.0),S(1)-.04,eyebrow='Hissenin fiyatı',pts=[(0,100),(.25,100),(.6,50),(1,100)],at=[A(7893,1.0),A(7893,2.0),A(7893,2.85),A(7893,4.05)])
B=[('b1.mp4',S(3),A(7898,2.34)),('b2.mp4',S(15),A(7907,2.10))]
card('cift2',S(2)+.35,S(3)-.03,eyebrow='',a=dict(label='Her birinin parası',value=30000,unit='TL'),b=dict(label='Hissenin fiyatı',value=100,unit='TL'),at=[A(7895,1.05),A(7895,2.81)])
card('deger2',A(7898,2.40),S(5)-.04,eyebrow='Birinci kişi, hepsi ilk gün',lot=300,at_lot=A(7898,2.63)-A(7898,2.40),fiyat=[(0,100,0),(A(7899,.75)-A(7898,2.40),50,.7),(A(7899,2.30)-A(7898,2.40),100,.7)])
card('alim2',S(5)+.75,S(11)-.04,eyebrow='İkinci kişi, parayı üçe böldü',alim=[dict(fiyat=100,lot=100),dict(fiyat=50,lot=200),dict(fiyat=100,lot=100)],at=[A(7901,2.75),A(7902,4.17),A(7903,3.86)],at2=A(7903,7.03),son_fiyat=100)
card('catal2',S(11)+.35,S(13)-.04,eyebrow='Düştükten sonra',a='Geri dönerse çalışır',b='Dönmezse ikisi zararda',at=[A(7904,.95),A(7904,2.55)])
card('fiyat2',S(13)+.3,S(14)-.04,eyebrow='Hisse hiç düşmeseydi',pts=[(0,100),(1,170)],at=[0,A(7905,1.75)],label='Birinci önde')
card('soru2',A(7907,2.10)+.02,S(16)-.04,eyebrow='Almadan önce yaz',items=['Tutar belli','Gün belli','Düşünce de aynı plan'],at=[A(7907,2.25),A(7907,2.5),A(7907,2.87)])
card('oy2',S(16)+.3,END+FZ+.5,eyebrow='Hisse düşünce sen hangisisin?',a='Alıyorum',b='Elim gitmiyor',note='Örnek hesap, komisyon hariç · Yatırım tavsiyesi değildir',at=[A(7908,1.0),A(7908,2.2)])
EW=json.load(open(E/'embed/win.json'))
from PIL import ImageDraw,ImageFilter
def _wm(w):
    m=Image.new('L',(W,H),0); f=fx.font('black',430); d=ImageDraw.Draw(m); b=d.textbbox((0,0),w,font=f); d.text(((W-b[2]-b[0])/2,350-b[1]),w,font=f,fill=255)
    return np.asarray(m,np.float32)/255,np.asarray(m.filter(ImageFilter.GaussianBlur(22)),np.float32)/255*.35
WORDS=[(EW['a'],at(7894,2.12),*_wm('%0'),(243,247,247)),(at(7894,2.48),EW['b'],*_wm('%33'),(74,214,142))]
def frame(t,img,emb=None,br=None):
    g=img.astype(np.float32)
    if emb is not None:   # yalnız maske kullanılır, konuşanın pikseli değişmez (renk kaymasın)
      for wa,wb,WA,WS,col in WORDS:
        if not wa<=t<wb: continue
        u=t-wa; p=1-(1-min(1,u/.5))**4; op=min(1,u/.18)*(1-fx.ramp(t,wb-.22,.2)); dy=int((1-p)*90)
        m=1-emb[...,0].astype(np.float32)/255
        a=np.roll(WA,dy,0)*m*op; sh=np.roll(WS,dy+10,0)*m*op
        g=g*(1-sh[...,None]); g=g*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
    for f,a,b in B:
        if a<=t<b and br is not None: g=br.astype(np.float32); 
    for n,a,b,e in K:
        if a<=t<b: g=e.frame(int((t-a)*F),t-a,g,None)
    return np.clip(g,0,255).astype(np.uint8)
def grab(p,t,vf='null'):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{max(0,t):.3f}','-i',str(p),'-frames:v','1','-vf',vf+f',scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(H,W,3)
def mask1(t):
    p=reader(E/'embed/subj.webm',['-c:v','libvpx-vp9'],'alphaextract,'); f=None
    for _ in range(int(t*F)+1): f=nxt(p)
    p.kill(); return f
def reader(p,extra=[],pre=''): return subprocess.Popen(['ffmpeg','-v','error',*extra,'-i',str(p),'-vf',f'{pre}fps={F},scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
def nxt(p):
    b=p.stdout.read(W*H*3); return np.frombuffer(b,np.uint8).reshape(H,W,3) if len(b)==W*H*3 else None
def one(t):
    br=None
    for f,a,b in B:
        if a<=t<b: br=grab(E/'broll'/f,t-a)
    em=None
    if (E/'embed/embed.mp4').exists():
        w=json.load(open(E/'embed/win.json'))
        if w['a']<=t<w['b']: em=mask1(t-w['a'])
    return frame(t,grab(BASE,min(t,END-.05)),em,br)
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in sys.argv[2:]: Image.fromarray(one(float(t))).save(E/f'st_{float(t):05.2f}.png')
    elif sys.argv[1]=='info':
        for n,a,b,_ in K: print(n,round(a,2),round(b,2))
        print('B',B,'END',END)
    else:
        out=E/'stage1.mp4'; enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',str(out)],stdin=subprocess.PIPE)
        # açılış: dudaklar kapalı/gözler açık hazırlık kareleri atılır. Ses aynen kalır; ilk 0,6 sn'nin görüntüsü 0,23 sn'den başlayıp yavaşça sese yetişir
        rp=subprocess.Popen(['ffmpeg','-v','error','-t','0.7','-i',str(BASE),'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); A60=[]
        while (q:=nxt(rp)) is not None: A60.append(q)
        b=reader(BASE); w=json.load(open(E/'embed/win.json')); er=None; brs={}; last=None
        for k in range(int((END+FZ)*F)):
            t=k/F; im=nxt(b) if t<END else None; last=im if im is not None else last
            if k<14: last=fx.scale_about(last.astype(np.float32),1+.06*(1-k/14)**3,540,1450)
            em=None
            if w['a']<=t<w['b']-.001: er=er or reader(E/'embed/subj.webm',['-c:v','libvpx-vp9'],'alphaextract,'); em=nxt(er)
            br=None
            for f,a,bb in B:
                if a<=t<bb: brs[f]=brs.get(f) or reader(E/'broll'/f); br=nxt(brs[f])
            enc.stdin.write(frame(t,last,em,br).tobytes())
        enc.stdin.close(); enc.wait(); print('stage1')
