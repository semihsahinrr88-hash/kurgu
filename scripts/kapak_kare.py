"""Kapak karesi bul: ağzı kapalı, gözü rahat, net 12 kare → edit/kps.jpg (28.12.2026).
  cd ~/studio && python3 kapak_kare.py <proje>     (ham klipler <proje>/raw/*.mov; kırpılan baş/son da taranır)
Sonra karenin saniyesini ham klipten al, export.py cover --y 0.675 ile kapak yap."""
import sys
PR=sys.argv[1].rstrip("/")
import subprocess,numpy as np,cv2,mediapipe as mp,glob,os
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
L=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='models/face_landmarker.task'),output_face_blendshapes=True))
TM="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,lut3d=file=/root/studio/luts/match_b10.cube"
R=[]
for f in sorted(glob.glob(f'{PR}/raw/*.mov')):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf','fps=12,scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); k=0
    while len(b:=p.stdout.read(540*960*3))==540*960*3:
        im=np.frombuffer(b,np.uint8).reshape(960,540,3).copy(); r=L.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im))
        if r.face_blendshapes:
            q={x.category_name:x.score for x in r.face_blendshapes[0]}; lm=r.face_landmarks[0]
            gap=abs(lm[14].y-lm[13].y)/abs(lm[152].y-lm[10].y)
            if gap<.012 and max(q['eyeBlinkLeft'],q['eyeBlinkRight'])<.25:
                look=max(q['eyeLookDownLeft'],q['eyeLookOutLeft'],q['eyeLookInLeft'],q['eyeLookUpLeft'])
                sh=cv2.Laplacian(cv2.cvtColor(im[380:720,120:420],cv2.COLOR_RGB2GRAY),cv2.CV_64F).var()
                R.append(((q['mouthSmileLeft']+q['mouthSmileRight'])-max(q['eyeWideLeft'],q['eyeWideRight'])*3-q['mouthPucker']-(q['mouthPressLeft']+q['mouthPressRight'])*.7-(q['mouthFrownLeft']+q['mouthFrownRight'])-look+min(sh,400)/800,os.path.basename(f)[:-4],k/12))
        k+=1
R.sort(reverse=True); S=[]
for s,n,t in R:
    if all(n!=a or abs(t-u)>.35 for a,u in S): S.append((n,t))
    if len(S)==12: break
for i,(n,t) in enumerate(S):
    print(i+1,n,round(t,3)); subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',f'{PR}/raw/{n}.mov','-frames:v','1','-vf',TM+f",scale=432:-1,crop=432:520:0:170,drawtext=text='{i+1}':fontsize=50:fontcolor=white:box=1:boxcolor=black:x=8:y=8",f'{PR}/edit/kp_{i:02d}.jpg'])
subprocess.run(f'ffmpeg -v error -y -i {PR}/edit/kp_%02d.jpg -vf tile=6x2 -frames:v 1 {PR}/edit/kps.jpg',shell=True)
