"""Tek geçişte birleştirme (v2). python3 v5/film.py still t1 t2.. | render"""
import sys,json,subprocess,numpy as np,cv2,os
sys.path.insert(0,'/root/studio'); os.chdir('/root/studio')
import fx,fx_band,fx_band2
from scene import THEMES
from pathlib import Path
from PIL import Image
E=Path('/root/studio/v5/edit'); W,H,F=1080,1920,30; C=dict(THEMES['petrol'])
BASE=E/('base_t.mp4' if (E/'base_t.mp4').exists() else 'base.mp4')
edl=json.load(open(E/'edl.json'))['ranges']; o=json.load(open(E/'offs.json')); offs,END=o['offs'],o['end']; FZ=1.8
def at(n,t):
    for i,r in enumerate(edl):
        if r['source']==f'IMG_{n}' and r['start']-.01<=t<r['end']+.01: return offs[i]+t-r['start']
    raise SystemExit((n,t))
S=lambda i: offs[i]
Y=222; K=[]
def card(name,a_,b_,**s):
    a,b=a_,b_
    rel={k:([round(x-a,3) for x in v] if isinstance(v,list) else round(v-a,3)) if k in('at','at2') else v for k,v in s.items()}
    K.append((name,a,b,fx.REG[name](dict(rel,fx=name,y=s.get('y',Y)),W,H,F,b-a,C)))
A=at
B=[('b1.mp4',A(7961,4.05),A(7961,4.47)),('b2.mp4',A(7961,4.47),A(7961,4.88)),('b3.mp4',A(7961,4.88),A(7961,5.94))]
card('fiyat2',A(7941,1.45),S(2)-.04,eyebrow='Bütün paranla aldığın hisse',pts=[(0,100),(.3,100),(1,45)],at=[A(7941,1.45),A(7941,2.2),A(7941,3.3)],label='Kira günü geldi',label_at=round(A(7941,4.45)-A(7941,1.45),3))
card('stat2',S(3)+.5,S(4)-.04,eyebrow='Evinin aylık gideri',num=50000,unit='TL',at=A(7943,1.45),note='Örnek hesap')
card('basamak2',S(4)+.2,S(6)-.02,k=1,alt='Kenarda bu para yoksa',ust='300.000 TL',eylem=['Borsaya girme','Önce onu biriktir'],renk='down',at=[A(7944,1.70),A(7944,4.16),A(7945,2.8)],kal=1)
card('basamak2',S(6)-.02,S(10)-.02,k=2,alt='6 aylık gider tamam',ust='Ona dokunma',eylem=['Her ay, aynı gün, aynı tutar','Endeks fonu al, hisse değil'],at=[A(7957,.62),A(7953,1.6),A(7953,4.28)],devam=1,kal=1)
card('basamak2',S(10)-.02,S(12)+.45,k=3,alt='Endeks birikimin 1 yıllık gideri geçti',ust='600.000 TL',eylem=['Fazlasını uzun vadeye koy','6 aylık para yine kenarda'],at=[A(7956,2.2),A(7951,2.65),A(7951,3.6)],devam=1)
card('basamak2',S(13)+.2,S(15)-.04,k=4,alt='3 yıllık gideri geçtin',ust='1.800.000 TL',eylem=['Hisse seçebilirsin','Paranın küçük kısmıyla'],at=[A(7958,1.45),A(7958,4.0),A(7958,5.85)])
card('cift2',S(16)+.05,S(18)-.04,a=dict(label='Fırsat',value='Tekrar gelir',size=54,col='up'),b=dict(label='Zararına sattığın',value='Geri gelmez',size=44,col='down'),at=[A(7959,4.05),A(7960,2.97)])
card('oy4',S(20)+.25,END+FZ+.5,eyebrow='Sen şu anda kaçıncı basamaktasın?',items=['6 ay yok','6 ay var','1 yıl var','3 yıl var'],note='Örnek: aylık gider 50.000 TL · Yatırım tavsiyesi değildir',at=[A(7962,1.25)])
EW=json.load(open(E/'embed/win.json'))
from PIL import ImageDraw,ImageFilter
def _wm(w):
    m=Image.new('L',(W,H),0); f=fx.font('black',400); d=ImageDraw.Draw(m); b=d.textbbox((0,0),w,font=f); d.text(((W-b[2]-b[0])/2,318-b[1]),w,font=f,fill=255)
    return np.asarray(m,np.float32)/255,np.asarray(m.filter(ImageFilter.GaussianBlur(22)),np.float32)/255*.35
WORDS=[(at(7952,1.85),EW['b'],*_wm('%10'),(243,247,247))]
REG=np.zeros((H,W),np.float32); cv2.ellipse(REG,(500,800),(270,245),0,0,360,1,-1); REG[800:,150:950]=1; REG=cv2.GaussianBlur(REG,(0,0),8)
def frame(t,img,emb=None,br=None):
    g=img.astype(np.float32)
    if emb is not None:   # yalnız maske kullanılır, konuşanın pikseli değişmez (renk kaymasın)
      for wa,wb,WA,WS,col in WORDS:
        if not wa<=t<wb: continue
        u=t-wa; p=1-(1-min(1,u/.5))**4; op=min(1,u/.18)*(1-fx.ramp(t,wb-.22,.2)); dy=int((1-p)*90)
        m=1-emb[...,0].astype(np.float32)/255*REG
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
