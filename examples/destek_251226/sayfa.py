import subprocess,io
from PIL import Image,ImageDraw,ImageFont
S='/root/studio/destek/edit/s2/'
P=[('hook',1,3.2,'Giriş'),('hook',3,7.8,'Giriş')]+[('tahta1',i,8.517+t,'Tahta') for i,t in enumerate([3.2,5.9,10.6,14.6,20.2,24.8,29.0])]+[('tahta2',i,38.05+t,'Hesap') for i,t in enumerate([6.3,9.1,12.4])]+[('soru',0,54.43,'Soru'),('kapanis',0,60.18,'Kapanış')]
f=ImageFont.truetype('/root/studio/fonts/Montserrat-SemiBold.ttf',24)
im=Image.new('RGB',(5*400+20,3*760+10),'white'); d=ImageDraw.Draw(im)
for k,(n,i,t,l) in enumerate(P):
    sh=Image.open(S+(n+'_kare.jpg' if n=='hook' else n+'.jpg')).crop((i*550,0,i*550+540,960)).convert('RGBA')
    b=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.3f}','-i','/root/studio/destek/edit/kcap.mov','-frames:v','1','-vf','scale=540:960','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
    sh.alpha_composite(Image.open(io.BytesIO(b)).convert('RGBA'))
    x,y=(k%5)*400+10,(k//5)*760+10
    im.paste(sh.convert('RGB').resize((390,693)).crop((0,33,390,693)),(x,y+44)); d.text((x+4,y+8),f'{k+1}. {l} · {t:.0f}. sn',font=f,fill=(20,30,34))
im.save('/home/claude/destek-plan.jpg',quality=88)
