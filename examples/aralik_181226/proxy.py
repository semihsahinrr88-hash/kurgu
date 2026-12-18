import json,subprocess,sys
from pathlib import Path
TM="zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
def proxy(p,t,out,raw_zoom=None):
    E=Path(f'/root/studio/{p}/edit'); e=json.load(open(E/'edl.json')); eo=[];c=0
    for r in e['ranges']: eo.append(c); c+=r['end']-r['start']
    i=max(k for k in range(len(eo)) if eo[k]<=t+1e-6); r=e['ranges'][i]
    st=r['start']+(t-eo[i]); z=raw_zoom or (r.get('zoom',1.0)+r.get('push',0)*0.5)
    vf=f"{TM},lut3d=file=/root/studio/luts/match_b10.cube,scale=1080:1920"
    if z>1.0: vf+=f",scale=trunc(1080*{z:.4f}/2)*2:trunc(1920*{z:.4f}/2)*2,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.35"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{st:.3f}','-i',f'/root/studio/{p}/raw/{r["source"]}.mov','-frames:v','1','-vf',vf,'-q:v','3',str(out)],check=True)
    return i
if __name__=='__main__':
    print(proxy(sys.argv[1],float(sys.argv[2]),sys.argv[3]))
