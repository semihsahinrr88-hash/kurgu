# kullanım: bash fin.sh <v> [adim]
set -e
v=$1; E=~/studio/$v/edit; cd ~/studio
CA=/root/.ccr/ca-bundle.crt; export SSL_CERT_FILE=$CA REQUESTS_CA_BUNDLE=$CA NODE_EXTRA_CA_CERTS=$CA STUDIO_THEME=petrol
[ -f $E/embed_plan.json ] && [ ! -f $E/embed/embed.mp4 ] && python3 embed_word.py $E
python3 compose_gen.py $E fx $ONLY
SKIP=$(python3 - "$E" <<'PY'
import json,sys,subprocess
E=sys.argv[1]
src=open('/root/studio/compose_gen.py').read().split('FX = sorted')[0]
g={'__name__':'x'}; import sys as s; s.argv=['x',E]; exec(src,g)
from pathlib import Path
out=[]
for p in sorted(Path(E,'specs').glob('f*.json')):
    sp=json.load(open(p))
    if sp['fx'] in ('hook_stack','kinetic_captions','glass_type','versus'):
        w=sp['win']; a=g['adj'](w[0]); b=g['adj'](w[0]+w[1]-0.001); out.append(f"{a:.2f}-{b:.2f}")
print(','.join(out))
PY
)
echo "skip: $SKIP"
python3 kcap.py $E -o $E/kcap.mov ${SKIP:+--skip $SKIP} --y-max 1440 > /tmp/kcap_$v.log 2>&1
python3 compose_gen.py $E
python3 ~/kurgu/examples/geri_alim/rebuild_audio.py $E $E/stage2.mp4 $E/stage2a.mp4
python3 sfx.py mix $E/stage2a.mp4 $E/sfx_cues_adj.json $E/stage3.mp4 | tail -1
python3 -c "
import sys;sys.path.insert(0,'.');import render;from pathlib import Path
E=Path('$E');render.apply_loudnorm_two_pass(E/'stage3.mp4',E/'final_n.mp4')" >/dev/null 2>&1
ffmpeg -v error -y -i $E/final_n.mp4 -c:v copy -af "volume=1.2dB,alimiter=limit=0.76:level=false" -c:a aac -b:a 256k $E/final.mp4
ffmpeg -i $E/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo FINDONE
