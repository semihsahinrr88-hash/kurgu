set -e; v=$1; E=~/studio/$v/edit; cd ~/studio
python3 - "$E" <<'PY'
import json,sys
E=sys.argv[1]; src=open('/root/studio/compose_gen.py').read().split('FX = sorted')[0]
g={'__name__':'x'}; import sys as s; s.argv=['x',E]; exec(src,g)
o=json.load(open(E+'/offs.json')); cues=json.load(open(E+'/sfx_cues.json'))
for c in cues: c['t']=g['adj'](c['t'])
cues.append({"t": round(o['end']+0.15,3), "type": "pop"}); json.dump(cues,open(E+'/sfx_cues_adj.json','w'),indent=1)
PY
python3 sfx.py mix $E/stage2a.mp4 $E/sfx_cues_adj.json $E/stage3.mp4 | tail -1
python3 -c "
import sys;sys.path.insert(0,'.');import render;from pathlib import Path
E=Path('$E');render.apply_loudnorm_two_pass(E/'stage3.mp4',E/'final_n.mp4')" >/dev/null 2>&1
ffmpeg -v error -y -i $E/final_n.mp4 -c:v copy -af "volume=1.2dB,alimiter=limit=0.76:level=false" -c:a aac -b:a 256k $E/final.mp4
ffmpeg -i $E/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
