"""Tek geçişte birleştirme (v2). python3 v1/film.py still t1 t2.. | render"""
import sys,json,subprocess,numpy as np,cv2,os
sys.path.insert(0,'/root/studio'); os.chdir('/root/studio')
import fx,fx_band,fx_band2
from scene import THEMES
from pathlib import Path
from PIL import Image
E=Path('/root/studio/v1/edit'); W,H,F=1080,1920,30; C=dict(THEMES['petrol'])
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
card('deal2',.40,S(1)-.02,eyebrow='Vestel · 3 Aralık 2026',title="Togg payını sattı",value='%23')
EMB=(at(7879,4.50),S(2)-.04)
B=[('b1.mp4',S(2),at(7878,3.38)),('b2.mp4',S(4),at(7884,2.42))]
card('stat2',at(7878,1.45),B[0][2]-.0,eyebrow='Satış bedeli',num=184,unit='milyon euro',at=at(7878,1.81),y=760)
card('bol2',B[0][2]+.12,S(3)-.05,eyebrow='184 milyon euro nereye gidiyor?',frac=165/184,left=dict(value='165 milyon €',label='Vadesi gelen banka borcuna, en az'),right=dict(value='19 milyon €',label='Kalan, en çok'),at=at(7878,4.04),at2=at(7878,5.80))
card('stat2',at(7881,1.80),S(4)-.04,eyebrow='Satışın net kâra katkısı',num=6.3,dec=1,sign='+',unit='milyar TL',col='up',note='Şirketin kendi beklentisi',at=at(7881,2.25))
card('yil2',S(5)+.55,S(7)-.05,eyebrow="Togg satışından gelen kâr",y1='2026',v1='+6,3 milyar',n1='bir kerelik',y2='2027',v2='Yok',n2='pay kalmadı',at=at(7885,1.30),at2=at(7885,2.95))
card('soru2',S(7)+.9,S(10)-.05,eyebrow='Elindeki şirket bir şey sattıysa',items=['Para nereye gidiyor?','Bu kâr seneye de gelir mi?'],at=[at(7886,3.15),at(7887,.6)])
card('asil2',S(11)+.35,S(13)-.05,rows=[dict(label='Togg satışı',sub='Bir kerelik kâr, beklenen',num=6.3,sign='+',col='up'),dict(label='Vestel’in asıl işi',sub='Esas faaliyet, 2026 ilk 9 ay · KAP',num=18.3,sign='−',col='down',wait=1)],at=[at(7888,4.15),at(7889,1.32)])
card('oy2',S(13)+.35,END+FZ+.5,eyebrow='Sence hangisi? Yoruma yaz',a='Doğru yaptı',b='Kalmalıydı',note='Yatırım tavsiyesi değildir',at=[at(7891,.95),at(7891,2.05)])
EW=json.load(open(E/'embed/win.json'))
from PIL import ImageDraw,ImageFilter
_w=Image.new('L',(W,H),0); _f=fx.font('black',430); _d=ImageDraw.Draw(_w); _bb=_d.textbbox((0,0),'%90',font=_f); _d.text(((W-_bb[2]-_bb[0])/2,350-_bb[1]),'%90',font=_f,fill=255)
WA=np.asarray(_w,np.float32)/255; WS=np.asarray(_w.filter(ImageFilter.GaussianBlur(22)),np.float32)/255*.35
def frame(t,img,emb=None,br=None):
    g=img.astype(np.float32)
    if emb is not None:   # yalnız maske kullanılır, konuşanın pikseli değişmez (renk kaymasın)
        u=t-EW['a']; p=1-(1-min(1,u/.5))**4; op=min(1,u/.18)*(1-fx.ramp(t,EW['b']-.22,.2)); dy=int((1-p)*90)
        m=1-emb[...,0].astype(np.float32)/255
        a=np.roll(WA,dy,0)*m*op; sh=np.roll(WS,dy+10,0)*m*op
        g=g*(1-sh[...,None]); g=g*(1-a[...,None])+np.array([243,247,247],np.float32)*a[...,None]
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
        print('emb',EMB,'B',B,'END',END)
    else:
        out=E/'stage1.mp4'; enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',str(out)],stdin=subprocess.PIPE)
        # açılış: dudaklar kapalı/gözler açık hazırlık kareleri atılır. Ses aynen kalır; ilk 0,6 sn'nin görüntüsü 0,23 sn'den başlayıp yavaşça sese yetişir
        rp=subprocess.Popen(['ffmpeg','-v','error','-t','0.7','-i',str(BASE),'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); A60=[]
        while (q:=nxt(rp)) is not None: A60.append(q)
        b=reader(BASE); w=json.load(open(E/'embed/win.json')); er=None; brs={}; last=None
        for k in range(int((END+FZ)*F)):
            t=k/F; im=nxt(b) if t<END else None; last=im if im is not None else last
            if k<18: last=A60[round(14+k*22/18)]
            if k<14: last=fx.scale_about(last.astype(np.float32),1+.06*(1-k/14)**3,540,1450)
            em=None
            if w['a']<=t<w['b']-.001: er=er or reader(E/'embed/subj.webm',['-c:v','libvpx-vp9'],'alphaextract,'); em=nxt(er)
            br=None
            for f,a,bb in B:
                if a<=t<bb: brs[f]=brs.get(f) or reader(E/'broll'/f); br=nxt(brs[f])
            enc.stdin.write(frame(t,last,em,br).tobytes())
        enc.stdin.close(); enc.wait(); print('stage1')
