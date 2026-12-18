import subprocess,sys,numpy as np
f=sys.argv[1]
raw=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-vf','fps=30,crop=1080:400:0:0,scale=54:20,format=gray','-f','rawvideo','-'])
a=np.frombuffer(raw,np.uint8).reshape(-1,20,54).astype(float).mean((1,2))
bad=[(round(i/30,2),round(a[i]-a[i-1]),round(a[i]-a[i+1])) for i in range(1,len(a)-1) if abs(a[i]-a[i-1])>40 and abs(a[i]-a[i+1])>40 and np.sign(a[i]-a[i-1])==np.sign(a[i]-a[i+1])]
print(f, 'tek kare sıçrama:', bad or 'yok')
