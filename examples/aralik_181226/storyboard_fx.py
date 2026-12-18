import json,subprocess,sys,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'/tmp'); from proxy import proxy
P=sys.argv[1]; E=Path(f'/root/studio/{P}/edit'); ST=Path('/root/studio'); O=Path(f'/tmp/sb/{P}'); O.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,STUDIO_THEME='petrol')
items=json.load(open(f'/tmp/sb_{P}.json'))   # [{n,t,kind,name,still,label,why}]
F=lambda s,z: ImageFont.truetype(str(ST/'fonts'/s),z)
TW,TH=360,640; cards=[]
for it in items:
    bg=O/f"bg_{it['n']}.jpg"; proxy(P,it['t'],bg)
    out=O/f"st_{it['n']}.png"; k=it['kind']
    try:
        if k=='fx':
            sp=json.load(open(E/'specs'/f"{it['name']}.json")); sp.pop('win',None); sp.pop('cut_of',None)
            sj=O/f"{it['name']}.spec.json"; json.dump(sp,open(sj,'w'),ensure_ascii=False)
            seg=O/f"{it['name']}.seg.mp4"; dur=max(it['still']+0.5,1.0)
            subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-t',f'{dur}','-i',str(bg),'-r','30','-c:v','libx264','-pix_fmt','yuv420p',str(seg)],check=True)
            subprocess.run(['python3',str(ST/'fx.py'),str(sj),'--in',str(seg),'--still',str(it['still']),'-o',str(out)],check=True,capture_output=True,env=env,cwd=str(ST))
        elif k in ('scene','split'):
            d=E/'animations'/it['name']
            subprocess.run(['python3',str(ST/'scene.py'),str(E/'specs'/f"{it['name']}.json"),'-o',str(d),'--no-render'],check=True,capture_output=True,env=env,cwd=str(ST))
            od=O/f"pk_{it['name']}"; od.mkdir(exist_ok=True)
            subprocess.run(['python3',str(ST/'peek.py'),str(d),'--at',str(it['still']),'--bg',str(bg),'-o',str(od)]+(['--split'] if k=='split' else []),check=True,capture_output=True,env=env,cwd=str(ST))
            pk=Image.open(sorted(od.glob('*.png'))[-1]).convert('RGBA').resize((1080,1920)); b=Image.open(bg).convert('RGBA')
            if k=='split':
                cv=Image.new('RGBA',(1080,1920),'#E9ECEC'); cv.paste(b.crop((0,520,1080,1576)),(0,864)); b=cv
            Image.alpha_composite(b,pk).convert('RGB').save(out)
        elif k=='embed':
            im=Image.open(bg).convert('RGB'); d=ImageDraw.Draw(im); f=F('Montserrat-Black.ttf',it.get('size',360))
            w=d.textlength(it['word'],font=f); d.text(((1080-w)/2,it.get('y',330)),it['word'],font=f,fill='#35C2D2'); im.save(out)
        else:
            Image.open(bg).save(out)
    except subprocess.CalledProcessError as e:
        print('HATA',it['n'],it['name'],(e.stderr or b'')[-600:]); Image.open(bg).save(out)
    im=Image.open(out).convert('RGB').resize((TW,TH)); cards.append((it,im)); print('ok',it['n'],it['name'],flush=True)
cols=5; rows=(len(cards)+cols-1)//cols; CW,CH=TW+20,TH+170
sheet=Image.new('RGB',(cols*CW+20,rows*CH+90),'#101E22'); d=ImageDraw.Draw(sheet)
d.text((24,22),sys.argv[2],font=F('Montserrat-ExtraBold.ttf',40),fill='#FFFFFF')
for j,(it,im) in enumerate(cards):
    x=20+(j%cols)*CW; y=90+(j//cols)*CH; sheet.paste(im,(x,y))
    d.rounded_rectangle((x+8,y+8,x+70,y+62),12,fill='#0F7C8C'); d.text((x+18,y+12),str(it['n']),font=F('Montserrat-ExtraBold.ttf',36),fill='#FFFFFF')
    d.text((x,y+TH+8),f"{it['t']:.1f} sn · {it['label']}",font=F('Montserrat-ExtraBold.ttf',22),fill='#35C2D2')
    yy=y+TH+40
    import textwrap
    for ln in textwrap.wrap(it['why'],34)[:4]:
        d.text((x,yy),ln,font=F('Montserrat-ExtraBold.ttf',19),fill='#E9ECEC'); yy+=26
sheet.save(E/'storyboard.jpg',quality=86); print(E/'storyboard.jpg')
