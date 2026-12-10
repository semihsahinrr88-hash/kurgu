"""Gömülü kelime: python3 embed_word.py <edit_dir>  (embed_plan.json: word, win [edl_t, dur]; y opsiyonel)"""
import json,subprocess,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
E=Path(sys.argv[1]).resolve(); ST=Path.home()/'studio'; D=E/'embed'; D.mkdir(exist_ok=True)
pl=json.load(open(E/'embed_plan.json'))
o=json.load(open(E/'offs.json')); offs=o['offs']
edl=json.load(open(E/'edl.json')); eo=[];t=0
for r in edl['ranges']: eo.append(t); t+=r['end']-r['start']
def adj(t):
    i=max(k for k in range(len(eo)) if eo[k]<=t+1e-6); return round(max(0.0,t+offs[i]-eo[i]),3)
a=adj(pl['win'][0]); b=adj(pl['win'][0]+pl['win'][1]-0.001); d=round(b-a,3)
seg=D/'seg.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a+1/60),'-t',str(d),'-i',str(E/'base_t.mp4'),'-vf','fps=30','-c:v','libx264','-crf','12','-an',str(seg)],check=True)
subj=D/'subj.webm'
if not subj.exists():
    subprocess.run(['npx','hyperframes','remove-background',str(seg),'-o',str(subj),'--quality','best'],check=True,cwd=str(ST))
W,H=1080,1920; f=ImageFont.truetype(str(ST/'fonts/Montserrat-Black.ttf'),pl.get('size',400))
img=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(img)
bb=dr.textbbox((0,0),pl['word'],font=f); tw=bb[2]-bb[0]; th=bb[3]-bb[1]
x=(W-tw)//2-bb[0]; y=pl.get('y',330)-bb[1]
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x+8,y+12),pl['word'],font=f,fill=(0,0,0,110)); sh=sh.filter(ImageFilter.GaussianBlur(14))
img=Image.alpha_composite(sh,img); dr=ImageDraw.Draw(img); dr.text((x,y),pl['word'],font=f,fill=pl.get('color','#35C2D2'))
img.save(D/'word.png')
fo=max(0.1,d-0.3)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(seg),'-loop','1','-t',str(d),'-i',str(D/'word.png'),'-c:v','libvpx-vp9','-i',str(subj),'-filter_complex',
 f"[1:v]format=rgba,fade=in:st=0:d=0.3:alpha=1,fade=out:st={fo}:d=0.3:alpha=1[w];[0:v][w]overlay=0:0[a];[2:v]setpts=PTS-STARTPTS,scale={W}:{H}[s];[a][s]overlay=0:0:shortest=1,format=yuv420p",
 '-t',str(d),'-c:v','libx264','-crf','14','-an',str(D/'embed.mp4')],check=True)
json.dump(dict(a=round(a+1/60,3),b=round(a+1/60+d,3)),open(D/'win.json','w'))
print('embed hazır',a,d)
